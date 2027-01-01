"""
GovRisk ExecCom — Audit Corpus Database
SQLite-backed store for structured audit filing records collected from
SEC EDGAR, Companies House, PCAOB, XBRL, and other public registries.

Schema is intentionally flat so it can be queried directly by the gateway
API without an ORM and exported to the RAG corpus as plain text chunks.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
from dataclasses import asdict, dataclass, field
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


DB_PATH_DEFAULT = _corpus_db_path("audit_corpus.db")

# ── Platform region slugs (matches the 23-region ring in the portal) ──────────
PLATFORM_REGIONS = {
    "uk", "north-america", "latin-america", "europe", "asia-pacific",
    "africa", "middle-east", "south-asia", "southeast-asia",
    "eastern-europe", "nordic-baltic", "caribbean", "oceania",
    "central-america", "north-africa", "west-africa", "east-africa",
    "southern-africa", "central-africa", "central-asia", "caucasus",
    "indian-ocean", "pacific-islands",
}

# Map ISO country / US-state codes → platform region slug
COUNTRY_TO_REGION: dict[str, str] = {
    # North America
    "US": "north-america", "CA": "north-america", "MX": "north-america",
    # UK (separate from Europe for the portal's purposes)
    "GB": "uk", "IE": "uk",
    # Europe
    "DE": "europe", "FR": "europe", "NL": "europe", "BE": "europe",
    "LU": "europe", "AT": "europe", "CH": "europe", "SE": "europe",
    "NO": "europe", "DK": "europe", "FI": "europe", "IT": "europe",
    "ES": "europe", "PT": "europe", "PL": "europe", "CZ": "europe",
    "HU": "europe", "RO": "europe", "SK": "europe", "SI": "europe",
    "HR": "europe", "GR": "europe", "CY": "europe", "MT": "europe",
    "LI": "europe",
    # Nordic-Baltic (sub-mapped to europe too but portal uses nordic-baltic)
    "LV": "nordic-baltic", "LT": "nordic-baltic", "EE": "nordic-baltic",
    "IS": "nordic-baltic",
    # Eastern Europe
    "UA": "eastern-europe", "BY": "eastern-europe", "RS": "eastern-europe",
    "BG": "eastern-europe", "MK": "eastern-europe", "AL": "eastern-europe",
    "BA": "eastern-europe", "ME": "eastern-europe", "MD": "eastern-europe",
    "GE": "caucasus", "AM": "caucasus", "AZ": "caucasus",
    # Asia-Pacific
    "JP": "asia-pacific", "CN": "asia-pacific", "KR": "asia-pacific",
    "HK": "asia-pacific", "TW": "asia-pacific",
    "AU": "oceania", "NZ": "oceania",
    # South Asia
    "IN": "south-asia", "PK": "south-asia", "BD": "south-asia",
    "LK": "south-asia", "NP": "south-asia",
    # Southeast Asia
    "SG": "southeast-asia", "MY": "southeast-asia", "TH": "southeast-asia",
    "ID": "southeast-asia", "PH": "southeast-asia", "VN": "southeast-asia",
    "MM": "southeast-asia", "KH": "southeast-asia", "BN": "southeast-asia",
    # Middle East
    "SA": "middle-east", "AE": "middle-east", "QA": "middle-east",
    "KW": "middle-east", "BH": "middle-east", "OM": "middle-east",
    "JO": "middle-east", "LB": "middle-east", "IL": "middle-east",
    "IQ": "middle-east", "IR": "middle-east", "YE": "middle-east",
    # North Africa
    "EG": "north-africa", "MA": "north-africa", "TN": "north-africa",
    "DZ": "north-africa", "LY": "north-africa",
    # West Africa
    "NG": "west-africa", "GH": "west-africa", "SN": "west-africa",
    "CI": "west-africa", "CM": "west-africa", "BJ": "west-africa",
    "TG": "west-africa", "BF": "west-africa", "ML": "west-africa",
    "GN": "west-africa", "NE": "west-africa", "MR": "west-africa",
    "GM": "west-africa", "GW": "west-africa", "SL": "west-africa",
    "LR": "west-africa",
    # East Africa
    "KE": "east-africa", "TZ": "east-africa", "UG": "east-africa",
    "RW": "east-africa", "ET": "east-africa", "SO": "east-africa",
    "DJ": "east-africa", "ER": "east-africa",
    # Southern Africa
    "ZA": "southern-africa", "ZW": "southern-africa", "ZM": "southern-africa",
    "BW": "southern-africa", "NA": "southern-africa", "MZ": "southern-africa",
    "MW": "southern-africa", "LS": "southern-africa", "SZ": "southern-africa",
    "AO": "southern-africa",
    # Central Africa
    "CD": "central-africa", "CG": "central-africa", "CM": "central-africa",
    "CF": "central-africa", "TD": "central-africa", "GQ": "central-africa",
    "GA": "central-africa",
    # Latin America
    "BR": "latin-america", "AR": "latin-america", "CO": "latin-america",
    "CL": "latin-america", "PE": "latin-america", "VE": "latin-america",
    "EC": "latin-america", "BO": "latin-america", "PY": "latin-america",
    "UY": "latin-america",
    # Central America
    "CR": "central-america", "PA": "central-america", "GT": "central-america",
    "HN": "central-america", "SV": "central-america", "NI": "central-america",
    "BZ": "central-america",
    # Caribbean
    "KY": "caribbean", "BM": "caribbean", "BS": "caribbean",
    "JM": "caribbean", "TT": "caribbean", "BB": "caribbean",
    "CU": "caribbean", "DO": "caribbean", "HT": "caribbean",
    "VG": "caribbean", "TC": "caribbean",
    # Central Asia
    "KZ": "central-asia", "UZ": "central-asia", "KG": "central-asia",
    "TJ": "central-asia", "TM": "central-asia",
    # Indian Ocean
    "MU": "indian-ocean", "MV": "indian-ocean", "SC": "indian-ocean",
    "KM": "indian-ocean", "MG": "indian-ocean",
    # Pacific Islands
    "FJ": "pacific-islands", "PG": "pacific-islands", "VU": "pacific-islands",
    "SB": "pacific-islands", "WS": "pacific-islands", "TO": "pacific-islands",
    "FM": "pacific-islands", "PW": "pacific-islands",
}


def country_to_region(country_code: str) -> str:
    """Map a 2-letter ISO country code to the platform region slug."""
    if not country_code:
        return "north-america"
    code = country_code.upper().strip()
    # US-state codes like US-CA → US → north-america
    if code.startswith("US-"):
        return "north-america"
    return COUNTRY_TO_REGION.get(code, "north-america")


# ── Normalise firm names to canonical Big4/major-firm labels ──────────────────
_FIRM_ALIASES: dict[str, str] = {
    "deloitte": "Deloitte",
    "touche": "Deloitte",
    "pwc": "PwC",
    "pricewaterhousecoopers": "PwC",
    "price waterhouse": "PwC",
    "ernst & young": "EY",
    "ernst and young": "EY",
    "ey ": "EY",
    "kpmg": "KPMG",
    "bdo": "BDO",
    "grant thornton": "Grant Thornton",
    "rsm": "RSM",
    "mazars": "Mazars",
    "crowe": "Crowe",
    "baker tilly": "Baker Tilly",
    "nexia": "Nexia",
    "pkf": "PKF",
}


def normalise_firm(raw: str) -> str:
    if not raw:
        return "Other"
    lower = raw.lower()
    for key, label in _FIRM_ALIASES.items():
        if key in lower:
            return label
    return raw.strip().title() or "Other"


# ── Data record ───────────────────────────────────────────────────────────────

@dataclass
class AuditRecord:
    region: str               # platform 23-region slug
    country: str              # ISO-2 country code
    source: str               # sec_edgar | companies_house | pcaob | xbrl | eurosai
    firm: str                 # Deloitte | PwC | EY | KPMG | ...
    entity_name: str
    entity_type: str          # public | private | government
    sector: str               # SIC label or general sector
    filing_date: str          # YYYY-MM-DD
    period_end: str           # YYYY-MM-DD
    report_type: str          # annual | interim | special
    opinion_type: str         # unqualified | qualified | adverse | disclaimer | unknown
    audit_url: str
    summary: str
    tags: list = field(default_factory=list)
    source_id: str = ""
    ingested_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    @property
    def id(self) -> str:
        key = f"{self.source}:{self.source_id or self.entity_name}:{self.period_end}"
        return hashlib.sha256(key.encode()).hexdigest()[:20]

    def to_corpus_text(self) -> str:
        """Plain-text version suitable for RAG embedding."""
        return (
            f"Audit Filing — {self.entity_name} | Region: {self.region} | "
            f"Country: {self.country} | Firm: {self.firm} | "
            f"Period: {self.period_end} | Opinion: {self.opinion_type} | "
            f"Sector: {self.sector} | Source: {self.source.upper()} | "
            f"Type: {self.entity_type}. {self.summary}"
        )


# ── Database ──────────────────────────────────────────────────────────────────

_DDL = """
CREATE TABLE IF NOT EXISTS audit_records (
    id TEXT PRIMARY KEY,
    region TEXT NOT NULL DEFAULT '',
    country TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL DEFAULT '',
    firm TEXT DEFAULT '',
    entity_name TEXT DEFAULT '',
    entity_type TEXT DEFAULT 'public',
    sector TEXT DEFAULT '',
    filing_date TEXT DEFAULT '',
    period_end TEXT DEFAULT '',
    report_type TEXT DEFAULT 'annual',
    opinion_type TEXT DEFAULT 'unknown',
    audit_url TEXT DEFAULT '',
    summary TEXT DEFAULT '',
    tags TEXT DEFAULT '[]',
    source_id TEXT DEFAULT '',
    ingested_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_ac_region  ON audit_records(region);
CREATE INDEX IF NOT EXISTS idx_ac_firm    ON audit_records(firm);
CREATE INDEX IF NOT EXISTS idx_ac_country ON audit_records(country);
CREATE INDEX IF NOT EXISTS idx_ac_date    ON audit_records(filing_date);
CREATE INDEX IF NOT EXISTS idx_ac_source  ON audit_records(source);
CREATE INDEX IF NOT EXISTS idx_ac_opinion ON audit_records(opinion_type);
CREATE INDEX IF NOT EXISTS idx_ac_entity  ON audit_records(entity_name);
"""


# ── Shared, serialized connection ─────────────────────────────────────────────
# ONE connection per DB file, reused across every AuditCorpusDB instance (the
# scraper's writer and the gateway's per-request readers), guarded by a single
# re-entrant lock so concurrent threads never contend at the SQLite level. This
# is what actually stops "database is locked": a 5s busy_timeout alone was not
# enough because the scraper opened a fresh connection per record and held locks
# across a bulk insert while the API opened its own connections to read.
#
# NOT WAL — the DB is on the Azure Files (/data) SMB mount where WAL's shared
# memory is unsupported and hangs. Rollback journal + a long busy_timeout makes
# any residual (cross-process) writer wait for the lock instead of failing.
_SHARED: dict[str, sqlite3.Connection] = {}
_LOCK = threading.RLock()


def _shared_conn(path: Path) -> sqlite3.Connection:
    key = str(path)
    conn = _SHARED.get(key)
    if conn is None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(key, timeout=30.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout=30000")
        conn.execute("PRAGMA journal_mode=DELETE")
        conn.execute("PRAGMA synchronous=NORMAL")
        _SHARED[key] = conn
    return conn


class AuditCorpusDB:
    def __init__(self, db_path: Path = DB_PATH_DEFAULT):
        self.path = db_path
        with _LOCK, self._conn() as c:
            c.executescript(_DDL)

    def _conn(self) -> sqlite3.Connection:
        # Shared connection; always use under `with _LOCK, self._conn() as c:`.
        return _shared_conn(self.path)

    # ── Write ─────────────────────────────────────────────────────────────────

    _UPSERT_SQL = """
                INSERT OR REPLACE INTO audit_records
                  (id, region, country, source, firm, entity_name, entity_type,
                   sector, filing_date, period_end, report_type, opinion_type,
                   audit_url, summary, tags, source_id, ingested_at)
                VALUES
                  (:id,:region,:country,:source,:firm,:entity_name,:entity_type,
                   :sector,:filing_date,:period_end,:report_type,:opinion_type,
                   :audit_url,:summary,:tags,:source_id,:ingested_at)
            """

    @staticmethod
    def _row(rec: AuditRecord) -> dict:
        d = asdict(rec)
        d["id"] = rec.id
        d["tags"] = json.dumps(d.get("tags", []))
        return d

    def upsert(self, rec: AuditRecord) -> None:
        with _LOCK, self._conn() as c:
            c.execute(self._UPSERT_SQL, self._row(rec))

    def upsert_many(self, records: list[AuditRecord]) -> int:
        if not records:
            return 0
        # Single transaction (one lock acquisition, one commit) instead of one
        # connection+commit per record — the key fix for scraper lock contention.
        rows = [self._row(r) for r in records]
        with _LOCK, self._conn() as c:
            c.executemany(self._UPSERT_SQL, rows)
        return len(records)

    # ── Read ──────────────────────────────────────────────────────────────────

    def stats(self) -> dict:
        with _LOCK, self._conn() as c:
            total = c.execute("SELECT COUNT(*) FROM audit_records").fetchone()[0]
            by_region = {
                r["region"]: r["cnt"]
                for r in c.execute(
                    "SELECT region, COUNT(*) cnt FROM audit_records "
                    "GROUP BY region ORDER BY cnt DESC"
                ).fetchall()
            }
            by_firm = {
                r["firm"] or "Unknown": r["cnt"]
                for r in c.execute(
                    "SELECT firm, COUNT(*) cnt FROM audit_records "
                    "GROUP BY firm ORDER BY cnt DESC LIMIT 15"
                ).fetchall()
            }
            by_source = {
                r["source"]: r["cnt"]
                for r in c.execute(
                    "SELECT source, COUNT(*) cnt FROM audit_records GROUP BY source"
                ).fetchall()
            }
            by_opinion = {
                r["opinion_type"]: r["cnt"]
                for r in c.execute(
                    "SELECT opinion_type, COUNT(*) cnt FROM audit_records "
                    "GROUP BY opinion_type"
                ).fetchall()
            }
            by_year = {
                r["yr"]: r["cnt"]
                for r in c.execute(
                    "SELECT SUBSTR(period_end,1,4) yr, COUNT(*) cnt "
                    "FROM audit_records WHERE period_end != '' "
                    "GROUP BY yr ORDER BY yr DESC LIMIT 10"
                ).fetchall()
            }
            countries_covered = c.execute(
                "SELECT COUNT(DISTINCT country) FROM audit_records"
            ).fetchone()[0]
        return {
            "total": total,
            "countries_covered": countries_covered,
            "by_region": by_region,
            "by_firm": by_firm,
            "by_source": by_source,
            "by_opinion": by_opinion,
            "by_year": by_year,
            "last_updated": datetime.utcnow().isoformat(),
        }

    def search(
        self,
        region: str = "",
        firm: str = "",
        opinion: str = "",
        year: str = "",
        entity: str = "",
        source: str = "",
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        where, params = [], []
        if region:
            where.append("region = ?"); params.append(region)
        if firm:
            where.append("firm LIKE ?"); params.append(f"%{firm}%")
        if opinion:
            where.append("opinion_type = ?"); params.append(opinion)
        if year:
            where.append("period_end LIKE ?"); params.append(f"{year}%")
        if entity:
            where.append("entity_name LIKE ?"); params.append(f"%{entity}%")
        if source:
            where.append("source = ?"); params.append(source)
        sql = "SELECT * FROM audit_records"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY period_end DESC, filing_date DESC LIMIT ? OFFSET ?"
        params += [limit, offset]
        with _LOCK, self._conn() as c:
            return [dict(r) for r in c.execute(sql, params).fetchall()]

    def region_summary(self, region: str) -> dict:
        with _LOCK, self._conn() as c:
            total = c.execute(
                "SELECT COUNT(*) FROM audit_records WHERE region=?", (region,)
            ).fetchone()[0]
            firms = {
                r["firm"] or "Unknown": r["cnt"]
                for r in c.execute(
                    "SELECT firm, COUNT(*) cnt FROM audit_records "
                    "WHERE region=? GROUP BY firm ORDER BY cnt DESC LIMIT 10",
                    (region,),
                ).fetchall()
            }
            opinions = {
                r["opinion_type"]: r["cnt"]
                for r in c.execute(
                    "SELECT opinion_type, COUNT(*) cnt FROM audit_records "
                    "WHERE region=? GROUP BY opinion_type",
                    (region,),
                ).fetchall()
            }
            years = {
                r["yr"]: r["cnt"]
                for r in c.execute(
                    "SELECT SUBSTR(period_end,1,4) yr, COUNT(*) cnt "
                    "FROM audit_records WHERE region=? AND period_end != '' "
                    "GROUP BY yr ORDER BY yr DESC LIMIT 5",
                    (region,),
                ).fetchall()
            }
            recent = [
                dict(r)
                for r in c.execute(
                    "SELECT entity_name, country, firm, period_end, "
                    "opinion_type, sector, audit_url "
                    "FROM audit_records WHERE region=? "
                    "ORDER BY period_end DESC LIMIT 10",
                    (region,),
                ).fetchall()
            ]
        return {
            "region": region,
            "total": total,
            "firms": firms,
            "opinions": opinions,
            "years": years,
            "recent": recent,
        }

    def count_by_region(self) -> dict[str, int]:
        with _LOCK, self._conn() as c:
            return {
                r["region"]: r["cnt"]
                for r in c.execute(
                    "SELECT region, COUNT(*) cnt FROM audit_records "
                    "GROUP BY region ORDER BY cnt DESC"
                ).fetchall()
            }
