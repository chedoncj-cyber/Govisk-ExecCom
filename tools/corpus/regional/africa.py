"""
Africa Regional Scrapers
Covers: FSCA (South Africa), CBN (Nigeria), SEC Nigeria, CMA Kenya, CMA Ghana, FRA Egypt
All free — no API keys required.
"""
from __future__ import annotations
import asyncio, hashlib, re, sys
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from corpus.scraper_base import CorpusScraper, CorpusChunk
from intel_corpus_db import get_intel_db

NOW = datetime.utcnow().isoformat()
_AMT = re.compile(r"(?:ZAR|R\s|NGN|₦|KES|KSh|GHS|GH₵|EGP|£E)?\s*([\d,]+(?:\.\d+)?)\s*(million|billion|thousand)?", re.I)
_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\s+\w+\s+\d{4}\b")


def _make_id(reg: str, text: str) -> str:
    return hashlib.sha256(f"{reg}:{text[:80]}".encode()).hexdigest()[:20]


def _parse_amt(text: str, ccy: str) -> tuple[float, str]:
    m = _AMT.search(text or "")
    if not m: return 0.0, ccy
    try: n = float(m.group(1).replace(",", ""))
    except: return 0.0, ccy
    u = (m.group(2) or "").lower()
    if u == "billion": n *= 1_000_000_000
    elif u == "million": n *= 1_000_000
    elif u == "thousand": n *= 1_000
    return n, ccy


def _upsert(db, row): db.upsert_regulatory_action(row)


class FSCAScraper(CorpusScraper):
    """FSCA South Africa enforcement actions."""
    jurisdiction = "ZA"; region = "southern-africa"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.fsca.co.za/Enforcement%20Actions/Pages/default.aspx",
            "https://www.fsca.co.za/News/Pages/default.aspx",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for item in soup.select("div.ms-listviewtable tr, article, li"):
                cells = item.find_all("td")
                entity = ""
                text_all = self._clean(item.get_text())
                if cells:
                    entity = self._clean(cells[0].get_text())
                else:
                    t_el = item.select_one("h3, h2, a, strong")
                    if t_el: entity = self._clean(t_el.get_text())
                if not entity or len(entity) < 4: continue
                a, c = _parse_amt(text_all, "ZAR")
                link_el = item.find("a", href=True)
                href = link_el["href"] if link_el else ""
                url_full = href if href.startswith("http") else f"https://www.fsca.co.za{href}"
                dm = _DATE_RE.search(text_all)
                date = dm.group(0) if dm else ""
                rec_id = _make_id("FSCA", entity + date)
                _upsert(db, dict(id=rec_id, regulator="FSCA", region="southern-africa",
                    jurisdiction="ZA", action_type="enforcement", entity=entity[:200],
                    amount=a, currency=c, issued_date=date,
                    summary=text_all[:400], url=url_full, source="FSCA", fetched_at=NOW))
                yield CorpusChunk(source="FSCA", regulator="FSCA", sourcebook="Enforcement",
                    rule_ref=rec_id, rule_type="enforcement", jurisdiction="ZA", region="southern-africa",
                    text=f"FSCA South Africa: {entity}.", title=entity, url=url_full,
                    tags="fsca,south_africa,enforcement,securities", category="enforcement",
                    severity_signal="HIGH" if a > 500_000 else "MEDIUM")


class CBNScraper(CorpusScraper):
    """Central Bank of Nigeria sanctions and regulatory actions."""
    jurisdiction = "NG"; region = "west-africa"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.cbn.gov.ng/Supervision/banks.asp",
            "https://www.cbn.gov.ng/Sanctions/",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for item in soup.select("table tbody tr, article, div.news-item"):
                t_el = item.select_one("td:first-child, h3, h2, a")
                if not t_el: continue
                entity = self._clean(t_el.get_text())
                if not entity or len(entity) < 3: continue
                text_all = self._clean(item.get_text())
                a, c = _parse_amt(text_all, "NGN")
                link_el = item.find("a", href=True)
                href = link_el["href"] if link_el else ""
                url_full = href if href.startswith("http") else f"https://www.cbn.gov.ng{href}"
                dm = _DATE_RE.search(text_all)
                date = dm.group(0) if dm else ""
                rec_id = _make_id("CBN", entity + date)
                _upsert(db, dict(id=rec_id, regulator="CBN", region="west-africa",
                    jurisdiction="NG", action_type="sanction", entity=entity[:200],
                    amount=a, currency=c, issued_date=date,
                    summary=text_all[:400], url=url_full, source="CBN", fetched_at=NOW))
                yield CorpusChunk(source="CBN", regulator="CBN", sourcebook="Sanctions",
                    rule_ref=rec_id, rule_type="sanction", jurisdiction="NG", region="west-africa",
                    text=f"CBN Nigeria: {entity}.", title=entity, url=url_full,
                    tags="cbn,nigeria,banking,sanction", category="enforcement")


class CMAKenyaScraper(CorpusScraper):
    """Capital Markets Authority Kenya enforcement actions."""
    jurisdiction = "KE"; region = "east-africa"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.cma.or.ke/enforcement/")
        if not resp: return
        soup = self._parse_html(resp.text)
        for item in soup.select("article, li, table tbody tr, div.case-item"):
            t_el = item.select_one("h3, h2, td:first-child, a, strong")
            if not t_el: continue
            entity = self._clean(t_el.get_text())
            if not entity or len(entity) < 4: continue
            text_all = self._clean(item.get_text())
            a, c = _parse_amt(text_all, "KES")
            link_el = item.find("a", href=True)
            href = link_el["href"] if link_el else ""
            url_full = href if href.startswith("http") else f"https://www.cma.or.ke{href}"
            dm = _DATE_RE.search(text_all)
            date = dm.group(0) if dm else ""
            rec_id = _make_id("CMA_KE", entity + date)
            _upsert(db, dict(id=rec_id, regulator="CMA_KE", region="east-africa",
                jurisdiction="KE", action_type="enforcement", entity=entity[:200],
                amount=a, currency=c, issued_date=date,
                summary=text_all[:400], url=url_full, source="CMA_KE", fetched_at=NOW))
            yield CorpusChunk(source="CMA_KE", regulator="CMA_KE", sourcebook="Enforcement",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="KE", region="east-africa",
                text=f"CMA Kenya: {entity}.", title=entity, url=url_full,
                tags="cma,kenya,securities,enforcement", category="enforcement")


async def run_africa(limit: int = 0) -> int:
    total = 0
    for Cls in (FSCAScraper, CBNScraper, CMAKenyaScraper):
        s = Cls()
        async for _ in s.scrape():
            total += 1
            if limit and total >= limit: break
    print(f"[Africa] {total} actions stored")
    return total


if __name__ == "__main__":
    asyncio.run(run_africa())
