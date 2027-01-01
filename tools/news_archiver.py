"""
GovRisk ExecCom — News URL Archiver
Saves regulatory news links to the Wayback Machine so content is preserved
if the original regulator page is withdrawn or goes offline.

Usage:
    # Archive all news items in regional_reference.py
    python tools/news_archiver.py

    # Archive a single URL
    python tools/news_archiver.py --url "https://www.fca.org.uk/news/..."

    # Dry-run (check Wayback availability without submitting new saves)
    python tools/news_archiver.py --dry-run

API endpoints used:
    - Availability check : https://archive.org/wayback/available?url=<url>
    - Save new snapshot  : https://web.archive.org/save/<url>  (GET request)

No API key required for the Wayback Machine free tier.
Rate limit: ~1 save per second to avoid 429 from archive.org.
"""

import sys
import time
import argparse
from pathlib import Path
from typing import Optional

import httpx

sys.path.insert(0, str(Path(__file__).parent))

WAYBACK_AVAILABLE = "https://archive.org/wayback/available"
WAYBACK_SAVE = "https://web.archive.org/save/{url}"
ARCHIVE_BASE = "https://web.archive.org/web/{timestamp}/{url}"

REQUEST_DELAY_SECONDS = 1.2  # polite rate — archive.org blocks if too fast
REQUEST_TIMEOUT = 30


def check_availability(url: str) -> Optional[str]:
    """
    Check if a URL already has a Wayback Machine snapshot.
    Returns the archived URL string if found, None otherwise.
    """
    try:
        with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
            resp = client.get(WAYBACK_AVAILABLE, params={"url": url})
            resp.raise_for_status()
            data = resp.json()
        snapshot = data.get("archived_snapshots", {}).get("closest", {})
        if snapshot.get("available"):
            return snapshot.get("url", "")
    except Exception as e:
        print(f"  [archiver] availability check failed for {url}: {e}")
    return None


def save_to_wayback(url: str) -> Optional[str]:
    """
    Submit a URL to the Wayback Machine Save API.
    Returns the archived URL string on success, None on failure.
    """
    save_url = WAYBACK_SAVE.format(url=url)
    try:
        with httpx.Client(timeout=60, follow_redirects=True) as client:
            resp = client.get(save_url, headers={"User-Agent": "GovRiskExecCom/1.0 (archiver)"})
            if resp.status_code in (200, 201, 302):
                # Wayback returns a redirect to the saved snapshot
                final_url = str(resp.url)
                if "web.archive.org/web/" in final_url:
                    return final_url
                # Construct expected URL from response headers
                content_loc = resp.headers.get("Content-Location", "")
                if content_loc:
                    return f"https://web.archive.org{content_loc}"
                return save_url.replace("/save/", "/web/")
    except Exception as e:
        print(f"  [archiver] save failed for {url}: {e}")
    return None


def archive_url(url: str, dry_run: bool = False) -> dict:
    """
    Archive a single URL. First checks if a snapshot already exists;
    if not (and not dry_run), submits a new save request.

    Returns:
        {
            "url": str,
            "archive_url": str | None,
            "status": "existing" | "saved" | "failed" | "dry_run",
        }
    """
    existing = check_availability(url)
    if existing:
        return {"url": url, "archive_url": existing, "status": "existing"}

    if dry_run:
        return {"url": url, "archive_url": None, "status": "dry_run"}

    time.sleep(REQUEST_DELAY_SECONDS)
    saved = save_to_wayback(url)
    if saved:
        return {"url": url, "archive_url": saved, "status": "saved"}

    return {"url": url, "archive_url": None, "status": "failed"}


def archive_all_news(dry_run: bool = False) -> list[dict]:
    """
    Load all news items from regional_reference.py and archive every URL.
    Returns a list of archive result dicts.
    """
    from regional_reference import REGIONAL_NEWS

    urls_seen: set[str] = set()
    results: list[dict] = []

    total_regions = len(REGIONAL_NEWS)
    print(f"Archiving news URLs across {total_regions} regions...")

    for region, news_list in REGIONAL_NEWS.items():
        for item in news_list:
            url = item.get("url", "").strip()
            if not url or url in urls_seen:
                continue
            urls_seen.add(url)

            print(f"  [{region}] {url[:80]}...")
            result = archive_url(url, dry_run=dry_run)
            result["region"] = region
            result["title"] = item.get("title", "")
            results.append(result)

            if not dry_run:
                time.sleep(REQUEST_DELAY_SECONDS)

    saved = sum(1 for r in results if r["status"] == "saved")
    existing = sum(1 for r in results if r["status"] == "existing")
    failed = sum(1 for r in results if r["status"] == "failed")

    print(f"\nDone. {len(results)} URLs checked.")
    print(f"  New saves  : {saved}")
    print(f"  Pre-existing archives : {existing}")
    print(f"  Failed     : {failed}")

    return results


def enrich_news_items_with_archives(results: list[dict]) -> dict[str, str]:
    """
    Build a {url: archive_url} mapping from archive_all_news() results.
    Can be used to annotate news items in the portal response.
    """
    return {
        r["url"]: r["archive_url"]
        for r in results
        if r.get("archive_url") and r.get("url")
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Archive regulatory news URLs to Wayback Machine")
    parser.add_argument("--url", help="Archive a single URL")
    parser.add_argument("--dry-run", action="store_true", help="Check availability only, do not save new snapshots")
    args = parser.parse_args()

    if args.url:
        result = archive_url(args.url, dry_run=args.dry_run)
        status = result["status"]
        archive = result.get("archive_url") or "N/A"
        print(f"Status  : {status}")
        print(f"Archive : {archive}")
    else:
        archive_all_news(dry_run=args.dry_run)
