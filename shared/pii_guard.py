"""
PII Guard — detection, masking, audit trail, and access control decorator.

Usage:
    from pii_guard import redact, redact_dict, detect_pii, audit_pii_access, PIIAuditLog
"""

import hashlib
import hmac
import json
import os
import re
import threading
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path
from typing import Any, Dict, List, Optional, Union


# ── PII Patterns ──────────────────────────────────────────────────────────────

_PATTERNS: Dict[str, re.Pattern] = {
    "email":      re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"),
    "uk_phone":   re.compile(r"\b(?:0|\+44)\s?[1-9]\d{3}\s?\d{6}\b"),
    "intl_phone": re.compile(r"\+\d{1,3}[\s\-]?\(?\d{1,4}\)?[\s\-]?\d{6,14}\b"),
    # FCA FRNs are 6-7 digits; negative lookbehind/ahead avoids matching dates,
    # monetary values (preceded by £/$), and long account numbers (8+ digits).
    "frn":        re.compile(r"(?<![/\-£$€,])\b\d{6,7}\b(?![/\-\d])"),
    "iban":       re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{4,30}\b"),
    "sort_code":  re.compile(r"\b\d{2}[-\s]?\d{2}[-\s]?\d{2}\b"),
    "nino":       re.compile(r"\b[A-CEGHJ-PR-TW-Z]{2}\d{6}[ABCD]\b", re.IGNORECASE),
    "dob":        re.compile(r"\b\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4}\b"),
    "postcode":   re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b", re.IGNORECASE),
    "ip_address": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
}

# Field names that are always treated as PII regardless of content
PII_FIELDS = frozenset({
    "firm_name", "frn", "fca_frn_or_irn", "name", "email", "phone",
    "address", "postcode", "account_number", "sort_code", "dob",
    "national_insurance", "nino", "recipient", "trader_id", "account_id",
    "client_name", "coof_individual_name", "contact_email", "bodie_ref",
    "ip", "ip_address", "user_agent",
})


# ── Detection & Masking ───────────────────────────────────────────────────────

def detect_pii(text: str) -> List[Dict[str, Any]]:
    """Return all PII matches found in text as list of {type, match, start, end}."""
    findings = []
    for ptype, pattern in _PATTERNS.items():
        for m in pattern.finditer(str(text)):
            findings.append({
                "type":  ptype,
                "match": m.group(),
                "start": m.start(),
                "end":   m.end(),
            })
    return findings


def redact(text: str) -> str:
    """Replace all detected PII in a string with [REDACTED:type] tokens."""
    result = str(text)
    for ptype, pattern in _PATTERNS.items():
        result = pattern.sub(f"[REDACTED:{ptype}]", result)
    return result


def redact_dict(data: Dict[str, Any], *, deep: bool = True) -> Dict[str, Any]:
    """
    Return a copy of data safe to log — PII fields are replaced by [REDACTED],
    other string values are scanned by content pattern.
    """
    out: Dict[str, Any] = {}
    for k, v in data.items():
        lk = k.lower()
        if lk in PII_FIELDS or any(pii in lk for pii in ("name", "email", "phone", "address")):
            out[k] = "[REDACTED]"
        elif isinstance(v, dict) and deep:
            out[k] = redact_dict(v, deep=True)
        elif isinstance(v, list) and deep:
            out[k] = [
                redact_dict(item, deep=True) if isinstance(item, dict) else (redact(item) if isinstance(item, str) else item)
                for item in v
            ]
        elif isinstance(v, str):
            out[k] = redact(v)
        else:
            out[k] = v
    return out


# ── Subject Hashing ───────────────────────────────────────────────────────────

def subject_hash(identifier: str) -> str:
    """HMAC-SHA256 hash for audit logs — salted to prevent cross-deployment linkability (CC-12).
    Set PII_HASH_SALT env var in production; falls back to a fixed default for dev."""
    salt = os.environ.get("PII_HASH_SALT", "govisk-pii-salt-change-in-prod")
    return hmac.new(salt.encode(), identifier.encode("utf-8"), hashlib.sha256).hexdigest()[:16]


# ── Audit Log ─────────────────────────────────────────────────────────────────

class PIIAuditLog:
    """
    Append-only JSON-lines audit log for PII access events.
    Default path: <project>/.tmp/pii_audit.jsonl
    Thread-safe.
    """

    def __init__(self, log_path: Optional[Path] = None):
        self._path = log_path or Path(".tmp") / "pii_audit.jsonl"
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def record(
        self,
        event: str,
        subject_hash: str,
        accessor: str,
        fields: List[str],
        purpose: str = "",
        request_id: str = "-",
        extra: Optional[Dict] = None,
    ) -> None:
        entry = {
            "ts":           datetime.now(timezone.utc).isoformat(),
            "event":        event,
            "subject_hash": subject_hash,
            "accessor":     accessor,
            "fields":       fields,
            "purpose":      purpose,
            "request_id":   request_id,
        }
        if extra:
            entry.update(extra)
        with self._lock:
            with open(self._path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")

    def query(self, subject_hash: Optional[str] = None) -> List[Dict]:
        """Read all entries, optionally filtered by subject_hash."""
        if not self._path.exists():
            return []
        entries = []
        with open(self._path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    if subject_hash is None or entry.get("subject_hash") == subject_hash:
                        entries.append(entry)
                except json.JSONDecodeError:
                    pass
        return entries


# Global default audit log (path relative to cwd; each project overrides if needed)
_default_audit = PIIAuditLog()


# ── Access Decorator ──────────────────────────────────────────────────────────

def audit_pii_access(accessor: str, purpose: str = "", audit_log: Optional[PIIAuditLog] = None):
    """
    Decorator: records a PII access event when the decorated function is called.
    The decorated function must accept data: dict as its first positional argument.

        @audit_pii_access("report_generator", "cass_health_check")
        def build_report(data: dict, findings: list, ...) -> Document: ...
    """
    _log = audit_log or _default_audit

    def decorator(fn):
        @wraps(fn)
        def wrapper(data: dict, *args, **kwargs):
            pii_fields_present = [k for k in (data or {}) if k.lower() in PII_FIELDS]
            identifier = (
                str(data.get("firm_name") or data.get("name") or
                    data.get("client_name") or data.get("email") or "unknown")
            )
            sid = subject_hash(identifier)
            try:
                from observability import get_request_id
                rid = get_request_id()
            except ImportError:
                rid = "-"

            _log.record(
                event="pii_access",
                subject_hash=sid,
                accessor=f"{accessor}.{fn.__name__}",
                fields=pii_fields_present,
                purpose=purpose,
                request_id=rid,
            )
            return fn(data, *args, **kwargs)
        return wrapper
    return decorator
