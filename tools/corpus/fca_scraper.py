"""
FCA Handbook Scraper
Scrapes: CASS sourcebook, SUP sourcebook, SYSC sourcebook, FCA Final Notices, Policy Statements.
Runs at ~1 req/s to be respectful of handbook.fca.org.uk.
"""

import asyncio
import re
from datetime import datetime
from typing import AsyncIterator

from .scraper_base import CorpusChunk, CorpusScraper

FCA_BASE = "https://www.handbook.fca.org.uk"

# Sourcebooks to scrape: (key, path, category, tags)
SOURCEBOOKS = [
    ("CASS 1", "/handbook/CASS/1/", "CASS", "cass_health_check,client_money_segregation"),
    ("CASS 6", "/handbook/CASS/6/", "CASS 6", "cass_health_check,due_diligence"),
    ("CASS 7", "/handbook/CASS/7/", "CASS 7", "cass_health_check,client_money_segregation"),
    ("CASS 7A", "/handbook/CASS/7A/", "CASS 7A", "cass_resolution_pack"),
    ("CASS 10", "/handbook/CASS/10/", "CASS 10", "cass_resolution_pack"),
    ("CASS 11", "/handbook/CASS/11/", "CASS", "cass_health_check"),
    ("SUP 15", "/handbook/SUP/15/", "supervision", "fca_incident_response"),
    ("SYSC 4", "/handbook/SYSC/4/", "governance", "grc_report,executive_protection"),
    ("SYSC 6", "/handbook/SYSC/6/", "compliance", "grc_report"),
    ("SYSC 7", "/handbook/SYSC/7/", "risk", "grc_report"),
    ("SM&CR", "/handbook/SYSC/4/1/", "SM&CR", "executive_protection"),
    ("DEPP", "/handbook/DEPP/", "enforcement", "cass_breach_log,fca_incident_response"),
]

FINAL_NOTICES_URL = "https://www.fca.org.uk/publication/final-notices/"
POLICY_STATEMENTS_URL = "https://www.fca.org.uk/publications/policy-statements"


class FCAHandbookScraper(CorpusScraper):
    """Scrapes FCA Handbook sourcebook chapters into CorpusChunks."""

    @property
    def jurisdiction(self) -> str:
        return "UK"

    @property
    def region(self) -> str:
        return "uk"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        for sourcebook_key, path, category, tags in SOURCEBOOKS:
            url = FCA_BASE + path
            resp = await self._get(url)
            if not resp:
                continue
            soup = self._parse_html(resp.text)
            # Collect section links from the TOC
            links = []
            for a in soup.select("a[href]"):
                href = a.get("href", "")
                if re.search(r"/handbook/CASS/|/handbook/SUP/|/handbook/SYSC/|/handbook/DEPP/", href):
                    full = FCA_BASE + href if href.startswith("/") else href
                    links.append(full)
            links = list(dict.fromkeys(links))[:40]  # max 40 sections per sourcebook

            for section_url in links:
                chunk = await self._scrape_section(section_url, sourcebook_key, category, tags)
                if chunk:
                    yield chunk

    async def _scrape_section(
        self, url: str, sourcebook: str, category: str, tags: str
    ) -> CorpusChunk | None:
        resp = await self._get(url)
        if not resp:
            return None
        soup = self._parse_html(resp.text)

        # Extract rule title
        h1 = soup.find("h1") or soup.find("h2")
        title = self._clean(h1.get_text()) if h1 else url.split("/")[-1]

        # Extract rule reference (e.g. CASS 7.13.4R)
        rule_ref = _extract_rule_ref(url) or _extract_rule_ref(title)

        # Extract main content — FCA Handbook uses .article or .section-content
        content_el = (
            soup.find("article")
            or soup.find("div", class_="section-content")
            or soup.find("div", class_=re.compile("content"))
            or soup.find("main")
        )
        if not content_el:
            return None

        # Remove nav / breadcrumb noise
        for el in content_el.find_all(["nav", "aside", "script", "style"]):
            el.decompose()

        raw = self._clean(content_el.get_text(separator=" "))
        if len(raw) < 80:
            return None

        # Chunk at ~800 chars
        for i, chunk_text in enumerate(_chunk_text(raw, 800)):
            return CorpusChunk(
                source="FCA Handbook",
                regulator="FCA",
                sourcebook=sourcebook,
                rule_ref=rule_ref or title[:60],
                rule_type=_infer_rule_type(url),
                jurisdiction="UK",
                region="uk",
                effective_date=_extract_date(soup),
                last_amended="",
                text=chunk_text,
                title=title,
                url=url,
                tags=tags,
                category=category,
                severity_signal="HIGH" if "must" in raw.lower() or "breach" in raw.lower() else "MEDIUM",
            )
        return None


class FCAFinalNoticesScraper(CorpusScraper):
    """Scrapes FCA Final Notices (enforcement actions) listing page."""

    @property
    def jurisdiction(self) -> str:
        return "UK"

    @property
    def region(self) -> str:
        return "uk"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        # FCA Final Notices listing — JSON API
        api_url = "https://www.fca.org.uk/publication/final-notices/?from=0&limit=50&format=json"
        resp = await self._get(api_url)
        if not resp:
            # Fallback: HTML scrape
            async for c in self._scrape_html_listing():
                yield c
            return

        try:
            data = resp.json()
            notices = data.get("results", []) or data.get("items", [])
        except Exception:
            async for c in self._scrape_html_listing():
                yield c
            return

        for notice in notices[:30]:
            url = notice.get("url") or notice.get("link") or ""
            if not url.startswith("http"):
                url = "https://www.fca.org.uk" + url
            title = notice.get("title", "")
            date = notice.get("date", "")

            resp2 = await self._get(url)
            if not resp2:
                continue
            soup = self._parse_html(resp2.text)
            main = soup.find("main") or soup.find("article")
            if not main:
                continue
            text = self._clean(main.get_text(separator=" "))
            if len(text) < 100:
                continue

            # Extract penalty amount
            amount = _extract_penalty_amount(text)
            # Extract rule references
            rule_refs = _extract_all_rule_refs(text)

            for chunk_text in _chunk_text(text, 1000):
                yield CorpusChunk(
                    source="FCA Final Notice",
                    regulator="FCA",
                    sourcebook="Final Notices",
                    rule_ref=", ".join(rule_refs[:3]) if rule_refs else "FCA Enforcement",
                    rule_type="Enforcement",
                    jurisdiction="UK",
                    region="uk",
                    effective_date=date,
                    text=chunk_text,
                    title=title,
                    url=url,
                    tags="cass_breach_log,fca_incident_response,threat_intelligence_banking",
                    category="enforcement",
                    severity_signal="HIGH",
                )
                break  # one chunk per notice for now

    async def _scrape_html_listing(self) -> AsyncIterator[CorpusChunk]:
        resp = await self._get(FINAL_NOTICES_URL)
        if not resp:
            return
        soup = self._parse_html(resp.text)
        for a in soup.select("a[href*='/final-notices/']")[:20]:
            url = a["href"]
            if not url.startswith("http"):
                url = "https://www.fca.org.uk" + url
            resp2 = await self._get(url)
            if not resp2:
                continue
            soup2 = self._parse_html(resp2.text)
            main = soup2.find("main") or soup2.find("article")
            if not main:
                continue
            text = self._clean(main.get_text(separator=" "))
            if len(text) < 100:
                continue
            yield CorpusChunk(
                source="FCA Final Notice",
                regulator="FCA",
                sourcebook="Final Notices",
                rule_ref="FCA Enforcement",
                rule_type="Enforcement",
                jurisdiction="UK",
                region="uk",
                text=text[:1200],
                title=self._clean(a.get_text())[:120],
                url=url,
                tags="cass_breach_log,fca_incident_response",
                category="enforcement",
                severity_signal="HIGH",
            )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_rule_ref(text: str) -> str:
    m = re.search(r"(CASS|SUP|SYSC|DEPP|PRIN|CONC|BCOBS)\s+\d+[\.\d]*[RGA]?", text)
    return m.group(0) if m else ""


def _extract_all_rule_refs(text: str) -> list[str]:
    return list(dict.fromkeys(
        re.findall(r"(CASS|SUP|SYSC|DEPP|PRIN|CONC)\s+\d+[\.\d]*[RGA]?", text)
    ))


def _extract_date(soup) -> str:
    for cls in ["effective-date", "date", "published"]:
        el = soup.find(class_=cls)
        if el:
            return el.get_text().strip()[:20]
    return ""


def _extract_penalty_amount(text: str) -> float:
    m = re.search(r"£([\d,]+(?:\.\d+)?)\s*(?:million|m\b)?", text, re.IGNORECASE)
    if not m:
        return 0.0
    val = float(m.group(1).replace(",", ""))
    if "million" in m.group(0).lower() or " m" in m.group(0).lower():
        val *= 1_000_000
    return val


def _infer_rule_type(url: str) -> str:
    if "CASS" in url:
        return "CASS Rule"
    if "SYSC" in url:
        return "Governance Rule"
    if "SUP" in url:
        return "Supervisory Rule"
    if "DEPP" in url:
        return "Enforcement Rule"
    return "FCA Rule"


def _chunk_text(text: str, max_chars: int = 800) -> list[str]:
    """Split text into chunks of ~max_chars, breaking on sentence boundaries."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks: list[str] = []
    current = ""
    for s in sentences:
        if len(current) + len(s) + 1 <= max_chars:
            current = (current + " " + s).strip()
        else:
            if current:
                chunks.append(current)
            current = s[:max_chars]
    if current:
        chunks.append(current)
    return chunks or [text[:max_chars]]
