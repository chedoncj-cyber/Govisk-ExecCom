"""
CISA Known Exploited Vulnerabilities (KEV) Scraper
Free JSON feed — no API key required.
https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
"""
from __future__ import annotations

import asyncio
import sys
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

import httpx

from .scraper_base import CorpusScraper, CorpusChunk

sys.path.insert(0, str(Path(__file__).parent.parent))
from intel_corpus_db import get_intel_db  # noqa: E402

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
NOW = datetime.utcnow().isoformat()


class CISAKEVScraper(CorpusScraper):
    """CISA Known Exploited Vulnerabilities — single JSON download."""

    jurisdiction = "US"
    region       = "north-america"

    def __init__(self):
        super().__init__(rate_limit_rps=2.0)

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        resp = await self._get(KEV_URL, timeout=60)
        if not resp:
            print("[CISA KEV] Download failed")
            return

        try:
            data = resp.json()
        except Exception as e:
            print(f"[CISA KEV] JSON parse error: {e}")
            return

        vulns = data.get("vulnerabilities", [])
        db = get_intel_db()

        for v in vulns:
            cve_id = str(v.get("cveID", "")).strip()
            if not cve_id:
                continue

            row = {
                "cve_id":      cve_id,
                "vendor":      str(v.get("vendorProject", "")).strip(),
                "product":     str(v.get("product", "")).strip(),
                "vuln_name":   str(v.get("vulnerabilityName", "")).strip(),
                "date_added":  str(v.get("dateAdded", "")).strip(),
                "description": str(v.get("shortDescription", "")).strip(),
                "action":      str(v.get("requiredAction", "")).strip(),
                "due_date":    str(v.get("dueDate", "")).strip(),
                "ransomware":  str(v.get("knownRansomwareCampaignUse", "Unknown")).strip(),
                "fetched_at":  NOW,
            }
            db.upsert_kev(row)

            yield CorpusChunk(
                source="CISA_KEV",
                regulator="CISA",
                sourcebook="Known_Exploited_Vulnerabilities",
                rule_ref=cve_id,
                rule_type="cve",
                jurisdiction="US",
                region="north-america",
                text=(
                    f"{cve_id}: {row['vuln_name']}. "
                    f"Vendor: {row['vendor']} | Product: {row['product']}. "
                    f"{row['description']} Required action: {row['action']}"
                ),
                title=f"{cve_id} — {row['vuln_name']}",
                tags=f"cve,kev,cisa,cyber,{row['vendor'].lower().replace(' ','_')}",
                category="cyber",
                severity_signal="HIGH" if row["ransomware"] == "Known" else "MEDIUM",
            )

        print(f"[CISA KEV] Done — {len(vulns)} vulnerabilities stored")


async def run_cisa(limit: int = 0) -> int:
    s = CISAKEVScraper()
    count = 0
    async for _ in s.scrape():
        count += 1
        if limit and count >= limit:
            break
    return count


if __name__ == "__main__":
    asyncio.run(run_cisa())
