"""Stage-1 Hybrid Search using LangChain (Chroma Semantic + BM25 + EnsembleRetriever)."""

import re

from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

from src.Agentic_system.Embedding import normalize_arabic
from src.Agentic_system.memory import get_memory, knowledge_collection_name
from src.Agentic_system.retrival.vector_store import get_vector_store

_TOKEN_RE = re.compile(r"[a-zA-Z0-9]+|[\u0600-\u06FF]+")
_bm25_cache: dict[str, BM25Retriever] = {}


def simple_tokenize(text: str) -> list[str]:
    """Simple bilingual (English + Arabic) tokenizer for BM25 keyword search."""
    text = normalize_arabic(text).lower()
    text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    text = text.replace("ى", "ي").replace("ة", "ه")
    return [tok for tok in _TOKEN_RE.findall(text) if len(tok) >= 2]


def get_bm25_retriever(collection_name: str, k: int = 25) -> BM25Retriever:
    """Build (and cache) a LangChain BM25Retriever from a ChromaDB collection."""
    if collection_name not in _bm25_cache:
        raw_docs = get_memory().get_all_documents(collection_name)
        lc_docs = [
            Document(
                page_content=d["text"],
                metadata={
                    "id": d["id"],
                    "book_title": d["book_title"],
                    "category": d["category"],
                    "file_name": d["file_name"],
                    "page_start": d["page_start"],
                    "page_end": d["page_end"],
                    "chunk_index": d["chunk_index"],
                },
            )
            for d in raw_docs
        ]
        _bm25_cache[collection_name] = BM25Retriever.from_documents(
            lc_docs,
            k=k,
            preprocess_func=simple_tokenize,
        )

    retriever = _bm25_cache[collection_name]
    retriever.k = k
    return retriever


def _fuse_with_rrf(
    semantic_docs: list[Document],
    keyword_docs: list[Document],
    limit: int,
) -> list[Document]:
    """Combine Semantic and Keyword document lists with Reciprocal Rank Fusion (RRF)."""
    scores: dict[str, float] = {}
    by_key: dict[str, Document] = {}

    for weight, doc_list in [(0.6, semantic_docs), (0.4, keyword_docs)]:
        for rank, doc in enumerate(doc_list, start=1):
            key = doc.metadata.get("id") or doc.page_content[:120]
            by_key[key] = doc
            scores[key] = scores.get(key, 0.0) + weight / (60.0 + rank)

    ranked_keys = sorted(scores, key=lambda k: scores[k], reverse=True)
    return [by_key[k] for k in ranked_keys[:limit]]


def hybrid_search(
    query: str,
    *,
    keywords: str | None = None,
    category: str | None = None,
    k_per_retriever: int = 18,
    max_candidates: int = 10,
) -> tuple[list[Document], list[str]]:
    """Run Semantic (Chroma) + Keyword (BM25) search across all knowledge collections."""
    memory = get_memory()
    collections = [c for c in memory.list_knowledge_collections() if c["count"] > 0]

    if category:
        target = knowledge_collection_name(category)
        collections = [
            c
            for c in collections
            if c["name"] == target or c["metadata"].get("category") == category
        ]

    if not collections:
        raise FileNotFoundError(
            "القاعدة المعرفية غير مفهرسة بعد، شغل: "
            "python -m src.Agentic_system.retrival.pipeline --index"
        )

    all_candidates: list[Document] = []
    searched_names: list[str] = []

    for col in collections:
        col_name = col["name"]
        searched_names.append(col_name)

        chroma_retriever = get_vector_store(col_name).as_retriever(
            search_kwargs={"k": k_per_retriever}
        )
        bm25_retriever = get_bm25_retriever(col_name, k=k_per_retriever)

        if keywords and keywords.strip():
            # Cross-lingual mode: semantic search on full query + BM25 on extra keywords
            semantic_docs = chroma_retriever.invoke(query)
            keyword_docs = bm25_retriever.invoke(f"{query} {keywords}")
            merged = _fuse_with_rrf(semantic_docs, keyword_docs, limit=max_candidates)
        else:
            # Standard LangChain EnsembleRetriever (60% Semantic + 40% BM25)
            ensemble = EnsembleRetriever(
                retrievers=[chroma_retriever, bm25_retriever],
                weights=[0.6, 0.4],
            )
            merged = ensemble.invoke(query)[:max_candidates]

        all_candidates.extend(merged)

    # Deduplicate across collections if multiple categories were searched
    seen: set[str] = set()
    unique_candidates: list[Document] = []
    for doc in all_candidates:
        key = doc.metadata.get("id") or doc.page_content[:120]
        if key not in seen:
            seen.add(key)
            unique_candidates.append(doc)

    return unique_candidates[:max_candidates], searched_names
