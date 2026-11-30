"""
GDPR utilities — data retention policies, right-to-erasure, consent tracking.

Usage:
    from gdpr import retention, consent, erasure, DEFAULT_RETENTION
"""

import json
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional

from pii_guard import subject_hash


# ── Retention Policies ────────────────────────────────────────────────────────
# Maps data-type label → max retention in days.
# Regulatory minimums (MiFID II / FCA / GDPR) take precedence over convenience.

DEFAULT_RETENTION: Dict[str, int] = {
    # CASS / FCA — 7-year mandatory retention
    "cass_report":          2555,
    "fix_order_record":     2555,
    "pii_audit_log":        2555,
    "gdpr_consent_record":  2555,
    "gdpr_erasure_log":     2555,
    # Operational / short-lived
    "report_draft":         90,
    "job_search_result":    30,
    "competitor_report":    60,
    "episode_content":      730,   # Language Learners (2 years)
    "tmp_file":             7,
}


class RetentionEnforcer:
    """
    Scans a directory for files older than the policy for a given data_type
    and deletes them. Returns a list of deleted Paths.
    """

    def __init__(self, policies: Optional[Dict[str, int]] = None):
        self._policies = {**DEFAULT_RETENTION, **(policies or {})}

    def enforce(self, directory: Path, data_type: str) -> List[Path]:
        max_days = self._policies.get(data_type, 365)
        cutoff   = datetime.now(timezone.utc) - timedelta(days=max_days)
        deleted: List[Path] = []
        if not directory.exists():
            return deleted
        for f in directory.iterdir():
            if not f.is_file():
                continue
            mtime = datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc)
            if mtime < cutoff:
                try:
                    f.unlink()
                    deleted.append(f)
                except OSError:
                    pass
        return deleted

    def get_policy(self, data_type: str) -> int:
        return self._policies.get(data_type, 365)

    def expiry_date(self, data_type: str) -> datetime:
        days = self.get_policy(data_type)
        return datetime.now(timezone.utc) + timedelta(days=days)


# ── Consent Tracker ───────────────────────────────────────────────────────────

class ConsentTracker:
    """
    JSON-file backed GDPR consent store.
    Keys are subject_hash(identifier) — raw PII is never stored.
    Thread-safe.
    """

    def __init__(self, store_path: Optional[Path] = None):
        self._path = store_path or Path(".tmp") / "gdpr_consent.json"
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._data: Dict[str, dict] = {}
        self._load()

    def _load(self):
        if self._path.exists():
            try:
                with open(self._path, encoding="utf-8") as f:
                    self._data = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._data = {}

    def _save(self):
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2)

    def record_consent(
        self,
        identifier: str,
        purposes: List[str],
        granted: bool = True,
        source: str = "explicit",
    ) -> str:
        """Record consent for a subject. Returns the subject hash."""
        sid = subject_hash(identifier)
        with self._lock:
            self._data[sid] = {
                "ts":       datetime.now(timezone.utc).isoformat(),
                "granted":  granted,
                "purposes": purposes,
                "source":   source,
            }
            self._save()
        return sid

    def has_consent(self, identifier: str, purpose: str) -> bool:
        sid = subject_hash(identifier)
        with self._lock:
            record = self._data.get(sid, {})
        return bool(record.get("granted")) and purpose in record.get("purposes", [])

    def withdraw_consent(self, identifier: str) -> bool:
        """Withdraw all consent for a subject. Returns True if a record existed."""
        sid = subject_hash(identifier)
        with self._lock:
            if sid not in self._data:
                return False
            self._data[sid]["granted"]       = False
            self._data[sid]["withdrawn_ts"]  = datetime.now(timezone.utc).isoformat()
            self._save()
        return True

    def get_record(self, identifier: str) -> Optional[Dict]:
        sid = subject_hash(identifier)
        with self._lock:
            return dict(self._data.get(sid, {})) or None


# ── Right-to-Erasure ─────────────────────────────────────────────────────────

class ErasureRegistry:
    """
    Processes right-to-erasure requests under GDPR Article 17.
    Searches the given data directories for files containing the subject's
    identifier or hashed identifier and deletes them.
    All requests are logged to an append-only JSONL file.
    """

    def __init__(self, log_path: Optional[Path] = None):
        self._path = log_path or Path(".tmp") / "gdpr_erasure_log.jsonl"
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def request_erasure(
        self,
        identifier: str,
        data_dirs: List[Path],
        requestor: str = "subject",
    ) -> Dict:
        """
        Delete all files in data_dirs that contain identifier or subject_hash(identifier).
        Returns a summary dict and logs the event.
        """
        sid = subject_hash(identifier)
        deleted_files: List[str] = []
        errors: List[str] = []

        for d in data_dirs:
            if not d.exists():
                continue
            for f in d.rglob("*"):
                if not f.is_file():
                    continue
                try:
                    content = f.read_text(encoding="utf-8", errors="ignore")
                    if identifier in content or sid in content:
                        f.unlink()
                        deleted_files.append(str(f))
                except (PermissionError, OSError) as e:
                    errors.append(f"{f}: {e}")

        record = {
            "ts":            datetime.now(timezone.utc).isoformat(),
            "subject_hash":  sid,
            "requestor":     requestor,
            "dirs_scanned":  [str(d) for d in data_dirs],
            "deleted_files": deleted_files,
            "errors":        errors,
            "status":        "completed" if not errors else "completed_with_errors",
        }
        with self._lock:
            with open(self._path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record) + "\n")
        return record

    def list_requests(self) -> List[Dict]:
        if not self._path.exists():
            return []
        entries = []
        with open(self._path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
        return entries


# ── Module-level singletons ───────────────────────────────────────────────────

retention = RetentionEnforcer()
consent   = ConsentTracker()
erasure   = ErasureRegistry()
