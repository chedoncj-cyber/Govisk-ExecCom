"""
FCA Policy Publications Scraper
Scrapes: Consultation Papers (CPs), Policy Statements (PSs),
         Discussion Papers (DPs), Thematic Reviews (TRs), Market Watch newsletters.
No API key required.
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

FCA_BASE = "https://www.fca.org.uk"
SOURCES = {
    "CP": f"{FCA_BASE}/publications/consultation-papers",
    "PS": f"{FCA_BASE}/publications/policy-statements",
    "DP": f"{FCA_BASE}/publications/discussion-papers",
    "MW": f"{FCA_BASE}/publications/newsletters/market-watch",
    "TR": f"{FCA_BASE}/publications/thematic-reviews",
}

_REF_RE  = re.compile(r"\b(CP|PS|DP|MW|TR)\d{2}/\d+\b", re.IGNORECASE)
_DATE_RE = re.compile(r"\d{1,2}\s+\w+\s+\d{4}")
NOW = datetime.utcnow().isoformat()


class FCAPolicyScraper(CorpusScraper):
    """FCA Consultation Papers, Policy Statements, Market Watch, Thematic Reviews."""

    jurisdiction = "UK"
    region       = "uk"

    def __init__(self):
        super().__init__(rate_limit_rps=0.5)

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        total = 0
        for doc_type, url in SOURCES.items():
            async for chunk in self._scrape_page(doc_type, url, db):
                total += 1
                yield chunk
        print(f"[FCA Policy] Done — {total} policy publications stored")

    async def _scrape_page(self, doc_type: str, url: str,
                           db) -> AsyncIterator[CorpusChunk]:
        page = 1
        while True:
            paged_url = url if page == 1 else f"{url}?page={page}"
            resp = await self._get(paged_url)
            if not resp:
                break

            soup = self._parse_html(resp.text)

            items = soup.select(
                "article.results-item, "
                "div.search-result, "
                "li.results__list-item, "
                "div.publication-item"
            )

            if not items:
                items = soup.select("div.results-list > div, ul.results > li")

            if not items:
                break

            for item in items:
                title_el = item.select_one("h3, h2, h4, .title, a")
                title = self._clean(title_el.get_text() if title_el else "")
                if not title:
                    continue

                link_el = item.select_one("a[href]")
                detail_url = ""
                if link_el:
                    href = link_el.get("href", "")
                    detail_url = href if href.startswith("http") else FCA_BASE + href

                desc_el = item.select_one("p, .summary, .description")
                description = self._clean(desc_el.get_text() if desc_el else "")

                date_el = item.select_one("time, .date, .meta-date, .published")
                date_text = ""
                if date_el:
                    date_text = self._clean(date_el.get("datetime", date_el.get_text()))
                if not date_text:
                    dm = _DATE_RE.search(item.get_text())
                    if dm:
                        date_text = dm.group(0)

                ref_match = _REF_RE.search(title)
                ref = ref_match.group(0).upper() if ref_match else ""

                topics = _extract_topics(title + " " + description)
                record_id = hashlib.sha256(
                    f"FCA_POLICY:{doc_type}:{title[:60]}".encode()
                ).hexdigest()[:20]

                db.upsert_fca_policy({
                    "id": record_id, "ref": ref, "type": doc_type,
                    "title": title, "issued_date": date_text,
                    "description": description, "url": detail_url,
                    "topics": ",".join(topics), "fetched_at": NOW,
                })

                yield CorpusChunk(
                    source=f"FCA_{doc_type}",
                    regulator="FCA",
                    sourcebook=doc_type,
                    rule_ref=ref or record_id,
                    rule_type="policy",
                    jurisdiction="UK",
                    region="uk",
                    effective_date=date_text,
                    text=f"FCA {doc_type} {ref}: {title}. {description}",
                    title=title,
                    url=detail_url,
                    tags=f"fca,{doc_type.lower()},regulatory,uk,{','.join(topics)}",
                    category="regulatory_change",
                )

            next_btn = soup.select_one("a[rel='next'], .pagination__next, a.next-page")
            if not next_btn:
                break
            page += 1
            if page > 10:
                break


_TOPIC_KEYWORDS = {
    "cass": ["cass", "client asset", "client money", "segregation"],
    "aml": ["aml", "anti-money laundering", "financial crime", "money laundering"],
    "cyber": ["cyber", "operational resilience", "ps21", "it", "technology"],
    "smcr": ["smcr", "senior manager", "certification regime", "conduct rules"],
    "mifid": ["mifid", "mifir", "best execution", "market transparency"],
    "esg": ["esg", "climate", "sustainability", "tcfd", "green finance"],
    "consumer": ["consumer duty", "consumer protection", "fair value", "vulnerability"],
    "crypto": ["crypto", "cryptoasset", "digital asset", "stablecoin", "defi"],
}


def _extract_topics(text: str) -> list[str]:
    text_lower = text.lower()
    return [topic for topic, keywords in _TOPIC_KEYWORDS.items()
            if any(kw in text_lower for kw in keywords)]


async def run_fca_policy(limit: int = 0) -> int:
    s = FCAPolicyScraper()
    count = 0
    async for _ in s.scrape():
        count += 1
        if limit and count >= limit:
            break
    return count


if __name__ == "__main__":
    asyncio.run(run_fca_policy())
