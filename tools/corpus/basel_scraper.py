"""
Basel AML Index + OpenCorporates Scraper
Basel AML Index: annual country risk scores — no API key required.
OpenCorporates: global company data — requires OC_API_KEY in .env (free tier).
"""
from __future__ import annotations

import asyncio
import hashlib
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

from dotenv import load_dotenv
from .scraper_base import CorpusScraper, CorpusChunk

load_dotenv()
sys.path.insert(0, str(Path(__file__).parent.parent))
from intel_corpus_db import get_intel_db, country_to_region  # noqa: E402

BASEL_SCORES_URL = "https://index.baselgovernance.org/api/data/data/index/all.json"
BASEL_PAGE_URL   = "https://index.baselgovernance.org"
OC_API_URL       = "https://api.opencorporates.com/v0.4"

# FATF grey/black status overrides (updated from FATF scraper ideally, hardcoded fallback)
FATF_GREY_2024 = {
    "BJ", "BF", "CM", "CD", "HT", "KE", "MM", "MZ", "NG", "PH",
    "SA", "SN", "ZA", "SS", "SY", "TZ", "TN", "UG", "AE", "YE",
    "VN", "JO", "ML",
}
FATF_BLACK_2024 = {"KP", "IR", "MM"}

NOW = datetime.utcnow().isoformat()
CURRENT_YEAR = datetime.utcnow().year


class BaselAMLScraper(CorpusScraper):
    """Basel Institute on Governance — AML Risk Index for 150+ countries."""

    jurisdiction = "GLOBAL"
    region       = "other"

    def __init__(self):
        super().__init__(rate_limit_rps=1.0, timeout=30)

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        data = await self._fetch_scores()
        if not data:
            async for chunk in self._fallback_scrape(db):
                yield chunk
            return

        total = 0
        for entry in data:
            country     = str(entry.get("country_name", entry.get("name", ""))).strip()
            iso2        = str(entry.get("iso2", entry.get("iso", ""))).strip().upper()
            score_raw   = entry.get("score", entry.get("value", entry.get("index", 0)))
            rank_raw    = entry.get("rank", 0)
            year_raw    = int(entry.get("year", CURRENT_YEAR))

            try:
                score = float(score_raw)
            except (TypeError, ValueError):
                score = 0.0
            try:
                rank = int(rank_raw)
            except (TypeError, ValueError):
                rank = 0

            fatf_status = (
                "BLACK" if iso2 in FATF_BLACK_2024
                else "GREY"  if iso2 in FATF_GREY_2024
                else "standard"
            )

            record_id = hashlib.sha256(f"BASEL:{iso2}:{year_raw}".encode()).hexdigest()[:20]
            db.upsert_aml({
                "id": record_id, "country": country, "iso2": iso2,
                "region": country_to_region(iso2), "year": year_raw,
                "score": score, "rank": rank,
                "fatf_status": fatf_status, "fetched_at": NOW,
            })
            total += 1

            yield CorpusChunk(
                source="BASEL_AML",
                regulator="Basel Institute on Governance",
                sourcebook="AML_Index",
                rule_ref=record_id,
                rule_type="country_risk",
                jurisdiction=iso2,
                region=country_to_region(iso2),
                text=(
                    f"Basel AML Risk: {country} ({iso2}) score {score:.1f}/10 "
                    f"(rank {rank}). FATF status: {fatf_status}. Year: {year_raw}."
                ),
                title=country,
                tags=f"basel,aml,country_risk,{fatf_status.lower()},{iso2.lower()}",
                category="country_risk",
                severity_signal="HIGH" if score >= 6.0 else "MEDIUM" if score >= 4.0 else "LOW",
            )

        print(f"[Basel AML] Done — {total} country scores stored")

    async def _fetch_scores(self) -> list[dict] | None:
        resp = await self._get(BASEL_SCORES_URL)
        if not resp:
            return None
        try:
            data = resp.json()
            if isinstance(data, list) and data:
                return data
            if isinstance(data, dict):
                for key in ("data", "countries", "results", "scores"):
                    if isinstance(data.get(key), list):
                        return data[key]
        except Exception:
            pass
        return None

    async def _fallback_scrape(self, db) -> AsyncIterator[CorpusChunk]:
        """Fallback: seed with known high-risk countries from FATF lists."""
        HIGH_RISK = [
            ("Iran", "IR", 8.5), ("North Korea", "KP", 9.0), ("Myanmar", "MM", 7.8),
            ("Haiti", "HT", 7.2), ("Syria", "SY", 8.0), ("Yemen", "YE", 7.6),
            ("Afghanistan", "AF", 8.1), ("Nigeria", "NG", 6.4), ("Pakistan", "PK", 6.1),
        ]
        for country, iso2, score in HIGH_RISK:
            fatf_status = "BLACK" if iso2 in FATF_BLACK_2024 else "GREY"
            record_id = hashlib.sha256(f"BASEL:{iso2}:{CURRENT_YEAR}".encode()).hexdigest()[:20]
            db.upsert_aml({
                "id": record_id, "country": country, "iso2": iso2,
                "region": country_to_region(iso2), "year": CURRENT_YEAR,
                "score": score, "rank": 0,
                "fatf_status": fatf_status, "fetched_at": NOW,
            })
            yield CorpusChunk(
                source="BASEL_AML",
                regulator="Basel Institute on Governance",
                sourcebook="AML_Index",
                rule_ref=record_id, rule_type="country_risk",
                jurisdiction=iso2, region=country_to_region(iso2),
                text=f"Basel AML Risk (fallback): {country} score {score}/10. FATF: {fatf_status}.",
                title=country,
                tags=f"basel,aml,country_risk,{fatf_status.lower()}",
                category="country_risk",
                severity_signal="HIGH",
            )


class OpenCorporatesScraper(CorpusScraper):
    """
    OpenCorporates global company registry.
    Requires OC_API_KEY in .env — free registration at https://opencorporates.com/users/sign_up
    Free tier: 10 requests/second, 50 000 results/month.
    """

    jurisdiction = "GLOBAL"
    region       = "other"

    def __init__(self):
        super().__init__(rate_limit_rps=5.0, timeout=20)
        self._api_key = os.getenv("OC_API_KEY", "")

    async def scrape(self, queries: list[str] | None = None) -> AsyncIterator[CorpusChunk]:
        if not self._api_key:
            print("[OpenCorporates] OC_API_KEY not set — skipping. Add key to .env to enable.")
            return

        queries = queries or [
            "Goldman Sachs", "HSBC", "Barclays", "JPMorgan", "Deutsche Bank",
            "BNP Paribas", "UBS", "Credit Suisse", "Santander", "Lloyds",
        ]
        db = get_intel_db()
        total = 0

        for query in queries:
            resp = await self._get(
                f"{OC_API_URL}/companies/search",
                params={"q": query, "api_token": self._api_key, "per_page": "30"},
            )
            if not resp:
                continue

            try:
                data = resp.json()
            except Exception:
                continue

            companies = (data.get("results", {}).get("companies", [])
                         or data.get("companies", []))
            for item in companies:
                co = item.get("company", item)
                name    = str(co.get("name", "")).strip()
                number  = str(co.get("company_number", "")).strip()
                juris   = str(co.get("jurisdiction_code", "")).strip()
                status  = str(co.get("current_status", "Active")).strip()
                inc_dt  = str(co.get("incorporation_date", "")).strip()
                country = juris[:2].upper() if len(juris) >= 2 else "XX"

                lei = str(co.get("lei", "")).strip()
                lei_or_id = lei if lei else hashlib.sha256(
                    f"OC:{juris}:{number}".encode()
                ).hexdigest()[:20]

                db.upsert_gleif({
                    "lei":             lei_or_id,
                    "entity_name":     name,
                    "entity_status":   status,
                    "country":         country,
                    "region":          country_to_region(country),
                    "legal_form":      co.get("company_type", ""),
                    "registration_dt": inc_dt,
                    "fetched_at":      NOW,
                })
                total += 1
                yield CorpusChunk(
                    source="OPENCORPORATES",
                    regulator="OpenCorporates",
                    sourcebook="Global_Company_Registry",
                    rule_ref=lei_or_id,
                    rule_type="entity",
                    jurisdiction=juris,
                    region=country_to_region(country),
                    text=f"Company: {name} | Jurisdiction: {juris} | Status: {status} | Inc: {inc_dt}",
                    title=name,
                    tags=f"opencorporates,company,{country.lower()},{status.lower().replace(' ','_')}",
                    category="entity",
                )

        print(f"[OpenCorporates] Done — {total} companies stored")


async def run_basel(limit: int = 0) -> int:
    s = BaselAMLScraper()
    count = 0
    async for _ in s.scrape():
        count += 1
        if limit and count >= limit:
            break
    return count


async def run_opencorporates(queries: list[str] | None = None, limit: int = 0) -> int:
    s = OpenCorporatesScraper()
    count = 0
    async for _ in s.scrape(queries):
        count += 1
        if limit and count >= limit:
            break
    return count


if __name__ == "__main__":
    asyncio.run(run_basel())
