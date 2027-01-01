"""
GovRisk — Source Snippet Fetcher
Captures a text excerpt + title from any source URL as proof-of-data.

Every intelligence record ingested into GovRisk carries a source_snippet:
  - title   : page <title> or document heading
  - snippet : first meaningful paragraph(s), max 500 chars
  - url     : canonical source URL
  - fetched_at : ISO timestamp of when the snippet was captured

Usage:
    from tools.source_snippet import fetch_snippet, fetch_snippet_async
    proof = fetch_snippet("https://www.fca.org.uk/...")
    # {"url":..., "title":..., "snippet":..., "fetched_at":..., "error":""}
"""
from __future__ import annotations

import html.parser
import re
import threading
import time
from typing import Optional

import httpx

_CACHE: dict[str, dict] = {}
_CACHE_LOCK = threading.Lock()
_CACHE_TTL = 3600 * 6  # 6 hours

_HEADERS = {
    "User-Agent": (
        "GovRiskRegCorpus/1.0 (regulatory intelligence research; "
        "contact: compliance@govisk.com)"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.9",
}

# Tags whose content we always skip (noise, not evidence)
_SKIP_TAGS = frozenset({
    "script", "style", "nav", "footer", "header", "aside",
    "noscript", "form", "button", "select", "option",
})
# Tags that delimit paragraph-level content
_PARA_TAGS = frozenset({"p", "li", "h1", "h2", "h3", "h4", "h5", "td", "dd", "blockquote"})


class _HtmlSnippetExtractor(html.parser.HTMLParser):
    """
    Lightweight stdlib HTML extractor — no BeautifulSoup dependency.
    Collects paragraph-level text, skips nav/script/style noise.
    """

    def __init__(self) -> None:
        super().__init__()
        self._depth = 0
        self._skip_at: int | None = None  # depth at which we entered a skip tag
        self._in_title = False
        self._title_buf = ""
        self._para_buf = ""
        self.paragraphs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        tag = tag.lower()
        if self._skip_at is None and tag in _SKIP_TAGS:
            self._skip_at = self._depth
        self._depth += 1
        if tag == "title":
            self._in_title = True
        if tag in _PARA_TAGS:
            self._flush_para()

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        self._depth -= 1
        if tag == "title":
            self._in_title = False
        if tag in _PARA_TAGS:
            self._flush_para()
        if self._skip_at is not None and self._depth <= self._skip_at:
            self._skip_at = None

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_buf += data
            return
        if self._skip_at is not None:
            return
        self._para_buf += data

    def _flush_para(self) -> None:
        p = re.sub(r"\s+", " ", self._para_buf).strip()
        if p:
            self.paragraphs.append(p)
        self._para_buf = ""

    @property
    def title(self) -> str:
        return re.sub(r"\s+", " ", self._title_buf).strip()[:200]

    def best_text(self, min_para_len: int = 40, max_total: int = 500) -> str:
        out = ""
        for p in self.paragraphs:
            p = re.sub(r"\s+", " ", p).strip()
            if len(p) < min_para_len:
                continue
            remaining = max_total - len(out)
            if remaining <= 0:
                break
            if len(p) > remaining:
                out += p[:remaining] + "…"
                break
            out += p + " "
        return out.strip()


def fetch_snippet(url: str, max_chars: int = 500, timeout: int = 15) -> dict:
    """
    Synchronous: fetch a text snippet + title from url as proof-of-data.
    Returns a dict — never raises.

    Result schema:
      url        : the source URL
      title      : page title
      snippet    : extracted text excerpt (max_chars)
      fetched_at : UTC ISO timestamp
      error      : empty string on success, error message on failure
    """
    if not url or not url.startswith("http"):
        return {"url": url or "", "title": "", "snippet": "", "fetched_at": "", "error": "invalid url"}

    # In-memory cache
    with _CACHE_LOCK:
        cached = _CACHE.get(url)
    if cached and time.time() - cached.get("_ts", 0) < _CACHE_TTL:
        return {k: v for k, v in cached.items() if k != "_ts"}

    fetched_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    try:
        with httpx.Client(timeout=timeout, follow_redirects=True, headers=_HEADERS) as client:
            resp = client.get(url)

        if resp.status_code not in (200, 203):
            return {"url": url, "title": "", "snippet": "", "fetched_at": fetched_at,
                    "error": f"HTTP {resp.status_code}"}

        ct = resp.headers.get("content-type", "")

        if "html" in ct or "text" in ct:
            extractor = _HtmlSnippetExtractor()
            extractor.feed(resp.text[:60_000])  # process first 60 KB
            extractor._flush_para()
            title   = extractor.title
            snippet = extractor.best_text(max_total=max_chars)
        elif "json" in ct:
            # Regulatory JSON APIs — format key/value pairs as readable text
            raw = resp.text[:2000]
            snippet = re.sub(r'[{}\[\]"]', " ", raw)
            snippet = re.sub(r"\s+", " ", snippet).strip()[:max_chars]
            title = "API Data"
        elif "xml" in ct:
            raw = resp.text[:2000]
            snippet = re.sub(r"<[^>]+>", " ", raw)
            snippet = re.sub(r"\s+", " ", snippet).strip()[:max_chars]
            title = "XML Feed"
        else:
            snippet = resp.text[:max_chars]
            title = ""

        result = {"url": url, "title": title, "snippet": snippet,
                  "fetched_at": fetched_at, "error": ""}
        with _CACHE_LOCK:
            _CACHE[url] = {**result, "_ts": time.time()}
        return result

    except Exception as exc:
        return {"url": url, "title": "", "snippet": "", "fetched_at": fetched_at,
                "error": str(exc)[:200]}


async def fetch_snippet_async(url: str, max_chars: int = 500, timeout: int = 15) -> dict:
    """Async wrapper — runs fetch_snippet in a thread so it doesn't block the event loop."""
    import asyncio
    return await asyncio.to_thread(fetch_snippet, url, max_chars, timeout)


def fetch_snippets_batch(urls: list[str], max_chars: int = 500,
                         timeout: int = 15, max_workers: int = 6) -> dict[str, dict]:
    """
    Fetch snippets for multiple URLs in parallel.
    Returns {url: snippet_dict}.
    Used by corpus scrapers to bulk-fetch proof-of-data for a batch of records.
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed
    results: dict[str, dict] = {}
    unique = list(dict.fromkeys(u for u in urls if u and u.startswith("http")))
    if not unique:
        return results
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(fetch_snippet, u, max_chars, timeout): u for u in unique}
        for fut in as_completed(futures):
            u = futures[fut]
            try:
                results[u] = fut.result()
            except Exception as exc:
                results[u] = {"url": u, "title": "", "snippet": "", "fetched_at": "", "error": str(exc)}
    return results
