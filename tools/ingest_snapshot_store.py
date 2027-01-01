"""
GovRisk — Ingest Snapshot Store & Platform Error Log

Every corpus ingest (Audit + Intelligence + Regional) writes a snapshot record
capturing: source name, URL, record count, sample results, and status.

All platform errors (API keys, tokens, credits, scraper failures, auth errors)
are logged here for the Admin Error Box.

Storage: .tmp/ingest_snapshots.jsonl  (append-only, one JSON object per line)
         .tmp/platform_errors.jsonl   (append-only, one JSON object per line)
"""
from __future__ import annotations
import json
import os
import sys
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

_BASE = Path(__file__).parent.parent
_TMP  = Path(os.getenv("DATA_DIR", str(_BASE / ".tmp")))
_TMP.mkdir(parents=True, exist_ok=True)

_SNAPSHOT_FILE = _TMP / "ingest_snapshots.jsonl"
_ERRORS_FILE   = _TMP / "platform_errors.jsonl"

_lock = threading.Lock()

_SOURCE_URLS: dict[str, str] = {
    # Audit Corpus
    "companies_house":   "https://developer-specs.company-information.service.gov.uk/companies-house-public-data-api/reference",
    "sec_edgar":         "https://www.sec.gov/cgi-bin/browse-edgar",
    "pcaob":             "https://pcaobus.org/Registration/Firms",
    "fca_notices":       "https://www.fca.org.uk/news/final-notices",
    # Intel Corpus
    "sanctions":         "https://www.gov.uk/government/collections/financial-sanctions-regime-specific-consolidated-lists-and-releases",
    "cisa":              "https://www.cisa.gov/known-exploited-vulnerabilities-catalog",
    "ico":               "https://ico.org.uk/action-weve-taken/enforcement/",
    "fca_policy":        "https://www.fca.org.uk/publications/consultation-papers",
    "fca_register":      "https://register.fca.org.uk/",
    "gleif":             "https://api.gleif.org/api/v1/lei-records",
    "basel":             "https://index.baselgovernance.org/",
    "opencorporates":    "https://opencorporates.com/",
    # Regional
    "regional":          "Multiple — SEC/ESMA/MAS/ASIC/SFC/SEBI/DFSA/FSCA/CVM/CIMA",
    "north_america":     "https://www.sec.gov/rss/litigation/litreleases.xml",
    "europe":            "https://www.eba.europa.eu / https://www.esma.europa.eu / https://www.bafin.de",
    "asia_pacific":      "https://www.mas.gov.sg / https://asic.gov.au / https://apps.sfc.hk",
    "middle_east":       "https://www.dfsa.ae / https://www.fsra.ae / https://cma.org.sa",
    "africa":            "https://www.fsca.co.za / https://www.cbn.gov.ng / https://www.cma.or.ke",
    "latam":             "https://www.gov.br/cvm / https://www.superfinanciera.gov.co / https://www.cmfchile.cl",
    "offshore":          "https://www.cima.ky / https://www.bma.bm / https://www.bvifsc.vg",
}


def record_ingest(source: str, records: int, sample: list[dict] | None = None,
                  status: str = "success", error: str = "") -> None:
    source_url = _SOURCE_URLS.get(source, "")
    # Fetch a live snippet from the source URL as proof-of-data
    source_proof: dict = {}
    if source_url and "Multiple" not in source_url and source_url.startswith("http"):
        try:
            sys.path.insert(0, str(Path(__file__).parent))
            from source_snippet import fetch_snippet
            source_proof = fetch_snippet(source_url, max_chars=400, timeout=10)
        except Exception:
            pass
    entry = {
        "ts":           datetime.utcnow().isoformat() + "Z",
        "source":       source,
        "source_url":   source_url,
        "source_proof": source_proof,  # {title, snippet, fetched_at, error}
        "records":      records,
        "sample":       (sample or [])[:3],
        "status":       status,
        "error":        error,
        "type":         "ingest_snapshot",
    }
    with _lock:
        with _SNAPSHOT_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")


def record_error(category: str, service: str, message: str,
                 severity: str = "ERROR", auto: bool = False) -> None:
    """
    category: api_key | token | credits | scraper | network | auth | system
    service:  e.g. OPENAI, PERPLEXITY, CH_API, SEC_RSS, ANTHROPIC, GROQ
    """
    entry = {
        "ts":       datetime.utcnow().isoformat() + "Z",
        "category": category,
        "service":  service,
        "message":  message,
        "severity": severity,
        "auto":     auto,
        "resolved": False,
        "type":     "platform_error",
    }
    with _lock:
        with _ERRORS_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")


def get_snapshots(limit: int = 100) -> list[dict]:
    if not _SNAPSHOT_FILE.exists():
        return []
    lines = _SNAPSHOT_FILE.read_text(encoding="utf-8").strip().splitlines()
    out = []
    for line in reversed(lines):
        try: out.append(json.loads(line))
        except: pass
        if limit and len(out) >= limit: break
    return out


def get_errors(include_resolved: bool = False, limit: int = 200) -> list[dict]:
    if not _ERRORS_FILE.exists():
        return []
    lines = _ERRORS_FILE.read_text(encoding="utf-8").strip().splitlines()
    out = []
    for line in reversed(lines):
        try:
            e = json.loads(line)
            if include_resolved or not e.get("resolved"):
                out.append(e)
        except: pass
        if limit and len(out) >= limit: break
    return out


def resolve_error(ts: str) -> bool:
    if not _ERRORS_FILE.exists():
        return False
    lines = _ERRORS_FILE.read_text(encoding="utf-8").strip().splitlines()
    new_lines = []
    matched = False
    for line in lines:
        try:
            e = json.loads(line)
            if e.get("ts") == ts:
                e["resolved"] = True
                matched = True
            new_lines.append(json.dumps(e))
        except:
            new_lines.append(line)
    if matched:
        with _lock:
            _ERRORS_FILE.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    return matched


def get_error_summary() -> dict:
    errors = get_errors(include_resolved=False)
    cats: dict[str, int] = {}
    for e in errors:
        cats[e.get("category", "unknown")] = cats.get(e.get("category","unknown"), 0) + 1
    return {
        "total_unresolved": len(errors),
        "by_category": cats,
        "latest": errors[:5],
    }
