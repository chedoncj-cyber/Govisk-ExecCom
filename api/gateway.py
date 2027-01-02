"""
GovRisk ExecCom — FastAPI Gateway
Serves the portal and handles report generation with live SSE progress.
Run: uvicorn api.gateway:app --reload --port 8080
"""

import asyncio
import json
import os
import re
import secrets
import subprocess
import sys
import time
from collections import defaultdict
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import AsyncGenerator

import httpx
from fastapi import BackgroundTasks, Body, Cookie, Depends, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware
from dotenv import load_dotenv

# ── Multi-provider routing layer (backward-compatible) ───────────────────────
try:
    import sys as _sys_tmp
    import os as _os_tmp
    _sys_tmp.path.insert(0, str(__import__("pathlib").Path(__file__).parent.parent / "tools"))
    from provider_router import router as _provider_router
    _MULTI_PROVIDER = True
except ImportError:
    _provider_router = None  # type: ignore[assignment]
    _MULTI_PROVIDER = False

# ── Optional security dependencies (backward-compatible) ─────────────────────
try:
    import bcrypt as _bcrypt
    _BCRYPT_AVAILABLE = True
except ImportError:
    _BCRYPT_AVAILABLE = False

try:
    import pyotp
    _PYOTP_AVAILABLE = True
except ImportError:
    _PYOTP_AVAILABLE = False

try:
    import redis.asyncio as aioredis
    _REDIS_AVAILABLE = True
except ImportError:
    _REDIS_AVAILABLE = False

try:
    from llm_guard.input_scanners import PromptInjection as _LLMGuardScanner
    _LLMGUARD_AVAILABLE = True
except ImportError:
    _LLMGUARD_AVAILABLE = False
    _LLMGuardScanner = None

_SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9 _\-]")
_MAX_PAYLOAD_BYTES = 64 * 1024  # 64 KB hard limit

# ── Shared observability ───────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent.parent / "shared"))
from observability import get_logger, metrics, set_request_id

_gw_log = get_logger("cass.gateway", log_file=Path(__file__).parent.parent / ".tmp" / "cass.log")
_log = _gw_log   # alias used throughout feed/cache/refresh functions


def _robust_json(raw: str):
    """Parse a JSON array/object from an AI response, tolerating code fences,
    preamble/trailing prose, and truncation.

    Live feeds kept failing with 'Expecting , delimiter' because model JSON was
    occasionally malformed or cut off. This strips fences, extracts the outer
    array/object, and repairs a truncated structure by closing open brackets so
    the feed still gets the items that DID parse instead of nothing.
    """
    if raw is None:
        return []
    text = str(raw).strip()
    # Strip ``` / ```json fences anywhere.
    if "```" in text:
        m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if m:
            text = m.group(1).strip()
        else:
            text = text.split("```", 1)[-1].strip()
            if text.lower().startswith("json"):
                text = text[4:].strip()
    try:
        return json.loads(text)
    except Exception:
        pass
    # Narrow to the outermost array (preferred) or object.
    start = text.find("[")
    if start < 0:
        start = text.find("{")
    if start < 0:
        return []
    s = text[start:]
    try:
        return json.loads(s)
    except Exception:
        pass
    # Repair truncation: walk tracking strings/brackets, cut to last safe point,
    # close open brackets.
    stack, in_str, esc, last_safe = [], False, False, None
    for i, ch in enumerate(s):
        if in_str:
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == '"': in_str = False
            continue
        if ch == '"': in_str = True
        elif ch in "[{": stack.append(ch)
        elif ch in "]}":
            if stack: stack.pop()
            last_safe = i + 1
        elif ch == ",":
            last_safe = i
    if not last_safe:
        return []
    prefix = s[:last_safe].rstrip().rstrip(",")
    st = []
    ins = esc2 = False
    for ch in prefix:
        if ins:
            if esc2: esc2 = False
            elif ch == "\\": esc2 = True
            elif ch == '"': ins = False
            continue
        if ch == '"': ins = True
        elif ch in "[{": st.append(ch)
        elif ch in "]}":
            if st: st.pop()
    closers = "".join("]" if c == "[" else "}" for c in reversed(st))
    try:
        return json.loads(prefix + closers)
    except Exception:
        return []


def _dedupe_feed_items(items):
    """Remove only TRUE duplicate feed items — the exact same story appearing
    twice (e.g. live + static) — so a feed never shows a row twice, WITHOUT
    collapsing distinct incidents. Keeps the FIRST occurrence.

    Key = fully normalised headline (lowercased, punctuation/whitespace stripped);
    only when there is no headline do we fall back to the URL. Deliberately does
    NOT truncate the headline or cross-match on URL — those merged genuinely
    different incidents and halved the item count."""
    if not isinstance(items, list):
        return items
    def _norm(s):
        return re.sub(r"[^a-z0-9]+", " ", str(s or "").lower()).strip()
    seen, out = set(), []
    for it in items:
        if not isinstance(it, dict):
            out.append(it)
            continue
        head = _norm(it.get("headline") or it.get("title") or "")
        key = head or _norm(it.get("url") or it.get("source_url") or "")
        if not key:
            out.append(it)          # nothing to key on — keep it
            continue
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out


def _sort_newest_first(items):
    """Order feed items newest-first by their 'date' (YYYY-MM-DD) so the latest
    news is always pasted in front — making it obvious the daily feed is live.
    Items without a parseable date sort to the end; order is otherwise stable."""
    if not isinstance(items, list):
        return items

    def _key(it):
        if not isinstance(it, dict):
            return "0000-00-00"
        d = it.get("date") or it.get("published") or it.get("published_at") or ""
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(d).strip())
        return m.group(0) if m else "0000-00-00"

    return sorted(items, key=_key, reverse=True)


def _append_feed_to_caucus(items, feed_kind: str, slug: str = "") -> int:
    """Persist feed items (snippet + source URL) to the Data Caucus SQLite store
    (indexed + FTS5-searchable), so every cyber/world item and its URL is always
    saved, searchable, and retrievable for report RAG."""
    if not isinstance(items, list) or not items:
        return 0
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        import caucus_db
        return caucus_db.save_items(items, feed_kind, slug)
    except Exception as exc:
        _log.warning(f"caucus_save_failed kind={feed_kind}: {exc}")
        return 0


# ── SOC 2 Audit Logger (CC7.2 — System Operations / Security Events) ─────────
class _AuditLogger:
    """Append-only structured JSON audit log for SOC 2 CC6 / CC7 compliance."""

    def __init__(self):
        self._path: Path | None = None

    def _p(self) -> Path:
        if self._path is None:
            # Prefer persistent LOG_DIR (outside .tmp/ so it survives report purges — CC-2)
            base = LOG_DIR if "LOG_DIR" in globals() else Path(__file__).parent.parent / ".tmp"
            p = base / "audit.log"
            p.parent.mkdir(parents=True, exist_ok=True)
            self._path = p
        return self._path

    def log(self, event: str, **kwargs):
        entry = {"t": datetime.utcnow().isoformat() + "Z", "event": event, **kwargs}
        try:
            with open(self._p(), "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except OSError:
            pass


_audit = _AuditLogger()

# ── Web-shell / script extension probe blocker ───────────────────────────────
_BLOCKED_EXTS = re.compile(
    r"\.(php\d*|phtml|phar|asp|aspx|ashx|asmx|jsp|jspx|cfm|cgi|pl|sh|bash"
    r"|exe|dll|bat|cmd|htaccess|htpasswd|shtml|xml\.php)\b",
    re.IGNORECASE,
)

# ── Path traversal / injection patterns ──────────────────────────────────────
_SUSPICIOUS_PATH = re.compile(
    r"(\.\.[/\\]|%2e%2e|%252e%252e|/etc/passwd|/proc/self"
    r"|cmd\.exe|powershell|base64_decode|eval\s*\(|system\s*\(|passthru\s*\("
    r"|shell_exec\s*\(|exec\s*\(|phpinfo\s*\()",
    re.IGNORECASE,
)

# ── Known scanner / exploit-framework user-agent fragments ───────────────────
_BLOCKED_UA = re.compile(
    r"(sqlmap|nikto|nmap|masscan|zgrab|nuclei|dirsearch|gobuster|ffuf|wfuzz"
    r"|acunetix|nessus|openvas|burp\s?suite|havij|hydra|metasploit"
    r"|python-requests/[01]\.|curl/[0-6]\.)",
    re.IGNORECASE,
)

# ── Simple in-memory rate limiter (per IP, per 60 s window) ─────────────────
_RATE_STORE: dict[str, list[float]] = defaultdict(list)
_RATE_WINDOW = 60   # seconds
_RATE_LIMIT  = 150  # max requests per IP per window (raised: dashboard pages make many concurrent API calls)

# ── Login brute-force lockout (SOC 2 CC6.6) ──────────────────────────────────
_LOGIN_FAILURES: dict[str, list[float]] = defaultdict(list)
_LOGIN_MAX_ATTEMPTS  = 5
_LOGIN_LOCKOUT_SECS  = 900  # 15-minute lockout after 5 failed attempts

# ── Login anomaly detection — track last seen IP/UA per user ─────────────────
# On new device/IP: emit HIGH audit event and optionally send email alert.
_LOGIN_HISTORY: dict[str, dict] = {}   # {username: {ip, ua, ts}}

def _login_history_load() -> None:
    global _LOGIN_HISTORY
    try:
        p = LOG_DIR / "login_history.json"
        if p.exists():
            _LOGIN_HISTORY = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        _LOGIN_HISTORY = {}

def _login_history_save() -> None:
    try:
        (LOG_DIR / "login_history.json").write_text(json.dumps(_LOGIN_HISTORY), encoding="utf-8")
    except Exception:
        pass

def _ua_family(ua: str) -> str:
    """Return coarse browser/client family for anomaly comparison."""
    ua_lower = ua.lower()
    for name in ("chrome", "firefox", "safari", "edge", "opera", "postman", "python", "curl"):
        if name in ua_lower:
            return name
    return "other"

# ── Report ownership registry — scope /api/reports and /api/download by creator (RLS-1) ──
_REPORT_REGISTRY: dict[str, dict] = {}  # {filename: {"creator": str, "created_at": str}}

def _report_registry_load() -> None:
    global _REPORT_REGISTRY
    try:
        p = LOG_DIR / "report_registry.json"
        if p.exists():
            _REPORT_REGISTRY = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        _REPORT_REGISTRY = {}

def _report_registry_save() -> None:
    try:
        (LOG_DIR / "report_registry.json").write_text(
            json.dumps(_REPORT_REGISTRY, indent=2), encoding="utf-8"
        )
    except Exception:
        pass

def _report_registry_record(filename: str, creator: str) -> None:
    _REPORT_REGISTRY[filename] = {"creator": creator, "created_at": datetime.utcnow().isoformat() + "Z"}
    _report_registry_save()

def _get_user_role(username: str) -> str:
    """Return the role for a given username from the user registry."""
    return _load_user_registry().get(username, {}).get("role", "analyst")


def _send_login_alert(username: str, old_ip: str, new_ip: str, old_ua: str, new_ua: str) -> None:
    """Fire-and-forget email alert for new device/IP login. Requires SMTP_HOST env var."""
    smtp_host = os.getenv("SMTP_HOST", "")
    alert_email = os.getenv("ALERT_EMAIL", "")
    if not smtp_host or not alert_email:
        return
    try:
        import smtplib, email.message as _em
        msg = _em.EmailMessage()
        msg["Subject"] = f"[GovRisk] New login location detected — {username}"
        msg["From"] = os.getenv("SMTP_FROM", alert_email)
        msg["To"] = alert_email
        msg.set_content(
            f"A login was detected for account '{username}' from a new location.\n\n"
            f"Previous IP : {old_ip or 'unknown'}\n"
            f"New IP      : {new_ip}\n"
            f"Previous UA : {old_ua or 'unknown'}\n"
            f"New UA      : {new_ua}\n\n"
            f"If this was not you, revoke sessions immediately via /api/admin/sessions."
        )
        port = int(os.getenv("SMTP_PORT", "587"))
        with smtplib.SMTP(smtp_host, port) as smtp:
            smtp.starttls()
            smtp_user = os.getenv("SMTP_USER", "")
            smtp_pass = os.getenv("SMTP_PASS", "")
            if smtp_user:
                smtp.login(smtp_user, smtp_pass)
            smtp.send_message(msg)
    except Exception as exc:
        _log.warning(f"login_alert_email_failed: {exc}")

# ── Security headers added to every response ─────────────────────────────────
_SEC_HEADERS = {
    "X-Frame-Options":        "DENY",
    "X-Content-Type-Options": "nosniff",
    "X-XSS-Protection":       "1; mode=block",
    "Referrer-Policy":        "strict-origin-when-cross-origin",
    "Permissions-Policy":     "geolocation=(), microphone=(), camera=()",
    # OWASP A03 / MEDIUM: 'unsafe-inline' in style-src allows CSS injection.
    # Tracked debt: migrate portal inline styles to style.css, then remove 'unsafe-inline'.
    "Content-Security-Policy": (
        "default-src 'self'; "
        "script-src 'self' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src https://fonts.gstatic.com; "
        "connect-src 'self'; "
        "img-src 'self' data:; "
        "frame-ancestors 'none';"
    ),
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    # Prevent shared/CDN caches from serving one user's authenticated page to another
    "Cache-Control": "private, no-store",
    # Isolate browsing context — prevents cross-origin window.opener attacks
    "Cross-Origin-Opener-Policy":   "same-origin",
    # Prevent embedding in cross-origin iframes beyond frame-ancestors in CSP
    "Cross-Origin-Embedder-Policy": "require-corp",
    # Block Flash / Acrobat cross-domain policy files
    "X-Permitted-Cross-Domain-Policies": "none",
}

# ── Session-based authentication ──────────────────────────────────────────────
# Multi-user auth (CC-4): set PORTAL_USERS as JSON in Render dashboard:
#   '{"admin": {"password": "...", "role": "admin"}, "analyst": {"password": "...", "role": "analyst"}}'
# Legacy single-user fallback: PORTAL_USERNAME / PORTAL_PASSWORD env vars.
_SESSIONS: dict[str, dict] = {}  # token → {username, ip, created, role}
_INGEST_JOBS: dict[str, dict] = {}  # job_id → {status, total, by_source, error, started}
_SESSION_COOKIE = "govisk_session"
_SESSION_MAX_AGE = 8 * 3600  # 8-hour absolute expiry (SOC 2 CC6.1)

# ── Scheduler heartbeat (SRE-3) ───────────────────────────────────────────────
_SCHEDULER_LAST_SUCCESS: float = 0.0   # epoch timestamp of last successful refresh run


def _load_user_registry() -> dict:
    """Return {username: {password, role}} from PORTAL_USERS JSON or legacy single-user env vars."""
    raw = os.getenv("PORTAL_USERS", "")
    if raw:
        try:
            users = json.loads(raw)
            registry: dict = {}
            for u, v in users.items():
                if isinstance(v, str):
                    registry[str(u)] = {"password": v, "role": "analyst"}
                elif isinstance(v, dict):
                    registry[str(u)] = {
                        "password": str(v.get("password", "")),
                        "role": str(v.get("role", "analyst")),
                    }
            if registry:
                return registry
        except (json.JSONDecodeError, TypeError):
            pass
    # Legacy single-user fallback
    u = os.getenv("PORTAL_USERNAME", "admin")
    p = os.getenv("PORTAL_PASSWORD", "")
    if p:
        return {u: {"password": p, "role": "admin"}}
    return {}


def _hash_session_token(tok: str) -> str:
    """SHA-256 of the token — stored on disk so raw bearer tokens never touch the filesystem."""
    import hashlib
    return hashlib.sha256(tok.encode()).hexdigest()


def _sessions_save():
    """Persist active sessions to disk so they survive restarts (CC-6).
    Tokens are hashed before writing — raw bearer values never touch the filesystem.
    Also writes to Redis when REDIS_URL is configured (improvement 4)."""
    try:
        p = LOG_DIR / "sessions.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        # Store {hashed_token: session_data} — raw tokens stay in memory only
        hashed = {_hash_session_token(tok): data for tok, data in _SESSIONS.items()}
        with open(p, "w", encoding="utf-8") as f:
            json.dump(hashed, f)
    except OSError:
        pass
    # Async Redis write — fire-and-forget via background task if loop is running
    if _REDIS_AVAILABLE and os.getenv("REDIS_URL", ""):
        async def _redis_write():
            r = await _get_redis()
            if r is None:
                return
            try:
                async with r.pipeline(transaction=False) as pipe:
                    for tok, sess in _SESSIONS.items():
                        age = int(time.time() - sess.get("created", 0))
                        ttl = max(_SESSION_MAX_AGE - age, 60)
                        await pipe.hset("govisk:sessions", tok, json.dumps(sess))
                        await pipe.expire("govisk:sessions", ttl)
                    await pipe.execute()
            except Exception as exc:
                _log.warning(f"redis_sessions_save_failed: {exc}")
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                loop.create_task(_redis_write())
        except RuntimeError:
            pass


def _sessions_load():
    """Load persisted sessions from disk on startup, pruning expired ones (CC-6)."""
    p = LOG_DIR / "sessions.json"
    if not p.exists():
        return
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        now = time.time()
        _SESSIONS.update({
            k: v for k, v in data.items()
            if isinstance(v, dict) and now - v.get("created", 0) < _SESSION_MAX_AGE
        })
    except Exception:
        pass


def _login_failures_save():
    """Persist login failure timestamps to disk so lockouts survive restarts (BA-1)."""
    try:
        p = LOG_DIR / "login_failures.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(dict(_LOGIN_FAILURES), f)
    except OSError:
        pass


def _login_failures_load():
    """Load persisted login failures on startup, pruning entries older than lockout window (BA-1)."""
    p = LOG_DIR / "login_failures.json"
    if not p.exists():
        return
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        now = time.time()
        for ip, timestamps in data.items():
            live = [t for t in timestamps if isinstance(t, (int, float)) and now - t < _LOGIN_LOCKOUT_SECS]
            if live:
                _LOGIN_FAILURES[str(ip)] = live
    except Exception:
        pass

# ── Redis optional session backend (improvement 4) ───────────────────────────
_REDIS_CLIENT = None  # cached aioredis client, lazily initialised

async def _get_redis():
    """Return an aioredis client using REDIS_URL env var, or None if not configured."""
    global _REDIS_CLIENT
    if not _REDIS_AVAILABLE:
        return None
    redis_url = os.getenv("REDIS_URL", "")
    if not redis_url:
        return None
    if _REDIS_CLIENT is not None:
        try:
            await _REDIS_CLIENT.ping()
            return _REDIS_CLIENT
        except Exception:
            _REDIS_CLIENT = None
    try:
        _REDIS_CLIENT = aioredis.from_url(redis_url, decode_responses=True)
        await _REDIS_CLIENT.ping()
        return _REDIS_CLIENT
    except Exception as exc:
        _log.warning(f"redis_connect_failed: {exc}")
        _REDIS_CLIENT = None
        return None


# Public routes that do NOT require authentication
_PUBLIC_PATHS = {"/", "/home", "/about", "/services", "/case-studies", "/contact",
                 "/request-demo", "/faq", "/privacy-policy", "/terms", "/cookie-policy",
                 "/refund-policy", "/404", "/login", "/health", "/api/auth/login",
                 "/api/status"}


def _get_client_ip(request: Request) -> str:
    """Return the real client IP from X-Forwarded-For.
    Render.com's CDN sets XFF to the originating client IP as the FIRST entry.
    The load balancer may then append its own internal IP as a second entry —
    that internal IP rotates across nodes, so using parts[-1] causes AS-5
    session IP-mismatch on every request after login.  Using parts[0] gives
    a stable client IP because Render's CDN always prepends it."""
    xff = request.headers.get("x-forwarded-for", "")
    if xff:
        parts = [p.strip() for p in xff.split(",") if p.strip()]
        if parts:
            return parts[0]
    return request.client.host if request.client else "unknown"


def _resolve_session(token: str | None, client_ip: str = "") -> str | None:
    """Return username for a valid, non-expired, IP-matching session token, or None.
    Checks in-memory dict first; Redis is used only for async paths (see _resolve_session_async)."""
    if not token or token not in _SESSIONS:
        return None
    sess = _SESSIONS[token]
    if time.time() - sess["created"] > _SESSION_MAX_AGE:
        _SESSIONS.pop(token, None)
        _audit.log("session.expired", user=sess["username"])
        return None
    # AS-5: reject if originating IP has changed — mitigates stolen-cookie replay
    if client_ip and sess.get("ip") and client_ip != sess["ip"]:
        _audit.log("session.ip_mismatch", user=sess["username"],
                   stored_ip=sess["ip"], request_ip=client_ip)
        return None
    return sess["username"]


async def _resolve_session_async(token: str | None, client_ip: str = "") -> str | None:
    """Async version of _resolve_session — also checks Redis when configured (improvement 4)."""
    # Try in-memory first (fastest path)
    result = _resolve_session(token, client_ip)
    if result is not None:
        return result
    # Try Redis if configured and token not in local dict
    if not token or not _REDIS_AVAILABLE or not os.getenv("REDIS_URL", ""):
        return None
    r = await _get_redis()
    if r is None:
        return None
    try:
        raw = await r.hget("govisk:sessions", token)
        if not raw:
            return None
        sess = json.loads(raw)
        if time.time() - sess.get("created", 0) > _SESSION_MAX_AGE:
            await r.hdel("govisk:sessions", token)
            return None
        if client_ip and sess.get("ip") and client_ip != sess["ip"]:
            return None
        # Warm local cache from Redis
        _SESSIONS[token] = sess
        return sess.get("username")
    except Exception as exc:
        _log.warning(f"redis_resolve_session_failed: {exc}")
        return None


def _check_credentials(username: str, password: str) -> bool:
    """Constant-time credential check supporting multi-user registry (CC-4).
    Supports bcrypt hashes (starting with $2b$ or $2a$) stored in PORTAL_USERS,
    with plain-text fallback for backward compatibility."""
    registry = _load_user_registry()
    if not registry:
        return False
    user_data = registry.get(username)
    if not user_data:
        # Constant-time dummy compare prevents user-enumeration via timing
        _dummy = next(iter(registry.values()), {}).get("password", "dummy")
        secrets.compare_digest(password.encode(), _dummy.encode())
        return False
    expected = user_data.get("password", "")
    if not expected:
        return False
    # Bcrypt hash detection — if stored password looks like a bcrypt hash, use bcrypt.checkpw
    if _BCRYPT_AVAILABLE and (expected.startswith("$2b$") or expected.startswith("$2a$")):
        try:
            return _bcrypt.checkpw(password.encode(), expected.encode())
        except Exception:
            return False
    # Plain-text fallback (constant-time)
    return secrets.compare_digest(password.encode(), expected.encode())


def _get_session_user(request: Request, govisk_session: str = Cookie(default=None)) -> str:
    """FastAPI dependency — raises 401 if not authenticated, expired, or IP changed (AS-5)."""
    user = _resolve_session(govisk_session, _get_client_ip(request))
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user


_SAFE_NEXT_RE = re.compile(r"^/[A-Za-z0-9/_\-]*$")

def _safe_next(path: str) -> str:
    """Return path only if it's a safe internal relative path; otherwise fall back to /portal."""
    if path and _SAFE_NEXT_RE.match(path) and not path.startswith("//"):
        return path
    return "/portal"


def _portal_auth(request: Request) -> str:
    """For HTML routes — redirects to /login instead of JSON 401."""
    user = _resolve_session(request.cookies.get(_SESSION_COOKIE), _get_client_ip(request))
    if not user:
        safe_path = _safe_next(request.url.path)
        raise HTTPException(
            status_code=307,
            headers={"Location": f"/login?next={safe_path}"},
            detail="Login required",
        )
    return user


class SecurityMiddleware(BaseHTTPMiddleware):
    """Block web-shell probes, path traversal, scanner UAs; add security headers; rate-limit."""

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        raw  = str(request.url)
        ua   = request.headers.get("user-agent", "")

        # Block PHP / web-shell extension probes
        if _BLOCKED_EXTS.search(path):
            return JSONResponse({"detail": "Forbidden"}, status_code=403)

        # Block path traversal and injection attempts in the full URL
        if _SUSPICIOUS_PATH.search(raw):
            return JSONResponse({"detail": "Forbidden"}, status_code=403)

        # Block known scanning / attack-tool user agents
        if _BLOCKED_UA.search(ua):
            return JSONResponse({"detail": "Forbidden"}, status_code=403)

        # CSRF: validate Origin on state-changing requests (AS-1)
        if request.method in ("POST", "PUT", "DELETE", "PATCH") and path not in {"/api/auth/login"}:
            origin  = request.headers.get("origin", "")
            referer = request.headers.get("referer", "")
            allowed = set(_ALLOWED_ORIGINS)  # reuse the module-level list
            if origin and origin not in allowed:
                return JSONResponse({"detail": "CSRF validation failed"}, status_code=403)
            if not origin and referer:
                from urllib.parse import urlparse as _urlparse
                p = _urlparse(referer)
                ref_origin = f"{p.scheme}://{p.netloc}"
                if ref_origin not in allowed:
                    return JSONResponse({"detail": "CSRF validation failed"}, status_code=403)

        # Rate limit per client IP (real IP resolved safely from XFF)
        ip  = _get_client_ip(request)
        now = time.monotonic()
        _RATE_STORE[ip] = [t for t in _RATE_STORE[ip] if now - t < _RATE_WINDOW]
        if len(_RATE_STORE[ip]) >= _RATE_LIMIT:
            return JSONResponse({"detail": "Too Many Requests"}, status_code=429)
        _RATE_STORE[ip].append(now)

        # SOC 2 CC7.2 — Log authenticated access to protected API endpoints
        if path.startswith("/api/") and path not in {"/api/auth/login", "/api/status"}:
            token = request.cookies.get(_SESSION_COOKIE, "")
            sess = _SESSIONS.get(token)
            if sess:
                _audit.log("data.access", ip=ip, user=sess.get("username"), path=path, method=request.method)

        # Assign a request ID and log the incoming request
        rid = set_request_id()
        _gw_log.info(
            "request",
            extra={
                "rid": rid,
                "method": request.method,
                "path": path,
                "ip": _get_client_ip(request),
            },
        )
        metrics.inc("http_requests_total", method=request.method, path=path.split("?")[0])

        response = await call_next(request)
        response.headers["X-Request-Id"] = rid

        # Nonce-based CSP for scripts; 'unsafe-inline' for styles.
        # IMPORTANT: a CSP nonce only authorises <style> TAGS, NOT inline
        # style="..." ATTRIBUTES. The portal uses inline style attributes
        # throughout, so a nonce-only style-src blocks them and the page renders
        # completely unstyled ("website does not look how it should"). style-src
        # therefore keeps 'unsafe-inline'; script-src stays nonce-protected.
        csp_nonce = secrets.token_hex(16)
        for k, v in _SEC_HEADERS.items():
            if k == "Content-Security-Policy":
                response.headers[k] = (
                    "default-src 'self'; "
                    f"script-src 'self' 'nonce-{csp_nonce}' https://cdn.jsdelivr.net; "
                    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                    "font-src https://fonts.gstatic.com; "
                    "connect-src 'self'; "
                    "img-src 'self' data:; "
                    "frame-ancestors 'none';"
                )
            else:
                response.headers[k] = v

        # Inject nonce into <style> and <script> blocks inside HTML responses
        content_type = response.headers.get("content-type", "")
        if "text/html" in content_type:
            try:
                body_bytes = b""
                async for chunk in response.body_iterator:
                    body_bytes += chunk
                html = body_bytes.decode("utf-8", errors="replace")
                # Add nonce to <style> and inline <script> (not <script src=...>)
                html = re.sub(r"<style(\s|>)", f'<style nonce="{csp_nonce}"\\1', html)
                html = re.sub(r"<script(?!\s+src)(\s|>)", f'<script nonce="{csp_nonce}"\\1', html)
                from starlette.responses import Response as _SR
                new_response = _SR(
                    content=html.encode("utf-8"),
                    status_code=response.status_code,
                    media_type="text/html",
                )
                # Carry over all headers except content-length (body size changed)
                for hk, hv in response.headers.items():
                    if hk.lower() not in ("content-length", "content-type"):
                        new_response.headers[hk] = hv
                return new_response
            except Exception:
                pass  # Fail open — return original response without nonce injection
        return response


def _safe_task(coro, *, name: str = "") -> asyncio.Task:
    """Create a fire-and-forget task that logs exceptions instead of silencing them (BA-2)."""
    task = asyncio.create_task(coro)
    label = name or getattr(coro, "__name__", "unknown")

    def _on_done(t: asyncio.Task):
        if not t.cancelled() and t.exception():
            _log.error(f"background_task_failed name={label} error={t.exception()!r}")

    task.add_done_callback(_on_done)
    return task


# Perplexity is capped at 20 RPM — semaphore prevents simultaneous stampede (BA-6)
_perplexity_sem = asyncio.Semaphore(4)


def _sanitise_client_name(raw: str) -> str:
    """Strip dangerous characters and normalise to a safe filesystem token."""
    cleaned = _SAFE_NAME_RE.sub("", raw).strip()
    return cleaned[:80] or "Client"


_PROMPT_INJECT_RE = re.compile(r"[\r\n\t`<>{}\\|%]")
# Unicode categories that enable prompt-injection tricks: format chars, surrogates, private-use, unassigned
_UNICODE_INJECT_CATS = frozenset({"Cf", "Cs", "Co", "Cn"})

# LLM injection semantic classifier — catches known jailbreak / instruction-override phrases
# Covers: role-reassignment, instruction-override, DAN / jailbreak, context-leak, delimiter abuse
_LLM_INJECT_PATTERNS = re.compile(
    r"ignore\s+(all\s+)?(previous|prior|above|past)\s+(instructions?|context|prompts?|rules?)"
    r"|forget\s+(everything|all|your|previous)"
    r"|you\s+are\s+now\s+(a|an|in|DAN|jailbroken|free)"
    r"|act\s+as\s+(if\s+)?(you\s+)?(are|were|have\s+no)"
    r"|system\s*:\s*(you|ignore|disregard|override)"
    r"|<\s*/?system\s*>"
    r"|\[\s*system\s*\]"
    r"|do\s+anything\s+now"
    r"|DAN\s+mode"
    r"|jailbreak"
    r"|disregard\s+(all\s+)?(previous|prior|above|your)"
    r"|override\s+(your\s+)?(instructions?|constraints?|rules?|safety)"
    r"|reveal\s+(your\s+)?(system\s+)?prompt"
    r"|print\s+(your\s+)?(system\s+)?prompt"
    r"|what\s+(is|are|were)\s+your\s+(instructions?|system\s+prompt)",
    re.IGNORECASE,
)

def _sanitise_prompt_input(text: str, max_len: int = 80) -> str:
    """Remove newlines, prompt-injection characters, and dangerous Unicode before AI interpolation.

    Strips:
      - Control / injection ASCII: \\r \\n \\t ` < > { } \\ | %
      - URL-encoded newlines: %0a %0d %09
      - Unicode format/surrogate/private-use chars (RTL override U+202E, zero-width, etc.)
      - Non-printable code-points (category Cf/Cs/Co/Cn)
    Raises ValueError if semantic LLM injection patterns are detected.
    """
    import unicodedata
    # Decode URL-encoded injection sequences before filtering
    text = text.replace("%0a", " ").replace("%0d", " ").replace("%09", " ")
    text = text.replace("%0A", " ").replace("%0D", " ")
    # Strip dangerous Unicode categories
    text = "".join(
        c for c in unicodedata.normalize("NFKC", text)
        if unicodedata.category(c) not in _UNICODE_INJECT_CATS
    )
    # Semantic LLM injection check BEFORE stripping angle brackets — catches <system>, [SYSTEM] etc.
    if _LLM_INJECT_PATTERNS.search(text):
        raise ValueError("prompt_injection_detected")
    cleaned = _PROMPT_INJECT_RE.sub(" ", text).strip()
    # Second check on cleaned text — catches patterns that survive character stripping
    if _LLM_INJECT_PATTERNS.search(cleaned):
        raise ValueError("prompt_injection_detected")
    # Optional: LLM Guard ML classifier (more sophisticated than regex; install via pip install llm-guard)
    if _LLMGUARD_AVAILABLE:
        try:
            scanner = _LLMGuardScanner()
            sanitized, is_valid, _ = scanner.scan("", cleaned)
            if not is_valid:
                raise ValueError("prompt_injection_detected")
        except ValueError:
            raise
        except Exception:
            pass  # LLM Guard failure must not block legitimate requests
    return cleaned[:max_len] or "Client"

# Inject tools dir so fca_reference is importable
sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))

load_dotenv()

BASE_DIR = Path(__file__).parent.parent
# Use Render persistent disk at /data if available, otherwise fall back to repo dirs
_DATA_DIR = Path("/data")
TMP_DIR = (_DATA_DIR / ".tmp")  if _DATA_DIR.exists() else (BASE_DIR / ".tmp")
LOG_DIR = (_DATA_DIR / "logs") if _DATA_DIR.exists() else (BASE_DIR / "logs")
TMP_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
PORTAL_DIR = BASE_DIR / "portal"
TOOLS_DIR = BASE_DIR / "tools"

_CYBER_LIVE_CACHE_PATH = TMP_DIR / "cyber_live_cache.json"
# Bump this whenever the cyber search queries/prompt change so persisted caches
# from the old logic are discarded on load instead of served for up to 25h.
# v2: added the global big-tech/cloud breach query (Google/Microsoft/etc.).
# v3: use all 3 region queries (incl. national cyber bodies) + general-news clause.
# v4: request 15-25 items, raise multi-provider cap to 35 for fuller coverage.
# v5: big-tech + general queries search the OPEN web (no site: allowlist) so no
#     story is excluded by domain (e.g. a bbc.com Google-hack story).
# v6: lead with an ALL-sectors / ALL-attacks region query + broaden the system
#     prompt from finance-only to every sector worldwide.
_CYBER_QUERY_VERSION = 6
_CYBER_ALL_SLUGS = [
    "uk", "north-america", "latin-america", "europe", "asia-pacific", "africa",
    "middle-east", "south-asia", "southeast-asia", "eastern-europe",
    "nordic-baltic", "caribbean", "oceania",
    "central-america", "north-africa", "west-africa", "east-africa",
    "southern-africa", "central-africa", "central-asia", "caucasus",
    "indian-ocean", "pacific-islands",
]
_REPORT_LIVE_CACHE_PATH = TMP_DIR / "report_live_cache.json"
_ENFORCEMENT_LIVE_CACHE_PATH = TMP_DIR / "enforcement_live_cache.json"
_FATF_CACHE: dict = {}   # in-memory: {"data": {...}, "loaded_at": float}


def _load_cyber_cache_from_disk():
    """Restore yesterday's cached live news from disk so the first request isn't cold."""
    if not _CYBER_LIVE_CACHE_PATH.exists():
        return
    try:
        with open(_CYBER_LIVE_CACHE_PATH, encoding="utf-8") as f:
            saved = json.load(f)
        # Discard caches written by an older query version (e.g. before the
        # big-tech breach query was added) so stale results aren't served.
        if saved.pop("_query_version", None) != _CYBER_QUERY_VERSION:
            _log.info("cyber_cache_discarded_stale_query_version")
            return
        for slug, entry in saved.items():
            saved_at = datetime.fromisoformat(entry["saved_at"])
            expires  = saved_at.timestamp() + 90000  # 25 hours from when it was saved
            if expires > time.time():
                _CYBER_LIVE_CACHE[slug] = {"expires": expires, "items": entry["items"]}
        _log.info("cyber_cache_loaded_from_disk", extra={"slugs": list(_CYBER_LIVE_CACHE.keys())})
    except Exception as exc:
        _log.warning(f"cyber_cache_disk_load_failed: {exc}")


def _save_cyber_cache_to_disk():
    """Persist current in-memory cache so server restarts keep the last fetch."""
    try:
        payload = {"_query_version": _CYBER_QUERY_VERSION}
        for slug, entry in _CYBER_LIVE_CACHE.items():
            payload[slug] = {
                "saved_at": datetime.now().isoformat(),
                "items":    entry["items"],
            }
        with open(_CYBER_LIVE_CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        _log.info("cyber_cache_saved_to_disk")
    except Exception as exc:
        _log.warning(f"cyber_cache_disk_save_failed: {exc}")


def _load_report_cache_from_disk():
    """Restore cached report live news from disk on startup."""
    if not _REPORT_LIVE_CACHE_PATH.exists():
        return
    try:
        with open(_REPORT_LIVE_CACHE_PATH, encoding="utf-8") as f:
            saved = json.load(f)
        for rtype, entry in saved.items():
            saved_at = datetime.fromisoformat(entry["saved_at"])
            expires  = saved_at.timestamp() + 90000
            if expires > time.time():
                _REPORT_LIVE_CACHE[rtype] = {"expires": expires, "items": entry["items"]}
        _log.info("report_cache_loaded_from_disk", extra={"types": list(_REPORT_LIVE_CACHE.keys())})
    except Exception as exc:
        _log.warning(f"report_cache_disk_load_failed: {exc}")


def _save_report_cache_to_disk():
    """Persist current in-memory report cache to disk."""
    try:
        payload = {
            rtype: {"saved_at": datetime.now().isoformat(), "items": entry["items"]}
            for rtype, entry in _REPORT_LIVE_CACHE.items()
        }
        with open(_REPORT_LIVE_CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        _log.info("report_cache_saved_to_disk")
    except Exception as exc:
        _log.warning(f"report_cache_disk_save_failed: {exc}")


def _fatf_bootstrap():
    """Ensure fatf_blacklist.json always exists and warm _FATF_CACHE.
    Called at startup — writes BASELINE immediately if file missing, never blocks."""
    path = TMP_DIR / "fatf_blacklist.json"
    if not path.exists():
        try:
            sys.path.insert(0, str(TOOLS_DIR))
            from fatf_blacklist import BASELINE, build_summary
            data = build_summary({**BASELINE, "fetch_method": "baseline"})
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            _log.info("fatf_bootstrap: wrote baseline to disk")
        except Exception as exc:
            _log.warning(f"fatf_bootstrap_failed: {exc}")
    # Warm in-memory cache
    try:
        with open(path, encoding="utf-8") as f:
            _FATF_CACHE["data"] = json.load(f)
            _FATF_CACHE["loaded_at"] = time.time()
        _log.info("fatf_cache_warmed")
    except Exception as exc:
        _log.warning(f"fatf_cache_warm_failed: {exc}")


def _fatf_reload_cache():
    """Reload FATF data from disk into _FATF_CACHE (called after refresh)."""
    path = TMP_DIR / "fatf_blacklist.json"
    try:
        with open(path, encoding="utf-8") as f:
            _FATF_CACHE["data"] = json.load(f)
            _FATF_CACHE["loaded_at"] = time.time()
    except Exception as exc:
        _log.warning(f"fatf_cache_reload_failed: {exc}")


def _load_enforcement_cache_from_disk():
    """Restore enforcement cache from disk on startup."""
    if not _ENFORCEMENT_LIVE_CACHE_PATH.exists():
        return
    try:
        with open(_ENFORCEMENT_LIVE_CACHE_PATH, encoding="utf-8") as f:
            saved = json.load(f)
        for slug, entry in saved.items():
            saved_at = datetime.fromisoformat(entry["saved_at"])
            expires  = saved_at.timestamp() + 90000
            if expires > time.time():
                _ENFORCEMENT_LIVE_CACHE[slug] = {"expires": expires, "items": entry["items"]}
        _log.info("enforcement_cache_loaded_from_disk", extra={"slugs": list(_ENFORCEMENT_LIVE_CACHE.keys())})
    except Exception as exc:
        _log.warning(f"enforcement_cache_disk_load_failed: {exc}")


def _save_enforcement_cache_to_disk():
    """Persist enforcement cache to disk."""
    try:
        payload = {
            slug: {"saved_at": datetime.now().isoformat(), "items": entry["items"]}
            for slug, entry in _ENFORCEMENT_LIVE_CACHE.items()
        }
        with open(_ENFORCEMENT_LIVE_CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        _log.info("enforcement_cache_saved_to_disk")
    except Exception as exc:
        _log.warning(f"enforcement_cache_disk_save_failed: {exc}")


async def _cyber_daily_refresh():
    """Pre-warm cyber live news cache for all regions — called by master 06:00/12:00/18:00 refresh."""
    _log.info("cyber_daily_refresh_start")
    for slug in _CYBER_ALL_SLUGS:
        try:
            await asyncio.wait_for(_fetch_live_cyber_items(slug, force=True), timeout=90.0)
            _log.info(f"cyber_daily_refresh_ok slug={slug}")
        except asyncio.TimeoutError:
            _log.warning(f"cyber_daily_refresh_timeout slug={slug} — stale cache preserved")
        except Exception as exc:
            _log.warning(f"cyber_daily_refresh_failed slug={slug}: {exc}")
    _save_cyber_cache_to_disk()
    _log.info("cyber_daily_refresh_complete")


async def _cyber_only_refresh():
    """Lightweight cyber-only refresh — runs every 2 hours to pick up breaking attack news."""
    _log.info("cyber_only_refresh_start")
    for slug in _CYBER_ALL_SLUGS:
        try:
            await asyncio.wait_for(_fetch_live_cyber_items(slug, force=True), timeout=90.0)
        except asyncio.TimeoutError:
            _log.warning(f"cyber_only_refresh_timeout slug={slug}")
        except Exception as exc:
            _log.warning(f"cyber_only_refresh_failed slug={slug}: {exc}")
    _save_cyber_cache_to_disk()
    _log.info("cyber_only_refresh_complete")


async def _enforcement_daily_refresh():
    """Pre-warm enforcement live cache for all regions — called by master daily refresh."""
    _log.info("enforcement_daily_refresh_start")
    for slug in _CYBER_ALL_SLUGS:
        try:
            await asyncio.wait_for(_fetch_live_enforcement_items(slug, force=True), timeout=90.0)
            _log.info(f"enforcement_daily_refresh_ok slug={slug}")
        except asyncio.TimeoutError:
            _log.warning(f"enforcement_daily_refresh_timeout slug={slug} — stale cache preserved")
        except Exception as exc:
            _log.warning(f"enforcement_daily_refresh_failed slug={slug}: {exc}")
    _save_enforcement_cache_to_disk()
    _log.info("enforcement_daily_refresh_complete")


async def _fatf_daily_refresh():
    """Re-run fatf_blacklist.py to fetch the latest FATF black/grey lists."""
    script = TOOLS_DIR / "fatf_blacklist.py"
    if not script.exists():
        _log.warning("fatf_blacklist.py not found — skipping FATF refresh")
        return
    _log.info("fatf_daily_refresh_start")
    try:
        proc = await asyncio.create_subprocess_exec(
            sys.executable, str(script),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(BASE_DIR),
        )
        _, stderr = await asyncio.wait_for(proc.communicate(), timeout=120)
        if proc.returncode != 0:
            _log.warning(f"fatf_daily_refresh non-zero exit: {stderr.decode(errors='replace')[-400:]}")
        else:
            _log.info("fatf_daily_refresh_ok")
    except asyncio.TimeoutError:
        _log.warning("fatf_daily_refresh timed out after 120s")
    except Exception as exc:
        _log.warning(f"fatf_daily_refresh_failed: {exc}")


async def _daily_briefing_refresh():
    """Re-run daily_update.py — 26+ Perplexity scans across all regions."""
    script = TOOLS_DIR / "daily_update.py"
    if not script.exists():
        _log.warning("daily_update.py not found — skipping daily briefing refresh")
        return
    _log.info("daily_briefing_refresh_start")
    try:
        env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(TOOLS_DIR), str(BASE_DIR / "shared")])}
        proc = await asyncio.create_subprocess_exec(
            sys.executable, str(script),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(BASE_DIR),
            env=env,
        )
        _, stderr = await asyncio.wait_for(proc.communicate(), timeout=600)
        if proc.returncode != 0:
            _log.warning(f"daily_briefing_refresh non-zero exit: {stderr.decode(errors='replace')[-400:]}")
        else:
            _log.info("daily_briefing_refresh_ok")
    except asyncio.TimeoutError:
        _log.warning("daily_briefing_refresh timed out after 600s")
    except Exception as exc:
        _log.warning(f"daily_briefing_refresh_failed: {exc}")


async def _world_daily_refresh():
    """Pre-warm world live regulatory news cache for all regions."""
    _log.info("world_daily_refresh_start")
    for slug in _CYBER_ALL_SLUGS:
        try:
            await asyncio.wait_for(_fetch_live_world_items(slug, force=True), timeout=90.0)
            _log.info(f"world_daily_refresh_ok slug={slug}")
        except asyncio.TimeoutError:
            _log.warning(f"world_daily_refresh_timeout slug={slug} — stale cache preserved")
        except Exception as exc:
            _log.warning(f"world_daily_refresh_failed slug={slug}: {exc}")
    _log.info("world_daily_refresh_complete")


async def _report_feeds_daily_refresh():
    """Pre-warm report-specific live news cache for all 28 report types."""
    _log.info("report_feeds_refresh_start")
    for rtype in list(REPORT_CONFIG.keys()):
        try:
            await asyncio.wait_for(_fetch_live_report_items(rtype, force=True), timeout=60.0)
            _log.info(f"report_feeds_refresh_ok type={rtype}")
        except asyncio.TimeoutError:
            _log.warning(f"report_feeds_refresh_timeout type={rtype} — stale cache preserved")
        except Exception as exc:
            _log.warning(f"report_feeds_refresh_failed type={rtype}: {exc}")
    _save_report_cache_to_disk()
    _log.info("report_feeds_refresh_complete")


async def _live_feeds_refresh():
    """12:00 and 19:00 refresh — world + cyber + all report live news."""
    _log.info("live_feeds_refresh_start")
    start = datetime.now()
    await _world_daily_refresh()
    await _cyber_daily_refresh()
    await _report_feeds_daily_refresh()
    elapsed = (datetime.now() - start).total_seconds()
    _log.info(f"live_feeds_refresh_complete elapsed={elapsed:.0f}s")


async def _send_daily_email_report():
    """Send daily intelligence briefing email via Resend API (improvement 7).
    Silently skips if RESEND_API_KEY is not set (backward-compatible)."""
    api_key = os.getenv("RESEND_API_KEY", "")
    if not api_key:
        return  # backward-compatible no-op

    email_to_raw = os.getenv("REPORT_EMAIL_TO", "")
    if not email_to_raw:
        _log.warning("send_daily_email: REPORT_EMAIL_TO not set — skipping")
        return

    recipients = [e.strip() for e in email_to_raw.split(",") if e.strip()]
    email_from = os.getenv("REPORT_EMAIL_FROM", "no-reply@govisk.com")
    portal_url = os.getenv("PORTAL_URL", "https://govisk-execcom-portal.onrender.com")
    today = datetime.now().strftime("%Y-%m-%d")
    subject = f"GovRisk ExecCom Daily Intelligence Report — {today}"

    # Build region summary rows from live cache
    _REGION_LABELS = {
        "uk": "UK", "north-america": "North America", "latin-america": "Latin America",
        "europe": "Europe", "asia-pacific": "Asia-Pacific", "africa": "Africa",
        "middle-east": "Middle East & MENA", "south-asia": "South Asia",
        "southeast-asia": "Southeast Asia", "eastern-europe": "Eastern Europe & CIS",
        "nordic-baltic": "Nordic & Baltic", "caribbean": "Caribbean & Offshore",
        "oceania": "Oceania & Pacific",
        "central-america": "Central America", "north-africa": "North Africa",
        "west-africa": "West Africa", "east-africa": "East Africa",
        "southern-africa": "Southern Africa", "central-africa": "Central Africa",
        "central-asia": "Central Asia", "caucasus": "Caucasus",
        "indian-ocean": "Indian Ocean Islands", "pacific-islands": "Pacific Islands",
    }
    rows_html = ""
    rows_text = ""
    for slug in _CYBER_ALL_SLUGS:
        label = _REGION_LABELS.get(slug, slug)
        world_items = _WORLD_LIVE_CACHE.get(slug, {}).get("items", [])
        red_count   = sum(1 for i in world_items if i.get("severity") == "RED")
        amber_count = sum(1 for i in world_items if i.get("severity") == "AMBER")
        risk_level  = "HIGH" if red_count >= 2 else ("MEDIUM" if red_count >= 1 or amber_count >= 2 else "LOW")
        color       = "#c0392b" if risk_level == "HIGH" else ("#e67e22" if risk_level == "MEDIUM" else "#27ae60")
        rows_html += (
            f"<tr><td style='padding:6px 12px;border-bottom:1px solid #2a3550'>{label}</td>"
            f"<td style='padding:6px 12px;border-bottom:1px solid #2a3550;text-align:center'>{len(world_items)}</td>"
            f"<td style='padding:6px 12px;border-bottom:1px solid #2a3550;text-align:center;"
            f"color:{color};font-weight:600'>{risk_level}</td>"
            f"<td style='padding:6px 12px;border-bottom:1px solid #2a3550;text-align:center'>{red_count}</td>"
            f"</tr>"
        )
        rows_text += f"  {label:<18} news:{len(world_items):>3}  risk:{risk_level:<6}  enforcement:{red_count}\n"

    html_body = f"""
<html><body style="background:#0a0f1e;color:#c8d8f0;font-family:'IBM Plex Sans',Arial,sans-serif;padding:32px">
<h1 style="color:#4a9eff;font-size:1.4rem;margin-bottom:4px">GovRisk ExecCom</h1>
<p style="color:#6b7fa8;font-size:0.85rem;margin-top:0">Daily Intelligence Report — {today}</p>
<table style="width:100%;border-collapse:collapse;margin:24px 0;font-size:0.9rem">
<thead><tr style="background:#1a3c6e;color:#c8d8f0">
  <th style="padding:8px 12px;text-align:left">Region</th>
  <th style="padding:8px 12px;text-align:center">News Items</th>
  <th style="padding:8px 12px;text-align:center">Risk Level</th>
  <th style="padding:8px 12px;text-align:center">Enforcement</th>
</tr></thead>
<tbody style="background:#0d1529">{rows_html}</tbody>
</table>
<p style="margin-top:24px">
  <a href="{portal_url}/world-report"
     style="background:#1a3c6e;color:#4a9eff;padding:10px 20px;border-radius:4px;text-decoration:none;font-size:0.9rem">
    View Full Report →
  </a>
</p>
<p style="color:#3a4a6a;font-size:0.75rem;margin-top:32px">
  GovRisk ExecCom Intelligence Portal · This email was sent to you as a configured report recipient.
</p>
</body></html>"""

    text_body = (
        f"GovRisk ExecCom Daily Intelligence Report — {today}\n\n"
        f"{'Region':<18} {'News':>5}  {'Risk':<6}  Enforcement\n"
        f"{'-'*52}\n{rows_text}\n"
        f"View full report: {portal_url}/world-report\n"
    )

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "from": email_from,
                    "to": recipients,
                    "subject": subject,
                    "text": text_body,
                    "html": html_body,
                },
            )
        if resp.status_code in (200, 201):
            _log.info(f"daily_email_sent recipients={len(recipients)}")
            _audit.log("email.daily_report_sent", recipients=recipients, date=today)
        else:
            _log.warning(f"daily_email_failed status={resp.status_code} body={resp.text[:300]}")
    except Exception as exc:
        _log.warning(f"daily_email_exception: {exc}")


async def _save_daily_snapshot():
    """Save a snapshot of key metrics after a full refresh (improvement 5 — change detection)."""
    try:
        # Load FATF data for counts
        fatf_path = TMP_DIR / "fatf_blacklist.json"
        fatf_blacklist_count = 0
        fatf_greylist_count = 0
        if fatf_path.exists():
            with open(fatf_path, encoding="utf-8") as f:
                fatf_data = json.load(f)
            fatf_blacklist_count = len(fatf_data.get("black_list", []))
            fatf_greylist_count = len(fatf_data.get("grey_list", []))

        # Collect region metrics from live caches
        regions = {}
        for slug in _CYBER_ALL_SLUGS:
            world_items = _WORLD_LIVE_CACHE.get(slug, {}).get("items", [])
            cyber_items = _CYBER_LIVE_CACHE.get(slug, {}).get("items", [])
            high_risk_count = sum(1 for i in world_items if i.get("severity") == "RED")
            enforcement_count = sum(1 for i in world_items if i.get("type") == "Enforcement")
            regions[slug] = {
                "news_count": len(world_items),
                "high_risk_count": high_risk_count,
                "enforcement_count": enforcement_count,
            }

        snapshot = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "fatf_blacklist_count": fatf_blacklist_count,
            "fatf_greylist_count": fatf_greylist_count,
            "regions": regions,
        }

        snapshot_path = TMP_DIR / "daily_snapshot.json"
        prev_path = TMP_DIR / "daily_snapshot_prev.json"

        # Rotate: current → prev, new → current
        if snapshot_path.exists():
            import shutil
            shutil.copy2(str(snapshot_path), str(prev_path))

        with open(snapshot_path, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=2)

        _log.info("daily_snapshot_saved", extra={"date": snapshot["date"]})
    except Exception as exc:
        _log.warning(f"daily_snapshot_save_failed: {exc}")


async def _daily_all_refresh():
    """06:00 full refresh — FATF + world + cyber + all report feeds + daily briefing.
    Order: FATF → world → cyber → report feeds → daily briefing.
    Staggered to avoid Perplexity rate limits.
    """
    _log.info("daily_all_refresh_start")
    start = datetime.now()
    # 1. FATF blacklist — web scrape, no Perplexity
    await _fatf_daily_refresh()
    # 2. World Report live regulatory news — 6 sequential Perplexity calls
    await _world_daily_refresh()
    # 3. Cyber live hack news — 6 sequential Perplexity calls
    await _cyber_daily_refresh()
    # 3b. Regional enforcement actions — 6 sequential Perplexity calls
    await _enforcement_daily_refresh()
    # 3c. AI banking-fraud latest cases — 1 call, persisted to the Data Caucus
    try:
        await asyncio.wait_for(_fetch_live_ai_fraud_items(force=True), timeout=90.0)
        _log.info("aifraud_daily_refresh_ok")
    except Exception as exc:
        _log.warning(f"aifraud_daily_refresh_failed: {exc}")
    # 3c-ii. Discover NEW AI-fraud METHODS/typologies → grow the catalogue the
    # cyber report renders + feed the Data Caucus brain (report correctness).
    try:
        new_methods = await asyncio.wait_for(_discover_ai_fraud_methods(), timeout=90.0)
        _log.info(f"aifraud_method_discovery_ok new={len(new_methods)}")
    except Exception as exc:
        _log.warning(f"aifraud_method_discovery_failed: {exc}")
    # 4. All 28 report-type feeds — sequential Perplexity calls
    await _report_feeds_daily_refresh()
    # 4b. Live regulatory control-framework updates per region (all 23) → Caucus
    try:
        await _controls_daily_refresh()
        _log.info("controls_daily_refresh_ok")
    except Exception as exc:
        _log.warning(f"controls_daily_refresh_failed: {exc}")
    # 4c. Top listed companies + new stock-exchange listings per region (all 23)
    try:
        await _top_companies_daily_refresh()
        _log.info("top_companies_daily_refresh_ok")
    except Exception as exc:
        _log.warning(f"top_companies_daily_refresh_failed: {exc}")
    # 5. Daily regulatory briefing — 26+ parallel Perplexity calls
    await _daily_briefing_refresh()
    elapsed = (datetime.now() - start).total_seconds()
    _log.info(f"daily_all_refresh_complete elapsed={elapsed:.0f}s")
    # 6. Save metrics snapshot for change detection / trend arrows (improvement 5)
    await _save_daily_snapshot()
    # 7. Send daily email report if RESEND_API_KEY is configured (improvement 7)
    await _send_daily_email_report()


# Schedule: (hour, minute, mode)
#   "full"        = FATF + world + cyber + report feeds + briefing  (3×/day)
#   "cyber_only"  = cyber feeds only, lightweight, picks up breaking attack news (8×/day)
#
# 02:00 cyber_only  |  04:00 cyber_only  |  06:00 full
# 08:00 cyber_only  |  10:00 cyber_only  |  12:00 full
# 14:00 cyber_only  |  16:00 cyber_only  |  18:00 full
# 20:00 cyber_only  |  22:00 cyber_only
_REFRESH_SCHEDULE = [
    (2,  0, "cyber_only"), (4,  0, "cyber_only"),
    (6,  0, "full"),
    (8,  0, "cyber_only"), (10, 0, "cyber_only"),
    (12, 0, "full"),
    (14, 0, "cyber_only"), (16, 0, "cyber_only"),
    (18, 0, "full"),
    (20, 0, "cyber_only"), (22, 0, "cyber_only"),
]


async def _notify_scheduler_failure(failures: int, error: Exception) -> None:
    """POST an alert to every configured notification channel (SRE-3).

    Env vars (set any/all in Render dashboard):
      NTFY_WEBHOOK_URL    → https://ntfy.sh/<topic>          (free, no account)
      DISCORD_WEBHOOK_URL → https://discord.com/api/webhooks/...
      SLACK_WEBHOOK_URL   → https://hooks.slack.com/services/...

    Silently skips any channel whose env var is not set.
    """
    service = os.getenv("RENDER_SERVICE_NAME", "govisk-execcom-portal")
    plain = (
        f"GovRisk ExecCom scheduler failure (attempt {failures}) | "
        f"{type(error).__name__}: {error} | {service}"
    )

    async def _post(url: str) -> None:
        if not url:
            return
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                if "discord.com" in url:
                    await client.post(url, json={"content": f"\U0001F6A8 {plain}"})
                elif "ntfy.sh" in url:
                    await client.post(
                        url,
                        content=plain.encode(),
                        headers={"Title": "Scheduler failure", "Priority": "urgent", "Tags": "rotating_light"},
                    )
                else:  # Slack / generic
                    await client.post(url, json={"text": f":rotating_light: {plain}"})
        except Exception:
            pass  # webhook failure must never crash the scheduler loop

    await _post(os.getenv("NTFY_WEBHOOK_URL", ""))
    await _post(os.getenv("DISCORD_WEBHOOK_URL", ""))
    await _post(os.getenv("SLACK_WEBHOOK_URL", ""))


async def _daily_refresh_loop():
    """Background loop: full refresh 3×/day + cyber-only refresh every 2 hours.
    Wraps each refresh in try/except with exponential backoff (SRE-3).
    """
    _BACKOFF = [60, 120, 300, 600]  # 1 min, 2 min, 5 min, 10 min
    _failures = 0

    while True:
        now = datetime.now()
        next_dt = None
        next_mode = "full"
        for hour, minute, mode in _REFRESH_SCHEDULE:
            candidate = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if candidate <= now:
                candidate += timedelta(days=1)
            if next_dt is None or candidate < next_dt:
                next_dt = candidate
                next_mode = mode
        wait_seconds = (next_dt - now).total_seconds()
        _log.info(
            f"feed_refresh_loop next_run={next_dt.strftime('%Y-%m-%d %H:%M')} "
            f"mode={next_mode} sleeping={wait_seconds:.0f}s"
        )
        await asyncio.sleep(wait_seconds)
        try:
            if next_mode == "full":
                await _daily_all_refresh()
            elif next_mode == "cyber_only":
                await _cyber_only_refresh()
            else:
                await _live_feeds_refresh()
            _failures = 0  # reset on success
            global _SCHEDULER_LAST_SUCCESS
            _SCHEDULER_LAST_SUCCESS = time.time()  # SRE-3: heartbeat
        except Exception as exc:
            _failures += 1
            backoff = _BACKOFF[min(_failures - 1, len(_BACKOFF) - 1)]
            _log.error(
                f"refresh_loop_error failure={_failures} backoff={backoff}s error={exc!r}",
                exc_info=True,
            )
            if _failures >= 3:  # SRE-3: alert after 3 consecutive failures
                _safe_task(_notify_scheduler_failure(_failures, exc), name="scheduler_alert")
            await asyncio.sleep(backoff)


def _mirror_corpus_to_caucus() -> int:
    """Copy already-ingested corpus items (Intelligence + Audit) into the Data
    Caucus so it stays populated from the twice-daily job. Uses only free, local
    DB reads — no paid API calls. Returns the number of NEW caucus rows added.
    Caucus dedup (content hash) makes repeated mirroring safe/idempotent."""
    added = 0
    try:
        import caucus_db
    except Exception as exc:
        _log.warning(f"caucus_mirror_import_failed: {exc}")
        return 0

    # Intelligence corpus → caucus
    try:
        from intel_corpus_db import get_intel_db
        idb = get_intel_db()
        readers = (
            ("sanctions",         lambda: idb.search_sanctions(limit=1000)),
            ("cisa-kev",          lambda: idb.search_kev(limit=1000)),
            ("ico",               lambda: idb.search_ico(limit=1000)),
            ("fca-policy",        lambda: idb.search_fca_policy(limit=1000)),
            ("fca-register",      lambda: idb.search_fca_register(limit=1000)),
            ("regulatory-action", lambda: idb.search_regulatory_actions(limit=1000)),
            ("aml",               lambda: idb.search_aml(limit=1000)),
        )
        for src, fn in readers:
            try:
                rows = fn() or []
                added += caucus_db.save_items(rows, "intel", "")
            except Exception as exc:
                _log.warning(f"caucus_mirror_intel_{src}_failed: {exc}")
    except Exception as exc:
        _log.warning(f"caucus_mirror_intel_failed: {exc}")

    # Audit corpus → caucus
    try:
        from audit_corpus_db import AuditCorpusDB
        adb = AuditCorpusDB()
        rows = adb.search(limit=2000) or []
        added += caucus_db.save_items(rows, "audit", "")
    except Exception as exc:
        _log.warning(f"caucus_mirror_audit_failed: {exc}")

    return added


async def _corpus_auto_refresh():
    """Run all Intel Corpus scrapers + Regional scrapers twice daily (06:00 + 18:00 UTC).
    Logs a snapshot record for each source and records any errors to the platform error log.
    """
    _log.info("corpus_auto_refresh_start")
    start = datetime.now()
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from corpus.intel_scraper_runner import run_all as _run_all_intel
        from corpus.regional.runner      import run_all_regions as _run_regional
        from ingest_snapshot_store       import record_ingest, record_error

        # Intelligence corpus (Sanctions, CISA, ICO, FCA, GLEIF, Basel)
        try:
            results = await _run_all_intel(limit=2000)
            total = sum(v for v in results.values() if v >= 0)
            for src, n in results.items():
                record_ingest(src, n if n >= 0 else 0,
                              status="success" if n >= 0 else "error",
                              error="" if n >= 0 else f"{src} returned {n}")
            _log.info(f"corpus_auto_refresh_intel total={total}")
        except Exception as exc:
            record_error("scraper", "INTEL_CORPUS", str(exc), severity="ERROR", auto=True)
            _log.error(f"corpus_auto_refresh_intel_failed: {exc}")

        # Regional regulatory scrapers
        try:
            n = await _run_regional(limit=500)
            record_ingest("regional", n, status="success")
            _log.info(f"corpus_auto_refresh_regional total={n}")
        except Exception as exc:
            record_error("scraper", "REGIONAL_CORPUS", str(exc), severity="ERROR", auto=True)
            _log.error(f"corpus_auto_refresh_regional_failed: {exc}")

        # Audit Intelligence corpus — previously only ran on manual trigger, so it
        # was always empty. Include it in the twice-daily refresh.
        try:
            from corpus.audit_scraper import run_all as _run_all_audit
            audit_results = await _run_all_audit(limit=1000)
            audit_total = sum(v for v in audit_results.values() if v >= 0)
            for src, cnt in audit_results.items():
                record_ingest(f"audit:{src}", cnt if cnt >= 0 else 0,
                              status="success" if cnt >= 0 else "error")
            _log.info(f"corpus_auto_refresh_audit total={audit_total}")
        except Exception as exc:
            record_error("scraper", "AUDIT_CORPUS", str(exc), severity="ERROR", auto=True)
            _log.error(f"corpus_auto_refresh_audit_failed: {exc}")

        # Data Caucus — mirror the freshly-ingested (free) corpus items into the
        # searchable Data Caucus so it also fills on the twice-daily job, not only
        # when a user runs a paid scan. Dedup is handled by the caucus content hash,
        # so re-mirroring the same items is a no-op.
        try:
            caucus_added = await asyncio.to_thread(_mirror_corpus_to_caucus)
            record_ingest("caucus:corpus-mirror", caucus_added, status="success")
            _log.info(f"corpus_auto_refresh_caucus added={caucus_added}")
        except Exception as exc:
            record_error("scraper", "DATA_CAUCUS", str(exc), severity="ERROR", auto=True)
            _log.error(f"corpus_auto_refresh_caucus_failed: {exc}")

    except ImportError as exc:
        _log.warning(f"corpus_auto_refresh_import_failed: {exc}")

    elapsed = (datetime.now() - start).total_seconds()
    _log.info(f"corpus_auto_refresh_complete elapsed={elapsed:.0f}s")


_CORPUS_REFRESH_HOURS = {6, 18}  # 06:00 and 18:00 UTC


async def _corpus_refresh_loop():
    """Background loop: auto-refresh Intel + Regional corpus twice daily, plus an
    immediate ingest on startup when the corpus is empty.

    The corpus DB lives on ephemeral container storage, so every deploy/restart
    wipes it — previously it then sat empty until the next 06:00/18:00 UTC run
    (hours of an empty Intelligence/Audit corpus). Now we repopulate on boot."""
    try:
        # Check EACH feed that powers a portal panel, not an aggregate total.
        # intel_db.stats()["total"] is the SUM of all 9 intel tables, so a single
        # populated table (e.g. sanctions) made the old gate treat the whole
        # corpus as "populated" and skip the boot ingest — leaving any feed whose
        # scraper had been failing (Cyber/CISA, ICO, GLEIF, AML, Audit, …)
        # permanently empty with "No records found". Per-feed checking means the
        # ingest self-heals whenever ANY panel is empty.
        empty_feeds: list[str] = []

        intel_db = _get_intel_db()
        if intel_db is None:
            empty_feeds.append("intel:unavailable")
        else:
            istats = intel_db.stats()
            # keys as returned by IntelCorpusDB.stats() (one per portal panel)
            for feed in ("sanctions", "cisa_kev", "ico_actions", "fca_policies",
                         "fca_enforcement", "fca_firms", "gleif_entities",
                         "aml_countries", "regulatory_actions"):
                if int(istats.get(feed, 0) or 0) == 0:
                    empty_feeds.append(feed)

        audit_db = _get_audit_db()
        if audit_db is None or int(audit_db.stats().get("total", 0) or 0) == 0:
            empty_feeds.append("audit")

        if empty_feeds:
            _log.info(f"corpus_refresh_startup: running initial ingest — empty feeds: {empty_feeds}")
            await _corpus_auto_refresh()
        else:
            _log.info("corpus_refresh_startup: all corpora populated, skipping initial ingest")
    except Exception as exc:
        _log.error(f"corpus_refresh_startup_error: {exc}", exc_info=True)

    while True:
        now = datetime.utcnow()
        # Find next 06:00 or 18:00 UTC
        candidates = []
        for h in _CORPUS_REFRESH_HOURS:
            cand = now.replace(hour=h, minute=5, second=0, microsecond=0)
            if cand <= now:
                cand += timedelta(days=1)
            candidates.append(cand)
        next_run = min(candidates)
        wait = (next_run - now).total_seconds()
        _log.info(f"corpus_refresh_loop next_run={next_run.strftime('%Y-%m-%d %H:%M')} sleeping={wait:.0f}s")
        await asyncio.sleep(wait)
        try:
            await _corpus_auto_refresh()
        except Exception as exc:
            _log.error(f"corpus_refresh_loop_error: {exc}", exc_info=True)


def _load_world_cache_from_disk():
    """Restore world live regulatory news from disk on startup."""
    if not _WORLD_LIVE_CACHE_PATH.exists():
        return
    try:
        with open(_WORLD_LIVE_CACHE_PATH, encoding="utf-8") as f:
            saved = json.load(f)
        for slug, entry in saved.items():
            saved_at = datetime.fromisoformat(entry["saved_at"])
            expires  = saved_at.timestamp() + 90000
            if expires > time.time():
                _WORLD_LIVE_CACHE[slug] = {"expires": expires, "items": entry["items"]}
        _log.info("world_cache_loaded_from_disk", extra={"slugs": list(_WORLD_LIVE_CACHE.keys())})
    except Exception as exc:
        _log.warning(f"world_cache_disk_load_failed: {exc}")


@asynccontextmanager
async def _lifespan(app_: "FastAPI"):  # noqa: F821
    _log.info(f"govisk_startup: BASE_DIR={BASE_DIR} PORTAL_DIR={PORTAL_DIR} ALLOWED_ORIGINS={_ALLOWED_ORIGINS}")
    # Remove any stale SQLite WAL artifacts (*.db-wal / *.db-shm) left on the
    # Azure Files /data mount by a previous WAL-enabled build. Opening a DB that
    # still has a -wal file makes SQLite try to checkpoint it over SMB, which
    # hangs. Deleting them lets the DB open cleanly at the last committed state.
    try:
        import glob as _glob
        for _base in {str(TMP_DIR.parent), str(_DATA_DIR), "/data"}:
            for _ext in ("*.db-wal", "*.db-shm", "*.sqlite-wal", "*.sqlite-shm"):
                for _p in _glob.glob(f"{_base}/**/{_ext}", recursive=True):
                    try:
                        os.remove(_p); _log.info(f"removed_stale_wal: {_p}")
                    except Exception:
                        pass
    except Exception as _wal_exc:
        _log.warning(f"stale_wal_cleanup_failed: {_wal_exc}")
    _sessions_load()         # CC-6: restore persisted sessions so users aren't logged out on restart
    _login_failures_load()   # BA-1: restore lockouts so a redeploy doesn't bypass brute-force protection
    _login_history_load()    # SEC: restore per-user IP/UA history for anomaly detection
    _report_registry_load()  # RLS-1: restore report ownership so access scoping survives restarts
    _fatf_bootstrap()               # Always have FATF data — writes baseline if missing, warms cache
    _load_cyber_cache_from_disk()
    _load_world_cache_from_disk()
    _load_report_cache_from_disk()
    _load_enforcement_cache_from_disk()

    # Seed curated regulatory controls & blueprints (all bodies, all 23 regions)
    # into the Data Caucus — no API cost, idempotent (content-hash dedup).
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from regional_controls_seed import seed_into_caucus as _seed_controls
        _n = _seed_controls()
        _log.info(f"caucus_controls_seed: {_n} regional control/blueprint rows added")
    except Exception as _sc_exc:
        _log.warning(f"caucus_controls_seed_failed: {_sc_exc}")

    # GDPR retention enforcement on startup — purge report drafts older than 90 days (CC-3)
    try:
        _shared_path = Path(__file__).parent.parent / "shared"
        sys.path.insert(0, str(_shared_path))
        from gdpr import retention as _gdpr_retention
        _deleted = _gdpr_retention.enforce(TMP_DIR, "report_draft")
        if _deleted:
            _log.info(f"gdpr_retention_enforced deleted={len(_deleted)} files")
    except Exception as exc:
        _log.warning(f"gdpr_retention_enforce_failed: {exc}")

    # Missed-run recovery: if daily briefing is stale (>8 hours old) or absent,
    # refresh — but DELAYED, so the app becomes responsive to requests first. The
    # full refresh is heavy (many feeds x 23 regions); firing it at startup
    # starved the event loop and caused ingress 'stream timeout'. Run it ~2 min
    # after boot instead.
    _briefing_path = TMP_DIR / "daily_intelligence.json"
    if not _briefing_path.exists() or (time.time() - _briefing_path.stat().st_mtime > 8 * 3600):
        async def _delayed_recovery():
            await asyncio.sleep(120)
            await _daily_all_refresh()
        _log.info("missed_run_recovery: briefing stale/missing — scheduling refresh in 120s")
        _safe_task(_delayed_recovery(), name="missed_run_recovery")

    refresh_task  = asyncio.create_task(_daily_refresh_loop())
    corpus_task   = asyncio.create_task(_corpus_refresh_loop())
    _log.info("feed_refresh_loop_started schedule=06:00_full,12:00_full,18:00_full")
    _log.info("corpus_refresh_loop_started schedule=06:05_UTC,18:05_UTC")
    yield
    for task in (refresh_task, corpus_task):
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


app = FastAPI(title="GovRisk ExecCom", version="1.0.0", lifespan=_lifespan)

# Tighten CORS — read allowed origins from env (comma-separated).
# Default includes both Render URLs (single/double-c) so the portal works without env config.
_ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "ALLOWED_ORIGINS",
        "https://govisk-execom-portal.onrender.com,"
        "https://govisk-execcom-portal.onrender.com,"
        "http://localhost:8080,http://localhost:3000",
    ).split(",")
    if o.strip()
]

app.add_middleware(SecurityMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.mount("/assets", StaticFiles(directory=str(PORTAL_DIR / "assets")), name="assets")

# ── PWA manifest and service worker (improvement 8) ──────────────────────────

@app.get("/manifest.json")
async def serve_manifest():
    """Serve the PWA web app manifest."""
    p = PORTAL_DIR / "manifest.json"
    if p.exists():
        return Response(
            content=p.read_text(encoding="utf-8"),
            media_type="application/manifest+json",
        )
    raise HTTPException(status_code=404, detail="manifest.json not found")


@app.get("/sw.js")
async def serve_service_worker():
    """Serve the PWA service worker with correct headers."""
    p = PORTAL_DIR / "sw.js"
    if p.exists():
        return Response(
            content=p.read_text(encoding="utf-8"),
            media_type="application/javascript",
            headers={"Service-Worker-Allowed": "/"},
        )
    raise HTTPException(status_code=404, detail="sw.js not found")


# ── Auth endpoints (public) ───────────────────────────────────────────────────

@app.get("/login", response_class=HTMLResponse)
async def serve_login():
    return _serve_html("login.html")


@app.post("/api/auth/login")
async def auth_login(request: Request, response: Response, body: dict = Body(...)):
    ip       = _get_client_ip(request)
    username = str(body.get("username", ""))[:128]
    password = str(body.get("password", ""))[:256]

    if not _load_user_registry():
        raise HTTPException(status_code=503, detail="Portal auth not configured — set PORTAL_PASSWORD or PORTAL_USERS env var")

    # SOC 2 CC6.6 — Brute-force lockout: 5 failures → 15-minute block per IP
    now = time.time()
    _LOGIN_FAILURES[ip] = [t for t in _LOGIN_FAILURES[ip] if now - t < _LOGIN_LOCKOUT_SECS]
    if len(_LOGIN_FAILURES[ip]) >= _LOGIN_MAX_ATTEMPTS:
        _audit.log("login.blocked", ip=ip, username=username, reason="lockout")
        raise HTTPException(
            status_code=429,
            detail=f"Too many failed attempts. Try again in {_LOGIN_LOCKOUT_SECS // 60} minutes.",
        )

    if not _check_credentials(username, password):
        _LOGIN_FAILURES[ip].append(now)
        _audit.log("login.failed", ip=ip, username=username,
                   attempts=len(_LOGIN_FAILURES[ip]), max=_LOGIN_MAX_ATTEMPTS)
        _login_failures_save()  # BA-1: persist so lockout survives restart
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # TOTP second factor — only enforced when PORTAL_TOTP_SECRET is configured (improvement 3)
    totp_secret = os.getenv("PORTAL_TOTP_SECRET", "")
    if totp_secret and _PYOTP_AVAILABLE:
        totp_code = str(body.get("totp_code", "")).strip()
        if not totp_code:
            _LOGIN_FAILURES[ip].append(now)
            _login_failures_save()
            _audit.log("login.totp_missing", ip=ip, username=username)
            raise HTTPException(status_code=401, detail="TOTP code required")
        try:
            totp_valid = pyotp.TOTP(totp_secret).verify(totp_code, valid_window=1)
        except Exception:
            totp_valid = False
        if not totp_valid:
            _LOGIN_FAILURES[ip].append(now)
            _login_failures_save()
            _audit.log("login.totp_failed", ip=ip, username=username)
            raise HTTPException(status_code=401, detail="Invalid TOTP code")

    # Success — clear failure counter, create session with role (CC-4)
    _LOGIN_FAILURES.pop(ip, None)
    _login_failures_save()  # BA-1: persist cleared state

    # Login anomaly detection — alert on new IP or new browser family
    ua = request.headers.get("user-agent", "")
    prev = _LOGIN_HISTORY.get(username, {})
    prev_ip = prev.get("ip", "")
    prev_ua = prev.get("ua", "")
    if prev_ip and (prev_ip != ip or _ua_family(prev_ua) != _ua_family(ua)):
        _audit.log("login.new_device", ip=ip, username=username,
                   prev_ip=prev_ip, severity="HIGH")
        _send_login_alert(username, prev_ip, ip, prev_ua, ua)
    _LOGIN_HISTORY[username] = {"ip": ip, "ua": ua, "ts": time.time()}
    _login_history_save()

    # Session rotation — revoke all existing sessions for this user (improvement 1)
    # Prevents session fixation attacks
    for tok in list(_SESSIONS.keys()):
        if _SESSIONS[tok].get("username") == username:
            _SESSIONS.pop(tok, None)

    token = secrets.token_hex(32)
    registry = _load_user_registry()
    role = registry.get(username, {}).get("role", "analyst")
    _SESSIONS[token] = {"username": username, "ip": ip, "created": now, "role": role}
    _sessions_save()  # CC-6: persist to disk
    _audit.log("login.success", ip=ip, username=username, role=role)

    # Use secure=True only on HTTPS. Render.com sets X-Forwarded-Proto; local
    # dev runs over plain HTTP so the cookie must be sent without Secure flag.
    proto = request.headers.get("x-forwarded-proto", request.url.scheme)
    _cookie_secure = proto == "https"
    response.set_cookie(
        key=_SESSION_COOKIE, value=token, httponly=True, secure=_cookie_secure,
        samesite="strict", max_age=_SESSION_MAX_AGE, path="/",
    )
    return {"status": "ok", "redirect": "/portal"}


@app.post("/api/auth/logout")
async def auth_logout(request: Request, response: Response):
    token = request.cookies.get(_SESSION_COOKIE)
    if token and token in _SESSIONS:
        sess = _SESSIONS.pop(token)
        ip = _get_client_ip(request)
        _audit.log("logout", ip=ip, username=sess.get("username", "unknown"))
    elif token:
        _SESSIONS.pop(token, None)
    _sessions_save()  # CC-6: persist session removal
    response.delete_cookie(_SESSION_COOKIE, path="/")
    return {"status": "ok"}


# ── Admin: bcrypt password hashing (improvement 2) ───────────────────────────

@app.post("/api/admin/hash-password")
async def admin_hash_password(
    body: dict = Body(...),
    user: str = Depends(_get_session_user),
):
    """Generate a bcrypt hash for a plain-text password.
    Requires admin role. Store the hash in PORTAL_USERS instead of plain text."""
    registry = _load_user_registry()
    role = registry.get(user, {}).get("role", "analyst")
    if role != "admin":
        _audit.log("admin.hash_password.denied", user=user, reason="not admin")
        raise HTTPException(status_code=403, detail="Admin role required")
    if not _BCRYPT_AVAILABLE:
        raise HTTPException(status_code=503, detail="bcrypt not installed — add it to requirements.txt")
    plain = str(body.get("password", ""))
    if not plain:
        raise HTTPException(status_code=400, detail="password is required")
    hashed = _bcrypt.hashpw(plain.encode(), _bcrypt.gensalt()).decode()
    _audit.log("admin.hash_password", user=user)
    return {"hash": hashed}


# ── Admin: TOTP setup (improvement 3) ────────────────────────────────────────

@app.get("/api/admin/totp-setup")
async def admin_totp_setup(user: str = Depends(_get_session_user)):
    """Generate a new TOTP secret and provisioning URI.
    Requires admin role. Copy the secret into PORTAL_TOTP_SECRET env var on Render."""
    registry = _load_user_registry()
    role = registry.get(user, {}).get("role", "analyst")
    if role != "admin":
        _audit.log("admin.totp_setup.denied", user=user, reason="not admin")
        raise HTTPException(status_code=403, detail="Admin role required")
    if not _PYOTP_AVAILABLE:
        raise HTTPException(status_code=503, detail="pyotp not installed — add it to requirements.txt")
    secret = pyotp.random_base32()
    totp = pyotp.TOTP(secret)
    uri = totp.provisioning_uri("govisk@execcom", issuer_name="GovRisk ExecCom")
    _audit.log("admin.totp_setup", user=user)
    return {
        "secret": secret,
        "uri": uri,
        "instructions": (
            "1. Scan the URI with an authenticator app (e.g. Google Authenticator, Authy). "
            "2. Set PORTAL_TOTP_SECRET=" + secret + " in Render dashboard. "
            "3. All subsequent logins will require a TOTP code."
        ),
    }


REPORT_CONFIG = {
    "cass_health_check":         {"prefix": "cass_hc",      "script": "generate_cass_health_check.py",         "label": "CASS Health Check"},
    "cass_resolution_pack":      {"prefix": "cass_rp",      "script": "generate_cass_resolution_pack.py",      "label": "CASS Resolution Pack"},
    "client_money_segregation":  {"prefix": "cms_audit",    "script": "generate_client_money_segregation.py",  "label": "Client Money Segregation Audit"},
    "cass_breach_log":           {"prefix": "cass_bl",      "script": "generate_cass_breach_log.py",           "label": "CASS Breach Log & Remediation"},
    "cass_oversight":            {"prefix": "coof",         "script": "generate_cass_oversight.py",            "label": "CASS Oversight (COOF)"},
    "threat_intelligence":       {"prefix": "threat_intel", "script": "generate_threat_intelligence_banking.py","label": "Threat Intelligence — Banking"},
    "cyber_threat_assessment":   {"prefix": "cyber_ta",     "script": "generate_cyber_threat_assessment.py",   "label": "Cyber Threat Assessment"},
    "fca_incident_response":     {"prefix": "fca_ir",       "script": "generate_fca_incident_response.py",     "label": "FCA Incident Response"},
    "due_diligence":             {"prefix": "dd",           "script": "generate_due_diligence.py",             "label": "Due Diligence"},
    "country_risk":              {"prefix": "country_risk", "script": "generate_country_risk.py",              "label": "Country Risk"},
    "executive_protection":      {"prefix": "exec_prot",    "script": "generate_executive_protection.py",      "label": "Executive Protection (SM&CR)"},
    "physical_security_audit":   {"prefix": "phys_audit",   "script": "generate_physical_security_audit.py",   "label": "Physical Security Audit"},
    "grc_report":                {"prefix": "grc",          "script": "generate_grc_report.py",                "label": "GRC Intelligence Report"},
    "blacklist_report":          {"prefix": "blacklist",    "script": "generate_blacklist_report.py",           "label": "FATF Blacklist Intelligence Report"},
    # ── Quantum Computing Reports ─────────────────────────────────────────────
    "pqc_readiness":             {"prefix": "pqc",          "script": "generate_pqc_readiness.py",             "label": "Post-Quantum Cryptography Readiness"},
    "quantum_threat_briefing":   {"prefix": "qtb",          "script": "generate_quantum_threat_briefing.py",   "label": "Quantum Threat Briefing"},
    "quantum_risk_stress_test":  {"prefix": "qrst",         "script": "generate_quantum_risk_stress_test.py",  "label": "Quantum Risk Stress Test"},
    # ── GRC Panel reports (all 18 point to universal generate_grc_panel.py)
    "gc_policy_governance":    {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Policy Governance"},
    "gc_risk_operations":      {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Risk Operations"},
    "gc_incident_oversight":   {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Incident Oversight"},
    "gc_risk_intelligence":    {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Risk Intelligence"},
    "gc_control_monitoring":   {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Control Monitoring"},
    "gc_control_automation":   {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Control Automation"},
    "idr_access_governance":   {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Access Governance"},
    "idr_privileged_oversight":{"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Privileged Access Management"},
    "idr_third_party_risk":    {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Third-Party Risk"},
    "idr_operational_risk":    {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Operational Risk"},
    "idr_data_governance":     {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Data Governance"},
    "idr_regulatory_risk":     {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Regulatory Risk"},
    "grc_enterprise_risk":     {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Enterprise Risk Management"},
    "grc_compliance_mgmt":     {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Compliance Management"},
    "grc_policy_management":   {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Policy Management"},
    "grc_third_party_oversight":{"prefix": "grc_panel","script": "generate_grc_panel.py", "label": "Third-Party Oversight"},
    "grc_awareness_training":  {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Security Awareness & Training"},
    "grc_executive_reporting": {"prefix": "grc_panel", "script": "generate_grc_panel.py", "label": "Executive Reporting"},
}


def _serve_html(name: str) -> HTMLResponse:
    path = PORTAL_DIR / name
    if path.exists():
        return HTMLResponse(content=path.read_text(encoding="utf-8"))
    return HTMLResponse(f"<h1>{name} not found</h1>", status_code=404)


@app.exception_handler(404)
async def _404_handler(request: Request, _exc):
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": "Not found"}, status_code=404)
    path = PORTAL_DIR / "404.html"
    if path.exists():
        return HTMLResponse(content=path.read_text(encoding="utf-8"), status_code=404)
    return HTMLResponse("<h1>404 — Page not found</h1>", status_code=404)


@app.get("/", response_class=HTMLResponse)
async def serve_home(request: Request):
    if _resolve_session(request.cookies.get(_SESSION_COOKIE)):
        return RedirectResponse(url="/portal", status_code=302)
    return _serve_html("home.html")


@app.get("/portal", response_class=HTMLResponse)
async def serve_portal(request: Request):
    if not _resolve_session(request.cookies.get(_SESSION_COOKIE)):
        return RedirectResponse(url="/login?next=/portal", status_code=302)
    return _serve_html("index.html")


@app.get("/about", response_class=HTMLResponse)
async def serve_about():
    return _serve_html("about.html")


@app.get("/services", response_class=HTMLResponse)
async def serve_services():
    return _serve_html("services.html")


@app.get("/case-studies", response_class=HTMLResponse)
async def serve_case_studies():
    return _serve_html("case-studies.html")


@app.get("/contact", response_class=HTMLResponse)
async def serve_contact():
    return _serve_html("contact.html")


@app.get("/request-demo", response_class=HTMLResponse)
async def serve_request_demo():
    return _serve_html("request-demo.html")


@app.get("/health")
async def health_check():
    """Readiness probe — returns 503 when briefing data is critically stale (SRE-4)."""
    _briefing_path = TMP_DIR / "daily_intelligence.json"
    briefing_age_h: float | None = None
    briefing_ok = True  # default OK if file doesn't exist yet (first deploy)

    if _briefing_path.exists():
        age_secs = time.time() - _briefing_path.stat().st_mtime
        briefing_age_h = round(age_secs / 3600, 1)
        # Stale only if we've had data before but it's >26 hours old
        briefing_ok = age_secs < 26 * 3600

    storage_ok = TMP_DIR.exists() and os.access(TMP_DIR, os.W_OK)

    # SRE-3: Scheduler heartbeat — flag as stale if last success >28 hours ago
    scheduler_last_h: float | None = None
    scheduler_ok = True
    if _SCHEDULER_LAST_SUCCESS > 0:
        scheduler_last_h = round((time.time() - _SCHEDULER_LAST_SUCCESS) / 3600, 1)
        scheduler_ok = scheduler_last_h < 28  # allow one missed run before flagging

    overall_ok = briefing_ok and storage_ok and scheduler_ok
    payload = {
        "status":                   "ready" if overall_ok else "degraded",
        "timestamp":                datetime.now().isoformat(),
        "briefing_age_h":           briefing_age_h,
        "briefing_fresh":           briefing_ok,
        "storage_writable":         storage_ok,
        "scheduler_last_success_h": scheduler_last_h,
        "scheduler_alive":          scheduler_ok,
    }
    return JSONResponse(payload, status_code=200 if overall_ok else 503)


@app.get("/api/providers/health")
async def providers_health(user: str = Depends(_get_session_user)):
    """
    Data Caucus provider health report — shows each AI provider's current status,
    failure class, last error, and when it will auto-retry.
    Useful for diagnosing why a report is falling through to a lower-tier provider.
    """
    import sys as _sys
    _sys.path.insert(0, str(TOOLS_DIR))
    try:
        from provider_health import get_health_report, is_healthy
    except ImportError as _e:
        _log.error(f"provider_health_module_missing: {_e} — deploy tools/provider_health.py")
        raise HTTPException(status_code=503, detail="Provider health module not deployed — run DEPLOY_GOVISK.bat")
    try:
        from ai_connector import PROVIDERS, get_configured_providers, UK_PREFERRED_ORDER
    except ImportError as _e:
        _log.error(f"ai_connector_module_missing: {_e} — deploy tools/ai_connector.py")
        raise HTTPException(status_code=503, detail="AI connector module not deployed — run DEPLOY_GOVISK.bat")

    report = get_health_report()
    configured_names = {p.name for p in get_configured_providers(UK_PREFERRED_ORDER)}
    provider_meta = {p.name: {"model": p.model, "region": p.region} for p in PROVIDERS}

    summary = []
    for provider_name in UK_PREFERRED_ORDER:
        entry = report.get(provider_name, {})
        meta  = provider_meta.get(provider_name, {})
        summary.append({
            "provider":      provider_name,
            "configured":    provider_name in configured_names,
            "healthy":       is_healthy(provider_name),
            "status":        entry.get("status", "OK"),
            "failure_count": entry.get("failure_count", 0),
            "last_error":    entry.get("last_error", ""),
            "first_failed":  entry.get("first_failed", ""),
            "last_success":  entry.get("last_success", ""),
            "retry_at":      entry.get("retry_at"),
            "action":        entry.get("action", ""),
            "model":         meta.get("model", ""),
            "region":        meta.get("region", "US"),
            "latency":       entry.get("latency"),
        })

    degraded = [p for p in summary if not p["healthy"] and p["configured"]]
    return JSONResponse({
        "timestamp":        datetime.now().isoformat(),
        "total_configured": len(configured_names),
        "total_healthy":    len([p for p in summary if p["healthy"] and p["configured"]]),
        "total_degraded":   len(degraded),
        "providers":        summary,
    })


@app.post("/api/providers/reset/{provider_name}")
async def reset_provider_health(provider_name: str, user: str = Depends(_get_session_user)):
    """
    Re-enable a provider after deploying a code fix or rotating an API key.
    Use after migrating a deprecated endpoint or updating a key in .env / Render dashboard.
    """
    import sys as _sys
    _sys.path.insert(0, str(TOOLS_DIR))
    try:
        from provider_health import reset_provider
    except ImportError as _e:
        _log.error(f"provider_health_module_missing: {_e} — deploy tools/provider_health.py")
        raise HTTPException(status_code=503, detail="Provider health module not deployed — run DEPLOY_GOVISK.bat")
    msg = reset_provider(provider_name)
    return JSONResponse({"status": "ok", "message": msg})


@app.get("/metrics")
async def prometheus_metrics(user: str = Depends(_get_session_user)):
    """Prometheus-compatible metrics endpoint (authenticated — SOC 2 CC6)."""
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(metrics.prometheus_text(), media_type="text/plain; version=0.0.4")


@app.get("/api/status")
async def get_status(user: str = Depends(_get_session_user)):
    try:
        from ai_connector import get_status_for_api
        ai_status = get_status_for_api()
    except Exception:
        ai_status = {
            "providers": {
                "openai":     bool(os.getenv("OPENAI_API_KEY")),
                "gemini":     bool(os.getenv("GEMINI_API_KEY")),
                "groq":       bool(os.getenv("GROQ_API_KEY")),
            },
            "fallback_chain": [],
        }
    return {
        "status": "online",
        "timestamp": datetime.now().isoformat(),
        "reports_available": len(REPORT_CONFIG),
        "ai_connectors": ai_status.get("providers", {}),
        "ai_fallback_chain": ai_status.get("fallback_chain", []),
        "web_search_available": ai_status.get("web_search_available", False),
        "uk_hosted_available": ai_status.get("uk_hosted_available", False),
        "reports_generated": len(list(TMP_DIR.glob("*_draft.docx"))),
    }


@app.get("/api/reports")
async def list_reports(user: str = Depends(_get_session_user)):
    role = _get_user_role(user)
    reports = []
    for f in sorted(TMP_DIR.glob("*_draft.docx"), key=lambda x: x.stat().st_mtime, reverse=True):
        entry = _REPORT_REGISTRY.get(f.name, {})
        creator = entry.get("creator", "")
        # RLS-1: admin sees all reports; analysts see only their own (legacy reports with no creator entry are visible to all)
        if role != "admin" and creator and creator != user:
            continue
        reports.append({
            "filename": f.name,
            "size_kb": round(f.stat().st_size / 1024, 1),
            "generated": datetime.fromtimestamp(f.stat().st_mtime).strftime("%d %b %Y %H:%M"),
            "creator": creator or user,
        })
    return reports


@app.get("/api/download/{filename}")
async def download_report(filename: str, user: str = Depends(_get_session_user)):
    # Prevent path traversal: only allow safe filename characters and .docx extension
    # Use \Z (not $) to reject strings with trailing newlines
    if not re.match(r"^[\w\- ]+\.docx\Z", filename):
        raise HTTPException(status_code=400, detail="Invalid filename")
    # RLS-1: enforce report ownership — analysts can only download their own reports
    entry = _REPORT_REGISTRY.get(filename, {})
    creator = entry.get("creator", "")
    if creator and creator != user and _get_user_role(user) != "admin":
        _audit.log("report.download.denied", user=user, filename=filename, owner=creator)
        raise HTTPException(status_code=403, detail="Access denied — report belongs to another user")
    path = TMP_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(
        path=str(path),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=filename,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/api/download-pdf/{filename}")
async def download_report_pdf(filename: str, user: str = Depends(_get_session_user)):
    """Convert the stored .docx to PDF on-the-fly and stream it to the browser."""
    if not re.match(r"^[\w\- ]+\.docx\Z", filename):
        raise HTTPException(status_code=400, detail="Invalid filename")
    entry = _REPORT_REGISTRY.get(filename, {})
    creator = entry.get("creator", "")
    if creator and creator != user and _get_user_role(user) != "admin":
        _audit.log("report.download.denied", user=user, filename=filename, owner=creator)
        raise HTTPException(status_code=403, detail="Access denied — report belongs to another user")
    path = TMP_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="Report not found — regenerate the report")
    try:
        sys.path.insert(0, str(BASE_DIR / "tools"))
        from pdf_export import docx_to_pdf_bytes
        pdf_bytes = await asyncio.get_event_loop().run_in_executor(
            None, docx_to_pdf_bytes, path
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF conversion failed: {exc}")
    pdf_name = filename.replace(".docx", ".pdf")
    return StreamingResponse(
        iter([pdf_bytes]),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{pdf_name}"'},
    )


# ── Audit Corpus API ─────────────────────────────────────────────────────────
# Lazy-load so the scraper is never imported unless the endpoint is called.
def _get_audit_db():
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from audit_corpus_db import AuditCorpusDB
        return AuditCorpusDB()
    except Exception:
        return None


@app.get("/api/audit-corpus/stats")
async def audit_corpus_stats(user: str = Depends(_get_session_user)):
    db = _get_audit_db()
    if not db:
        return JSONResponse({"error": "Audit corpus not available"}, status_code=503)
    return JSONResponse(db.stats())


@app.get("/api/audit-corpus/search")
async def audit_corpus_search(
    region: str = "",
    firm: str = "",
    opinion: str = "",
    year: str = "",
    entity: str = "",
    source: str = "",
    limit: int = 50,
    offset: int = 0,
    user: str = Depends(_get_session_user),
):
    if limit > 200:
        limit = 200
    db = _get_audit_db()
    if not db:
        return JSONResponse({"results": [], "total": 0})
    results = db.search(
        region=region, firm=firm, opinion=opinion,
        year=year, entity=entity, source=source,
        limit=limit, offset=offset,
    )
    return JSONResponse({"results": results, "total": len(results), "offset": offset})


@app.get("/api/audit-corpus/region/{slug}")
async def audit_corpus_region(slug: str, user: str = Depends(_get_session_user)):
    db = _get_audit_db()
    if not db:
        return JSONResponse({"error": "Audit corpus not available"}, status_code=503)
    return JSONResponse(db.region_summary(slug))


async def _run_audit_ingest(job_id: str, source: str, limit: int) -> None:
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from corpus.audit_scraper import run_source, run_all, SOURCES  # noqa: PLC0415
        if source == "all":
            results = await run_all(limit=limit)
        elif source in SOURCES:
            n = await run_source(source, limit=limit)
            results = {source: n}
        else:
            _INGEST_JOBS[job_id] = {"status": "error", "error": f"Unknown source: {source}"}
            return
        total = sum(results.values())
        _INGEST_JOBS[job_id] = {"status": "done", "total": total, "by_source": results}
    except Exception as exc:
        _INGEST_JOBS[job_id] = {"status": "error", "error": str(exc)}


@app.post("/api/audit-corpus/ingest")
async def audit_corpus_ingest(
    request: Request,
    background_tasks: BackgroundTasks,
    user: str = Depends(_get_session_user),
):
    if _get_user_role(user) != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    body = await request.json()
    source = str(body.get("source", "all"))[:32]
    limit = int(body.get("limit", 1000))
    job_id = secrets.token_hex(8)
    _INGEST_JOBS[job_id] = {"status": "running", "started": time.time()}
    background_tasks.add_task(_run_audit_ingest, job_id, source, limit)
    return JSONResponse({"job_id": job_id, "status": "running"})


# ── Intelligence Corpus API ───────────────────────────────────────────────────
def _get_intel_db():
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from intel_corpus_db import get_intel_db
        return get_intel_db()
    except Exception:
        return None


@app.get("/api/intel-corpus/stats")
async def intel_corpus_stats(user: str = Depends(_get_session_user)):
    db = _get_intel_db()
    if not db:
        return JSONResponse({"error": "Intelligence corpus not available"}, status_code=503)
    return JSONResponse(db.stats())


# ── Data Caucus (persistent, searchable intelligence brain) ───────────────────
def _get_caucus():
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        import caucus_db
        return caucus_db
    except Exception:
        return None


@app.get("/api/caucus/stats")
async def caucus_stats(user: str = Depends(_get_session_user)):
    cb = _get_caucus()
    if not cb:
        return JSONResponse({"error": "Caucus not available"}, status_code=503)
    return JSONResponse(cb.stats())


@app.get("/api/caucus/search")
async def caucus_search(
    q: str = "", region: str = "", source: str = "", limit: int = 25,
    user: str = Depends(_get_session_user),
):
    cb = _get_caucus()
    if not cb:
        return JSONResponse({"results": [], "total": 0})
    results = cb.search(query=q, region=region, source=source, limit=limit)
    return JSONResponse({"results": results, "total": len(results), "query": q})


@app.get("/api/intel-corpus/sanctions/search")
async def intel_sanctions_search(
    q: str = "", country: str = "", regime: str = "",
    source: str = "", limit: int = 100,
    user: str = Depends(_get_session_user),
):
    db = _get_intel_db()
    if not db:
        return JSONResponse({"results": [], "total": 0})
    results = db.search_sanctions(q=q, country=country, regime=regime,
                                  source=source, limit=limit)
    return JSONResponse({"results": results, "total": len(results)})


@app.get("/api/intel-corpus/kev")
async def intel_kev_search(
    vendor: str = "", product: str = "",
    date_from: str = "", limit: int = 100,
    user: str = Depends(_get_session_user),
):
    db = _get_intel_db()
    if not db:
        return JSONResponse({"results": [], "total": 0})
    results = db.search_kev(vendor=vendor, product=product,
                             date_from=date_from, limit=limit)
    return JSONResponse({"results": results, "total": len(results)})


@app.get("/api/intel-corpus/ico")
async def intel_ico_search(
    entity: str = "", year: str = "", limit: int = 100,
    user: str = Depends(_get_session_user),
):
    db = _get_intel_db()
    if not db:
        return JSONResponse({"results": [], "total": 0})
    results = db.search_ico(entity=entity, year=year, limit=limit)
    return JSONResponse({"results": results, "total": len(results)})


@app.get("/api/intel-corpus/fca-policy")
async def intel_fca_policy_search(
    type_: str = "", topic: str = "",
    year: str = "", limit: int = 100,
    user: str = Depends(_get_session_user),
):
    db = _get_intel_db()
    if not db:
        return JSONResponse({"results": [], "total": 0})
    results = db.search_fca_policy(type_=type_, topic=topic,
                                    year=year, limit=limit)
    return JSONResponse({"results": results, "total": len(results)})


@app.get("/api/intel-corpus/fca-register")
async def intel_fca_register_search(
    name: str = "", status: str = "", limit: int = 100,
    user: str = Depends(_get_session_user),
):
    db = _get_intel_db()
    if not db:
        return JSONResponse({"results": [], "total": 0})
    results = db.search_fca_register(name=name, status=status, limit=limit)
    return JSONResponse({"results": results, "total": len(results)})


@app.get("/api/intel-corpus/aml")
async def intel_aml_search(
    region: str = "", year: int = 0, limit: int = 100,
    user: str = Depends(_get_session_user),
):
    db = _get_intel_db()
    if not db:
        return JSONResponse({"results": [], "total": 0})
    results = db.search_aml(region=region, year=year, limit=limit)
    return JSONResponse({"results": results, "total": len(results)})


async def _run_intel_ingest(job_id: str, source: str, limit: int) -> None:
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from corpus.intel_scraper_runner import run_source, run_all, SOURCES  # noqa: PLC0415
        if source == "all":
            results = await run_all(limit=limit)
        elif source in SOURCES:
            n = await run_source(source, limit=limit)
            results = {source: n}
        else:
            _INGEST_JOBS[job_id] = {"status": "error", "error": f"Unknown source: {source}"}
            return
        total = sum(v for v in results.values() if v >= 0)
        _INGEST_JOBS[job_id] = {"status": "done", "total": total, "by_source": results}
    except Exception as exc:
        _INGEST_JOBS[job_id] = {"status": "error", "error": str(exc)}


@app.post("/api/intel-corpus/ingest")
async def intel_corpus_ingest(
    request: Request,
    background_tasks: BackgroundTasks,
    user: str = Depends(_get_session_user),
):
    if _get_user_role(user) != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    body = await request.json()
    source = str(body.get("source", "all"))[:32]
    limit  = int(body.get("limit", 1000))
    job_id = secrets.token_hex(8)
    _INGEST_JOBS[job_id] = {"status": "running", "started": time.time()}
    background_tasks.add_task(_run_intel_ingest, job_id, source, limit)
    return JSONResponse({"job_id": job_id, "status": "running"})


# ── Ingest job status (polling endpoint replaces SSE streaming) ───────────────
@app.get("/api/ingest-job/{job_id}")
async def ingest_job_status(job_id: str, user: str = Depends(_get_session_user)):
    job = _INGEST_JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JSONResponse(job)


# ── Ingest Snapshots — what was captured, from where, when ───────────────────
@app.get("/api/admin/ingest-snapshots")
async def admin_ingest_snapshots(limit: int = 50, user: str = Depends(_get_session_user)):
    if _get_user_role(user) != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from ingest_snapshot_store import get_snapshots
        return JSONResponse({"snapshots": get_snapshots(limit=limit)})
    except Exception as exc:
        return JSONResponse({"snapshots": [], "error": str(exc)})


# ── Platform Error Log ─────────────────────────────────────────────────────────
def _scan_log_for_errors(limit: int = 50) -> list[dict]:
    """Scan .tmp/cass.log for recent ERROR/WARNING lines to surface as platform errors."""
    log_path = TMP_DIR / "cass.log"
    if not log_path.exists():
        return []
    errors = []
    _api_patterns = [
        ("api_key",   ["401", "Unauthorized", "Invalid API key", "API key"]),
        ("token",     ["token", "expired", "invalid token"]),
        ("credits",   ["quota", "insufficient_quota", "credits", "rate limit", "429", "RateLimitError"]),
        ("scraper",   ["scraper", "FAILED", "scrape_error", "corpus"]),
        ("network",   ["ConnectionError", "timeout", "ConnectTimeout", "httpx"]),
    ]
    cutoff = time.time() - 86400  # last 24 hours
    try:
        lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        for line in reversed(lines[-5000:]):
            if len(errors) >= limit:
                break
            upper = line.upper()
            if "ERROR" not in upper and "WARNING" not in upper and "FAILED" not in upper:
                continue
            category = "system"
            for cat, kws in _api_patterns:
                if any(kw.lower() in line.lower() for kw in kws):
                    category = cat
                    break
            errors.append({
                "ts":       line[:23] if line else "",
                "category": category,
                "service":  "GOVISK_GATEWAY",
                "message":  line.strip()[:300],
                "severity": "ERROR" if "ERROR" in upper else "WARNING",
                "auto":     True,
                "resolved": False,
                "type":     "log_scan",
            })
    except Exception:
        pass
    return errors


@app.get("/api/admin/errors")
async def admin_errors(include_resolved: bool = False, user: str = Depends(_get_session_user)):
    if _get_user_role(user) != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from ingest_snapshot_store import get_errors, get_error_summary
        structured = get_errors(include_resolved=include_resolved, limit=100)
        log_errors  = _scan_log_for_errors(limit=50)
        all_errors  = structured + log_errors
        summary = get_error_summary()
        summary["log_errors"] = len(log_errors)
        return JSONResponse({
            "errors":  all_errors,
            "summary": summary,
        })
    except Exception as exc:
        log_errors = _scan_log_for_errors(limit=50)
        return JSONResponse({"errors": log_errors, "summary": {"total_unresolved": len(log_errors)}, "error": str(exc)})


@app.post("/api/admin/errors/resolve")
async def admin_resolve_error(body: dict = Body(...), user: str = Depends(_get_session_user)):
    if _get_user_role(user) != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    ts = str(body.get("ts", ""))[:40]
    if not ts:
        raise HTTPException(status_code=400, detail="ts required")
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from ingest_snapshot_store import resolve_error
        ok = resolve_error(ts)
        return JSONResponse({"ok": ok})
    except Exception as exc:
        return JSONResponse({"ok": False, "error": str(exc)})


# ── Trigger corpus refresh manually (admin only) ───────────────────────────────
@app.post("/api/admin/corpus-refresh")
async def admin_corpus_refresh(user: str = Depends(_get_session_user)):
    if _get_user_role(user) != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    _safe_task(_corpus_auto_refresh(), name="admin_corpus_refresh")
    return JSONResponse({"queued": True, "message": "Corpus refresh queued — check /api/admin/ingest-snapshots"})


@app.get("/api/intel-corpus/regulatory")
async def intel_regulatory_search(
    q: str = "", regulator: str = "", region: str = "",
    action_type: str = "", year: str = "", limit: int = 100,
    user: str = Depends(_get_session_user),
):
    db = _get_intel_db()
    if not db:
        return JSONResponse({"results": [], "total": 0})
    results = db.search_regulatory_actions(q=q, regulator=regulator, region=region,
                                           action_type=action_type, year=year, limit=limit)
    return JSONResponse({"results": results, "total": len(results)})


@app.get("/api/intel-corpus/regulatory/summary")
async def intel_regulatory_summary(user: str = Depends(_get_session_user)):
    db = _get_intel_db()
    if not db:
        return JSONResponse({"regulators": []})
    return JSONResponse({"regulators": db.regulators_summary()})


@app.post("/api/intel-corpus/ingest-regional")
async def intel_corpus_ingest_regional(
    request: Request,
    user: str = Depends(_get_session_user),
):
    if _get_user_role(user) != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    body = await request.json()
    region = str(body.get("region", "all"))[:32]
    limit  = int(body.get("limit", 500))

    async def _stream():
        try:
            sys.path.insert(0, str(TOOLS_DIR))
            from corpus.regional.runner import run_all_regions, run_region, REGIONAL_RUNNERS
            if region == "all":
                n = await run_all_regions(limit=limit)
                yield f"data: {json.dumps({'done': True, 'total': n})}\n\n"
            elif region in REGIONAL_RUNNERS:
                n = await run_region(region, limit=limit)
                yield f"data: {json.dumps({'done': True, 'total': n, 'region': region})}\n\n"
            else:
                yield f"data: {json.dumps({'error': f'Unknown region: {region}'})}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"

    return StreamingResponse(_stream(), media_type="text/event-stream")


async def _bounded_generate_stream(
    report_type: str, client_name: str, data: dict, no_scan: bool,
    timeout_secs: float = 360.0,
) -> AsyncGenerator[str, None]:
    """Wrap generate_stream with a hard wall-clock deadline to prevent resource exhaustion (CC-11)."""
    deadline = time.monotonic() + timeout_secs
    async for chunk in generate_stream(report_type, client_name, data, no_scan):
        yield chunk
        if time.monotonic() > deadline:
            yield f"data: {json.dumps({'type': 'error', 'message': 'Stream deadline exceeded (6 min). Please try again.'})}\n\n"
            return


async def generate_stream(report_type: str, client_name: str, data: dict, no_scan: bool) -> AsyncGenerator[str, None]:
    config = REPORT_CONFIG.get(report_type)
    if not config:
        yield f"data: {json.dumps({'type': 'error', 'message': f'Unknown report type: {report_type}'})}\n\n"
        return

    prefix = config["prefix"]
    script = config["script"]
    label = config["label"]
    safe_name = client_name.replace(" ", "_")

    yield f"data: {json.dumps({'type': 'progress', 'step': 1, 'message': f'Preparing {label} for {client_name}...'})}\n\n"
    await asyncio.sleep(0.3)

    # Save input JSON
    input_path = TMP_DIR / f"{prefix}_{safe_name}_input.json"
    with open(input_path, "w") as f:
        json.dump(data, f, indent=2)
    yield f"data: {json.dumps({'type': 'progress', 'step': 2, 'message': 'Client data saved.'})}\n\n"
    await asyncio.sleep(0.2)

    # Routing intelligence scan
    yield f"data: {json.dumps({'type': 'progress', 'step': 3, 'message': 'Running Routing Intelligence Scan — verifying live regulatory signals...', 'ai': 'routing'})}\n\n"
    await asyncio.sleep(0.2)

    # Run generator script
    yield f"data: {json.dumps({'type': 'progress', 'step': 4, 'message': f'Running {label} generator...'})}\n\n"

    script_path = TOOLS_DIR / script
    cmd = [sys.executable, str(script_path), "--client", safe_name]
    if no_scan:
        cmd.append("--no-scan")

    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join([str(TOOLS_DIR), str(BASE_DIR / "shared")])

    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(BASE_DIR),
            env=env,
        )
        # Poll with keepalive SSE comments every 15s — Render's proxy has a 30s idle timeout.
        # Without keepalives the connection drops silently mid-generation (no data, no error).
        communicate_task = asyncio.create_task(proc.communicate())
        deadline = asyncio.get_event_loop().time() + 300
        while not communicate_task.done():
            try:
                await asyncio.wait_for(asyncio.shield(communicate_task), timeout=15.0)
            except asyncio.TimeoutError:
                if asyncio.get_event_loop().time() > deadline:
                    proc.kill()
                    communicate_task.cancel()
                    yield f"data: {json.dumps({'type': 'error', 'message': 'Report generation timed out after 5 minutes.'})}\n\n"
                    return
                yield ": keepalive\n\n"  # SSE comment — ignored by browser, resets proxy idle timer
        stdout_bytes, stderr_bytes = communicate_task.result()
        for line in stdout_bytes.decode(errors="replace").splitlines():
            if line.strip():
                yield f"data: {json.dumps({'type': 'log', 'message': line.strip()})}\n\n"
        if proc.returncode != 0 and stderr_bytes:
            lines = stderr_bytes.decode(errors="replace").strip().splitlines()
            # Strip last line if it looks like an internal path (starts with / or drive letter)
            err_text = next(
                (l for l in reversed(lines) if l.strip() and not re.match(r"^\s*(File |/|[A-Za-z]:\\)", l)),
                "Report generation failed. Check server logs.",
            )
            yield f"data: {json.dumps({'type': 'error', 'message': err_text})}\n\n"
            return

        # Accept standard filename or timestamped fallback (when file was locked)
        output_path = TMP_DIR / f"{prefix}_{safe_name}_draft.docx"
        if not output_path.exists():
            candidates = sorted(
                TMP_DIR.glob(f"{prefix}_{safe_name}_*_draft.docx"),
                key=lambda x: x.stat().st_mtime,
                reverse=True,
            )
            if candidates:
                output_path = candidates[0]

        if output_path.exists():
            # RLS-1: record creator so /api/reports and /api/download can enforce ownership
            creator = data.get("_requested_by", "")
            if creator:
                _report_registry_record(output_path.name, creator)
            yield f"data: {json.dumps({'type': 'complete', 'message': f'{label} generated successfully!', 'filename': output_path.name})}\n\n"
        else:
            yield f"data: {json.dumps({'type': 'error', 'message': 'Report file not found after generation. Check logs.'})}\n\n"
    except Exception:
        yield f"data: {json.dumps({'type': 'error', 'message': 'Report generation failed. Check server logs.'})}\n\n"


@app.post("/api/generate/{report_type}")
async def generate_report(
    report_type: str,
    request: Request,
    payload: dict = Body(default_factory=dict),
    user: str = Depends(_get_session_user),
):
    if report_type not in REPORT_CONFIG:
        raise HTTPException(status_code=400, detail=f"Unknown report type: {report_type}")
    content_length = int(request.headers.get("content-length", 0))
    if content_length > _MAX_PAYLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Payload too large")
    raw_name = payload.get("firm_name") or payload.get("subject_name") or payload.get("country") or "Client"
    client_name = _sanitise_client_name(str(raw_name))
    # Sanitise for safe interpolation into AI system prompts (AS-4)
    try:
        payload["firm_name"] = _sanitise_prompt_input(str(raw_name))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid firm name")
    no_scan = payload.pop("_no_scan", False)
    payload["_report_type"] = report_type  # consumed by generate_grc_panel.py

    # CC-9: Embed requester identity for download attribution / watermarking
    payload["_requested_by"]  = user
    payload["_generated_at"]  = datetime.utcnow().isoformat() + "Z"

    # CC-5 / CC-8: Audit PII access before data reaches the report generator subprocess
    try:
        from pii_guard import PIIAuditLog as _PLog, subject_hash as _subhash, PII_FIELDS as _PII_FIELDS
        from observability import get_request_id as _get_rid
        _pii_a = _PLog(log_path=LOG_DIR / "pii_audit.jsonl")
        _pii_a.record(
            event="pii_to_report_generator",
            subject_hash=_subhash(str(payload.get("firm_name", ""))),
            accessor=f"gateway.generate_report[{user}]",
            fields=[k for k in payload if k.lower() in _PII_FIELDS],
            purpose=f"generate_{report_type}",
            request_id=_get_rid(),
        )
    except Exception:
        pass  # audit failure must never block report generation

    data = payload
    return StreamingResponse(
        _bounded_generate_stream(report_type, client_name, data, no_scan),  # CC-11: hard deadline
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/api/correctness")
async def correctness(days: int = 30, user: str = Depends(_get_session_user)):
    """Rolling measured report-correctness baseline (mean + per-dimension + per-
    report-type breakdown + daily trend) from passively-scored report scans."""
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from correctness_monitor import summary
        return summary(days=days, group_key="report_type")
    except Exception as e:
        _log.warning(f"correctness_summary_failed: {e}")
        return {"count": 0, "mean_overall": None, "error": "unavailable"}


@app.get("/api/fca-updates")
async def fca_updates(user: str = Depends(_get_session_user)):
    try:
        from fca_reference import FCA_NEWS, get_new_rules, CONSUMER_DUTY_CASS, SOURCED_DATE
        return {
            "sourced_date": SOURCED_DATE,
            "news": FCA_NEWS,
            "new_rules": get_new_rules("2024-01-01"),
            "consumer_duty_obligations": CONSUMER_DUTY_CASS,
        }
    except Exception as e:
        _log.error(f"fca_updates_error: {e!r}", exc_info=True)
        raise HTTPException(status_code=500, detail="FCA updates unavailable. Please try again.")


@app.get("/region/{slug}", response_class=HTMLResponse)
async def serve_region_page(slug: str, request: Request):
    """Serve the regional MI intelligence page for any valid region slug."""
    if not _resolve_session(request.cookies.get(_SESSION_COOKIE)):
        return RedirectResponse(url=f"/login?next=/region/{slug}", status_code=302)
    if slug not in set(_CYBER_ALL_SLUGS):
        return HTMLResponse("<h1>Unknown region</h1>", status_code=404)
    html_path = PORTAL_DIR / "region.html"
    if html_path.exists():
        return HTMLResponse(content=html_path.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>Region page not found</h1>", status_code=404)


def _wayback_archive_url(url: str) -> str:
    """
    Return a Wayback Machine archive link for a news item URL.
    Uses the web.archive.org/save/* submit URL — clicking this in the browser
    saves a fresh snapshot. No API key required.
    """
    if not url:
        return ""
    return f"https://web.archive.org/save/{url}"


def _wayback_view_url(url: str) -> str:
    """Return a Wayback Machine viewer URL (most recent snapshot)."""
    if not url:
        return ""
    return f"https://web.archive.org/web/*/{url}"


def _enrich_news_with_archive(news_items: list) -> list:
    """Add archive_url and archive_view_url fields to each news item dict."""
    enriched = []
    for item in news_items:
        item_copy = dict(item)
        raw_url = item_copy.get("url", "")
        item_copy["archive_url"] = _wayback_archive_url(raw_url)
        item_copy["archive_view_url"] = _wayback_view_url(raw_url)
        enriched.append(item_copy)
    return enriched


@app.get("/api/regional-updates/{region}")
async def regional_updates(region: str, user: str = Depends(_get_session_user)):
    """Return regional regulatory updates: the curated static baseline MERGED with
    the live regional feed (Perplexity, refreshed twice daily) so the region page
    is current instead of frozen at the static SOURCED_DATE."""
    try:
        from regional_reference import REGIONAL_NEWS, REGION_META, SOURCED_DATE
        if region not in REGIONAL_NEWS:
            raise HTTPException(status_code=404, detail=f"Unknown region '{region}'. Valid: {', '.join(REGIONAL_NEWS.keys())}")
        static_news = _enrich_news_with_archive(REGIONAL_NEWS[region])
        sourced = SOURCED_DATE
        news = static_news
        # Merge the LIVE regional feed (served from the twice-daily cache; only
        # triggers a paid fetch if the cache is empty). Live items first so the
        # newest regulatory news leads; dedup + newest-first.
        try:
            live = await _fetch_live_world_items(region)
            if live:
                merged = _dedupe_feed_items(list(live) + list(static_news))
                news = _sort_newest_first(merged)
                sourced = datetime.utcnow().strftime("%Y-%m-%d")  # reflect live freshness
        except Exception as _live_exc:
            _log.warning(f"regional_updates_live_merge_failed region={region}: {_live_exc}")
        return {
            "sourced_date": sourced,
            "region": region,
            "meta": REGION_META[region],
            "news": news,
        }
    except HTTPException:
        raise
    except Exception as e:
        _log.error(f"regional_updates_error region={region!r}: {e!r}", exc_info=True)
        raise HTTPException(status_code=500, detail="Regional updates unavailable. Please try again.")


@app.get("/api/rule/{rule_ref:path}")
async def get_rule(rule_ref: str, user: str = Depends(_get_session_user)):
    try:
        from fca_reference import CASS_RULES
        rule = CASS_RULES.get(rule_ref)
        if not rule:
            raise HTTPException(status_code=404, detail=f"Rule '{rule_ref}' not found")
        return {"ref": rule_ref, **rule}
    except HTTPException:
        raise
    except Exception as e:
        _log.error(f"get_rule_error ref={rule_ref!r}: {e!r}", exc_info=True)
        raise HTTPException(status_code=500, detail="Rule lookup unavailable. Please try again.")


@app.get("/api/enforcement")
async def get_all_enforcement(
    user: str = Depends(_get_session_user),
    region: str = "",
):
    """Return enforcement cases for all regions (or a specific region).
    Uses live cache refreshed daily; falls back to REGIONAL_ENFORCEMENT static data.
    Optional ?region= filter: uk | north-america | latin-america | europe | asia-pacific | africa"""
    slugs = [region] if region in _CYBER_ALL_SLUGS else _CYBER_ALL_SLUGS
    seen_keys: set = set()
    result = []

    for slug in slugs:
        cached = _ENFORCEMENT_LIVE_CACHE.get(slug)
        if cached and cached.get("items"):
            items = cached["items"]
            src = "live"
        else:
            try:
                sys.path.insert(0, str(TOOLS_DIR))
                from regional_reference import REGIONAL_ENFORCEMENT
                static_cases = REGIONAL_ENFORCEMENT.get(slug, {}).get("cases", [])
                items = [{**c, "region": slug, "source": "static"} for c in static_cases]
            except Exception:
                items = []
            src = "static"

        for item in items:
            key = (item.get("firm", ""), item.get("date", ""))
            if key not in seen_keys:
                seen_keys.add(key)
                result.append({**item, "region": slug, "data_source": src})

    result.sort(key=lambda x: x.get("date", ""), reverse=True)
    return {"items": result, "count": len(result), "source": "live" if any(_ENFORCEMENT_LIVE_CACHE) else "static"}


@app.post("/api/enforcement/refresh")
async def refresh_enforcement(user: str = Depends(_get_session_user)):
    """Trigger a background re-fetch of enforcement data for all regions."""
    _audit.log("enforcement_refresh_triggered", user=user)
    _safe_task(_enforcement_daily_refresh(), name="enforcement_refresh")
    return {"status": "refreshing", "message": "Enforcement data refresh started for all regions"}


@app.get("/blacklist", response_class=HTMLResponse)
async def serve_blacklist(request: Request):
    if not _resolve_session(request.cookies.get(_SESSION_COOKIE)):
        return RedirectResponse(url="/login?next=/blacklist", status_code=302)
    return _serve_html("blacklist.html")


@app.get("/grc-templates", response_class=HTMLResponse)
async def serve_grc_templates(request: Request):
    if not _resolve_session(request.cookies.get(_SESSION_COOKIE)):
        return RedirectResponse(url="/login?next=/grc-templates", status_code=302)
    return _serve_html("grc-templates.html")


@app.get("/grc-dashboard", response_class=HTMLResponse)
@app.get("/grc_dashboard.html", response_class=HTMLResponse)
async def serve_grc_dashboard(request: Request):
    """GRC Intelligence Dashboard — compliance overview and risk monitoring."""
    if not _resolve_session(request.cookies.get(_SESSION_COOKIE)):
        return RedirectResponse(url="/login?next=/grc-dashboard", status_code=302)
    return _serve_html("grc_dashboard.html")


@app.get("/provider-health", response_class=HTMLResponse)
@app.get("/provider_health.html", response_class=HTMLResponse)
async def serve_provider_health(request: Request):
    """Data Caucus Provider Health Monitor — AI chain status dashboard."""
    if not _resolve_session(request.cookies.get(_SESSION_COOKIE)):
        return RedirectResponse(url="/login?next=/provider-health", status_code=302)
    return _serve_html("provider_health.html")


@app.get("/world-report", response_class=HTMLResponse)
async def serve_world_report(request: Request):
    """GovRisk ExecCom Region World Report — multi-region GRC intelligence."""
    if not _resolve_session(request.cookies.get(_SESSION_COOKIE)):
        return RedirectResponse(url="/login?next=/world-report", status_code=302)
    return _serve_html("world_report.html")


@app.get("/cyber-world-report", response_class=HTMLResponse)
async def serve_cyber_world_report(request: Request):
    """Cyber Intelligence World Region Report — threat intel from national cyber bodies."""
    if not _resolve_session(request.cookies.get(_SESSION_COOKIE)):
        return RedirectResponse(url="/login?next=/cyber-world-report", status_code=302)
    return _serve_html("cyber_world_report.html")


@app.get("/api/cyber-updates/{slug}")
async def cyber_updates(slug: str, user: str = Depends(_get_session_user)):
    """Return cyber intelligence reference data for a given region slug."""
    try:
        from cyber_reference import CYBER_NEWS, CYBER_REGION_META, CYBER_BODIES, SOURCED_DATE
        if slug not in CYBER_NEWS:
            raise HTTPException(
                status_code=404,
                detail=f"Unknown region '{slug}'. Valid: {', '.join(CYBER_NEWS.keys())}",
            )
        return {
            "sourced_date": SOURCED_DATE,
            "slug": slug,
            "meta": CYBER_REGION_META[slug],
            "bodies": CYBER_BODIES[slug],
            "news": CYBER_NEWS[slug],
        }
    except HTTPException:
        raise
    except Exception as e:
        _log.error(f"cyber_updates_error slug={slug!r}: {e!r}", exc_info=True)
        raise HTTPException(status_code=500, detail="Cyber updates unavailable. Please try again.")


# ── Live cyber news via Perplexity ────────────────────────────────────────────
_CYBER_LIVE_CACHE: dict = {}        # slug → {expires: float, items: list}
_ENFORCEMENT_LIVE_CACHE: dict = {}  # slug → {expires: float, items: list}

# ── Enforcement live-search queries (one per region) ─────────────────────────
_ENFORCEMENT_REGION_QUERIES = {
    "uk": [
        "FCA PRA enforcement actions fines penalties UK banks financial firms 2025 2026 final notice site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com OR site:bbc.co.uk",
        "FCA final notice fine penalty enforcement UK financial institution 2026 Sky BBC Reuters FT Bloomberg Guardian",
    ],
    "north-america": [
        "SEC CFTC OCC Fed CFPB FinCEN DOJ enforcement fines penalties US Canada banks financial firms 2025 2026 consent order site:sec.gov OR site:reuters.com OR site:bloomberg.com OR site:wsj.com OR site:cnbc.com",
        "US bank regulatory enforcement fine penalty settlement 2026 CNN Bloomberg Reuters WSJ CNBC Fox Business",
    ],
    "latin-america": [
        "BCB BACEN CVM CNBV SFC CMF BCRA enforcement fines penalties banks Latin America Brazil Mexico Colombia 2025 2026 site:reuters.com OR site:bloomberg.com OR site:ft.com",
        "Latin America financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg BBC CNN FT",
    ],
    "europe": [
        "EBA ESMA ECB BaFin AMF DNB CONSOB enforcement fines penalties EU banks financial firms 2025 2026 site:reuters.com OR site:ft.com OR site:bloomberg.com OR site:euronews.com",
        "EU European bank regulator enforcement fine penalty action 2026 Reuters FT Bloomberg Euronews DW BBC Sky",
    ],
    "asia-pacific": [
        "MAS ASIC APRA HKMA SFC FSA RBI SEBI JFSA enforcement fines penalties Asia Pacific banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:scmp.com OR site:nikkei.com",
        "Asia Pacific financial regulator enforcement fine penalty action 2026 Reuters Bloomberg CNBC SCMP Nikkei FT BBC",
    ],
    "africa": [
        "FSCA CBN CMA SARB CBK enforcement fines penalties Africa banks financial firms 2025 2026 site:reuters.com OR site:bloomberg.com OR site:bbc.com OR site:aljazeera.com",
        "Africa financial regulator enforcement fine penalty action 2026 Reuters Bloomberg BBC Al Jazeera DW FT",
    ],
    "middle-east": [
        "DFSA CBUAE SAMA CBB QFC enforcement fines penalties UAE Saudi Arabia Bahrain Qatar banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:arabianbusiness.com OR site:zawya.com",
        "Middle East financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Arabian Business Zawya Gulf News",
    ],
    "south-asia": [
        "RBI SEBI FIU-IND SBP SECP Bangladesh Bank enforcement fines penalties India Pakistan banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:economictimes.indiatimes.com OR site:business-standard.com",
        "India Pakistan Bangladesh financial regulator enforcement fine penalty bank 2026 Economic Times Business Standard Reuters Bloomberg FT",
    ],
    "southeast-asia": [
        "MAS BNM OJK SEC BSP enforcement fines penalties Singapore Malaysia Indonesia Thailand Philippines banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:channelnewsasia.com OR site:thestar.com.my",
        "Southeast Asia ASEAN financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Channel News Asia The Star Nikkei",
    ],
    "eastern-europe": [
        "CBR NBU AFSA enforcement fines penalties Russia Ukraine Kazakhstan banks financial firms 2025 2026 site:reuters.com OR site:bloomberg.com OR site:kyivpost.com OR site:interfax.com",
        "Eastern Europe CIS financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Interfax Kyiv Post Moscow Times",
    ],
    "nordic-baltic": [
        "Finansinspektionen Finanstilsynet FIN-FSA FCIS enforcement fines penalties Sweden Norway Denmark Finland Baltic banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:dn.se OR site:yle.fi",
        "Nordic Baltic financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Reuter Scandinavia FT Yle Aftonbladet",
    ],
    "caribbean": [
        "CIMA FSC BMA SCB CFATF enforcement fines penalties Cayman BVI Bermuda Bahamas banks offshore 2025 2026 site:reuters.com OR site:bloomberg.com OR site:caymancompass.com OR site:royalgazette.com",
        "Caribbean offshore financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Cayman Compass Royal Gazette Trinidad Express",
    ],
    "oceania": [
        "APRA AUSTRAC ASIC RBNZ FMA enforcement fines penalties Australia New Zealand banks financial firms 2025 2026 site:reuters.com OR site:bloomberg.com OR site:afr.com OR site:smh.com.au",
        "Australia New Zealand financial regulator enforcement fine penalty bank 2026 Australian Financial Review SMH Bloomberg Reuters NZ Herald",
    ],
    "central-america": [
        "SUGEF CNBS SSF SBP Panama CONASSIF enforcement fines penalties Costa Rica Honduras El Salvador Panama banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:prensa.com OR site:nacion.com",
        "Central America financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg La Nacion La Prensa El Economista",
    ],
    "north-africa": [
        "CBE BAM BCT Bank Al-Maghrib enforcement fines penalties Egypt Morocco Tunisia Algeria banks financial firms 2025 2026 site:reuters.com OR site:bloomberg.com OR site:ahramonline.org OR site:arabicpost.net",
        "North Africa financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Al Ahram Middle East Eye Arab News",
    ],
    "west-africa": [
        "CBN BoG BCEAO GIABA enforcement fines penalties Nigeria Ghana Senegal Cote Ivoire banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:businessday.ng OR site:myjoyonline.com",
        "West Africa Nigeria Ghana financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg BusinessDay Vanguard The Nation Ghana Business News",
    ],
    "east-africa": [
        "CBK BoU BNR NBE enforcement fines penalties Kenya Uganda Rwanda Ethiopia Tanzania banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:businessdailyafrica.com OR site:monitor.co.ug",
        "East Africa Kenya financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Business Daily Africa Daily Monitor New Times Rwanda",
    ],
    "southern-africa": [
        "FSCA SARB NAMFISA NBFIRA RBZ enforcement fines penalties South Africa Namibia Botswana Zimbabwe banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:businesslive.co.za OR site:dailymaverick.co.za",
        "Southern Africa South Africa financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Business Live Daily Maverick Fin24 Herald Zimbabwe",
    ],
    "central-africa": [
        "COBAC BEAC GABAC BCC enforcement fines penalties Cameroon DRC Gabon Congo banks CEMAC 2025 2026 site:reuters.com OR site:bloomberg.com OR site:cameroon-tribune.cm OR site:radiookapi.net",
        "Central Africa COBAC CEMAC financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Cameroon Tribune Radio Okapi Congo Planet",
    ],
    "central-asia": [
        "AFSA NBU NBKR NBT enforcement fines penalties Kazakhstan Uzbekistan Kyrgyzstan Tajikistan banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:kaztag.kz OR site:kun.uz",
        "Central Asia Kazakhstan Uzbekistan financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg KazTag Kun.uz Kabar Interfax Kazakhstan",
    ],
    "caucasus": [
        "NBG CBA CBAR enforcement fines penalties Georgia Armenia Azerbaijan banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:civil.ge OR site:azertag.az",
        "Caucasus Georgia Armenia Azerbaijan financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Civil Georgia Azertag Armenpress OC Media",
    ],
    "indian-ocean": [
        "FSC BOM FSA-Seychelles MMA enforcement fines penalties Mauritius Seychelles Maldives banks offshore 2025 2026 site:reuters.com OR site:bloomberg.com OR site:lexpress.mu OR site:seychellesnewsagency.com",
        "Indian Ocean Islands Mauritius Seychelles financial regulator enforcement fine penalty 2026 Reuters Bloomberg L'Express Seychelles News Agency Maldives Times",
    ],
    "pacific-islands": [
        "RBF BPNG RBV CBSI FMA enforcement fines penalties Fiji PNG Vanuatu Solomon Islands Samoa banks 2025 2026 site:reuters.com OR site:bloomberg.com OR site:fijitimes.com OR site:rnz.co.nz",
        "Pacific Islands financial regulator enforcement fine penalty bank 2026 Reuters Bloomberg Fiji Times RNZ Pacific PNG Post Courier Vanuatu Daily Post",
    ],
}

_ENFORCEMENT_LIVE_SYSTEM = (
    "You are a global financial regulatory enforcement intelligence analyst. "
    "Search real news from Reuters, Bloomberg, FT, BBC News, Sky News, CNN, CNBC, WSJ, AP, "
    "Al Jazeera, DW, Euronews, Nikkei, SCMP, and official regulator websites. "
    "Return ONLY a JSON array of recent regulatory enforcement actions, fines, and penalties "
    "against named financial institutions. Each item must have: "
    "firm (string — institution name), fine (string — penalty amount with currency), "
    "regulator (string — regulating body), date (string — YYYY-MM), "
    "summary (string — 2-3 sentences: what happened, why, and outcome), "
    "type (string — one of: AML|Conduct|Cyber|Capital|Consumer|Market|Sanctions|Governance|Outsourcing), "
    "severity (string — RED for major fine/criminal, AMBER for consent order/minor, GREEN for guidance), "
    "country (string), region (string — uk|north-america|latin-america|europe|asia-pacific|africa), "
    "source (string — publication name), url (string — source URL or empty). "
    "Return 5-10 items. Only recent enforcement from 2025-2026. No markdown, no explanation, just the JSON array."
)


async def _fetch_live_enforcement_items(slug: str, *, force: bool = False) -> list:
    cached = _ENFORCEMENT_LIVE_CACHE.get(slug)
    if cached and cached["expires"] > time.time() and not force:
        return cached["items"]

    queries = _ENFORCEMENT_REGION_QUERIES.get(slug, _ENFORCEMENT_REGION_QUERIES["uk"])
    combined_prompt = " | ".join(queries[:2])

    def _call_perplexity():
        import sys as _sys, json as _json
        _sys.path.insert(0, str(TOOLS_DIR))
        from perplexity_scan import get_client
        client = get_client()
        resp = client.chat.completions.create(
            model="sonar-pro",
            messages=[
                {"role": "system", "content": _ENFORCEMENT_LIVE_SYSTEM},
                {"role": "user", "content": combined_prompt},
            ],
            max_tokens=6000,
        )
        raw = resp.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return _robust_json(raw)

    try:
        async with _perplexity_sem:
            items = await asyncio.to_thread(_call_perplexity)
        if not isinstance(items, list):
            items = []
    except Exception as e:
        _log.warning(f"enforcement_live_perplexity_failed slug={slug}: {e}")
        items = []

    # Augment with multi-provider search if Perplexity fails or returns few results
    if _MULTI_PROVIDER and _provider_router is not None and len(items) < 3:
        try:
            extra = await _provider_router.search_all(combined_prompt, slug)
            seen_keys = {item.get("firm", "")[:50].lower() for item in items if item.get("firm")}
            for ex in extra:
                if len(items) >= 10:
                    break
                key = ex.get("headline", ex.get("firm", ""))[:50].lower()
                if key and key not in seen_keys:
                    items.append({
                        "firm":      ex.get("headline", "Unknown firm"),
                        "fine":      "Undisclosed",
                        "regulator": ex.get("source", ""),
                        "date":      ex.get("date", ""),
                        "summary":   ex.get("summary", ex.get("body", "")),
                        "type":      "Conduct",
                        "severity":  "AMBER",
                        "country":   slug,
                        "region":    slug,
                        "source":    ex.get("source", ""),
                        "url":       ex.get("url", ""),
                    })
                    seen_keys.add(key)
        except Exception as _mp_exc:
            _log.warning(f"enforcement_multi_provider_failed slug={slug}: {_mp_exc}")

    # Static fallback if still empty
    if not items:
        try:
            sys.path.insert(0, str(TOOLS_DIR))
            from regional_reference import REGIONAL_ENFORCEMENT
            static = REGIONAL_ENFORCEMENT.get(slug, {}).get("cases", [])
            items = [{**c, "region": slug, "source": "static", "severity": "RED", "type": "Conduct", "url": ""}
                     for c in static]
        except Exception:
            pass

    # Only overwrite live cache when we have real data; static fallback kept for endpoint use
    # but don't displace a healthy stale cache with a static-only result
    existing = _ENFORCEMENT_LIVE_CACHE.get(slug)
    if items:
        items = _dedupe_feed_items(items)   # never return the same incident twice
    if items and (not existing or any(i.get("source") != "static" for i in items)):
        items = _sort_newest_first(items)
        _ENFORCEMENT_LIVE_CACHE[slug] = {"expires": time.time() + 90000, "items": items}
    elif not existing:
        items = _sort_newest_first(items)
        _ENFORCEMENT_LIVE_CACHE[slug] = {"expires": time.time() + 3600, "items": items}
    return _ENFORCEMENT_LIVE_CACHE.get(slug, {}).get("items", items)


# Global big-tech / cloud / platform breach query — appended to every region's
# cyber search so major technology-company incidents (which the finance-scoped
# region queries miss) are always retrieved. This is what surfaces events like
# the Google attack into the report.
_CYBER_REGION_NAMES = {
    "uk": "the UK & Ireland", "north-america": "North America (US & Canada)",
    "latin-america": "Latin America", "europe": "Europe", "asia-pacific": "Asia-Pacific",
    "africa": "Africa", "middle-east": "the Middle East & MENA", "south-asia": "South Asia",
    "southeast-asia": "Southeast Asia", "eastern-europe": "Eastern Europe & CIS",
    "nordic-baltic": "the Nordic & Baltic countries", "caribbean": "the Caribbean & offshore centres",
    "oceania": "Oceania & the Pacific", "central-america": "Central America",
    "north-africa": "North Africa", "west-africa": "West Africa", "east-africa": "East Africa",
    "southern-africa": "Southern Africa", "central-africa": "Central Africa",
    "central-asia": "Central Asia", "caucasus": "the Caucasus",
    "indian-ocean": "the Indian Ocean islands", "pacific-islands": "the Pacific Islands",
}

_CYBER_BIGTECH_QUERY = (
    "major cyber attack, data breach, ransomware or hack at big technology, cloud and platform companies "
    "Google, Microsoft, Cloudflare, Amazon/AWS, Okta, Oracle, Salesforce, Apple, Meta, Cisco, SAP, "
    "ServiceNow, Snowflake — latest news December 2026, from any reputable source worldwide "
    "(BBC, Reuters, Bloomberg, CNBC, The Verge, TechCrunch, BleepingComputer, The Hacker News, "
    "Krebs on Security, SecurityWeek, Dark Reading)"
)

# General-news breadth clause — appended to every region's cyber search so
# significant attacks on ANY sector (government, healthcare, energy, telecom,
# retail, transport, manufacturing, education) are caught from mainstream news,
# not only financial institutions.
#
# Deliberately NO `site:` operators here. `site:` is a hard allowlist — any story
# on a domain not listed becomes invisible (this is exactly why a BBC Google-hack
# story on bbc.com was missed while the query only allowed bbc.co.uk). This clause
# searches the OPEN web so nothing is excluded by domain; strong source names are
# given as hints, not filters.
_CYBER_GENERAL_QUERY = (
    "any major cyber attack, hack, data breach, ransomware or system outage affecting any organisation "
    "across all sectors — government, healthcare, energy, telecom, retail, transport, manufacturing, "
    "education, technology — latest news December 2026, from any reputable news source worldwide "
    "(BBC, Reuters, AP, Bloomberg, CNN, Guardian, Al Jazeera, Sky, DW, France24, BleepingComputer, "
    "The Hacker News, SecurityWeek and local/regional outlets)"
)

_CYBER_REGION_QUERIES = {
    "uk": [
        "DWP cyber attack data breach HMRC NHS UK government department hacked 2026 site:ncsc.gov.uk OR site:bbc.co.uk OR site:sky.com OR site:theguardian.com OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "UK cyber attack ransomware DDoS hack data breach bank financial services DWP HMRC NHS critical infrastructure 2026 site:bbc.co.uk OR site:sky.com OR site:independent.co.uk OR site:thetimes.co.uk OR site:ncsc.gov.uk",
        "NCSC UK cyber incident DWP HMRC NHS attack breach disruption bank payment system 2026 Sky BBC Reuters Bloomberg FT Guardian CNN AP",
    ],
    "north-america": [
        "cyber attacks US Canada banks financial sector 2026 site:cisa.gov OR site:cnn.com OR site:reuters.com OR site:bloomberg.com OR site:wsj.com OR site:cnbc.com OR site:nytimes.com",
        "ransomware hack US financial institution 2026 site:cnn.com OR site:bbc.com OR site:reuters.com OR site:apnews.com OR site:nbcnews.com OR site:abcnews.go.com",
        "CISA SEC cybersecurity incident US bank 2026 CNN CNBC Bloomberg Fox Business Reuters AP",
    ],
    "latin-america": [
        "cyber attack banking financial sector Brazil Mexico Colombia Chile 2026 site:reuters.com OR site:bloomberg.com OR site:cnn.com OR site:bbc.com OR site:apnews.com",
        "ransomware hack Latin America bank 2026 site:reuters.com OR site:ft.com OR site:aljazeera.com OR site:dw.com",
        "CERT.br Mexico CERT cybersecurity breach financial services 2026 Reuters BBC CNN Bloomberg",
    ],
    "europe": [
        "cyber attacks EU banks financial sector 2026 site:reuters.com OR site:ft.com OR site:bbc.com OR site:dw.com OR site:euronews.com OR site:bloomberg.com OR site:cnn.com",
        "DORA ransomware hack European bank 2026 site:enisa.europa.eu OR site:reuters.com OR site:sky.com OR site:theguardian.com OR site:ft.com",
        "ENISA cyber threat EU financial institution 2026 BBC Sky Reuters Bloomberg CNBC FT DW Euronews",
    ],
    "asia-pacific": [
        "cyber attacks financial sector Singapore Japan India Australia China 2026 site:reuters.com OR site:bloomberg.com OR site:cnbc.com OR site:bbc.com OR site:cnn.com OR site:scmp.com OR site:nikkei.com",
        "ransomware APT hack Asia Pacific bank 2026 site:reuters.com OR site:ft.com OR site:aljazeera.com OR site:theguardian.com OR site:sky.com",
        "MAS ASIC JPCERT cybersecurity advisory Asia 2026 Reuters BBC CNN Bloomberg CNBC Nikkei SCMP",
    ],
    "africa": [
        "cyber attacks financial sector South Africa Nigeria Kenya 2026 site:reuters.com OR site:bbc.com OR site:aljazeera.com OR site:bloomberg.com OR site:cnn.com OR site:ft.com",
        "Africa bank data breach ransomware hack 2026 site:reuters.com OR site:aljazeera.com OR site:dw.com OR site:theguardian.com OR site:sky.com",
        "ngCERT CSIRT-SA cybersecurity Africa financial 2026 Reuters BBC Al Jazeera CNN Bloomberg DW",
    ],
    "middle-east": [
        "cyber attack hack data breach UAE Saudi Arabia Qatar banking financial sector 2026 site:arabnews.com OR site:gulfnews.com OR site:thenationalnews.com OR site:reuters.com OR site:aljazeera.com OR site:bloomberg.com",
        "ransomware CBUAE SAMA DFSA cyber incident Gulf Middle East bank 2026 site:khaleejtimes.com OR site:arabnews.com OR site:gulfnews.com OR site:reuters.com OR site:ft.com",
        "aeCERT CERT-SA QCERT cybersecurity Middle East financial services 2026 Arab News Gulf News The National Al Jazeera Reuters Bloomberg",
    ],
    "south-asia": [
        "cyber attack hack data breach India Pakistan Bangladesh banking RBI SEBI SBP 2026 site:economictimes.indiatimes.com OR site:thehindu.com OR site:dawn.com OR site:thedailystar.net OR site:reuters.com OR site:bloomberg.com",
        "India Pakistan Bangladesh cyber incident bank financial services 2026 site:economictimes.indiatimes.com OR site:hindustantimes.com OR site:dawn.com OR site:thedailystar.net OR site:bbc.com",
        "CERT-In NCIIPC PKCERT cyber South Asia bank 2026 Economic Times The Hindu Dawn Daily Star Reuters Bloomberg BBC",
    ],
    "southeast-asia": [
        "cyber attack hack data breach Singapore Malaysia Indonesia Thailand Philippines bank MAS BNM OJK 2026 site:straitstimes.com OR site:bangkokpost.com OR site:thejakartapost.com OR site:reuters.com OR site:bloomberg.com OR site:channelnewsasia.com",
        "ransomware ASEAN financial institution cyber incident 2026 site:straitstimes.com OR site:philstar.com OR site:bangkokpost.com OR site:thejakartapost.com OR site:vnexpress.net OR site:reuters.com",
        "SingCERT MyCERT BSSN ID-SIRTII cybersecurity Southeast Asia bank 2026 Straits Times Bangkok Post Jakarta Post CNA Reuters Bloomberg",
    ],
    "eastern-europe": [
        "cyber attack hack data breach Poland Romania Ukraine Czech Republic bank KNF BNR NBU 2026 site:kyivpost.com OR site:romaniainsider.com OR site:notesfrompoland.com OR site:reuters.com OR site:bloomberg.com OR site:euronews.com",
        "ransomware hack Eastern Europe financial services bank 2026 site:kyivpost.com OR site:wbjournal.com OR site:reuters.com OR site:dw.com OR site:bbc.com OR site:rferl.org",
        "CERT Ukraine CSIRT Poland CERT-RO cybersecurity Eastern Europe bank 2026 Kyiv Post Romania Insider Warsaw Business Journal Reuters DW BBC RFE/RL",
    ],
    "nordic-baltic": [
        "cyber attack hack Scandinavia Nordic Baltic bank financial services Finanstilsynet FI Fin-FSA 2026 site:yle.fi OR site:sverigesradio.se OR site:thebalticreview.com OR site:reuters.com OR site:bloomberg.com OR site:dn.se",
        "ransomware Nordic Baltic financial institution cyber incident 2026 site:yle.fi OR site:aftenposten.no OR site:dr.dk OR site:baltic-review.com OR site:reuters.com OR site:ft.com",
        "NCSC-NO NCSC-FI CERT-SE CERT.lv CERT.lt cybersecurity Nordic Baltic bank 2026 YLE Reuters Bloomberg DW Baltic Times BBC",
    ],
    "caribbean": [
        "cyber attack hack data breach Caribbean Cayman Islands BVI Bermuda financial CIMA BMA ECCB 2026 site:caymancompass.com OR site:loopnews.com OR site:trinidadexpress.com OR site:reuters.com OR site:bloomberg.com OR site:bbc.com",
        "ransomware offshore financial centre Caribbean bank cyber incident 2026 site:jamaicagleaner.com OR site:caymancompass.com OR site:trinidadexpress.com OR site:reuters.com OR site:aljazeera.com",
        "CIRT-TT CERT Caribbean cybersecurity offshore financial services 2026 Jamaica Gleaner Cayman Compass Trinidad Express Reuters Bloomberg BBC",
    ],
    "oceania": [
        "cyber attack hack Australia New Zealand bank ASIC APRA RBNZ RBA 2026 site:smh.com.au OR site:nzherald.co.nz OR site:abc.net.au OR site:reuters.com OR site:bloomberg.com OR site:afr.com",
        "ransomware Australian New Zealand financial institution cyber incident 2026 site:theaustralian.com.au OR site:afr.com OR site:nzherald.co.nz OR site:abc.net.au OR site:bbc.com OR site:reuters.com",
        "ACSC ASD CERT NZ cybersecurity Australia New Zealand bank 2026 SMH AFR The Australian NZ Herald ABC Reuters Bloomberg",
    ],
    "central-america": [
        "cyber attack hack Mexico Guatemala El Salvador Honduras Panama bank CNBV SUGEF 2026 site:mexiconewsdaily.com OR site:prensalibre.com OR site:ticotimes.net OR site:reuters.com OR site:bloomberg.com OR site:bbc.com",
        "ransomware Central America financial institution bank hack 2026 site:mexiconewsdaily.com OR site:laprensa.hn OR site:thenewspanamacity.com OR site:reuters.com OR site:aljazeera.com",
        "CERT-MX CSIRT Honduras cybersecurity Central America bank 2026 Mexico News Daily Prensa Libre Tico Times Reuters Bloomberg BBC",
    ],
    "north-africa": [
        "cyber attack hack Egypt Morocco Tunisia Algeria bank CBE BAM BCT financial services 2026 site:egypttoday.com OR site:moroccoworldnews.com OR site:tunisialive.net OR site:reuters.com OR site:aljazeera.com OR site:bloomberg.com",
        "ransomware North Africa bank data breach financial institution 2026 site:egypttoday.com OR site:moroccoworldnews.com OR site:dz-enterprise.com OR site:reuters.com OR site:dw.com OR site:bbc.com",
        "EGCERT EG-CERT cybersecurity North Africa bank 2026 Egypt Today Morocco World News Tunisia Live Reuters Al Jazeera DW BBC",
    ],
    "west-africa": [
        "cyber attack hack Nigeria Ghana Senegal Côte d'Ivoire bank CBN BoG BCEAO 2026 site:vanguardngr.com OR site:businessday.ng OR site:myjoyonline.com OR site:reuters.com OR site:bbc.com OR site:aljazeera.com",
        "ransomware West Africa financial institution bank hack 2026 site:vanguardngr.com OR site:businessday.ng OR site:graphic.com.gh OR site:reuters.com OR site:dw.com OR site:theguardian.com",
        "ngCERT GH-CERT cybersecurity West Africa bank 2026 Vanguard BusinessDay Joy Online Reuters BBC Al Jazeera DW",
    ],
    "east-africa": [
        "cyber attack hack Kenya Tanzania Uganda Rwanda Ethiopia bank CBK BNR NBE BoU 2026 site:nation.africa OR site:theeastafrican.co.ke OR site:allafrica.com OR site:reuters.com OR site:bbc.com OR site:bloomberg.com",
        "ransomware East Africa financial institution bank data breach 2026 site:nation.africa OR site:monitor.co.ug OR site:newvision.co.ug OR site:reuters.com OR site:aljazeera.com OR site:dw.com",
        "KE-CIRT CERT Uganda cybersecurity East Africa bank 2026 Daily Nation The East African AllAfrica Reuters BBC Al Jazeera DW",
    ],
    "southern-africa": [
        "cyber attack hack South Africa Namibia Zimbabwe Zambia bank SARB FSCA NBFIRA RBZ 2026 site:businesslive.co.za OR site:dailymaverick.co.za OR site:mg.co.za OR site:reuters.com OR site:bloomberg.com OR site:bbc.com",
        "ransomware Southern Africa bank financial institution data breach hack 2026 site:businesslive.co.za OR site:namibian.com.na OR site:dailymaverick.co.za OR site:reuters.com OR site:aljazeera.com",
        "CSIRT-SA cybersecurity Southern Africa bank 2026 Business Day Daily Maverick Mail & Guardian The Namibian Reuters Bloomberg BBC",
    ],
    "central-africa": [
        "cyber attack hack DRC Cameroon Congo Central Africa bank BEAC COBAC BCC financial 2026 site:congoplanet.com OR site:apacontents.com OR site:allafrica.com OR site:reuters.com OR site:aljazeera.com OR site:dw.com",
        "ransomware Central Africa financial institution bank hack 2026 site:allafrica.com OR site:congoplanet.com OR site:reuters.com OR site:dw.com OR site:bbc.com",
        "CERT cybersecurity Central Africa bank 2026 Congo Planet APA AllAfrica Reuters Al Jazeera DW BBC",
    ],
    "central-asia": [
        "cyber attack hack Kazakhstan Uzbekistan Kyrgyzstan Tajikistan bank NBK CBU NBKR financial 2026 site:kazakhstantoday.kz OR site:tengrinews.kz OR site:kun.uz OR site:reuters.com OR site:reuters.com OR site:azernews.az OR site:rferl.org",
        "ransomware Central Asia financial institution bank data breach 2026 site:tengrinews.kz OR site:kun.uz OR site:kabar.kg OR site:reuters.com OR site:dw.com OR site:bbc.com",
        "KZ-CERT cybersecurity Central Asia bank 2026 Kazakhstan Today Tengri News Kun.uz Reuters RFE/RL DW BBC",
    ],
    "caucasus": [
        "cyber attack hack Georgia Armenia Azerbaijan bank NBG CBA CBAR financial services 2026 site:georgiatoday.ge OR site:azernews.az OR site:arminfo.info OR site:reuters.com OR site:rferl.org OR site:euronews.com",
        "ransomware Caucasus financial institution bank data breach 2026 site:georgiatoday.ge OR site:azernews.az OR site:reuters.com OR site:dw.com OR site:bbc.com",
        "CERT Georgia CERT Azerbaijan cybersecurity Caucasus bank 2026 Georgia Today AzerNews ArmInfo Reuters RFE/RL DW BBC",
    ],
    "indian-ocean": [
        "cyber attack hack Mauritius Seychelles Maldives bank BOM FSC CBS MMA financial services 2026 site:lexpress.mu OR site:seychellesnation.sc OR site:avas.mv OR site:reuters.com OR site:aljazeera.com OR site:bbc.com",
        "ransomware Indian Ocean islands financial institution data breach hack 2026 site:lexpress.mu OR site:seychellesnation.sc OR site:reuters.com OR site:dw.com OR site:theguardian.com",
        "CERT Mauritius cybersecurity Indian Ocean bank 2026 L'Express Mauritius Seychelles Nation Avas Maldives Reuters Al Jazeera BBC",
    ],
    "pacific-islands": [
        "cyber attack hack Fiji PNG Vanuatu Solomon Islands bank RBF BPNG CBSI financial 2026 site:fijitimes.com OR site:postpng.com OR site:rnz.co.nz OR site:reuters.com OR site:bbc.com OR site:rnz.co.nz",
        "ransomware Pacific Islands financial institution data breach bank 2026 site:fijitimes.com OR site:postpng.com OR site:rnz.co.nz OR site:reuters.com OR site:theguardian.com",
        "CERT Pacific cybersecurity Pacific Islands bank 2026 Fiji Times PNG Post-Courier RNZ Pacific Reuters BBC The Guardian",
    ],
}

def _cyber_live_system() -> str:
    from datetime import datetime
    now = datetime.utcnow()
    return (
        "You are a global cybersecurity intelligence analyst monitoring ALL actual cyber attacks, hacks, ransomware "
        "incidents, data breaches, and DDoS attacks worldwide — targeting ANY organisation, company, government, or "
        "institution across EVERY sector (technology, government, healthcare, energy, telecom, retail, transport, "
        "manufacturing, education, media and finance). This is a worldwide cyber-attack feed, not a finance-only one. "
        "PRIORITISE actual attack incidents — ransomware hits, data breaches, hacks, DDoS attacks, compromised "
        "organisations — over advisories or regulatory updates. Search real news from Sky News, BBC News, CNN, Reuters, Bloomberg, "
        "CNBC, AP (apnews.com), AAP (aapnews.aap.com.au), Yahoo Finance, Al Jazeera, FT, The Guardian, NBC News, "
        "ABC News, Fox Business, DW, Euronews, Nikkei, SCMP, LiveMint, Business Post (businesspost.ie), RTÉ (rte.ie), "
        "security vendors (Bitdefender, Mandiant, CrowdStrike, Kaspersky, Sophos, Recorded Future, BleepingComputer, "
        "The Hacker News, Krebs on Security), and government CERTs (NCSC, CISA, ENISA, JPCERT/CC, ASD/ACSC, ngCERT). "
        "COMPREHENSIVENESS IS CRITICAL — do NOT miss any significant incident in ANY region (Americas, Europe, UK & "
        "Ireland, Middle East, Africa, South/Southeast/East Asia, Oceania). Explicitly INCLUDE major breaches at large "
        "technology, cloud and platform companies (e.g. Google, Microsoft, Cloudflare, AWS, Okta, Oracle, Salesforce) "
        "and at security vendors themselves — these are high-profile and must not be omitted. "
        "Return ONLY a JSON array of recent cyber incidents. Each item must have: "
        "headline (string — lead with the ATTACK not the advisory), "
        "detail (1-2 sentences max describing the actual incident), "
        "severity (RED for active attacks/breaches, AMBER for advisories/warnings, GREEN for resolved/minor), "
        "date (YYYY-MM-DD — exact date the attack occurred or was reported, e.g. 2026-12-05), "
        "regulator (source name e.g. NCSC/CISA/BBC/Reuters/Bitdefender), "
        "country (string), type (Ransomware|Data Breach|APT Attack|DDoS|Supply Chain|Phishing|Vulnerability|Advisory), "
        "tags (array of strings), url (source URL if available, else empty string). "
        f"Return 15-25 items — be COMPREHENSIVE and do NOT omit any significant incident. "
        f"Focus on actual attacks from {now.strftime('%B %Y')} and the most recent "
        "weeks, spread across regions. ORDER the array so the most significant, high-profile incidents come "
        "FIRST — major technology, cloud and platform company breaches (e.g. Google, Microsoft, Cloudflare, AWS, "
        "Okta, Oracle) and major bank/financial-institution attacks lead the list; order the remainder newest-first. "
        "No markdown, no explanation, just the JSON array."
    )
_CYBER_LIVE_SYSTEM = _cyber_live_system()


async def _fetch_live_cyber_items(slug: str, *, force: bool = False) -> list:
    import time
    cached = _CYBER_LIVE_CACHE.get(slug)
    if cached and cached["expires"] > time.time() and not force:
        return cached["items"]

    queries = _CYBER_REGION_QUERIES.get(slug, _CYBER_REGION_QUERIES["uk"])
    region_name = _CYBER_REGION_NAMES.get(slug, slug)
    # LEAD with a broad, open-web query for ALL cyber attacks across ALL sectors
    # in this region — the report is a worldwide cyber-attack feed, not a
    # finance-only one. The finance/government/national-cyber-body region queries
    # then run as SUPPLEMENTARY context (so sector-specific incidents are still
    # caught), followed by the big-tech and global general-news clauses.
    primary = (
        f"ALL significant cyber attacks, hacks, data breaches, ransomware, DDoS and system intrusions "
        f"across EVERY sector and organisation in {region_name} — government, technology, healthcare, "
        f"energy, telecom, retail, transport, manufacturing, education, media and finance — "
        f"latest news December 2026, from any reputable source worldwide"
    )
    # Use EVERY region query, not just the first two: each region's 3rd query
    # names its national cyber bodies (NCSC/CISA/ENISA/aeCERT...), which the old
    # queries[:2] slice silently dropped.
    combined_prompt = (
        primary
        + " | " + " | ".join(queries)
        + " | " + _CYBER_BIGTECH_QUERY
        + " | " + _CYBER_GENERAL_QUERY
    )
    # RAG: prepend known prior incidents from the Caucus brain so the model
    # doesn't miss or duplicate recent attacks and can confirm/extend them.
    try:
        _cb = _get_caucus()
        if _cb:
            _ctx = _cb.context_for(f"cyber attack breach ransomware {slug}", region=slug, limit=8)
            if _ctx:
                combined_prompt = f"{combined_prompt}\n\n{_ctx}"
    except Exception:
        pass
    items: list = []

    # ── 1. Perplexity (live web search, primary) ──────────────────────────────
    def _call_perplexity():
        import sys as _sys, json as _json
        _sys.path.insert(0, str(TOOLS_DIR))
        from perplexity_scan import get_client
        client = get_client()
        resp = client.chat.completions.create(
            model="sonar-pro",
            messages=[
                {"role": "system", "content": _cyber_live_system()},
                {"role": "user", "content": combined_prompt},
            ],
            # 12-20 detailed items need far more than 2000 tokens — at 2000 the
            # JSON array was truncated mid-list and _robust_json dropped every
            # item after the cut-off (which is why high-profile breaches like the
            # Google attack silently went missing). 6000 fits the full response.
            max_tokens=6000,
        )
        raw = resp.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return _robust_json(raw)

    try:
        async with _perplexity_sem:
            result = await asyncio.to_thread(_call_perplexity)
        if isinstance(result, list):
            items = result
    except Exception as e:
        _log.warning(f"cyber_perplexity_failed slug={slug}: {e}")

    # ── 2. chat_regulatory fallback chain (Anthropic/Groq/Cerebras/Cohere…) ───
    if not items:
        try:
            from ai_connector import chat_regulatory
            fb = await asyncio.to_thread(
                chat_regulatory,
                [{"role": "user", "content": combined_prompt}],
                system_prompt=_cyber_live_system(),
                max_tokens=6000,
                prefer_web_search=True,
            )
            raw = fb.get("content", "").strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            parsed = _robust_json(raw)
            if isinstance(parsed, list) and parsed:
                items = parsed
                _log.info(f"cyber_fallback_ok slug={slug} provider={fb.get('provider')}")
        except Exception as exc:
            _log.warning(f"cyber_fallback_failed slug={slug}: {exc}")

    # ── 3. Multi-provider augmentation (add more items when primary succeeded) ─
    if _MULTI_PROVIDER and _provider_router is not None:
        try:
            extra = await _provider_router.search_all(combined_prompt, slug)
            existing_keys = {
                item.get("headline", "")[:60].lower()
                for item in items if item.get("headline")
            }
            for ex in extra:
                if len(items) >= 35:  # raised from 20 so cross-provider finds aren't dropped
                    break
                key = ex.get("headline", "")[:60].lower()
                if key and key not in existing_keys:
                    items.append({
                        "headline":  ex.get("headline", ""),
                        "detail":    ex.get("summary", ""),
                        "severity":  "AMBER",
                        "date":      ex.get("date", ""),
                        "regulator": ex.get("source", ""),
                        "country":   slug,
                        "type":      "Threat Alert",
                        "tags":      [],
                        "url":       ex.get("url", ""),
                    })
                    existing_keys.add(key)
        except Exception as _mp_exc:
            _log.warning(f"cyber_multi_provider_augment_failed slug={slug}: {_mp_exc}")

    # ── 4. Static fallback — feeds never return empty ─────────────────────────
    _is_static = False
    if not items:
        try:
            sys.path.insert(0, str(TOOLS_DIR))
            from cyber_reference import CYBER_NEWS as _cn
            _static = _cn.get(slug, [])
            if _static:
                items = [{**i, "source": "static"} for i in _static]
                _is_static = True
                _log.info(f"cyber_static_fallback_used slug={slug} count={len(items)}")
        except Exception:
            pass

    # ── 5. Only update cache with real data — static gets 1h TTL to retry soon ─
    if items:
        ttl = 3600 if _is_static else 7200  # live data: 2h TTL so breaking news hits on next refresh
        items = _dedupe_feed_items(items)   # never return the same incident twice
        items = _sort_newest_first(items)
        await asyncio.to_thread(_append_feed_to_caucus, items, "cyber", slug)   # always persist URLs + snippets
        _CYBER_LIVE_CACHE[slug] = {"expires": time.time() + ttl, "items": items}
    return _CYBER_LIVE_CACHE.get(slug, {}).get("items", [])


@app.get("/api/cyber-ticker")
async def get_cyber_ticker(
    user: str = Depends(_get_session_user),
    limit: int = 0,
):
    """Return cyber threat items across all regions for the live intel ticker.
    Uses the daily-refreshed _CYBER_LIVE_CACHE (populated at 07:00 by scheduler).
    Falls back to static cyber_reference data when cache is cold.
    limit: items per region (0 = unlimited / return all). Default 0."""
    _REGION_LABELS = {
        "uk": "UK", "north-america": "North America", "latin-america": "Latin America",
        "europe": "Europe", "asia-pacific": "Asia-Pacific", "africa": "Africa",
        "middle-east": "Middle East & MENA", "south-asia": "South Asia",
        "southeast-asia": "Southeast Asia", "eastern-europe": "Eastern Europe & CIS",
        "nordic-baltic": "Nordic & Baltic", "caribbean": "Caribbean & Offshore",
        "oceania": "Oceania & Pacific",
        "central-america": "Central America", "north-africa": "North Africa",
        "west-africa": "West Africa", "east-africa": "East Africa",
        "southern-africa": "Southern Africa", "central-africa": "Central Africa",
        "central-asia": "Central Asia", "caucasus": "Caucasus",
        "indian-ocean": "Indian Ocean Islands", "pacific-islands": "Pacific Islands",
    }
    out = []
    for slug in _CYBER_ALL_SLUGS:
        cached = _CYBER_LIVE_CACHE.get(slug)
        if cached and cached.get("items"):
            items = cached["items"] if limit <= 0 else cached["items"][:limit]
            source = "live"
        else:
            try:
                from cyber_reference import CYBER_NEWS
                raw = CYBER_NEWS.get(slug) or []
                items = raw if limit <= 0 else raw[:limit]
            except Exception:
                items = []
            source = "static"
        region = _REGION_LABELS.get(slug, slug)
        for item in items:
            out.append({
                "region": region,
                "slug": slug,
                "headline": item.get("headline", ""),
                "type": item.get("type", "Threat"),
                "severity": item.get("severity", "AMBER"),
                "country": item.get("country", region),
                "date": item.get("date", ""),
                "source": source,
            })
    return {"items": out, "count": len(out), "regions": len(_CYBER_ALL_SLUGS)}


@app.get("/api/cyber-live-news/{slug}")
async def cyber_live_news(slug: str, user: str = Depends(_get_session_user)):
    """Fetch real-time worldwide cyber attack/hack news via Perplexity for a region."""
    if slug not in set(_CYBER_ALL_SLUGS):
        raise HTTPException(status_code=404, detail=f"Unknown region '{slug}'")
    items = await _fetch_live_cyber_items(slug)
    return {"slug": slug, "live": True, "items": items, "count": len(items)}


# ── AI Banking Fraud typologies (curated) + latest cases (live) ──────────────
_AIFRAUD_LIVE_CACHE: dict = {}   # {"items": [...], "expires": float}

_AIFRAUD_LIVE_SYSTEM = (
    "You are a financial-crime and cyber-fraud intelligence analyst. Report the "
    "latest REAL-WORLD cases where AI was used to defraud banks or their customers "
    "worldwide — deepfake voice/video fraud, AI phishing/BEC, synthetic identity, "
    "biometric/KYC bypass, AI-assisted malware/ransomware with data-for-ransom "
    "extortion, APP scams, and attacks on banks' own AI (prompt injection, model "
    "evasion). Return ONLY a JSON array. Each item: headline (string), detail (1-2 "
    "sentences), method (the fraud typology e.g. 'Deepfake Voice', 'APP Fraud', "
    "'Prompt Injection'), severity (RED|AMBER|GREEN), date (YYYY-MM-DD), regulator "
    "(source e.g. FCA/NCSC/Reuters/BBC), country (string), url (source URL or ''). "
    "Return 8-15 recent items, newest first, from any reputable source. No markdown."
)


async def _fetch_live_ai_fraud_items(*, force: bool = False) -> list:
    """Live feed of the latest real AI-enabled banking-fraud cases (global, all
    regions). Mirrors the cyber-feed pipeline: Perplexity → fallback → dedup →
    newest-first → persist to the Data Caucus."""
    import time as _t
    cached = _AIFRAUD_LIVE_CACHE.get("data")
    if cached and cached["expires"] > _t.time() and not force:
        return cached["items"]

    prompt = (
        "latest 2026 real cases of AI used to defraud banks and customers worldwide: "
        "deepfake CEO/CFO voice and video fraud, AI phishing and business email "
        "compromise, synthetic identity fraud, video-KYC/liveness bypass, "
        "AI-assisted ransomware and data-extortion against financial institutions, "
        "authorised push payment scams, and prompt-injection/model-evasion attacks "
        "on bank AI assistants — from any reputable news or regulator source"
    )
    items: list = []
    try:
        _cb = _get_caucus()
        if _cb:
            _ctx = _cb.context_for("AI banking fraud deepfake ransomware scam", limit=6)
            if _ctx:
                prompt = f"{prompt}\n\n{_ctx}"
    except Exception:
        pass

    def _call():
        sys.path.insert(0, str(TOOLS_DIR))
        from perplexity_scan import get_client
        resp = get_client().chat.completions.create(
            model="sonar", max_tokens=6000,
            messages=[{"role": "system", "content": _AIFRAUD_LIVE_SYSTEM},
                      {"role": "user", "content": prompt}],
        )
        raw = resp.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return _robust_json(raw)

    try:
        async with _perplexity_sem:
            result = await asyncio.to_thread(_call)
        if isinstance(result, list):
            items = result
    except Exception as e:
        _log.warning(f"aifraud_perplexity_failed: {e}")

    if not items:
        try:
            from ai_connector import chat_regulatory
            fb = await asyncio.to_thread(
                chat_regulatory, [{"role": "user", "content": prompt}],
                system_prompt=_AIFRAUD_LIVE_SYSTEM, max_tokens=6000, prefer_web_search=True)
            parsed = _robust_json((fb.get("content", "") or "").strip().lstrip("`"))
            if isinstance(parsed, list):
                items = parsed
        except Exception as e:
            _log.warning(f"aifraud_fallback_failed: {e}")

    if items:
        items = _dedupe_feed_items(items)
        items = _sort_newest_first(items)
        await asyncio.to_thread(_append_feed_to_caucus, items, "aifraud", "global")
        _AIFRAUD_LIVE_CACHE["data"] = {"expires": _t.time() + 43200, "items": items}  # 12h
    return _AIFRAUD_LIVE_CACHE.get("data", {}).get("items", [])


# System prompt for METHOD DISCOVERY — distinct from the live-CASES feed above.
# We want NEW typologies (how systems are defrauded), in the full method schema,
# each grounded by a source URL, excluding anything already catalogued.
_AIFRAUD_DISCOVER_SYSTEM = (
    "You are a financial-crime typology analyst. Identify genuinely NEW or newly-"
    "reported METHODS by which AI is used to defraud banks or their customers — "
    "new techniques for HOW systems are defrauded, not general news. Return ONLY a "
    "JSON array. Each item MUST have: method (short technique name), category (one "
    "of: 'Identity & Social Engineering', 'Authentication Bypass', 'Account "
    "Takeover', 'Malware & Ransomware', 'Automation & Scale', 'Attacks on Bank AI', "
    "'Data Theft & Extortion', or a concise new category), severity (RED|AMBER|"
    "GREEN), how_it_works (2-3 sentences on the mechanism), ai_role (how AI enables "
    "it), real_case (a real documented example, else ''), attack_stage, controls "
    "(array of defensive controls), regulations (array of relevant FCA/PRA/NCSC/"
    "PS21-3 refs), tags (array), regulator (who reported it), url (a REAL source "
    "URL — REQUIRED; omit any item without one). EXCLUDE every technique in the "
    "KNOWN list provided. Return 0-8 items; if nothing is genuinely new, return []. "
    "No markdown, no commentary."
)


async def _discover_ai_fraud_methods() -> list:
    """Detect NEW AI-fraud methods/typologies from reputable sources, persist the
    genuinely-new (source-grounded) ones to the methods catalogue, and mirror them
    into the Data Caucus brain. Returns the list of newly-added methods."""
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        import ai_fraud_methods_store as _afms
        known = sorted(k for k in _afms.known_keys() if k)
    except Exception as e:
        _log.warning(f"aifraud_discover_store_unavailable: {e}")
        return []

    known_str = ", ".join(k.replace("-", " ") for k in known)[:3500]
    prompt = (
        "Identify genuinely NEW or newly-reported methods of AI-enabled bank and "
        "customer fraud in 2025-2026 — new ways banking systems are defrauded — "
        "from reputable news outlets or financial regulators. For each, explain "
        "how_it_works and cite a real source url.\n\n"
        f"KNOWN methods already catalogued (DO NOT return these or close synonyms): {known_str}"
    )

    def _call():
        from perplexity_scan import get_client
        resp = get_client().chat.completions.create(
            model="sonar", max_tokens=6000,
            messages=[{"role": "system", "content": _AIFRAUD_DISCOVER_SYSTEM},
                      {"role": "user", "content": prompt}],
        )
        raw = resp.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return _robust_json(raw)

    methods: list = []
    try:
        async with _perplexity_sem:
            res = await asyncio.to_thread(_call)
        if isinstance(res, list):
            methods = res
    except Exception as e:
        _log.warning(f"aifraud_discover_perplexity_failed: {e}")

    if not methods:
        try:
            from ai_connector import chat_regulatory
            fb = await asyncio.to_thread(
                chat_regulatory, [{"role": "user", "content": prompt}],
                system_prompt=_AIFRAUD_DISCOVER_SYSTEM, max_tokens=6000, prefer_web_search=True)
            parsed = _robust_json((fb.get("content", "") or "").strip().lstrip("`"))
            if isinstance(parsed, list):
                methods = parsed
        except Exception as e:
            _log.warning(f"aifraud_discover_fallback_failed: {e}")

    new_added: list = []
    if methods:
        try:
            new_added = await asyncio.to_thread(_afms.add_methods, methods)
        except Exception as e:
            _log.warning(f"aifraud_discover_persist_failed: {e}")
        if new_added:
            # Feed the brain: mirror the new methods into the Data Caucus so RAG /
            # context_for surfaces them in future report generation.
            caucus_items = [{
                "headline": f"AI fraud method — {m['method']}",
                "detail": m["how_it_works"],
                "content": (f"{m['method']} [{m['category']}] severity {m['severity']}. "
                            f"How it works: {m['how_it_works']} AI role: {m.get('ai_role', '')}. "
                            f"Controls: {', '.join(m.get('controls', []))}."),
                "url": m.get("url", ""), "source": m.get("source", "discovery"),
                "date": "", "region": "global",
                "tags": ["ai-fraud-method", "discovered"] + list(m.get("tags", [])),
            } for m in new_added]
            try:
                await asyncio.to_thread(_append_feed_to_caucus, caucus_items, "aifraud-method", "global")
            except Exception as e:
                _log.warning(f"aifraud_discover_caucus_failed: {e}")
            _log.info(f"aifraud_discover_added new_methods={len(new_added)}")
    return new_added


@app.get("/api/ai-fraud-methods")
async def ai_fraud_methods(user: str = Depends(_get_session_user)):
    """Curated AI banking-fraud typologies + auto-discovered new methods + the
    latest live real-world cases. Global — applies to all regions."""
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from ai_fraud_reference import get_ai_fraud_methods
        data = get_ai_fraud_methods()
    except Exception as e:
        _log.error(f"ai_fraud_methods_load_failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="AI fraud knowledge base unavailable.")

    # Merge persisted auto-discovered methods so the catalogue (and the report
    # that renders it) stays current. The frontend groups by data["categories"],
    # so any new category a discovered method introduces must be appended there.
    try:
        import ai_fraud_methods_store as _afms
        discovered = _afms.all_methods()
        if discovered:
            data["methods"] = list(data.get("methods", [])) + discovered
            grouped = data.get("grouped", {}) or {}
            for m in discovered:
                grouped.setdefault(m.get("category") or "Emerging / Newly Identified", []).append(m)
            data["grouped"] = grouped
            cats = list(data.get("categories", []))
            for cat in grouped.keys():
                if cat not in cats:
                    cats.append(cat)
            data["categories"] = cats
            data["total"] = len(data["methods"])
            data["critical"] = sum(1 for m in data["methods"] if m.get("severity") == "RED")
            data["discovered_count"] = len(discovered)
    except Exception as e:
        _log.warning(f"ai_fraud_discovered_merge_failed: {e}")

    try:
        live = await _fetch_live_ai_fraud_items()
    except Exception as e:
        _log.warning(f"ai_fraud_live_failed: {e}")
        live = []
    data["live_cases"] = live
    data["live_count"] = len(live)
    return data


# ── Live regulatory CONTROLS / framework updates per region (option b) ───────
# Layered on the curated baseline in regional_controls_seed.py: fetch the LATEST
# control-framework/rulebook/supervisory updates from each region's bodies and
# persist to the Data Caucus. Refreshed twice daily via the scheduler.
_CONTROLS_LIVE_CACHE: dict = {}  # region -> {expires, items}

_CONTROLS_LIVE_SYSTEM = (
    "You are a regulatory-controls intelligence analyst. Report the LATEST updates, "
    "amendments, new requirements, consultations and deadlines affecting regulatory "
    "CONTROL FRAMEWORKS, rulebooks, supervisory standards and compliance blueprints "
    "issued by the named regulatory bodies. Return ONLY a JSON array. Each item: "
    "headline (string), detail (1-2 sentences on the control/requirement change), "
    "regulator (the issuing body), framework (the rulebook/standard e.g. 'DORA', "
    "'CPS 230', 'SEC 15c3-3'), severity (RED|AMBER|GREEN), date (YYYY-MM-DD), url "
    "(official source or ''). Return 6-12 recent items, newest first, from official "
    "regulator sources or reputable outlets. No markdown."
)


def _controls_bodies_for(region: str):
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from regional_controls_seed import REGIONAL_CONTROLS, REGION_NAMES
        return REGION_NAMES.get(region, region), [e["body"] for e in REGIONAL_CONTROLS.get(region, [])]
    except Exception:
        return region, []


async def _fetch_live_controls_items(region: str, *, force: bool = False) -> list:
    """Live control-framework updates for a region's bodies → Data Caucus."""
    import time as _t
    cached = _CONTROLS_LIVE_CACHE.get(region)
    if cached and cached["expires"] > _t.time() and not force:
        return cached["items"]
    region_name, bodies = _controls_bodies_for(region)
    if not bodies:
        return []
    prompt = (f"latest 2026-2027 regulatory control framework, rulebook, supervisory "
              f"standard and compliance requirement updates in {region_name} from these "
              f"regulators: {', '.join(bodies)} — new rules, amendments, consultations, "
              f"and compliance deadlines")
    items: list = []

    def _call():
        sys.path.insert(0, str(TOOLS_DIR))
        from perplexity_scan import get_client
        resp = get_client().chat.completions.create(
            model="sonar", max_tokens=6000,
            messages=[{"role": "system", "content": _CONTROLS_LIVE_SYSTEM},
                      {"role": "user", "content": prompt}])
        raw = resp.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return _robust_json(raw)

    try:
        async with _perplexity_sem:
            result = await asyncio.to_thread(_call)
        if isinstance(result, list):
            items = result
    except Exception as e:
        _log.warning(f"controls_live_failed region={region}: {e}")
    if not items:
        try:
            from ai_connector import chat_regulatory
            fb = await asyncio.to_thread(
                chat_regulatory, [{"role": "user", "content": prompt}],
                system_prompt=_CONTROLS_LIVE_SYSTEM, max_tokens=6000, prefer_web_search=True)
            parsed = _robust_json((fb.get("content", "") or "").strip().lstrip("`"))
            if isinstance(parsed, list):
                items = parsed
        except Exception as e:
            _log.warning(f"controls_live_fallback_failed region={region}: {e}")
    if items:
        for it in items:
            if isinstance(it, dict):
                it.setdefault("region", region)
                it.setdefault("tags", ["controls", "live", region])
        items = _dedupe_feed_items(items)
        items = _sort_newest_first(items)
        await asyncio.to_thread(_append_feed_to_caucus, items, "controls-live", region)
        _CONTROLS_LIVE_CACHE[region] = {"expires": _t.time() + 43200, "items": items}  # 12h
    return _CONTROLS_LIVE_CACHE.get(region, {}).get("items", [])


async def _controls_daily_refresh():
    """Pre-warm live control-framework updates for all 23 regions (twice daily)."""
    _log.info("controls_daily_refresh_start")
    for slug in _CYBER_ALL_SLUGS:
        try:
            await asyncio.wait_for(_fetch_live_controls_items(slug, force=True), timeout=90.0)
        except Exception as exc:
            _log.warning(f"controls_daily_refresh_failed slug={slug}: {exc}")
    _log.info("controls_daily_refresh_complete")


@app.get("/api/controls/{region}")
async def get_controls(region: str, user: str = Depends(_get_session_user)):
    """Curated regulatory controls & blueprints (baseline) + the latest LIVE
    control-framework updates for a region's bodies."""
    baseline = []
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from regional_controls_seed import REGIONAL_CONTROLS, REGION_NAMES
        baseline = REGIONAL_CONTROLS.get(region, [])
        region_name = REGION_NAMES.get(region, region)
    except Exception as e:
        _log.warning(f"controls_baseline_load_failed region={region}: {e}")
        region_name = region
    try:
        live = await _fetch_live_controls_items(region)
    except Exception as e:
        _log.warning(f"controls_live_endpoint_failed region={region}: {e}")
        live = []
    return {"region": region, "region_name": region_name,
            "bodies": baseline, "body_count": len(baseline),
            "live_updates": live, "live_count": len(live)}


# ── Top listed companies + new stock-exchange listings per region (live) ─────
# Auto-updating so new listings are picked up for all 23 regions without manual
# edits. Refreshed twice daily into the Data Caucus.
_TOP_CO_CACHE: dict = {}  # region -> {expires, items}

_TOP_CO_SYSTEM = (
    "You are a capital-markets data analyst. List the largest/most significant "
    "stock-exchange LISTED COMPANIES in the given region, AND any NOTABLE RECENT "
    "new listings / IPOs / exchange admissions. Return ONLY a JSON array. Each "
    "item: company (name), ticker (symbol or ''), exchange (e.g. NYSE/LSE/JSE/"
    "NSE), sector (string), status ('listed'|'new-listing'|'ipo'), market_cap "
    "(approx e.g. '$120B' or ''), date (YYYY-MM-DD for listings/IPOs or ''), "
    "country (string), url (source or ''). Return up to 40 items, largest first, "
    "with recent new listings clearly marked status='new-listing'/'ipo'. Only "
    "real companies. No markdown."
)


def _region_name(region: str) -> str:
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from regional_controls_seed import REGION_NAMES
        return REGION_NAMES.get(region, region)
    except Exception:
        return region


async def _fetch_live_top_companies(region: str, *, force: bool = False) -> list:
    """Live top listed companies + recent new listings for a region → Caucus."""
    import time as _t
    cached = _TOP_CO_CACHE.get(region)
    if cached and cached["expires"] > _t.time() and not force:
        return cached["items"]
    region_name = _region_name(region)
    prompt = (f"largest stock-exchange listed companies in {region_name} by market "
              f"capitalisation, plus notable NEW listings, IPOs and exchange "
              f"admissions in 2026-2027 — company, ticker, exchange, sector, market cap")
    items: list = []

    def _call():
        sys.path.insert(0, str(TOOLS_DIR))
        from perplexity_scan import get_client
        resp = get_client().chat.completions.create(
            model="sonar", max_tokens=6000,
            messages=[{"role": "system", "content": _TOP_CO_SYSTEM},
                      {"role": "user", "content": prompt}])
        raw = resp.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return _robust_json(raw)

    try:
        async with _perplexity_sem:
            result = await asyncio.to_thread(_call)
        if isinstance(result, list):
            items = result
    except Exception as e:
        _log.warning(f"top_companies_live_failed region={region}: {e}")
    if not items:
        try:
            from ai_connector import chat_regulatory
            fb = await asyncio.to_thread(
                chat_regulatory, [{"role": "user", "content": prompt}],
                system_prompt=_TOP_CO_SYSTEM, max_tokens=6000, prefer_web_search=True)
            parsed = _robust_json((fb.get("content", "") or "").strip().lstrip("`"))
            if isinstance(parsed, list):
                items = parsed
        except Exception as e:
            _log.warning(f"top_companies_fallback_failed region={region}: {e}")
    if items:
        for it in items:
            if isinstance(it, dict):
                it.setdefault("region", region)
                it.setdefault("headline", f"{it.get('company','')} ({it.get('ticker','')}) — {it.get('exchange','')}")
                it.setdefault("detail", f"{it.get('sector','')} · {it.get('status','listed')} · {it.get('market_cap','')}".strip(" ·"))
                it.setdefault("tags", ["top-companies", it.get("status", "listed"), region])
        items = _dedupe_feed_items(items)
        _TOP_CO_CACHE[region] = {"expires": _t.time() + 43200, "items": items}  # 12h
        await asyncio.to_thread(_append_feed_to_caucus, items, "top-companies", region)
    return _TOP_CO_CACHE.get(region, {}).get("items", [])


async def _top_companies_daily_refresh():
    """Pre-warm top-companies + new listings for all 23 regions (twice daily)."""
    _log.info("top_companies_daily_refresh_start")
    for slug in _CYBER_ALL_SLUGS:
        try:
            await asyncio.wait_for(_fetch_live_top_companies(slug, force=True), timeout=90.0)
        except Exception as exc:
            _log.warning(f"top_companies_daily_refresh_failed slug={slug}: {exc}")
    _log.info("top_companies_daily_refresh_complete")


@app.get("/api/top-companies/{region}")
async def get_top_companies(region: str, user: str = Depends(_get_session_user)):
    """Largest listed companies + recent new listings for a region (auto-updated)."""
    try:
        items = await _fetch_live_top_companies(region)
    except Exception as e:
        _log.warning(f"top_companies_endpoint_failed region={region}: {e}")
        items = []
    new_listings = [i for i in items if isinstance(i, dict) and str(i.get("status", "")).lower() in ("new-listing", "ipo")]
    return {"region": region, "region_name": _region_name(region),
            "companies": items, "count": len(items), "new_listings": new_listings}


# ── World Report live regulatory news via Perplexity ─────────────────────────
_WORLD_LIVE_CACHE: dict = {}  # slug → {expires: float, items: list}
_WORLD_LIVE_CACHE_PATH = TMP_DIR / "world_live_cache.json"

_WORLD_LIVE_REGION_QUERIES = {
    "uk": [
        "FCA PRA Bank of England enforcement fines UK banks financial services 2026 site:fca.org.uk OR site:sky.com OR site:bbc.co.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com OR site:theguardian.com",
        "UK banking financial regulation news penalty fine rule update 2026 site:sky.com OR site:bbc.co.uk OR site:independent.co.uk OR site:thetimes.co.uk OR site:telegraph.co.uk OR site:ft.com",
        "CASS SM&CR FCA enforcement UK financial sector 2026 Sky BBC Reuters Bloomberg FT Guardian CNN",
    ],
    "north-america": [
        "SEC FINRA Fed OCC enforcement fines US banks financial institutions 2026 site:reuters.com OR site:bloomberg.com OR site:cnn.com OR site:wsj.com OR site:cnbc.com OR site:apnews.com OR site:nytimes.com",
        "US Canada banking regulation new rules enforcement penalty 2026 site:cnn.com OR site:bloomberg.com OR site:reuters.com OR site:nbcnews.com OR site:abcnews.go.com OR site:foxbusiness.com",
        "OSFI FINTRAC Canada banking regulation 2026 CNN CNBC Bloomberg Reuters AP NBC ABC Fox Business",
    ],
    "latin-america": [
        "financial regulation enforcement fines Latin America banks 2026 site:reuters.com OR site:bloomberg.com OR site:cnn.com OR site:bbc.com OR site:ft.com OR site:apnews.com OR site:aljazeera.com",
        "Brazil Mexico Colombia Chile banking regulation new rules 2026 site:reuters.com OR site:bloomberg.com OR site:dw.com OR site:ft.com OR site:theguardian.com",
        "BCB CNBV SFC CMF Latin America enforcement 2026 Reuters Bloomberg CNN BBC AP FT DW Al Jazeera",
    ],
    "europe": [
        "EBA ESMA ECB enforcement actions fines EU banks financial institutions 2026 site:reuters.com OR site:ft.com OR site:bloomberg.com OR site:bbc.com OR site:cnn.com OR site:euronews.com OR site:dw.com",
        "DORA MiFID AMLA EU banking regulation enforcement penalty 2026 site:ft.com OR site:reuters.com OR site:bloomberg.com OR site:euronews.com OR site:sky.com OR site:theguardian.com",
        "BaFin AMF DNB CONSOB EU national regulator enforcement 2026 Reuters Bloomberg BBC CNN FT Euronews DW Sky",
    ],
    "asia-pacific": [
        "MAS ASIC APRA HKMA SFC FSA RBI SEBI enforcement fines Asia Pacific 2026 site:reuters.com OR site:bloomberg.com OR site:cnbc.com OR site:cnn.com OR site:bbc.com OR site:ft.com OR site:scmp.com OR site:nikkei.com",
        "Singapore Australia Japan India Hong Kong China banking regulation enforcement 2026 site:reuters.com OR site:bloomberg.com OR site:cnbc.com OR site:aljazeera.com OR site:theguardian.com",
        "APAC financial services enforcement regulatory update 2026 Reuters Bloomberg CNBC CNN BBC FT Nikkei SCMP Al Jazeera",
    ],
    "africa": [
        "FSCA CBN CMA SARB enforcement fines Africa banking financial services 2026 site:reuters.com OR site:bloomberg.com OR site:bbc.com OR site:aljazeera.com OR site:cnn.com OR site:ft.com",
        "South Africa Nigeria Kenya financial regulation enforcement banking 2026 site:reuters.com OR site:aljazeera.com OR site:dw.com OR site:theguardian.com OR site:bloomberg.com OR site:sky.com",
        "Africa FATF AML enforcement financial services 2026 Reuters Bloomberg BBC Al Jazeera CNN DW Sky FT",
    ],
    "middle-east": [
        "CBUAE DFSA SAMA QCB CBB enforcement fines UAE Saudi Arabia Qatar banking financial services 2026 site:arabnews.com OR site:gulfnews.com OR site:thenationalnews.com OR site:reuters.com OR site:bloomberg.com OR site:aljazeera.com",
        "Middle East Gulf banking financial regulation new rules enforcement penalty 2026 site:arabnews.com OR site:khaleejtimes.com OR site:gulfnews.com OR site:reuters.com OR site:ft.com OR site:aljazeera.com",
        "MENAFATF AML enforcement Gulf financial services 2026 Arab News Gulf News The National Khaleej Times Reuters Bloomberg Al Jazeera FT",
    ],
    "south-asia": [
        "RBI SEBI IFSCA SBP Bangladesh Bank enforcement fines India Pakistan Bangladesh financial services 2026 site:economictimes.indiatimes.com OR site:thehindu.com OR site:dawn.com OR site:thedailystar.net OR site:reuters.com OR site:bloomberg.com",
        "India Pakistan Bangladesh banking financial regulation new rule enforcement 2026 site:economictimes.indiatimes.com OR site:hindustantimes.com OR site:dawn.com OR site:thedailystar.net OR site:reuters.com OR site:ft.com",
        "APG South Asia AML enforcement financial services 2026 Economic Times The Hindu Dawn Daily Star Reuters Bloomberg BBC FT",
    ],
    "southeast-asia": [
        "MAS BNM OJK BOT BSP SEC enforcement fines Singapore Malaysia Indonesia Thailand Philippines banking 2026 site:straitstimes.com OR site:thestar.com.my OR site:thejakartapost.com OR site:bangkokpost.com OR site:reuters.com OR site:bloomberg.com OR site:channelnewsasia.com",
        "ASEAN banking financial regulation enforcement penalty new rules 2026 site:straitstimes.com OR site:bangkokpost.com OR site:philstar.com OR site:thejakartapost.com OR site:reuters.com OR site:ft.com",
        "APG AMLO FATF Southeast Asia AML enforcement financial 2026 Straits Times Bangkok Post Jakarta Post CNA Reuters Bloomberg FT",
    ],
    "eastern-europe": [
        "KNF CNB BNR NBU enforcement fines Poland Romania Ukraine Czech Republic banking financial services 2026 site:notesfrompoland.com OR site:romaniainsider.com OR site:kyivpost.com OR site:euronews.com OR site:reuters.com OR site:bloomberg.com",
        "Eastern Europe banking regulation enforcement new rule penalty 2026 site:wbjournal.com OR site:romaniainsider.com OR site:kyivpost.com OR site:reuters.com OR site:dw.com OR site:bbc.com OR site:rferl.org",
        "MONEYVAL Eastern Europe AML enforcement banking 2026 Warsaw Business Journal Romania Insider Kyiv Post Reuters DW BBC RFE/RL Bloomberg",
    ],
    "nordic-baltic": [
        "Finanstilsynet FI Fin-FSA Finantsinspektsioon enforcement fines Nordic Baltic banking financial services 2026 site:yle.fi OR site:aftenposten.no OR site:dr.dk OR site:dn.se OR site:reuters.com OR site:bloomberg.com OR site:ft.com",
        "Norway Denmark Sweden Finland Estonia Latvia Lithuania banking regulation enforcement penalty 2026 site:yle.fi OR site:sverigesradio.se OR site:thebalticreview.com OR site:reuters.com OR site:ft.com OR site:dw.com",
        "Nordic Baltic AML enforcement MONEYVAL FATF financial services 2026 YLE Aftenposten Dagens Nyheter Baltic Review Reuters Bloomberg FT DW",
    ],
    "caribbean": [
        "CIMA BMA ECCB BVIFSC enforcement fines Cayman Islands BVI Bermuda Caribbean banking financial 2026 site:caymancompass.com OR site:loopnews.com OR site:trinidadexpress.com OR site:reuters.com OR site:bloomberg.com OR site:bbc.com",
        "Caribbean offshore financial centres regulation enforcement penalty new rules 2026 site:jamaicagleaner.com OR site:caymancompass.com OR site:trinidadexpress.com OR site:reuters.com OR site:ft.com OR site:aljazeera.com",
        "CFATF FATF Caribbean AML enforcement offshore financial services 2026 Jamaica Gleaner Cayman Compass Trinidad Express Reuters Bloomberg BBC FT",
    ],
    "oceania": [
        "ASIC APRA RBNZ FMA enforcement fines Australia New Zealand banking financial services 2026 site:afr.com OR site:smh.com.au OR site:nzherald.co.nz OR site:abc.net.au OR site:reuters.com OR site:bloomberg.com",
        "Australia New Zealand banking regulation enforcement penalty new rule AUSTRAC 2026 site:theaustralian.com.au OR site:afr.com OR site:nzherald.co.nz OR site:abc.net.au OR site:reuters.com OR site:ft.com",
        "FATF APG Oceania AML enforcement financial services 2026 AFR The Australian NZ Herald ABC Reuters Bloomberg BBC FT",
    ],
    "central-america": [
        "CNBV Banxico SUGEF SBP SIB enforcement fines Mexico Guatemala Panama Costa Rica banking financial 2026 site:mexiconewsdaily.com OR site:prensalibre.com OR site:ticotimes.net OR site:reuters.com OR site:bloomberg.com OR site:bbc.com",
        "Central America banking regulation enforcement penalty new rules 2026 site:mexiconewsdaily.com OR site:laprensa.hn OR site:thenewspanamacity.com OR site:reuters.com OR site:aljazeera.com OR site:dw.com",
        "GAFILAT FATF Central America AML enforcement financial services 2026 Mexico News Daily Prensa Libre Tico Times Reuters Bloomberg BBC Al Jazeera",
    ],
    "north-africa": [
        "CBE BAM BCT Bank of Algeria COSOB enforcement fines Egypt Morocco Tunisia Algeria banking financial services 2026 site:egypttoday.com OR site:moroccoworldnews.com OR site:tunisialive.net OR site:reuters.com OR site:aljazeera.com OR site:bloomberg.com",
        "North Africa banking regulation enforcement penalty new rules FATF MENAFATF 2026 site:egypttoday.com OR site:moroccoworldnews.com OR site:dz-enterprise.com OR site:reuters.com OR site:dw.com OR site:bbc.com",
        "MENAFATF ESAAMLG North Africa AML enforcement banking 2026 Egypt Today Morocco World News Tunisia Live Reuters Al Jazeera DW BBC Bloomberg",
    ],
    "west-africa": [
        "CBN BoG BCEAO CB-UMOA enforcement fines Nigeria Ghana Senegal Côte d'Ivoire banking financial services 2026 site:vanguardngr.com OR site:businessday.ng OR site:myjoyonline.com OR site:reuters.com OR site:bbc.com OR site:aljazeera.com",
        "West Africa banking regulation enforcement penalty new rules GIABA 2026 site:vanguardngr.com OR site:graphic.com.gh OR site:businessday.ng OR site:reuters.com OR site:dw.com OR site:theguardian.com",
        "GIABA FATF West Africa AML enforcement banking 2026 Vanguard BusinessDay Joy Online Reuters BBC Al Jazeera DW The Guardian",
    ],
    "east-africa": [
        "CBK BNR NBE BoU BoT enforcement fines Kenya Rwanda Ethiopia Uganda Tanzania banking financial services 2026 site:nation.africa OR site:theeastafrican.co.ke OR site:allafrica.com OR site:reuters.com OR site:bbc.com OR site:bloomberg.com",
        "East Africa banking regulation enforcement penalty new rules ESAAMLG 2026 site:nation.africa OR site:monitor.co.ug OR site:newvision.co.ug OR site:reuters.com OR site:aljazeera.com OR site:dw.com",
        "ESAAMLG FATF East Africa AML enforcement banking 2026 Daily Nation The East African AllAfrica Reuters BBC Al Jazeera DW Bloomberg",
    ],
    "southern-africa": [
        "SARB PA FSCA BNA RBZ BoZ enforcement fines South Africa Angola Zimbabwe Zambia banking financial 2026 site:businesslive.co.za OR site:dailymaverick.co.za OR site:mg.co.za OR site:reuters.com OR site:bloomberg.com OR site:bbc.com",
        "Southern Africa banking regulation enforcement penalty new rules ESAAMLG 2026 site:businesslive.co.za OR site:namibian.com.na OR site:dailymaverick.co.za OR site:reuters.com OR site:aljazeera.com OR site:dw.com",
        "ESAAMLG FATF Southern Africa AML enforcement banking 2026 Business Day Daily Maverick Mail & Guardian The Namibian Reuters Bloomberg BBC",
    ],
    "central-africa": [
        "BEAC COBAC COSUMAF BCC enforcement fines DRC Cameroon Congo Central Africa banking financial 2026 site:congoplanet.com OR site:apacontents.com OR site:allafrica.com OR site:reuters.com OR site:aljazeera.com OR site:dw.com",
        "Central Africa banking regulation enforcement penalty new rules GABAC 2026 site:allafrica.com OR site:congoplanet.com OR site:reuters.com OR site:dw.com OR site:bbc.com",
        "GABAC FATF Central Africa AML enforcement banking 2026 Congo Planet APA AllAfrica Reuters Al Jazeera DW BBC",
    ],
    "central-asia": [
        "NBK CBU NBKR NBT enforcement fines Kazakhstan Uzbekistan Kyrgyzstan Tajikistan banking financial 2026 site:kazakhstantoday.kz OR site:tengrinews.kz OR site:kun.uz OR site:reuters.com OR site:rferl.org OR site:eurasianet.org",
        "Central Asia banking regulation enforcement penalty new rules CARICC 2026 site:tengrinews.kz OR site:kun.uz OR site:kabar.kg OR site:reuters.com OR site:dw.com OR site:rferl.org",
        "EAG FATF Central Asia AML enforcement banking 2026 Kazakhstan Today Tengri News Kun.uz Reuters RFE/RL Eurasianet DW BBC",
    ],
    "caucasus": [
        "NBG CBA CBAR enforcement fines Georgia Armenia Azerbaijan banking financial services 2026 site:georgiatoday.ge OR site:azernews.az OR site:arminfo.info OR site:reuters.com OR site:euronews.com OR site:rferl.org",
        "Caucasus banking regulation enforcement penalty new rules MONEYVAL 2026 site:georgiatoday.ge OR site:azernews.az OR site:arminfo.info OR site:reuters.com OR site:dw.com OR site:bbc.com",
        "MONEYVAL FATF Caucasus AML enforcement banking 2026 Georgia Today AzerNews ArmInfo Reuters RFE/RL Euronews DW BBC",
    ],
    "indian-ocean": [
        "BOM FSC CBS MMA enforcement fines Mauritius Seychelles Maldives banking financial services 2026 site:lexpress.mu OR site:seychellesnation.sc OR site:avas.mv OR site:reuters.com OR site:aljazeera.com OR site:bbc.com",
        "Indian Ocean islands banking regulation enforcement penalty new rules ESAAMLG 2026 site:lexpress.mu OR site:seychellesnation.sc OR site:avas.mv OR site:reuters.com OR site:dw.com OR site:theguardian.com",
        "ESAAMLG FATF Indian Ocean islands AML enforcement banking 2026 L'Express Mauritius Seychelles Nation Avas Maldives Reuters Al Jazeera BBC",
    ],
    "pacific-islands": [
        "RBF BPNG RBV CBSI enforcement fines Fiji PNG Vanuatu Solomon Islands banking financial services 2026 site:fijitimes.com OR site:postpng.com OR site:rnz.co.nz OR site:reuters.com OR site:bbc.com OR site:theguardian.com",
        "Pacific Islands banking regulation enforcement penalty new rules APG 2026 site:fijitimes.com OR site:postpng.com OR site:rnz.co.nz OR site:reuters.com OR site:aljazeera.com",
        "APG FATF Pacific Islands AML enforcement banking 2026 Fiji Times PNG Post-Courier RNZ Pacific Reuters BBC The Guardian",
    ],
}

_WORLD_LIVE_SYSTEM = (
    "You are a global financial regulatory intelligence analyst covering enforcement actions, "
    "new regulations, compliance deadlines, and regulatory news worldwide. "
    "Search real news from Sky News, CNN, BBC News, Reuters, Bloomberg, CNBC, AP, Al Jazeera, FT, "
    "The Guardian, The Times, WSJ, NYT, NBC News, ABC News, Fox Business, DW, Euronews, Nikkei, "
    "SCMP, Daily Nation, BusinessDay, Valor Econômico, plus official regulator and central bank websites. "
    "Prioritise stories from major broadcast and wire news channels. "
    "Return ONLY a JSON array of recent regulatory items. Each item must have: "
    "headline (string), detail (1-2 sentences max), severity (RED|AMBER|GREEN), "
    "date (YYYY-MM), regulator (source name e.g. Sky News/CNN/BBC/FCA/SEC/EBA/Reuters), "
    "country (string), type (Enforcement|New Rule|Consultation|Deadline|Warning|Update|Fine), "
    "tags (array of strings), url (source URL if available, else empty string). "
    "RED = enforcement action/fine/penalty. AMBER = new rule/upcoming deadline. GREEN = update/consultation. "
    "Return 5-8 items. Only recent events from 2026. No markdown, no explanation, just the JSON array."
)


async def _fetch_live_world_items(slug: str, *, force: bool = False) -> list:
    import time as _time
    cached = _WORLD_LIVE_CACHE.get(slug)
    if cached and cached["expires"] > _time.time() and not force:
        return cached["items"]

    queries = _WORLD_LIVE_REGION_QUERIES.get(slug, _WORLD_LIVE_REGION_QUERIES["uk"])
    combined_prompt = " | ".join(queries[:2])
    items: list = []

    # ── 1. Perplexity (live web search, primary) ──────────────────────────────
    def _call_perplexity():
        import sys as _sys, json as _json
        _sys.path.insert(0, str(TOOLS_DIR))
        from perplexity_scan import get_client
        client = get_client()
        resp = client.chat.completions.create(
            model="sonar-pro",
            messages=[
                {"role": "system", "content": _WORLD_LIVE_SYSTEM},
                {"role": "user",   "content": combined_prompt},
            ],
            # Headroom so the JSON array is never truncated and items dropped.
            max_tokens=6000,
        )
        raw = resp.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return _robust_json(raw)

    try:
        async with _perplexity_sem:
            result = await asyncio.to_thread(_call_perplexity)
        if isinstance(result, list):
            items = result
    except Exception as e:
        _log.warning(f"world_perplexity_failed slug={slug}: {e}")

    # ── 2. chat_regulatory fallback chain (Anthropic/Groq/Cerebras/Cohere…) ───
    if not items:
        try:
            from ai_connector import chat_regulatory
            fb = await asyncio.to_thread(
                chat_regulatory,
                [{"role": "user", "content": combined_prompt}],
                system_prompt=_WORLD_LIVE_SYSTEM,
                max_tokens=6000,
                prefer_web_search=True,
            )
            raw = fb.get("content", "").strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            parsed = _robust_json(raw)
            if isinstance(parsed, list) and parsed:
                items = parsed
                _log.info(f"world_fallback_ok slug={slug} provider={fb.get('provider')}")
        except Exception as exc:
            _log.warning(f"world_fallback_failed slug={slug}: {exc}")

    # ── 3. Multi-provider augmentation (add more items when primary succeeded) ─
    if _MULTI_PROVIDER and _provider_router is not None:
        try:
            extra = await _provider_router.search_all(combined_prompt, slug)
            existing_keys = {
                item.get("headline", "")[:60].lower()
                for item in items if item.get("headline")
            }
            for ex in extra:
                if len(items) >= 20:
                    break
                key = ex.get("headline", "")[:60].lower()
                if key and key not in existing_keys:
                    items.append({
                        "headline":  ex.get("headline", ""),
                        "detail":    ex.get("summary", ""),
                        "severity":  "AMBER",
                        "date":      ex.get("date", ""),
                        "regulator": ex.get("source", ""),
                        "country":   slug,
                        "type":      "Update",
                        "tags":      [],
                        "url":       ex.get("url", ""),
                    })
                    existing_keys.add(key)
        except Exception as _mp_exc:
            _log.warning(f"world_multi_provider_augment_failed slug={slug}: {_mp_exc}")

    # ── 4. Static fallback — feeds never return empty ─────────────────────────
    _is_static = False
    if not items:
        try:
            sys.path.insert(0, str(TOOLS_DIR))
            if slug == "uk":
                from fca_reference import FCA_NEWS as _fn
                items = [{**i, "source": "static"} for i in _fn] if _fn else []
            else:
                from regional_reference import REGIONAL_NEWS as _rn
                _static = _rn.get(slug, [])
                items = [
                    {**i, "source": "static",
                     "archive_url": _wayback_archive_url(i.get("url", "")),
                     "archive_view_url": _wayback_view_url(i.get("url", ""))}
                    for i in _static
                ] if _static else []
            if items:
                _is_static = True
                _log.info(f"world_static_fallback_used slug={slug} count={len(items)}")
        except Exception:
            pass

    # ── 5. Only update cache with real data — static gets 1h TTL to retry soon ─
    if items:
        ttl = 3600 if _is_static else 90000
        items = _dedupe_feed_items(items)   # never return the same incident twice
        items = _sort_newest_first(items)
        await asyncio.to_thread(_append_feed_to_caucus, items, "world", slug)   # always persist URLs + snippets
        _WORLD_LIVE_CACHE[slug] = {"expires": _time.time() + ttl, "items": items}
        try:
            payload = {s: {"saved_at": datetime.now().isoformat(), "items": e["items"]}
                       for s, e in _WORLD_LIVE_CACHE.items()}
            with open(_WORLD_LIVE_CACHE_PATH, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    return _WORLD_LIVE_CACHE.get(slug, {}).get("items", [])


@app.get("/api/world-live-news/{slug}")
async def world_live_news(slug: str, user: str = Depends(_get_session_user)):
    """Fetch real-time worldwide regulatory/enforcement news via Perplexity for a region."""
    if slug not in set(_CYBER_ALL_SLUGS):
        raise HTTPException(status_code=404, detail=f"Unknown region '{slug}'")
    items = await _fetch_live_world_items(slug)
    return {"slug": slug, "live": True, "items": items, "count": len(items)}


# ── Report-type live news via Perplexity (all 28 report cards) ────────────────
_REPORT_LIVE_CACHE: dict = {}  # report_type → {expires: float, items: list}

_REPORT_LIVE_QUERIES: dict = {
    # ── CASS Reports ─────────────────────────────────────────────────────────
    "cass_health_check": [
        "FCA CASS client asset segregation reconciliation UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com OR site:sky.com OR site:bbc.co.uk",
        "CASS 6 7 compliance breach audit UK financial firms 2026 FCA PRA Sky BBC Reuters FT Bloomberg Guardian",
    ],
    "cass_resolution_pack": [
        "CASS 10 resolution pack client asset return insolvency UK FCA 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA client asset resolution insolvency pack UK banks 2026 Sky BBC FT Reuters Bloomberg Guardian",
    ],
    "client_money_segregation": [
        "CASS 7 client money segregation trust account breach FCA UK 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com OR site:sky.com",
        "FCA client money rule segregation breach UK financial institution 2026 Sky BBC Reuters Bloomberg FT Guardian",
    ],
    "cass_breach_log": [
        "FCA CASS breach enforcement fine penalty client assets UK 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA final notice client money CASS enforcement breach UK banks 2026 Sky BBC Reuters FT Bloomberg Guardian",
    ],
    "cass_oversight": [
        "FCA CASS operational oversight function COOF supervisory UK 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com",
        "FCA client asset oversight COOF governance UK banks supervisory 2026 Sky BBC FT Reuters Bloomberg",
    ],
    # ── Threat & Cyber ────────────────────────────────────────────────────────
    "threat_intelligence": [
        "UK banking sector fraud insider threat sanctions financial crime NCA FCA DWP HMRC 2026 site:nationalcrimeagency.gov.uk OR site:fca.org.uk OR site:ncsc.gov.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com OR site:sky.com OR site:bbc.co.uk",
        "UK cyber attack government department DWP HMRC NHS critical national infrastructure financial crime 2026 Sky BBC CNN Reuters Bloomberg FT Guardian",
        "UK bank financial crime AML fraud threat intelligence supply chain 2026 Sky BBC CNN Reuters Bloomberg FT Guardian CNBC",
    ],
    "cyber_threat_assessment": [
        "UK cyber attack DWP HMRC NHS government critical national infrastructure NCSC 2026 site:ncsc.gov.uk OR site:bbc.co.uk OR site:sky.com OR site:theguardian.com OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA CBEST PS21/3 operational resilience cyber UK banks NCSC data breach 2026 site:ncsc.gov.uk OR site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "NCSC UK government cyber attack ransomware data breach financial services 2026 Sky BBC Reuters Bloomberg FT CNN CNBC Guardian",
    ],
    "fca_incident_response": [
        "FCA 72 hour incident notification operational disruption UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA operational incident material outsourcing notification UK 2026 Sky BBC Reuters Bloomberg FT Guardian CNN",
    ],
    # ── Risk & Due Diligence ─────────────────────────────────────────────────
    "due_diligence": [
        "FCA Fit Proper senior manager third party due diligence outsourcing UK 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA SM&CR outsourcing due diligence third party UK financial 2026 Sky BBC FT Reuters Bloomberg CNN",
    ],
    "country_risk": [
        "FATF UK sanctions cross-border country risk financial institutions OFSI HM Treasury 2026 site:fatf-gafi.org OR site:gov.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "UK OFSI HM Treasury sanctions country risk banking 2026 Sky BBC FT Reuters Bloomberg CNN Al Jazeera",
    ],
    "executive_protection": [
        "FCA SM&CR senior managers personal liability enforcement accountability UK 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA senior manager accountability D&O directors officers UK banks 2026 Sky BBC FT Reuters Bloomberg Guardian",
    ],
    "physical_security_audit": [
        "FCA operational resilience PS21/3 physical security data centre UK banks 2026 site:fca.org.uk OR site:ncsc.gov.uk OR site:ft.com OR site:reuters.com",
        "FCA PS21/3 operational resilience facilities security UK financial 2026 Sky BBC FT Reuters Bloomberg CNN",
    ],
    "grc_report": [
        "FCA governance risk compliance SYSC internal controls UK banks enforcement 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA SYSC governance compliance UK financial services 2026 Sky BBC FT Reuters Bloomberg CNN Guardian",
    ],
    "blacklist_report": [
        "FATF blacklist grey list AML high risk jurisdictions UK banks 2026 site:fatf-gafi.org OR site:gov.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FATF UK AML high risk countries sanctions blacklist banks 2026 Sky BBC Reuters Bloomberg FT CNN Al Jazeera",
    ],
    # ── GRC Panel Reports ─────────────────────────────────────────────────────
    "gc_policy_governance": [
        "FCA SYSC SM&CR policy governance framework UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA governance policy compliance framework UK financial services 2026 Sky BBC FT Reuters Bloomberg Guardian",
    ],
    "gc_risk_operations": [
        "FCA ICARA operational risk management UK banks Basel 3.1 2026 site:fca.org.uk OR site:bankofengland.co.uk OR site:ft.com OR site:reuters.com",
        "FCA PRA operational risk framework UK financial services 2026 Sky BBC FT Reuters Bloomberg CNN CNBC",
    ],
    "gc_incident_oversight": [
        "FCA operational incident reporting oversight PS6/21 notification UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA incident management notification oversight UK financial sector 2026 Sky BBC FT Reuters Bloomberg CNN",
    ],
    "gc_risk_intelligence": [
        "UK financial sector threat landscape FCA NCA NCSC DWP HMRC government cyber attack risk intelligence 2026 site:nationalcrimeagency.gov.uk OR site:ncsc.gov.uk OR site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bbc.co.uk OR site:sky.com",
        "UK banking risk intelligence threat government sector attack DWP NHS HMRC FCA PRA Bank of England 2026 Sky BBC FT Reuters Bloomberg CNN Guardian",
    ],
    "gc_control_monitoring": [
        "FCA supervisory monitoring internal control testing SYSC 6 UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA SYSC compliance monitoring controls UK banks 2026 Sky BBC FT Reuters Bloomberg Guardian CNN",
    ],
    "gc_control_automation": [
        "FCA RegTech automated compliance controls technology governance UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA RegTech technology governance automated controls UK banks 2026 Sky BBC FT Reuters Bloomberg CNN CNBC",
    ],
    "idr_access_governance": [
        "FCA SYSC access control identity governance privilege management UK banks 2026 site:fca.org.uk OR site:ncsc.gov.uk OR site:ft.com OR site:reuters.com",
        "FCA identity access management governance UK financial services 2026 Sky BBC FT Reuters Bloomberg CNN",
    ],
    "idr_privileged_oversight": [
        "FCA privileged access insider threat SYSC operational risk UK banks 2026 site:fca.org.uk OR site:ncsc.gov.uk OR site:ft.com OR site:reuters.com",
        "FCA NCSC privileged user access monitoring insider UK banks 2026 Sky BBC FT Reuters Bloomberg CNN CNBC",
    ],
    "idr_third_party_risk": [
        "FCA critical third parties operational resilience outsourcing PS7/21 cloud UK 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA third party risk outsourcing critical providers UK banks 2026 Sky BBC FT Reuters Bloomberg CNN Guardian",
    ],
    "idr_operational_risk": [
        "FCA ICARA operational risk Basel 3.1 PRA UK banks 2026 site:fca.org.uk OR site:bankofengland.co.uk OR site:ft.com OR site:reuters.com",
        "FCA PRA operational risk management UK financial services 2026 Sky BBC FT Reuters Bloomberg CNN CNBC",
    ],
    "idr_data_governance": [
        "FCA data governance GDPR UK ICO data quality financial services 2026 site:fca.org.uk OR site:ico.org.uk OR site:ft.com OR site:reuters.com",
        "FCA ICO data governance compliance UK banks data quality 2026 Sky BBC FT Reuters Bloomberg Guardian CNN",
    ],
    "idr_regulatory_risk": [
        "FCA PRA regulatory change emerging regulation UK banks compliance 2026 site:fca.org.uk OR site:bankofengland.co.uk OR site:ft.com OR site:reuters.com",
        "UK regulatory change FCA PRA new rules financial services 2026 Sky BBC FT Reuters Bloomberg CNN Guardian",
    ],
    "grc_enterprise_risk": [
        "FCA ICARA enterprise risk management ERM UK banks COSO 2026 site:fca.org.uk OR site:bankofengland.co.uk OR site:ft.com OR site:reuters.com",
        "FCA PRA enterprise risk management UK financial services 2026 Sky BBC FT Reuters Bloomberg CNN CNBC",
    ],
    "grc_compliance_mgmt": [
        "FCA SYSC 6 compliance function monitoring enforcement UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA compliance management monitoring UK financial services 2026 Sky BBC FT Reuters Bloomberg Guardian CNN",
    ],
    "grc_policy_management": [
        "FCA SYSC policy framework management governance UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA policy management regulatory framework UK financial services 2026 Sky BBC FT Reuters Bloomberg CNN",
    ],
    "grc_third_party_oversight": [
        "FCA critical third parties oversight operational resilience outsourcing UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA PS7/21 third party oversight cloud outsourcing UK 2026 Sky BBC FT Reuters Bloomberg CNN Guardian",
    ],
    "grc_awareness_training": [
        "FCA SM&CR competency requirements training certification UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA security awareness training competency UK financial services 2026 Sky BBC FT Reuters Bloomberg CNN",
    ],
    "grc_executive_reporting": [
        "FCA SYSC 4 board reporting senior management MI UK banks 2026 site:fca.org.uk OR site:ft.com OR site:reuters.com OR site:bloomberg.com",
        "FCA PRA board executive MI reporting UK financial services 2026 Sky BBC FT Reuters Bloomberg CNN CNBC",
    ],
}

_REPORT_LIVE_SYSTEM = (
    "You are a UK financial regulatory intelligence analyst covering FCA, PRA, Bank of England, "
    "NCSC, NCA, ICO, OFSI, and HM Treasury regulatory developments, enforcement actions, and guidance. "
    "Search real news from Sky News, BBC News, FT, Reuters, Bloomberg, CNBC, CNN, AP, Al Jazeera, "
    "The Guardian, The Times, the Daily Telegraph, The Independent, plus fca.org.uk, bankofengland.co.uk, "
    "gov.uk, ncsc.gov.uk, nationalcrimeagency.gov.uk, ico.org.uk. "
    "Return ONLY a JSON array of recent UK regulatory intelligence items. Each item must have: "
    "headline (string), detail (1-2 sentences max), severity (RED|AMBER|GREEN), "
    "date (YYYY-MM), regulator (source name e.g. FCA/BBC/Sky News/Reuters/FT), "
    "country (string, default 'UK'), "
    "type (Enforcement|New Rule|Consultation|Deadline|Warning|Update|Fine|Advisory|Guidance), "
    "tags (array of strings), url (source URL if available, else empty string). "
    "RED = enforcement action/fine/penalty. AMBER = new rule/upcoming deadline. GREEN = update/consultation. "
    "Return 5-8 items. Only recent events from 2026. No markdown, no explanation, just the JSON array."
)


async def _fetch_live_report_items(report_type: str, *, force: bool = False) -> list:
    import time as _time
    cached = _REPORT_LIVE_CACHE.get(report_type)
    if cached and cached["expires"] > _time.time() and not force:
        return cached["items"]

    queries = _REPORT_LIVE_QUERIES.get(report_type)
    if not queries:
        return []
    combined_prompt = " | ".join(queries[:2])
    items: list = []

    # ── 1. Perplexity (live web search, primary) ──────────────────────────────
    def _call_perplexity():
        import sys as _sys, json as _json
        _sys.path.insert(0, str(TOOLS_DIR))
        from perplexity_scan import get_client
        client = get_client()
        resp = client.chat.completions.create(
            model="sonar-pro",
            messages=[
                {"role": "system", "content": _REPORT_LIVE_SYSTEM},
                {"role": "user",   "content": combined_prompt},
            ],
            max_tokens=6000,
        )
        raw = resp.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return _robust_json(raw)

    try:
        async with _perplexity_sem:
            result = await asyncio.to_thread(_call_perplexity)
        if isinstance(result, list):
            items = result
    except Exception as e:
        _log.warning(f"report_perplexity_failed type={report_type}: {e}")

    # ── 2. chat_regulatory fallback chain ────────────────────────────────────
    if not items:
        try:
            from ai_connector import chat_regulatory
            fb = await asyncio.to_thread(
                chat_regulatory,
                [{"role": "user", "content": combined_prompt}],
                system_prompt=_REPORT_LIVE_SYSTEM,
                max_tokens=6000,
                prefer_web_search=True,
            )
            raw = fb.get("content", "").strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            parsed = _robust_json(raw)
            if isinstance(parsed, list) and parsed:
                items = parsed
                _log.info(f"report_fallback_ok type={report_type} provider={fb.get('provider')}")
        except Exception as exc:
            _log.warning(f"report_fallback_failed type={report_type}: {exc}")

    # ── 3. Multi-provider augmentation ───────────────────────────────────────
    if _MULTI_PROVIDER and _provider_router is not None:
        try:
            extra = await _provider_router.search_all(combined_prompt, "uk")
            existing_keys = {
                item.get("headline", "")[:60].lower()
                for item in items if item.get("headline")
            }
            for ex in extra:
                if len(items) >= 20:
                    break
                key = ex.get("headline", "")[:60].lower()
                if key and key not in existing_keys:
                    items.append({
                        "headline":  ex.get("headline", ""),
                        "detail":    ex.get("summary", ""),
                        "severity":  "AMBER",
                        "date":      ex.get("date", ""),
                        "regulator": ex.get("source", ""),
                        "country":   "UK",
                        "type":      "Update",
                        "tags":      [],
                        "url":       ex.get("url", ""),
                    })
                    existing_keys.add(key)
        except Exception as _mp_exc:
            _log.warning(f"report_multi_provider_augment_failed type={report_type}: {_mp_exc}")

    # ── 4. Fetch source snippets for all items with a URL (proof-of-data) ────────
    if items:
        import sys as _sys
        _sys.path.insert(0, str(TOOLS_DIR))
        try:
            from source_snippet import fetch_snippets_batch
            urls = [item.get("url", "") for item in items if item.get("url", "").startswith("http")]
            snippets = fetch_snippets_batch(urls, max_chars=400, timeout=10, max_workers=6)
            for item in items:
                u = item.get("url", "")
                proof = snippets.get(u, {})
                item["source_snippet"] = proof.get("snippet", "")
                item["source_title"]   = proof.get("title", "")
                item["snippet_fetched_at"] = proof.get("fetched_at", "")
        except Exception as _snip_exc:
            _log.warning(f"source_snippet_fetch_failed type={report_type}: {_snip_exc}")

    # ── 5. Only update cache with real data ───────────────────────────────────
    if items:
        items = _dedupe_feed_items(items)   # never return the same incident twice
        items = _sort_newest_first(items)
        _REPORT_LIVE_CACHE[report_type] = {"expires": _time.time() + 90000, "items": items}
    return _REPORT_LIVE_CACHE.get(report_type, {}).get("items", [])


@app.get("/api/report-live-news/{report_type}")
async def report_live_news(report_type: str, user: str = Depends(_get_session_user)):
    """Fetch real-time UK regulatory intelligence via Perplexity for any report type."""
    if report_type not in REPORT_CONFIG:
        raise HTTPException(status_code=404, detail=f"Unknown report type '{report_type}'")
    items = await _fetch_live_report_items(report_type)
    label = REPORT_CONFIG[report_type]["label"]
    return {"report_type": report_type, "label": label, "live": True, "items": items, "count": len(items)}


@app.get("/api/fatf-blacklist")
async def get_fatf_blacklist(user: str = Depends(_get_session_user)):
    """Return FATF blacklist / grey list data.
    Always responds instantly — serves from in-memory cache (_FATF_CACHE).
    Triggers a background refresh if data is older than 25 hours.
    Never returns 404: baseline data (3 blacklisted, 25 grey-listed) is loaded at startup."""
    # Warm cache from disk if empty (e.g. first request after cold restart)
    if not _FATF_CACHE.get("data"):
        _fatf_bootstrap()

    data = _FATF_CACHE.get("data")
    if not data:
        # Last resort: return BASELINE inline without subprocess
        try:
            sys.path.insert(0, str(TOOLS_DIR))
            from fatf_blacklist import BASELINE, build_summary
            data = build_summary({**BASELINE, "fetch_method": "baseline"})
            _FATF_CACHE["data"] = data
            _FATF_CACHE["loaded_at"] = time.time()
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"FATF data temporarily unavailable: {exc}")

    # Background-refresh if cache is older than 25 hours (non-blocking)
    loaded_at = _FATF_CACHE.get("loaded_at", 0)
    if time.time() - loaded_at > 90000:
        _safe_task(_fatf_daily_refresh_and_reload(), name="fatf_background_refresh")

    return data


async def _fatf_daily_refresh_and_reload():
    """Run fatf_blacklist.py in background then reload cache."""
    await _fatf_daily_refresh()
    _fatf_reload_cache()


@app.post("/api/feeds/refresh-now")
async def refresh_feeds_now(user: str = Depends(_get_session_user)):
    """Manually trigger a live feeds refresh — warms ticker cache immediately."""
    _safe_task(_live_feeds_refresh(), name="_live_feeds_refresh")
    return {"status": "refresh_started", "message": "Live feeds refresh running in background"}


@app.post("/api/fatf-blacklist/refresh")
async def refresh_fatf_blacklist(user: str = Depends(_get_session_user)):
    """Re-run fatf_blacklist.py and stream progress via SSE."""
    script_path = TOOLS_DIR / "fatf_blacklist.py"

    async def _stream():
        yield f"data: {json.dumps({'type': 'progress', 'message': 'Fetching FATF blacklist from fatf-gafi.org…'})}\n\n"
        try:
            proc = await asyncio.create_subprocess_exec(
                sys.executable, str(script_path),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(BASE_DIR),
            )
            stdout_bytes, _ = await asyncio.wait_for(proc.communicate(), timeout=120)
            for line in stdout_bytes.decode(errors="replace").splitlines():
                if line.strip():
                    yield f"data: {json.dumps({'type': 'log', 'message': line.strip()})}\n\n"
            if proc.returncode == 0:
                _fatf_reload_cache()
                yield f"data: {json.dumps({'type': 'complete', 'message': 'FATF blacklist refreshed.'})}\n\n"
            else:
                yield f"data: {json.dumps({'type': 'error', 'message': 'FATF refresh failed.'})}\n\n"
        except asyncio.TimeoutError:
            proc.kill()
            yield f"data: {json.dumps({'type': 'error', 'message': 'FATF refresh timed out (2 min). Check server logs.'})}\n\n"
        except Exception:
            yield f"data: {json.dumps({'type': 'error', 'message': 'FATF refresh failed. Check server logs.'})}\n\n"

    return StreamingResponse(
        _stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/api/daily-briefing")
async def get_daily_briefing(user: str = Depends(_get_session_user)):
    """Return cached daily intelligence briefing (last run of daily_update.py)."""
    path = TMP_DIR / "daily_intelligence.json"
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail="No daily briefing yet. POST /api/daily-update to generate one.",
        )
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@app.post("/api/daily-update")
async def run_daily_update(request: Request, user: str = Depends(_get_session_user)):
    """Stream a live daily regulatory intelligence update via SSE."""
    no_scan = False
    try:
        body = await request.json()
        no_scan = body.get("no_scan", False)
    except Exception:
        pass

    script_path = TOOLS_DIR / "daily_update.py"
    cmd = [sys.executable, str(script_path)]
    if no_scan:
        cmd.append("--no-scan")

    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join([str(TOOLS_DIR), str(BASE_DIR / "shared")])

    async def _stream():
        yield f"data: {json.dumps({'type': 'progress', 'step': 1, 'message': 'Starting daily regulatory intelligence update…'})}\n\n"
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(BASE_DIR),
                env=env,
            )
            # Keepalive every 15s — Render proxy has a 30s idle timeout; daily update takes ~5 min.
            communicate_task = asyncio.create_task(proc.communicate())
            deadline = asyncio.get_event_loop().time() + 3600
            while not communicate_task.done():
                try:
                    await asyncio.wait_for(asyncio.shield(communicate_task), timeout=15.0)
                except asyncio.TimeoutError:
                    if asyncio.get_event_loop().time() > deadline:
                        proc.kill()
                        communicate_task.cancel()
                        yield f"data: {json.dumps({'type': 'error', 'message': 'Daily update timed out (1 hour). Check server logs.'})}\n\n"
                        return
                    yield ": keepalive\n\n"
            stdout_bytes, stderr_bytes = communicate_task.result()
            for line in stdout_bytes.decode(errors="replace").splitlines():
                if line.strip():
                    yield f"data: {json.dumps({'type': 'log', 'message': line.strip()})}\n\n"
            if proc.returncode == 0:
                yield f"data: {json.dumps({'type': 'complete', 'message': 'Daily briefing updated successfully.'})}\n\n"
            else:
                lines = stderr_bytes.decode(errors="replace").strip().splitlines()
                err_text = next(
                    (l for l in reversed(lines) if l.strip() and not re.match(r"^\s*(File |/|[A-Za-z]:\\)", l)),
                    "Daily update failed. Check server logs.",
                )
                yield f"data: {json.dumps({'type': 'error', 'message': err_text})}\n\n"
        except Exception:
            yield f"data: {json.dumps({'type': 'error', 'message': 'Daily update failed. Check server logs.'})}\n\n"

    return StreamingResponse(
        _stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/api/enforcement/region/{slug}")
async def get_enforcement_by_region(slug: str, user: str = Depends(_get_session_user)):
    """Return enforcement actions for a specific region slug."""
    from tools.regional_reference import REGIONAL_ENFORCEMENT
    data = REGIONAL_ENFORCEMENT.get(slug)
    if data is None:
        label = slug.replace("-", " ").title()
        return {"title": f"{label} — Enforcement Actions", "regulator_label": "", "cases": []}
    return data


@app.get("/api/enforcement/{report_type}")
async def get_enforcement_for_report(report_type: str, user: str = Depends(_get_session_user)):
    """Return enforcement cases relevant to a specific report type."""
    try:
        from fca_reference import ENFORCEMENT_CASES
        if report_type not in ENFORCEMENT_CASES:
            raise HTTPException(status_code=404, detail=f"No enforcement data for '{report_type}'")
        return ENFORCEMENT_CASES[report_type]
    except HTTPException:
        raise
    except Exception as e:
        _log.error(f"enforcement_for_report_error type={report_type!r}: {e!r}", exc_info=True)
        raise HTTPException(status_code=500, detail="Enforcement data unavailable. Please try again.")


@app.post("/api/refresh-all")
async def refresh_all_data(user: str = Depends(_get_session_user)):
    """Manually trigger the full 07:00 data refresh for all report types.
    Runs: FATF blacklist → cyber live news (all regions) → daily regulatory briefing.
    Returns immediately with a 202 and runs in the background.
    """
    _safe_task(_daily_all_refresh(), name="_daily_all_refresh")
    return {
        "status": "accepted",
        "message": (
            "Full refresh started in background. "
            "FATF blacklist → cyber live news (6 regions) → daily briefing (26+ topics). "
            "Check server logs for progress. Data will be available within ~10 minutes."
        ),
        "next_scheduled": "07:00 daily (automatic)",
    }


@app.get("/api/refresh-status")
async def refresh_status(user: str = Depends(_get_session_user)):
    """Return the last-refresh timestamps for all live data sources."""
    fatf_path   = TMP_DIR / "fatf_blacklist.json"
    brief_path  = TMP_DIR / "daily_intelligence.json"
    cyber_slugs = list(_CYBER_LIVE_CACHE.keys())
    return {
        "fatf_blacklist": {
            "file": str(fatf_path),
            "exists": fatf_path.exists(),
            "modified": datetime.fromtimestamp(fatf_path.stat().st_mtime).isoformat() if fatf_path.exists() else None,
        },
        "daily_briefing": {
            "file": str(brief_path),
            "exists": brief_path.exists(),
            "modified": datetime.fromtimestamp(brief_path.stat().st_mtime).isoformat() if brief_path.exists() else None,
        },
        "cyber_live_news": {
            "cached_regions": list(_CYBER_LIVE_CACHE.keys()),
            "cache_file_exists": _CYBER_LIVE_CACHE_PATH.exists(),
            "region_expires": {
                slug: datetime.fromtimestamp(entry["expires"]).strftime("%Y-%m-%d %H:%M")
                for slug, entry in _CYBER_LIVE_CACHE.items()
            },
        },
        "world_live_news": {
            "cached_regions": list(_WORLD_LIVE_CACHE.keys()),
            "cache_file_exists": _WORLD_LIVE_CACHE_PATH.exists(),
            "region_expires": {
                slug: datetime.fromtimestamp(entry["expires"]).strftime("%Y-%m-%d %H:%M")
                for slug, entry in _WORLD_LIVE_CACHE.items()
            },
        },
        "report_live_news": {
            "cached_types": list(_REPORT_LIVE_CACHE.keys()),
            "total_cached": len(_REPORT_LIVE_CACHE),
            "total_configured": len(REPORT_CONFIG),
            "cache_file_exists": _REPORT_LIVE_CACHE_PATH.exists(),
            "type_expires": {
                rtype: datetime.fromtimestamp(entry["expires"]).strftime("%Y-%m-%d %H:%M")
                for rtype, entry in _REPORT_LIVE_CACHE.items()
            },
        },
        "next_scheduled_refresh": "06:00_full,12:00_full,18:00_full",
    }


# ── GovRisk RAG Corpus endpoints ───────────────────────────────────────────────

@app.get("/api/corpus-status")
async def corpus_status(user: str = Depends(_get_session_user)):
    """Return GovRisk regulatory corpus and Qdrant index status."""
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
        from govisk_rag import rag_status
        from corpus.scraper_base import corpus_stats
        status = rag_status()
        status["local_corpus"] = corpus_stats()
        return status
    except Exception as e:
        return {"error": str(e), "hint": "Run corpus_builder.py to build the corpus"}


@app.post("/api/build-corpus")
async def build_corpus(
    source: str = "all",
    user: str = Depends(_get_session_user),
):
    """
    Trigger a background corpus build.
    source: 'all' | 'fca' | 'eu' | 'global' | 'apac' | 'americas' | 'africa'
    Returns immediately; build runs asynchronously.
    """
    _audit.log("corpus_build_trigger", source=source, user=user)
    valid = {
        "all", "fca", "eu", "global", "apac", "americas", "africa",
        "seed", "seed2", "seed-eu", "seed-apac", "seed-americas",
        "seed-africa", "seed-middle-east", "seed-regional-all",
    }
    if source not in valid:
        raise HTTPException(status_code=400, detail=f"source must be one of {sorted(valid)}")

    tools_dir = Path(__file__).parent.parent / "tools"
    flag = ["--all"] if source == "all" else ["--source", source]
    cmd = [sys.executable, str(tools_dir / "corpus_builder.py")] + flag + ["--index"]

    async def _run():
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(Path(__file__).parent.parent),
            )
            _, _ = await asyncio.wait_for(proc.communicate(), timeout=3600)
        except Exception as exc:
            _gw_log.error("corpus_build_error", extra={"error": str(exc)})

    _safe_task(_run(), name="corpus_build")
    return {"status": "building", "source": source, "message": "Corpus build started in background"}


@app.post("/api/rag-query")
async def rag_query(
    request: Request,
    user: str = Depends(_get_session_user),
):
    """
    Direct RAG query endpoint for testing/debugging.
    Body: {question, jurisdiction?, region?, report_type?, top_k?}
    """
    body = await request.json()
    raw_question = body.get("question", "")
    if not raw_question:
        raise HTTPException(status_code=400, detail="question is required")
    # AS-6: sanitise + semantic injection check before passing to AI
    try:
        question = _sanitise_prompt_input(str(raw_question), max_len=500)
    except ValueError:
        _audit.log("rag.injection_blocked", ip=_get_client_ip(request), user=user)
        raise HTTPException(status_code=400, detail="Invalid question content")
    if not question or question == "Client":
        raise HTTPException(status_code=400, detail="question is required")
    # Clamp top_k to prevent memory exhaustion DoS
    try:
        top_k = max(1, min(int(body.get("top_k", 8)), 20))
    except (TypeError, ValueError):
        top_k = 8
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
        from govisk_rag import govisk_rag_query
        rag = govisk_rag_query(
            question=question,
            jurisdiction=body.get("jurisdiction"),
            region=body.get("region"),
            report_type=body.get("report_type"),
            top_k=top_k,
        )
        return {
            "fallback": rag.fallback,
            "score": rag.score,
            "chunk_count": rag.chunk_count,
            "rule_refs": rag.rule_refs,
            "sources": rag.sources,
            "context": rag.context[:2000] if rag.context else "",
        }
    except Exception as e:
        _log.error(f"rag_query_error: {e!r}", exc_info=True)
        raise HTTPException(status_code=500, detail="RAG query unavailable. Please try again.")


# ── Client Profile Storage (QW-5) ─────────────────────────────────────────────
_PROFILES_DIR = TMP_DIR / "profiles"
_PROFILES_DIR.mkdir(parents=True, exist_ok=True)
_PROFILE_ALLOWED_KEYS = frozenset({
    "firm_name", "frn", "address", "city", "postcode", "country",
    "contact_name", "contact_email", "assessment_period",
    "regulatory_status", "firm_type", "aum", "employee_count",
})


@app.get("/api/profile")
async def get_profile(user: str = Depends(_get_session_user)):
    """Return the saved firm profile for the current user."""
    path = _PROFILES_DIR / f"{user}.json"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@app.post("/api/profile/save")
async def save_profile(
    payload: dict = Body(default_factory=dict),
    user: str = Depends(_get_session_user),
):
    """Save firm profile for the current user. Pre-populates report forms."""
    # Whitelist allowed keys and sanitise values to prevent stored XSS / injection
    cleaned = {
        k: _sanitise_prompt_input(str(v), max_len=200)
        for k, v in payload.items()
        if k in _PROFILE_ALLOWED_KEYS and v
    }
    path = _PROFILES_DIR / f"{user}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump({**cleaned, "_saved": datetime.utcnow().isoformat()}, f, indent=2)
    _audit.log("profile.save", user=user, keys=list(cleaned.keys()))
    return {"status": "saved", "keys": list(cleaned.keys())}


# ── Trends endpoint (improvement 5) ──────────────────────────────────────────

@app.get("/api/trends")
async def get_trends(user: str = Depends(_get_session_user)):
    """Return change deltas between today's and yesterday's metric snapshot."""
    snapshot_path = TMP_DIR / "daily_snapshot.json"
    prev_path     = TMP_DIR / "daily_snapshot_prev.json"
    if not snapshot_path.exists() or not prev_path.exists():
        return {"available": False}
    try:
        with open(snapshot_path, encoding="utf-8") as f:
            curr = json.load(f)
        with open(prev_path, encoding="utf-8") as f:
            prev = json.load(f)
        region_deltas = {}
        for slug in _CYBER_ALL_SLUGS:
            c = curr.get("regions", {}).get(slug, {})
            p = prev.get("regions", {}).get(slug, {})
            region_deltas[slug] = {
                "news_delta":        c.get("news_count", 0)        - p.get("news_count", 0),
                "high_risk_delta":   c.get("high_risk_count", 0)   - p.get("high_risk_count", 0),
                "enforcement_delta": c.get("enforcement_count", 0) - p.get("enforcement_count", 0),
            }
        return {
            "date":                  curr.get("date"),
            "prev_date":             prev.get("date"),
            "fatf_blacklist_delta":  curr.get("fatf_blacklist_count", 0) - prev.get("fatf_blacklist_count", 0),
            "fatf_greylist_delta":   curr.get("fatf_greylist_count",  0) - prev.get("fatf_greylist_count",  0),
            "regions":               region_deltas,
        }
    except Exception as exc:
        _log.warning(f"trends_read_failed: {exc}")
        return {"available": False}


# ── PDF export endpoint (improvement 6) ──────────────────────────────────────

@app.get("/api/world-report/pdf")
async def export_world_report_pdf(user: str = Depends(_get_session_user)):
    """Generate and return a PDF of the world regulatory intelligence report."""
    try:
        sys.path.insert(0, str(TOOLS_DIR))
        from pdf_export import generate_world_report_pdf

        # Build report data from live caches and FATF data
        fatf_data = {}
        fatf_path = TMP_DIR / "fatf_blacklist.json"
        if fatf_path.exists():
            with open(fatf_path, encoding="utf-8") as f:
                fatf_data = json.load(f)

        region_data = {}
        _REGION_LABELS = {
            "uk": "UK", "north-america": "North America", "latin-america": "Latin America",
            "europe": "Europe", "asia-pacific": "Asia-Pacific", "africa": "Africa",
            "middle-east": "Middle East & MENA", "south-asia": "South Asia",
            "southeast-asia": "Southeast Asia", "eastern-europe": "Eastern Europe & CIS",
            "nordic-baltic": "Nordic & Baltic", "caribbean": "Caribbean & Offshore",
            "oceania": "Oceania & Pacific",
        }
        for slug in _CYBER_ALL_SLUGS:
            world_items = _WORLD_LIVE_CACHE.get(slug, {}).get("items", [])
            red_count   = sum(1 for i in world_items if i.get("severity") == "RED")
            region_data[slug] = {
                "label":             _REGION_LABELS.get(slug, slug),
                "news_count":        len(world_items),
                "high_risk_count":   red_count,
                "enforcement_count": sum(1 for i in world_items if i.get("type") == "Enforcement"),
                "items":             world_items[:5],
            }

        # Load daily briefing summary
        briefing_data = {}
        briefing_path = TMP_DIR / "daily_intelligence.json"
        if briefing_path.exists():
            with open(briefing_path, encoding="utf-8") as f:
                briefing_data = json.load(f)

        report_data = {
            "date":    datetime.now().strftime("%Y-%m-%d"),
            "fatf":    fatf_data,
            "regions": region_data,
            "briefing": briefing_data,
        }

        pdf_path = await asyncio.to_thread(generate_world_report_pdf, report_data, TMP_DIR)
        date_str = datetime.now().strftime("%Y-%m-%d")
        _audit.log("report.pdf_exported", user=user, date=date_str)
        return FileResponse(
            path=str(pdf_path),
            media_type="application/pdf",
            filename=f"GovRisk_ExecCom_World_Report_{date_str}.pdf",
        )
    except ImportError:
        raise HTTPException(status_code=503, detail="PDF export requires reportlab — check requirements.txt")
    except Exception as exc:
        _log.error(f"pdf_export_failed: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="PDF generation failed. Check server logs.")


# ── Admin: manual email trigger (improvement 7) ───────────────────────────────

@app.post("/api/admin/send-report-email")
async def trigger_report_email(user: str = Depends(_get_session_user)):
    """Manually trigger the daily intelligence report email. Requires admin role."""
    registry = _load_user_registry()
    role = registry.get(user, {}).get("role", "analyst")
    if role != "admin":
        _audit.log("admin.send_report_email.denied", user=user, reason="not admin")
        raise HTTPException(status_code=403, detail="Admin role required")
    _safe_task(_send_daily_email_report(), name="manual_email_report")
    _audit.log("admin.send_report_email.triggered", user=user)
    return {"status": "queued", "message": "Daily report email queued — check server logs for delivery status"}


# ── Admin: multi-provider routing status ─────────────────────────────────────

@app.get("/api/admin/provider-status")
async def provider_status(user: str = Depends(_get_session_user)):
    """Returns which search and synthesis providers are active and their configured status."""
    if _MULTI_PROVIDER and _provider_router is not None:
        status = _provider_router.status()
    else:
        status = {
            "search":    [],
            "synthesis": [],
            "region_synthesis_map": {},
        }
    return {
        "multi_provider_enabled": _MULTI_PROVIDER,
        "providers": status,
        "env_keys_configured": {
            "PERPLEXITY_API_KEY":  bool(os.getenv("PERPLEXITY_API_KEY")),
            "TAVILY_API_KEY":      bool(os.getenv("TAVILY_API_KEY")),
            "BRAVE_API_KEY":       bool(os.getenv("BRAVE_API_KEY")),
            "EXA_API_KEY":         bool(os.getenv("EXA_API_KEY")),
            "NEWSDATA_API_KEY":    bool(os.getenv("NEWSDATA_API_KEY")),
            "GNEWS_API_KEY":       bool(os.getenv("GNEWS_API_KEY")),
            "GEMINI_API_KEY":      bool(os.getenv("GEMINI_API_KEY")),
            "MISTRAL_API_KEY":     bool(os.getenv("MISTRAL_API_KEY")),
            "COHERE_API_KEY":      bool(os.getenv("COHERE_API_KEY")),
            "LLM7_API_KEY":        bool(os.getenv("LLM7_API_KEY")),
            "GROQ_API_KEY":        bool(os.getenv("GROQ_API_KEY")),
            "CEREBRAS_API_KEY":    bool(os.getenv("CEREBRAS_API_KEY")),
            "OPENROUTER_API_KEY":  bool(os.getenv("OPENROUTER_API_KEY")),
            "GDELT":               True,  # always active, no key required
        },
    }


# ── Country Intelligence — Data Caucus Drill-Down ─────────────────────────────

try:
    sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
    from country_intelligence import (
        get_countries_for_region,
        get_country_intel,
        INTEL_CATEGORIES,
        REGION_COUNTRIES,
    )
    _COUNTRY_INTEL = True
except ImportError:
    _COUNTRY_INTEL = False

# Map JS display names → REGION_COUNTRIES slugs.
# JS sends 'North America', 'Latin America', 'Asia' (not the hyphenated slugs).
_REGION_DISPLAY_ALIASES: dict[str, str] = {
    "asia":          "asia-pacific",
    "asia pacific":  "asia-pacific",
}

def _normalise_region_slug(raw: str) -> str:
    """Convert JS display name → hyphenated slug, e.g. 'North America' → 'north-america'."""
    slug = raw.lower().strip().replace(" ", "-")
    return _REGION_DISPLAY_ALIASES.get(slug, slug)


@app.get("/api/country-intel/{region}")
async def country_list(region: str, user: str = Depends(_get_session_user)):
    """Returns all countries for a region with their Data Caucus RAG ratings.
    Fires search + RAG caucus for each country in parallel."""
    if not _COUNTRY_INTEL or not _MULTI_PROVIDER:
        raise HTTPException(status_code=503, detail="Country intelligence not available")

    region_slug = _normalise_region_slug(region)
    countries = get_countries_for_region(region_slug)
    if not countries:
        raise HTTPException(status_code=404, detail=f"Region not found: {region_slug}")

    async def _rate_country(c: dict) -> dict:
        try:
            intel = await get_country_intel(c["name"], region_slug, categories=["politics", "investment", "crime"])
            _rag = intel.get("rag") or {}
            return {
                "code":        c["code"],
                "name":        c["name"],
                "flag":        c["flag"],
                "overall_rag": _rag.get("rating", "PENDING") if isinstance(_rag, dict) else "PENDING",
                "top_news":    intel["news"][:3],
            }
        except Exception as exc:
            _logger.warning(f"country_rag_failed country={c['name']}: {exc}")
            return {"code": c["code"], "name": c["name"], "flag": c["flag"],
                    "overall_rag": "PENDING", "top_news": []}

    tasks = [_rate_country(c) for c in countries]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    rated = [r for r in results if not isinstance(r, Exception)]
    return {"region": region_slug, "countries": rated, "total": len(rated)}


@app.get("/api/country-intel/{region}/{country_code}")
async def country_detail(
    region: str,
    country_code: str,
    user: str = Depends(_get_session_user),
):
    """Returns full Data Caucus intelligence for a single country across all 12 categories."""
    if not _COUNTRY_INTEL or not _MULTI_PROVIDER:
        raise HTTPException(status_code=503, detail="Country intelligence not available")

    region_slug = _normalise_region_slug(region)
    code = country_code.upper()
    countries = get_countries_for_region(region_slug)
    country = next((c for c in countries if c["code"] == code), None)
    if not country:
        raise HTTPException(status_code=404, detail=f"Country not found: {code} in {region_slug}")

    intel = await get_country_intel(country["name"], region_slug)
    _rag = intel.get("rag") or {}
    _overall_rag = _rag.get("rating", "PENDING") if isinstance(_rag, dict) else "PENDING"
    _cat_sum = intel.get("category_summaries") or {}
    return {
        "code":        country["code"],
        "name":        country["name"],
        "flag":        country["flag"],
        "region":      region_slug,
        "overall_rag": _overall_rag,
        "categories":  {cat: {"rag": "PENDING", "summary": text} for cat, text in _cat_sum.items()},
        "news":        intel["news"],
    }


# ── Cron-triggered refresh (render.yaml cron job) ─────────────────────────────

@app.post("/api/admin/cron-refresh")
async def cron_refresh(request: Request):
    """External cron trigger — validates Bearer token and runs the full daily refresh.
    Designed for the Render.com cron job defined in render.yaml."""
    cron_secret = os.getenv("CRON_SECRET", "")
    if cron_secret:
        auth_header = request.headers.get("Authorization", "")
        provided = auth_header.removeprefix("Bearer ").strip()
        if not secrets.compare_digest(provided.encode(), cron_secret.encode()):
            _audit.log("cron_refresh.denied", ip=_get_client_ip(request), reason="invalid_secret")
            raise HTTPException(status_code=401, detail="Invalid cron secret")
    _safe_task(_daily_all_refresh(), name="cron_refresh")
    _audit.log("cron_refresh.triggered", ip=_get_client_ip(request))
    return {"status": "accepted", "message": "Full refresh started in background"}


@app.post("/api/admin/cron-corpus-seed")
async def cron_corpus_seed(request: Request, source: str = "seed-regional-all"):
    """External cron trigger — seed regional handbook corpus.
    Validates CRON_SECRET Bearer token then runs corpus_builder.py --source <source> in background.
    Safe sources: seed-eu, seed-apac, seed-americas, seed-africa, seed-middle-east, seed-regional-all."""
    cron_secret = os.getenv("CRON_SECRET", "")
    if cron_secret:
        auth_header = request.headers.get("Authorization", "")
        provided = auth_header.removeprefix("Bearer ").strip()
        if not secrets.compare_digest(provided.encode(), cron_secret.encode()):
            _audit.log("cron_corpus_seed.denied", ip=_get_client_ip(request), reason="invalid_secret")
            raise HTTPException(status_code=401, detail="Invalid cron secret")

    valid_seed_sources = {
        "seed", "seed2", "seed-eu", "seed-apac", "seed-americas",
        "seed-africa", "seed-middle-east", "seed-regional-all",
    }
    if source not in valid_seed_sources:
        raise HTTPException(status_code=400, detail=f"source must be one of {sorted(valid_seed_sources)}")

    tools_dir = Path(__file__).parent.parent / "tools"
    cmd = [sys.executable, str(tools_dir / "corpus_builder.py"), "--source", source, "--index"]

    async def _run():
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(Path(__file__).parent.parent),
            )
            _, _ = await asyncio.wait_for(proc.communicate(), timeout=7200)
        except Exception as exc:
            _gw_log.error("cron_corpus_seed_error", extra={"error": str(exc)})

    _safe_task(_run(), name="cron_corpus_seed")
    _audit.log("cron_corpus_seed.triggered", source=source, ip=_get_client_ip(request))
    return {"status": "accepted", "source": source, "message": f"Corpus seeding started for {source}"}



# SOC 2 CC7.2 — Mask internal error details from API consumers
@app.exception_handler(Exception)
async def _unhandled_exception_handler(request: Request, exc: Exception):
    _gw_log.error("unhandled_exception", extra={"path": request.url.path, "error": str(exc)})
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal error occurred. Please try again or contact support."},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.gateway:app", host="0.0.0.0", port=8080, reload=True)
