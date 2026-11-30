"""
Tests for all live Perplexity-powered news endpoints:
  /api/world-live-news/{slug}
  /api/cyber-live-news/{slug}
  /api/report-live-news/{report_type}
  POST /api/feeds/refresh-now
"""
import pytest

VALID_REGIONS = ["uk", "north-america", "latin-america", "europe", "asia-pacific", "africa"]

ALL_REPORT_TYPES = [
    # CASS
    "cass_health_check", "cass_resolution_pack", "client_money_segregation",
    "cass_breach_log", "cass_oversight",
    # Threat & Cyber
    "threat_intelligence", "cyber_threat_assessment", "fca_incident_response",
    # Risk
    "due_diligence", "country_risk", "executive_protection",
    "physical_security_audit", "grc_report", "blacklist_report",
    # GRC Panel
    "gc_policy_governance", "gc_risk_operations", "gc_incident_oversight",
    "gc_risk_intelligence", "gc_control_monitoring", "gc_control_automation",
    "idr_access_governance", "idr_privileged_oversight", "idr_third_party_risk",
    "idr_operational_risk", "idr_data_governance", "idr_regulatory_risk",
    "grc_enterprise_risk", "grc_compliance_mgmt", "grc_policy_management",
    "grc_third_party_oversight", "grc_awareness_training", "grc_executive_reporting",
]


class TestWorldLiveNews:
    @pytest.mark.parametrize("slug", VALID_REGIONS)
    def test_valid_slug_returns_200(self, client, mock_perplexity_live, slug):
        r = client.get(f"/api/world-live-news/{slug}")
        assert r.status_code == 200

    @pytest.mark.parametrize("slug", VALID_REGIONS)
    def test_response_has_items_list(self, client, mock_perplexity_live, slug):
        body = client.get(f"/api/world-live-news/{slug}").json()
        assert "items" in body
        assert isinstance(body["items"], list)

    @pytest.mark.parametrize("slug", VALID_REGIONS)
    def test_items_have_headline(self, client, mock_perplexity_live, slug):
        body = client.get(f"/api/world-live-news/{slug}").json()
        if body["items"]:
            assert "headline" in body["items"][0]

    def test_invalid_slug_returns_404(self, client):
        r = client.get("/api/world-live-news/mars")
        assert r.status_code == 404

    def test_live_flag_is_true(self, client, mock_perplexity_live):
        body = client.get("/api/world-live-news/uk").json()
        assert body.get("live") is True


class TestCyberLiveNews:
    @pytest.mark.parametrize("slug", VALID_REGIONS)
    def test_valid_slug_returns_200(self, client, mock_perplexity_live, slug):
        r = client.get(f"/api/cyber-live-news/{slug}")
        assert r.status_code == 200

    @pytest.mark.parametrize("slug", VALID_REGIONS)
    def test_response_has_items_list(self, client, mock_perplexity_live, slug):
        body = client.get(f"/api/cyber-live-news/{slug}").json()
        assert "items" in body
        assert isinstance(body["items"], list)

    def test_invalid_slug_returns_404(self, client):
        r = client.get("/api/cyber-live-news/mars")
        assert r.status_code == 404

    def test_live_flag_is_true(self, client, mock_perplexity_live):
        body = client.get("/api/cyber-live-news/uk").json()
        assert body.get("live") is True

    def test_uk_items_have_severity(self, client, mock_perplexity_live):
        body = client.get("/api/cyber-live-news/uk").json()
        if body["items"]:
            assert body["items"][0]["severity"] in ("RED", "AMBER", "GREEN")


class TestReportLiveNews:
    def test_cyber_threat_returns_200(self, client, mock_perplexity_live):
        r = client.get("/api/report-live-news/cyber_threat_assessment")
        assert r.status_code == 200

    def test_threat_intelligence_returns_200(self, client, mock_perplexity_live):
        r = client.get("/api/report-live-news/threat_intelligence")
        assert r.status_code == 200

    def test_unknown_type_returns_404(self, client):
        r = client.get("/api/report-live-news/not_a_report_type")
        assert r.status_code == 404

    @pytest.mark.parametrize("report_type", ALL_REPORT_TYPES)
    def test_all_report_types_return_200(self, client, mock_perplexity_live, report_type):
        r = client.get(f"/api/report-live-news/{report_type}")
        assert r.status_code == 200, f"{report_type} returned {r.status_code}"

    @pytest.mark.parametrize("report_type", ALL_REPORT_TYPES)
    def test_all_types_have_items_list(self, client, mock_perplexity_live, report_type):
        body = client.get(f"/api/report-live-news/{report_type}").json()
        assert "items" in body
        assert isinstance(body["items"], list)

    def test_response_includes_label(self, client, mock_perplexity_live):
        body = client.get("/api/report-live-news/cass_health_check").json()
        assert "label" in body
        assert body["label"]  # non-empty

    def test_response_includes_report_type(self, client, mock_perplexity_live):
        body = client.get("/api/report-live-news/cass_health_check").json()
        assert body["report_type"] == "cass_health_check"

    def test_intel_items_have_severity(self, client, mock_perplexity_live):
        body = client.get("/api/report-live-news/cyber_threat_assessment").json()
        if body["items"]:
            assert body["items"][0]["severity"] in ("RED", "AMBER", "GREEN")

    # DWP-specific: threat_intelligence and cyber_threat_assessment
    # should include queries broad enough to catch government sector attacks
    def test_threat_intel_query_covers_gov_sector(self, client, mock_perplexity_live):
        """DWP/HMRC/NHS keywords must be in the query for this feed type."""
        import gateway
        queries = gateway._REPORT_LIVE_QUERIES.get("threat_intelligence", [])
        combined = " ".join(queries).lower()
        assert "dwp" in combined or "ncsc" in combined or "government" in combined

    def test_cyber_threat_query_covers_gov_sector(self, client, mock_perplexity_live):
        import gateway
        queries = gateway._REPORT_LIVE_QUERIES.get("cyber_threat_assessment", [])
        combined = " ".join(queries).lower()
        assert "dwp" in combined or "ncsc" in combined or "government" in combined


class TestFeedsRefreshNow:
    def test_refresh_now_returns_200(self, client):
        r = client.post("/api/feeds/refresh-now")
        assert r.status_code == 200

    def test_refresh_now_response_has_status(self, client):
        body = client.post("/api/feeds/refresh-now").json()
        assert body.get("status") == "refresh_started"
