"""Main Hybrid RAG Pipeline connecting all 5 steps + simple CLI.

Index books inside `knowledge/`:
    python -m src.Agentic_system.retrival.pipeline --index

Test a Hybrid RAG query:
    python -m src.Agentic_system.retrival.pipeline --query "problem of evil"
"""

import argparse
import json

from src.Agentic_system.retrival.augmentation import build_augmented_context
from src.Agentic_system.retrival.hybrid_search import hybrid_search
from src.Agentic_system.retrival.reranker import (
    DEFAULT_MIN_HYBRID_SCORE,
    chunk_and_rerank,
)
from src.Agentic_system.retrival.vector_store import index_knowledge_base


def retrieve_and_augment(
    query: str,
    *,
    keywords: str | None = None,
    category: str | None = None,
    top_k: int = 10,
    min_score: float = DEFAULT_MIN_HYBRID_SCORE,
) -> dict:
    """Run the full 5-step Hybrid RAG pipeline and return Top-K results + LLM context."""
    query = query.strip()
    if not query:
        raise ValueError("السؤال مينفعش يكون فاضي")

    # Steps 1 & 2: Vectorize query & run Hybrid Search (Chroma Semantic + BM25)
    candidates, collections = hybrid_search(
        query,
        keywords=keywords,
        category=category,
    )

    # Steps 3 & 4: Dynamic chunking + exact Cosine Similarity Top-10 ranking + relevance cutoff
    results, fine_chunks_count = chunk_and_rerank(
        query,
        candidates,
        keywords=keywords,
        top_k=top_k,
        min_score=min_score,
    )

    # Step 5: Format context for LLM Augmentation
    augmented_context = build_augmented_context(query, results)

    return {
        "query": query,
        "keywords": keywords or "",
        "collections_searched": collections,
        "stage1_candidates_count": len(candidates),
        "fine_chunks_evaluated": fine_chunks_count,
        "results": results,
        "augmented_context": augmented_context,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Hybrid RAG Pipeline CLI")
    parser.add_argument("--index", action="store_true", help="Index PDFs in knowledge/")
    parser.add_argument("--force", action="store_true", help="Force full re-indexing")
    parser.add_argument("--category", type=str, default=None, help="Filter by subfolder")
    parser.add_argument("--query", type=str, default=None, help="Search query")
    parser.add_argument("--keywords", type=str, default=None, help="Extra keywords")
    parser.add_argument("--top-k", type=int, default=10, help="Top-K results (default 10)")
    args = parser.parse_args()

    if args.index:
        summary = index_knowledge_base(category=args.category, force_reindex=args.force)
        print(json.dumps(summary, ensure_ascii=False, indent=2))

    if args.query:
        out = retrieve_and_augment(
            args.query,
            keywords=args.keywords,
            category=args.category,
            top_k=args.top_k,
        )
        print(
            f"\nQuery: {out['query']}\n"
            f"Stage-1 candidates: {out['stage1_candidates_count']} | "
            f"Fine chunks: {out['fine_chunks_evaluated']} | "
            f"Top results: {len(out['results'])}\n"
        )
        for r in out["results"]:
            snippet = r["text"].replace("\n", " ")[:120]
            print(
                f"#{r['rank']:02d} | cos={r['cosine_similarity']:.3f} "
                f"kw={r['keyword_score']:.3f} score={r['hybrid_score']:.3f} | "
                f"{r['book_title']} (p.{r['page_start']}): {snippet}..."
            )


if __name__ == "__main__":
    main()
