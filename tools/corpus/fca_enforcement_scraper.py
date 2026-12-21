"""
FCA Enforcement Scraper
Scrapes live enforcement notices and final notices from fca.org.uk.
Stores CASS-tagged results in intel_corpus_db.fca_enforcement.
No API key required.

Sources:
  - https://www.fca.org.uk/enforcement/enforcement-notices
  - https://www.fca.org.uk/enforcement/final-notices
  - https://www.fca.org.uk/enforcement/decision-notices
  - https://www.fca.org.uk/enforcement/warning-notices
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
NOW = datetime.utcnow().isoformat()

NOTICE_SOURCES = {
    "final_notice":    f"{FCA_BASE}/enforcement/final-notices",
    "enforcement":     f"{FCA_BASE}/enforcement/enforcement-notices",
    "decision_notice": f"{FCA_BASE}/enforcement/decision-notices",
    "warning_notice":  f"{FCA_BASE}/enforcement/warning-notices",
}

_DATE_RE   = re.compile(r"\d{1,2}\s+\w+\s+\d{4}")
_AMOUNT_RE = re.compile(r"[£$€]\s*[\d,]+(?:\.\d+)?(?:\s*(?:million|m|bn|k))?", re.IGNORECASE)

_CASS_KEYWORDS = [
    "cass", "client asset", "client money", "client fund",
    "segregation", "cass 6", "cass 7", "cass 10",
    "client money segregation", "client asset sourcebook",
    "reconciliation", "cass oversight", "cass resolution",
]

_TOPIC_KEYWORDS = {
    "cass":      _CASS_KEYWORDS,
    "aml":       ["anti-money laundering", "aml", "money laundering", "terrorist financing"],
    "cyber":     ["cyber", "operational resilience", "it failure", "system outage", "ps21"],
    "smcr":      ["senior manager", "smcr", "certification regime", "conduct rules", "fit and proper"],
    "market":    ["market abuse", "insider dealing", "market manipulation", "mifid"],
    "consumer":  ["consumer duty", "consumer protection", "fair value", "vulnerability", "treating customers"],
    "financial_crime": ["fraud", "financial crime", "bribery", "corruption", "sanctions breach"],
    "capital":   ["capital requirement", "capital adequacy", "liquidity", "icaap", "srep"],
}


def _is_cass(text: str) -> bool:
    t = text.lower()
    return any(kw in t for kw in _CASS_KEYWORDS)


def _extract_topics(text: str) -> list[str]:
    t = text.lower()
    return [topic for topic, kws in _TOPIC_KEYWORDS.items() if any(kw in t for kw in kws)]


def _extract_amount(text: str) -> float:
    m = _AMOUNT_RE.search(text)
    if not m:
        return 0.0
    raw = m.group(0)
    num = re.sub(r"[£$€,\s]", "", raw)
    multiplier = 1.0
    if re.search(r"million|m\b", raw, re.I):
        multiplier = 1_000_000
    elif re.search(r"bn\b", raw, re.I):
        multiplier = 1_000_000_000
    elif re.search(r"k\b", raw, re.I):
        multiplier = 1_000
    try:
        return float(num) * multiplier
    except ValueError:
        return 0.0


def _extract_rules(text: str) -> str:
    """Extract rule references like CASS 6.1, SYSC 4.1, SUP 15, MAR 1 etc."""
    rules = re.findall(
        r"\b(?:CASS|SYSC|SUP|PRIN|MAR|DEPP|EG|CONC|MCOB|BCOBS|COBS|IPRU|IFPRU|BIPRU|DTR)\s*\d+(?:\.\d+)*\b",
        text, re.IGNORECASE
    )
    return ", ".join(sorted(set(r.upper() for r in rules))) if rules else ""


class FCAEnforcementScraper(CorpusScraper):
    """Scrapes FCA enforcement, final, decision, and warning notices."""

    jurisdiction = "UK"
    region       = "uk"

    def __init__(self):
        super().__init__(rate_limit_rps=0.5)

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        total = 0
        for notice_type, url in NOTICE_SOURCES.items():
            async for chunk in self._scrape_notice_list(notice_type, url, db):
                total += 1
                yield chunk
        print(f"[FCA Enforcement] Done — {total} notices stored")

    async def _scrape_notice_list(
        self, notice_type: str, url: str, db
    ) -> AsyncIterator[CorpusChunk]:
        page = 1
        while True:
            paged = url if page == 1 else f"{url}?page={page}"
            resp = await self._get(paged)
            if not resp:
                break

            soup = self._parse_html(resp.text)

            items = soup.select(
                "article.results-item, "
                "div.search-result, "
                "li.results__list-item, "
                "div.publication-item, "
                "div.results-list > div"
            )
            if not items:
                break

            found_any = False
            for item in items:
                title_el = item.select_one("h3, h2, h4, .title, a")
                title = self._clean(title_el.get_text() if title_el else "")
                if not title:
                    continue
                found_any = True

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

                full_text = f"{title} {description}"
                topics    = _extract_topics(full_text)
                rules     = _extract_rules(full_text)
                amount    = _extract_amount(full_text)
                cass_flag = 1 if _is_cass(full_text) else 0

                record_id = hashlib.sha256(
                    f"FCA_ENF:{notice_type}:{title[:80]}".encode()
                ).hexdigest()[:20]

                row = {
                    "id":           record_id,
                    "notice_type":  notice_type,
                    "entity":       _extract_entity(title),
                    "entity_type":  "firm",
                    "action_type":  notice_type.replace("_", " ").title(),
                    "amount":       amount,
                    "currency":     "GBP",
                    "issued_date":  date_text,
                    "summary":      description or title,
                    "cass_related": cass_flag,
                    "topics":       ",".join(topics),
                    "rules_breached": rules,
                    "url":          detail_url,
                    "fetched_at":   NOW,
                    "source_snippet": "",
                    "source_title":   title,
                }
                db.upsert_fca_enforcement(row)

                # Also store in regulatory_actions for cross-region queries
                db.upsert_regulatory_action({
                    "id":           f"RA_{record_id}",
                    "regulator":    "FCA",
                    "region":       "uk",
                    "jurisdiction": "UK",
                    "action_type":  notice_type.replace("_", " ").title(),
                    "entity":       row["entity"],
                    "amount":       amount,
                    "currency":     "GBP",
                    "issued_date":  date_text,
                    "summary":      description or title,
                    "url":          detail_url,
                    "source":       "FCA Enforcement",
                    "fetched_at":   NOW,
                    "source_snippet": "",
                    "source_title":   title,
                })

                yield CorpusChunk(
                    source=f"FCA_ENFORCEMENT",
                    regulator="FCA",
                    sourcebook="ENFORCEMENT",
                    rule_ref=rules or record_id,
                    rule_type="enforcement",
                    jurisdiction="UK",
                    region="uk",
                    effective_date=date_text,
                    text=f"FCA {notice_type.replace('_',' ').title()}: {title}. {description}",
                    title=title,
                    url=detail_url,
                    tags=f"fca,enforcement,{notice_type},{','.join(topics)},uk",
                    category="enforcement_action",
                    severity_signal="HIGH" if amount > 1_000_000 else "MEDIUM" if amount > 0 else "LOW",
                )

            if not found_any:
                break

            next_btn = soup.select_one("a[rel='next'], .pagination__next, a.next-page")
            if not next_btn:
                break
            page += 1
            if page > 15:
                break


def _extract_entity(title: str) -> str:
    """Best-effort entity name from notice title.
    FCA titles typically: 'Final Notice: Firm Name Ltd' or 'Firm Name Ltd fined...'
    """
    for sep in (":", "–", "-", "—"):
        if sep in title:
            part = title.split(sep, 1)[-1].strip()
            if 3 < len(part) < 100:
                return part
    return title[:80]


def get_fca_enforcement(
    cass_only: bool = False,
    notice_type: str = "",
    limit: int = 50,
) -> list[dict]:
    """Query fca_enforcement table. Used by report generators."""
    db = get_intel_db()
    sql = "SELECT * FROM fca_enforcement WHERE 1=1"
    params: list = []
    if cass_only:
        sql += " AND cass_related = 1"
    if notice_type:
        sql += " AND notice_type = ?"
        params.append(notice_type)
    sql += " ORDER BY issued_date DESC LIMIT ?"
    params.append(min(limit, 200))
    import sqlite3
    with db._conn() as cx:
        return [dict(r) for r in cx.execute(sql, params).fetchall()]


async def run_fca_enforcement(limit: int = 0) -> int:
    s = FCAEnforcementScraper()
    count = 0
    async for _ in s.scrape():
        count += 1
        if limit and count >= limit:
            break
    return count


if __name__ == "__main__":
    asyncio.run(run_fca_enforcement())
