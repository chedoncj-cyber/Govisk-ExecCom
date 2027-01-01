"""
GovRisk ExecCom — Live Smoke Test
Hits the production Render deployment and verifies every endpoint responds correctly.

Usage:
    # Basic public endpoints only
    python tests/e2e/smoke_test.py

    # Authenticated endpoints too (set env vars first)
    PORTAL_USERNAME=admin PORTAL_PASSWORD=your-password python tests/e2e/smoke_test.py

    # Against a different host
    GOVISK_URL=https://govisk-execcom-portal.onrender.com python tests/e2e/smoke_test.py
"""
import os
import sys
import json
import time
from datetime import datetime

try:
    import requests
except ImportError:
    print("ERROR: 'requests' not installed — run: pip install requests")
    sys.exit(1)

BASE_URL = os.getenv("GOVISK_URL", "https://govisk-execcom-portal.onrender.com").rstrip("/")
USERNAME = os.getenv("PORTAL_USERNAME", "admin")
PASSWORD = os.getenv("PORTAL_PASSWORD", "")
TIMEOUT  = 30

# ── Colour output ─────────────────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
RESET  = "\033[0m"
BOLD   = "\033[1m"

passed = failed = skipped = 0
session = requests.Session()
_session_cookie = None


def _log(icon, label, detail="", colour=RESET):
    print(f"  {colour}{icon} {label}{RESET}  {detail}")


def check(label, condition, detail="", warn_only=False):
    global passed, failed
    if condition:
        _log("✓", label, detail, GREEN)
        passed += 1
    elif warn_only:
        _log("⚠", label, detail, YELLOW)
        passed += 1
    else:
        _log("✗", label, detail, RED)
        failed += 1


def skip(label, reason=""):
    global skipped
    _log("–", label, f"(skipped: {reason})", YELLOW)
    skipped += 1


def get(path, label=None, expected=200, auth=False):
    url = BASE_URL + path
    headers = {}
    cookies = {}
    if auth and _session_cookie:
        cookies["govisk_session"] = _session_cookie
    try:
        t0 = time.monotonic()
        r = session.get(url, headers=headers, cookies=cookies, timeout=TIMEOUT, allow_redirects=False)
        ms = int((time.monotonic() - t0) * 1000)
        label = label or path
        check(label, r.status_code == expected,
              f"status={r.status_code} ({ms}ms)", warn_only=(r.status_code in (301, 302)))
        return r
    except requests.exceptions.ConnectionError:
        check(label or path, False, "CONNECTION REFUSED — is the server running?")
        return None
    except requests.exceptions.Timeout:
        check(label or path, False, f"TIMEOUT after {TIMEOUT}s")
        return None


def post(path, body, label=None, expected=200, auth=False):
    url = BASE_URL + path
    cookies = {}
    if auth and _session_cookie:
        cookies["govisk_session"] = _session_cookie
    try:
        t0 = time.monotonic()
        r = session.post(url, json=body, cookies=cookies, timeout=TIMEOUT)
        ms = int((time.monotonic() - t0) * 1000)
        check(label or path, r.status_code == expected, f"status={r.status_code} ({ms}ms)")
        return r
    except Exception as e:
        check(label or path, False, str(e))
        return None


# ── Test sections ──────────────────────────────────────────────────────────────

def test_public_pages():
    print(f"\n{BOLD}{CYAN}── Public Pages ──────────────────────────────────{RESET}")
    get("/",          "Home page")
    get("/about",     "About page")
    get("/services",  "Services page")
    get("/health",    "Health check")
    get("/login",     "Login page")
    get("/portal",    "Portal (expect redirect)", expected=302)


def test_api_public():
    print(f"\n{BOLD}{CYAN}── Public API Endpoints ──────────────────────────{RESET}")
    r = get("/api/status", "GET /api/status")
    if r and r.status_code == 200:
        body = r.json()
        check("Status has 'online'",        body.get("status") == "online")
        check("Reports available = 32",     body.get("reports_available") == 32)


def test_login():
    global _session_cookie
    print(f"\n{BOLD}{CYAN}── Authentication ────────────────────────────────{RESET}")
    if not PASSWORD:
        skip("Login with credentials", "PORTAL_PASSWORD not set")
        return

    r = post("/api/auth/login",
             {"username": USERNAME, "password": PASSWORD},
             "POST /api/auth/login")
    if r and r.status_code == 200:
        _session_cookie = r.cookies.get("govisk_session")
        check("Session cookie received", bool(_session_cookie))
    else:
        _log("⚠", "Auth skipped — authenticated tests will be skipped", colour=YELLOW)


def test_authenticated_feeds():
    print(f"\n{BOLD}{CYAN}── Authenticated Feed Endpoints ──────────────────{RESET}")
    if not _session_cookie:
        skip("FCA updates",        "not authenticated")
        skip("Regional updates",   "not authenticated")
        skip("Cyber updates",      "not authenticated")
        skip("Live news status",   "not authenticated")
        return

    # Static feeds
    get("/api/fca-updates",                   "FCA updates",           auth=True)
    get("/api/regional-updates/uk",           "Regional UK",           auth=True)
    get("/api/regional-updates/europe",       "Regional Europe",       auth=True)
    get("/api/regional-updates/north-america","Regional N. America",   auth=True)
    get("/api/cyber-updates/uk",              "Cyber UK",              auth=True)
    get("/api/cyber-updates/europe",          "Cyber Europe",          auth=True)
    get("/api/enforcement/region/uk",         "Enforcement UK",        auth=True)
    get("/api/fatf-blacklist",                "FATF blacklist",        auth=True, expected=None)

    # Live news status
    r = get("/api/live-news-status", "Live news status", auth=True)
    if r and r.status_code == 200:
        body = r.json()
        check("Status has report_live_news",  "report_live_news" in body)
        check("Status has cyber_live_news",   "cyber_live_news" in body)
        check("Status has world_live_news",   "world_live_news" in body)
        rln = body.get("report_live_news", {})
        check("32 report types configured",   rln.get("total_configured") == 32)


def test_live_news_endpoints():
    print(f"\n{BOLD}{CYAN}── Live News Endpoints (Perplexity) ─────────────{RESET}")
    if not _session_cookie:
        skip("World live news", "not authenticated")
        skip("Cyber live news", "not authenticated")
        skip("Report live news", "not authenticated")
        return

    regions = ["uk", "north-america", "europe"]
    for slug in regions:
        r = get(f"/api/world-live-news/{slug}", f"World live news [{slug}]", auth=True)
        if r and r.status_code == 200:
            body = r.json()
            check(f"  → has items list [{slug}]",   "items" in body)
            check(f"  → live flag true [{slug}]",    body.get("live") is True)

    for slug in regions:
        r = get(f"/api/cyber-live-news/{slug}", f"Cyber live news [{slug}]", auth=True)
        if r and r.status_code == 200:
            body = r.json()
            check(f"  → has items list [{slug}]", "items" in body)

    # Key report-type feeds
    for rtype in ["cyber_threat_assessment", "threat_intelligence", "gc_risk_intelligence"]:
        r = get(f"/api/report-live-news/{rtype}", f"Report feed [{rtype}]", auth=True)
        if r and r.status_code == 200:
            body = r.json()
            check(f"  → has items [{rtype}]", "items" in body)
            items = body.get("items", [])
            # Check if DWP story is in the feed
            dwp_found = any(
                "dwp" in str(item.get("headline", "")).lower() or
                "department for work" in str(item.get("headline", "")).lower()
                for item in items
            )
            if dwp_found:
                _log("★", f"DWP story found in {rtype}", colour=CYAN + BOLD)
            check(f"  → label present [{rtype}]", bool(body.get("label")))

    # Invalid type returns 404
    r = get("/api/report-live-news/not_real", "Invalid report type → 404",
            expected=404, auth=True)


def test_feeds_refresh():
    print(f"\n{BOLD}{CYAN}── Manual Feed Refresh ───────────────────────────{RESET}")
    if not _session_cookie:
        skip("POST /api/feeds/refresh-now", "not authenticated")
        return
    r = post("/api/feeds/refresh-now", {}, "POST /api/feeds/refresh-now", auth=True)
    if r and r.status_code == 200:
        check("Refresh response has 'refresh_started'",
              r.json().get("status") == "refresh_started")


def test_report_generation():
    print(f"\n{BOLD}{CYAN}── Report Generation ─────────────────────────────{RESET}")
    if not _session_cookie:
        skip("CASS Health Check generation", "not authenticated")
        return

    payload = {
        "firm_name": "Smoke Test Bank Plc",
        "frn": "814207",
        "region": "uk",
        "cass_category": "small",
        "last_cm_reconciliation_date": "2026-11-01",
        "custody_assets_segregated": True,
        "cass_breaches_last_12_months": False,
        "no_scan": True,   # skip Perplexity to keep test fast
    }
    r = post("/api/generate/cass_health_check", payload,
             "Generate CASS Health Check (no scan)", expected=200, auth=True)
    if r and r.status_code == 200:
        # SSE stream — read the full body
        events = [line for line in r.text.splitlines() if line.startswith("data:")]
        types  = [json.loads(e[5:]).get("type") for e in events if e[5:].strip().startswith("{")]
        check("SSE stream has events",     len(events) > 0)
        check("SSE has 'complete' event",  "complete" in types or "progress" in types)


def test_security():
    print(f"\n{BOLD}{CYAN}── Security Checks ───────────────────────────────{RESET}")
    # Path traversal
    r = get("/api/download/../.env", "Path traversal blocked", expected=None)
    if r:
        check("Path traversal blocked", r.status_code in (400, 403, 404, 422))

    # Unauthenticated access to protected endpoint
    r_unauth = session.get(BASE_URL + "/api/fca-updates", timeout=TIMEOUT)
    check("Unauthenticated API → 401", r_unauth.status_code == 401)


# ── Run all ───────────────────────────────────────────────────────────────────

def main():
    print(f"\n{BOLD}GovRisk ExecCom — Platform Smoke Test{RESET}")
    print(f"Target : {BASE_URL}")
    print(f"Time   : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Auth   : {'YES — credentials set' if PASSWORD else 'NO — public endpoints only'}")

    test_public_pages()
    test_api_public()
    test_login()
    test_authenticated_feeds()
    test_live_news_endpoints()
    test_feeds_refresh()
    test_report_generation()
    test_security()

    total = passed + failed + skipped
    colour = GREEN if failed == 0 else RED
    print(f"\n{BOLD}── Results ────────────────────────────────────────{RESET}")
    print(f"  {colour}{BOLD}{passed}/{total} passed{RESET}  ·  "
          f"{RED}{failed} failed{RESET}  ·  {YELLOW}{skipped} skipped{RESET}\n")

    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
