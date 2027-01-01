"""
GovRisk ExecCom — Multi-Provider AI Connector
Implements a fallback chain across free-tier LLM providers so regulatory
intelligence scanning works even without paid API keys.

Priority order (fastest / best quality first):
  1. Perplexity  — live web search, best for regulatory intelligence
  2. Exa         — neural web search, retrieves full page text
  3. Tavily      — live web search (1,000/month free)
  4. Anthropic   — Claude Haiku 4.5 (best quality, UK-safe)
  5. xAI         — Grok-2 (strong reasoning, 25 RPM free)
  6. SambaNova   — Llama 3 405B + DeepSeek R1 (highest-param open model)
  7. Together    — Llama 3 70B (high RPD free tier)
  8. Fireworks   — fast inference, Llama/Mixtral
  9. Cerebras    — fastest inference, 14,400 RPD free
 10. Groq        — 1,000 RPD free, great quality
 11. Mistral     — EU-hosted (France), 1B tok/month free
 12. LLM7.io     — UK-hosted, ideal for FCA/UK compliance work
 13. GitHub      — GPT-4o, 50-150 RPD via GitHub PAT
 14. OpenRouter  — free model router (29+ models, 20 RPM / 50 RPD)
 15. Cohere      — Command-A, 1K req/month free
 16. DeepInfra   — cheapest open-source inference, OpenAI-compatible
 17. Gemini      — 1,500 RPD flash (not available in UK/EU free tier)

Non-Chinese only: Qwen (CN), Yi (CN), MiniMax (CN), Kimi (CN) excluded from all
default order presets — UK GDPR Art.44 international transfer restriction applies
(no adequacy decision for China). DeepSeek removed entirely.
"""

import os
import re
import time
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional

# Pre-import httpx at module level so threads never hit a partially-initialised
# module (Python 3.14 import-system race when multiple threads call httpx simultaneously)
import httpx  # noqa: F401

from openai import OpenAI, RateLimitError, AuthenticationError
from dotenv import load_dotenv

# Explicit path so load_dotenv works regardless of CWD (subprocess safety)
load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

# Health monitor — import early so the startup banner fires before first call
from provider_health import (  # noqa: E402
    classify_error as _classify_error,
    get_healthy_providers as _get_healthy_providers,
    print_health_summary as _print_health_summary,
    record_failure as _record_failure,
    record_latency as _record_latency,
    record_success as _record_success,
    sort_by_latency as _sort_by_latency,
)
_print_health_summary()  # show degraded providers once at startup


@dataclass
class Provider:
    name: str
    env_var: str
    base_url: str
    model: str
    region: str = "US"
    supports_web_search: bool = False
    rpm: int = 0
    rpd: int = 0
    notes: str = ""
    model_fallbacks: list[str] = field(default_factory=list)
    # model_fallbacks: tried in order if primary model returns DEPRECATED/QUOTA_EXHAUSTED.
    # Allows the chain to stay on the same provider (same latency profile, same auth)
    # before falling through to the next provider entirely.


PROVIDERS: list[Provider] = [
    Provider(
        name="Perplexity",
        env_var="PERPLEXITY_API_KEY",
        base_url="https://api.perplexity.ai",
        model="sonar-pro",
        region="US",
        supports_web_search=True,
        rpm=20,
        notes="Live web search via Agent API — requires paid credits at console.perplexity.ai",
        model_fallbacks=["sonar-reasoning", "sonar"],
    ),
    Provider(
        name="Tavily",
        env_var="TAVILY_API_KEY",
        base_url="https://api.tavily.com",
        model="tavily-search",
        region="US",
        supports_web_search=True,
        rpm=60,
        rpd=1000,
        notes="Live web search — 1,000 searches/month free at tavily.com",
    ),
    Provider(
        name="OpenRouter",
        env_var="OPENROUTER_API_KEY",
        base_url="https://openrouter.ai/api/v1",
        model="meta-llama/llama-3.3-70b-instruct:free",
        region="US",
        rpm=20,
        rpd=50,
        notes="Free Llama 3.3 70B — zero-cost tier at openrouter.ai",
    ),
    Provider(
        name="Cerebras",
        env_var="CEREBRAS_API_KEY",
        base_url="https://api.cerebras.ai/v1",
        model="qwen-3.8-27b",
        region="US",
        rpm=30,
        rpd=14400,
        notes="Highest free RPD — Qwen 3.8 27B on purpose-built inference chips",
    ),
    Provider(
        name="Groq",
        env_var="GROQ_API_KEY",
        base_url="https://api.groq.com/openai/v1",
        model="llama-3.3-70b-versatile",
        region="US",
        rpm=30,
        rpd=1000,
        notes="Fast inference — Llama 3.3 70B",
        model_fallbacks=["llama3-70b-8192", "mixtral-8x7b-32768", "gemma2-9b-it"],
    ),
    Provider(
        name="Mistral",
        env_var="MISTRAL_API_KEY",
        base_url="https://api.mistral.ai/v1",
        model="mistral-small-latest",
        region="EU",
        rpm=60,
        notes="EU-hosted (France) — 1B tokens/month free",
        model_fallbacks=["mistral-medium", "open-mistral-7b"],
    ),
    Provider(
        name="LLM7",
        env_var="LLM7_API_KEY",
        base_url="https://api.llm7.io/v1",
        model="Qwen3.8-Flash",
        region="UK",
        rpm=30,
        notes="UK-hosted — Qwen 3.8 Flash (93-model proxy)",
    ),
    Provider(
        name="GitHub",
        env_var="GITHUB_TOKEN",
        base_url="https://models.inference.ai.azure.com",
        model="gpt-4o",
        region="US",
        rpm=15,
        rpd=150,
        notes="GitHub Models via PAT — no extra signup required",
    ),
    Provider(
        name="Cohere",
        env_var="COHERE_API_KEY",
        base_url="https://api.cohere.com/compatibility/v1",
        model="command-a-03-2025",
        region="US",
        rpm=20,
        notes="1,000 req/month free — Command-A",
        model_fallbacks=["command-r-plus", "command-r"],
    ),
    Provider(
        name="Gemini",
        env_var="GEMINI_API_KEY",
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        model="gemini-1.5-flash",
        region="US",
        rpm=15,
        rpd=1500,
        notes="Not available on UK/EU free tier",
    ),
    Provider(
        name="Anthropic",
        env_var="ANTHROPIC_API_KEY",
        base_url="https://api.anthropic.com/v1/",
        model="claude-haiku-4-5-20251001",
        region="US",
        rpm=50,
        notes="Claude Haiku 4.5 via Anthropic OpenAI-compatible endpoint",
        model_fallbacks=["claude-haiku-4-5", "claude-3-5-haiku-latest", "claude-3-haiku-20240307"],
    ),
    Provider(
        name="Exa",
        env_var="EXA_API_KEY",
        base_url="https://api.exa.ai",
        model="exa-neural",
        region="US",
        supports_web_search=True,
        rpm=100,
        notes="Neural web search — retrieves full page text with semantic relevance scoring",
    ),
    Provider(
        name="xAI",
        env_var="XAI_API_KEY",
        base_url="https://api.x.ai/v1",
        model="grok-2-latest",
        region="US",
        rpm=25,
        notes="Grok-2 — strong reasoning, 25 RPM free; sign up at console.x.ai",
        model_fallbacks=["grok-2", "grok-beta"],
    ),
    Provider(
        name="SambaNova",
        env_var="SAMBANOVA_API_KEY",
        base_url="https://api.sambanova.ai/v1",
        model="Meta-Llama-3.1-405B-Instruct",
        region="US",
        rpm=10,
        rpd=1000,
        notes="Llama 3.1 405B — highest-param open-source model; free at cloud.sambanova.ai",
    ),
    Provider(
        name="Together",
        env_var="TOGETHER_API_KEY",
        base_url="https://api.together.xyz/v1",
        model="meta-llama/Llama-3-70b-chat-hf",
        region="US",
        rpm=60,
        rpd=5000,
        notes="Llama 3 70B — generous free credit tier; sign up at api.together.ai",
    ),
    Provider(
        name="Fireworks",
        env_var="FIREWORKS_API_KEY",
        base_url="https://api.fireworks.ai/inference/v1",
        model="accounts/fireworks/models/llama-v3p1-70b-instruct",
        region="US",
        rpm=600,
        notes="Fast Llama 3.1 70B inference — free credits at fireworks.ai",
    ),
    Provider(
        name="DeepInfra",
        env_var="DEEPINFRA_API_KEY",
        base_url="https://api.deepinfra.com/v1/openai",
        model="meta-llama/Meta-Llama-3.1-70B-Instruct",
        region="US",
        rpm=200,
        notes="Cheapest open-source inference, fully OpenAI-compatible; deepinfra.com",
    ),
    Provider(
        name="ColabGPU",
        env_var="COLAB_GPU_SECRET",          # bearer token set in .env
        base_url="https://localhost/v1",     # overridden at call time from COLAB_GPU_URL
        model="llama-3.1-8b-instruct",
        region="UK",
        rpm=0,
        notes="Local/Colab GPU via Cloudflare tunnel — set COLAB_GPU_URL + COLAB_GPU_SECRET in .env",
    ),
]


# ── Provider order presets ────────────────────────────────────────────────────
# xAI (US), SambaNova (US), Together (US), Fireworks (US), DeepInfra (US) — all permitted.
# LLM7 uses DeepSeek V4 Pro model but is UK-hosted — data stays in UK, permitted.
# ColabGPU: private GPU endpoint — first in all chains when configured.

UK_PREFERRED_ORDER = [
    "ColabGPU",
    "Perplexity", "Exa", "Tavily", "Anthropic", "xAI",
    "Cohere", "SambaNova", "Groq", "Together", "Cerebras",
    "Fireworks", "Gemini", "LLM7", "Mistral", "OpenRouter",
    "GitHub", "DeepInfra",
]

SPEED_ORDER = [
    "ColabGPU",
    "Exa", "Fireworks", "Groq", "Cerebras", "SambaNova",
    "Together", "Cohere", "Anthropic", "Tavily", "xAI",
    "Gemini", "Perplexity", "LLM7", "Mistral", "OpenRouter",
    "GitHub", "DeepInfra",
]

QUALITY_ORDER = [
    "ColabGPU",
    "Perplexity", "Exa", "Tavily", "Anthropic", "xAI",
    "SambaNova", "Together", "Cohere", "Groq", "Fireworks",
    "Cerebras", "Gemini", "LLM7", "Mistral", "OpenRouter",
    "GitHub", "DeepInfra",
]


def get_configured_providers(preferred_order: list[str] | None = None) -> list[Provider]:
    """Return providers for which an API key is set, in preferred order."""
    order = preferred_order or [p.name for p in PROVIDERS]
    provider_map = {p.name: p for p in PROVIDERS}
    result = []
    for name in order:
        p = provider_map.get(name)
        if not p:
            continue
        if p.name == "ColabGPU":
            # Requires both the tunnel URL and the bearer secret
            if os.getenv("COLAB_GPU_URL") and os.getenv("COLAB_GPU_SECRET"):
                result.append(p)
        elif os.getenv(p.env_var):
            result.append(p)
    return result


def get_provider_status() -> dict[str, bool]:
    """Return {provider_name: is_configured} for all providers."""
    return {p.name: bool(os.getenv(p.env_var)) for p in PROVIDERS}


def _make_client(provider: Provider) -> OpenAI:
    if provider.name == "ColabGPU":
        colab_url = os.environ.get("COLAB_GPU_URL", "").strip().rstrip("/")
        colab_secret = os.environ.get("COLAB_GPU_SECRET", "").strip()
        return OpenAI(
            api_key=colab_secret or "colab-local",
            base_url=f"{colab_url}/v1",
            default_headers={"Authorization": f"Bearer {colab_secret}"},
            timeout=90.0,
        )
    kwargs: dict = {
        "api_key": os.environ[provider.env_var],
        "base_url": provider.base_url,
        "timeout": 90.0,  # per-provider hard cap; SDK default was 600s
    }
    if provider.name == "OpenRouter":
        kwargs["default_headers"] = {
            "HTTP-Referer": "https://govisk-execcom-portal.onrender.com",
            "X-Title": "GovRisk ExecCom",
        }
    elif provider.name == "Anthropic":
        kwargs["default_headers"] = {"anthropic-version": "2023-06-01"}
    return OpenAI(**kwargs)


def _call_perplexity(messages: list[dict], system_prompt: str, max_tokens: int) -> dict:
    """
    Call Perplexity Agent API (/v1/responses endpoint).
    Migrated from deprecated /chat/completions — Sonar returns 403 since Dec 2026.
    Correct endpoint is /v1/responses and the web-search model id is
    'perplexity/sonar' (verified against /v1/models). The earlier migration used
    /responses + sonar-pro, which 404'd / "model not supported" and silently
    killed all live web search (daily feeds, cyber reports).
    """
    import httpx

    api_key = os.environ.get("PERPLEXITY_API_KEY", "")
    input_messages = []
    if system_prompt:
        input_messages.append({"role": "system", "content": system_prompt})
    input_messages.extend(messages)

    with httpx.Client(timeout=90.0) as client:
        resp = client.post(
            "https://api.perplexity.ai/v1/responses",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "perplexity/sonar",
                "input": input_messages,
                "max_output_tokens": max_tokens,
            },
        )
        resp.raise_for_status()
        data = resp.json()

    # Parse Agent API response format
    content = ""
    citations: list[str] = []
    for item in data.get("output", []):
        if item.get("type") == "message":
            for c in item.get("content", []):
                if c.get("type") in ("output_text", "text"):
                    content += c.get("text", "")
                for ann in c.get("annotations", []):
                    url = ann.get("url", "")
                    if isinstance(url, str) and url.startswith("http"):
                        citations.append(url)
        elif item.get("type") == "web_search_call":
            for r in item.get("results", []):
                url = r.get("url", "") if isinstance(r, dict) else ""
                if url.startswith("http"):
                    citations.append(url)
    if not citations:
        citations = [c for c in data.get("citations", []) if isinstance(c, str) and c.startswith("http")]

    return {
        "content": content,
        "provider": "Perplexity",
        "model": "perplexity/sonar",
        "citations": list(dict.fromkeys(citations)),
        "error": None,
    }


def _call_tavily(query: str, max_results: int = 5) -> dict:
    """
    Tavily Search — live web search designed for AI agents.
    Free tier: 1,000 searches/month. Sign up at tavily.com.
    """
    import httpx

    api_key = os.environ.get("TAVILY_API_KEY", "")
    with httpx.Client(timeout=60) as client:
        resp = client.post(
            "https://api.tavily.com/search",
            headers={"Content-Type": "application/json"},
            json={
                "api_key": api_key,
                "query": query,
                "search_depth": "advanced",
                "include_answer": True,
                "include_raw_content": False,
                "max_results": max_results,
            },
        )
        try:
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status in (429, 432):
                # 432 = Tavily monthly quota exhausted; treat same as rate limit
                raise RuntimeError(f"Tavily quota exhausted (HTTP {status}) — falling through to next provider")
            raise
        data = resp.json()

    answer = data.get("answer", "")
    results = data.get("results", [])
    summary_parts = [answer] if answer else []
    citations = []
    for r in results:
        citations.append(r.get("url", ""))
        if not answer:
            summary_parts.append(f"- {r.get('title','')}: {r.get('content','')[:200]}")

    return {
        "content": "\n".join(summary_parts),
        "provider": "Tavily",
        "model": "tavily-search",
        "citations": [c for c in citations if c],
        "error": None,
    }


def _call_exa(query: str, num_results: int = 6) -> dict:
    """
    Exa neural search — semantically retrieves the most relevant live web pages
    and returns their full text. No LLM summarisation step: the raw page excerpts
    are returned as-is so the caller (or a downstream LLM provider) can use them.
    API docs: https://docs.exa.ai/reference/search
    """
    import httpx

    api_key = os.environ.get("EXA_API_KEY", "")
    with httpx.Client(timeout=30) as client:
        resp = client.post(
            "https://api.exa.ai/search",
            headers={
                "x-api-key": api_key,
                "Content-Type": "application/json",
            },
            json={
                "query": query,
                "type": "neural",
                "numResults": num_results,
                "contents": {
                    "text": {"maxCharacters": 500},
                },
            },
        )
        resp.raise_for_status()
        data = resp.json()

    results = data.get("results", [])
    summary_parts = []
    citations = []
    for r in results:
        title = r.get("title", "")
        text  = r.get("text", "")[:400]
        url   = r.get("url", "")
        if url:
            citations.append(url)
        if text:
            summary_parts.append(f"[{title}] {text}")

    return {
        "content": "\n\n".join(summary_parts),
        "provider": "Exa",
        "model": "exa-neural",
        "citations": [c for c in citations if c],
        "error": None,
    }


# Refusal / stale-knowledge-cutoff boilerplate. Such an answer reads as fact in a
# report but is not current intelligence — gate it out of the provider chain.
_LOW_QUALITY_RE = re.compile(
    r"as an ai\b|as a language model\b|i cannot provide|i can'?t provide|"
    r"i am unable to|i'?m unable to|i do not have access|i don'?t have access|"
    r"knowledge (?:was|is)(?: last)? updated|knowledge cut-?off|my training data|"
    r"i cannot browse|unable to access (?:real-?time|live|current)|"
    r"no access to (?:real-?time|live|current)",
    re.IGNORECASE,
)


def _low_quality_reason(content: str) -> str:
    """Return a short reason string if content is an unusable LLM answer
    (refusal, stale-cutoff admission, or effectively empty), else ''."""
    c = (content or "").strip()
    if len(c) < 40:
        return "empty_or_too_short"
    m = _LOW_QUALITY_RE.search(c)
    if m:
        return f"refusal_or_stale:{m.group(0)[:40]}"
    return ""


def chat_regulatory(
    messages: list[dict],
    system_prompt: str = "",
    max_tokens: int = 700,
    prefer_web_search: bool = False,
    uk_preferred: bool = True,
    provider_hint: str | None = None,
) -> dict:
    """
    Send a regulatory chat query with automatic provider fallback.

    Returns:
        {
          "content": str,
          "provider": str,
          "model": str,
          "citations": list[str],   # Perplexity returns live web citations
          "error": str | None,
        }
    """
    order = UK_PREFERRED_ORDER if uk_preferred else [p.name for p in PROVIDERS]

    if prefer_web_search:
        # Tavily + Perplexity first — both do live web search
        order = ["Perplexity", "Tavily"] + [n for n in order if n not in ("Perplexity", "Tavily")]

    # provider_hint moves a specific provider to the front of the chain
    if provider_hint:
        order = [provider_hint] + [n for n in order if n != provider_hint]

    configured = get_configured_providers(order)

    if not configured:
        return {
            "content": (
                "No AI provider configured. Add at least one API key to .env:\n"
                "PERPLEXITY_API_KEY, TAVILY_API_KEY, ANTHROPIC_API_KEY, XAI_API_KEY, "
                "SAMBANOVA_API_KEY, TOGETHER_API_KEY, FIREWORKS_API_KEY, GROQ_API_KEY, "
                "CEREBRAS_API_KEY, COHERE_API_KEY, GEMINI_API_KEY, LLM7_API_KEY, "
                "MISTRAL_API_KEY, OPENROUTER_API_KEY, GITHUB_TOKEN, DEEPINFRA_API_KEY, EXA_API_KEY"
            ),
            "provider": None,
            "model": None,
            "citations": [],
            "error": "no_provider",
        }

    # Filter out providers known to be broken (deprecated, quota exhausted, etc.)
    healthy_names = set(_get_healthy_providers([p.name for p in configured]))
    configured = [p for p in configured if p.name in healthy_names]
    if not configured:
        return {
            "content": "All configured providers are currently unavailable (see DataCaucus health log).",
            "provider": None,
            "model": None,
            "citations": [],
            "error": "all_degraded",
        }

    full_messages = messages
    if system_prompt:
        full_messages = [{"role": "system", "content": system_prompt}] + messages

    # Best low-quality answer seen, kept only as a last resort if every provider
    # returns refusal/stale content (better than the generic all_failed message).
    _fallback_lowq: dict | None = None

    for provider in configured:
        # Build model trial list: primary model first, then fallbacks
        models_to_try = [provider.model] + (provider.model_fallbacks or [])

        for model_attempt in models_to_try:
            try:
                t0 = time.monotonic()

                # Web-search providers use dedicated handlers (model arg not applicable)
                if provider.name == "Perplexity":
                    result = _call_perplexity(messages, system_prompt, max_tokens)
                elif provider.name == "Exa":
                    query = messages[-1].get("content", "") if messages else ""
                    result = _call_exa(query)
                elif provider.name == "Tavily":
                    query = messages[-1].get("content", "") if messages else ""
                    result = _call_tavily(query)
                else:
                    client = _make_client(provider)
                    response = client.chat.completions.create(
                        model=model_attempt,
                        messages=full_messages,
                        max_tokens=max_tokens,
                    )
                    content = response.choices[0].message.content or ""
                    citations = list(getattr(response, "citations", []) or [])
                    result = {
                        "content":  content,
                        "provider": provider.name,
                        "model":    model_attempt,
                        "citations": citations,
                        "error":    None,
                    }

                # Quality gate: an LLM refusal or stale-knowledge-cutoff answer is
                # worse than useless in a compliance report — it reads as fact but
                # isn't current. Treat it as a soft failure and fall through to the
                # next provider instead of returning it.
                _bad = _low_quality_reason(result.get("content", ""))
                if _bad:
                    _record_failure(provider.name, "LOW_QUALITY", _bad)
                    if _fallback_lowq is None:
                        _fallback_lowq = result
                    break  # move to the next provider (same provider won't improve)

                latency_ms = (time.monotonic() - t0) * 1000
                _record_success(provider.name)
                _record_latency(provider.name, latency_ms)
                return result

            except (RateLimitError, AuthenticationError) as e:
                error_class = _classify_error(e)
                _record_failure(provider.name, error_class, str(e))
                # Auth/rate errors affect the whole provider — skip remaining models
                break

            except Exception as e:
                error_class = _classify_error(e)
                if error_class in ("DEPRECATED", "QUOTA_EXHAUSTED") and model_attempt != models_to_try[-1]:
                    # Model-level failure — try next model in fallback list
                    print(
                        f"[ai_connector] {provider.name}/{model_attempt} → {error_class}, "
                        f"trying fallback model...",
                    )
                    continue
                # Last model failed or non-model error — record and move to next provider
                _record_failure(provider.name, error_class, str(e))
                break

    # Every provider failed or only returned low-quality content. Prefer returning
    # the best low-quality answer we saw (flagged) over a generic error string.
    if _fallback_lowq is not None:
        _fallback_lowq["error"] = "low_quality_only"
        return _fallback_lowq
    return {
        "content": "All configured AI providers failed or are rate-limited. Try again later.",
        "provider": None,
        "model": None,
        "citations": [],
        "error": "all_failed",
    }


def chat_regulatory_parallel(
    messages: list[dict],
    system_prompt: str = "",
    max_tokens: int = 700,
    max_concurrent: int = 3,
) -> dict:
    """
    Fire up to max_concurrent providers simultaneously and return the first successful
    response. Significantly faster than sequential fallback when multiple providers are
    configured — if one provider is slow or rate-limited the others race ahead.

    Falls back to sequential chat_regulatory() if only 0-1 providers are configured
    or if thread execution fails.
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed

    configured = get_configured_providers(QUALITY_ORDER)[:max_concurrent]
    if len(configured) <= 1:
        return chat_regulatory(messages, system_prompt, max_tokens)

    def _call_one(provider: Provider) -> dict:
        return chat_regulatory(messages, system_prompt, max_tokens, provider_hint=provider.name)

    try:
        with ThreadPoolExecutor(max_workers=max_concurrent) as executor:
            futures = {executor.submit(_call_one, p): p for p in configured}
            for future in as_completed(futures):
                try:
                    result = future.result()
                    if result.get("content") and not result.get("error"):
                        for f in futures:
                            f.cancel()
                        return result
                except Exception:
                    continue
    except Exception as e:
        print(f"[ai_connector] parallel execution error: {e} — falling back to sequential")

    return chat_regulatory(messages, system_prompt, max_tokens)


def scan_topic_with_fallback(
    topic: str,
    report_type: str = "",
    provider_hint: str | None = None,
    region: str = "UK",
) -> dict:
    """
    Scan a regulatory topic using best available provider.
    region: "UK" | "Americas" | "Asia" — selects the appropriate system prompt.
    provider_hint: preferred provider name to try first.
    """
    if region == "Americas":
        system_prompt = (
            "You are a financial regulatory intelligence analyst specialising in US, Canadian, "
            "and Latin American financial regulation including SEC, FINRA, CFTC, OCC, "
            "Federal Reserve, FDIC, OSFI (Canada), CVM (Brazil), CNBV (Mexico), "
            "CMF (Chile), SFC (Colombia), BCRA (Argentina), AML/BSA compliance, "
            "FATF and GAFILAT standards, and cross-border financial regulations. "
            "Provide concise, factual regulatory guidance. "
            "Focus on compliance requirements, enforcement priorities, and regulatory frameworks. "
            "Format: 2-4 bullet points of key findings, then list sources."
        )
        uk_pref = False
    elif region == "Asia":
        system_prompt = (
            "You are a financial regulatory intelligence analyst specialising in Asia-Pacific "
            "financial regulation including MAS (Singapore), HKMA/SFC (Hong Kong), "
            "FSA (Japan), NFRA/CSRC/PBOC (China), SEBI/RBI (India), ASIC/APRA (Australia), "
            "and the Asia/Pacific Group on Money Laundering (APG). "
            "Provide concise, factual regulatory guidance. "
            "Focus on compliance requirements, enforcement priorities, and regulatory frameworks. "
            "Format: 2-4 bullet points of key findings, then list sources."
        )
        uk_pref = False
    elif region == "Africa":
        system_prompt = (
            "You are a financial regulatory intelligence analyst specialising in African "
            "financial regulation including South Africa's Twin Peaks model (PA/SARB + FSCA), "
            "Nigeria's Central Bank (CBN), Kenya's CBK and CMA, "
            "and the regional FATF-style bodies: GIABA (West Africa), ESAAMLG (East/Southern Africa), "
            "and GABAC (Central Africa). "
            "Provide concise, factual regulatory guidance. "
            "Focus on compliance requirements, supervisory priorities, and enforcement actions. "
            "Format: 2-4 bullet points of key findings, then list sources."
        )
        uk_pref = False
    else:
        system_prompt = (
            "You are a UK financial regulatory intelligence analyst specialising in FCA rules, "
            "CASS (Client Assets Sourcebook), SM&CR, and operational resilience. "
            "Provide concise, factual updates about regulatory developments. "
            "Focus on the most recent and material changes. "
            "Cite sources with URLs where available. "
            "Format: 2-4 bullet points of key findings, then list sources."
        )
        uk_pref = True

    year = date.today().year
    query = topic.format(year=year) if "{year}" in topic else topic

    result = chat_regulatory(
        messages=[{"role": "user", "content": query}],
        system_prompt=system_prompt,
        max_tokens=600,
        prefer_web_search=True,
        uk_preferred=uk_pref,
        provider_hint=provider_hint,
    )

    return {
        "topic": query,
        "summary": result["content"],
        "citations": result["citations"],
        "provider": result["provider"],
        "model": result["model"],
        "scanned_date": date.today().isoformat(),
        "error": result["error"],
    }


def get_status_for_api() -> dict:
    """Return provider status dict for the /api/status endpoint."""
    status = get_provider_status()
    configured = get_configured_providers()
    return {
        "providers": status,
        "any_ai_configured": any(status.values()),
        "total_configured": sum(1 for v in status.values() if v),
        "web_search_available": bool(
            os.getenv("PERPLEXITY_API_KEY") or os.getenv("EXA_API_KEY") or os.getenv("TAVILY_API_KEY")
        ),
        "uk_hosted_available": bool(os.getenv("LLM7_API_KEY")),
        "parallel_seeding_available": sum(1 for v in status.values() if v) >= 2,
        "fallback_chain": [p.name for p in configured],
        "new_providers": ["xAI", "SambaNova", "Together", "Fireworks", "DeepInfra"],
    }
