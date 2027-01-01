"""
GovRisk Embedder
Generates embeddings for regulatory text using OpenAI text-embedding-3-small.
Falls back to sentence-transformers (all-MiniLM-L6-v2) if OpenAI is unavailable.
"""

import os
import time
from typing import Literal

from dotenv import load_dotenv

load_dotenv()

_OPENAI_AVAILABLE = False
_ST_AVAILABLE = False

try:
    from openai import OpenAI as _OpenAI
    _OPENAI_AVAILABLE = True
except ImportError:
    pass

try:
    from sentence_transformers import SentenceTransformer as _ST
    _ST_AVAILABLE = True
except ImportError:
    pass

_openai_client = None
_st_model = None

OPENAI_MODEL = "text-embedding-3-small"
ST_MODEL = os.getenv("GOVISK_ST_MODEL", "all-MiniLM-L6-v2")
VECTOR_SIZE = 1536  # text-embedding-3-small output


def _get_openai():
    global _openai_client
    if _openai_client is None:
        _openai_client = _OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return _openai_client


def _get_st():
    global _st_model
    if _st_model is None:
        _st_model = _ST(ST_MODEL)
    return _st_model


def embed_texts(
    texts: list[str],
    backend: Literal["openai", "st", "auto"] = "auto",
    batch_size: int = 100,
) -> list[list[float]]:
    """
    Embed a list of texts. Returns parallel list of float vectors.
    backend='auto' tries OpenAI first, falls back to sentence-transformers.
    """
    if not texts:
        return []

    use_openai = (backend == "openai") or (backend == "auto" and _OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY"))

    if use_openai:
        return _embed_openai(texts, batch_size)
    elif _ST_AVAILABLE:
        return _embed_st(texts)
    else:
        raise RuntimeError(
            "No embedding backend available. "
            "Install openai or sentence-transformers."
        )


def embed_query(query: str) -> list[float]:
    """Embed a single query string — always returns a 1-element list[0]."""
    return embed_texts([query])[0]


def _embed_openai(texts: list[str], batch_size: int) -> list[list[float]]:
    client = _get_openai()
    results: list[list[float]] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        for attempt in range(3):
            try:
                resp = client.embeddings.create(
                    model=OPENAI_MODEL,
                    input=batch,
                    encoding_format="float",
                )
                results.extend([e.embedding for e in resp.data])
                break
            except Exception as e:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
    return results


def _embed_st(texts: list[str]) -> list[list[float]]:
    model = _get_st()
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
    return [e.tolist() for e in embeddings]


def embedding_dim() -> int:
    """Return the vector dimension for the active model."""
    if _OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY"):
        return VECTOR_SIZE
    if _ST_AVAILABLE:
        return _get_st().get_sentence_embedding_dimension()
    return VECTOR_SIZE
