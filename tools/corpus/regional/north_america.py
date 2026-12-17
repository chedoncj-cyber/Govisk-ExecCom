"""
North America Regional Scrapers
Covers: SEC (US), FinCEN (US), OCC (US), FINTRAC (CA), OSFI (CA), CNBV (MX)
All free — no API keys required.
"""
from __future__ import annotations
import asyncio, hashlib, re, sys, xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from corpus.scraper_base import CorpusScraper, CorpusChunk
from intel_corpus_db import get_intel_db

NOW = datetime.utcnow().isoformat()
_AMT = re.compile(r"\$\s*([\d,]+(?:\.\d+)?)\s*(million|billion|thousand)?", re.I)
_DATE_RE = re.compile(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}\b", re.I)


def _parse_amount(text: str) -> tuple[float, str]:
    m = _AMT.search(text or "")
    if not m: return 0.0, "USD"
    n = float(m.group(1).replace(",", ""))
    unit = (m.group(2) or "").lower()
    if unit == "billion":  n *= 1_000_000_000
    elif unit == "million": n *= 1_000_000
    elif unit == "thousand": n *= 1_000
    return n, "USD"


def _make_id(reg: str, text: str) -> str:
    return hashlib.sha256(f"{reg}:{text[:80]}".encode()).hexdigest()[:20]


def _upsert(db, row: dict):
    db.upsert_regulatory_action(row)


class SECScraper(CorpusScraper):
    """SEC litigation releases via RSS — enforcement actions, civil penalties."""
    jurisdiction = "US"; region = "north-america"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for feed_url in [
            "https://www.sec.gov/rss/litigation/litreleases.xml",
            "https://www.sec.gov/rss/litigation/admin.xml",
        ]:
            resp = await self._get(feed_url)
            if not resp: continue
            try: root = ET.fromstring(resp.content)
            except Exception: continue
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            items = root.findall(".//item") or root.findall(".//atom:entry", ns)
            for item in items:
                title = (item.findtext("title") or item.findtext("atom:title", namespaces=ns) or "").strip()
                link  = (item.findtext("link") or item.findtext("atom:link", namespaces=ns) or "").strip()
                desc  = (item.findtext("description") or item.findtext("atom:summary", namespaces=ns) or "").strip()
                date  = (item.findtext("pubDate") or item.findtext("atom:published", namespaces=ns) or "")[:10]
                amount, currency = _parse_amount(title + " " + desc)
                rec_id = _make_id("SEC", title)
                _upsert(db, dict(id=rec_id, regulator="SEC", region="north-america",
                    jurisdiction="US", action_type="enforcement", entity=title[:200],
                    amount=amount, currency=currency, issued_date=date,
                    summary=self._clean(desc)[:500], url=link, source="SEC_RSS", fetched_at=NOW))
                yield CorpusChunk(source="SEC", regulator="SEC", sourcebook="Litigation_Releases",
                    rule_ref=rec_id, rule_type="enforcement", jurisdiction="US", region="north-america",
                    text=f"SEC action: {title}. {self._clean(desc)[:300]}",
                    title=title, url=link, tags="sec,enforcement,us,securities", category="enforcement",
                    severity_signal="HIGH" if amount > 1_000_000 else "MEDIUM")


class FinCENScraper(CorpusScraper):
    """FinCEN civil money penalties — AML/BSA enforcement."""
    jurisdiction = "US"; region = "north-america"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.fincen.gov/news/civil-money-penalties")
        if not resp: return
        soup = self._parse_html(resp.text)
        rows = soup.select("table tbody tr")
        for row in rows:
            cells = [td.get_text(strip=True) for td in row.find_all("td")]
            if len(cells) < 2: continue
            entity, *rest = cells
            amount_text = " ".join(rest)
            amount, currency = _parse_amount(amount_text)
            link_el = row.find("a", href=True)
            url = link_el["href"] if link_el else ""
            rec_id = _make_id("FINCEN", entity + amount_text[:40])
            _upsert(db, dict(id=rec_id, regulator="FINCEN", region="north-america",
                jurisdiction="US", action_type="civil_money_penalty", entity=entity,
                amount=amount, currency=currency, issued_date=rest[-1] if rest else "",
                summary=amount_text[:300], url=url, source="FINCEN", fetched_at=NOW))
            yield CorpusChunk(source="FINCEN", regulator="FINCEN", sourcebook="CMP",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="US", region="north-america",
                text=f"FinCEN penalty: {entity}. Amount: ${amount:,.0f}.",
                title=entity, tags="fincen,aml,bsa,us,penalty", category="enforcement",
                severity_signal="HIGH" if amount > 500_000 else "MEDIUM")


class FINTRACScraper(CorpusScraper):
    """FINTRAC (Canada) administrative monetary penalties."""
    jurisdiction = "CA"; region = "north-america"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://fintrac-canafe.canada.ca/pen/1-eng")
        if not resp: return
        soup = self._parse_html(resp.text)
        for item in soup.select("div.provisional.gc-article, article, table tbody tr"):
            title_el = item.select_one("h3, h4, td:first-child")
            if not title_el: continue
            entity = self._clean(title_el.get_text())
            if not entity or len(entity) < 3: continue
            text_all = self._clean(item.get_text())
            amount, currency = _parse_amount(text_all)
            currency = "CAD"
            dm = _DATE_RE.search(text_all)
            date = dm.group(0) if dm else ""
            link = item.find("a", href=True)
            url = "https://fintrac-canafe.canada.ca" + link["href"] if link and link["href"].startswith("/") else (link["href"] if link else "")
            rec_id = _make_id("FINTRAC", entity + date)
            _upsert(db, dict(id=rec_id, regulator="FINTRAC", region="north-america",
                jurisdiction="CA", action_type="administrative_penalty", entity=entity,
                amount=amount, currency=currency, issued_date=date,
                summary=text_all[:400], url=url, source="FINTRAC", fetched_at=NOW))
            yield CorpusChunk(source="FINTRAC", regulator="FINTRAC", sourcebook="Penalties",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="CA", region="north-america",
                text=f"FINTRAC penalty: {entity}. CAD {amount:,.0f}.",
                title=entity, tags="fintrac,aml,canada,penalty", category="enforcement",
                severity_signal="HIGH" if amount > 100_000 else "MEDIUM")


async def run_north_america(limit: int = 0) -> int:
    total = 0
    for Cls in (SECScraper, FinCENScraper, FINTRACScraper):
        s = Cls()
        async for _ in s.scrape():
            total += 1
            if limit and total >= limit: break
    print(f"[North America] {total} actions stored")
    return total


if __name__ == "__main__":
    asyncio.run(run_north_america())
