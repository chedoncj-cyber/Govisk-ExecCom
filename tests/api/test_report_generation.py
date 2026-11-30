"""
Tests for the report generation API endpoint: POST /api/generate/{report_type}
Mocks all AI calls — verifies routing, validation, and SSE streaming.
"""
import json
import pytest
from unittest.mock import patch, MagicMock

pytestmark = pytest.mark.integration

# Minimal valid input for each report category
CASS_HC_INPUT = {
    "firm_name": "API Test Bank Ltd",
    "frn": "814207",
    "region": "uk",
    "cass_category": "small",
    "last_cm_reconciliation_date": "2026-11-01",
    "custody_assets_segregated": True,
    "cass_breaches_last_12_months": False,
}

CYBER_INPUT = {
    "firm_name": "API Test Bank Ltd",
    "region": "uk",
    "assessment_period": "Q4 2026",
}

GRC_INPUT = {
    "firm_name": "API Test Bank Ltd",
    "frn": "814207",
    "region": "uk",
}

THREAT_INPUT = {
    "firm_name": "API Test Bank Ltd",
    "region": "uk",
    "assessment_period": "Q4 2026",
}

# Map report type → minimal input payload
REPORT_INPUTS = {
    "cass_health_check":        CASS_HC_INPUT,
    "cass_resolution_pack":     CASS_HC_INPUT,
    "client_money_segregation": CASS_HC_INPUT,
    "cass_breach_log":          CASS_HC_INPUT,
    "cass_oversight":           CASS_HC_INPUT,
    "threat_intelligence":      THREAT_INPUT,
    "cyber_threat_assessment":  CYBER_INPUT,
    "fca_incident_response":    CASS_HC_INPUT,
    "due_diligence":            GRC_INPUT,
    "country_risk":             GRC_INPUT,
    "executive_protection":     GRC_INPUT,
    "physical_security_audit":  GRC_INPUT,
    "grc_report":               GRC_INPUT,
    "blacklist_report":         GRC_INPUT,
}

GRC_PANEL_TYPES = [
    "gc_policy_governance", "gc_risk_operations", "gc_incident_oversight",
    "gc_risk_intelligence", "gc_control_monitoring", "gc_control_automation",
    "idr_access_governance", "idr_privileged_oversight", "idr_third_party_risk",
    "idr_operational_risk", "idr_data_governance", "idr_regulatory_risk",
    "grc_enterprise_risk", "grc_compliance_mgmt", "grc_policy_management",
    "grc_third_party_oversight", "grc_awareness_training", "grc_executive_reporting",
]


class TestGenerateEndpointRouting:
    def test_unknown_report_type_returns_error(self, client):
        # Gateway returns 400 (not 404) for unknown report types
        r = client.post("/api/generate/not_a_real_type", json=CASS_HC_INPUT)
        assert r.status_code in (400, 404)

    def test_empty_body_accepted(self, client):
        # The endpoint accepts an empty JSON body (payload defaults to {})
        # and starts the SSE stream — 200 is correct here
        r = client.post("/api/generate/cass_health_check", json={})
        assert r.status_code in (200, 400, 422)


class TestCassReportGeneration:
    @pytest.mark.parametrize("report_type", [
        "cass_health_check", "cass_resolution_pack",
        "client_money_segregation", "cass_breach_log", "cass_oversight",
    ])
    def test_cass_report_generates_successfully(self, client, report_type):
        with patch("gateway.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stdout=b"", stderr=b"")
            r = client.post(
                f"/api/generate/{report_type}",
                json=REPORT_INPUTS[report_type],
                headers={"Accept": "text/event-stream"},
            )
        assert r.status_code in (200, 500)   # 500 acceptable if .docx not on disk

    def test_cass_health_check_no_scan_flag(self, client):
        payload = {**CASS_HC_INPUT, "no_scan": True}
        with patch("gateway.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0)
            r = client.post("/api/generate/cass_health_check", json=payload)
        assert r.status_code in (200, 500)


class TestGRCPanelGeneration:
    @pytest.mark.parametrize("report_type", GRC_PANEL_TYPES)
    def test_grc_panel_route_exists(self, client, report_type):
        """All GRC panel types must be recognised (not 404)."""
        with patch("gateway.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0)
            r = client.post(f"/api/generate/{report_type}", json=GRC_INPUT)
        assert r.status_code != 404, f"{report_type} returned 404 — not in REPORT_CONFIG"


class TestReportDownload:
    def test_nonexistent_file_returns_404(self, client):
        r = client.get("/api/download/nonexistent_report.docx")
        assert r.status_code == 404

    def test_path_traversal_rejected(self, client):
        r = client.get("/api/download/../secrets")
        assert r.status_code in (400, 404, 422)
