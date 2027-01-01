"""
GovRisk Corpus — Base Scraper
Async HTTP scraper with rate limiting, retry, and structured output.
Every source-specific scraper inherits from CorpusScraper.
"""

import asyncio
import hashlib
import json
import re
import time
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

import httpx
from bs4 import BeautifulSoup

import os as _os
BASE_DIR = Path(__file__).parent.parent.parent
_data_root = _os.getenv("DATA_DIR")
CORPUS_DIR = Path(_data_root) / "corpus" if _data_root else BASE_DIR / ".corpus"
CORPUS_DIR.mkdir(parents=True, exist_ok=True)


class CorpusChunk:
    """A single regulatory document chunk ready for embedding."""

    __slots__ = (
        "id", "source", "regulator", "sourcebook", "rule_ref",
        "rule_type", "jurisdiction", "region", "effective_date",
        "last_amended", "text", "title", "url", "tags",
        "category", "severity_signal",
        # Data provenance — text excerpt captured from source URL at ingest time
        "source_snippet", "source_title", "snippet_fetched_at",
    )

    def __init__(self, **kwargs):
        for k in self.__slots__:
            setattr(self, k, kwargs.get(k, ""))
        if not self.id:
            self.id = hashlib.sha256(
                f"{self.rule_ref or self.url or self.text[:80]}".encode()
            ).hexdigest()[:16]

    def to_dict(self) -> dict:
        return {k: getattr(self, k) for k in self.__slots__}

    @classmethod
    def from_dict(cls, d: dict) -> "CorpusChunk":
        return cls(**d)


class CorpusScraper(ABC):
    """
    Abstract base for all GovRisk corpus scrapers.

    Subclasses implement:
        - jurisdiction: str
        - region: str
        - scrape() -> AsyncIterator[CorpusChunk]
    """

    headers = {
        "User-Agent": (
            "GovRiskRegCorpus/1.0 (regulatory intelligence research; "
            "contact: compliance@govisk.com)"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-GB,en;q=0.9",
    }

    def __init__(self, rate_limit_rps: float = 1.0, timeout: int = 30):
        self._delay = 1.0 / max(rate_limit_rps, 0.1)
        self._timeout = timeout
        self._last_call: float = 0.0

    @property
    @abstractmethod
    def jurisdiction(self) -> str: ...

    @property
    @abstractmethod
    def region(self) -> str: ...

    @abstractmethod
    async def scrape(self) -> AsyncIterator[CorpusChunk]: ...

    async def _get(self, url: str, retries: int = 3, **kwargs) -> httpx.Response | None:
        """Rate-limited GET with exponential backoff."""
        now = time.monotonic()
        wait = self._delay - (now - self._last_call)
        if wait > 0:
            await asyncio.sleep(wait)
        self._last_call = time.monotonic()

        for attempt in range(retries):
            try:
                async with httpx.AsyncClient(
                    headers=self.headers,
                    timeout=self._timeout,
                    follow_redirects=True,
                ) as client:
                    resp = await client.get(url, **kwargs)
                    resp.raise_for_status()
                    return resp
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    await asyncio.sleep(5 * (attempt + 1))
                elif e.response.status_code in (404, 410):
                    return None
                else:
                    await asyncio.sleep(2 ** attempt)
            except (httpx.ConnectError, httpx.TimeoutException):
                await asyncio.sleep(2 ** attempt)
        return None

    @staticmethod
    def _clean(text: str) -> str:
        """Strip excess whitespace and control chars."""
        text = re.sub(r"\s+", " ", text or "").strip()
        return text

    @staticmethod
    def _parse_html(html: str) -> BeautifulSoup:
        try:
            return BeautifulSoup(html, "lxml")
        except Exception:
            try:
                return BeautifulSoup(html, "html.parser")
            except Exception:
                return BeautifulSoup("", "html.parser")

    def _save_chunk(self, chunk: CorpusChunk) -> None:
        """Persist a single chunk to .corpus/{jurisdiction}/{id}.json."""
        dest = CORPUS_DIR / self.jurisdiction.lower().replace(" ", "_")
        dest.mkdir(exist_ok=True)
        (dest / f"{chunk.id}.json").write_text(
            json.dumps(chunk.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    async def _fetch_proof(self, url: str, max_chars: int = 400) -> dict:
        """
        Fetch a source snippet from url as proof-of-data.
        Called per-record during scrape(); result stored on the CorpusChunk.
        """
        import sys as _sys
        _sys.path.insert(0, str(BASE_DIR))
        try:
            from tools.source_snippet import fetch_snippet_async
            return await fetch_snippet_async(url, max_chars=max_chars)
        except Exception:
            return {"url": url, "title": "", "snippet": "", "fetched_at": "", "error": "import failed"}

    def save_all(self, chunks: list[CorpusChunk]) -> int:
        for c in chunks:
            self._save_chunk(c)
        return len(chunks)


def load_corpus_chunks(
    jurisdiction: str | None = None,
    category: str | None = None,
    region: str | None = None,
    limit: int = 0,
) -> list[CorpusChunk]:
    """
    Load persisted corpus chunks with optional filters.
    Used by the RAG engine for fallback / testing without Qdrant.
    """
    chunks: list[CorpusChunk] = []
    search_dirs = []

    if jurisdiction:
        d = CORPUS_DIR / jurisdiction.lower().replace(" ", "_")
        if d.exists():
            search_dirs = [d]
    else:
        search_dirs = [d for d in CORPUS_DIR.iterdir() if d.is_dir()]

    for d in search_dirs:
        for f in d.glob("*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                chunk = CorpusChunk.from_dict(data)
                if region and chunk.region.lower() != region.lower():
                    continue
                if category and category.lower() not in chunk.category.lower():
                    continue
                chunks.append(chunk)
                if limit and len(chunks) >= limit:
                    return chunks
            except Exception:
                continue

    return chunks


def corpus_stats() -> dict:
    """Return summary statistics about the local corpus."""
    stats: dict[str, int] = {}
    total = 0
    for d in CORPUS_DIR.iterdir():
        if d.is_dir():
            n = sum(1 for _ in d.glob("*.json"))
            stats[d.name] = n
            total += n
    return {"total_chunks": total, "by_jurisdiction": stats}
