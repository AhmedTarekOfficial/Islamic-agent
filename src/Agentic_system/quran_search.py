"""Semantic (meaning-based) search over the Quran.

Every verse is embedded together with its Tafsir al-Muyassar, so a query like
"الصبر على البلاء" finds the relevant verses even when they don't contain those words.

Build the index once (downloads the Quran + the embedding model):
    python -m src.Agentic_system.quran_search
"""

import json
import os
import re
import threading
from pathlib import Path
from typing import Any

import numpy as np
import requests

from src.Agentic_system.memory import ChromaMemory, get_memory

MODEL_NAME = os.getenv("QURAN_EMBED_MODEL", "intfloat/multilingual-e5-base")
INDEX_DIR = Path(__file__).resolve().parents[2] / "data" / "quran_index"
EMBEDDINGS_FILE = INDEX_DIR / "embeddings.npy"
VERSES_FILE = INDEX_DIR / "verses.json"

FULL_QURAN_URL = "https://api.alquran.cloud/v1/quran/{edition}"
BASMALA = "بسم الله الرحمن الرحيم"

# e5 models expect these prefixes on queries and documents
QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "

_model = None
_model_lock = threading.Lock()
_lexical_cache: dict[str, Any] | None = None
_lexical_lock = threading.Lock()
_ARABIC_TOKEN_RE = re.compile(r"[\u0600-\u06FFa-zA-Z0-9]+")


def _get_model():
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                from sentence_transformers import SentenceTransformer

                try:
                    _model = SentenceTransformer(MODEL_NAME, local_files_only=True)
                except Exception:
                    _model = SentenceTransformer(MODEL_NAME)
    return _model


def _download_edition(edition: str) -> list[dict]:
    response = requests.get(FULL_QURAN_URL.format(edition=edition), timeout=120)
    response.raise_for_status()
    return response.json()["data"]["surahs"]


def build_index() -> None:
    print("Downloading the Quran ...")
    uthmani = _download_edition("quran-uthmani")
    clean = _download_edition("quran-simple-clean")
    tafsir = _download_edition("ar.muyassar")

    verses, passages = [], []
    for s_uth, s_clean, s_taf in zip(uthmani, clean, tafsir, strict=True):
        for a_uth, a_clean, a_taf in zip(s_uth["ayahs"], s_clean["ayahs"], s_taf["ayahs"], strict=True):
            # make sure the verse, its plain text and its tafsir are the same verse
            if not a_uth["number"] == a_clean["number"] == a_taf["number"]:
                raise ValueError(f"Verse mismatch in surah {s_uth['number']}: {a_uth['number']}")
            clean_text = a_clean["text"]
            # the API prepends the basmala to the first verse of most surahs
            if s_clean["number"] != 1 and a_clean["numberInSurah"] == 1:
                clean_text = clean_text.removeprefix(BASMALA).strip()

            verses.append({
                "surah_number": s_uth["number"],
                "surah_name": s_uth["name"],
                "ayah_number": a_uth["numberInSurah"],
                "text": a_uth["text"],
                "tafsir_muyassar": a_taf["text"],
                "juz": a_uth["juz"],
                "page": a_uth["page"],
            })
            passages.append(f"{PASSAGE_PREFIX}{clean_text}\nالتفسير: {a_taf['text']}")

    print(f"Embedding {len(passages)} verses with {MODEL_NAME} (one-time, takes a few minutes) ...")
    embeddings = _get_model().encode(
        passages, batch_size=32, normalize_embeddings=True, show_progress_bar=True
    ).astype(np.float32)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    np.save(EMBEDDINGS_FILE, embeddings)
    VERSES_FILE.write_text(json.dumps(verses, ensure_ascii=False), encoding="utf-8")
    print(f"Saved raw index to {INDEX_DIR}")

    memory = get_memory()
    count = memory.save_quran_embeddings(verses, embeddings, model_name=MODEL_NAME)
    print(f"Saved {count} Quran verses to ChromaDB at {memory.persist_dir}")


def _ensure_chroma_populated() -> ChromaMemory:
    memory = get_memory()
    collection = memory.get_quran_collection(model_name=MODEL_NAME)
    if collection.count() == 0:
        if not EMBEDDINGS_FILE.exists() or not VERSES_FILE.exists():
            raise FileNotFoundError(INDEX_DIR)
        memory.import_quran_index(
            EMBEDDINGS_FILE, VERSES_FILE, model_name=MODEL_NAME
        )
    return memory


def _normalize_arabic(text: str) -> str:
    """Strip Uthmani marks, tashkeel, tatweel, and unify common Arabic letter forms."""
    cleaned = re.sub(
        r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640\ufeff]", "", text
    )
    cleaned = (
        cleaned.replace("ٱ", "ا")
        .replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ى", "ي")
        .replace("ة", "ه")
        .replace("ؤ", "و")
        .replace("ئ", "ي")
    )
    return re.sub(r"\s+", " ", cleaned).strip()


def _tokenize_arabic(text: str) -> list[str]:
    """Tokenize normalized Arabic text and normalize definite article 'ال' for BM25."""
    norm = _normalize_arabic(text).lower()
    tokens: list[str] = []
    for tok in _ARABIC_TOKEN_RE.findall(norm):
        if len(tok) < 2:
            continue
        tokens.append(tok)
        if tok.startswith("وال") and len(tok) > 4:
            tokens.append(tok[3:])
        elif tok.startswith("ال") and len(tok) > 3:
            tokens.append(tok[2:])
    return tokens


def _get_lexical_index() -> dict[str, Any] | None:
    """Build and cache an in-memory BM25 + normalized-text index over all 6,236 verses."""
    global _lexical_cache
    if _lexical_cache is not None:
        return _lexical_cache
    with _lexical_lock:
        if _lexical_cache is not None:
            return _lexical_cache
        if not VERSES_FILE.exists():
            return None

        from rank_bm25 import BM25Okapi

        verses: list[dict[str, Any]] = json.loads(VERSES_FILE.read_text(encoding="utf-8"))
        norm_texts: list[str] = []
        norm_tafsirs: list[str] = []
        corpus_tokens: list[list[str]] = []

        for v in verses:
            nt = _normalize_arabic(str(v.get("text", "")))
            nf = _normalize_arabic(str(v.get("tafsir_muyassar", "")))
            norm_texts.append(nt)
            norm_tafsirs.append(nf)
            # Weight the Quranic verse text slightly higher than tafsir via repetition
            corpus_tokens.append(_tokenize_arabic(f"{nt} {nt} {nf}"))

        _lexical_cache = {
            "verses": verses,
            "norm_texts": norm_texts,
            "norm_tafsirs": norm_tafsirs,
            "bm25": BM25Okapi(corpus_tokens),
        }
    return _lexical_cache


def search(
    query: str, top_k: int = 5, where: dict[str, Any] | None = None
) -> list[dict]:
    """Hybrid Quran search combining exact Arabic phrase match, BM25, and Chroma semantic search."""
    memory = _ensure_chroma_populated()
    norm_query = _normalize_arabic(query)
    if not norm_query:
        return []

    query_vector = _get_model().encode(
        QUERY_PREFIX + norm_query, normalize_embeddings=True
    )
    semantic_hits = memory.search_quran(
        query_vector, top_k=max(top_k * 4, 25), where=where
    )

    # If a Chroma metadata filter is requested or verses.json is absent, return semantic hits
    lex = None if where else _get_lexical_index()
    if lex is None:
        return semantic_hits[:top_k]

    verses = lex["verses"]
    norm_texts = lex["norm_texts"]
    norm_tafsirs = lex["norm_tafsirs"]
    bm25 = lex["bm25"]

    scores: dict[str, float] = {}
    by_key: dict[str, dict[str, Any]] = {}

    # 1. Semantic ranking (RRF)
    for rank, item in enumerate(semantic_hits, start=1):
        key = f"{item['surah_number']}:{item['ayah_number']}"
        by_key[key] = item
        scores[key] = scores.get(key, 0.0) + 0.55 / (40.0 + rank)

    # 2. BM25 lexical ranking over normalized verse + Tafsir al-Muyassar (RRF)
    q_tokens = _tokenize_arabic(norm_query)
    if q_tokens:
        bm25_scores = bm25.get_scores(q_tokens)
        top_lex_idx = np.argsort(bm25_scores)[::-1][:25]
        for rank, idx in enumerate(top_lex_idx, start=1):
            if float(bm25_scores[idx]) <= 0.0:
                break
            v = verses[int(idx)]
            key = f"{v['surah_number']}:{v['ayah_number']}"
            if key not in by_key:
                by_key[key] = {**v, "score": round(float(bm25_scores[idx]), 3)}
            scores[key] = scores.get(key, 0.0) + 0.45 / (40.0 + rank)

    # 3. Exact phrase match boost (guaranteed #1 when user quotes exact/partial verse words)
    if len(norm_query.split()) >= 2:
        for idx, (nt, nf) in enumerate(zip(norm_texts, norm_tafsirs)):
            if norm_query in nt:
                v = verses[idx]
                key = f"{v['surah_number']}:{v['ayah_number']}"
                if key not in by_key:
                    by_key[key] = {**v, "score": 1.0}
                scores[key] = scores.get(key, 0.0) + 1.0
            elif norm_query in nf:
                v = verses[idx]
                key = f"{v['surah_number']}:{v['ayah_number']}"
                if key not in by_key:
                    by_key[key] = {**v, "score": 0.95}
                scores[key] = scores.get(key, 0.0) + 0.35

    ranked_keys = sorted(scores, key=lambda k: scores[k], reverse=True)
    return [by_key[k] for k in ranked_keys[:top_k]]


if __name__ == "__main__":
    build_index()
