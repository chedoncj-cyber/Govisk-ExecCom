"""
ICO Enforcement Actions Scraper
UK Information Commissioner's Office — data protection fines, enforcement notices.
No API key required. Scrapes: https://ico.org.uk/action-weve-taken/enforcement/
"""
from __future__ import annotations

import asyncio
import hashlib
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

from .scraper_base import CorpusScraper, CorpusChunk

sys.path.insert(0, str(Path(__file__).parent.parent))
from intel_corpus_db import get_intel_db  # noqa: E402

ICO_BASE = "https://ico.org.uk"
ICO_ENFORCEMENT_URL = f"{ICO_BASE}/action-weve-taken/enforcement/"
NOW = datetime.utcnow().isoformat()

_AMOUNT_RE = re.compile(r"£([\d,]+(?:\.\d+)?)")
_DATE_RE   = re.compile(r"\d{1,2}\s+\w+\s+\d{4}")


class ICOEnforcementScraper(CorpusScraper):
    """ICO enforcement actions — monetary penalties, enforcement notices, undertakings."""

    jurisdiction = "UK"
    region       = "uk"

    def __init__(self):
        super().__init__(rate_limit_rps=0.5)  # be gentle with ICO servers

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        page = 1
        total = 0

        while True:
            url = ICO_ENFORCEMENT_URL if page == 1 else f"{ICO_ENFORCEMENT_URL}?page={page}"
            resp = await self._get(url)
            if not resp:
                break

            soup = self._parse_html(resp.text)
            items = soup.select("article.results-item, div.search-result, li.search-results__item")

            if not items:
                items = soup.select("div.case-entry, div.enforcement-case")

            if not items:
                rows = soup.select("table tbody tr")
                for row in rows:
                    cells = row.find_all("td")
                    if len(cells) < 2:
                        continue
                    entity = self._clean(cells[0].get_text())
                    summary = self._clean(cells[-1].get_text() if len(cells) > 2 else "")
                    link_tag = cells[0].find("a", href=True)
                    url_detail = ICO_BASE + link_tag["href"] if link_tag else ""
                    amount_match = _AMOUNT_RE.search(summary)
                    amount = float(amount_match.group(1).replace(",", "")) if amount_match else 0.0
                    record_id = hashlib.sha256(f"ICO:{entity}:{summary[:40]}".encode()).hexdigest()[:20]
                    db.upsert_ico({
                        "id": record_id, "entity": entity, "sector": "",
                        "action_type": "enforcement", "amount": amount,
                        "issued_date": "", "summary": summary,
                        "url": url_detail, "fetched_at": NOW,
                    })
                    total += 1
                    yield CorpusChunk(
                        source="ICO", regulator="ICO", sourcebook="Enforcement",
                        rule_ref=record_id, rule_type="enforcement",
                        jurisdiction="UK", region="uk",
                        text=f"ICO enforcement: {entity}. {summary}",
                        title=entity, tags="ico,gdpr,data_protection,enforcement,uk",
                        category="enforcement",
                        severity_signal="HIGH" if amount > 100000 else "MEDIUM",
                    )
                if rows:
                    page += 1
                    continue
                break

            for item in items:
                entity_el = item.select_one("h3, h2, .title, .case-name, strong")
                entity = self._clean(entity_el.get_text() if entity_el else "")
                if not entity:
                    continue

                summary_el = item.select_one("p, .summary, .description, .snippet")
                summary = self._clean(summary_el.get_text() if summary_el else "")

                link_el = item.select_one("a[href]")
                url_detail = ""
                if link_el:
                    href = link_el["href"]
                    url_detail = href if href.startswith("http") else ICO_BASE + href

                amount_match = _AMOUNT_RE.search(summary + entity)
                amount = float(amount_match.group(1).replace(",", "")) if amount_match else 0.0

                date_match = _DATE_RE.search(item.get_text())
                issued_date = date_match.group(0) if date_match else ""

                meta_el = item.select_one(".meta, .case-type, .action-type")
                action_type = self._clean(meta_el.get_text() if meta_el else "enforcement")

                sector_el = item.select_one(".sector, .industry")
                sector = self._clean(sector_el.get_text() if sector_el else "")

                record_id = hashlib.sha256(f"ICO:{entity}:{issued_date}".encode()).hexdigest()[:20]
                db.upsert_ico({
                    "id": record_id, "entity": entity, "sector": sector,
                    "action_type": action_type, "amount": amount,
                    "issued_date": issued_date, "summary": summary,
                    "url": url_detail, "fetched_at": NOW,
                })
                total += 1
                yield CorpusChunk(
                    source="ICO", regulator="ICO", sourcebook="Enforcement",
                    rule_ref=record_id, rule_type="enforcement",
                    jurisdiction="UK", region="uk",
                    text=f"ICO {action_type}: {entity}. Fine: £{amount:,.0f}. {summary}",
                    title=entity, tags="ico,gdpr,data_protection,enforcement,uk",
                    category="enforcement",
                    severity_signal="HIGH" if amount > 100000 else "MEDIUM",
                )

            next_btn = soup.select_one("a[rel='next'], .pagination__next, a.next")
            if not next_btn:
                break
            page += 1
            if page > 20:
                break

        print(f"[ICO] Done — {total} enforcement actions stored")


async def run_ico(limit: int = 0) -> int:
    s = ICOEnforcementScraper()
    count = 0
    async for _ in s.scrape():
        count += 1
        if limit and count >= limit:
            break
    return count


if __name__ == "__main__":
    asyncio.run(run_ico())
