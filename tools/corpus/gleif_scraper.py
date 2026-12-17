"""
GLEIF Legal Entity Identifier (LEI) Scraper
Free public API — no API key required.
API: https://api.gleif.org/api/v1/lei-records
Fetches LEI records for major financial-sector countries to build an entity corpus.
"""
from __future__ import annotations

import asyncio
import sys
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

from .scraper_base import CorpusScraper, CorpusChunk

sys.path.insert(0, str(Path(__file__).parent.parent))
from intel_corpus_db import get_intel_db, country_to_region  # noqa: E402

GLEIF_API = "https://api.gleif.org/api/v1/lei-records"

# Priority countries for the platform's 23 regions — financial hubs
PRIORITY_COUNTRIES = [
    "GB", "US", "DE", "FR", "NL", "LU", "IE", "CH",
    "JP", "HK", "SG", "AU", "CA", "SE", "NO", "DK",
    "AE", "SA", "IN", "ZA", "BR", "KY",
]

NOW = datetime.utcnow().isoformat()


class GLEIFScraper(CorpusScraper):
    """GLEIF LEI Registry — financial entity identifiers."""

    jurisdiction = "GLOBAL"
    region       = "other"

    def __init__(self):
        super().__init__(rate_limit_rps=2.0, timeout=30)

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        total = 0

        for country in PRIORITY_COUNTRIES:
            count = 0
            page = 1

            while page <= 5:  # max 5 pages (200 records) per country
                resp = await self._get(
                    GLEIF_API,
                    params={
                        "filter[entity.legalAddress.country]": country,
                        "filter[entity.status]": "ACTIVE",
                        "page[size]": "200",
                        "page[number]": str(page),
                    },
                    headers={**self.headers, "Accept": "application/vnd.api+json"},
                )
                if not resp:
                    break

                try:
                    data = resp.json()
                except Exception:
                    break

                records = data.get("data", [])
                if not records:
                    break

                for rec in records:
                    attrs = rec.get("attributes", {})
                    entity = attrs.get("entity", {})
                    reg    = attrs.get("registration", {})

                    lei         = str(rec.get("id", "")).strip()
                    entity_name = str(entity.get("legalName", {}).get("name", "")).strip()
                    if not lei or not entity_name:
                        continue

                    entity_status = str(entity.get("status", "ACTIVE")).strip()
                    legal_form    = str(entity.get("legalForm", {}).get("id", "")).strip()
                    reg_date      = str(reg.get("initialRegistrationDate", ""))[:10]

                    db.upsert_gleif({
                        "lei":             lei,
                        "entity_name":     entity_name,
                        "entity_status":   entity_status,
                        "country":         country,
                        "region":          country_to_region(country),
                        "legal_form":      legal_form,
                        "registration_dt": reg_date,
                        "fetched_at":      NOW,
                    })
                    count += 1
                    total += 1

                    yield CorpusChunk(
                        source="GLEIF",
                        regulator="GLEIF",
                        sourcebook="LEI_Registry",
                        rule_ref=lei,
                        rule_type="entity",
                        jurisdiction=country,
                        region=country_to_region(country),
                        effective_date=reg_date,
                        text=f"LEI Entity: {entity_name} | LEI: {lei} | Country: {country} | Status: {entity_status}",
                        title=entity_name,
                        tags=f"lei,gleif,entity,{country.lower()},{entity_status.lower()}",
                        category="entity",
                    )

                meta = data.get("meta", {})
                total_pages = meta.get("pagination", {}).get("lastPage", 1)
                if page >= min(total_pages, 5):
                    break
                page += 1

            print(f"[GLEIF] {country}: {count} entities")

        print(f"[GLEIF] Done — {total} LEI entities stored")


async def run_gleif(limit: int = 0) -> int:
    s = GLEIFScraper()
    count = 0
    async for _ in s.scrape():
        count += 1
        if limit and count >= limit:
            break
    return count


if __name__ == "__main__":
    asyncio.run(run_gleif())
