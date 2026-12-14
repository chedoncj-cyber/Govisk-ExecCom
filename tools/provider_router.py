"""
Multi-provider search and synthesis routing layer for Govisk ExecCom.

Search providers (find live news/regulatory content):
  - Perplexity  — PERPLEXITY_API_KEY
  - Tavily      — TAVILY_API_KEY
  - Brave       — BRAVE_API_KEY          (independent index, no Google/Bing dependency)

Synthesis providers (summarise search results into briefing text):
  - Gemini        — GEMINI_API_KEY        (Americas, APAC)
  - Mistral Large — MISTRAL_API_KEY       (UK, Europe — EU-native)
  - Cohere        — COHERE_API_KEY        (UK, Europe — Command R+)

All API keys are read exclusively from environment variables — never hardcoded.

If a key is absent, that provider is silently skipped.
The module is fully backward-compatible: when none of the new keys are set,
the system works exactly as before (Perplexity only via gateway.py).
"""

import asyncio
import logging
import os
from pathlib import Path

import httpx

log = logging.getLogger("provider_router")

# ── Shared HTTP timeout ───────────────────────────────────────────────────────
_TIMEOUT = httpx.Timeout(25.0)

# ── Region → synthesis provider priority ─────────────────────────────────────
# LLM7 (UK-hosted, DeepSeek V4 Pro) is preferred for regions with MENA/EU-adjacent
# regulatory framing where UK-hosted inference is advantageous.
REGION_SYNTHESIS_MAP: dict[str, list[str]] = {
    # ── Original 6 regions ───────────────────────────────────────────────────
    "uk":             ["mistral", "llm7",    "cohere",  "gemini"],
    "europe":         ["cohere",  "mistral", "llm7",    "gemini"],
    "north-america":  ["gemini",  "mistral", "cohere",  "llm7"],
    "latin-america":  ["gemini",  "mistral", "cohere",  "llm7"],
    "asia-pacific":   ["gemini",  "cohere",  "llm7",    "mistral"],
    "africa":         ["gemini",  "cohere",  "llm7",    "mistral"],
    # ── 17 new regions ───────────────────────────────────────────────────────
    "middle-east":    ["llm7",    "cohere",  "mistral", "gemini"],
    "south-asia":     ["gemini",  "llm7",    "cohere",  "mistral"],
    "southeast-asia": ["gemini",  "llm7",    "cohere",  "mistral"],
    "eastern-europe": ["llm7",    "mistral", "cohere",  "gemini"],
    "nordic-baltic":  ["mistral", "llm7",    "cohere",  "gemini"],
    "caribbean":      ["gemini",  "llm7",    "cohere",  "mistral"],
    "oceania":        ["gemini",  "llm7",    "cohere",  "mistral"],
    "central-america":["gemini",  "llm7",    "mistral", "cohere"],
    "north-africa":   ["llm7",    "cohere",  "mistral", "gemini"],
    "west-africa":    ["gemini",  "llm7",    "cohere",  "mistral"],
    "east-africa":    ["gemini",  "llm7",    "cohere",  "mistral"],
    "southern-africa":["gemini",  "llm7",    "cohere",  "mistral"],
    "central-africa": ["gemini",  "llm7",    "cohere",  "mistral"],
    "central-asia":   ["llm7",    "mistral", "gemini",  "cohere"],
    "caucasus":       ["llm7",    "mistral", "cohere",  "gemini"],
    "indian-ocean":   ["gemini",  "llm7",    "cohere",  "mistral"],
    "pacific-islands":["gemini",  "llm7",    "cohere",  "mistral"],
}


# ─────────────────────────────────────────────────────────────────────────────
# BASE CLASSES
# ─────────────────────────────────────────────────────────────────────────────

class BaseSearchProvider:
    name: str = "base"

    async def search(self, query: str, region: str) -> list[dict]:
        """Return list of {"headline", "summary", "url", "date", "source"}."""
        raise NotImplementedError


class BaseSynthesisProvider:
    name: str = "base"

    async def synthesise(self, content: str, region: str, topic: str) -> str:
        """Return a 2-3 sentence regulatory intelligence summary."""
        raise NotImplementedError


# ─────────────────────────────────────────────────────────────────────────────
# SEARCH PROVIDERS
# ─────────────────────────────────────────────────────────────────────────────

class PerplexitySearchProvider(BaseSearchProvider):
    """
    Calls Perplexity's /chat/completions with sonar (online) model.
    Mirrors the existing pattern in gateway.py's _fetch_live_world_items.
    """
    name = "perplexity"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def search(self, query: str, region: str) -> list[dict]:
        system = (
            "You are a global financial regulatory intelligence analyst. "
            "Search for recent news about the query. "
            "Return ONLY a JSON array. Each item must have: "
            "headline (string), summary (1-2 sentences), url (string), "
            "date (YYYY-MM), source (publisher name). "
            "Return 5-8 items. No markdown, no explanation, just the JSON array."
        )
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    "https://api.perplexity.ai/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "sonar",
                        "messages": [
                            {"role": "system", "content": system},
                            {"role": "user", "content": query},
                        ],
                        "max_tokens": 2000,
                    },
                )
                resp.raise_for_status()
                raw = resp.json()["choices"][0]["message"]["content"].strip()
                # Strip markdown fences if present
                if raw.startswith("```"):
                    raw = raw.split("```")[1]
                    if raw.startswith("json"):
                        raw = raw[4:]
                import json
                items = json.loads(raw.strip())
                if not isinstance(items, list):
                    return []
                result = []
                for item in items:
                    result.append({
                        "headline": str(item.get("headline", "")),
                        "summary":  str(item.get("summary", "")),
                        "url":      str(item.get("url", "")),
                        "date":     str(item.get("date", "")),
                        "source":   str(item.get("source", "Perplexity")),
                    })
                log.info(
                    f"perplexity_search region={region} results={len(result)}"
                )
                return result
        except Exception as exc:
            log.warning(f"perplexity_search_failed region={region}: {exc}")
            return []


class BraveSearchProvider(BaseSearchProvider):
    """
    GET https://api.search.brave.com/res/v1/web/search
    Header: X-Subscription-Token — independent index, no Google/Bing dependency.
    freshness=pw returns results from the past week (ideal for regulatory news).
    """
    name = "brave"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def search(self, query: str, region: str) -> list[dict]:
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.get(
                    "https://api.search.brave.com/res/v1/web/search",
                    headers={
                        "X-Subscription-Token": self._api_key,
                        "Accept":               "application/json",
                        "Accept-Encoding":      "gzip",
                    },
                    params={
                        "q":         query,
                        "count":     10,
                        "freshness": "pw",   # past week
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                raw_results = data.get("web", {}).get("results", [])
                result = []
                for item in raw_results:
                    result.append({
                        "headline": str(item.get("title", "")),
                        "summary":  str(item.get("description", ""))[:300],
                        "url":      str(item.get("url", "")),
                        "date":     str(item.get("page_age", "")),
                        "source":   "Brave Search",
                    })
                log.info(f"brave_search region={region} results={len(result)}")
                return result
        except Exception as exc:
            log.warning(f"brave_search_failed region={region}: {exc}")
            return []


class ExaSearchProvider(BaseSearchProvider):
    """
    POST https://api.exa.ai/search
    Neural (semantic) web search — retrieves full page text with relevance scores.
    Excellent for regulatory source retrieval from official government/regulator sites.
    """
    name = "exa"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def search(self, query: str, region: str) -> list[dict]:
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    "https://api.exa.ai/search",
                    headers={
                        "x-api-key": self._api_key,
                        "Content-Type": "application/json",
                    },
                    json={
                        "query": query,
                        "type": "neural",
                        "numResults": 8,
                        "contents": {
                            "text": {"maxCharacters": 400},
                        },
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                raw_results = data.get("results", [])
                result = []
                for item in raw_results:
                    text = item.get("text", "")
                    result.append({
                        "headline": str(item.get("title", "")),
                        "summary":  str(text)[:300],
                        "url":      str(item.get("url", "")),
                        "date":     str(item.get("publishedDate", ""))[:10],
                        "source":   "Exa",
                    })
                log.info(f"exa_search region={region} results={len(result)}")
                return result
        except Exception as exc:
            log.warning(f"exa_search_failed region={region}: {exc}")
            return []


class TavilySearchProvider(BaseSearchProvider):
    """
    POST https://api.tavily.com/search
    Body: api_key, query, search_depth=advanced, max_results=8, include_answer=True
    """
    name = "tavily"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def search(self, query: str, region: str) -> list[dict]:
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key":      self._api_key,
                        "query":        query,
                        "search_depth": "advanced",
                        "max_results":  8,
                        "include_answer": True,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                raw_results = data.get("results", [])
                result = []
                for item in raw_results:
                    result.append({
                        "headline": str(item.get("title", "")),
                        "summary":  str(item.get("content", ""))[:300],
                        "url":      str(item.get("url", "")),
                        "date":     str(item.get("published_date", "")),
                        "source":   "Tavily",
                    })
                log.info(
                    f"tavily_search region={region} results={len(result)}"
                )
                return result
        except Exception as exc:
            log.warning(f"tavily_search_failed region={region}: {exc}")
            return []



# ─────────────────────────────────────────────────────────────────────────────
# SYNTHESIS PROVIDERS
# ─────────────────────────────────────────────────────────────────────────────

class GeminiSynthesisProvider(BaseSynthesisProvider):
    """
    POST https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent
    API key passed as query param.
    """
    name = "gemini"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def synthesise(self, content: str, region: str, topic: str) -> str:
        prompt = (
            f"Summarise these regulatory intelligence items for {region} in 2-3 sentences: {content}"
        )
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
                    f"?key={self._api_key}",
                    json={
                        "contents": [{"parts": [{"text": prompt}]}]
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                log.info(f"gemini_synthesis region={region} chars={len(text)}")
                return text
        except Exception as exc:
            log.warning(f"gemini_synthesis_failed region={region}: {exc}")
            return ""


class MistralSynthesisProvider(BaseSynthesisProvider):
    """
    POST https://api.mistral.ai/v1/chat/completions
    model: mistral-large-latest
    Prompt emphasises EU/UK regulatory framing.
    """
    name = "mistral"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def synthesise(self, content: str, region: str, topic: str) -> str:
        prompt = (
            f"You are a EU/UK regulatory intelligence analyst. "
            f"Summarise the following regulatory intelligence items for {region} in 2-3 concise sentences, "
            f"focusing on enforcement actions, new rules, and compliance implications: {content}"
        )
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    "https://api.mistral.ai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type":  "application/json",
                    },
                    json={
                        "model": "mistral-large-latest",
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 200,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = (
                    data.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )
                log.info(f"mistral_synthesis region={region} chars={len(text)}")
                return text
        except Exception as exc:
            log.warning(f"mistral_synthesis_failed region={region}: {exc}")
            return ""


class CohereSynthesisProvider(BaseSynthesisProvider):
    """
    POST https://api.cohere.com/v2/chat
    model: command-r-plus
    Headers: Authorization: Bearer {key}
    Strong on UK/EU regulatory and compliance language.
    """
    name = "cohere"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def synthesise(self, content: str, region: str, topic: str) -> str:
        prompt = (
            f"You are a financial regulatory intelligence analyst. "
            f"Summarise the following regulatory intelligence items for {region} in 2-3 concise sentences, "
            f"focusing on enforcement actions, compliance risks, and regulatory changes: {content}"
        )
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    "https://api.cohere.com/v2/chat",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type":  "application/json",
                    },
                    json={
                        "model": "command-r-plus",
                        "messages": [{"role": "user", "content": prompt}],
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = (
                    data.get("message", {})
                    .get("content", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                log.info(f"cohere_synthesis region={region} chars={len(text)}")
                return text
        except Exception as exc:
            log.warning(f"cohere_synthesis_failed region={region}: {exc}")
            return ""


class LLM7SynthesisProvider(BaseSynthesisProvider):
    """
    POST https://api.llm7.io/v1/chat/completions  (OpenAI-compatible)
    model: deepseek-v4-pro
    UK-hosted — preferred for MENA, Central/Eastern Europe, and regions where
    EU/UK regulatory framing is advantageous. Requires LLM7_API_KEY.
    """
    name = "llm7"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def synthesise(self, content: str, region: str, topic: str) -> str:
        prompt = (
            f"You are a global financial regulatory intelligence analyst. "
            f"Summarise the following regulatory intelligence items for {region} in 2-3 concise "
            f"sentences, focusing on enforcement actions, compliance risks, and regulatory changes. "
            f"Be precise about regulator names and rule references: {content}"
        )
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    "https://api.llm7.io/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type":  "application/json",
                    },
                    json={
                        "model": "deepseek-v4-pro",
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 200,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = (
                    data.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )
                log.info(f"llm7_synthesis region={region} chars={len(text)}")
                return text
        except Exception as exc:
            log.warning(f"llm7_synthesis_failed region={region}: {exc}")
            return ""


# ─────────────────────────────────────────────────────────────────────────────
# THE ROUTER
# ─────────────────────────────────────────────────────────────────────────────

class ProviderRouter:
    """
    Aggregates multiple search providers (fires in parallel, deduplicates)
    and routes synthesis requests by region priority.

    Only initialises providers whose API keys are present in env vars.
    Fully backward-compatible — if no new keys are set, the class is a no-op
    and gateway.py continues to use Perplexity directly.
    """

    def __init__(self) -> None:
        self._search_providers: list[BaseSearchProvider] = []
        self._synthesis_providers: dict[str, BaseSynthesisProvider] = {}

        # ── Search providers ──────────────────────────────────────────────────
        perplexity_key = os.getenv("PERPLEXITY_API_KEY", "")
        if perplexity_key:
            self._search_providers.append(PerplexitySearchProvider(perplexity_key))

        exa_key = os.getenv("EXA_API_KEY", "")
        if exa_key:
            self._search_providers.append(ExaSearchProvider(exa_key))

        tavily_key = os.getenv("TAVILY_API_KEY", "")
        if tavily_key:
            self._search_providers.append(TavilySearchProvider(tavily_key))

        brave_key = os.getenv("BRAVE_API_KEY", "")
        if brave_key:
            self._search_providers.append(BraveSearchProvider(brave_key))

        # ── Synthesis providers ───────────────────────────────────────────────
        gemini_key = os.getenv("GEMINI_API_KEY", "")
        if gemini_key:
            self._synthesis_providers["gemini"] = GeminiSynthesisProvider(gemini_key)

        mistral_key = os.getenv("MISTRAL_API_KEY", "")
        if mistral_key:
            self._synthesis_providers["mistral"] = MistralSynthesisProvider(mistral_key)

        cohere_key = os.getenv("COHERE_API_KEY", "")
        if cohere_key:
            self._synthesis_providers["cohere"] = CohereSynthesisProvider(cohere_key)

        llm7_key = os.getenv("LLM7_API_KEY", "")
        if llm7_key:
            self._synthesis_providers["llm7"] = LLM7SynthesisProvider(llm7_key)

        log.info(
            f"provider_router_init "
            f"search={[p.name for p in self._search_providers]} "
            f"synthesis={list(self._synthesis_providers.keys())}"
        )

    # ── Public API ────────────────────────────────────────────────────────────

    async def search_all(self, query: str, region: str) -> list[dict]:
        """
        Fire all available search providers in parallel, merge + deduplicate.
        Always includes Perplexity if PERPLEXITY_API_KEY is set.
        Returns merged list deduplicated by headline prefix, capped at 15.
        """
        if not self._search_providers:
            return []

        tasks = [p.search(query, region) for p in self._search_providers]
        batches = await asyncio.gather(*tasks, return_exceptions=True)

        merged: list[dict] = []
        seen_headlines: set[str] = set()
        for batch in batches:
            if isinstance(batch, Exception):
                log.warning(f"search_provider_exception region={region}: {batch}")
                continue
            for item in batch:
                key = item.get("headline", "")[:60].lower().strip()
                if key and key not in seen_headlines:
                    seen_headlines.add(key)
                    merged.append(item)

        return merged[:15]

    async def synthesise(self, content: str, region: str, topic: str) -> str:
        """
        Try synthesis providers in region-priority order, return first success.
        Returns empty string if all providers fail — caller falls back to raw content.
        """
        if not self._synthesis_providers:
            return ""

        priority = REGION_SYNTHESIS_MAP.get(region, ["gemini", "mistral"])
        for name in priority:
            provider = self._synthesis_providers.get(name)
            if provider is None:
                continue
            try:
                result = await asyncio.wait_for(
                    provider.synthesise(content, region, topic),
                    timeout=30.0,
                )
                if result:
                    return result
            except asyncio.TimeoutError:
                log.warning(f"synthesis_timeout provider={name} region={region}")
            except Exception as exc:
                log.warning(f"synthesis_failed provider={name} region={region}: {exc}")

        return ""  # all providers failed — caller falls back to raw content

    # ── Introspection ─────────────────────────────────────────────────────────

    def status(self) -> dict:
        """Return which providers are active."""
        return {
            "search":    [p.name for p in self._search_providers],
            "synthesis": list(self._synthesis_providers.keys()),
            "region_synthesis_map": REGION_SYNTHESIS_MAP,
        }


# ── Module-level singleton — initialised once on import ──────────────────────
router = ProviderRouter()
