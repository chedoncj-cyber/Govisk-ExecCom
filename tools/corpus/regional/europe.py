"""
Europe Regional Scrapers
Covers: EBA, ESMA, BaFin (DE), AMF (FR), AFM (NL),
        Finansinspektionen (SE), Finanstilsynet (NO/DK), FIN-FSA (FI)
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
_AMT = re.compile(r"(?:EUR?|€|£)\s*([\d,\.]+(?:\.\d+)?)\s*(million|billion|thousand)?", re.I)
_DATE_RE = re.compile(r"\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\b\d{4}-\d{2}-\d{2}\b")


def _make_id(reg: str, text: str) -> str:
    return hashlib.sha256(f"{reg}:{text[:80]}".encode()).hexdigest()[:20]


def _parse_eur(text: str) -> tuple[float, str]:
    m = _AMT.search(text or "")
    if not m: return 0.0, "EUR"
    n = float(m.group(1).replace(",", "").replace(".", "").replace(",", ""))
    try: n = float(m.group(1).replace(",",""))
    except: n = 0.0
    unit = (m.group(2) or "").lower()
    if unit == "billion": n *= 1_000_000_000
    elif unit == "million": n *= 1_000_000
    elif unit == "thousand": n *= 1_000
    return n, "EUR"


def _upsert(db, row): db.upsert_regulatory_action(row)


class EBAScraper(CorpusScraper):
    """EBA breach of Union law decisions and supervisory convergence publications."""
    jurisdiction = "EU"; region = "europe"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.eba.europa.eu/activities/supervisory-convergence/peer-reviews",
            "https://www.eba.europa.eu/news-press/news",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for item in soup.select("article, div.view-content > div, li.views-row"):
                title_el = item.select_one("h3, h2, h4, .views-field-title a, a")
                if not title_el: continue
                title = self._clean(title_el.get_text())
                if not title or len(title) < 5: continue
                link_el = item.select_one("a[href]")
                href = link_el["href"] if link_el else ""
                url_full = href if href.startswith("http") else f"https://www.eba.europa.eu{href}"
                date_el = item.select_one("time, .date-display-single, .field--name-field-date")
                date = self._clean(date_el.get_text() if date_el else "")
                summary = self._clean(item.get_text())[:400]
                rec_id = _make_id("EBA", title)
                _upsert(db, dict(id=rec_id, regulator="EBA", region="europe",
                    jurisdiction="EU", action_type="supervisory", entity=title[:200],
                    amount=0, currency="EUR", issued_date=date,
                    summary=summary, url=url_full, source="EBA", fetched_at=NOW))
                yield CorpusChunk(source="EBA", regulator="EBA", sourcebook="Supervisory_Convergence",
                    rule_ref=rec_id, rule_type="supervisory", jurisdiction="EU", region="europe",
                    text=f"EBA: {title}. {summary[:200]}",
                    title=title, url=url_full, tags="eba,eu,banking,supervisory", category="regulatory")


class ESMAScraper(CorpusScraper):
    """ESMA enforcement decisions and press releases."""
    jurisdiction = "EU"; region = "europe"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.esma.europa.eu/press-news/esma-news")
        if not resp: return
        soup = self._parse_html(resp.text)
        for item in soup.select("article, div.views-row, li.views-row"):
            title_el = item.select_one("h3, h2, .views-field-title a")
            if not title_el: continue
            title = self._clean(title_el.get_text())
            if not title: continue
            link_el = item.select_one("a[href]")
            href = link_el["href"] if link_el else ""
            url_full = href if href.startswith("http") else f"https://www.esma.europa.eu{href}"
            date_el = item.select_one("time, .date-display-single")
            date = self._clean(date_el.get_text() if date_el else "")
            is_enforcement = any(kw in title.lower() for kw in ["fine","penalty","sanction","enforcement","breach","infringement","prohibit"])
            action_type = "enforcement" if is_enforcement else "publication"
            amount, currency = _parse_eur(title)
            rec_id = _make_id("ESMA", title)
            _upsert(db, dict(id=rec_id, regulator="ESMA", region="europe",
                jurisdiction="EU", action_type=action_type, entity=title[:200],
                amount=amount, currency=currency, issued_date=date,
                summary=self._clean(item.get_text())[:400], url=url_full, source="ESMA", fetched_at=NOW))
            yield CorpusChunk(source="ESMA", regulator="ESMA", sourcebook="ESMA_News",
                rule_ref=rec_id, rule_type=action_type, jurisdiction="EU", region="europe",
                text=f"ESMA: {title}.", title=title, url=url_full,
                tags=f"esma,eu,securities,{action_type}", category="regulatory")


class BaFinScraper(CorpusScraper):
    """BaFin enforcement measures and press releases."""
    jurisdiction = "DE"; region = "europe"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.bafin.de/EN/Newsroom/MeldungenundVeroeffentlichungen/Pressemitteilungen/pressemitteilungen_node.html")
        if not resp: return
        soup = self._parse_html(resp.text)
        for item in soup.select("article, li.richTextBlock, div.resultItem"):
            title_el = item.select_one("h3, h2, h4, a.resultLink")
            if not title_el: continue
            title = self._clean(title_el.get_text())
            if not title: continue
            link_el = item.select_one("a[href]")
            href = link_el["href"] if link_el else ""
            url_full = href if href.startswith("http") else f"https://www.bafin.de{href}"
            date_el = item.select_one("time, .date, span.date")
            date = self._clean(date_el.get_text() if date_el else "")
            amount, currency = _parse_eur(item.get_text())
            rec_id = _make_id("BAFIN", title)
            _upsert(db, dict(id=rec_id, regulator="BAFIN", region="europe",
                jurisdiction="DE", action_type="enforcement", entity=title[:200],
                amount=amount, currency=currency, issued_date=date,
                summary=self._clean(item.get_text())[:400], url=url_full, source="BAFIN", fetched_at=NOW))
            yield CorpusChunk(source="BAFIN", regulator="BAFIN", sourcebook="Press_Releases",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="DE", region="europe",
                text=f"BaFin: {title}.", title=title, url=url_full,
                tags="bafin,germany,enforcement,eu", category="enforcement")


class AMFFranceScraper(CorpusScraper):
    """AMF France enforcement decisions."""
    jurisdiction = "FR"; region = "europe"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.amf-france.org/en/news-publications/news-releases/enforcement-actions")
        if not resp: return
        soup = self._parse_html(resp.text)
        for item in soup.select("article, div.search-result, li.results__list-item, tr"):
            title_el = item.select_one("h3, h2, h4, .title, td:first-child")
            if not title_el: continue
            title = self._clean(title_el.get_text())
            if not title or len(title) < 5: continue
            text_all = self._clean(item.get_text())
            amount, currency = _parse_eur(text_all)
            link_el = item.select_one("a[href]")
            href = link_el["href"] if link_el else ""
            url_full = href if href.startswith("http") else f"https://www.amf-france.org{href}"
            dm = _DATE_RE.search(text_all)
            date = dm.group(0) if dm else ""
            rec_id = _make_id("AMF", title)
            _upsert(db, dict(id=rec_id, regulator="AMF", region="europe",
                jurisdiction="FR", action_type="enforcement", entity=title[:200],
                amount=amount, currency=currency, issued_date=date,
                summary=text_all[:400], url=url_full, source="AMF_FR", fetched_at=NOW))
            yield CorpusChunk(source="AMF", regulator="AMF", sourcebook="Enforcement",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="FR", region="europe",
                text=f"AMF France: {title}. EUR {amount:,.0f}.",
                title=title, url=url_full, tags="amf,france,securities,enforcement", category="enforcement",
                severity_signal="HIGH" if amount > 500_000 else "MEDIUM")


class FinansinspektionenScraper(CorpusScraper):
    """Finansinspektionen (Sweden) sanctions and enforcement."""
    jurisdiction = "SE"; region = "nordic-baltic"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://www.fi.se/en/our-registers/sanctions-and-decisions/")
        if not resp: return
        soup = self._parse_html(resp.text)
        for item in soup.select("article, li, tr"):
            title_el = item.select_one("h3, h2, td:first-child, a")
            if not title_el: continue
            title = self._clean(title_el.get_text())
            if not title or len(title) < 4: continue
            text_all = self._clean(item.get_text())
            amount, currency = _parse_eur(text_all)
            currency = "SEK"
            link_el = item.select_one("a[href]")
            href = link_el["href"] if link_el else ""
            url_full = href if href.startswith("http") else f"https://www.fi.se{href}"
            dm = _DATE_RE.search(text_all)
            date = dm.group(0) if dm else ""
            rec_id = _make_id("FI_SE", title)
            _upsert(db, dict(id=rec_id, regulator="FI_SE", region="nordic-baltic",
                jurisdiction="SE", action_type="sanction", entity=title[:200],
                amount=amount, currency=currency, issued_date=date,
                summary=text_all[:400], url=url_full, source="FI_SE", fetched_at=NOW))
            yield CorpusChunk(source="FI_SE", regulator="FI_SE", sourcebook="Sanctions",
                rule_ref=rec_id, rule_type="sanction", jurisdiction="SE", region="nordic-baltic",
                text=f"Finansinspektionen (Sweden): {title}.", title=title,
                tags="fi_se,sweden,sanction,nordic", category="enforcement")


async def run_europe(limit: int = 0) -> int:
    total = 0
    for Cls in (EBAScraper, ESMAScraper, BaFinScraper, AMFFranceScraper, FinansinspektionenScraper):
        s = Cls()
        async for _ in s.scrape():
            total += 1
            if limit and total >= limit: break
    print(f"[Europe] {total} actions stored")
    return total


if __name__ == "__main__":
    asyncio.run(run_europe())
