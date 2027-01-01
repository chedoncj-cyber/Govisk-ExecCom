"""
GovRisk ExecCom — Intelligence Corpus Database
SQLite-backed store for multi-source regulatory intelligence:
  - Sanctions          (OFSI UK + FATF Grey/Black Lists)
  - Cyber              (CISA Known Exploited Vulnerabilities)
  - Enforcement        (ICO Data Protection actions)
  - FCA Policy         (Consultation Papers, Policy Statements, Market Watch)
  - FCA Register       (Authorised firms + individuals)
  - Entities           (GLEIF Legal Entity Identifiers)
  - AML Index          (Basel AML Risk + OpenCorporates)
  - Regulatory Actions (23-region regulator enforcement actions)
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import os as _os


# SQLite MUST live on LOCAL disk — never the Azure Files (/data) SMB mount, where
# network file-locking is unreliable and throws sporadic "database is locked"
# regardless of busy_timeout / shared-connection tuning (a documented SQLite
# limitation: never host a DB on a network filesystem). The corpus is scraped /
# derived data repopulated on boot, so local-ephemeral storage is correct.
# Override with CORPUS_DB_DIR; default to a local path (NOT DATA_DIR=/data).
def _corpus_db_path(_name: str) -> Path:
    for _cand in (_os.getenv("CORPUS_DB_DIR"), "/tmp/govisk_corpus",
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


DB_PATH_DEFAULT = _corpus_db_path("intel_corpus.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS sanctions (
    id              TEXT PRIMARY KEY,
    source          TEXT NOT NULL,
    type            TEXT,
    name            TEXT NOT NULL,
    aliases         TEXT,
    country         TEXT,
    region          TEXT,
    regime          TEXT,
    reference       TEXT,
    listed_date     TEXT,
    status          TEXT DEFAULT 'active',
    raw_text        TEXT,
    fetched_at      TEXT NOT NULL,
    source_url      TEXT DEFAULT '',
    source_snippet  TEXT DEFAULT '',
    source_title    TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_sanctions_country ON sanctions(country);
CREATE INDEX IF NOT EXISTS idx_sanctions_source  ON sanctions(source);
CREATE INDEX IF NOT EXISTS idx_sanctions_name    ON sanctions(name COLLATE NOCASE);

CREATE TABLE IF NOT EXISTS cisa_kev (
    cve_id          TEXT PRIMARY KEY,
    vendor          TEXT,
    product         TEXT,
    vuln_name       TEXT,
    date_added      TEXT,
    description     TEXT,
    action          TEXT,
    due_date        TEXT,
    ransomware      TEXT,
    fetched_at      TEXT NOT NULL,
    source_url      TEXT DEFAULT '',
    source_snippet  TEXT DEFAULT '',
    source_title    TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_kev_vendor ON cisa_kev(vendor);
CREATE INDEX IF NOT EXISTS idx_kev_added  ON cisa_kev(date_added);

CREATE TABLE IF NOT EXISTS ico_enforcement (
    id              TEXT PRIMARY KEY,
    entity          TEXT NOT NULL,
    sector          TEXT,
    action_type     TEXT,
    amount          REAL,
    issued_date     TEXT,
    summary         TEXT,
    url             TEXT,
    fetched_at      TEXT NOT NULL,
    source_snippet  TEXT DEFAULT '',
    source_title    TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_ico_date   ON ico_enforcement(issued_date);
CREATE INDEX IF NOT EXISTS idx_ico_entity ON ico_enforcement(entity COLLATE NOCASE);

CREATE TABLE IF NOT EXISTS fca_policy (
    id              TEXT PRIMARY KEY,
    ref             TEXT,
    type            TEXT,
    title           TEXT NOT NULL,
    issued_date     TEXT,
    description     TEXT,
    url             TEXT,
    topics          TEXT,
    fetched_at      TEXT NOT NULL,
    source_snippet  TEXT DEFAULT '',
    source_title    TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_pol_type ON fca_policy(type);
CREATE INDEX IF NOT EXISTS idx_pol_date ON fca_policy(issued_date);

CREATE TABLE IF NOT EXISTS fca_register (
    firm_ref        TEXT PRIMARY KEY,
    firm_name       TEXT NOT NULL,
    status          TEXT,
    permissions     TEXT,
    country         TEXT,
    region          TEXT,
    authorised      TEXT,
    fetched_at      TEXT NOT NULL,
    source_url      TEXT DEFAULT '',
    source_snippet  TEXT DEFAULT '',
    source_title    TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_reg_name   ON fca_register(firm_name COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_reg_status ON fca_register(status);

CREATE TABLE IF NOT EXISTS gleif_entity (
    lei             TEXT PRIMARY KEY,
    entity_name     TEXT NOT NULL,
    entity_status   TEXT,
    country         TEXT,
    region          TEXT,
    legal_form      TEXT,
    registration_dt TEXT,
    fetched_at      TEXT NOT NULL,
    source_url      TEXT DEFAULT '',
    source_snippet  TEXT DEFAULT '',
    source_title    TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_gleif_country ON gleif_entity(country);
CREATE INDEX IF NOT EXISTS idx_gleif_name    ON gleif_entity(entity_name COLLATE NOCASE);

CREATE TABLE IF NOT EXISTS aml_index (
    id              TEXT PRIMARY KEY,
    country         TEXT NOT NULL,
    iso2            TEXT,
    region          TEXT,
    year            INTEGER,
    score           REAL,
    rank            INTEGER,
    fatf_status     TEXT DEFAULT 'standard',
    fetched_at      TEXT NOT NULL,
    source_url      TEXT DEFAULT '',
    source_snippet  TEXT DEFAULT '',
    source_title    TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_aml_region ON aml_index(region);
CREATE INDEX IF NOT EXISTS idx_aml_year   ON aml_index(year);

CREATE TABLE IF NOT EXISTS regulatory_actions (
    id              TEXT PRIMARY KEY,
    regulator       TEXT NOT NULL,
    region          TEXT NOT NULL,
    jurisdiction    TEXT,
    action_type     TEXT,
    entity          TEXT NOT NULL,
    amount          REAL DEFAULT 0,
    currency        TEXT DEFAULT 'USD',
    issued_date     TEXT,
    summary         TEXT,
    url             TEXT,
    source          TEXT,
    fetched_at      TEXT NOT NULL,
    source_snippet  TEXT DEFAULT '',
    source_title    TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_ra_regulator  ON regulatory_actions(regulator);
CREATE INDEX IF NOT EXISTS idx_ra_region     ON regulatory_actions(region);
CREATE INDEX IF NOT EXISTS idx_ra_entity     ON regulatory_actions(entity COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_ra_date       ON regulatory_actions(issued_date);

CREATE TABLE IF NOT EXISTS fca_enforcement (
    id              TEXT PRIMARY KEY,
    notice_type     TEXT NOT NULL,
    entity          TEXT NOT NULL,
    entity_type     TEXT DEFAULT 'firm',
    action_type     TEXT,
    amount          REAL DEFAULT 0,
    currency        TEXT DEFAULT 'GBP',
    issued_date     TEXT,
    summary         TEXT,
    cass_related    INTEGER DEFAULT 0,
    topics          TEXT,
    rules_breached  TEXT,
    url             TEXT,
    fetched_at      TEXT NOT NULL,
    source_snippet  TEXT DEFAULT '',
    source_title    TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_fca_enf_date   ON fca_enforcement(issued_date);
CREATE INDEX IF NOT EXISTS idx_fca_enf_entity ON fca_enforcement(entity COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_fca_enf_cass   ON fca_enforcement(cass_related);
CREATE INDEX IF NOT EXISTS idx_fca_enf_type   ON fca_enforcement(notice_type);
"""


# ── Region mapping (re-used across all scrapers) ──────────────────────────────
try:
    from tools.audit_corpus_db import COUNTRY_TO_REGION  # noqa: E402
except ImportError:
    from audit_corpus_db import COUNTRY_TO_REGION  # noqa: E402


def country_to_region(iso2: str) -> str:
    return COUNTRY_TO_REGION.get((iso2 or "").upper(), "other")


# ── Shared, serialized connection ─────────────────────────────────────────────
# ONE connection per DB file, reused across every IntelCorpusDB instance and
# guarded by a single re-entrant lock so concurrent threads (scrapers writing,
# gateway reading) never contend at the SQLite level. A 5s busy_timeout alone
# was not enough under heavy scraper load; serializing in-process access is.
#
# NOT WAL — intel_corpus.db is on the Azure Files (/data) SMB mount where WAL's
# shared memory is unsupported and hangs. Rollback journal + a long busy_timeout
# makes any residual writer wait for the lock instead of failing.
_SHARED: dict[str, sqlite3.Connection] = {}
_LOCK = threading.RLock()


def _shared_conn(path: Path) -> sqlite3.Connection:
    key = str(path)
    cx = _SHARED.get(key)
    if cx is None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        cx = sqlite3.connect(key, timeout=30.0, check_same_thread=False)
        cx.row_factory = sqlite3.Row
        cx.execute("PRAGMA busy_timeout=30000")
        cx.execute("PRAGMA journal_mode=DELETE")
        cx.execute("PRAGMA synchronous=NORMAL")
        _SHARED[key] = cx
    return cx


# ── Database class ────────────────────────────────────────────────────────────

class IntelCorpusDB:
    def __init__(self, db_path: Path = DB_PATH_DEFAULT):
        self._path = db_path
        with _LOCK, self._conn() as cx:
            cx.executescript(SCHEMA_SQL)
            # Live migration: add proof-of-data columns to all tables (safe no-op if already present)
            _proof_cols = [
                ("source_snippet", "TEXT DEFAULT ''"),
                ("source_title",   "TEXT DEFAULT ''"),
                ("source_url",     "TEXT DEFAULT ''"),
            ]
            for table in ("sanctions", "cisa_kev", "ico_enforcement", "fca_policy",
                          "fca_register", "gleif_entity", "aml_index", "regulatory_actions",
                          "fca_enforcement"):
                for col, defn in _proof_cols:
                    try:
                        cx.execute(f"ALTER TABLE {table} ADD COLUMN {col} {defn}")
                    except Exception:
                        pass  # column already present — safe to ignore

    def _conn(self) -> sqlite3.Connection:
        # Shared connection; always use under `with _LOCK, self._conn() as cx:`.
        return _shared_conn(self._path)

    # ── Upsert helpers ────────────────────────────────────────────────────────

    def upsert_sanction(self, row: dict) -> None:
        with _LOCK, self._conn() as cx:
            cx.execute("""
                INSERT OR REPLACE INTO sanctions
                  (id,source,type,name,aliases,country,region,regime,
                   reference,listed_date,status,raw_text,fetched_at)
                VALUES
                  (:id,:source,:type,:name,:aliases,:country,:region,:regime,
                   :reference,:listed_date,:status,:raw_text,:fetched_at)
            """, row)

    def upsert_kev(self, row: dict) -> None:
        with _LOCK, self._conn() as cx:
            cx.execute("""
                INSERT OR REPLACE INTO cisa_kev
                  (cve_id,vendor,product,vuln_name,date_added,
                   description,action,due_date,ransomware,fetched_at)
                VALUES
                  (:cve_id,:vendor,:product,:vuln_name,:date_added,
                   :description,:action,:due_date,:ransomware,:fetched_at)
            """, row)

    def upsert_ico(self, row: dict) -> None:
        with _LOCK, self._conn() as cx:
            cx.execute("""
                INSERT OR REPLACE INTO ico_enforcement
                  (id,entity,sector,action_type,amount,
                   issued_date,summary,url,fetched_at)
                VALUES
                  (:id,:entity,:sector,:action_type,:amount,
                   :issued_date,:summary,:url,:fetched_at)
            """, row)

    def upsert_fca_policy(self, row: dict) -> None:
        with _LOCK, self._conn() as cx:
            cx.execute("""
                INSERT OR REPLACE INTO fca_policy
                  (id,ref,type,title,issued_date,description,url,topics,fetched_at)
                VALUES
                  (:id,:ref,:type,:title,:issued_date,:description,:url,:topics,:fetched_at)
            """, row)

    def upsert_fca_register(self, row: dict) -> None:
        with _LOCK, self._conn() as cx:
            cx.execute("""
                INSERT OR REPLACE INTO fca_register
                  (firm_ref,firm_name,status,permissions,country,region,authorised,fetched_at)
                VALUES
                  (:firm_ref,:firm_name,:status,:permissions,:country,:region,:authorised,:fetched_at)
            """, row)

    def upsert_gleif(self, row: dict) -> None:
        with _LOCK, self._conn() as cx:
            cx.execute("""
                INSERT OR REPLACE INTO gleif_entity
                  (lei,entity_name,entity_status,country,region,
                   legal_form,registration_dt,fetched_at)
                VALUES
                  (:lei,:entity_name,:entity_status,:country,:region,
                   :legal_form,:registration_dt,:fetched_at)
            """, row)

    def upsert_aml(self, row: dict) -> None:
        with _LOCK, self._conn() as cx:
            cx.execute("""
                INSERT OR REPLACE INTO aml_index
                  (id,country,iso2,region,year,score,rank,fatf_status,fetched_at)
                VALUES
                  (:id,:country,:iso2,:region,:year,:score,:rank,:fatf_status,:fetched_at)
            """, row)

    def upsert_fca_enforcement(self, row: dict) -> None:
        with _LOCK, self._conn() as cx:
            cx.execute("""
                INSERT OR REPLACE INTO fca_enforcement
                  (id,notice_type,entity,entity_type,action_type,amount,currency,
                   issued_date,summary,cass_related,topics,rules_breached,url,fetched_at,
                   source_snippet,source_title)
                VALUES
                  (:id,:notice_type,:entity,:entity_type,:action_type,:amount,:currency,
                   :issued_date,:summary,:cass_related,:topics,:rules_breached,:url,:fetched_at,
                   :source_snippet,:source_title)
            """, row)

    def upsert_regulatory_action(self, row: dict) -> None:
        with _LOCK, self._conn() as cx:
            cx.execute("""
                INSERT OR REPLACE INTO regulatory_actions
                  (id,regulator,region,jurisdiction,action_type,entity,
                   amount,currency,issued_date,summary,url,source,fetched_at,
                   source_snippet,source_title)
                VALUES
                  (:id,:regulator,:region,:jurisdiction,:action_type,:entity,
                   :amount,:currency,:issued_date,:summary,:url,:source,:fetched_at,
                   :source_snippet,:source_title)
            """, row)

    # ── Stats ─────────────────────────────────────────────────────────────────

    def stats(self) -> dict:
        tables = {
            "sanctions":          "sanctions",
            "cisa_kev":           "cisa_kev",
            "ico_actions":        "ico_enforcement",
            "fca_policies":       "fca_policy",
            "fca_enforcement":    "fca_enforcement",
            "fca_firms":          "fca_register",
            "gleif_entities":     "gleif_entity",
            "aml_countries":      "aml_index",
            "regulatory_actions": "regulatory_actions",
        }
        with _LOCK, self._conn() as cx:
            counts = {}
            for key, tbl in tables.items():
                try:
                    counts[key] = cx.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
                except Exception:
                    counts[key] = 0
            counts["total"] = sum(counts.values())
            counts["last_updated"] = datetime.utcnow().isoformat()
        return counts

    # ── Search helpers ────────────────────────────────────────────────────────

    def search_sanctions(self, q: str = "", country: str = "", regime: str = "",
                         source: str = "", limit: int = 100) -> list[dict]:
        sql = "SELECT * FROM sanctions WHERE 1=1"
        params: list = []
        if q:
            sql += " AND (name LIKE ? OR aliases LIKE ?)"
            params += [f"%{q}%", f"%{q}%"]
        if country:
            sql += " AND country = ?"
            params.append(country.upper())
        if regime:
            sql += " AND regime LIKE ?"
            params.append(f"%{regime}%")
        if source:
            sql += " AND source = ?"
            params.append(source.upper())
        sql += " ORDER BY listed_date DESC LIMIT ?"
        params.append(min(limit, 500))
        with _LOCK, self._conn() as cx:
            return [dict(r) for r in cx.execute(sql, params).fetchall()]

    def search_kev(self, vendor: str = "", product: str = "",
                   date_from: str = "", limit: int = 100) -> list[dict]:
        sql = "SELECT * FROM cisa_kev WHERE 1=1"
        params: list = []
        if vendor:
            sql += " AND vendor LIKE ?"
            params.append(f"%{vendor}%")
        if product:
            sql += " AND product LIKE ?"
            params.append(f"%{product}%")
        if date_from:
            sql += " AND date_added >= ?"
            params.append(date_from)
        sql += " ORDER BY date_added DESC LIMIT ?"
        params.append(min(limit, 500))
        with _LOCK, self._conn() as cx:
            return [dict(r) for r in cx.execute(sql, params).fetchall()]

    def search_ico(self, entity: str = "", year: str = "", limit: int = 100) -> list[dict]:
        sql = "SELECT * FROM ico_enforcement WHERE 1=1"
        params: list = []
        if entity:
            sql += " AND entity LIKE ?"
            params.append(f"%{entity}%")
        if year:
            sql += " AND issued_date LIKE ?"
            params.append(f"{year}%")
        sql += " ORDER BY issued_date DESC LIMIT ?"
        params.append(min(limit, 500))
        with _LOCK, self._conn() as cx:
            return [dict(r) for r in cx.execute(sql, params).fetchall()]

    def search_fca_policy(self, type_: str = "", topic: str = "",
                          year: str = "", limit: int = 100) -> list[dict]:
        sql = "SELECT * FROM fca_policy WHERE 1=1"
        params: list = []
        if type_:
            sql += " AND type = ?"
            params.append(type_.upper())
        if topic:
            sql += " AND (title LIKE ? OR description LIKE ? OR topics LIKE ?)"
            params += [f"%{topic}%", f"%{topic}%", f"%{topic}%"]
        if year:
            sql += " AND issued_date LIKE ?"
            params.append(f"{year}%")
        sql += " ORDER BY issued_date DESC LIMIT ?"
        params.append(min(limit, 500))
        with _LOCK, self._conn() as cx:
            return [dict(r) for r in cx.execute(sql, params).fetchall()]

    def search_fca_register(self, name: str = "", status: str = "",
                             limit: int = 100) -> list[dict]:
        sql = "SELECT * FROM fca_register WHERE 1=1"
        params: list = []
        if name:
            sql += " AND firm_name LIKE ?"
            params.append(f"%{name}%")
        if status:
            sql += " AND status = ?"
            params.append(status)
        sql += " ORDER BY firm_name LIMIT ?"
        params.append(min(limit, 500))
        with _LOCK, self._conn() as cx:
            return [dict(r) for r in cx.execute(sql, params).fetchall()]

    def search_regulatory_actions(
        self, regulator: str = "", region: str = "", entity: str = "",
        action_type: str = "", year: str = "", limit: int = 100
    ) -> list[dict]:
        sql = "SELECT * FROM regulatory_actions WHERE 1=1"
        params: list = []
        if regulator:
            sql += " AND regulator = ?"
            params.append(regulator.upper())
        if region:
            sql += " AND region = ?"
            params.append(region)
        if entity:
            sql += " AND entity LIKE ?"
            params.append(f"%{entity}%")
        if action_type:
            sql += " AND action_type LIKE ?"
            params.append(f"%{action_type}%")
        if year:
            sql += " AND issued_date LIKE ?"
            params.append(f"{year}%")
        sql += " ORDER BY issued_date DESC LIMIT ?"
        params.append(min(limit, 500))
        with _LOCK, self._conn() as cx:
            return [dict(r) for r in cx.execute(sql, params).fetchall()]

    def regulators_summary(self) -> list[dict]:
        sql = """
            SELECT regulator, region, COUNT(*) as count,
                   MAX(issued_date) as latest
            FROM regulatory_actions
            GROUP BY regulator, region
            ORDER BY count DESC
        """
        with _LOCK, self._conn() as cx:
            return [dict(r) for r in cx.execute(sql).fetchall()]

    def search_aml(self, region: str = "", year: int = 0, limit: int = 100) -> list[dict]:
        sql = "SELECT * FROM aml_index WHERE 1=1"
        params: list = []
        if region:
            sql += " AND region = ?"
            params.append(region)
        if year:
            sql += " AND year = ?"
            params.append(year)
        sql += " ORDER BY score DESC LIMIT ?"
        params.append(min(limit, 300))
        with _LOCK, self._conn() as cx:
            return [dict(r) for r in cx.execute(sql, params).fetchall()]


_db_instance: IntelCorpusDB | None = None


def get_intel_db() -> IntelCorpusDB:
    global _db_instance
    if _db_instance is None:
        _db_instance = IntelCorpusDB()
    return _db_instance
