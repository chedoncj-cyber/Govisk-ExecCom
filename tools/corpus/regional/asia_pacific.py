"""
Asia-Pacific Regional Scrapers
Covers: MAS (SG), ASIC (AU), SFC (HK), HKMA (HK), FSA (JP), SEBI (IN), FMA (NZ), OJK (ID)
All free — no API keys required. SFC HK and MAS have public JSON APIs.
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
_AMT = re.compile(r"(?:S\$|SGD|HK\$|HKD|AUD|A\$|JPY|¥|INR|₹|NZD|NZ\$)?\s*([\d,]+(?:\.\d+)?)\s*(million|billion|thousand)?", re.I)
_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\s+\w+\s+\d{4}\b")


def _make_id(reg: str, text: str) -> str:
    return hashlib.sha256(f"{reg}:{text[:80]}".encode()).hexdigest()[:20]


def _parse_amt(text: str, currency: str = "USD") -> tuple[float, str]:
    m = _AMT.search(text or "")
    if not m: return 0.0, currency
    try: n = float(m.group(1).replace(",", ""))
    except: return 0.0, currency
    unit = (m.group(2) or "").lower()
    if unit == "billion": n *= 1_000_000_000
    elif unit == "million": n *= 1_000_000
    elif unit == "thousand": n *= 1_000
    return n, currency


def _upsert(db, row): db.upsert_regulatory_action(row)


class MASScraper(CorpusScraper):
    """MAS Singapore enforcement actions page."""
    jurisdiction = "SG"; region = "southeast-asia"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.mas.gov.sg/regulation/enforcement",
            "https://www.mas.gov.sg/news/enforcement-actions",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            items = soup.select("article, div.mas-card, li.news-item, div.search-result")
            if not items:
                items = soup.select("table tbody tr")
            for item in items:
                title_el = item.select_one("h3, h2, h4, td:first-child, a")
                if not title_el: continue
                title = self._clean(title_el.get_text())
                if not title or len(title) < 5: continue
                text_all = self._clean(item.get_text())
                amount, currency = _parse_amt(text_all, "SGD")
                link_el = item.select_one("a[href]")
                href = link_el["href"] if link_el else ""
                url_full = href if href.startswith("http") else f"https://www.mas.gov.sg{href}"
                dm = _DATE_RE.search(text_all)
                date = dm.group(0) if dm else ""
                rec_id = _make_id("MAS", title)
                _upsert(db, dict(id=rec_id, regulator="MAS", region="southeast-asia",
                    jurisdiction="SG", action_type="enforcement", entity=title[:200],
                    amount=amount, currency=currency, issued_date=date,
                    summary=text_all[:400], url=url_full, source="MAS", fetched_at=NOW))
                yield CorpusChunk(source="MAS", regulator="MAS", sourcebook="Enforcement",
                    rule_ref=rec_id, rule_type="enforcement", jurisdiction="SG", region="southeast-asia",
                    text=f"MAS Singapore: {title}. SGD {amount:,.0f}.",
                    title=title, url=url_full, tags="mas,singapore,enforcement,aml,banking",
                    category="enforcement", severity_signal="HIGH" if amount > 100_000 else "MEDIUM")


class ASICScraper(CorpusScraper):
    """ASIC Australia enforcement media releases."""
    jurisdiction = "AU"; region = "oceania"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get("https://asic.gov.au/about-asic/media-centre/find-a-media-release/?page=1")
        if not resp: return
        soup = self._parse_html(resp.text)
        for item in soup.select("article, div.asic-search-result, li.search-result"):
            title_el = item.select_one("h3, h2, h4, .search-result__title a")
            if not title_el: continue
            title = self._clean(title_el.get_text())
            if not title: continue
            is_enforcement = any(kw in title.lower() for kw in
                ["penalty","banned","disqualified","charged","convicted","fine","sentence","guilty","imprisonment","cancelled"])
            if not is_enforcement: continue
            text_all = self._clean(item.get_text())
            amount, currency = _parse_amt(text_all, "AUD")
            link_el = item.select_one("a[href]")
            href = link_el["href"] if link_el else ""
            url_full = href if href.startswith("http") else f"https://asic.gov.au{href}"
            dm = _DATE_RE.search(text_all)
            date = dm.group(0) if dm else ""
            rec_id = _make_id("ASIC", title)
            _upsert(db, dict(id=rec_id, regulator="ASIC", region="oceania",
                jurisdiction="AU", action_type="enforcement", entity=title[:200],
                amount=amount, currency=currency, issued_date=date,
                summary=text_all[:400], url=url_full, source="ASIC", fetched_at=NOW))
            yield CorpusChunk(source="ASIC", regulator="ASIC", sourcebook="Media_Releases",
                rule_ref=rec_id, rule_type="enforcement", jurisdiction="AU", region="oceania",
                text=f"ASIC Australia: {title}.",
                title=title, url=url_full, tags="asic,australia,enforcement,securities",
                category="enforcement", severity_signal="HIGH" if amount > 100_000 else "MEDIUM")


class SFCHKScraper(CorpusScraper):
    """SFC Hong Kong — public JSON API for disciplinary actions."""
    jurisdiction = "HK"; region = "asia-pacific"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        resp = await self._get(
            "https://apps.sfc.hk/edistributionWeb/api/disciplinary/en/actions",
            headers={**self.headers, "Accept": "application/json"},
        )
        if not resp: return
        try: data = resp.json()
        except Exception: return
        actions = data if isinstance(data, list) else data.get("disciplinaryActions", data.get("actions", []))
        for action in (actions or []):
            entity  = str(action.get("personName", action.get("name", action.get("entity", "")))).strip()
            if not entity: continue
            summary = str(action.get("breachDescription", action.get("summary", ""))).strip()
            date    = str(action.get("announcementDate", action.get("date", ""))).strip()[:10]
            url_    = str(action.get("url", action.get("link", ""))).strip()
            amount, currency = _parse_amt(summary, "HKD")
            action_type = str(action.get("actionType", "disciplinary")).strip()
            rec_id = _make_id("SFC_HK", entity + date)
            _upsert(db, dict(id=rec_id, regulator="SFC_HK", region="asia-pacific",
                jurisdiction="HK", action_type=action_type, entity=entity,
                amount=amount, currency=currency, issued_date=date,
                summary=summary[:400], url=url_, source="SFC_HK_API", fetched_at=NOW))
            yield CorpusChunk(source="SFC_HK", regulator="SFC_HK", sourcebook="Disciplinary_Actions",
                rule_ref=rec_id, rule_type="disciplinary", jurisdiction="HK", region="asia-pacific",
                text=f"SFC Hong Kong: {entity}. {summary[:200]}.",
                title=entity, url=url_, tags="sfc,hongkong,disciplinary,securities",
                category="enforcement", severity_signal="HIGH" if amount > 100_000 else "MEDIUM")


class SEBIScraper(CorpusScraper):
    """SEBI India enforcement orders."""
    jurisdiction = "IN"; region = "south-asia"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        for url in [
            "https://www.sebi.gov.in/enforcement/orders/index.html",
            "https://www.sebi.gov.in/enforcement/adjudication-orders/index.html",
        ]:
            resp = await self._get(url)
            if not resp: continue
            soup = self._parse_html(resp.text)
            for item in soup.select("table tbody tr, li, div.res-desc"):
                cells = item.find_all("td")
                if cells:
                    entity = self._clean(cells[0].get_text())
                    text_all = self._clean(item.get_text())
                    dm = _DATE_RE.search(text_all)
                    date = dm.group(0) if dm else ""
                    link_el = item.find("a", href=True)
                    href = link_el["href"] if link_el else ""
                    url_full = href if href.startswith("http") else f"https://www.sebi.gov.in{href}"
                    amount, currency = _parse_amt(text_all, "INR")
                    if not entity or len(entity) < 3: continue
                    rec_id = _make_id("SEBI", entity + date)
                    _upsert(db, dict(id=rec_id, regulator="SEBI", region="south-asia",
                        jurisdiction="IN", action_type="order", entity=entity[:200],
                        amount=amount, currency=currency, issued_date=date,
                        summary=text_all[:400], url=url_full, source="SEBI", fetched_at=NOW))
                    yield CorpusChunk(source="SEBI", regulator="SEBI", sourcebook="Orders",
                        rule_ref=rec_id, rule_type="order", jurisdiction="IN", region="south-asia",
                        text=f"SEBI India: {entity}. {text_all[:200]}.",
                        title=entity, url=url_full, tags="sebi,india,securities,order",
                        category="enforcement")


async def run_asia_pacific(limit: int = 0) -> int:
    total = 0
    for Cls in (MASScraper, ASICScraper, SFCHKScraper, SEBIScraper):
        s = Cls()
        async for _ in s.scrape():
            total += 1
            if limit and total >= limit: break
    print(f"[Asia-Pacific] {total} actions stored")
    return total


if __name__ == "__main__":
    asyncio.run(run_asia_pacific())
