"""
Middle East Regional Scrapers
Covers: DFSA (AE/Dubai), FSRA (AE/ADGM), CBUAE (AE), CMA Saudi Arabia, CBB (Bahrain), QFCRA (Qatar)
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
_AMT = re.compile(r"(?:AED|USD|SAR|BHD|QAR|KWD)?\s*([\d,]+(?:\.\d+)?)\s*(million|billion|thousand)?", re.I)
_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\s+\w+\s+\d{4}\b")


def _make_id(reg: str, text: str) -> str:
    return hashlib.sha256(f"{reg}:{text[:80]}".encode()).hexdigest()[:20]


def _parse_amt(text: str, ccy: str = "AED") -> tuple[float, str]:
    m = _AMT.search(text or "")
    if not m: return 0.0, ccy
    try: n = float(m.group(1).replace(",", ""))
    except: return 0.0, ccy
    u = (m.group(2) or "").lower()
    if u == "billion": n *= 1_000_000_000
    elif u == "million": n *= 1_000_000
    elif u == "thousand": n *= 1_000
    return n, ccy


def _scrape_generic(soup, reg: str, region: str, iso2: str, base: str, db,
                    ccy: str = "USD") -> list[dict]:
    items_data = []
    for item in soup.select("article, div.regulatory-action, li.action-item, table tbody tr, div.news-item"):
        t_el = item.select_one("h3, h2, h4, .title, td:first-child, a")
        if not t_el: continue
        title = t_el.get_text(strip=True)
        if not title or len(title) < 5: continue
        text_all = item.get_text(" ", strip=True)[:600]
        a, c = _parse_amt(text_all, ccy)
        link = item.find("a", href=True)
        href = link["href"] if link else ""
        url = href if href.startswith("http") else f"{base}{href}"
        dm = _DATE_RE.search(text_all)
        date = dm.group(0) if dm else ""
        items_data.append(dict(title=title, text_all=text_all, amount=a, currency=c, url=url, date=date))
    return items_data


def _upsert(db, row): db.upsert_regulatory_action(row)


class DFSAScraper(CorpusScraper):
    """DFSA Dubai Financial Services Authority enforcement actions."""
    jurisdiction = "AE"; region = "middle-east"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.dfsa.ae/enforcement/regulatory-actions",
            "https://www.dfsa.ae/news-and-events/press-releases",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for d in _scrape_generic(soup, "DFSA", "middle-east", "AE", "https://www.dfsa.ae", db, "USD"):
                rec_id = _make_id("DFSA", d["title"])
                _upsert(db, dict(id=rec_id, regulator="DFSA", region="middle-east",
                    jurisdiction="AE", action_type="enforcement", entity=d["title"][:200],
                    amount=d["amount"], currency=d["currency"], issued_date=d["date"],
                    summary=d["text_all"][:400], url=d["url"], source="DFSA", fetched_at=NOW))
                yield CorpusChunk(source="DFSA", regulator="DFSA", sourcebook="Regulatory_Actions",
                    rule_ref=rec_id, rule_type="enforcement", jurisdiction="AE", region="middle-east",
                    text=f"DFSA Dubai: {d['title']}.", title=d["title"], url=d["url"],
                    tags="dfsa,dubai,difc,uae,enforcement", category="enforcement",
                    severity_signal="HIGH" if d["amount"] > 50_000 else "MEDIUM")


class FSRAScraper(CorpusScraper):
    """FSRA Abu Dhabi Global Market enforcement actions."""
    jurisdiction = "AE"; region = "middle-east"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.fsra.ae/resources/enforcement-actions")
        if not resp: return
        soup = self._parse_html(resp.text)
        for d in _scrape_generic(soup, "FSRA", "middle-east", "AE", "https://www.fsra.ae", db, "USD"):
            rec_id = _make_id("FSRA", d["title"])
            _upsert(db, dict(id=rec_id, regulator="FSRA", region="middle-east",
                jurisdiction="AE", action_type="enforcement", entity=d["title"][:200],
                amount=d["amount"], currency=d["currency"], issued_date=d["date"],
                summary=d["text_all"][:400], url=d["url"], source="FSRA", fetched_at=NOW))
            yield CorpusChunk(source="FSRA", regulator="FSRA", sourcebook="Enforcement",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="AE", region="middle-east",
                text=f"FSRA ADGM: {d['title']}.", title=d["title"], url=d["url"],
                tags="fsra,adgm,abudhabi,uae,enforcement", category="enforcement")


class CMASaudiScraper(CorpusScraper):
    """CMA Saudi Arabia capital market enforcement."""
    jurisdiction = "SA"; region = "middle-east"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://cma.org.sa/en/Market/NewsAndReports/Pages/default.aspx",
            "https://cma.org.sa/en/Enforcement/Pages/default.aspx",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for d in _scrape_generic(soup, "CMA_SA", "middle-east", "SA", "https://cma.org.sa", db, "SAR"):
                rec_id = _make_id("CMA_SA", d["title"])
                _upsert(db, dict(id=rec_id, regulator="CMA_SA", region="middle-east",
                    jurisdiction="SA", action_type="enforcement", entity=d["title"][:200],
                    amount=d["amount"], currency="SAR", issued_date=d["date"],
                    summary=d["text_all"][:400], url=d["url"], source="CMA_SA", fetched_at=NOW))
                yield CorpusChunk(source="CMA_SA", regulator="CMA_SA", sourcebook="Enforcement",
                    rule_ref=rec_id, rule_type="enforcement", jurisdiction="SA", region="middle-east",
                    text=f"CMA Saudi Arabia: {d['title']}.", title=d["title"], url=d["url"],
                    tags="cma,saudi_arabia,securities,enforcement", category="enforcement")


class CBBScraper(CorpusScraper):
    """Central Bank of Bahrain enforcement actions."""
    jurisdiction = "BH"; region = "middle-east"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.cbb.gov.bh/enforcement-actions/")
        if not resp: return
        soup = self._parse_html(resp.text)
        for d in _scrape_generic(soup, "CBB", "middle-east", "BH", "https://www.cbb.gov.bh", db, "BHD"):
            rec_id = _make_id("CBB", d["title"])
            _upsert(db, dict(id=rec_id, regulator="CBB", region="middle-east",
                jurisdiction="BH", action_type="enforcement", entity=d["title"][:200],
                amount=d["amount"], currency="BHD", issued_date=d["date"],
                summary=d["text_all"][:400], url=d["url"], source="CBB", fetched_at=NOW))
            yield CorpusChunk(source="CBB", regulator="CBB", sourcebook="Enforcement",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="BH", region="middle-east",
                text=f"CBB Bahrain: {d['title']}.", title=d["title"], url=d["url"],
                tags="cbb,bahrain,banking,enforcement", category="enforcement")


async def run_middle_east(limit: int = 0) -> int:
    total = 0
    for Cls in (DFSAScraper, FSRAScraper, CMASaudiScraper, CBBScraper):
        s = Cls()
        async for _ in s.scrape():
            total += 1
            if limit and total >= limit: break
    print(f"[Middle East] {total} actions stored")
    return total


if __name__ == "__main__":
    asyncio.run(run_middle_east())
