"""
Unit tests for tools/generate_fca_incident_response.py

Covers score_checks() — all branches:
  FCA notification (yes/no/unknown + timeliness check ≤24h vs >24h)
  ICO notification (data breach incidents only)
  CASS breach assessment (CASS incidents only)
  Incident containment
  Root cause identification
  Remediation actions
  Lessons learned
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

import pytest

# ── path setup ───────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

from generate_fca_incident_response import score_checks


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _fmt(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M")


def _find_area(findings: list, area: str) -> dict:
    return next(f for f in findings if f["area"] == area)


def _find_desc(findings: list, fragment: str) -> dict:
    return next(f for f in findings if fragment.lower() in f["description"].lower())


def _clean_generic() -> dict:
    inc = datetime(2026, 12, 1, 9, 0)
    notif = inc + timedelta(hours=12)
    return {
        "firm_name": "Test Bank",
        "incident_type": "cyber attack",
        "incident_datetime": _fmt(inc),
        "fca_notified": True,
        "fca_notification_datetime": _fmt(notif),
        "fca_notification_reference": "FCA-REF-001",
        "incident_contained": True,
        "containment_date": "2026-12-01",
        "root_cause": "Phishing email led to credential compromise",
        "remediation_actions": "MFA enforced, password reset for all users",
        "lessons_learned": "Phishing simulation programme to be implemented",
    }


def _clean_data_breach() -> dict:
    d = _clean_generic()
    d["incident_type"] = "data breach"
    d["ico_notified"] = True
    return d


def _clean_cass() -> dict:
    d = _clean_generic()
    d["incident_type"] = "cass reconciliation failure"
    d["client_assets_affected"] = False
    d["client_assets_amount"] = 0
    return d


# ════════════════════════════════════════════════════════════════════
# FCA Notification
# ════════════════════════════════════════════════════════════════════

class TestFCANotification:
    def test_notified_within_24h_is_green(self):
        f = _find_area(score_checks(_clean_generic()), "FCA Notification")
        assert f["status"] == "GREEN"

    def test_notified_exactly_24h_is_green(self):
        inc = datetime(2026, 12, 1, 9, 0)
        d = _clean_generic()
        d["fca_notification_datetime"] = _fmt(inc + timedelta(hours=24))
        f = _find_area(score_checks(d), "FCA Notification")
        assert f["status"] == "GREEN"

    def test_notified_after_24h_is_amber(self):
        inc = datetime(2026, 12, 1, 9, 0)
        d = _clean_generic()
        d["fca_notification_datetime"] = _fmt(inc + timedelta(hours=25))
        f = _find_area(score_checks(d), "FCA Notification")
        assert f["status"] == "AMBER"

    def test_notified_no_times_is_green(self):
        d = _clean_generic()
        d.pop("incident_datetime", None)
        d.pop("fca_notification_datetime", None)
        f = _find_area(score_checks(d), "FCA Notification")
        assert f["status"] == "GREEN"

    def test_ref_in_commentary_when_no_times(self):
        d = _clean_generic()
        d.pop("incident_datetime", None)
        d.pop("fca_notification_datetime", None)
        d["fca_notification_reference"] = "FCA-XYZ-999"
        f = _find_area(score_checks(d), "FCA Notification")
        assert "FCA-XYZ-999" in f["commentary"]

    def test_not_notified_is_red(self):
        d = _clean_generic()
        d["fca_notified"] = False
        f = _find_area(score_checks(d), "FCA Notification")
        assert f["status"] == "RED"

    def test_notification_unknown_is_amber(self):
        d = _clean_generic()
        d["fca_notified"] = None
        f = _find_area(score_checks(d), "FCA Notification")
        assert f["status"] == "AMBER"

    def test_missing_fca_notified_is_amber(self):
        d = _clean_generic()
        d.pop("fca_notified", None)
        f = _find_area(score_checks(d), "FCA Notification")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# ICO Notification — only appears for data breach incidents
# ════════════════════════════════════════════════════════════════════

class TestICONotification:
    def test_non_data_breach_no_ico_finding(self):
        findings = score_checks(_clean_generic())
        ico = [f for f in findings if f["area"] == "ICO Notification"]
        assert len(ico) == 0

    def test_data_breach_ico_notified_is_green(self):
        f = _find_area(score_checks(_clean_data_breach()), "ICO Notification")
        assert f["status"] == "GREEN"

    def test_data_breach_ico_not_notified_is_red(self):
        d = _clean_data_breach()
        d["ico_notified"] = False
        f = _find_area(score_checks(d), "ICO Notification")
        assert f["status"] == "RED"

    def test_data_breach_ico_unknown_is_amber(self):
        d = _clean_data_breach()
        d["ico_notified"] = None
        f = _find_area(score_checks(d), "ICO Notification")
        assert f["status"] == "AMBER"

    def test_data_incident_type_case_insensitive(self):
        d = _clean_generic()
        d["incident_type"] = "DATA LOSS EVENT"
        d["ico_notified"] = True
        findings = score_checks(d)
        ico = [f for f in findings if f["area"] == "ICO Notification"]
        assert len(ico) == 1

    def test_uk_gdpr_rule_cited(self):
        f = _find_area(score_checks(_clean_data_breach()), "ICO Notification")
        assert "GDPR" in f["rule"] or "GDPR" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# CASS Breach — only appears for cass incidents
# ════════════════════════════════════════════════════════════════════

class TestCASSBreach:
    def test_non_cass_incident_no_cass_finding(self):
        findings = score_checks(_clean_generic())
        cass = [f for f in findings if f["area"] == "CASS Breach"]
        assert len(cass) == 0

    def test_cass_no_assets_affected_is_green(self):
        f = _find_area(score_checks(_clean_cass()), "CASS Breach")
        assert f["status"] == "GREEN"

    def test_cass_assets_affected_is_red(self):
        d = _clean_cass()
        d["client_assets_affected"] = True
        d["client_assets_amount"] = "2,500,000"
        f = _find_area(score_checks(d), "CASS Breach")
        assert f["status"] == "RED"

    def test_cass_amount_in_commentary(self):
        d = _clean_cass()
        d["client_assets_affected"] = True
        d["client_assets_amount"] = "1,000,000"
        f = _find_area(score_checks(d), "CASS Breach")
        assert "1,000,000" in f["commentary"]

    def test_cass_case_insensitive(self):
        d = _clean_generic()
        d["incident_type"] = "CASS 7 Reconciliation Failure"
        d["client_assets_affected"] = False
        findings = score_checks(d)
        cass = [f for f in findings if f["area"] == "CASS Breach"]
        assert len(cass) == 1


# ════════════════════════════════════════════════════════════════════
# Containment
# ════════════════════════════════════════════════════════════════════

class TestContainment:
    def test_contained_is_green(self):
        f = _find_area(score_checks(_clean_generic()), "Containment")
        assert f["status"] == "GREEN"

    def test_not_contained_is_red(self):
        d = _clean_generic()
        d["incident_contained"] = False
        f = _find_area(score_checks(d), "Containment")
        assert f["status"] == "RED"

    def test_containment_date_in_commentary(self):
        d = _clean_generic()
        d["containment_date"] = "2026-12-05"
        f = _find_area(score_checks(d), "Containment")
        assert "2026-12-05" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Root cause
# ════════════════════════════════════════════════════════════════════

class TestRootCause:
    def test_root_cause_identified_is_green(self):
        f = _find_area(score_checks(_clean_generic()), "Root Cause")
        assert f["status"] == "GREEN"

    def test_no_root_cause_is_amber(self):
        d = _clean_generic()
        d["root_cause"] = None
        f = _find_area(score_checks(d), "Root Cause")
        assert f["status"] == "AMBER"

    def test_under_investigation_is_amber(self):
        d = _clean_generic()
        d["root_cause"] = "under investigation"
        f = _find_area(score_checks(d), "Root Cause")
        assert f["status"] == "AMBER"

    def test_root_cause_detail_in_commentary(self):
        d = _clean_generic()
        d["root_cause"] = "Unpatched VPN vulnerability CVE-2026-9999"
        f = _find_area(score_checks(d), "Root Cause")
        assert "CVE-2026-9999" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Remediation
# ════════════════════════════════════════════════════════════════════

class TestRemediation:
    def test_remediation_documented_is_green(self):
        f = _find_area(score_checks(_clean_generic()), "Remediation")
        assert f["status"] == "GREEN"

    def test_no_remediation_is_amber(self):
        d = _clean_generic()
        d["remediation_actions"] = None
        f = _find_area(score_checks(d), "Remediation")
        assert f["status"] == "AMBER"

    def test_remediation_detail_in_commentary(self):
        d = _clean_generic()
        d["remediation_actions"] = "Firewall rules updated"
        f = _find_area(score_checks(d), "Remediation")
        assert "Firewall rules updated" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Lessons learned
# ════════════════════════════════════════════════════════════════════

class TestLessonsLearned:
    def test_lessons_documented_is_green(self):
        f = _find_area(score_checks(_clean_generic()), "Lessons Learned")
        assert f["status"] == "GREEN"

    def test_no_lessons_is_amber(self):
        d = _clean_generic()
        d["lessons_learned"] = None
        f = _find_area(score_checks(d), "Lessons Learned")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Combined scenarios
# ════════════════════════════════════════════════════════════════════

class TestCombinedScenarios:
    def test_full_cass_data_breach_with_all_findings(self):
        inc = datetime(2026, 12, 1, 9, 0)
        d = {
            "incident_type": "cass data breach",
            "incident_datetime": _fmt(inc),
            "fca_notified": True,
            "fca_notification_datetime": _fmt(inc + timedelta(hours=10)),
            "ico_notified": True,
            "client_assets_affected": True,
            "client_assets_amount": "5,000,000",
            "incident_contained": True,
            "containment_date": "2026-12-02",
            "root_cause": "SQL injection in legacy API",
            "remediation_actions": "API patched and input validation added",
            "lessons_learned": "Penetration testing schedule accelerated",
        }
        findings = score_checks(d)
        areas = {f["area"] for f in findings}
        assert "FCA Notification" in areas
        assert "ICO Notification" in areas
        assert "CASS Breach" in areas
        assert "Containment" in areas

    def test_worst_case_all_red(self):
        d = {
            "incident_type": "cass data breach",
            "fca_notified": False,
            "ico_notified": False,
            "client_assets_affected": True,
            "incident_contained": False,
            "root_cause": None,
            "remediation_actions": None,
            "lessons_learned": None,
        }
        findings = score_checks(d)
        red = [f for f in findings if f["status"] == "RED"]
        assert len(red) >= 4

    def test_all_findings_have_required_keys(self):
        for f in score_checks(_clean_generic()):
            assert all(k in f for k in ("area", "rule", "description", "status", "commentary"))

    def test_all_statuses_valid(self):
        for f in score_checks(_clean_generic()):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_empty_dict_does_not_crash(self):
        findings = score_checks({})
        assert isinstance(findings, list)
        assert len(findings) >= 4
