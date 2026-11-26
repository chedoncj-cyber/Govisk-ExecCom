"""
Africa & Latin America Regulatory Scraper
Sources: CBN (Nigeria), SARB (South Africa), FSB SA, CMA Kenya, ESAAMLG,
         GAFILAT (Latin America), CVM (Brazil), CNBV (Mexico), Superfinanciera (Colombia).
"""

import re
from typing import AsyncIterator

from .scraper_base import CorpusChunk, CorpusScraper
from .fca_scraper import _chunk_text

AFRICA_LATAM_SOURCES = [
    # Africa
    ("CBN Regulations",
     "https://www.cbn.gov.ng/supervision/regulationandsupervision.asp",
     "banking regulation", "grc_report", "CBN", "Nigeria", "Africa"),
    ("CBN AML/CFT",
     "https://www.cbn.gov.ng/supervision/amlcft.asp",
     "AML", "threat_intelligence_banking,blacklist_report", "CBN", "Nigeria", "Africa"),
    ("SARB Prudential Authority",
     "https://www.resbank.co.za/en/home/what-we-do/regulation-and-supervision/prudential-authority",
     "banking regulation", "grc_report", "SARB", "South Africa", "Africa"),
    ("FSCA South Africa",
     "https://www.fsca.co.za/Regulatory%20Frameworks/Pages/Acts-and-Regulations.aspx",
     "securities regulation", "grc_report", "FSCA", "South Africa", "Africa"),
    ("CMA Kenya",
     "https://www.cma.or.ke/regulations-guidelines/",
     "securities regulation", "grc_report", "CMA Kenya", "Kenya", "Africa"),
    ("ESAAMLG",
     "https://www.esaamlg.org/index.php/publications",
     "AML", "blacklist_report,country_risk", "ESAAMLG", "Eastern/Southern Africa", "Africa"),
    # Latin America
    ("GAFILAT",
     "https://www.gafilat.org/index.php/en/component/content/article/18-noticias/237-gafilat-standards",
     "AML", "blacklist_report,country_risk", "GAFILAT", "Latin America", "Latin America"),
    ("CVM Brazil",
     "https://www.gov.br/cvm/en/subject/regulation",
     "securities regulation", "grc_report", "CVM", "Brazil", "Latin America"),
    ("CNBV Mexico",
     "https://www.gob.mx/cnbv/en/actions-and-programs/regulations",
     "banking regulation", "grc_report", "CNBV", "Mexico", "Latin America"),
    ("Superfinanciera Colombia",
     "https://www.superfinanciera.gov.co/jsp/index.jsf",
     "banking regulation", "grc_report", "Superfinanciera", "Colombia", "Latin America"),
]


class AfricaLatAmScraper(CorpusScraper):
    """
    Scraper for African and Latin American regulators.
    Many of these sites have limited machine-readability, so we
    extract whatever we can and store rich reference chunks.
    """

    @property
    def jurisdiction(self) -> str:
        return "Africa"

    @property
    def region(self) -> str:
        return "africa"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        for source_name, url, category, tags, regulator, country, macro_region in AFRICA_LATAM_SOURCES:
            jurisdiction = "Africa" if macro_region == "Africa" else "Latin America"
            region_key = "africa" if macro_region == "Africa" else "latin_america"

            resp = await self._get(url)
            if not resp:
                # Still emit a reference chunk so we know the source exists
                yield CorpusChunk(
                    source=source_name,
                    regulator=regulator,
                    sourcebook=source_name,
                    rule_ref=source_name,
                    rule_type="Reference",
                    jurisdiction=jurisdiction,
                    region=region_key,
                    text=(
                        f"{regulator} ({country}) regulatory framework. "
                        f"Category: {category}. "
                        f"Official source: {url}. "
                        f"Content to be populated via manual corpus ingestion or future scrape run."
                    ),
                    title=source_name,
                    url=url,
                    tags=tags,
                    category=category,
                    severity_signal="MEDIUM",
                )
                continue

            soup = self._parse_html(resp.text)

            main = (
                soup.find("main")
                or soup.find("article")
                or soup.find("div", id=re.compile(r"content|main"))
                or soup.find("div", class_=re.compile(r"content|wrapper|body"))
                or soup.find("body")
            )
            if not main:
                continue

            for el in main.find_all(["nav", "aside", "script", "style", "footer", "header"]):
                el.decompose()

            text = self._clean(main.get_text(separator=" "))
            if len(text) < 80:
                # Minimal content — still record the reference
                text = (
                    f"{regulator} ({country}) regulatory framework. "
                    f"Category: {category}. URL: {url}."
                )

            h1 = soup.find("h1") or soup.find("h2")
            title = self._clean(h1.get_text()) if h1 else source_name

            for chunk_text in _chunk_text(text, 900):
                yield CorpusChunk(
                    source=source_name,
                    regulator=regulator,
                    sourcebook=source_name,
                    rule_ref=source_name,
                    rule_type="Regulation",
                    jurisdiction=jurisdiction,
                    region=region_key,
                    text=chunk_text,
                    title=title,
                    url=url,
                    tags=tags,
                    category=category,
                    severity_signal="MEDIUM",
                )
                break
