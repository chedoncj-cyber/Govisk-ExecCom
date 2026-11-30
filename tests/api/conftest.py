"""
Shared fixtures for all API tests.
Provides a TestClient with:
  - auth dependency overridden (all requests authenticated as "test_user")
  - disk cache operations mocked (no .tmp files needed)
  - background refresh task suppressed
  - Perplexity calls mocked to return deterministic data
"""
import sys
import time
from pathlib import Path
from unittest.mock import patch, AsyncMock, MagicMock

import pytest

_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(_ROOT / "api"))
sys.path.insert(0, str(_ROOT / "tools"))
sys.path.insert(0, str(_ROOT / "shared"))

LIVE_ITEM = {
    "headline": "FCA issues CASS supervisory letter to 42 firms",
    "detail": "FCA supervisory letter issued regarding CASS reconciliation gaps.",
    "severity": "AMBER",
    "date": "2026-11",
    "regulator": "FCA",
    "country": "UK",
    "type": "Advisory",
    "tags": ["CASS", "FCA", "reconciliation"],
    "url": "https://www.fca.org.uk/",
}

CYBER_ITEM = {
    "headline": "NCSC warns of ransomware targeting UK financial sector",
    "detail": "NCSC advisory issued following ransomware campaign.",
    "severity": "RED",
    "date": "2026-11",
    "regulator": "NCSC",
    "country": "UK",
    "type": "Ransomware",
    "tags": ["ransomware", "NCSC", "UK"],
    "url": "https://www.ncsc.gov.uk/",
}

INTEL_ITEM = {
    "headline": "DWP cyber attack exposes 12 million benefit claimants",
    "detail": "DWP confirmed a cyber attack affecting Universal Credit systems.",
    "severity": "RED",
    "date": "2026-11",
    "regulator": "NCSC",
    "country": "UK",
    "type": "Data Breach",
    "tags": ["DWP", "cyber", "NCSC", "UK"],
    "url": "https://www.bbc.co.uk/",
}


def _mock_perplexity_response(items):
    """Build a mock Perplexity client that returns `items` as JSON."""
    import json
    mock_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.choices = [MagicMock()]
    mock_resp.choices[0].message.content = json.dumps(items)
    mock_client.chat.completions.create.return_value = mock_resp
    return mock_client


@pytest.fixture(scope="session")
def client():
    """Session-scoped TestClient with auth bypassed and externals mocked."""
    import asyncio as _asyncio

    # create_task must return a real awaitable so the lifespan can cancel it cleanly
    async def _noop():
        await _asyncio.sleep(0)

    _real_create_task = _asyncio.create_task

    def _mock_create_task(coro, *args, **kwargs):
        # Discard the original coroutine and replace with a no-op
        try:
            coro.close()
        except Exception:
            pass
        loop = _asyncio.get_event_loop()
        return _real_create_task(_noop())

    with (
        patch("gateway._load_cyber_cache_from_disk"),
        patch("gateway._load_world_cache_from_disk"),
        patch("gateway._load_report_cache_from_disk"),
        patch("gateway.asyncio.create_task", side_effect=_mock_create_task),
    ):
        import gateway
        from fastapi.testclient import TestClient

        # Raise the rate limit so parametrised tests (100+ requests) don't get 429'd
        gateway._RATE_LIMIT = 10_000

        # Override auth so every request is treated as authenticated
        gateway.app.dependency_overrides[gateway._get_session_user] = lambda: "test_user"

        with TestClient(gateway.app, raise_server_exceptions=False) as c:
            yield c

        gateway.app.dependency_overrides.clear()


@pytest.fixture()
def mock_perplexity_live(monkeypatch):
    """Patch Perplexity so live-news fetch returns deterministic items."""
    import json

    def _fake_fetch_world(slug):
        import asyncio
        async def _inner():
            return [LIVE_ITEM]
        return asyncio.coroutine(_inner)()

    async def _fake_world(slug):
        return [LIVE_ITEM]

    async def _fake_cyber(slug):
        return [CYBER_ITEM]

    async def _fake_report(report_type):
        return [INTEL_ITEM]

    import gateway
    monkeypatch.setattr(gateway, "_fetch_live_world_items", _fake_world)
    monkeypatch.setattr(gateway, "_fetch_live_cyber_items", _fake_cyber)
    monkeypatch.setattr(gateway, "_fetch_live_report_items", _fake_report)
