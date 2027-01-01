"""
Data Caucus store — the persistent, searchable intelligence brain.

Replaces the flat caucus_snippets.json with an indexed SQLite DB + FTS5
full-text search, so every snippet and source URL captured from the daily
update and the live cyber/world feeds is:
  * stored durably (survives restarts when DATA_DIR is a mounted volume),
  * deduplicated by content hash,
  * instantly searchable by keyword, region, source and date,
  * retrievable as context when generating reports (RAG).

DB path respects DATA_DIR (mount /data as an Azure Files volume for permanence;
falls back to /tmp or ./.tmp otherwise), consistent with intel/audit corpus DBs.
"""
from __future__ import annotations
import os
import re
import sqlite3
import hashlib
import threading
from datetime import datetime, timezone
from pathlib import Path

# SQLite MUST live on LOCAL disk — never the Azure Files (/data) SMB mount, where
# network file-locking is unreliable and throws sporadic "database is locked"
# regardless of busy_timeout / connection tuning (a documented SQLite limitation:
# never host a DB on a network filesystem). The caucus is rebuilt/mirrored on
# boot, so local-ephemeral storage is correct. Override with CORPUS_DB_DIR.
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


DB_PATH = _corpus_db_path("caucus.db")

_lock = threading.Lock()
_conn: sqlite3.Connection | None = None


def _hash(url: str, snippet: str) -> str:
    basis = (url.strip().lower() or snippet.strip().lower()[:160])
    return hashlib.sha256(basis.encode("utf-8", "replace")).hexdigest()


def _connect() -> sqlite3.Connection:
    global _conn
    if _conn is not None:
        return _conn
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Concurrent writers (feeds, seeds, the twice-daily corpus mirror, requests)
    # WAIT for the lock instead of failing with "database is locked".
    # IMPORTANT: do NOT use WAL here — the DB lives on the Azure Files (/data)
    # SMB mount, and WAL needs shared memory that network filesystems do not
    # support (it hangs/errors). busy_timeout alone fixes the locking error.
    cx = sqlite3.connect(str(DB_PATH), timeout=30.0, check_same_thread=False)
    cx.row_factory = sqlite3.Row
    cx.execute("PRAGMA busy_timeout=5000")
    cx.executescript(
        """
        CREATE TABLE IF NOT EXISTS caucus (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            hash       TEXT UNIQUE,
            snippet    TEXT,
            url        TEXT,
            title      TEXT,
            region     TEXT,
            source     TEXT,
            date       TEXT,
            topic      TEXT,
            created_at TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_caucus_region ON caucus(region);
        CREATE INDEX IF NOT EXISTS idx_caucus_date   ON caucus(date);
        CREATE INDEX IF NOT EXISTS idx_caucus_source ON caucus(source);
        CREATE VIRTUAL TABLE IF NOT EXISTS caucus_fts
            USING fts5(snippet, title, region, source, content='caucus', content_rowid='id');
        CREATE TRIGGER IF NOT EXISTS caucus_ai AFTER INSERT ON caucus BEGIN
            INSERT INTO caucus_fts(rowid, snippet, title, region, source)
            VALUES (new.id, new.snippet, new.title, new.region, new.source);
        END;
        CREATE TRIGGER IF NOT EXISTS caucus_ad AFTER DELETE ON caucus BEGIN
            INSERT INTO caucus_fts(caucus_fts, rowid, snippet, title, region, source)
            VALUES ('delete', old.id, old.snippet, old.title, old.region, old.source);
        END;
        """
    )
    cx.commit()
    _conn = cx
    return cx


def save_snippet(snippet: str = "", url: str = "", title: str = "",
                 region: str = "", source: str = "", date: str = "",
                 topic: str = "") -> bool:
    """Insert one entry (deduplicated by url/snippet hash). Returns True if new."""
    snippet = (snippet or "").strip()
    url = (url or "").strip()
    if not snippet and not url:
        return False
    h = _hash(url, snippet)
    with _lock:
        cx = _connect()
        try:
            cx.execute(
                "INSERT INTO caucus(hash,snippet,url,title,region,source,date,topic,created_at) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (h, snippet[:2000], url, (title or "")[:300], region or "", source or "",
                 date or "", topic or "", datetime.now(timezone.utc).isoformat()),
            )
            cx.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # already stored
        except Exception:
            return False


def save_items(items, feed_kind: str = "", region: str = "") -> int:
    """Save a list of feed/scan items. Accepts dicts with headline/detail/url or
    snippet/content/citations. Returns count of NEW rows added."""
    if not isinstance(items, list):
        return 0
    added = 0
    for it in items:
        if not isinstance(it, dict):
            continue
        head = str(it.get("headline") or it.get("firm") or it.get("title") or "").strip()
        detail = str(it.get("detail") or it.get("description") or "").strip()
        content = str(it.get("content") or it.get("summary") or "").strip()
        snippet = content or (head + (" — " + detail if detail else "")).strip(" —")
        cites = it.get("citations") if isinstance(it.get("citations"), list) else []
        cites = [c for c in cites if isinstance(c, str) and c.startswith("http")]
        url = str(it.get("url") or it.get("audit_url") or it.get("source_url")
                  or (cites[0] if cites else "")).strip()
        src = f"{feed_kind}:{it.get('regulator', it.get('source',''))}".strip(":")
        reg = region or str(it.get("region") or it.get("country") or "")
        date = str(it.get("date") or "")
        if save_snippet(snippet, url, head, reg, src, date, it.get("title", "")):
            added += 1
        # also store any extra citation URLs as their own retrievable rows
        for u in cites[1:]:
            if save_snippet("", u, head, reg, src, date, ""):
                added += 1
    return added


def _fts_query(q: str) -> str:
    # Sanitise user text into a safe FTS5 MATCH expression (prefix-OR terms).
    terms = re.findall(r"[A-Za-z0-9]+", q or "")
    return " OR ".join(f'{t}*' for t in terms) if terms else ""


def search(query: str = "", region: str = "", source: str = "",
           limit: int = 25) -> list[dict]:
    """Full-text + filtered search over the caucus. Newest-first within relevance."""
    cx = _connect()
    limit = max(1, min(int(limit or 25), 200))
    params: list = []
    if query and query.strip():
        match = _fts_query(query)
        sql = (
            "SELECT c.* FROM caucus_fts f JOIN caucus c ON c.id = f.rowid "
            "WHERE caucus_fts MATCH ? "
        )
        params.append(match or query)
        if region:
            sql += "AND c.region LIKE ? "; params.append(f"%{region}%")
        if source:
            sql += "AND c.source LIKE ? "; params.append(f"%{source}%")
        sql += "ORDER BY c.date DESC, c.id DESC LIMIT ?"; params.append(limit)
    else:
        sql = "SELECT * FROM caucus WHERE 1=1 "
        if region:
            sql += "AND region LIKE ? "; params.append(f"%{region}%")
        if source:
            sql += "AND source LIKE ? "; params.append(f"%{source}%")
        sql += "ORDER BY date DESC, id DESC LIMIT ?"; params.append(limit)
    try:
        rows = cx.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []


def recent(limit: int = 25, region: str = "") -> list[dict]:
    return search(query="", region=region, limit=limit)


def stats() -> dict:
    cx = _connect()
    try:
        total = cx.execute("SELECT COUNT(*) FROM caucus").fetchone()[0]
        with_url = cx.execute("SELECT COUNT(*) FROM caucus WHERE url != ''").fetchone()[0]
        regions = cx.execute(
            "SELECT region, COUNT(*) n FROM caucus GROUP BY region ORDER BY n DESC LIMIT 15"
        ).fetchall()
        latest = cx.execute("SELECT MAX(date) FROM caucus").fetchone()[0]
        return {
            "total": total, "with_url": with_url, "latest_date": latest,
            "db_path": str(DB_PATH), "persistent": _DATA_DIR.exists(),
            "by_region": {r["region"] or "unknown": r["n"] for r in regions},
        }
    except Exception as exc:
        return {"total": 0, "error": str(exc), "db_path": str(DB_PATH)}


def context_for(query: str, region: str = "", limit: int = 8) -> str:
    """RAG helper: return a compact context block of the most relevant stored
    intelligence (snippet + url) for injecting into report generation."""
    rows = search(query=query, region=region, limit=limit)
    lines = []
    for r in rows:
        snip = (r.get("snippet") or "").strip()
        url = (r.get("url") or "").strip()
        if not snip and not url:
            continue
        lines.append(f"- {snip[:300]}" + (f" (source: {url})" if url else ""))
    if not lines:
        return ""
    return ("PRIOR CAUCUS INTELLIGENCE (use to avoid missing known incidents; "
            "cite these URLs where relevant):\n" + "\n".join(lines))


if __name__ == "__main__":
    import sys
    if "--stats" in sys.argv:
        import json
        print(json.dumps(stats(), indent=2))
    elif "--search" in sys.argv:
        q = sys.argv[sys.argv.index("--search") + 1] if len(sys.argv) > sys.argv.index("--search") + 1 else ""
        for row in search(q, limit=10):
            print(f"[{row.get('date')}] {row.get('region')} — {(row.get('snippet') or '')[:90]} {row.get('url')}")
    else:
        print("Caucus DB at", DB_PATH, "| stats:", stats())
