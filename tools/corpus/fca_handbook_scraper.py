"""
FCA Handbook CASS Scraper
Scrapes actual rule text from handbook.fca.org.uk for CASS chapters 1-14,
plus key SYSC/SUP/PRIN chapters relevant to client asset reports.

This gives report generators REAL, current rule text instead of LLM training data.
Stores in intel_corpus_db.fca_handbook table.

Chapters scraped:
  CASS 1–1A   General (scope, oversight function)
  CASS 2–3    Collateral, MiFID business
  CASS 5      Client money (non-MiFID)
  CASS 6      Custody rules
  CASS 7      Client money rules
  CASS 7A     Client money distribution
  CASS 10     CASS resolution pack
  SYSC 4      General organisational requirements
  SYSC 6      Compliance, internal audit, financial crime
  SYSC 10     Conflicts of interest
  SUP 15      Notifications to FCA
  PRIN        Principles for Businesses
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

HB_BASE = "https://www.handbook.fca.org.uk/handbook"
NOW = datetime.utcnow().isoformat()

# (chapter_id, url_path, label, priority)
CHAPTERS: list[tuple[str, str, str, int]] = [
    # CASS — highest priority
    ("CASS/1",   "CASS/1",   "CASS 1 — Application and general provisions",        1),
    ("CASS/1A",  "CASS/1A",  "CASS 1A — CASS operational oversight",               1),
    ("CASS/2",   "CASS/2",   "CASS 2 — Client money (mandates)",                   2),
    ("CASS/3",   "CASS/3",   "CASS 3 — Collateral",                                2),
    ("CASS/5",   "CASS/5",   "CASS 5 — Client money: non-MiFID business",          1),
    ("CASS/6",   "CASS/6",   "CASS 6 — Custody rules",                             1),
    ("CASS/7",   "CASS/7",   "CASS 7 — Client money rules",                        1),
    ("CASS/7A",  "CASS/7A",  "CASS 7A — Client money distribution and transfer",   1),
    ("CASS/10",  "CASS/10",  "CASS 10 — CASS resolution pack",                     1),
    # Governance / reporting
    ("SYSC/4",   "SYSC/4",   "SYSC 4 — General organisational requirements",       2),
    ("SYSC/6",   "SYSC/6",   "SYSC 6 — Compliance, internal audit, financial crime",2),
    ("SYSC/10",  "SYSC/10",  "SYSC 10 — Conflicts of interest",                    3),
    ("SUP/15",   "SUP/15",   "SUP 15 — Notifications to the FCA",                  2),
    ("PRIN",     "PRIN",     "PRIN — Principles for Businesses",                   3),
]


class FCAHandbookScraper(CorpusScraper):
    """Scrapes FCA Handbook chapter/section pages for rule text."""

    jurisdiction = "UK"
    region       = "uk"

    def __init__(self):
        super().__init__(rate_limit_rps=0.3)  # be gentle with handbook.fca.org.uk

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        _ensure_handbook_table(db)
        total = 0
        for chapter_id, url_path, label, _ in CHAPTERS:
            async for chunk in self._scrape_chapter(chapter_id, url_path, label, db):
                total += 1
                yield chunk
        print(f"[FCA Handbook] Done — {total} sections stored")

    async def _scrape_chapter(
        self, chapter_id: str, url_path: str, label: str, db
    ) -> AsyncIterator[CorpusChunk]:
        url = f"{HB_BASE}/{url_path}"
        resp = await self._get(url)
        if not resp:
            print(f"  [{chapter_id}] No response — skipping")
            return

        soup = self._parse_html(resp.text)

        # Try to find section links for multi-page chapters
        section_links: list[str] = []
        for a in soup.select("a[href]"):
            href = a.get("href", "")
            if f"/{url_path}/" in href or href.startswith(f"/handbook/{url_path}/"):
                full = href if href.startswith("http") else f"https://www.handbook.fca.org.uk{href}"
                if full not in section_links:
                    section_links.append(full)

        # Always process the chapter index page itself
        pages_to_process = [(url, f"{chapter_id}/index")]
        for sl in section_links[:20]:  # cap at 20 sub-sections per chapter
            sec_id = sl.split("/")[-1] or sl.split("/")[-2]
            pages_to_process.append((sl, f"{chapter_id}/{sec_id}"))

        for page_url, section_id in pages_to_process:
            if page_url != url:
                await asyncio.sleep(1 / 0.3)  # rate limit
                resp = await self._get(page_url)
                if not resp:
                    continue
                soup = self._parse_html(resp.text)

            # Extract rule text — handbook uses div.handbook-rule, article, or main
            content_el = (
                soup.select_one("div.handbook-content, article.handbook-article, main, div#content")
            )
            if not content_el:
                continue

            # Remove nav/header/footer
            for tag in content_el.select("nav, header, footer, .breadcrumb, .pagination, script, style"):
                tag.decompose()

            rule_text = self._clean(content_el.get_text())
            if len(rule_text) < 50:
                continue

            # Extract last-modified date from page
            issued_date = ""
            date_el = soup.select_one("time, .last-modified, .date, meta[name='dc.date']")
            if date_el:
                issued_date = self._clean(
                    date_el.get("datetime") or date_el.get("content") or date_el.get_text()
                )
            if not issued_date:
                dm = re.search(r"\d{1,2}\s+\w+\s+\d{4}|\d{4}-\d{2}-\d{2}", rule_text)
                if dm:
                    issued_date = dm.group(0)

            # Title from page h1 or the chapter label
            title_el = soup.select_one("h1")
            title = self._clean(title_el.get_text() if title_el else label)

            record_id = hashlib.sha256(
                f"FCA_HB:{section_id}:{title[:60]}".encode()
            ).hexdigest()[:20]

            # Store in fca_handbook table
            _upsert_handbook(db, {
                "id":          record_id,
                "chapter":     chapter_id,
                "section":     section_id,
                "title":       title,
                "rule_text":   rule_text[:4000],
                "url":         page_url,
                "issued_date": issued_date,
                "fetched_at":  NOW,
            })

            yield CorpusChunk(
                source="FCA_HANDBOOK",
                regulator="FCA",
                sourcebook="HANDBOOK",
                rule_ref=section_id,
                rule_type="rule_text",
                jurisdiction="UK",
                region="uk",
                effective_date=issued_date,
                text=f"FCA Handbook {chapter_id}: {title}. {rule_text[:600]}",
                title=title,
                url=page_url,
                tags=f"fca,handbook,{chapter_id.lower().replace('/','_')},uk",
                category="rule_text",
                severity_signal="LOW",
            )

        print(f"  [{chapter_id}] {len(pages_to_process)} pages scraped")


def _ensure_handbook_table(db) -> None:
    """Create fca_handbook table if it doesn't exist yet."""
    with db._conn() as cx:
        cx.execute("""
            CREATE TABLE IF NOT EXISTS fca_handbook (
                id           TEXT PRIMARY KEY,
                chapter      TEXT NOT NULL,
                section      TEXT NOT NULL,
                title        TEXT NOT NULL,
                rule_text    TEXT,
                url          TEXT,
                issued_date  TEXT,
                fetched_at   TEXT NOT NULL
            )
        """)
        cx.execute("CREATE INDEX IF NOT EXISTS idx_hb_chapter ON fca_handbook(chapter)")
        cx.execute("CREATE INDEX IF NOT EXISTS idx_hb_section ON fca_handbook(section)")
        cx.execute("CREATE INDEX IF NOT EXISTS idx_hb_title   ON fca_handbook(title COLLATE NOCASE)")


def _upsert_handbook(db, row: dict) -> None:
    with db._conn() as cx:
        cx.execute("""
            INSERT INTO fca_handbook (id, chapter, section, title, rule_text, url, issued_date, fetched_at)
            VALUES (:id, :chapter, :section, :title, :rule_text, :url, :issued_date, :fetched_at)
            ON CONFLICT(id) DO UPDATE SET
                rule_text   = excluded.rule_text,
                issued_date = excluded.issued_date,
                fetched_at  = excluded.fetched_at
        """, row)


async def run_fca_handbook(limit: int = 0) -> int:
    s = FCAHandbookScraper()
    count = 0
    async for _ in s.scrape():
        count += 1
        if limit and count >= limit:
            break
    return count


if __name__ == "__main__":
    asyncio.run(run_fca_handbook())
