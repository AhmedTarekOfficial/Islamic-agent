"""Stage 3 & 4: Dynamic Chunking + Cosine Similarity Re-ranking for Top-10 results."""

from collections import Counter
import os

import numpy as np
from langchain_core.documents import Document

from src.Agentic_system.Embedding import cosine_similarity_scores
from src.Agentic_system.retrival.hybrid_search import simple_tokenize
from src.Agentic_system.retrival.loader import split_large_documents
from src.Agentic_system.retrival.vector_store import get_embeddings

# Calibrated defaults for intfloat/multilingual-e5-base (where unrelated pairs
# typically score ~0.70-0.75 and relevant pairs score >= 0.76-0.88+).
DEFAULT_MIN_HYBRID_SCORE = float(os.getenv("RAG_MIN_SCORE", "0.76"))
DEFAULT_MAX_SCORE_DROP = float(os.getenv("RAG_MAX_SCORE_DROP", "0.08"))


def _keyword_match_score(lexical_query: str, text: str) -> float:
    """Fraction of query/keyword terms that appear inside a chunk."""
    q_tokens = set(simple_tokenize(lexical_query))
    if not q_tokens:
        return 0.0
    doc_tokens = set(simple_tokenize(text))
    if not doc_tokens:
        return 0.0
    return len(q_tokens & doc_tokens) / len(q_tokens)


def _is_near_duplicate(text_a: str, text_b: str) -> bool:
    """Avoid returning two almost-identical overlapping chunks."""
    a = set(simple_tokenize(text_a))
    b = set(simple_tokenize(text_b))
    if not a or not b:
        return False
    return (len(a & b) / len(a | b)) > 0.72


def chunk_and_rerank(
    query: str,
    candidates: list[Document],
    *,
    keywords: str | None = None,
    top_k: int = 10,
    fine_chunk_size: int = 550,
    fine_overlap: int = 100,
    rechunk_threshold: int = 650,
    min_score: float = DEFAULT_MIN_HYBRID_SCORE,
    max_score_drop: float = DEFAULT_MAX_SCORE_DROP,
) -> tuple[list[dict], int]:
    """Split large candidates, score with Cosine Similarity, and return Top-K ranked."""
    if not candidates:
        return [], 0

    # Step 3: Dynamic chunking for large documents
    chunks = split_large_documents(
        candidates,
        chunk_size=fine_chunk_size,
        chunk_overlap=fine_overlap,
        size_threshold=rechunk_threshold,
    )
    if not chunks:
        return [], 0

    # Step 4: Embed query + chunks and compute exact Cosine Similarity
    embeddings = get_embeddings()
    query_vec = np.asarray(embeddings.embed_query(query), dtype=np.float32)
    chunk_vecs = np.asarray(
        embeddings.embed_documents([c.page_content for c in chunks]),
        dtype=np.float32,
    )
    cos_scores = cosine_similarity_scores(query_vec, chunk_vecs)

    lexical_query = keywords.strip() if (keywords and keywords.strip()) else query

    scored: list[dict] = []
    for chunk, cos_val in zip(chunks, cos_scores):
        cos_score = float(cos_val)
        kw_score = _keyword_match_score(lexical_query, chunk.page_content)
        # Cosine similarity is the base score; exact keyword matches add a boost
        final_score = min(1.0, cos_score + 0.10 * kw_score)

        meta = chunk.metadata
        scored.append(
            {
                "book_title": meta.get("book_title", ""),
                "category": meta.get("category", ""),
                "file_name": meta.get("file_name", ""),
                "page_start": meta.get("page_start", 0),
                "page_end": meta.get("page_end", 0),
                "text": chunk.page_content,
                "was_rechunked": bool(meta.get("was_rechunked", False)),
                "cosine_similarity": round(cos_score, 4),
                "keyword_score": round(kw_score, 4),
                "hybrid_score": round(final_score, 4),
            }
        )

    # Rank descending by final score
    scored.sort(key=lambda item: item["hybrid_score"], reverse=True)

    # Filter out low-relevance chunks using both an absolute floor (min_score)
    # and a relative margin from the top match (max_score_drop).
    best_score = scored[0]["hybrid_score"] if scored else 0.0
    effective_cutoff = max(min_score, best_score - max_score_drop) if best_score >= min_score else min_score

    # Keep Top-K diverse, non-duplicate chunks above the relevance cutoff (max 2 per page)
    top_results: list[dict] = []
    page_counts: Counter[tuple[str, int]] = Counter()

    for item in scored:
        if len(top_results) >= top_k:
            break
        if item["hybrid_score"] < effective_cutoff:
            break
        page_key = (item["file_name"], int(item["page_start"]))
        if page_counts[page_key] >= 2:
            continue
        if any(
            r["file_name"] == item["file_name"]
            and _is_near_duplicate(r["text"], item["text"])
            for r in top_results
        ):
            continue
        page_counts[page_key] += 1
        top_results.append({"rank": len(top_results) + 1, **item})

    return top_results, len(chunks)
