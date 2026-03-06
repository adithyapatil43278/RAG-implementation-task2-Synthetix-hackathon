from __future__ import annotations

from functools import lru_cache
from typing import List, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """
    Lazily load and cache the sentence-transformers model.
    """
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def embed_texts(texts: List[str]) -> np.ndarray:
    """
    Embed a list of texts into a 2D numpy array of shape (n_texts, dim).
    """
    model = get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    # Normalize for cosine similarity with FAISS inner product index
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-10
    return embeddings / norms


def build_faiss_index(embeddings: np.ndarray) -> Tuple[faiss.IndexFlatIP, int]:
    """
    Build an in-memory FAISS index for cosine similarity search
    using inner product on L2-normalized vectors.
    """
    if embeddings.ndim != 2:
        raise ValueError("Embeddings must be a 2D array")

    n_vectors, dim = embeddings.shape
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings.astype("float32"))
    return index, dim


def search_index(
    index: faiss.IndexFlatIP, query_embeddings: np.ndarray, top_k: int = 5
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Search the FAISS index and return (scores, indices).
    Scores are cosine similarities in [-1, 1].
    """
    if query_embeddings.ndim == 1:
        query_embeddings = query_embeddings[None, :]
    scores, indices = index.search(query_embeddings.astype("float32"), top_k)
    return scores, indices

