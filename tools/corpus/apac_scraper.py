"""
APAC Regulatory Scraper
Sources: MAS (Singapore), HKMA (Hong Kong), ASIC (Australia), RBI (India), JFSA (Japan).
"""

import re
from typing import AsyncIterator

from .scraper_base import CorpusChunk, CorpusScraper
from .fca_scraper import _chunk_text

APAC_SOURCES = [
    # MAS
    ("MAS Guidelines",
     "https://www.mas.gov.sg/regulation/guidelines",
     "regulation", "grc_report", "MAS", "Singapore"),
    ("MAS AML/CFT Notices",
     "https://www.mas.gov.sg/regulation/anti-money-laundering",
     "AML", "threat_intelligence_banking,blacklist_report", "MAS", "Singapore"),
    ("MAS Technology Risk",
     "https://www.mas.gov.sg/regulation/guidelines/technology-risk-management-guidelines",
     "cyber", "cyber_threat_assessment", "MAS", "Singapore"),
    # HKMA
    ("HKMA Supervisory Policy Manual",
     "https://www.hkma.gov.hk/eng/regulatory-resources/regulatory-guides/supervisory-policy-manual/",
     "supervision", "grc_report", "HKMA", "Hong Kong"),
    ("HKMA AML/CFT",
     "https://www.hkma.gov.hk/eng/regulatory-resources/regulatory-guides/circulars-on-anti-money-laundering/",
     "AML", "threat_intelligence_banking", "HKMA", "Hong Kong"),
    # ASIC
    ("ASIC Regulatory Guides",
     "https://asic.gov.au/regulatory-resources/find-a-document/regulatory-guides/",
     "regulation", "grc_report", "ASIC", "Australia"),
    ("ASIC Client Money Rules",
     "https://asic.gov.au/regulatory-resources/financial-services/client-money/",
     "client assets", "cass_health_check,client_money_segregation", "ASIC", "Australia"),
    # RBI
    ("RBI Master Directions",
     "https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx",
     "regulation", "grc_report", "RBI", "India"),
    # JFSA
    ("JFSA Guidelines",
     "https://www.fsa.go.jp/en/policy/",
     "regulation", "grc_report", "JFSA", "Japan"),
]


class APACScraper(CorpusScraper):

    @property
    def jurisdiction(self) -> str:
        return "Asia Pacific"

    @property
    def region(self) -> str:
        return "asia_pacific"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        for source_name, url, category, tags, regulator, country in APAC_SOURCES:
            resp = await self._get(url)
            if not resp:
                continue
            soup = self._parse_html(resp.text)

            # Main landing page content
            main = (
                soup.find("main")
                or soup.find("article")
                or soup.find("div", id=re.compile(r"content|main"))
                or soup.find("div", class_=re.compile(r"content|body"))
            )
            if not main:
                # Try full body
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
                    rule_ref=source_name,
                    rule_type="Regulatory Guideline",
                    jurisdiction="Asia Pacific",
                    region="asia_pacific",
                    text=chunk_text,
                    title=title,
                    url=url,
                    tags=tags,
                    category=category,
                    severity_signal="MEDIUM",
                )
                break  # one chunk per source for now — corpus builder can run deeper

            # For MAS, follow first few guideline links
            if regulator == "MAS":
                for a in soup.select("a[href]")[:8]:
                    href = a.get("href", "")
                    if not href or href.startswith("#"):
                        continue
                    full = href if href.startswith("http") else "https://www.mas.gov.sg" + href
                    resp2 = await self._get(full)
                    if not resp2:
                        continue
                    soup2 = self._parse_html(resp2.text)
                    main2 = soup2.find("main") or soup2.find("article")
                    if not main2:
                        continue
                    t = self._clean(main2.get_text(separator=" "))
                    if len(t) < 100:
                        continue
                    link_title = self._clean(a.get_text())[:120]
                    for ct in _chunk_text(t, 900):
                        yield CorpusChunk(
                            source=source_name,
                            regulator="MAS",
                            sourcebook=source_name,
                            rule_ref=link_title[:60],
                            rule_type="MAS Notice",
                            jurisdiction="Asia Pacific",
                            region="asia_pacific",
                            text=ct,
                            title=link_title,
                            url=full,
                            tags=tags,
                            category=category,
                            severity_signal="MEDIUM",
                        )
                        break
