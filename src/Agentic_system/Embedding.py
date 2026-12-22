"""Shared multilingual embedding & cosine-similarity utilities for the platform.

Uses `intfloat/multilingual-e5-base` (768-dim, local, cross-lingual Arabic +
English) for both Quran search and Knowledge Base Hybrid RAG, while preserving
`validate_input` for backward compatibility.
"""

from __future__ import annotations

import os
import re
from typing import Sequence

import numpy as np
from pydantic import AliasChoices, BaseModel, Field, StrictFloat, StrictInt, StrictStr, field_validator

EMBED_MODEL_NAME = os.getenv("QURAN_EMBED_MODEL", "intfloat/multilingual-e5-base")
QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "

_local_model = None
_openai_embeddings = None





def normalize_arabic(text: str) -> str:
    """Remove Arabic diacritics (tashkeel) and tatweel for consistent matching."""
    return re.sub(r"[\u064B-\u0652\u0670\u0640]", "", text).replace("ٱ", "ا")


def get_embedder(model_name: str = EMBED_MODEL_NAME):
    """Load and cache the local multilingual SentenceTransformer model."""
    global _local_model
    if _local_model is None:
        from sentence_transformers import SentenceTransformer

        try:
            _local_model = SentenceTransformer(model_name, local_files_only=True)
        except Exception:
            _local_model = SentenceTransformer(model_name)
    return _local_model


def embed_query(text: str, *, model_name: str = EMBED_MODEL_NAME) -> np.ndarray:
    """Vectorize a user query/topic into a normalized float32 embedding."""
    cleaned = normalize_arabic(text.strip())
    vector = get_embedder(model_name).encode(
        QUERY_PREFIX + cleaned,
        normalize_embeddings=True,
    )
    return np.asarray(vector, dtype=np.float32)


def embed_passages(
    texts: Sequence[str],
    *,
    batch_size: int = 32,
    show_progress: bool = False,
    model_name: str = EMBED_MODEL_NAME,
) -> np.ndarray:
    """Vectorize a batch of document passages/chunks into normalized float32 embeddings."""
    if not texts:
        return np.empty((0, 768), dtype=np.float32)
    prefixed = [PASSAGE_PREFIX + normalize_arabic(t.strip()) for t in texts]
    vectors = get_embedder(model_name).encode(
        prefixed,
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=show_progress,
    )
    return np.asarray(vectors, dtype=np.float32)


def cosine_similarity_scores(
    query_vector: np.ndarray,
    candidate_vectors: np.ndarray,
) -> np.ndarray:
    """Compute exact cosine similarity between a query vector and candidate matrix."""
    if len(candidate_vectors) == 0:
        return np.empty((0,), dtype=np.float32)
    q = np.asarray(query_vector, dtype=np.float32)
    c = np.asarray(candidate_vectors, dtype=np.float32)
    q_norm = np.linalg.norm(q)
    c_norms = np.linalg.norm(c, axis=1)
    denom = np.maximum(c_norms * max(float(q_norm), 1e-12), 1e-12)
    return (c @ q) / denom


def _get_openai_embeddings():
    global _openai_embeddings
    if _openai_embeddings is None:
        from langchain_openai import OpenAIEmbeddings

        _openai_embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    return _openai_embeddings


class validate_input(BaseModel):
    input: StrictStr | StrictInt | StrictFloat = Field(
        validation_alias=AliasChoices("question", "input")
    )

    @field_validator("input")
    @classmethod
    def check_input(cls, value: str | int | float) -> str | int | float:
        if isinstance(value, str):
            if len(value) > 2000:
                raise ValueError("السؤال أطول من الحد المسموح")
            value = value.strip()
            if not value:
                raise ValueError("السؤال مينفعش يكون فاضي")
        return value


    async def embed(self):
        if isinstance(self.input, str):
            vector = await _get_openai_embeddings().aembed_query(self.input)
            return {"embedding": vector}
        return {"number": self.input}
