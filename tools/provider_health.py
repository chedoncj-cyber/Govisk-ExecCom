"""
Data Caucus Provider Health Monitor.

Every API failure is classified, persisted, and acted on. The chain never blindly
retries a deprecated endpoint or an exhausted quota — it learns once and remembers
across restarts.

Failure taxonomy and skip windows:
  DEPRECATED      → permanent (endpoint moved/retired — needs code fix)
  AUTH_INVALID    → permanent (key invalid/expired — needs rotation)
  QUOTA_EXHAUSTED → 24h skip, then auto-retry
  RATE_LIMITED    → 1h skip, then auto-retry
  UNREACHABLE     → 15min skip, then auto-retry
  UNKNOWN         → 5min skip, then auto-retry
  OK              → healthy, always attempted
"""

from __future__ import annotations

import json
import os
import re
import smtplib
import sys
import threading
from datetime import datetime, timedelta, timezone
from email.mime.text import MIMEText
from pathlib import Path
from typing import Literal

HEALTH_FILE = Path(__file__).parent.parent / ".tmp" / "provider_health.json"
HEALTH_FILE.parent.mkdir(exist_ok=True)

FailureClass = Literal[
    "OK",
    "DEPRECATED",
    "QUOTA_EXHAUSTED",
    "RATE_LIMITED",
    "AUTH_INVALID",
    "UNREACHABLE",
    "UNKNOWN",
]

# Skip window per failure class — None means permanent (manual fix required)
SKIP_WINDOWS: dict[str, timedelta | None] = {
    "DEPRECATED":      None,
    "AUTH_INVALID":    None,
    "QUOTA_EXHAUSTED": timedelta(hours=24),
    "RATE_LIMITED":    timedelta(hours=1),
    "UNREACHABLE":     timedelta(minutes=15),
    "UNKNOWN":         timedelta(minutes=5),
    "OK":              None,
}

# Human-readable next-action hints per failure class
ACTION_HINTS: dict[str, str] = {
    "DEPRECATED":      "API endpoint or model deprecated — update the _call_X() function and migrate to the new endpoint.",
    "AUTH_INVALID":    "API key invalid or expired — rotate the key in .env and Render dashboard.",
    "QUOTA_EXHAUSTED": "Free tier quota exhausted — wait for monthly reset or upgrade. Auto-retried in 24h.",
    "RATE_LIMITED":    "Too many requests — slow down. Auto-retried in 1h.",
    "UNREACHABLE":     "Provider endpoint unreachable — check provider status page. Auto-retried in 15min.",
    "UNKNOWN":         "Unknown failure — auto-retried in 5min.",
}

# Error message signatures → failure class (checked in order, first match wins)
_SIGNATURES: list[tuple[FailureClass, list[str]]] = [
    ("DEPRECATED", [
        "deprecated", "use /v1/responses", "migrate", "no longer supported",
        "has been retired", "agent api", "sonar is now", "this endpoint",
        "not available anymore", "has been removed",
    ]),
    ("QUOTA_EXHAUSTED", [
        "quota", "usage limit", "exceeded your", "insufficient_quota",
        "out of credits", "trial ended", "upgrade your plan", "monthly limit",
        "credit balance", "billing",
    ]),
    ("RATE_LIMITED", [
        "rate limit", "too many requests", "slow down", "retry after",
        "throttl", "requests per minute", "requests per second",
    ]),
    ("AUTH_INVALID", [
        "invalid api key", "api key not found", "invalid_api_key",
        "authentication failed", "no auth", "api key is incorrect",
        "invalid key", "unauthorized", "forbidden",
    ]),
    ("UNREACHABLE", [
        "connection refused", "connection reset", "timed out", "timeout",
        "name resolution", "ssl", "certificate", "unreachable",
        "network", "no route",
    ]),
]

# HTTP status → failure class
_HTTP_CLASS: dict[int, FailureClass] = {
    401: "AUTH_INVALID",
    402: "QUOTA_EXHAUSTED",
    403: "DEPRECATED",   # usually means endpoint restructured / API moved
    404: "DEPRECATED",   # endpoint not found = likely retired
    429: "RATE_LIMITED",
    432: "QUOTA_EXHAUSTED",  # Tavily monthly quota
}

# Module-level flag so health summary only prints once per process
_health_summary_printed = False

# Rolling window size for latency samples
_MAX_LATENCY_SAMPLES = 20

# Portal URL used in alert messages
_PORTAL_URL = os.getenv("PORTAL_URL", "https://govisk-execcom-portal.onrender.com")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load() -> dict:
    if HEALTH_FILE.exists():
        try:
            return json.loads(HEALTH_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _save(state: dict) -> None:
    HEALTH_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _extract_http_status(exc: Exception) -> int | None:
    """Try to pull an HTTP status code out of various exception types."""
    # httpx.HTTPStatusError
    if hasattr(exc, "response") and hasattr(exc.response, "status_code"):
        return int(exc.response.status_code)
    # openai SDK errors (RateLimitError, AuthenticationError, etc.)
    if hasattr(exc, "status_code") and exc.status_code:
        return int(exc.status_code)
    # String parsing fallback — works for wrapped RuntimeError("HTTP 432 ...")
    m = re.search(r"(?:HTTP\s*|status\s*|error\s*['\"]?)(\d{3})", str(exc))
    if m:
        return int(m.group(1))
    return None


def classify_error(exc: Exception) -> FailureClass:
    """
    Classify an exception into a failure class using HTTP status and message signatures.
    HTTP status takes priority; message signature is used as a tiebreaker.
    """
    http_status = _extract_http_status(exc)
    msg = str(exc).lower()

    if http_status and http_status in _HTTP_CLASS:
        base = _HTTP_CLASS[http_status]
        # Tiebreaker: 403 could be auth OR deprecation — check the message
        if http_status == 403:
            for cls, sigs in _SIGNATURES:
                if any(sig in msg for sig in sigs):
                    return cls
        return base

    # No HTTP status — classify from message
    for cls, sigs in _SIGNATURES:
        if any(sig in msg for sig in sigs):
            return cls
    return "UNKNOWN"


def record_failure(provider: str, error_class: FailureClass, detail: str = "") -> None:
    """Persist a provider failure. DEPRECATED/AUTH_INVALID are permanent; others have windows."""
    state = _load()
    entry = state.get(provider, {})
    is_first_occurrence = not entry.get("first_failed")
    entry.update({
        "status":        error_class,
        "last_failure":  _now(),
        "failure_count": entry.get("failure_count", 0) + 1,
        "last_error":    detail[:400],
        "first_failed":  entry.get("first_failed") or _now(),
        "action":        ACTION_HINTS.get(error_class, ""),
    })
    state[provider] = entry
    _save(state)

    # Log severity based on class
    if error_class in ("DEPRECATED", "AUTH_INVALID"):
        print(
            f"\n[DataCaucus] *** CRITICAL: {provider} — {error_class} ***\n"
            f"  Error   : {detail[:200]}\n"
            f"  Action  : {ACTION_HINTS[error_class]}\n"
            f"  State   : written to {HEALTH_FILE}\n",
            file=sys.stderr,
        )
        # Alert once on first detection — not on every repeated call
        if is_first_occurrence:
            _send_alert(provider, error_class, detail)
    else:
        print(f"[DataCaucus] {provider} → {error_class} ({detail[:100]})", file=sys.stderr)


def record_success(provider: str) -> None:
    """Record a successful call. Resets transient failures; preserves DEPRECATED/AUTH_INVALID."""
    state = _load()
    entry = state.get(provider, {})
    current = entry.get("status", "OK")
    if current not in ("DEPRECATED", "AUTH_INVALID"):
        entry["status"] = "OK"
        entry["last_success"] = _now()
        entry.pop("consecutive_failures", None)
    state[provider] = entry
    _save(state)


def is_healthy(provider: str) -> bool:
    """Return True if the provider should be attempted right now."""
    state = _load()
    entry = state.get(provider, {})
    status = entry.get("status", "OK")

    if status == "OK":
        return True

    window = SKIP_WINDOWS.get(status)
    if window is None:
        # Permanent failure
        return False

    last_failure = entry.get("last_failure")
    if not last_failure:
        return True
    try:
        failed_at = datetime.fromisoformat(last_failure)
        return datetime.now(timezone.utc) > failed_at + window
    except Exception:
        return True


def get_healthy_providers(provider_names: list[str]) -> list[str]:
    """Filter provider list to only healthy ones, preserving priority order."""
    return [p for p in provider_names if is_healthy(p)]


def get_health_report() -> dict:
    """Return full health state dict — used by the /api/providers/health endpoint."""
    state = _load()
    report = {}
    now = datetime.now(timezone.utc)
    for provider, entry in state.items():
        status = entry.get("status", "OK")
        window = SKIP_WINDOWS.get(status)
        if window is not None and status not in ("OK",):
            last_failure = entry.get("last_failure", "")
            try:
                failed_at = datetime.fromisoformat(last_failure)
                retry_at = (failed_at + window).isoformat()
                seconds_until = max(0, int((failed_at + window - now).total_seconds()))
            except Exception:
                retry_at = "unknown"
                seconds_until = None
        elif window is None and status not in ("OK",):
            retry_at = "never — manual code fix required"
            seconds_until = None
        else:
            retry_at = None
            seconds_until = None

        report[provider] = {
            "status":           status,
            "healthy":          is_healthy(provider),
            "failure_count":    entry.get("failure_count", 0),
            "last_error":       entry.get("last_error", ""),
            "first_failed":     entry.get("first_failed", ""),
            "last_success":     entry.get("last_success", ""),
            "retry_at":         retry_at,
            "retry_in_seconds": seconds_until,
            "action":           entry.get("action", ""),
            "latency":          get_latency_stats(provider),
        }
    return report


def print_health_summary() -> None:
    """
    Print a startup banner listing any known-broken providers.
    Called once per process at module import time in ai_connector.
    """
    global _health_summary_printed
    if _health_summary_printed:
        return
    _health_summary_printed = True

    state = _load()
    if not state:
        return
    broken = [(p, e) for p, e in state.items() if e.get("status", "OK") != "OK"]
    if not broken:
        return

    print(f"\n[DataCaucus] ⚠  {len(broken)} provider(s) degraded:", file=sys.stderr)
    for provider, entry in sorted(broken, key=lambda x: x[1].get("status", "")):
        status  = entry.get("status", "UNKNOWN")
        err     = entry.get("last_error", "")[:120]
        since   = (entry.get("first_failed") or "")[:10]
        window  = SKIP_WINDOWS.get(status)
        timing  = f"auto-retry after {window}" if window else "permanent — needs fix"
        print(f"  {provider:22s} [{status:16s}] since {since} | {timing}", file=sys.stderr)
        if err:
            print(f"  {'':22s} {err}", file=sys.stderr)
        action = ACTION_HINTS.get(status, "")
        if action:
            print(f"  {'':22s} → {action}", file=sys.stderr)
    print(file=sys.stderr)


# ── Latency tracking ──────────────────────────────────────────────────────────

def record_latency(provider: str, latency_ms: float) -> None:
    """Append a latency sample. Keeps rolling window of last 20 successful calls."""
    state = _load()
    entry = state.get(provider, {})
    samples: list[float] = entry.get("latency_samples", [])
    samples.append(round(latency_ms, 1))
    if len(samples) > _MAX_LATENCY_SAMPLES:
        samples = samples[-_MAX_LATENCY_SAMPLES:]
    entry["latency_samples"] = samples
    state[provider] = entry
    _save(state)


def get_latency_stats(provider: str) -> dict:
    """Return avg/min/max/p95 latency stats for a provider. All values in ms."""
    state = _load()
    samples: list[float] = state.get(provider, {}).get("latency_samples", [])
    if not samples:
        return {"avg_ms": None, "min_ms": None, "max_ms": None, "p95_ms": None, "sample_count": 0}
    s = sorted(samples)
    n = len(s)
    p95_idx = max(0, int(n * 0.95) - 1)
    return {
        "avg_ms":      round(sum(samples) / n, 1),
        "min_ms":      s[0],
        "max_ms":      s[-1],
        "p95_ms":      s[p95_idx],
        "sample_count": n,
    }


def sort_by_latency(provider_names: list[str]) -> list[str]:
    """
    Sort a list of providers by average latency (fastest first).
    Providers with no latency data sort to the end — untested, not known slow.
    Use this for latency-sensitive parallel calls; use priority order for quality-first sequential.
    """
    def _key(name: str) -> float:
        avg = get_latency_stats(name).get("avg_ms")
        return avg if avg is not None else float("inf")
    return sorted(provider_names, key=_key)


# ── Alert notifications ───────────────────────────────────────────────────────

def _alert_worker(provider: str, error_class: str, detail: str) -> None:
    """Background thread: fire webhook and/or email for a critical failure."""
    subject = f"[GovRisk DataCaucus] {provider} — {error_class}"
    body = (
        f"Provider  : {provider}\n"
        f"Status    : {error_class}\n"
        f"Error     : {detail[:300]}\n"
        f"Action    : {ACTION_HINTS.get(error_class, 'investigate')}\n"
        f"Time (UTC): {_now()}\n\n"
        f"Dashboard : {_PORTAL_URL}/portal/provider_health.html\n"
        f"Reset API : POST {_PORTAL_URL}/api/providers/reset/{provider}\n"
    )

    # Webhook — Slack / Discord / Teams / generic HTTP POST
    webhook_url = os.getenv("ALERT_WEBHOOK_URL", "")
    if webhook_url:
        try:
            import httpx
            # Payload satisfies Slack, Discord, and generic webhook formats simultaneously
            httpx.post(
                webhook_url,
                json={
                    "text": f"*{subject}*\n```{body}```",
                    "content": f"**{subject}**\n```{body}```",
                    "embeds": [{
                        "title": subject,
                        "description": f"```{body}```",
                        "color": 0xFF0000 if error_class in ("DEPRECATED", "AUTH_INVALID") else 0xFFA500,
                    }],
                },
                timeout=10,
            )
        except Exception as e:
            print(f"[DataCaucus] Alert webhook failed: {e}", file=sys.stderr)

    # Email via SMTP (Gmail app-password, SendGrid SMTP, or any SMTP relay)
    alert_email = os.getenv("ALERT_EMAIL_TO", "")
    smtp_user   = os.getenv("SMTP_USER", "")
    smtp_pass   = os.getenv("SMTP_PASS", "")
    if alert_email and smtp_user and smtp_pass:
        try:
            smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
            smtp_port = int(os.getenv("SMTP_PORT", "587"))
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"]    = smtp_user
            msg["To"]      = alert_email
            with smtplib.SMTP(smtp_host, smtp_port) as smtp:
                smtp.starttls()
                smtp.login(smtp_user, smtp_pass)
                smtp.send_message(msg)
        except Exception as e:
            print(f"[DataCaucus] Alert email failed: {e}", file=sys.stderr)


def _send_alert(provider: str, error_class: str, detail: str) -> None:
    """Fire alert in a background daemon thread — never blocks the provider chain."""
    threading.Thread(
        target=_alert_worker,
        args=(provider, error_class, detail),
        daemon=True,
    ).start()


def reset_provider(provider: str) -> str:
    """
    Manually re-enable a provider after deploying a code fix or rotating a key.
    Call from CLI: python -c "from provider_health import reset_provider; reset_provider('Perplexity')"
    """
    state = _load()
    if provider in state:
        old_status = state[provider].get("status", "OK")
        state[provider]["status"] = "OK"
        state[provider].pop("last_error", None)
        state[provider].pop("first_failed", None)
        state[provider]["failure_count"] = 0
        state[provider]["manually_reset"] = _now()
        _save(state)
        msg = f"[DataCaucus] {provider} reset from {old_status} → OK"
    else:
        msg = f"[DataCaucus] {provider} not found in health state (already clean)"
    print(msg)
    return msg
