"""
GovRisk RAG Engine
Retrieval-Augmented Generation over the proprietary regulatory corpus.

Usage:
    from tools.govisk_rag import govisk_rag_query
    result = govisk_rag_query(
        question="What are the CASS 7 segregation requirements?",
        jurisdiction="UK",
        report_type="cass_health_check",
    )
    # result.context  → grounding text to inject into LLM prompt
    # result.sources  → list of rule refs / URLs
    # result.score    → retrieval confidence (0-1)
"""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()

from tools.govisk_embedder import embed_query
from tools.govisk_qdrant import search, collection_info

# ---------------------------------------------------------------------------
# Report-type → regulatory category routing
# ---------------------------------------------------------------------------

REPORT_TYPE_TO_CATEGORIES: dict[str, list[str]] = {
    # CASS / UK cluster
    "cass_health_check":           ["CASS 6", "CASS 7", "custody", "reconciliation", "client assets"],
    "cass_resolution_pack":        ["CASS 10", "resolution", "client assets", "CASS 7A"],
    "client_money_segregation":    ["CASS 7", "client money", "segregation", "trust"],
    "cass_breach_log":             ["CASS", "breach", "remediation", "COOP", "COOF"],
    "cass_oversight":              ["CASS", "COOF", "oversight", "governance"],
    # Governance & control
    "grc_report":                  ["governance", "risk", "compliance", "GRC", "SM&CR"],
    "grc_panel":                   ["governance", "risk", "compliance", "board", "committee"],
    "executive_protection":        ["SM&CR", "senior manager", "conduct", "certification"],
    "physical_security_audit":     ["physical security", "operational resilience", "PS21/3"],
    # Cyber / tech
    "cyber_threat_assessment":     ["cyber", "CBEST", "PS21/3", "TLPT", "operational resilience"],
    # Intelligence
    "threat_intelligence_banking": ["fraud", "AML", "sanctions", "insider risk", "financial crime"],
    "blacklist_report":            ["FATF", "blacklist", "sanctions", "AML", "MLRO"],
    "country_risk":                ["country risk", "sanctions", "AML", "cross-border"],
    # Incident / compliance
    "fca_incident_response":       ["FCA", "incident", "breach", "72-hour", "notification"],
    "due_diligence":               ["due diligence", "fit and proper", "third party", "supplier"],
}

REGION_TO_JURISDICTION: dict[str, str] = {
    "uk":            "UK",
    "europe":        "EU",
    "north_america": "North America",
    "asia_pacific":  "Asia Pacific",
    "latin_america": "Latin America",
    "africa":        "Africa",
}


# ---------------------------------------------------------------------------
# Result container
# ---------------------------------------------------------------------------

@dataclass
class RAGResult:
    context: str = ""         # grounding text for LLM prompt
    sources: list[str] = field(default_factory=list)
    rule_refs: list[str] = field(default_factory=list)
    score: float = 0.0        # mean similarity score (0-1)
    chunk_count: int = 0
    fallback: bool = False    # True if no corpus chunks found


# ---------------------------------------------------------------------------
# Core query function
# ---------------------------------------------------------------------------

def govisk_rag_query(
    question: str,
    jurisdiction: str | None = None,
    region: str | None = None,
    report_type: str | None = None,
    top_k: int = 8,
    min_score: float = 0.30,
) -> RAGResult:
    """
    Query the GovRisk regulatory corpus using semantic search.

    Returns a RAGResult. If corpus is empty or below min_score, result.fallback=True
    and callers should proceed with Perplexity live search instead.
    """
    # Resolve jurisdiction from region if not given
    if not jurisdiction and region:
        jurisdiction = REGION_TO_JURISDICTION.get(region.lower())

    # Resolve category filter from report type
    category_hints = REPORT_TYPE_TO_CATEGORIES.get(report_type or "", [])

    try:
        qvec = embed_query(question)
    except Exception:
        return RAGResult(fallback=True)

    # Try with category filter first; fall back to jurisdiction-only if sparse
    hits = []
    for category in (category_hints[:1] if category_hints else [None]):
        hits = search(
            query_vector=qvec,
            limit=top_k,
            jurisdiction=jurisdiction,
            region=None,
            category=category,
            report_type=report_type,
        )
        if len(hits) >= 3:
            break

    if len(hits) < 3:
        hits = search(
            query_vector=qvec,
            limit=top_k,
            jurisdiction=jurisdiction,
        )

    if not hits:
        return RAGResult(fallback=True)

    # Filter by minimum score
    hits = [h for h in hits if h.get("_score", 0) >= min_score]
    if not hits:
        return RAGResult(fallback=True)

    return _build_result(hits)


def _build_result(hits: list[dict]) -> RAGResult:
    parts: list[str] = []
    sources: list[str] = []
    rule_refs: list[str] = []
    scores: list[float] = []

    for h in hits:
        rule_ref = h.get("rule_ref") or ""
        title = h.get("title") or ""
        text = h.get("text") or ""
        url = h.get("url") or ""
        jurisdiction = h.get("jurisdiction") or ""

        header = f"[{jurisdiction}] {rule_ref} — {title}".strip(" —")
        parts.append(f"{header}\n{text}")

        if rule_ref:
            rule_refs.append(rule_ref)
        if url:
            sources.append(url)
        elif rule_ref:
            sources.append(rule_ref)

        scores.append(h.get("_score", 0))

    context = "\n\n---\n\n".join(parts)
    mean_score = sum(scores) / len(scores) if scores else 0.0

    return RAGResult(
        context=context,
        sources=list(dict.fromkeys(sources)),
        rule_refs=list(dict.fromkeys(rule_refs)),
        score=round(mean_score, 3),
        chunk_count=len(hits),
        fallback=False,
    )


# ---------------------------------------------------------------------------
# Prompt builder (for injection into existing AI calls)
# ---------------------------------------------------------------------------

def build_rag_prompt_prefix(rag: RAGResult, report_type: str = "") -> str:
    """
    Build the system-prompt prefix that grounds the LLM on corpus context.
    Returns empty string if rag.fallback is True (let caller use live search).
    """
    if rag.fallback or not rag.context:
        return ""

    refs = ", ".join(rag.rule_refs[:6]) if rag.rule_refs else "corpus"
    return (
        f"## GovRisk Proprietary Corpus Context\n"
        f"The following regulatory source material was retrieved from "
        f"the GovRisk regulatory corpus (sources: {refs}). "
        f"Ground your analysis on this content. "
        f"Where the retrieved material is insufficient, supplement with your knowledge "
        f"and clearly label supplemented information as 'General Regulatory Guidance'.\n\n"
        f"{rag.context}\n\n"
        f"## Report Task"
    )


# ---------------------------------------------------------------------------
# Status helper
# ---------------------------------------------------------------------------

def rag_status() -> dict:
    """Return corpus status — used by /api/corpus-status endpoint."""
    info = collection_info()
    return {
        "qdrant": info,
        "report_types_configured": len(REPORT_TYPE_TO_CATEGORIES),
        "jurisdictions_mapped": len(REGION_TO_JURISDICTION),
    }
