"""
ai_fraud_methods_store.py — persistent, self-updating catalogue of AI-enabled
banking-fraud METHODS (typologies / how systems are defrauded).

The curated baseline lives in ai_fraud_reference.AI_FRAUD_METHODS (static). This
store holds methods DISCOVERED at runtime from the live intelligence feed, so the
catalogue GROWS as new techniques emerge, survives restarts (SQLite on the
DATA_DIR mount), and is merged into the /api/ai-fraud-methods response the cyber
report renders — keeping the report current and correct.

Robust SQLite: one shared connection reused across callers + a re-entrant lock so
threads never contend; a long busy_timeout; rollback journal (NOT WAL — DATA_DIR
is the Azure Files SMB mount where WAL hangs). Same pattern as the corpus DBs.

A discovered method is only persisted if it cites a source URL — we never write
an ungrounded/hallucinated typology into a compliance catalogue. Discovered
methods are flagged (`discovered: true`) so the UI/report can mark them as
auto-identified pending analyst review.
"""
from __future__ import annotations

import os
import re
import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

# SQLite MUST live on LOCAL disk — never the Azure Files (/data) SMB mount, where
# network file-locking is unreliable and throws sporadic "database is locked"
# regardless of busy_timeout / connection tuning (a documented SQLite limitation:
# never host a DB on a network filesystem). Discovered methods are re-learned on
# the twice-daily refresh, so local-ephemeral storage is correct. Override with
# CORPUS_DB_DIR; default to a local path (NOT DATA_DIR=/data).
def _corpus_db_path(_name: str) -> Path:
    for _cand in (os.getenv("CORPUS_DB_DIR"), "/tmp/govisk_corpus",
                  str(Path(__file__).parent.parent / ".tmp")):
        if not _cand:
            continue
        try:
            _p = Path(_cand)
            _p.mkdir(parents=True, exist_ok=True)
            return _p / _name
        except Exception:
            continue
    return Path(__file__).parent.parent / ".tmp" / _name


DB_PATH = _corpus_db_path("ai_fraud_methods.db")

_SHARED: dict[str, sqlite3.Connection] = {}
_LOCK = threading.RLock()
_VALID_SEV = {"RED", "AMBER", "GREEN"}
_NEW_CATEGORY = "Emerging / Newly Identified"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS discovered_methods (
    id           TEXT PRIMARY KEY,
    method       TEXT NOT NULL,
    category     TEXT DEFAULT '',
    severity     TEXT DEFAULT 'AMBER',
    how_it_works TEXT DEFAULT '',
    ai_role      TEXT DEFAULT '',
    real_case    TEXT DEFAULT '',
    attack_stage TEXT DEFAULT '',
    controls     TEXT DEFAULT '[]',
    regulations  TEXT DEFAULT '[]',
    tags         TEXT DEFAULT '[]',
    source       TEXT DEFAULT '',
    url          TEXT DEFAULT '',
    first_seen   TEXT NOT NULL,
    last_seen    TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_afm_cat ON discovered_methods(category);
CREATE INDEX IF NOT EXISTS idx_afm_sev ON discovered_methods(severity);
"""


def _conn() -> sqlite3.Connection:
    key = str(DB_PATH)
    cx = _SHARED.get(key)
    if cx is None:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        cx = sqlite3.connect(key, timeout=30.0, check_same_thread=False)
        cx.row_factory = sqlite3.Row
        cx.execute("PRAGMA busy_timeout=30000")
        cx.execute("PRAGMA journal_mode=DELETE")
        cx.execute("PRAGMA synchronous=NORMAL")
        cx.executescript(_SCHEMA)
        cx.commit()
        _SHARED[key] = cx
    return cx


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (s or "").strip().lower()).strip("-")


def _slug(method: str) -> str:
    return _norm(method)[:60] or "method"


def _static_methods() -> list:
    try:
        import sys
        sys.path.insert(0, os.path.dirname(__file__))
        from ai_fraud_reference import AI_FRAUD_METHODS
        return list(AI_FRAUD_METHODS)
    except Exception:
        return []


def known_keys() -> set:
    """Normalised method-name keys already catalogued (static baseline +
    previously-discovered) — used to exclude duplicates on discovery."""
    keys: set = set()
    for m in _static_methods():
        keys.add(_norm(m.get("method", "")))
        if m.get("id"):
            keys.add(_norm(str(m["id"])))
    with _LOCK:
        cx = _conn()
        for r in cx.execute("SELECT id, method FROM discovered_methods").fetchall():
            keys.add(_norm(r["method"]))
            keys.add(_norm(r["id"]))
    keys.discard("")
    return keys


def _lst(v) -> list:
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    if isinstance(v, str) and v.strip():
        return [v.strip()]
    return []


def _coerce(raw: dict) -> dict | None:
    """Validate + normalise one raw method dict into the catalogue schema.
    Returns None if it lacks a name, a mechanism, or a grounding source URL."""
    method = str(raw.get("method") or raw.get("name") or raw.get("typology") or "").strip()
    how = str(raw.get("how_it_works") or raw.get("detail") or raw.get("description") or "").strip()
    url = str(raw.get("url") or raw.get("source_url") or "").strip()
    if not method or not how or not url:
        return None
    sev = str(raw.get("severity") or "AMBER").upper().strip()
    if sev not in _VALID_SEV:
        sev = "AMBER"
    category = str(raw.get("category") or _NEW_CATEGORY).strip()[:80] or _NEW_CATEGORY
    return {
        "id": "disc-" + _slug(method),
        "method": method[:160],
        "category": category,
        "severity": sev,
        "how_it_works": how[:1200],
        "ai_role": str(raw.get("ai_role") or "").strip()[:800],
        "real_case": str(raw.get("real_case") or raw.get("case") or "").strip()[:800],
        "attack_stage": str(raw.get("attack_stage") or "").strip()[:120],
        "controls": _lst(raw.get("controls")),
        "regulations": _lst(raw.get("regulations")),
        "tags": (_lst(raw.get("tags")) or []) + ["ai-fraud", "discovered"],
        "source": str(raw.get("regulator") or raw.get("source") or "").strip()[:120],
        "url": url[:500],
    }


def add_methods(methods: list) -> list:
    """Persist genuinely-new methods (grounded, not already catalogued).
    Refreshes last_seen for ones we already know. Returns the NEW methods added."""
    if not isinstance(methods, list):
        return []
    known = known_keys()
    now = datetime.now(timezone.utc).isoformat()
    added: list = []
    with _LOCK:
        cx = _conn()
        for raw in methods:
            if not isinstance(raw, dict):
                continue
            m = _coerce(raw)
            if not m:
                continue
            k = _norm(m["method"])
            if k in known:
                cx.execute("UPDATE discovered_methods SET last_seen=? WHERE id=?", (now, m["id"]))
                continue
            cur = cx.execute(
                "INSERT OR IGNORE INTO discovered_methods "
                "(id,method,category,severity,how_it_works,ai_role,real_case,"
                " attack_stage,controls,regulations,tags,source,url,first_seen,last_seen) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (m["id"], m["method"], m["category"], m["severity"], m["how_it_works"],
                 m["ai_role"], m["real_case"], m["attack_stage"],
                 json.dumps(m["controls"]), json.dumps(m["regulations"]), json.dumps(m["tags"]),
                 m["source"], m["url"], now, now))
            if cur.rowcount and cur.rowcount > 0:
                known.add(k)
                added.append(m)
        cx.commit()
    return added


def all_methods() -> list:
    """All discovered methods, newest first, schema-complete and flagged."""
    out: list = []
    with _LOCK:
        cx = _conn()
        rows = cx.execute("SELECT * FROM discovered_methods ORDER BY first_seen DESC").fetchall()
    for r in rows:
        d = dict(r)
        for f in ("controls", "regulations", "tags"):
            try:
                d[f] = json.loads(d.get(f) or "[]")
            except Exception:
                d[f] = []
        d["discovered"] = True
        out.append(d)
    return out


def stats() -> dict:
    with _LOCK:
        cx = _conn()
        total = cx.execute("SELECT COUNT(*) FROM discovered_methods").fetchone()[0]
        by_cat = {
            row[0]: row[1]
            for row in cx.execute(
                "SELECT category, COUNT(*) FROM discovered_methods GROUP BY category"
            ).fetchall()
        }
    return {"discovered_total": total, "by_category": by_cat}


if __name__ == "__main__":
    print("AI fraud methods store:", DB_PATH)
    print("known keys:", len(known_keys()))
    print("stats:", stats())
