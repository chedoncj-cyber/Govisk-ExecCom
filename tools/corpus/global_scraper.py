"""
Global Regulatory Scraper
Sources: FATF, BIS, IOSCO, FSB — the global standard-setters.
"""

import re
from typing import AsyncIterator

from .scraper_base import CorpusChunk, CorpusScraper
from .fca_scraper import _chunk_text

# (source_name, url, category, tags, regulator, region, jurisdiction)
GLOBAL_SOURCES = [
    (
        "FATF Recommendations",
        "https://www.fatf-gafi.org/en/topics/fatf-recommendations.html",
        "AML",
        "blacklist_report,threat_intelligence_banking,country_risk",
        "FATF",
        "global",
        "Global",
    ),
    (
        "FATF Mutual Evaluations",
        "https://www.fatf-gafi.org/en/topics/mutual-evaluations.html",
        "AML",
        "blacklist_report,country_risk",
        "FATF",
        "global",
        "Global",
    ),
    (
        "FATF High-Risk Jurisdictions",
        "https://www.fatf-gafi.org/en/topics/high-risk-and-other-monitored-jurisdictions.html",
        "AML",
        "blacklist_report,country_risk",
        "FATF",
        "global",
        "Global",
    ),
    (
        "BIS Principles",
        "https://www.bis.org/bcbs/publ.htm",
        "banking supervision",
        "grc_report",
        "BIS/BCBS",
        "global",
        "Global",
    ),
    (
        "IOSCO Principles",
        "https://www.iosco.org/library/pubdocs/",
        "securities regulation",
        "grc_report",
        "IOSCO",
        "global",
        "Global",
    ),
    (
        "FSB Standards",
        "https://www.fsb.org/publications/",
        "financial stability",
        "grc_report,cyber_threat_assessment",
        "FSB",
        "global",
        "Global",
    ),
    (
        "FSB Cyber Lexicon",
        "https://www.fsb.org/2018/11/cyber-lexicon/",
        "cyber",
        "cyber_threat_assessment",
        "FSB",
        "global",
        "Global",
    ),
]


class GlobalScraper(CorpusScraper):

    @property
    def jurisdiction(self) -> str:
        return "Global"

    @property
    def region(self) -> str:
        return "global"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        for source_name, url, category, tags, regulator, region, jurisdiction in GLOBAL_SOURCES:
            resp = await self._get(url)
            if not resp:
                continue
            soup = self._parse_html(resp.text)

            # Main page content
            main = (
                soup.find("main")
                or soup.find("article")
                or soup.find("div", class_=re.compile(r"content|body|wrapper"))
            )
            if not main:
                continue
            for el in main.find_all(["nav", "aside", "script", "style", "footer"]):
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
                    rule_ref=source_name,
                    rule_type="International Standard",
                    jurisdiction=jurisdiction,
                    region=region,
                    text=chunk_text,
                    title=title,
                    url=url,
                    tags=tags,
                    category=category,
                    severity_signal="MEDIUM",
                )
                break  # one per landing page

            # Collect doc links for FATF (most valuable)
            if "fatf" in url.lower():
                for a in soup.select("a[href]"):
                    href = a.get("href", "")
                    if href.endswith(".pdf") or "publication" in href.lower() or "report" in href.lower():
                        full = href if href.startswith("http") else "https://www.fatf-gafi.org" + href
                        resp2 = await self._get(full)
                        if not resp2:
                            continue
                        content_type = resp2.headers.get("content-type", "")
                        if "pdf" in content_type:
                            # Can't parse PDF easily — record the reference
                            yield CorpusChunk(
                                source="FATF Publication",
                                regulator="FATF",
                                sourcebook="FATF Reports",
                                rule_ref=self._clean(a.get_text())[:80],
                                rule_type="International Standard",
                                jurisdiction="Global",
                                region="global",
                                text=f"FATF publication: {self._clean(a.get_text())}. URL: {full}",
                                title=self._clean(a.get_text())[:120],
                                url=full,
                                tags=tags,
                                category=category,
                                severity_signal="HIGH",
                            )
                        else:
                            soup2 = self._parse_html(resp2.text)
                            main2 = soup2.find("main") or soup2.find("article")
                            if main2:
                                t = self._clean(main2.get_text(separator=" "))
                                if len(t) >= 100:
                                    yield CorpusChunk(
                                        source="FATF Publication",
                                        regulator="FATF",
                                        sourcebook="FATF Reports",
                                        rule_ref=self._clean(a.get_text())[:80],
                                        rule_type="International Standard",
                                        jurisdiction="Global",
                                        region="global",
                                        text=t[:900],
                                        title=self._clean(a.get_text())[:120],
                                        url=full,
                                        tags=tags,
                                        category=category,
                                        severity_signal="HIGH",
                                    )
                        break  # one FATF doc per source page
