"""
Latin America Regional Scrapers
Covers: CVM (Brazil), BCB (Brazil), CNV (Argentina), SFC (Colombia), CMF (Chile)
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
_AMT = re.compile(r"(?:BRL|R\$|USD|\$|ARS|CLP|COP|PEN)?\s*([\d,\.]+(?:\.\d+)?)\s*(million|billion|thousand|milh[oõ]es|bilh[oõ]es)?", re.I)
_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{4}\b|\b\d{1,2}\s+de\s+\w+\s+de\s+\d{4}\b", re.I)


def _make_id(reg: str, text: str) -> str:
    return hashlib.sha256(f"{reg}:{text[:80]}".encode()).hexdigest()[:20]


def _parse_amt(text: str, ccy: str) -> tuple[float, str]:
    m = _AMT.search(text or "")
    if not m: return 0.0, ccy
    try:
        s = m.group(1).replace(".", "").replace(",", ".")
        n = float(s)
    except: return 0.0, ccy
    u = (m.group(2) or "").lower()
    if any(x in u for x in ["billion","bilh"]): n *= 1_000_000_000
    elif any(x in u for x in ["million","milh"]): n *= 1_000_000
    elif "thousand" in u: n *= 1_000
    return n, ccy


def _upsert(db, row): db.upsert_regulatory_action(row)


class CVMBrazilScraper(CorpusScraper):
    """CVM Brazil securities enforcement actions."""
    jurisdiction = "BR"; region = "latin-america"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.gov.br/cvm/en/enforcement/",
            "https://www.gov.br/cvm/en/news/",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for item in soup.select("article, div.tileItem, li.navTreeItem, div.news-item"):
                t_el = item.select_one("h2, h3, h4, a, .tileHeadline")
                if not t_el: continue
                title = self._clean(t_el.get_text())
                if not title or len(title) < 5: continue
                text_all = self._clean(item.get_text())
                a, c = _parse_amt(text_all, "BRL")
                link_el = item.find("a", href=True)
                href = link_el["href"] if link_el else ""
                url_full = href if href.startswith("http") else f"https://www.gov.br{href}"
                dm = _DATE_RE.search(text_all)
                date = dm.group(0) if dm else ""
                rec_id = _make_id("CVM", title)
                _upsert(db, dict(id=rec_id, regulator="CVM", region="latin-america",
                    jurisdiction="BR", action_type="enforcement", entity=title[:200],
                    amount=a, currency=c, issued_date=date,
                    summary=text_all[:400], url=url_full, source="CVM", fetched_at=NOW))
                yield CorpusChunk(source="CVM", regulator="CVM", sourcebook="Enforcement",
                    rule_ref=rec_id, rule_type="enforcement", jurisdiction="BR", region="latin-america",
                    text=f"CVM Brazil: {title}.", title=title, url=url_full,
                    tags="cvm,brazil,securities,enforcement", category="enforcement",
                    severity_signal="HIGH" if a > 500_000 else "MEDIUM")


class SFCColombiaScraper(CorpusScraper):
    """Superintendencia Financiera de Colombia enforcement."""
    jurisdiction = "CO"; region = "latin-america"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.superfinanciera.gov.co/jsp/index.jsf")
        if not resp: return
        soup = self._parse_html(resp.text)
        for item in soup.select("article, li.item, div.noticia"):
            t_el = item.select_one("h3, h2, h4, a, .titulo")
            if not t_el: continue
            title = self._clean(t_el.get_text())
            if not title or len(title) < 5: continue
            is_enforcement = any(kw in title.lower() for kw in
                ["sanción","multa","suspensión","revocación","medida","infracción"])
            if not is_enforcement: continue
            text_all = self._clean(item.get_text())
            a, c = _parse_amt(text_all, "COP")
            link_el = item.find("a", href=True)
            href = link_el["href"] if link_el else ""
            url_full = href if href.startswith("http") else f"https://www.superfinanciera.gov.co{href}"
            dm = _DATE_RE.search(text_all)
            date = dm.group(0) if dm else ""
            rec_id = _make_id("SFC_CO", title)
            _upsert(db, dict(id=rec_id, regulator="SFC_CO", region="latin-america",
                jurisdiction="CO", action_type="enforcement", entity=title[:200],
                amount=a, currency=c, issued_date=date,
                summary=text_all[:400], url=url_full, source="SFC_CO", fetched_at=NOW))
            yield CorpusChunk(source="SFC_CO", regulator="SFC_CO", sourcebook="Enforcement",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="CO", region="latin-america",
                text=f"SFC Colombia: {title}.", title=title, url=url_full,
                tags="sfc,colombia,financial,enforcement", category="enforcement")


class CMFChileScraper(CorpusScraper):
    """CMF Chile enforcement actions."""
    jurisdiction = "CL"; region = "latin-america"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.cmfchile.cl/portal/principal/613/w3-channel.html")
        if not resp: return
        soup = self._parse_html(resp.text)
        for item in soup.select("article, li.item, div.noticia, table tbody tr"):
            t_el = item.select_one("h3, h2, td:first-child, a, .titulo")
            if not t_el: continue
            title = self._clean(t_el.get_text())
            if not title or len(title) < 5: continue
            text_all = self._clean(item.get_text())
            a, c = _parse_amt(text_all, "CLP")
            link_el = item.find("a", href=True)
            href = link_el["href"] if link_el else ""
            url_full = href if href.startswith("http") else f"https://www.cmfchile.cl{href}"
            dm = _DATE_RE.search(text_all)
            date = dm.group(0) if dm else ""
            rec_id = _make_id("CMF_CL", title)
            _upsert(db, dict(id=rec_id, regulator="CMF_CL", region="latin-america",
                jurisdiction="CL", action_type="enforcement", entity=title[:200],
                amount=a, currency=c, issued_date=date,
                summary=text_all[:400], url=url_full, source="CMF_CL", fetched_at=NOW))
            yield CorpusChunk(source="CMF_CL", regulator="CMF_CL", sourcebook="Enforcement",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="CL", region="latin-america",
                text=f"CMF Chile: {title}.", title=title, url=url_full,
                tags="cmf,chile,securities,enforcement", category="enforcement")


async def run_latam(limit: int = 0) -> int:
    total = 0
    for Cls in (CVMBrazilScraper, SFCColombiaScraper, CMFChileScraper):
        s = Cls()
        async for _ in s.scrape():
            total += 1
            if limit and total >= limit: break
    print(f"[Latin America] {total} actions stored")
    return total


if __name__ == "__main__":
    asyncio.run(run_latam())
