"""
Regional Enforcement Scraper — 23 Regulatory Bodies
Scrapes live enforcement actions from regulators across all 23 regions
the GovRisk platform monitors. Stores in intel_corpus_db.regulatory_actions.

Covered regulators:
  UK:            FCA, PRA
  Europe:        ECB, EBA, ESMA, BaFin, AMF, CONSOB, AFM, CNMV
  North America: SEC, FINRA, CFTC, OCC, OSC
  Latin America: CVM, CMF, CNBV
  Asia Pacific:  MAS, HKMA/SFC, ASIC, FSC Korea, FSA Japan
  Middle East:   DFSA, ADGM, CMA Saudi Arabia
  Africa:        FSCA, SEC Nigeria, SEC Ghana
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

NOW = datetime.utcnow().isoformat()
_DATE_RE   = re.compile(r"\d{1,2}[\s/\-]\w+[\s/\-]\d{4}|\d{4}[\-/]\d{2}[\-/]\d{2}")
_AMOUNT_RE = re.compile(r"[£$€¥₩]\s*[\d,]+(?:\.\d+)?(?:\s*(?:million|m|bn|k|trillion))?", re.IGNORECASE)

# ── Regulator registry ────────────────────────────────────────────────────────
# Each entry: (regulator, region, jurisdiction, enforcement_url, currency, selectors)
REGULATORS: list[dict] = [
    # ── UK ───────────────────────────────────────────────────────────────────
    {
        "regulator": "PRA", "region": "uk", "jurisdiction": "UK", "currency": "GBP",
        "url": "https://www.bankofengland.co.uk/prudential-regulation/enforcement",
        "selectors": ["article", "div.news-item", "li.search-result"],
    },
    # ── Europe ───────────────────────────────────────────────────────────────
    {
        "regulator": "ECB", "region": "europe", "jurisdiction": "EU", "currency": "EUR",
        "url": "https://www.bankingsupervision.europa.eu/activities/enforcement/html/index.en.html",
        "selectors": ["div.definition-list__item", "article", "li"],
    },
    {
        "regulator": "EBA", "region": "europe", "jurisdiction": "EU", "currency": "EUR",
        "url": "https://www.eba.europa.eu/activities/supervisory-convergence/enforcement-decisions",
        "selectors": ["div.publication-item", "article", "li.results__list-item"],
    },
    {
        "regulator": "ESMA", "region": "europe", "jurisdiction": "EU", "currency": "EUR",
        "url": "https://www.esma.europa.eu/press-news/esma-news?topic=Enforcement",
        "selectors": ["div.publication-item", "article", "li.views-row"],
    },
    {
        "regulator": "BaFin", "region": "europe", "jurisdiction": "DE", "currency": "EUR",
        "url": "https://www.bafin.de/EN/PublikationenDaten/Massnahmen/Massnahmen_node_en.html",
        "selectors": ["div.RichText", "li", "div.teaser"],
    },
    {
        "regulator": "AMF", "region": "europe", "jurisdiction": "FR", "currency": "EUR",
        "url": "https://www.amf-france.org/en/news-publications/decisions-proceedings/sanctions-committee",
        "selectors": ["article", "div.publication-item", "li"],
    },
    {
        "regulator": "CONSOB", "region": "europe", "jurisdiction": "IT", "currency": "EUR",
        "url": "https://www.consob.it/web/consob-and-its-activities/sanctions",
        "selectors": ["div.news-item", "article", "li"],
    },
    {
        "regulator": "AFM", "region": "europe", "jurisdiction": "NL", "currency": "EUR",
        "url": "https://www.afm.nl/en/professionals/news/enforcement",
        "selectors": ["article.news-item", "div.card", "li"],
    },
    {
        "regulator": "CNMV", "region": "europe", "jurisdiction": "ES", "currency": "EUR",
        "url": "https://www.cnmv.es/portal/Publicaciones/Sanciones.aspx",
        "selectors": ["div.table-row", "tr", "li"],
    },
    # ── North America ─────────────────────────────────────────────────────────
    {
        "regulator": "SEC", "region": "north-america", "jurisdiction": "US", "currency": "USD",
        "url": "https://www.sec.gov/litigation/litreleases.shtml",
        "selectors": ["tr", "li", "div.news-item"],
    },
    {
        "regulator": "FINRA", "region": "north-america", "jurisdiction": "US", "currency": "USD",
        "url": "https://www.finra.org/rules-guidance/enforcement/fines",
        "selectors": ["tr", "div.card", "article"],
    },
    {
        "regulator": "CFTC", "region": "north-america", "jurisdiction": "US", "currency": "USD",
        "url": "https://www.cftc.gov/LawRegulation/Enforcement/index.htm",
        "selectors": ["div.news-item", "article", "li"],
    },
    {
        "regulator": "OCC", "region": "north-america", "jurisdiction": "US", "currency": "USD",
        "url": "https://www.occ.gov/news-issuances/enforcement-actions/index-enforcement-actions.html",
        "selectors": ["tr", "li", "div.news"],
    },
    {
        "regulator": "OSC", "region": "north-america", "jurisdiction": "CA", "currency": "CAD",
        "url": "https://www.osc.ca/en/news-events/enforcement/enforcement-actions",
        "selectors": ["div.view-content article", "li", "div.card"],
    },
    # ── Latin America ─────────────────────────────────────────────────────────
    {
        "regulator": "CVM", "region": "latin-america", "jurisdiction": "BR", "currency": "BRL",
        "url": "https://www.gov.br/cvm/pt-br/assuntos/noticias/sancoes",
        "selectors": ["article", "div.tileItem", "li"],
    },
    {
        "regulator": "CMF", "region": "latin-america", "jurisdiction": "CL", "currency": "CLP",
        "url": "https://www.cmfchile.cl/portal/principal/613/w3-propertyvalue-18636.html",
        "selectors": ["tr", "div.item", "li"],
    },
    {
        "regulator": "CNBV", "region": "latin-america", "jurisdiction": "MX", "currency": "MXN",
        "url": "https://www.gob.mx/cnbv/documentos/sanciones",
        "selectors": ["article", "div.card", "li"],
    },
    # ── Asia Pacific ──────────────────────────────────────────────────────────
    {
        "regulator": "MAS", "region": "asia-pacific", "jurisdiction": "SG", "currency": "SGD",
        "url": "https://www.mas.gov.sg/regulation/enforcement",
        "selectors": ["div.mas-results__item", "article", "li"],
    },
    {
        "regulator": "SFC", "region": "asia-pacific", "jurisdiction": "HK", "currency": "HKD",
        "url": "https://apps.sfc.hk/edistributionWeb/gateway/EN/enforcement/enforcement-news/",
        "selectors": ["tr", "div.item", "li"],
    },
    {
        "regulator": "ASIC", "region": "asia-pacific", "jurisdiction": "AU", "currency": "AUD",
        "url": "https://asic.gov.au/about-asic/news-centre/find-a-media-release/?page=1&reportType=enforcement",
        "selectors": ["div.media-release", "article", "li"],
    },
    {
        "regulator": "FSC_KR", "region": "asia-pacific", "jurisdiction": "KR", "currency": "KRW",
        "url": "https://www.fsc.go.kr/en/po040301",
        "selectors": ["tr", "li", "div.board-list"],
    },
    {
        "regulator": "FSA_JP", "region": "asia-pacific", "jurisdiction": "JP", "currency": "JPY",
        "url": "https://www.fsa.go.jp/en/news/enforcement/",
        "selectors": ["li", "div.news-item", "tr"],
    },
    # ── Middle East ───────────────────────────────────────────────────────────
    {
        "regulator": "DFSA", "region": "middle-east", "jurisdiction": "AE-DXB", "currency": "USD",
        "url": "https://www.dfsa.ae/enforcement/enforcement-actions",
        "selectors": ["div.enforcement-item", "article", "li", "tr"],
    },
    {
        "regulator": "ADGM", "region": "middle-east", "jurisdiction": "AE-ABU", "currency": "USD",
        "url": "https://www.fsra.adgm.com/enforcement/enforcement-actions",
        "selectors": ["div.card", "article", "li"],
    },
    {
        "regulator": "CMA_SA", "region": "middle-east", "jurisdiction": "SA", "currency": "SAR",
        "url": "https://cma.org.sa/en/Market/News/pages/CMA_N_2024.aspx",
        "selectors": ["tr", "li", "div.news-item"],
    },
    # ── Africa ────────────────────────────────────────────────────────────────
    {
        "regulator": "FSCA", "region": "africa", "jurisdiction": "ZA", "currency": "ZAR",
        "url": "https://www.fsca.co.za/Enforcement/Pages/Enforcement-Actions.aspx",
        "selectors": ["tr", "li", "div.ms-rtestate-field"],
    },
    {
        "regulator": "SEC_NG", "region": "africa", "jurisdiction": "NG", "currency": "NGN",
        "url": "https://sec.gov.ng/enforcement-actions/",
        "selectors": ["article", "div.post", "li"],
    },
    {
        "regulator": "SEC_GH", "region": "africa", "jurisdiction": "GH", "currency": "GHS",
        "url": "https://sec.gov.gh/enforcement-actions/",
        "selectors": ["article", "div.post", "li"],
    },
]


class RegionalEnforcementScraper(CorpusScraper):
    """Scrapes enforcement actions from 23 regional regulatory bodies."""

    jurisdiction = "GLOBAL"
    region       = "global"

    def __init__(self, regions: list[str] | None = None):
        super().__init__(rate_limit_rps=0.4)
        # Filter to specific regions if requested
        self._filter_regions = set(regions) if regions else set()

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        db = get_intel_db()
        total = 0
        for reg_config in REGULATORS:
            if self._filter_regions and reg_config["region"] not in self._filter_regions:
                continue
            async for chunk in self._scrape_regulator(reg_config, db):
                total += 1
                yield chunk
        print(f"[Regional Enforcement] Done — {total} actions stored across {len(REGULATORS)} regulators")

    async def _scrape_regulator(
        self, cfg: dict, db
    ) -> AsyncIterator[CorpusChunk]:
        regulator   = cfg["regulator"]
        region      = cfg["region"]
        jurisdiction = cfg["jurisdiction"]
        currency    = cfg["currency"]
        url         = cfg["url"]
        selectors   = cfg["selectors"]

        resp = await self._get(url)
        if not resp:
            print(f"  [{regulator}] No response — skipping")
            return

        soup = self._parse_html(resp.text)

        # Try each selector until we find items
        items = []
        for sel in selectors:
            items = soup.select(sel)
            if items:
                break

        if not items:
            print(f"  [{regulator}] No items found at {url}")
            return

        count = 0
        for item in items[:50]:  # cap per regulator to avoid huge scrapes
            text_content = self._clean(item.get_text())
            if len(text_content) < 20:
                continue

            title_el = item.select_one("h3, h2, h4, a, td:first-child, .title")
            title = self._clean(title_el.get_text() if title_el else text_content[:100])
            if not title or len(title) < 5:
                continue

            link_el = item.select_one("a[href]")
            detail_url = ""
            if link_el:
                href = link_el.get("href", "")
                if href.startswith("http"):
                    detail_url = href
                elif href.startswith("/"):
                    base = "/".join(url.split("/")[:3])
                    detail_url = base + href

            date_el = item.select_one("time, .date, td:nth-child(2), .published")
            date_text = ""
            if date_el:
                date_text = self._clean(date_el.get("datetime", date_el.get_text()))
            if not date_text:
                dm = _DATE_RE.search(text_content)
                if dm:
                    date_text = dm.group(0)

            amount = _extract_amount_generic(text_content)

            record_id = hashlib.sha256(
                f"RA:{regulator}:{title[:80]}".encode()
            ).hexdigest()[:20]

            db.upsert_regulatory_action({
                "id":           record_id,
                "regulator":    regulator,
                "region":       region,
                "jurisdiction": jurisdiction,
                "action_type":  "Enforcement Action",
                "entity":       title[:120],
                "amount":       amount,
                "currency":     currency,
                "issued_date":  date_text,
                "summary":      text_content[:500],
                "url":          detail_url,
                "source":       f"{regulator} Enforcement",
                "fetched_at":   NOW,
                "source_snippet": "",
                "source_title":   title,
            })
            count += 1

            yield CorpusChunk(
                source=f"{regulator}_ENFORCEMENT",
                regulator=regulator,
                sourcebook="ENFORCEMENT",
                rule_ref=record_id,
                rule_type="enforcement",
                jurisdiction=jurisdiction,
                region=region,
                effective_date=date_text,
                text=f"{regulator} Enforcement: {title}. {text_content[:300]}",
                title=title,
                url=detail_url,
                tags=f"{regulator.lower()},enforcement,{region},{jurisdiction.lower()}",
                category="enforcement_action",
                severity_signal="HIGH" if amount > 1_000_000 else "MEDIUM" if amount > 0 else "LOW",
            )

        print(f"  [{regulator}] {count} actions stored")


def _extract_amount_generic(text: str) -> float:
    m = _AMOUNT_RE.search(text)
    if not m:
        return 0.0
    raw = m.group(0)
    num = re.sub(r"[£$€¥₩,\s]", "", raw)
    multiplier = 1.0
    if re.search(r"million|m\b", raw, re.I):
        multiplier = 1_000_000
    elif re.search(r"bn|billion", raw, re.I):
        multiplier = 1_000_000_000
    elif re.search(r"k\b", raw, re.I):
        multiplier = 1_000
    try:
        return float(num) * multiplier
    except ValueError:
        return 0.0


async def run_regional_enforcement(limit: int = 0, regions: list[str] | None = None) -> int:
    s = RegionalEnforcementScraper(regions=regions)
    count = 0
    async for _ in s.scrape():
        count += 1
        if limit and count >= limit:
            break
    return count


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--region", nargs="*", help="Filter to specific regions")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    asyncio.run(run_regional_enforcement(limit=args.limit, regions=args.region))
