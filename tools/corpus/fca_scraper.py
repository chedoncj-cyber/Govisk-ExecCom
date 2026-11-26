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
FCA_PUB_BASE = "https://www.fca.org.uk"

# FCA Publications — static HTML, scrapable
# (key, url, category, tags)
FCA_PUBLICATION_PAGES = [
    ("FCA Financial Crime", f"{FCA_PUB_BASE}/firms/financial-crime", "AML", "threat_intelligence_banking,blacklist_report"),
    ("FCA Operational Resilience", f"{FCA_PUB_BASE}/firms/operational-resilience", "operational resilience", "physical_security_audit,cyber_threat_assessment"),
    ("FCA Cyber Resilience", f"{FCA_PUB_BASE}/firms/cyber-resilience", "cyber", "cyber_threat_assessment"),
    ("FCA Client Assets", f"{FCA_PUB_BASE}/firms/client-assets-custody", "CASS", "cass_health_check,client_money_segregation"),
    ("FCA SM&CR Firms", f"{FCA_PUB_BASE}/firms/senior-managers-certification-regime", "SM&CR", "executive_protection,grc_report"),
    ("FCA Third Party Risk", f"{FCA_PUB_BASE}/firms/third-party-service-providers", "outsourcing", "grc_third_party_oversight,due_diligence"),
    ("FCA Consumer Duty", f"{FCA_PUB_BASE}/firms/consumer-duty", "conduct", "grc_report"),
    ("FCA Financial Crime Guide", f"{FCA_PUB_BASE}/firms/financial-crime/financial-crime-guide", "AML", "threat_intelligence_banking,blacklist_report"),
]

FINAL_NOTICES_URL = "https://www.fca.org.uk/publication/final-notices/"
POLICY_STATEMENTS_URL = "https://www.fca.org.uk/publications/policy-statements"


class FCAHandbookScraper(CorpusScraper):
    """
    Scrapes FCA Publication pages (static HTML).
    Note: FCA Handbook itself is a JS SPA — use PerplexityCorpusSeeder for handbook rules.
    This scraper covers FCA Policy Statements, Supervisory Notices, Decision Notices etc.
    """

    @property
    def jurisdiction(self) -> str:
        return "UK"

    @property
    def region(self) -> str:
        return "uk"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        for pub_type, url, category, tags in FCA_PUBLICATION_PAGES:
            resp = await self._get(url)
            if not resp:
                continue

            # Check for JS-only page
            if "javascript is disabled" in resp.text.lower():
                continue

            soup = self._parse_html(resp.text)

            # Extract landing page content — FCA uses <article class="page..."> not <main>
            main = (
                soup.find("article")
                or soup.find(attrs={"role": "main"})
                or soup.find("div", class_=re.compile(r"content|page-content|article"))
                or soup.find("main")
            )
            if not main:
                continue
            for el in main.find_all(["nav", "script", "style", "aside"]):
                el.decompose()
            page_text = self._clean(main.get_text(separator=" "))
            if len(page_text) >= 100:
                for chunk_text in _chunk_text(page_text, 900):
                    h1 = soup.find("h1") or soup.find("h2")
                    title = self._clean(h1.get_text()) if h1 else pub_type
                    yield CorpusChunk(
                        source=f"FCA {pub_type}",
                        regulator="FCA",
                        sourcebook=pub_type,
                        rule_ref=pub_type,
                        rule_type="FCA Publication",
                        jurisdiction="UK",
                        region="uk",
                        effective_date=_extract_date(soup),
                        text=chunk_text,
                        title=title,
                        url=url,
                        tags=tags,
                        category=category,
                        severity_signal="MEDIUM",
                    )
                    break  # one chunk from landing page

            # Follow individual publication links
            pub_links = []
            for a in soup.select("a[href]"):
                href = a.get("href", "")
                if any(kw in href for kw in ["/publication/", "/publications/", "/policy-statement", "/consultation-paper", "/supervisory-notice", "/decision-notice"]):
                    full = href if href.startswith("http") else FCA_PUB_BASE + href
                    pub_links.append((full, self._clean(a.get_text())[:100]))
            pub_links = list(dict.fromkeys(h for h, _ in pub_links))[:12]

            for pub_url in pub_links:
                if any(pub_url.lower().endswith(ext) for ext in [".pdf", ".docx", ".xlsx", ".zip"]):
                    continue
                resp2 = await self._get(pub_url)
                if not resp2:
                    continue
                ct = resp2.headers.get("content-type", "")
                if "html" not in ct:
                    continue
                if "javascript is disabled" in resp2.text.lower():
                    continue
                soup2 = self._parse_html(resp2.text)
                main2 = (
                    soup2.find("article")
                    or soup2.find(attrs={"role": "main"})
                    or soup2.find("div", class_=re.compile(r"content|page-content"))
                    or soup2.find("main")
                )
                if not main2:
                    continue
                for el in main2.find_all(["nav", "script", "style", "aside"]):
                    el.decompose()
                text = self._clean(main2.get_text(separator=" "))
                if len(text) < 120:
                    continue
                h1 = soup2.find("h1") or soup2.find("h2")
                title = self._clean(h1.get_text()) if h1 else pub_url.split("/")[-1]
                rule_refs = _extract_all_rule_refs(text)
                for chunk_text in _chunk_text(text, 900):
                    yield CorpusChunk(
                        source=f"FCA {pub_type}",
                        regulator="FCA",
                        sourcebook=pub_type,
                        rule_ref=", ".join(rule_refs[:3]) if rule_refs else pub_type,
                        rule_type="FCA Publication",
                        jurisdiction="UK",
                        region="uk",
                        effective_date=_extract_date(soup2),
                        text=chunk_text,
                        title=title,
                        url=pub_url,
                        tags=tags,
                        category=category,
                        severity_signal="HIGH" if rule_refs else "MEDIUM",
                    )
                    break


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
