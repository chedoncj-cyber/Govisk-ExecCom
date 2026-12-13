"""
Unit tests for tools/generate_physical_security_audit.py

Covers score_checks() — all 10 checks:
  Access control (sensitive vs standard premises)
  CCTV (sensitive vs standard)
  Intruder alarm (sensitive vs standard)
  Security personnel
  Perimeter security
  Visitor management
  Secure document disposal
  Business continuity plan
  Annual review date (overdue / current / none)
  Prior incidents (remediated / unresolved / none)
"""

import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# ── path setup ───────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

from generate_physical_security_audit import score_checks


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _find_desc(findings: list, fragment: str) -> dict:
    return next(f for f in findings if fragment.lower() in f["description"].lower())


def _find_area(findings: list, area: str) -> dict:
    return next(f for f in findings if f["area"] == area)


def _clean(premises_type: str = "office") -> dict:
    return {
        "firm_name": "Test Bank",
        "premises_type": premises_type,
        "address": "1 Finance St, London",
        "access_control_in_place": True,
        "access_control_type": "key-card",
        "cctv_coverage": True,
        "cctv_areas_covered": "entrance, lobby, server room",
        "intruder_alarm": True,
        "alarm_standard": "PD 6662",
        "security_personnel_on_site": True,
        "security_hours": "24/7",
        "perimeter_security": True,
        "visitor_management_process": True,
        "secure_document_disposal": True,
        "business_continuity_plan_for_premises": True,
        "last_physical_security_review_date": "2026-06-01",
        "prior_incidents": None,
    }


# ════════════════════════════════════════════════════════════════════
# Access control
# ════════════════════════════════════════════════════════════════════

class TestAccessControl:
    def test_access_control_present_is_green(self):
        f = _find_desc(score_checks(_clean()), "Physical access control")
        assert f["status"] == "GREEN"

    def test_no_access_control_standard_premises_is_amber(self):
        d = _clean("office")
        d["access_control_in_place"] = False
        f = _find_desc(score_checks(d), "Physical access control")
        assert f["status"] == "AMBER"

    def test_no_access_control_data_centre_is_red(self):
        d = _clean("data centre")
        d["access_control_in_place"] = False
        f = _find_desc(score_checks(d), "Physical access control")
        assert f["status"] == "RED"

    def test_no_access_control_vault_is_red(self):
        d = _clean("vault")
        d["access_control_in_place"] = False
        f = _find_desc(score_checks(d), "Physical access control")
        assert f["status"] == "RED"

    def test_no_access_control_cash_premises_is_red(self):
        d = _clean("cash handling facility")
        d["access_control_in_place"] = False
        f = _find_desc(score_checks(d), "Physical access control")
        assert f["status"] == "RED"

    def test_access_type_in_commentary(self):
        d = _clean()
        d["access_control_type"] = "biometric"
        f = _find_desc(score_checks(d), "Physical access control")
        assert "biometric" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# CCTV
# ════════════════════════════════════════════════════════════════════

class TestCCTV:
    def test_cctv_present_is_green(self):
        f = _find_desc(score_checks(_clean()), "CCTV coverage")
        assert f["status"] == "GREEN"

    def test_no_cctv_standard_premises_is_amber(self):
        d = _clean("office")
        d["cctv_coverage"] = False
        f = _find_desc(score_checks(d), "CCTV coverage")
        assert f["status"] == "AMBER"

    def test_no_cctv_server_room_is_red(self):
        d = _clean("server room")
        d["cctv_coverage"] = False
        f = _find_desc(score_checks(d), "CCTV coverage")
        assert f["status"] == "RED"

    def test_cctv_areas_in_commentary(self):
        d = _clean()
        d["cctv_areas_covered"] = "entrance, car park"
        f = _find_desc(score_checks(d), "CCTV coverage")
        assert "entrance, car park" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Intruder alarm
# ════════════════════════════════════════════════════════════════════

class TestIntruderAlarm:
    def test_alarm_present_is_green(self):
        f = _find_desc(score_checks(_clean()), "Intruder alarm")
        assert f["status"] == "GREEN"

    def test_no_alarm_standard_is_amber(self):
        d = _clean("office")
        d["intruder_alarm"] = False
        f = _find_desc(score_checks(d), "Intruder alarm")
        assert f["status"] == "AMBER"

    def test_no_alarm_data_centre_is_red(self):
        d = _clean("data centre")
        d["intruder_alarm"] = False
        f = _find_desc(score_checks(d), "Intruder alarm")
        assert f["status"] == "RED"

    def test_alarm_standard_in_commentary(self):
        d = _clean()
        d["alarm_standard"] = "BS EN 50131"
        f = _find_desc(score_checks(d), "Intruder alarm")
        assert "BS EN 50131" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Security personnel
# ════════════════════════════════════════════════════════════════════

class TestSecurityPersonnel:
    def test_personnel_present_is_green(self):
        f = _find_desc(score_checks(_clean()), "Security personnel")
        assert f["status"] == "GREEN"

    def test_no_personnel_is_amber(self):
        d = _clean()
        d["security_personnel_on_site"] = False
        f = _find_desc(score_checks(d), "Security personnel")
        assert f["status"] == "AMBER"

    def test_no_personnel_even_data_centre_is_amber(self):
        d = _clean("data centre")
        d["security_personnel_on_site"] = False
        f = _find_desc(score_checks(d), "Security personnel")
        assert f["status"] == "AMBER"

    def test_security_hours_in_commentary(self):
        d = _clean()
        d["security_hours"] = "08:00–20:00 Mon–Fri"
        f = _find_desc(score_checks(d), "Security personnel")
        assert "08:00–20:00 Mon–Fri" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Perimeter
# ════════════════════════════════════════════════════════════════════

class TestPerimeter:
    def test_perimeter_present_is_green(self):
        f = _find_desc(score_checks(_clean()), "Physical perimeter security")
        assert f["status"] == "GREEN"

    def test_no_perimeter_is_amber(self):
        d = _clean()
        d["perimeter_security"] = False
        f = _find_desc(score_checks(d), "Physical perimeter security")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Visitor management
# ════════════════════════════════════════════════════════════════════

class TestVisitorManagement:
    def test_visitor_mgmt_present_is_green(self):
        f = _find_desc(score_checks(_clean()), "Visitor management")
        assert f["status"] == "GREEN"

    def test_no_visitor_mgmt_is_amber(self):
        d = _clean()
        d["visitor_management_process"] = False
        f = _find_desc(score_checks(d), "Visitor management")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Secure document disposal
# ════════════════════════════════════════════════════════════════════

class TestDocumentDisposal:
    def test_disposal_in_place_is_green(self):
        f = _find_desc(score_checks(_clean()), "Secure document")
        assert f["status"] == "GREEN"

    def test_no_disposal_is_red(self):
        d = _clean()
        d["secure_document_disposal"] = False
        f = _find_desc(score_checks(d), "Secure document")
        assert f["status"] == "RED"

    def test_missing_key_is_red(self):
        d = _clean()
        d.pop("secure_document_disposal", None)
        f = _find_desc(score_checks(d), "Secure document")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Business continuity plan
# ════════════════════════════════════════════════════════════════════

class TestBCP:
    def test_bcp_in_place_is_green(self):
        f = _find_desc(score_checks(_clean()), "Business continuity")
        assert f["status"] == "GREEN"

    def test_no_bcp_is_red(self):
        d = _clean()
        d["business_continuity_plan_for_premises"] = False
        f = _find_desc(score_checks(d), "Business continuity")
        assert f["status"] == "RED"

    def test_missing_bcp_key_is_red(self):
        d = _clean()
        d.pop("business_continuity_plan_for_premises", None)
        f = _find_desc(score_checks(d), "Business continuity")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Annual security review date
# ════════════════════════════════════════════════════════════════════

class TestAnnualReview:
    def test_recent_review_is_green(self):
        f = _find_desc(score_checks(_clean()), "Annual physical security review")
        assert f["status"] == "GREEN"

    def test_overdue_review_is_amber(self):
        d = _clean()
        d["last_physical_security_review_date"] = "2024-01-01"
        f = _find_desc(score_checks(d), "Annual physical security review")
        assert f["status"] == "AMBER"

    def test_no_review_date_is_amber(self):
        d = _clean()
        d["last_physical_security_review_date"] = None
        f = _find_desc(score_checks(d), "Annual physical security review")
        assert f["status"] == "AMBER"

    def test_missing_review_key_is_amber(self):
        d = _clean()
        d.pop("last_physical_security_review_date", None)
        f = _find_desc(score_checks(d), "Annual physical security review")
        assert f["status"] == "AMBER"

    def test_exactly_365_days_is_green(self):
        from datetime import date, timedelta
        d = _clean()
        d["last_physical_security_review_date"] = (date.today() - timedelta(days=364)).strftime("%Y-%m-%d")
        f = _find_desc(score_checks(d), "Annual physical security review")
        assert f["status"] == "GREEN"

    def test_366_days_is_amber(self):
        from datetime import date, timedelta
        d = _clean()
        d["last_physical_security_review_date"] = (date.today() - timedelta(days=366)).strftime("%Y-%m-%d")
        f = _find_desc(score_checks(d), "Annual physical security review")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Prior incidents
# ════════════════════════════════════════════════════════════════════

class TestPriorIncidents:
    def test_no_incidents_is_green(self):
        f = _find_desc(score_checks(_clean()), "Prior security incidents")
        assert f["status"] == "GREEN"

    def test_incident_remediated_is_green(self):
        d = _clean()
        d["prior_incidents"] = "Break-in attempt Q1 2026"
        d["prior_incidents_remediated"] = True
        f = _find_desc(score_checks(d), "Prior security incidents remediated")
        assert f["status"] == "GREEN"

    def test_incident_not_remediated_is_red(self):
        d = _clean()
        d["prior_incidents"] = "Tailgating incident 2025"
        d["prior_incidents_remediated"] = False
        f = _find_desc(score_checks(d), "Prior security incidents remediated")
        assert f["status"] == "RED"

    def test_incident_detail_in_commentary(self):
        d = _clean()
        d["prior_incidents"] = "Stolen laptop 2026-Q2"
        d["prior_incidents_remediated"] = True
        f = _find_desc(score_checks(d), "Prior security incidents remediated")
        assert "Stolen laptop 2026-Q2" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Overall structure
# ════════════════════════════════════════════════════════════════════

class TestOverallStructure:
    def test_all_findings_have_required_keys(self):
        for f in score_checks(_clean()):
            assert all(k in f for k in ("area", "rule", "description", "status", "commentary"))

    def test_all_statuses_valid(self):
        for f in score_checks(_clean()):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_all_green_clean_premises(self):
        d = _clean()
        d["last_physical_security_review_date"] = "2026-11-01"
        d["prior_incidents"] = None
        for f in score_checks(d):
            assert f["status"] == "GREEN", f"{f['description']} should be GREEN"

    def test_full_failure_scenario(self):
        d = {
            "premises_type": "data centre",
            "access_control_in_place": False,
            "cctv_coverage": False,
            "intruder_alarm": False,
            "security_personnel_on_site": False,
            "perimeter_security": False,
            "visitor_management_process": False,
            "secure_document_disposal": False,
            "business_continuity_plan_for_premises": False,
            "last_physical_security_review_date": None,
            "prior_incidents": "Major breach 2025",
            "prior_incidents_remediated": False,
        }
        findings = score_checks(d)
        red = [f for f in findings if f["status"] == "RED"]
        assert len(red) >= 5

    def test_empty_dict_does_not_crash(self):
        findings = score_checks({})
        assert isinstance(findings, list)
        assert len(findings) >= 8
