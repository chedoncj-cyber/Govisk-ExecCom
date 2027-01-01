"""
Multi-Provider Routing Layer — Data Caucus Edition (v4)
GovRisk ExecCom Intelligence Platform

Search providers (fire in parallel — quantum search layer):
  - Perplexity   — PERPLEXITY_API_KEY    (sonar online, cited sources)
  - Tavily        — TAVILY_API_KEY        (agent-optimised, structured)
  - Brave Search  — BRAVE_API_KEY         (independent index)
  - Exa           — EXA_API_KEY           (neural semantic search)
  - Newsdata.io   — NEWSDATA_API_KEY      (global news, 12 categories, free tier)
  - GNews         — GNEWS_API_KEY         (EU-hosted, GDPR-friendly, free tier)
  - GDELT         — no key required       (global event database, fully free)

Synthesis providers (region-routed, full failover chain):
  - Google Gemini  — GEMINI_API_KEY       (Americas, APAC — primary)
  - Mistral Large  — MISTRAL_API_KEY      (UK, Europe — EU-native)
  - Cohere R+      — COHERE_API_KEY       (UK, Europe — Command R+)
  - LLM7           — LLM7_API_KEY         (UK-hosted, GDPR — MENA/Central Asia)
  - Groq           — GROQ_API_KEY         (ultra-fast LLaMA 4, free tier)
  - Cerebras       — CEREBRAS_API_KEY     (ultra-fast inference, free tier)
  - OpenRouter     — OPENROUTER_API_KEY   (multi-model gateway, free tier models)

Data Caucus (RAG consensus):
  - synthesise_caucus() fires all available synthesis providers in parallel
  - Each independently rates content RED/AMBER/GREEN
  - Majority vote produces final RAG rating with confidence score

All API keys exclusively from environment variables — never hardcoded.
Providers silently skipped if key absent. Fully backward-compatible.

GDPR/SOC2: All providers are US or EU-hosted. No China-based providers.
UK GDPR Art.44: CN-hosted providers (Qwen, Yi, MiniMax, Kimi) excluded.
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
    # Priority order: 1st choice → 2nd → 3rd → 4th → 5th (Groq/Cerebras always in chain)
    "uk":             ["mistral", "llm7",    "cohere",   "groq",     "gemini",   "cerebras", "openrouter"],
    "europe":         ["cohere",  "mistral", "llm7",     "groq",     "gemini",   "cerebras", "openrouter"],
    "north-america":  ["gemini",  "groq",    "cerebras", "mistral",  "cohere",   "llm7",     "openrouter"],
    "latin-america":  ["gemini",  "groq",    "cerebras", "mistral",  "cohere",   "llm7",     "openrouter"],
    "asia-pacific":   ["gemini",  "cohere",  "groq",     "llm7",     "mistral",  "cerebras", "openrouter"],
    "africa":         ["gemini",  "cohere",  "groq",     "llm7",     "mistral",  "cerebras", "openrouter"],
    "middle-east":    ["llm7",    "cohere",  "mistral",  "groq",     "gemini",   "cerebras", "openrouter"],
    "south-asia":     ["gemini",  "llm7",    "groq",     "cohere",   "mistral",  "cerebras", "openrouter"],
    "southeast-asia": ["gemini",  "llm7",    "groq",     "cohere",   "mistral",  "cerebras", "openrouter"],
    "eastern-europe": ["llm7",    "mistral", "cohere",   "groq",     "gemini",   "cerebras", "openrouter"],
    "nordic-baltic":  ["mistral", "llm7",    "cohere",   "groq",     "gemini",   "cerebras", "openrouter"],
    "caribbean":      ["gemini",  "groq",    "llm7",     "cohere",   "mistral",  "cerebras", "openrouter"],
    "oceania":        ["gemini",  "groq",    "llm7",     "cohere",   "mistral",  "cerebras", "openrouter"],
    "central-america":["gemini",  "groq",    "llm7",     "mistral",  "cohere",   "cerebras", "openrouter"],
    "north-africa":   ["llm7",    "cohere",  "mistral",  "groq",     "gemini",   "cerebras", "openrouter"],
    "west-africa":    ["gemini",  "llm7",    "groq",     "cohere",   "mistral",  "cerebras", "openrouter"],
    "east-africa":    ["gemini",  "llm7",    "groq",     "cohere",   "mistral",  "cerebras", "openrouter"],
    "southern-africa":["gemini",  "llm7",    "groq",     "cohere",   "mistral",  "cerebras", "openrouter"],
    "central-africa": ["gemini",  "llm7",    "groq",     "cohere",   "mistral",  "cerebras", "openrouter"],
    "central-asia":   ["llm7",    "mistral", "groq",     "gemini",   "cohere",   "cerebras", "openrouter"],
    "caucasus":       ["llm7",    "mistral", "cohere",   "groq",     "gemini",   "cerebras", "openrouter"],
    "indian-ocean":   ["gemini",  "llm7",    "groq",     "cohere",   "mistral",  "cerebras", "openrouter"],
    "pacific-islands":["gemini",  "llm7",    "groq",     "cohere",   "mistral",  "cerebras", "openrouter"],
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
# NEW SEARCH PROVIDERS
# ─────────────────────────────────────────────────────────────────────────────

class NewsdataSearchProvider(BaseSearchProvider):
    """
    GET https://newsdata.io/api/1/news
    Free tier: 200 requests/day. 12 category filters.
    Returns real news articles from 180+ countries.
    Env var: NEWSDATA_API_KEY
    """
    name = "newsdata"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def search(self, query: str, region: str) -> list[dict]:
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.get(
                    "https://newsdata.io/api/1/news",
                    params={
                        "apikey":    self._api_key,
                        "q":         query,
                        "language":  "en",
                        "category":  "business,politics,crime,health,technology,science",
                        "size":      8,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                result = []
                for item in data.get("results", []):
                    result.append({
                        "headline": str(item.get("title", "")),
                        "summary":  str(item.get("description", "") or "")[:300],
                        "url":      str(item.get("link", "")),
                        "date":     str(item.get("pubDate", ""))[:10],
                        "source":   str(item.get("source_name", "Newsdata")),
                    })
                log.info(f"newsdata_search region={region} results={len(result)}")
                return result
        except Exception as exc:
            log.warning(f"newsdata_search_failed region={region}: {exc}")
            return []


class GNewsSearchProvider(BaseSearchProvider):
    """
    GET https://gnews.io/api/v4/search
    EU-hosted (France), GDPR-friendly. Free tier: 100 requests/day.
    Env var: GNEWS_API_KEY
    """
    name = "gnews"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def search(self, query: str, region: str) -> list[dict]:
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.get(
                    "https://gnews.io/api/v4/search",
                    params={
                        "q":      query,
                        "token":  self._api_key,
                        "lang":   "en",
                        "max":    8,
                        "in":     "title,description",
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                result = []
                for item in data.get("articles", []):
                    result.append({
                        "headline": str(item.get("title", "")),
                        "summary":  str(item.get("description", "") or "")[:300],
                        "url":      str(item.get("url", "")),
                        "date":     str(item.get("publishedAt", ""))[:10],
                        "source":   str(item.get("source", {}).get("name", "GNews")),
                    })
                log.info(f"gnews_search region={region} results={len(result)}")
                return result
        except Exception as exc:
            log.warning(f"gnews_search_failed region={region}: {exc}")
            return []


class GDELTSearchProvider(BaseSearchProvider):
    """
    GET https://api.gdeltproject.org/api/v2/doc/doc
    Completely free, no API key required. Global Event Database.
    Covers 65 languages, 215 countries. Near real-time news.
    """
    name = "gdelt"

    async def search(self, query: str, region: str) -> list[dict]:
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.get(
                    "https://api.gdeltproject.org/api/v2/doc/doc",
                    params={
                        "query":      f"{query} sourcelang:english",
                        "mode":       "artlist",
                        "maxrecords": 10,
                        "format":     "json",
                        "sort":       "datedesc",
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                result = []
                for item in data.get("articles", []):
                    result.append({
                        "headline": str(item.get("title", "")),
                        "summary":  str(item.get("seendate", ""))[:300],
                        "url":      str(item.get("url", "")),
                        "date":     str(item.get("seendate", ""))[:8],
                        "source":   str(item.get("domain", "GDELT")),
                    })
                log.info(f"gdelt_search region={region} results={len(result)}")
                return result
        except Exception as exc:
            log.warning(f"gdelt_search_failed region={region}: {exc}")
            return []


# ─────────────────────────────────────────────────────────────────────────────
# NEW SYNTHESIS PROVIDERS
# ─────────────────────────────────────────────────────────────────────────────

class GroqSynthesisProvider(BaseSynthesisProvider):
    """
    POST https://api.groq.com/openai/v1/chat/completions (OpenAI-compatible)
    model: llama-3.3-70b-versatile (or moonshotai/kimi-k2-instruct)
    Free tier available. Ultra-fast inference (~500 tok/s).
    US-hosted, SOC2 Type II, GDPR-compliant.
    Env var: GROQ_API_KEY
    """
    name = "groq"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def synthesise(self, content: str, region: str, topic: str) -> str:
        prompt = (
            f"You are a global financial regulatory intelligence analyst. "
            f"Summarise these intelligence items for {region} in 2-3 concise sentences, "
            f"focusing on enforcement actions, compliance risks, and regulatory changes. "
            f"Be precise about regulator names and rule references: {content}"
        )
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type":  "application/json",
                    },
                    json={
                        "model":      "llama-3.3-70b-versatile",
                        "messages":   [{"role": "user", "content": prompt}],
                        "max_tokens": 200,
                    },
                )
                resp.raise_for_status()
                text = (
                    resp.json().get("choices", [{}])[0]
                    .get("message", {}).get("content", "").strip()
                )
                log.info(f"groq_synthesis region={region} chars={len(text)}")
                return text
        except Exception as exc:
            log.warning(f"groq_synthesis_failed region={region}: {exc}")
            return ""


class CerebrasSynthesisProvider(BaseSynthesisProvider):
    """
    POST https://api.cerebras.ai/v1/chat/completions (OpenAI-compatible)
    model: llama-3.3-70b
    Free tier available. Wafer-scale inference — extremely fast.
    US-hosted, SOC2, GDPR-compliant.
    Env var: CEREBRAS_API_KEY
    """
    name = "cerebras"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def synthesise(self, content: str, region: str, topic: str) -> str:
        prompt = (
            f"You are a global financial regulatory intelligence analyst. "
            f"Summarise these intelligence items for {region} in 2-3 concise sentences, "
            f"focusing on enforcement actions, compliance risks, and regulatory changes: {content}"
        )
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    "https://api.cerebras.ai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type":  "application/json",
                    },
                    json={
                        "model":      "llama-3.3-70b",
                        "messages":   [{"role": "user", "content": prompt}],
                        "max_tokens": 200,
                    },
                )
                resp.raise_for_status()
                text = (
                    resp.json().get("choices", [{}])[0]
                    .get("message", {}).get("content", "").strip()
                )
                log.info(f"cerebras_synthesis region={region} chars={len(text)}")
                return text
        except Exception as exc:
            log.warning(f"cerebras_synthesis_failed region={region}: {exc}")
            return ""


class OpenRouterSynthesisProvider(BaseSynthesisProvider):
    """
    POST https://openrouter.ai/api/v1/chat/completions (OpenAI-compatible)
    model: google/gemma-3-27b-it:free  (free tier, no cost)
    Multi-model gateway. Free models include Gemma 3, LLaMA, Qwen (non-CN routing).
    US-hosted. GDPR-compliant via standard DPA.
    Env var: OPENROUTER_API_KEY
    """
    name = "openrouter"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    async def synthesise(self, content: str, region: str, topic: str) -> str:
        prompt = (
            f"You are a global financial regulatory intelligence analyst. "
            f"Summarise these intelligence items for {region} in 2-3 concise sentences, "
            f"focusing on enforcement actions, compliance risks, and regulatory changes: {content}"
        )
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type":  "application/json",
                        "HTTP-Referer":  "https://govisk.com",
                        "X-Title":       "GovRisk ExecCom Intelligence",
                    },
                    json={
                        "model":      "google/gemma-3-27b-it:free",
                        "messages":   [{"role": "user", "content": prompt}],
                        "max_tokens": 200,
                    },
                )
                resp.raise_for_status()
                text = (
                    resp.json().get("choices", [{}])[0]
                    .get("message", {}).get("content", "").strip()
                )
                log.info(f"openrouter_synthesis region={region} chars={len(text)}")
                return text
        except Exception as exc:
            log.warning(f"openrouter_synthesis_failed region={region}: {exc}")
            return ""


# ─────────────────────────────────────────────────────────────────────────────
# RAG RATER — Data Caucus
# ─────────────────────────────────────────────────────────────────────────────

RAG_PROMPT = (
    "You are a country risk intelligence analyst. "
    "Based on the following news and intelligence items, rate this country/region "
    "using a RAG (Red-Amber-Green) system:\n\n"
    "RED   = High risk: active instability, enforcement actions, sanctions, crisis\n"
    "AMBER = Moderate risk: emerging risks, regulatory uncertainty, tensions\n"
    "GREEN = Low risk: stable, positive developments, compliance improvements\n\n"
    "Reply with EXACTLY one word: RED, AMBER, or GREEN. Nothing else.\n\n"
    "Content: {content}"
)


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

        # ── Search providers (quantum parallel layer) ─────────────────────────
        for env_var, cls in [
            ("PERPLEXITY_API_KEY", PerplexitySearchProvider),
            ("EXA_API_KEY",        ExaSearchProvider),
            ("TAVILY_API_KEY",     TavilySearchProvider),
            ("BRAVE_API_KEY",      BraveSearchProvider),
            ("NEWSDATA_API_KEY",   NewsdataSearchProvider),
            ("GNEWS_API_KEY",      GNewsSearchProvider),
        ]:
            key = os.getenv(env_var, "")
            if key:
                self._search_providers.append(cls(key))

        # GDELT is free — always register, no key needed
        self._search_providers.append(GDELTSearchProvider())

        # ── Synthesis providers ───────────────────────────────────────────────
        for env_var, name, cls in [
            ("GEMINI_API_KEY",     "gemini",     GeminiSynthesisProvider),
            ("MISTRAL_API_KEY",    "mistral",    MistralSynthesisProvider),
            ("COHERE_API_KEY",     "cohere",     CohereSynthesisProvider),
            ("LLM7_API_KEY",       "llm7",       LLM7SynthesisProvider),
            ("GROQ_API_KEY",       "groq",       GroqSynthesisProvider),
            ("CEREBRAS_API_KEY",   "cerebras",   CerebrasSynthesisProvider),
            ("OPENROUTER_API_KEY", "openrouter", OpenRouterSynthesisProvider),
        ]:
            key = os.getenv(env_var, "")
            if key:
                self._synthesis_providers[name] = cls(key)

        log.info(
            "provider_router_init "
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

    async def synthesise_caucus(self, content: str, region: str, topic: str) -> dict:
        """
        Data Caucus: fire ALL available synthesis providers in parallel.
        Returns {"summaries": {name: text}, "providers_used": [...], "count": n}.
        Each provider gives its independent perspective — no consensus filtering here.
        Use rag_caucus() for RAG consensus voting.
        """
        if not self._synthesis_providers:
            return {"summaries": {}, "providers_used": [], "count": 0}

        tasks = {
            name: asyncio.wait_for(
                provider.synthesise(content, region, topic),
                timeout=25.0,
            )
            for name, provider in self._synthesis_providers.items()
        }
        results = await asyncio.gather(*tasks.values(), return_exceptions=True)
        summaries: dict[str, str] = {}
        for name, result in zip(tasks.keys(), results):
            if isinstance(result, Exception):
                log.warning(f"caucus_synthesis_failed provider={name}: {result}")
                continue
            if result:
                summaries[name] = result

        return {
            "summaries":      summaries,
            "providers_used": list(summaries.keys()),
            "count":          len(summaries),
        }

    async def rag_caucus(self, content: str, country: str) -> dict:
        """
        Data Caucus RAG Rating: each synthesis provider independently rates
        the content RED/AMBER/GREEN. Majority vote produces the final rating.

        Returns:
            {
                "rating": "RED" | "AMBER" | "GREEN",
                "confidence": 0.0-1.0,
                "votes": {"RED": n, "AMBER": n, "GREEN": n},
                "providers": {name: "RED"|"AMBER"|"GREEN"},
                "flag_for_review": bool  (True if no majority)
            }
        """
        if not self._synthesis_providers:
            return {"rating": "AMBER", "confidence": 0.0, "votes": {}, "providers": {}, "flag_for_review": True}

        prompt = RAG_PROMPT.format(content=content[:1200])

        async def _rate(name: str, provider: BaseSynthesisProvider) -> tuple[str, str]:
            try:
                result = await asyncio.wait_for(
                    provider.synthesise(prompt, country, "rag_rating"),
                    timeout=20.0,
                )
                word = result.strip().upper().split()[0] if result.strip() else ""
                if word in ("RED", "AMBER", "GREEN"):
                    return name, word
            except Exception as exc:
                log.warning(f"rag_caucus_failed provider={name}: {exc}")
            return name, ""

        tasks = [_rate(n, p) for n, p in self._synthesis_providers.items()]
        raw = await asyncio.gather(*tasks)

        votes: dict[str, int] = {"RED": 0, "AMBER": 0, "GREEN": 0}
        provider_votes: dict[str, str] = {}
        for name, vote in raw:
            if vote:
                votes[vote] += 1
                provider_votes[name] = vote

        if not provider_votes:
            return {"rating": "AMBER", "confidence": 0.0, "votes": votes, "providers": {}, "flag_for_review": True}

        total = sum(votes.values())
        winner = max(votes, key=lambda k: votes[k])
        confidence = votes[winner] / total if total else 0.0
        flag = confidence < 0.6  # flag if less than 60% agreement

        log.info(f"rag_caucus country={country} winner={winner} confidence={confidence:.2f} votes={votes}")
        return {
            "rating":          winner,
            "confidence":      round(confidence, 2),
            "votes":           votes,
            "providers":       provider_votes,
            "flag_for_review": flag,
        }

    # ── Introspection ─────────────────────────────────────────────────────────

    def status(self) -> dict:
        """Return which providers are active."""
        return {
            "multi_provider_enabled": True,
            "search":    [p.name for p in self._search_providers],
            "synthesis": list(self._synthesis_providers.keys()),
            "region_synthesis_map": REGION_SYNTHESIS_MAP,
            "data_caucus_enabled":  len(self._synthesis_providers) >= 2,
            "rag_caucus_providers": list(self._synthesis_providers.keys()),
        }


# ── Module-level singleton — initialised once on import ──────────────────────
router = ProviderRouter()
