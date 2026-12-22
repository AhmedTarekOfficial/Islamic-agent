"""Persistent ChromaDB vector memory for the Islamic Agentic Platform.

Provides a multi-collection ChromaDB store so different knowledge bases and
memories (Quran verses, Hadith, books, learner memory, etc.) live in separate
collections under the same persistent database directory.

Note on collection naming:
    ChromaDB strictly restricts internal collection names to ASCII
    `[a-zA-Z0-9._-]` (3-512 chars, starting/ending with alphanumeric).
    The dedicated Quran verses collection therefore uses the ASCII name
    `al_ayat_al_quraniah` with `display_name="الايات القرانيه"` stored in its
    collection metadata, and `ChromaMemory` resolves `"الايات القرانيه"` (and
    common Arabic variants) transparently to that collection.

Populate the Quran verses collection from an existing index:
    python -m src.Agentic_system.memory
"""

from __future__ import annotations

import json
import os
import re
import threading
from pathlib import Path
from typing import Any, Sequence

import chromadb
import numpy as np
from chromadb.api.models.Collection import Collection

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DB_DIR = Path(
    os.getenv("CHROMA_DB_DIR", str(PROJECT_ROOT / "data" / "chroma_db"))
)

QURAN_COLLECTION_DISPLAY_NAME = "الايات القرانيه"
QURAN_COLLECTION_NAME = os.getenv(
    "CHROMA_QURAN_COLLECTION", "al_ayat_al_quraniah"
)

# Maps human-readable / Arabic collection names to ChromaDB-compliant ASCII names.
COLLECTION_ALIASES: dict[str, str] = {
    "الايات القرانيه": QURAN_COLLECTION_NAME,
    "الآيات القرآنية": QURAN_COLLECTION_NAME,
    "الايات القرآنية": QURAN_COLLECTION_NAME,
    "الآيات القرانيه": QURAN_COLLECTION_NAME,
    "الايات_القرانيه": QURAN_COLLECTION_NAME,
    QURAN_COLLECTION_NAME: QURAN_COLLECTION_NAME,
}

DEFAULT_INDEX_DIR = PROJECT_ROOT / "data" / "quran_index"
DEFAULT_EMBEDDINGS_FILE = DEFAULT_INDEX_DIR / "embeddings.npy"
DEFAULT_VERSES_FILE = DEFAULT_INDEX_DIR / "verses.json"
DEFAULT_EMBED_MODEL = os.getenv("QURAN_EMBED_MODEL", "intfloat/multilingual-e5-base")
KNOWLEDGE_COLLECTION_PREFIX = "knowledge_"


def knowledge_collection_name(category: str) -> str:
    """Convert a knowledge subfolder name into a valid ChromaDB collection name."""
    cleaned = category.strip().lower()
    if cleaned.startswith(KNOWLEDGE_COLLECTION_PREFIX):
        slug = cleaned[len(KNOWLEDGE_COLLECTION_PREFIX) :]
    else:
        slug = cleaned
    slug = re.sub(r"[^a-z0-9._-]+", "_", slug).strip("._-")
    if not slug:
        slug = "general"
    return f"{KNOWLEDGE_COLLECTION_PREFIX}{slug}"


def resolve_collection_name(name: str) -> str:
    """Resolve an alias (e.g. Arabic display name) to a valid ChromaDB name."""
    cleaned = name.strip()
    return COLLECTION_ALIASES.get(cleaned, cleaned)


class ChromaMemory:
    """Persistent ChromaDB memory manager supporting separate collections."""

    def __init__(self, persist_dir: str | Path = CHROMA_DB_DIR) -> None:
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(self.persist_dir))

    def get_or_create_collection(
        self,
        name: str,
        *,
        display_name: str | None = None,
        metadata: dict[str, Any] | None = None,
        space: str = "cosine",
        ef_construction: int = 200,
        ef_search: int = 100,
    ) -> Collection:
        """Return an existing collection or create a new separate collection."""
        resolved_name = resolve_collection_name(name)
        col_metadata: dict[str, Any] = dict(metadata or {})
        if display_name:
            col_metadata["display_name"] = display_name
        elif resolved_name == QURAN_COLLECTION_NAME:
            col_metadata.setdefault("display_name", QURAN_COLLECTION_DISPLAY_NAME)

        return self.client.get_or_create_collection(
            name=resolved_name,
            embedding_function=None,
            configuration={
                "hnsw": {
                    "space": space,
                    "ef_construction": ef_construction,
                    "ef_search": ef_search,
                }
            },
            metadata=col_metadata or None,
        )

    def get_collection(self, name: str) -> Collection:
        """Fetch an existing collection by name or registered alias."""
        resolved_name = resolve_collection_name(name)
        return self.client.get_collection(
            name=resolved_name,
            embedding_function=None,
        )

    def list_collections(self) -> list[dict[str, Any]]:
        """List all collections with their metadata and stored item counts."""
        collections_info: list[dict[str, Any]] = []
        for col in self.client.list_collections():
            meta = col.metadata or {}
            collections_info.append(
                {
                    "name": col.name,
                    "display_name": meta.get("display_name", col.name),
                    "count": col.count(),
                    "metadata": meta,
                }
            )
        return collections_info

    def delete_collection(self, name: str) -> None:
        """Delete a collection by name or registered alias."""
        self.client.delete_collection(name=resolve_collection_name(name))

    def upsert_records(
        self,
        collection_name: str,
        *,
        ids: Sequence[str],
        embeddings: np.ndarray | Sequence[Sequence[float]],
        documents: Sequence[str],
        metadatas: Sequence[dict[str, Any]] | None = None,
        batch_size: int = 500,
        display_name: str | None = None,
        collection_metadata: dict[str, Any] | None = None,
    ) -> int:
        """Upsert pre-computed embeddings into a collection in safe batches."""
        total = len(ids)
        if not (total == len(embeddings) == len(documents)):
            raise ValueError(
                "ids, embeddings, and documents must all have the same length"
            )
        if metadatas is not None and len(metadatas) != total:
            raise ValueError("metadatas must have the same length as ids")

        collection = self.get_or_create_collection(
            collection_name,
            display_name=display_name,
            metadata=collection_metadata,
        )

        max_batch = min(batch_size, self.client.get_max_batch_size())
        for start in range(0, total, max_batch):
            end = min(start + max_batch, total)
            batch_embeddings = embeddings[start:end]
            if isinstance(batch_embeddings, np.ndarray):
                batch_embeddings = batch_embeddings.astype(np.float32).tolist()
            else:
                batch_embeddings = [
                    vec.tolist() if isinstance(vec, np.ndarray) else list(vec)
                    for vec in batch_embeddings
                ]

            kwargs: dict[str, Any] = {
                "ids": list(ids[start:end]),
                "embeddings": batch_embeddings,
                "documents": list(documents[start:end]),
            }
            if metadatas is not None:
                kwargs["metadatas"] = list(metadatas[start:end])

            collection.upsert(**kwargs)

        return collection.count()

    def query_embeddings(
        self,
        collection_name: str,
        query_embedding: np.ndarray | Sequence[float],
        *,
        top_k: int = 5,
        where: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Query a collection by embedding vector and return scored matches."""
        collection = self.get_collection(collection_name)
        count = collection.count()
        if count == 0:
            return []

        vector = (
            query_embedding.astype(np.float32).tolist()
            if isinstance(query_embedding, np.ndarray)
            else list(query_embedding)
        )

        query_kwargs: dict[str, Any] = {
            "query_embeddings": [vector],
            "n_results": min(top_k, count),
            "include": ["documents", "metadatas", "distances"],
        }
        if where:
            query_kwargs["where"] = where

        result = collection.query(**query_kwargs)
        ids = result["ids"][0] if result.get("ids") else []
        docs = result["documents"][0] if result.get("documents") else []
        metas = result["metadatas"][0] if result.get("metadatas") else []
        distances = result["distances"][0] if result.get("distances") else []

        matches: list[dict[str, Any]] = []
        for item_id, doc, meta, dist in zip(ids, docs, metas, distances):
            matches.append(
                {
                    "id": item_id,
                    "document": doc,
                    "metadata": meta or {},
                    "distance": float(dist),
                    "score": round(1.0 - float(dist), 3),
                }
            )
        return matches

    # ------------------------------------------------------------------
    # Dedicated Quran verses collection ("الايات القرانيه")
    # ------------------------------------------------------------------

    def get_quran_collection(
        self, model_name: str = DEFAULT_EMBED_MODEL
    ) -> Collection:
        """Return (or create) the separate Quran verses collection."""
        return self.get_or_create_collection(
            QURAN_COLLECTION_NAME,
            display_name=QURAN_COLLECTION_DISPLAY_NAME,
            metadata={
                "display_name": QURAN_COLLECTION_DISPLAY_NAME,
                "description": "Pre-computed embeddings for all 6,236 Quran verses with Tafsir al-Muyassar",
                "embedding_model": model_name,
            },
        )

    def save_quran_embeddings(
        self,
        verses: Sequence[dict[str, Any]],
        embeddings: np.ndarray | Sequence[Sequence[float]],
        *,
        model_name: str = DEFAULT_EMBED_MODEL,
        batch_size: int = 500,
    ) -> int:
        """Save all Quran verse embeddings into the separate Quran collection."""
        if len(verses) != len(embeddings):
            raise ValueError(
                f"Verse count ({len(verses)}) does not match embedding count ({len(embeddings)})"
            )

        ids: list[str] = []
        documents: list[str] = []
        metadatas: list[dict[str, Any]] = []

        for verse in verses:
            surah_num = int(verse["surah_number"])
            ayah_num = int(verse["ayah_number"])
            text = str(verse["text"]).lstrip("\ufeff")
            tafsir = str(verse["tafsir_muyassar"])

            ids.append(f"{surah_num}:{ayah_num}")
            documents.append(f"{text}\nالتفسير: {tafsir}")
            metadatas.append(
                {
                    "surah_number": surah_num,
                    "surah_name": str(verse["surah_name"]),
                    "ayah_number": ayah_num,
                    "text": text,
                    "tafsir_muyassar": tafsir,
                    "juz": int(verse["juz"]),
                    "page": int(verse["page"]),
                }
            )

        return self.upsert_records(
            QURAN_COLLECTION_NAME,
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            batch_size=batch_size,
            display_name=QURAN_COLLECTION_DISPLAY_NAME,
            collection_metadata={
                "display_name": QURAN_COLLECTION_DISPLAY_NAME,
                "description": "Pre-computed embeddings for all 6,236 Quran verses with Tafsir al-Muyassar",
                "embedding_model": model_name,
            },
        )

    def import_quran_index(
        self,
        embeddings_file: str | Path = DEFAULT_EMBEDDINGS_FILE,
        verses_file: str | Path = DEFAULT_VERSES_FILE,
        *,
        model_name: str = DEFAULT_EMBED_MODEL,
        batch_size: int = 500,
    ) -> int:
        """Load pre-computed `.npy`/`.json` Quran embeddings and store them in ChromaDB."""
        emb_path = Path(embeddings_file)
        verses_path = Path(verses_file)
        if not emb_path.exists() or not verses_path.exists():
            raise FileNotFoundError(
                f"Quran index files not found in {emb_path.parent}"
            )

        embeddings = np.load(emb_path)
        verses = json.loads(verses_path.read_text(encoding="utf-8"))
        return self.save_quran_embeddings(
            verses,
            embeddings,
            model_name=model_name,
            batch_size=batch_size,
        )

    def search_quran(
        self,
        query_embedding: np.ndarray | Sequence[float],
        *,
        top_k: int = 5,
        where: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Search the Quran verses collection and return verse dictionaries."""
        matches = self.query_embeddings(
            QURAN_COLLECTION_NAME,
            query_embedding,
            top_k=top_k,
            where=where,
        )
        results: list[dict[str, Any]] = []
        for match in matches:
            meta = match["metadata"]
            results.append(
                {
                    "surah_number": meta["surah_number"],
                    "surah_name": meta["surah_name"],
                    "ayah_number": meta["ayah_number"],
                    "text": meta["text"],
                    "tafsir_muyassar": meta["tafsir_muyassar"],
                    "juz": meta["juz"],
                    "page": meta["page"],
                    "score": match["score"],
                }
            )
        return results

    # ------------------------------------------------------------------
    # Knowledge-base book collections (separate collection per category)
    # ------------------------------------------------------------------

    def get_knowledge_collection(
        self,
        category: str,
        *,
        display_name: str | None = None,
        model_name: str = DEFAULT_EMBED_MODEL,
    ) -> Collection:
        """Return (or create) a separate collection for a knowledge-base category."""
        col_name = knowledge_collection_name(category)
        return self.get_or_create_collection(
            col_name,
            display_name=display_name or category,
            metadata={
                "kind": "knowledge_books",
                "category": category,
                "display_name": display_name or category,
                "embedding_model": model_name,
            },
        )

    def list_knowledge_collections(self) -> list[dict[str, Any]]:
        """List all knowledge-base collections (excluding the Quran collection)."""
        return [
            col
            for col in self.list_collections()
            if col["metadata"].get("kind") == "knowledge_books"
            or col["name"].startswith(KNOWLEDGE_COLLECTION_PREFIX)
        ]

    def get_indexed_files(self, collection_name: str) -> set[str]:
        """Return the set of `file_name` values already indexed in a collection."""
        try:
            col = self.get_collection(collection_name)
        except Exception:
            return set()
        if col.count() == 0:
            return set()
        data = col.get(include=["metadatas"])
        files: set[str] = set()
        for meta in data.get("metadatas") or []:
            if meta and meta.get("file_name"):
                files.add(str(meta["file_name"]))
        return files

    def save_knowledge_documents(
        self,
        category: str,
        documents: Sequence[dict[str, Any]],
        embeddings: np.ndarray | Sequence[Sequence[float]],
        *,
        model_name: str = DEFAULT_EMBED_MODEL,
        batch_size: int = 500,
    ) -> int:
        """Persist chunked knowledge-base book passages into a category collection."""
        col_name = knowledge_collection_name(category)
        ids = [str(doc["id"]) for doc in documents]
        texts = [str(doc["text"]) for doc in documents]
        metadatas = [
            {
                "book_title": str(doc["book_title"]),
                "category": str(doc["category"]),
                "file_name": str(doc["file_name"]),
                "page_start": int(doc["page_start"]),
                "page_end": int(doc["page_end"]),
                "chunk_index": int(doc["chunk_index"]),
            }
            for doc in documents
        ]
        return self.upsert_records(
            col_name,
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            batch_size=batch_size,
            display_name=category,
            collection_metadata={
                "kind": "knowledge_books",
                "category": category,
                "display_name": category,
                "embedding_model": model_name,
            },
        )

    def get_all_documents(self, collection_name: str) -> list[dict[str, Any]]:
        """Fetch all documents + metadata stored in a collection."""
        col = self.get_collection(collection_name)
        if col.count() == 0:
            return []
        data = col.get(include=["documents", "metadatas"])
        docs: list[dict[str, Any]] = []
        for item_id, text, meta in zip(
            data.get("ids") or [],
            data.get("documents") or [],
            data.get("metadatas") or [],
        ):
            m = meta or {}
            docs.append(
                {
                    "id": item_id,
                    "text": text or "",
                    "book_title": m.get("book_title", ""),
                    "category": m.get("category", ""),
                    "file_name": m.get("file_name", ""),
                    "page_start": m.get("page_start", 0),
                    "page_end": m.get("page_end", 0),
                    "chunk_index": m.get("chunk_index", 0),
                }
            )
        return docs


_memory: ChromaMemory | None = None
_memory_lock = threading.Lock()


def get_memory(persist_dir: str | Path = CHROMA_DB_DIR) -> ChromaMemory:
    """Return a cached, thread-safe ChromaMemory instance for the configured directory."""
    global _memory
    target = Path(persist_dir)
    if _memory is None or _memory.persist_dir != target:
        with _memory_lock:
            if _memory is None or _memory.persist_dir != target:
                _memory = ChromaMemory(persist_dir=target)
    return _memory


if __name__ == "__main__":
    mem = get_memory()
    count = mem.import_quran_index()
    col = mem.get_quran_collection()
    print(
        f"Saved {count} Quran verses to ChromaDB at {mem.persist_dir}\n"
        f"Collection name: {col.name}\n"
        f"Display name: {(col.metadata or {}).get('display_name')}"
    )
