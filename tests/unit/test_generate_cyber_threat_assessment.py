"""
Unit tests for tools/generate_cyber_threat_assessment.py

Covers:
  - score_checks() — all 9 control branches:
      PS21/3  IBS identified
      PS21/3  Impact tolerances
      PS21/3  Scenario testing
      CBEST   date logic (> 3 years, within 3 years, False, None)
      SYSC 7  MFA on critical systems
      SYSC 7  Privileged access management (PAM)
      SYSC 7  Cyber incident response plan
      PS21/3  IRP tested
      PS21/3  Third-party cyber risk assessed
"""

import sys
from pathlib import Path
from datetime import date, timedelta

import pytest

# ── path setup ───────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

from generate_cyber_threat_assessment import score_checks


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _find(findings: list, rule: str) -> dict:
    return next(f for f in findings if f["rule"] == rule)


def _find_desc(findings: list, desc_fragment: str) -> dict:
    return next(f for f in findings if desc_fragment.lower() in f["description"].lower())


def _days_ago(n: int) -> str:
    return (date.today() - timedelta(days=n)).strftime("%Y-%m-%d")


# ════════════════════════════════════════════════════════════════════
# Fixtures
# ════════════════════════════════════════════════════════════════════

@pytest.fixture
def all_compliant():
    """All controls pass — green across the board."""
    return {
        "firm_name": "Secure Bank plc",
        "frn": "111111",
        "ibs_identified": True,
        "impact_tolerances_set": True,
        "scenario_testing_completed": True,
        "cbest_assessment_completed": True,
        "last_cbest_date": _days_ago(365),   # 1 year ago — within 3 year limit
        "mfa_on_critical_systems": True,
        "privileged_access_management": True,
        "cyber_incident_response_plan_exists": True,
        "cyber_response_plan_tested": True,
        "third_party_cyber_risk_assessed": True,
    }


@pytest.fixture
def all_failing():
    """All controls fail — worst case."""
    return {
        "firm_name": "Risky Bank Ltd",
        "frn": "000001",
        "ibs_identified": False,
        "impact_tolerances_set": False,
        "scenario_testing_completed": False,
        "cbest_assessment_completed": False,
        "last_cbest_date": None,
        "mfa_on_critical_systems": False,
        "privileged_access_management": False,
        "cyber_incident_response_plan_exists": False,
        "cyber_response_plan_tested": False,
        "third_party_cyber_risk_assessed": False,
    }


# ════════════════════════════════════════════════════════════════════
# PS21/3 — Important Business Services
# ════════════════════════════════════════════════════════════════════

class TestIBSIdentified:
    def test_identified_true_is_green(self, all_compliant):
        f = _find_desc(score_checks(all_compliant), "Important Business Services")
        assert f["status"] == "GREEN"

    def test_identified_false_is_red(self, all_failing):
        f = _find_desc(score_checks(all_failing), "Important Business Services")
        assert f["status"] == "RED"

    def test_missing_key_is_red(self):
        f = _find_desc(score_checks({}), "Important Business Services")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# PS21/3 — Impact tolerances
# ════════════════════════════════════════════════════════════════════

class TestImpactTolerances:
    def test_set_true_is_green(self, all_compliant):
        f = _find_desc(score_checks(all_compliant), "Impact tolerances")
        assert f["status"] == "GREEN"

    def test_set_false_is_red(self, all_failing):
        f = _find_desc(score_checks(all_failing), "Impact tolerances")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# PS21/3 — Scenario testing
# ════════════════════════════════════════════════════════════════════

class TestScenarioTesting:
    def test_completed_true_is_green(self, all_compliant):
        f = _find_desc(score_checks(all_compliant), "Scenario testing")
        assert f["status"] == "GREEN"

    def test_completed_false_is_amber(self, all_failing):
        f = _find_desc(score_checks(all_failing), "Scenario testing")
        assert f["status"] == "AMBER"

    def test_missing_is_amber(self):
        f = _find_desc(score_checks({}), "Scenario testing")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# CBEST — date and completion logic
# ════════════════════════════════════════════════════════════════════

class TestCBESTStatus:
    def test_completed_within_3_years_is_green(self, all_compliant):
        all_compliant["cbest_assessment_completed"] = True
        all_compliant["last_cbest_date"] = _days_ago(730)  # 2 years
        f = _find(score_checks(all_compliant), "CBEST")
        assert f["status"] == "GREEN"

    def test_completed_exactly_3_years_is_green(self, all_compliant):
        all_compliant["cbest_assessment_completed"] = True
        all_compliant["last_cbest_date"] = _days_ago(1095)
        f = _find(score_checks(all_compliant), "CBEST")
        assert f["status"] == "GREEN"

    def test_completed_over_3_years_is_amber(self, all_compliant):
        all_compliant["cbest_assessment_completed"] = True
        all_compliant["last_cbest_date"] = _days_ago(1096)  # just over 3 years
        f = _find(score_checks(all_compliant), "CBEST")
        assert f["status"] == "AMBER"

    def test_days_in_amber_commentary(self, all_compliant):
        all_compliant["cbest_assessment_completed"] = True
        all_compliant["last_cbest_date"] = _days_ago(1500)
        f = _find(score_checks(all_compliant), "CBEST")
        assert "1500" in f["commentary"]

    def test_cbest_false_is_red(self, all_failing):
        all_failing["cbest_assessment_completed"] = False
        f = _find(score_checks(all_failing), "CBEST")
        assert f["status"] == "RED"

    def test_cbest_none_no_date_is_amber(self):
        """cbest_assessment_completed missing/None → unknown → AMBER."""
        data = {"cbest_assessment_completed": None}
        f = _find(score_checks(data), "CBEST")
        assert f["status"] == "AMBER"

    def test_cbest_true_no_date_is_amber(self, all_compliant):
        """cbest True but no date — the if-branch requires both."""
        all_compliant.pop("last_cbest_date", None)
        f = _find(score_checks(all_compliant), "CBEST")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# MFA on critical systems
# ════════════════════════════════════════════════════════════════════

class TestMFA:
    def test_mfa_true_is_green(self, all_compliant):
        f = _find_desc(score_checks(all_compliant), "MFA deployed")
        assert f["status"] == "GREEN"

    def test_mfa_false_is_red(self, all_failing):
        f = _find_desc(score_checks(all_failing), "MFA deployed")
        assert f["status"] == "RED"

    def test_mfa_missing_is_red(self):
        f = _find_desc(score_checks({}), "MFA deployed")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Privileged access management (PAM)
# ════════════════════════════════════════════════════════════════════

class TestPAM:
    def test_pam_true_is_green(self, all_compliant):
        f = _find_desc(score_checks(all_compliant), "Privileged access")
        assert f["status"] == "GREEN"

    def test_pam_false_is_amber(self, all_failing):
        f = _find_desc(score_checks(all_failing), "Privileged access")
        assert f["status"] == "AMBER"

    def test_pam_missing_is_amber(self):
        f = _find_desc(score_checks({}), "Privileged access")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Cyber incident response plan
# ════════════════════════════════════════════════════════════════════

class TestIncidentResponsePlan:
    def test_irp_exists_is_green(self, all_compliant):
        f = _find_desc(score_checks(all_compliant), "incident response plan exists")
        assert f["status"] == "GREEN"

    def test_irp_missing_is_red(self, all_failing):
        f = _find_desc(score_checks(all_failing), "incident response plan exists")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# IRP tested in last 12 months
# ════════════════════════════════════════════════════════════════════

class TestIRPTested:
    def test_tested_true_is_green(self, all_compliant):
        f = _find_desc(score_checks(all_compliant), "Incident response plan tested")
        assert f["status"] == "GREEN"

    def test_not_tested_is_amber(self, all_failing):
        f = _find_desc(score_checks(all_failing), "Incident response plan tested")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Third-party cyber risk assessed
# ════════════════════════════════════════════════════════════════════

class TestThirdPartyCyberRisk:
    def test_assessed_true_is_green(self, all_compliant):
        f = _find_desc(score_checks(all_compliant), "Third-party")
        assert f["status"] == "GREEN"

    def test_not_assessed_is_red(self, all_failing):
        f = _find_desc(score_checks(all_failing), "Third-party")
        assert f["status"] == "RED"

    def test_missing_is_red(self):
        f = _find_desc(score_checks({}), "Third-party")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Overall structure
# ════════════════════════════════════════════════════════════════════

class TestOverallStructure:
    def test_returns_nine_findings(self, all_compliant):
        assert len(score_checks(all_compliant)) == 9

    def test_all_findings_have_required_keys(self, all_compliant):
        for f in score_checks(all_compliant):
            assert "area" in f
            assert "rule" in f
            assert "description" in f
            assert "status" in f
            assert "commentary" in f

    def test_all_statuses_are_valid(self, all_compliant):
        for f in score_checks(all_compliant):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_all_compliant_no_red(self, all_compliant):
        for f in score_checks(all_compliant):
            assert f["status"] != "RED"

    def test_all_failing_has_red_findings(self, all_failing):
        statuses = {f["status"] for f in score_checks(all_failing)}
        assert "RED" in statuses

    def test_empty_dict_returns_nine_findings(self):
        findings = score_checks({})
        assert len(findings) == 9

    def test_empty_dict_no_crashes(self):
        for f in score_checks({}):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    @pytest.mark.parametrize("field,value,area", [
        ("ibs_identified",                  True,  "FCA Operational Resilience"),
        ("impact_tolerances_set",           True,  "FCA Operational Resilience"),
        ("scenario_testing_completed",      True,  "FCA Operational Resilience"),
        ("mfa_on_critical_systems",         True,  "Cyber Controls"),
        ("privileged_access_management",    True,  "Cyber Controls"),
        ("cyber_incident_response_plan_exists", True, "Incident Response"),
        ("cyber_response_plan_tested",      True,  "Incident Response"),
        ("third_party_cyber_risk_assessed", True,  "Third-Party Risk"),
    ])
    def test_each_control_area_is_correct(self, field, value, area):
        data = {field: value}
        findings = score_checks(data)
        matching = [f for f in findings if f["area"] == area]
        assert len(matching) >= 1
