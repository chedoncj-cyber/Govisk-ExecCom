"""
EU Regulatory Scraper
Sources: EBA, ESMA, ECB SSM, EIOPA regulatory publications.
"""

import re
from typing import AsyncIterator

from .scraper_base import CorpusChunk, CorpusScraper
from .fca_scraper import _chunk_text

EBA_BASE = "https://www.eba.europa.eu"
ESMA_BASE = "https://www.esma.europa.eu"
ECB_BASE = "https://www.bankingsupervision.europa.eu"

# (source_name, url, category, tags, regulator)
EU_SOURCES = [
    (
        "EBA Guidelines",
        f"{EBA_BASE}/regulation-and-policy/internal-governance",
        "governance",
        "grc_report,executive_protection",
        "EBA",
    ),
    (
        "EBA SREP Guidelines",
        f"{EBA_BASE}/regulation-and-policy/supervisory-review-and-evaluation-srep-and-pillar-2",
        "supervision",
        "grc_report",
        "EBA",
    ),
    (
        "EBA AML/CFT Guidelines",
        f"{EBA_BASE}/regulation-and-policy/anti-money-laundering-and-e-money",
        "AML",
        "threat_intelligence_banking,blacklist_report",
        "EBA",
    ),
    (
        "EBA Operational Resilience",
        f"{EBA_BASE}/regulation-and-policy/operational-resilience",
        "operational resilience",
        "cyber_threat_assessment,physical_security_audit",
        "EBA",
    ),
    (
        "ESMA EMIR",
        f"{ESMA_BASE}/regulation/post-trading/trade-reporting",
        "reporting",
        "grc_report",
        "ESMA",
    ),
    (
        "ESMA MiFID II",
        f"{ESMA_BASE}/regulation/trading",
        "trading",
        "grc_report",
        "ESMA",
    ),
    (
        "ECB SSM Guides",
        f"{ECB_BASE}/ecb/pub/guides",
        "supervision",
        "grc_report,executive_protection",
        "ECB",
    ),
]


class EUScraper(CorpusScraper):

    @property
    def jurisdiction(self) -> str:
        return "EU"

    @property
    def region(self) -> str:
        return "europe"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        for source_name, url, category, tags, regulator in EU_SOURCES:
            resp = await self._get(url)
            if not resp:
                continue

            soup = self._parse_html(resp.text)

            # Find document/publication links
            links = []
            for a in soup.select("a[href]"):
                href = a.get("href", "")
                if any(kw in href.lower() for kw in ["/guideline", "/opinion", "/recommendation", "/report", "/pub/"]):
                    full = href if href.startswith("http") else (
                        EBA_BASE + href if "eba" in url else
                        ESMA_BASE + href if "esma" in url else
                        ECB_BASE + href
                    )
                    links.append(full)
            links = list(dict.fromkeys(links))[:15]

            for doc_url in links:
                resp2 = await self._get(doc_url)
                if not resp2:
                    continue
                soup2 = self._parse_html(resp2.text)

                h1 = soup2.find("h1") or soup2.find("h2")
                title = self._clean(h1.get_text()) if h1 else source_name

                main = (
                    soup2.find("article")
                    or soup2.find("div", class_=re.compile(r"content|body|main"))
                    or soup2.find("main")
                )
                if not main:
                    continue

                for el in main.find_all(["nav", "aside", "script", "style", "footer"]):
                    el.decompose()

                text = self._clean(main.get_text(separator=" "))
                if len(text) < 100:
                    continue

                for chunk_text in _chunk_text(text, 900):
                    yield CorpusChunk(
                        source=source_name,
                        regulator=regulator,
                        sourcebook=source_name,
                        rule_ref=_extract_eu_ref(title) or title[:60],
                        rule_type="EU Regulation",
                        jurisdiction="EU",
                        region="europe",
                        text=chunk_text,
                        title=title,
                        url=doc_url,
                        tags=tags,
                        category=category,
                        severity_signal="MEDIUM",
                    )
                    break  # one chunk per doc link for index-level scrape

            # Also scrape the landing page text itself
            main = soup.find("main") or soup.find("div", class_="content")
            if main:
                for el in main.find_all(["nav", "script", "style"]):
                    el.decompose()
                text = self._clean(main.get_text(separator=" "))
                if len(text) >= 150:
                    yield CorpusChunk(
                        source=source_name,
                        regulator=regulator,
                        sourcebook=source_name,
                        rule_ref=source_name,
                        rule_type="EU Regulation",
                        jurisdiction="EU",
                        region="europe",
                        text=text[:900],
                        title=source_name,
                        url=url,
                        tags=tags,
                        category=category,
                        severity_signal="MEDIUM",
                    )


def _extract_eu_ref(text: str) -> str:
    # Match patterns like EBA/GL/2021/04, ESMA/2022/0123, Reg 575/2013
    m = re.search(
        r"(EBA|ESMA|ECB|EIOPA)/[A-Z]+/\d{4}/[\d]+|Regulation \(EU\) \d+/\d+",
        text,
    )
    return m.group(0) if m else ""
