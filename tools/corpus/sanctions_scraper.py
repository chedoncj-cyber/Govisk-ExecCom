"""
Sanctions Scraper — OFSI (UK) + FATF Grey/Black Lists
No API key required. OFSI: Excel download via GOV.UK page. FATF: HTML scrape.
"""
from __future__ import annotations

import asyncio
import hashlib
import re
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

import httpx

from .scraper_base import CorpusScraper, CorpusChunk

# Lazy import — intel_corpus_db lives in tools/, not corpus/
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from intel_corpus_db import get_intel_db, country_to_region  # noqa: E402


OFSI_INDEX_URL = (
    "https://www.gov.uk/government/publications/"
    "financial-sanctions-consolidated-list-of-targets"
)

FATF_URL = (
    "https://www.fatf-gafi.org/en/topics/"
    "high-risk-and-other-monitored-jurisdictions.html"
)

NOW = datetime.utcnow().isoformat()


class OFSIScraper(CorpusScraper):
    """OFSI UK Consolidated Sanctions List — Excel download."""

    jurisdiction = "UK"
    region       = "uk"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        xlsx_url = await self._find_ofsi_xlsx()
        if not xlsx_url:
            print("[OFSI] Could not locate xlsx download link")
            return

        resp = await self._get(xlsx_url)
        if not resp:
            print(f"[OFSI] Download failed: {xlsx_url}")
            return

        try:
            import io
            import openpyxl
            wb = openpyxl.load_workbook(io.BytesIO(resp.content), read_only=True, data_only=True)
            ws = wb.active
            headers = [str(c.value or "").strip().lower() for c in next(ws.iter_rows(min_row=1, max_row=1))]
            db = get_intel_db()
            count = 0
            for row in ws.iter_rows(min_row=2, values_only=True):
                r = dict(zip(headers, row))
                name = str(r.get("name 6", r.get("name", ""))).strip()
                if not name or name.lower() == "none":
                    continue
                country_raw = str(r.get("country", r.get("nationality", ""))).strip()
                iso2 = _iso2_from_name(country_raw)
                record_id = hashlib.sha256(f"OFSI:{name}:{country_raw}".encode()).hexdigest()[:20]
                db.upsert_sanction({
                    "id": record_id,
                    "source": "OFSI",
                    "type": str(r.get("group type", r.get("entity type", "entity"))).strip(),
                    "name": name,
                    "aliases": str(r.get("name 1", "")),
                    "country": iso2,
                    "region": country_to_region(iso2),
                    "regime": str(r.get("regime", "")).strip(),
                    "reference": str(r.get("unique id", r.get("reference", ""))).strip(),
                    "listed_date": str(r.get("listed on", r.get("date listed", ""))).strip(),
                    "status": "active",
                    "raw_text": f"{name} | {country_raw} | {r.get('regime','')}",
                    "fetched_at": NOW,
                })
                count += 1
                if count % 500 == 0:
                    print(f"[OFSI] {count} records processed")
                yield CorpusChunk(
                    source="OFSI",
                    regulator="OFSI",
                    sourcebook="UK_Sanctions",
                    rule_ref=record_id,
                    rule_type="sanctions",
                    jurisdiction="UK",
                    region="uk",
                    text=f"OFSI Sanctioned entity: {name} | Country: {country_raw} | Regime: {r.get('regime','')}",
                    title=name,
                    tags="sanctions,ofsi,uk",
                    category="sanctions",
                )
            print(f"[OFSI] Done — {count} sanctions records stored")
        except Exception as e:
            print(f"[OFSI] Parse error: {e}")

    async def _find_ofsi_xlsx(self) -> str | None:
        resp = await self._get(OFSI_INDEX_URL)
        if not resp:
            return None
        soup = self._parse_html(resp.text)
        for link in soup.find_all("a", href=True):
            href = link["href"]
            if "consolidated" in href.lower() and href.endswith((".xlsx", ".ods", ".csv")):
                if href.startswith("/"):
                    return f"https://assets.publishing.service.gov.uk{href}"
                if href.startswith("http"):
                    return href
        # fallback: any assets.publishing link with xlsx
        for link in soup.find_all("a", href=True):
            href = link["href"]
            if "assets.publishing" in href and href.endswith((".xlsx", ".ods")):
                return href
        return None


class FATFScraper(CorpusScraper):
    """FATF Grey List (enhanced monitoring) + Black List (call for action)."""

    jurisdiction = "GLOBAL"
    region       = "other"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        resp = await self._get(FATF_URL, timeout=45)
        if not resp:
            print("[FATF] Could not reach FATF website")
            return

        soup = self._parse_html(resp.text)
        db = get_intel_db()
        count = 0

        for section in soup.find_all(["section", "div", "article"]):
            heading = section.find(["h2", "h3", "h4"])
            if not heading:
                continue
            heading_text = heading.get_text(strip=True).lower()
            if "call for action" in heading_text or "black list" in heading_text:
                status = "FATF_BLACK"
            elif "enhanced monitoring" in heading_text or "grey list" in heading_text:
                status = "FATF_GREY"
            else:
                continue

            for li in section.find_all("li"):
                country_name = self._clean(li.get_text())
                if not country_name or len(country_name) > 60:
                    continue
                iso2 = _iso2_from_name(country_name)
                record_id = hashlib.sha256(f"FATF:{status}:{country_name}".encode()).hexdigest()[:20]
                db.upsert_sanction({
                    "id": record_id,
                    "source": status,
                    "type": "country",
                    "name": country_name,
                    "aliases": "",
                    "country": iso2,
                    "region": country_to_region(iso2),
                    "regime": "FATF",
                    "reference": "",
                    "listed_date": "",
                    "status": "active",
                    "raw_text": f"FATF {status}: {country_name}",
                    "fetched_at": NOW,
                })
                count += 1
                yield CorpusChunk(
                    source="FATF",
                    regulator="FATF",
                    sourcebook="FATF_Lists",
                    rule_ref=record_id,
                    rule_type="fatf_list",
                    jurisdiction="GLOBAL",
                    region=country_to_region(iso2),
                    text=f"FATF {status.replace('_',' ')}: {country_name}",
                    title=country_name,
                    tags=f"fatf,{status.lower()},country_risk",
                    category="sanctions",
                )

        print(f"[FATF] Done — {count} countries stored")


# ── ISO-2 lookup (name → code) ────────────────────────────────────────────────
_NAME_TO_ISO2: dict[str, str] = {
    "united kingdom": "GB", "uk": "GB", "great britain": "GB",
    "united states": "US", "usa": "US", "united states of america": "US",
    "russia": "RU", "russian federation": "RU",
    "china": "CN", "people's republic of china": "CN",
    "iran": "IR", "islamic republic of iran": "IR",
    "north korea": "KP", "democratic people's republic of korea": "KP",
    "syria": "SY", "syrian arab republic": "SY",
    "belarus": "BY", "ukraine": "UA", "myanmar": "MM", "burma": "MM",
    "cuba": "CU", "venezuela": "VE", "nicaragua": "NI",
    "afghanistan": "AF", "mali": "ML", "burkina faso": "BF",
    "democratic republic of the congo": "CD", "congo": "CG",
    "ethiopia": "ET", "haiti": "HT", "somalia": "SO",
    "south sudan": "SS", "sudan": "SD", "yemen": "YE",
    "pakistan": "PK", "united arab emirates": "AE",
    "saudi arabia": "SA", "turkey": "TR", "turkiye": "TR",
    "israel": "IL", "iran": "IR", "iraq": "IQ",
    "morocco": "MA", "nigeria": "NG", "ghana": "GH",
    "kenya": "KE", "tanzania": "TZ", "uganda": "UG",
    "south africa": "ZA", "egypt": "EG", "algeria": "DZ",
    "india": "IN", "indonesia": "ID", "vietnam": "VN",
    "philippines": "PH", "cambodia": "KH",
}


def _iso2_from_name(name: str) -> str:
    return _NAME_TO_ISO2.get(name.strip().lower(), "XX")


async def run_sanctions(limit: int = 0) -> int:
    db = get_intel_db()
    total = 0
    for Scraper in (OFSIScraper, FATFScraper):
        s = Scraper()
        async for _ in s.scrape():
            total += 1
            if limit and total >= limit:
                break
    return total


if __name__ == "__main__":
    asyncio.run(run_sanctions())
