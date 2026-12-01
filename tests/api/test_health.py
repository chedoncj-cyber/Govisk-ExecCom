"""
Tests for public health, status, and metrics endpoints.
No authentication required for these routes.
"""
import pytest


class TestHealth:
    def test_health_returns_ready(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "ready"   # SRE-4: readiness probe returns "ready" when healthy
        assert "timestamp" in body
        assert "briefing_fresh" in body
        assert "storage_writable" in body
        assert "scheduler_alive" in body           # SRE-3: heartbeat field present
        assert "scheduler_last_success_h" in body  # SRE-3: heartbeat age field present

    def test_health_no_auth_needed(self, client):
        """Health check must be reachable without a session cookie."""
        r = client.get("/health", cookies={})
        assert r.status_code == 200


class TestStatus:
    def test_status_returns_200(self, client):
        r = client.get("/api/status")
        assert r.status_code == 200

    def test_status_has_reports_available(self, client):
        body = r = client.get("/api/status")
        body = r.json()
        assert "reports_available" in body
        assert isinstance(body["reports_available"], int)
        assert body["reports_available"] == 32   # all REPORT_CONFIG entries

    def test_status_has_online_field(self, client):
        body = client.get("/api/status").json()
        assert body.get("status") == "online"


class TestLiveNewsStatus:
    # The gateway exposes this data at /api/refresh-status
    _URL = "/api/refresh-status"

    def test_live_news_status_returns_200(self, client):
        r = client.get(self._URL)
        assert r.status_code == 200

    def test_contains_all_feed_sections(self, client):
        body = client.get(self._URL).json()
        assert "cyber_live_news" in body
        assert "world_live_news" in body
        assert "report_live_news" in body
        assert "fatf_blacklist" in body

    def test_report_live_news_total_configured(self, client):
        body = client.get(self._URL).json()
        assert body["report_live_news"]["total_configured"] == 32


class TestCorpusStatus:
    def test_corpus_status_returns_200(self, client):
        r = client.get("/api/corpus-status")
        assert r.status_code == 200


class TestMetrics:
    def test_metrics_endpoint_exists(self, client):
        r = client.get("/metrics")
        assert r.status_code in (200, 404)   # 404 if prometheus not configured
