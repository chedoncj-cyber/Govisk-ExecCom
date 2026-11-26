"""
Govisk Qdrant Manager
Manages the Qdrant vector store for regulatory corpus embeddings.
Collection: "govisk-regulatory"
"""

import json
import os
from typing import Any

from dotenv import load_dotenv

load_dotenv()

try:
    from qdrant_client import QdrantClient
    from qdrant_client.http import models as qm
    _QDRANT_AVAILABLE = True
except ImportError:
    _QDRANT_AVAILABLE = False

COLLECTION = os.getenv("QDRANT_COLLECTION", "govisk-regulatory")
VECTOR_SIZE = int(os.getenv("QDRANT_VECTOR_SIZE", "1536"))  # text-embedding-3-small


def _client() -> "QdrantClient":
    if not _QDRANT_AVAILABLE:
        raise RuntimeError("qdrant-client not installed — run: pip install qdrant-client")
    url = os.getenv("QDRANT_URL")
    api_key = os.getenv("QDRANT_API_KEY")
    if url:
        return QdrantClient(url=url, api_key=api_key, timeout=30)
    return QdrantClient(":memory:")


def ensure_collection(recreate: bool = False) -> dict:
    """Create the collection if it doesn't exist (or recreate it)."""
    client = _client()
    existing = {c.name for c in client.get_collections().collections}
    if recreate and COLLECTION in existing:
        client.delete_collection(COLLECTION)
        existing.discard(COLLECTION)
    if COLLECTION not in existing:
        client.create_collection(
            collection_name=COLLECTION,
            vectors_config=qm.VectorParams(
                size=VECTOR_SIZE,
                distance=qm.Distance.COSINE,
            ),
        )
        return {"created": True, "collection": COLLECTION}
    return {"created": False, "collection": COLLECTION}


def upsert_chunks(chunks: list[dict], vectors: list[list[float]]) -> dict:
    """
    Upsert (id, vector, payload) tuples into Qdrant.
    chunks: list of CorpusChunk.to_dict() dicts
    vectors: parallel list of float lists
    """
    if not chunks:
        return {"upserted": 0}
    client = _client()
    ensure_collection()
    points = [
        qm.PointStruct(
            id=_id_to_int(c["id"]),
            vector=v,
            payload=c,
        )
        for c, v in zip(chunks, vectors)
    ]
    batch_size = 100
    total = 0
    for i in range(0, len(points), batch_size):
        client.upsert(
            collection_name=COLLECTION,
            points=points[i : i + batch_size],
        )
        total += len(points[i : i + batch_size])
    return {"upserted": total}


def search(
    query_vector: list[float],
    limit: int = 8,
    jurisdiction: str | None = None,
    region: str | None = None,
    category: str | None = None,
    report_type: str | None = None,
) -> list[dict]:
    """
    Semantic search with optional metadata filters.
    Returns list of chunk dicts with an extra '_score' key.
    """
    client = _client()
    filters: list[Any] = []
    if jurisdiction:
        filters.append(qm.FieldCondition(key="jurisdiction", match=qm.MatchValue(value=jurisdiction)))
    if region:
        filters.append(qm.FieldCondition(key="region", match=qm.MatchValue(value=region)))
    if category:
        filters.append(qm.FieldCondition(key="category", match=qm.MatchAny(any=[category])))
    if report_type:
        filters.append(qm.FieldCondition(key="tags", match=qm.MatchAny(any=[report_type])))

    qdrant_filter = qm.Filter(must=filters) if filters else None

    results = client.search(
        collection_name=COLLECTION,
        query_vector=query_vector,
        query_filter=qdrant_filter,
        limit=limit,
        with_payload=True,
    )

    out = []
    for r in results:
        payload = r.payload or {}
        payload["_score"] = r.score
        out.append(payload)
    return out


def collection_info() -> dict:
    """Return collection stats."""
    try:
        client = _client()
        info = client.get_collection(COLLECTION)
        return {
            "collection": COLLECTION,
            "vectors_count": info.vectors_count,
            "indexed_vectors_count": info.indexed_vectors_count,
            "points_count": info.points_count,
            "status": str(info.status),
        }
    except Exception as e:
        return {"error": str(e), "collection": COLLECTION}


def delete_by_jurisdiction(jurisdiction: str) -> dict:
    """Remove all points for a given jurisdiction (for re-indexing)."""
    client = _client()
    client.delete(
        collection_name=COLLECTION,
        points_selector=qm.FilterSelector(
            filter=qm.Filter(
                must=[qm.FieldCondition(key="jurisdiction", match=qm.MatchValue(value=jurisdiction))]
            )
        ),
    )
    return {"deleted_jurisdiction": jurisdiction}


def _id_to_int(hex_id: str) -> int:
    """Convert 16-char hex id to int (Qdrant requires int or UUID for point ids)."""
    return int(hex_id[:15], 16)
