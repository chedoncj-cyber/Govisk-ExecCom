"""
Offshore / Caribbean Regional Scrapers
Covers: CIMA (Cayman Islands), BMA (Bermuda), FSC BVI, CBTT (Trinidad & Tobago)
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
_AMT = re.compile(r"(?:USD|CI\$|BMD|US\$|\$)?\s*([\d,]+(?:\.\d+)?)\s*(million|billion|thousand)?", re.I)
_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\s+\w+\s+\d{4}\b")


def _make_id(reg: str, text: str) -> str:
    return hashlib.sha256(f"{reg}:{text[:80]}".encode()).hexdigest()[:20]


def _parse_amt(text: str, ccy: str = "USD") -> tuple[float, str]:
    m = _AMT.search(text or "")
    if not m: return 0.0, ccy
    try: n = float(m.group(1).replace(",", ""))
    except: return 0.0, ccy
    u = (m.group(2) or "").lower()
    if u == "billion": n *= 1_000_000_000
    elif u == "million": n *= 1_000_000
    elif u == "thousand": n *= 1_000
    return n, ccy


def _scrape_enforcement(soup, reg, region, iso2, base, db):
    rows = []
    for item in soup.select("article, li, table tbody tr, div.enforcement-action, div.news-item"):
        t_el = item.select_one("h3, h2, h4, td:first-child, a, .title")
        if not t_el: continue
        title = t_el.get_text(strip=True)
        if not title or len(title) < 5: continue
        text_all = item.get_text(" ", strip=True)
        a, c = _parse_amt(text_all)
        link_el = item.find("a", href=True)
        href = link_el["href"] if link_el else ""
        url = href if href.startswith("http") else f"{base}{href}"
        dm = _DATE_RE.search(text_all)
        date = dm.group(0) if dm else ""
        rows.append(dict(title=title, text=text_all[:400], amount=a, currency=c, url=url, date=date))
    return rows


def _upsert(db, row): db.upsert_regulatory_action(row)


class CIMAScraper(CorpusScraper):
    """CIMA Cayman Islands Monetary Authority enforcement actions."""
    jurisdiction = "KY"; region = "caribbean"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.cima.ky/enforcement-actions",
            "https://www.cima.ky/enforcement",
            "https://www.cima.ky/news-publications",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for d in _scrape_enforcement(soup, "CIMA", "caribbean", "KY", "https://www.cima.ky", db):
                rec_id = _make_id("CIMA", d["title"])
                _upsert(db, dict(id=rec_id, regulator="CIMA", region="caribbean",
                    jurisdiction="KY", action_type="enforcement", entity=d["title"][:200],
                    amount=d["amount"], currency=d["currency"], issued_date=d["date"],
                    summary=d["text"][:400], url=d["url"], source="CIMA", fetched_at=NOW))
                yield CorpusChunk(source="CIMA", regulator="CIMA", sourcebook="Enforcement",
                    rule_ref=rec_id, rule_type="enforcement", jurisdiction="KY", region="caribbean",
                    text=f"CIMA Cayman: {d['title']}.", title=d["title"], url=d["url"],
                    tags="cima,cayman,offshore,enforcement,fund", category="enforcement",
                    severity_signal="HIGH" if d["amount"] > 50_000 else "MEDIUM")


class BMAScraper(CorpusScraper):
    """Bermuda Monetary Authority enforcement actions."""
    jurisdiction = "BM"; region = "caribbean"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.bma.bm/enforcement",
            "https://www.bma.bm/news-and-publications",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for d in _scrape_enforcement(soup, "BMA", "caribbean", "BM", "https://www.bma.bm", db):
                rec_id = _make_id("BMA", d["title"])
                _upsert(db, dict(id=rec_id, regulator="BMA", region="caribbean",
                    jurisdiction="BM", action_type="enforcement", entity=d["title"][:200],
                    amount=d["amount"], currency="BMD", issued_date=d["date"],
                    summary=d["text"][:400], url=d["url"], source="BMA", fetched_at=NOW))
                yield CorpusChunk(source="BMA", regulator="BMA", sourcebook="Enforcement",
                    rule_ref=rec_id, rule_type="enforcement", jurisdiction="BM", region="caribbean",
                    text=f"BMA Bermuda: {d['title']}.", title=d["title"], url=d["url"],
                    tags="bma,bermuda,offshore,enforcement,insurance", category="enforcement")


class FSCBVIScraper(CorpusScraper):
    """BVI Financial Services Commission regulatory actions."""
    jurisdiction = "VG"; region = "caribbean"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.bvifsc.vg/regulatory-actions",
            "https://www.bvifsc.vg/news-and-announcements",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for d in _scrape_enforcement(soup, "FSC_BVI", "caribbean", "VG", "https://www.bvifsc.vg", db):
                rec_id = _make_id("FSC_BVI", d["title"])
                _upsert(db, dict(id=rec_id, regulator="FSC_BVI", region="caribbean",
                    jurisdiction="VG", action_type="enforcement", entity=d["title"][:200],
                    amount=d["amount"], currency="USD", issued_date=d["date"],
                    summary=d["text"][:400], url=d["url"], source="FSC_BVI", fetched_at=NOW))
                yield CorpusChunk(source="FSC_BVI", regulator="FSC_BVI", sourcebook="Regulatory_Actions",
                    rule_ref=rec_id, rule_type="enforcement", jurisdiction="VG", region="caribbean",
                    text=f"BVI FSC: {d['title']}.", title=d["title"], url=d["url"],
                    tags="fsc,bvi,offshore,enforcement,fund", category="enforcement")


async def run_offshore(limit: int = 0) -> int:
    total = 0
    for Cls in (CIMAScraper, BMAScraper, FSCBVIScraper):
        s = Cls()
        async for _ in s.scrape():
            total += 1
            if limit and total >= limit: break
    print(f"[Offshore/Caribbean] {total} actions stored")
    return total


if __name__ == "__main__":
    asyncio.run(run_offshore())
