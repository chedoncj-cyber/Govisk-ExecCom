"""
FCA Financial Services Register Scraper
Free public API — no API key required.
Fetches authorised firms from the FCA Register REST API.
API: https://register.fca.org.uk/services/V0.1/Firm/search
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

FCA_REG_BASE = "https://register.fca.org.uk/services/V0.1"
FCA_SEARCH   = f"{FCA_REG_BASE}/Firm/search"

# Top UK financial-sector search terms to populate the register corpus
SEED_QUERIES = [
    "bank", "investment", "insurance", "credit", "payment",
    "asset management", "wealth", "broker", "trading", "custody",
    "mortgage", "fund", "fintech", "securities", "pension",
]

NOW = datetime.utcnow().isoformat()


class FCARegisterScraper(CorpusScraper):
    """FCA Financial Services Register — authorised firms."""

    jurisdiction = "UK"
    region       = "uk"

    def __init__(self):
        super().__init__(rate_limit_rps=0.5, timeout=20)

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        seen: set[str] = set()
        total = 0

        for query in SEED_QUERIES:
            resp = await self._get(
                FCA_SEARCH,
                params={"q": query, "type": "firm"},
                headers={**self.headers, "Accept": "application/json"},
            )
            if not resp:
                continue

            try:
                data = resp.json()
            except Exception:
                continue

            firms = data.get("Data", [])
            for firm in firms:
                frn = str(firm.get("FRN", "")).strip()
                if not frn or frn in seen:
                    continue
                seen.add(frn)

                name    = str(firm.get("Organisation Name", "")).strip()
                status  = str(firm.get("Status", "Authorised")).strip()
                country = str(firm.get("Country", "GB")).strip()

                permissions = firm.get("Permissions", [])
                if isinstance(permissions, list):
                    perms_str = ",".join(str(p.get("Permission", "")) for p in permissions)
                else:
                    perms_str = str(permissions)

                db.upsert_fca_register({
                    "firm_ref":   frn,
                    "firm_name":  name,
                    "status":     status,
                    "permissions": perms_str[:500],
                    "country":    country,
                    "region":     country_to_region(country),
                    "authorised": str(firm.get("Authorised Since", "")),
                    "fetched_at": NOW,
                })
                total += 1

                yield CorpusChunk(
                    source="FCA_REGISTER",
                    regulator="FCA",
                    sourcebook="Financial_Services_Register",
                    rule_ref=frn,
                    rule_type="authorisation",
                    jurisdiction="UK",
                    region="uk",
                    text=(
                        f"FCA Authorised firm: {name} (FRN {frn}). "
                        f"Status: {status}. Permissions: {perms_str[:200]}"
                    ),
                    title=name,
                    tags=f"fca,register,authorised,firm,uk,{status.lower().replace(' ','_')}",
                    category="fca_register",
                )

        print(f"[FCA Register] Done — {total} firms stored")

    async def lookup_firm(self, frn: str) -> dict | None:
        """Direct FRN lookup for real-time due diligence checks."""
        resp = await self._get(
            f"{FCA_REG_BASE}/Firm/{frn}",
            headers={**self.headers, "Accept": "application/json"},
        )
        if not resp:
            return None
        try:
            return resp.json()
        except Exception:
            return None


async def run_fca_register(limit: int = 0) -> int:
    s = FCARegisterScraper()
    count = 0
    async for _ in s.scrape():
        count += 1
        if limit and count >= limit:
            break
    return count


if __name__ == "__main__":
    asyncio.run(run_fca_register())
