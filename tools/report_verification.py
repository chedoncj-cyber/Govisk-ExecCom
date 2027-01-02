"""
report_verification.py — cite-or-omit grounding + verification for GovRisk report
intelligence, applied at the single shared choke point (report_base.run_
perplexity_scan) so every report type and region is covered.

The RAG corpus result is grounded by construction (it carries citations + rule
refs). The risk is the LIVE web-scan summaries: a provider can assert a figure,
date or enforcement action with no source. This module verifies each live result
and marks its confidence so unsupported claims are never presented as settled
fact in a compliance report:

  - factual claims (money / %, dates, proper-noun assertions) are counted;
  - a result is HIGH confidence if it carries real citations (web-search
    providers return them), MEDIUM if uncited but corroborated by our own trusted
    Data Caucus, LOW if it makes factual claims with neither;
  - LOW-confidence summaries get a visible caveat prepended (cite-or-omit: the
    claim is shown but explicitly marked unverified rather than silently trusted
    or silently dropped — the right call for a compliance artefact).

Deterministic, no extra LLM cost. Cross-corroboration uses caucus_db.context_for.
"""
from __future__ import annotations

import os
import re
import sys

_URL_RE = re.compile(r"https?://[^\s)>\]]+", re.IGNORECASE)
_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
_MONEY_RE = re.compile(r"[£$€]\s?\d|\b\d+(?:\.\d+)?\s?(?:%|bps|million|billion|bn|m)\b", re.IGNORECASE)
_PROPER_RE = re.compile(r"\b[A-Z][a-zA-Z&]+(?:\s+[A-Z][a-zA-Z&]+){1,4}\b")

_CAVEAT = ("⚠ Unverified (no cited source and not corroborated by the GovRisk "
           "corpus) — confirm before relying on the specifics below. ")


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text or "") if s.strip()]


def _is_factual(s: str) -> bool:
    return bool(_MONEY_RE.search(s) or _YEAR_RE.search(s)
                or (len(_PROPER_RE.findall(s)) >= 1 and len(s) > 40))


def _caucus_corroborates(text: str) -> bool:
    """True if our own trusted Data Caucus has material on this summary's topic."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import caucus_db
        # key terms = the longer proper nouns / distinctive tokens
        terms = sorted(set(_PROPER_RE.findall(text or "")), key=len, reverse=True)[:4]
        query = " ".join(terms) or (text or "")[:120]
        ctx = caucus_db.context_for(query, limit=4)
        return bool(ctx and ctx.strip())
    except Exception:
        return False


def verify_text(text: str, citations: list | None = None) -> dict:
    """Assess one summary: factual-claim count, whether it's sourced/corroborated,
    and a confidence tier with a human-readable note."""
    text = text or ""
    citations = [c for c in (citations or []) if str(c).strip()]
    url_count = len(set(_URL_RE.findall(text))) + len(citations)
    factual = [s for s in _sentences(text) if _is_factual(s)]

    if not factual:
        return {"factual_claims": 0, "has_sources": bool(url_count),
                "corroborated": False, "confidence": "high",
                "note": "no specific factual claims to verify"}

    if url_count:
        return {"factual_claims": len(factual), "has_sources": True,
                "corroborated": False, "confidence": "high",
                "note": f"{url_count} source(s) cited for {len(factual)} factual claim(s)"}

    if _caucus_corroborates(text):
        return {"factual_claims": len(factual), "has_sources": False,
                "corroborated": True, "confidence": "medium",
                "note": "uncited but corroborated by the GovRisk Data Caucus"}

    return {"factual_claims": len(factual), "has_sources": False,
            "corroborated": False, "confidence": "low",
            "note": f"{len(factual)} factual claim(s) with no cited source and no corpus corroboration"}


def verify_scan_results(results: dict) -> dict:
    """Annotate each scan result with a `_verification` block and prepend a caveat
    to LOW-confidence live summaries. Returns the same dict (mutated) plus a
    `__verification_summary__` entry. The RAG corpus result is trusted as-is."""
    if not isinstance(results, dict):
        return results
    tiers = {"high": 0, "medium": 0, "low": 0}
    for key, res in list(results.items()):
        if not isinstance(res, dict) or key == "__verification_summary__":
            continue
        if key == "__govisk_corpus__":
            res["_verification"] = {"confidence": "high", "note": "GovRisk proprietary corpus (grounded)"}
            tiers["high"] += 1
            continue
        v = verify_text(res.get("summary", ""), res.get("citations"))
        res["_verification"] = v
        tiers[v["confidence"]] = tiers.get(v["confidence"], 0) + 1
        if v["confidence"] == "low":
            res["summary"] = _CAVEAT + (res.get("summary") or "")
            res["_unverified"] = True
    total = sum(tiers.values()) or 1
    results["__verification_summary__"] = {
        "tiers": tiers,
        "verified_ratio": round((tiers["high"] + tiers["medium"]) / total, 3),
        "note": "grounding/verification applied to live intelligence scan results",
    }
    return results


if __name__ == "__main__":
    demo = {
        "__govisk_corpus__": {"summary": "CASS 7 reconciliation...", "citations": ["FCA Handbook CASS 7"]},
        "fca_live": {"summary": "In 2027 the FCA fined a firm £12m for CASS breaches.",
                     "citations": ["https://www.fca.org.uk/news/x"]},
        "rumour": {"summary": "A major UK bank lost £40 million to deepfake fraud last week.", "citations": []},
    }
    out = verify_scan_results(demo)
    import json
    print(json.dumps({k: v.get("_verification", v) for k, v in out.items()}, indent=2))
