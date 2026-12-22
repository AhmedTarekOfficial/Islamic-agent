"""LangChain Embeddings + ChromaDB Vector Store & Knowledge Base Indexing."""

from collections import defaultdict
from pathlib import Path
import os
import threading

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from src.Agentic_system.memory import (
    DEFAULT_EMBED_MODEL,
    PROJECT_ROOT,
    get_memory,
    knowledge_collection_name,
)
from src.Agentic_system.retrival.loader import load_and_split_pdf

KNOWLEDGE_DIR = Path(os.getenv("KNOWLEDGE_DIR", str(PROJECT_ROOT / "knowledge")))

_embeddings = None
_embeddings_lock = threading.Lock()


def get_embeddings(model_name: str = DEFAULT_EMBED_MODEL) -> HuggingFaceEmbeddings:
    """Return a cached, thread-safe LangChain HuggingFaceEmbeddings model (Arabic + English)."""
    global _embeddings
    if _embeddings is None:
        with _embeddings_lock:
            if _embeddings is None:
                common = dict(
                    model_name=model_name,
                    encode_kwargs={"normalize_embeddings": True, "prompt": "passage: "},
                    query_encode_kwargs={"normalize_embeddings": True, "prompt": "query: "},
                )
                try:
                    _embeddings = HuggingFaceEmbeddings(
                        model_kwargs={"local_files_only": True}, **common
                    )
                except Exception:
                    _embeddings = HuggingFaceEmbeddings(**common)
    return _embeddings


def get_vector_store(collection_name: str) -> Chroma:
    """Connect LangChain's Chroma wrapper to an existing persistent collection."""
    return Chroma(
        client=get_memory().client,
        collection_name=collection_name,
        embedding_function=get_embeddings(),
    )


def index_knowledge_base(
    knowledge_dir: str | Path = KNOWLEDGE_DIR,
    category: str | None = None,
    force_reindex: bool = False,
) -> dict:
    """Index all PDFs inside `knowledge/<category>/` into separate ChromaDB collections."""
    root = Path(knowledge_dir)
    if not root.exists():
        return {"categories": {}}

    # Group PDFs by subfolder name (each subfolder becomes its own collection)
    books_by_category: dict[str, list[Path]] = defaultdict(list)
    for pdf in sorted(root.rglob("*.pdf")):
        rel = pdf.relative_to(root)
        cat = rel.parts[0] if len(rel.parts) > 1 else "general"
        if category is None or cat == category:
            books_by_category[cat].append(pdf)

    memory = get_memory()
    summary = {"categories": {}}

    for cat, pdf_files in books_by_category.items():
        col_name = knowledge_collection_name(cat)

        if force_reindex:
            try:
                memory.delete_collection(col_name)
            except Exception:
                pass

        # Ensure collection exists with cosine HNSW metadata
        memory.get_knowledge_collection(cat)
        already_indexed = set() if force_reindex else memory.get_indexed_files(col_name)
        store = get_vector_store(col_name)

        newly_indexed = []
        skipped = []

        for pdf in pdf_files:
            if pdf.name in already_indexed:
                skipped.append(pdf.name)
                continue

            print(f"[{cat}] Loading & splitting {pdf.name} ...")
            docs = load_and_split_pdf(pdf, category=cat)
            if not docs:
                continue

            print(f"[{cat}] Embedding & saving {len(docs)} chunks from {pdf.name} ...")
            ids = [doc.metadata["id"] for doc in docs]

            # Save in batches to stay under ChromaDB's max batch size
            for i in range(0, len(docs), 500):
                store.add_documents(docs[i : i + 500], ids=ids[i : i + 500])

            newly_indexed.append({"file_name": pdf.name, "passages": len(docs)})

        summary["categories"][cat] = {
            "collection_name": col_name,
            "total_passages": memory.get_collection(col_name).count(),
            "newly_indexed": newly_indexed,
            "skipped_already_indexed": skipped,
        }

    return summary
