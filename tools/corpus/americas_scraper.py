"""
Americas Regulatory Scraper
Sources: SEC (US), CFTC (US), FINRA (US), OSC (Canada), FINTRAC (Canada).
"""

import re
from typing import AsyncIterator

from .scraper_base import CorpusChunk, CorpusScraper
from .fca_scraper import _chunk_text

AMERICAS_SOURCES = [
    # SEC
    ("SEC Rules & Regulations",
     "https://www.sec.gov/rules/final.shtml",
     "securities regulation", "grc_report", "SEC", "United States"),
    ("SEC Client Protection Rules",
     "https://www.sec.gov/rules/proposed/2023/34-97461.pdf",
     "client assets", "client_money_segregation,cass_health_check", "SEC", "United States"),
    ("SEC Cybersecurity Rules",
     "https://www.sec.gov/rules/final/2023/33-11216.pdf",
     "cyber", "cyber_threat_assessment", "SEC", "United States"),
    ("SEC Enforcement Actions",
     "https://www.sec.gov/litigation/litreleases.shtml",
     "enforcement", "cass_breach_log,threat_intelligence_banking", "SEC", "United States"),
    # CFTC
    ("CFTC Regulations",
     "https://www.cftc.gov/LawRegulation/CommodityExchangeAct/index.htm",
     "derivatives", "grc_report", "CFTC", "United States"),
    ("CFTC Customer Funds",
     "https://www.cftc.gov/MarketReports/financialfcmdata/index.htm",
     "client assets", "client_money_segregation", "CFTC", "United States"),
    # FINRA
    ("FINRA Rules",
     "https://www.finra.org/rules-guidance/rulebooks/finra-rules",
     "securities regulation", "grc_report", "FINRA", "United States"),
    # OSC Canada
    ("OSC Rules",
     "https://www.osc.ca/en/industry/securities-law/rules-and-policies",
     "securities regulation", "grc_report", "OSC", "Canada"),
    # FINTRAC
    ("FINTRAC Guidance",
     "https://www.fintrac-canafe.gc.ca/guidance-directives/overview-apercu/Guide1/1-eng",
     "AML", "threat_intelligence_banking,blacklist_report", "FINTRAC", "Canada"),
]


class AmericasScraper(CorpusScraper):

    @property
    def jurisdiction(self) -> str:
        return "North America"

    @property
    def region(self) -> str:
        return "north_america"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        for source_name, url, category, tags, regulator, country in AMERICAS_SOURCES:
            # Skip PDFs for now — record as reference chunks
            if url.endswith(".pdf"):
                yield CorpusChunk(
                    source=source_name,
                    regulator=regulator,
                    sourcebook=source_name,
                    rule_ref=source_name,
                    rule_type="Regulation",
                    jurisdiction="North America",
                    region="north_america",
                    text=f"{regulator} regulatory document: {source_name}. Available at: {url}. "
                         f"Category: {category}. Country: {country}.",
                    title=source_name,
                    url=url,
                    tags=tags,
                    category=category,
                    severity_signal="MEDIUM",
                )
                continue

            resp = await self._get(url)
            if not resp:
                continue
            soup = self._parse_html(resp.text)

            main = (
                soup.find("main")
                or soup.find("article")
                or soup.find("div", id=re.compile(r"content|main"))
                or soup.find("div", class_=re.compile(r"content"))
            )
            if not main:
                main = soup.find("body")
            if not main:
                continue

            for el in main.find_all(["nav", "aside", "script", "style", "footer", "header"]):
                el.decompose()

            text = self._clean(main.get_text(separator=" "))
            if len(text) < 100:
                continue

            h1 = soup.find("h1") or soup.find("h2")
            title = self._clean(h1.get_text()) if h1 else source_name

            for chunk_text in _chunk_text(text, 900):
                yield CorpusChunk(
                    source=source_name,
                    regulator=regulator,
                    sourcebook=source_name,
                    rule_ref=_extract_us_ref(text) or source_name,
                    rule_type="US/Canada Regulation",
                    jurisdiction="North America",
                    region="north_america",
                    text=chunk_text,
                    title=title,
                    url=url,
                    tags=tags,
                    category=category,
                    severity_signal="MEDIUM",
                )
                break


def _extract_us_ref(text: str) -> str:
    # Match patterns like 17 CFR 240.15c3-3, Rule 15c3-3, SEC Release 34-97461
    m = re.search(
        r"(?:\d{1,2} CFR [\d\.\w-]+|Rule \d[\d\w\.-]+|SEC Release \d+-\d+|CFTC Reg\. [\d\.]+)",
        text,
    )
    return m.group(0) if m else ""
