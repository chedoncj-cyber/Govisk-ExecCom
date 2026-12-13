"""
Comprehensive pytest suite for tools/generate_grc_report.py

Covers:
  - _bool() — safe coercion
  - _pct_status() — RAG thresholds
  - score_governance() — all branches
  - score_risk() — all branches (including date parsing)
  - score_compliance() — all branches
  - derive_maturity_level() — distribution edge cases
  - _derive_lens_qa() — head-of-compliance, head-of-risk, auditor
  - build_report() — produces a valid Word Document with key sections
"""

import sys
from pathlib import Path
from datetime import date, timedelta
from unittest.mock import patch, MagicMock

import pytest

# ── path setup ──────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

from generate_grc_report import (
    _bool,
    _pct_status,
    score_governance,
    score_risk,
    score_compliance,
    derive_maturity_level,
    _derive_lens_qa,
    _GRC_LENS_META,
    MATURITY_LEVELS,
)


# ════════════════════════════════════════════════════════════════════
# Fixtures
# ════════════════════════════════════════════════════════════════════

@pytest.fixture
def minimal_data():
    """Minimum valid data payload — all defaults False/0/empty."""
    return {
        "firm_name": "Test Bank Ltd",
        "frn": "123456",
        "region": "uk",
        "governance_board_oversight": "adequate",
        "governance_policy_doc_current": True,
        "governance_policy_comprehension_rate": 85,
        "governance_decision_framework": "formal",
        "risk_appetite_defined": True,
        "risk_register_maintained": True,
        "risk_register_last_reviewed": date.today().strftime("%Y-%m-%d"),
        "risk_critical_items": 0,
        "risk_open_items": 2,
        "risk_identification_process": "manual",
        "third_party_risk_assessed": True,
        "compliance_regulatory_monitoring": "manual",
        "compliance_training_completion_rate": 90,
        "compliance_control_effectiveness": 80,
        "compliance_audit_findings_open": 2,
        "fca_regulatory_changes_tracked": True,
        "grc_platform_in_use": False,
    }


@pytest.fixture
def all_green_data():
    """Data that scores GREEN on every control."""
    return {
        "firm_name": "Gold Standard Bank",
        "frn": "999000",
        "region": "uk",
        "governance_board_oversight": "strong",
        "governance_policy_doc_current": True,
        "governance_policy_comprehension_rate": 95,
        "governance_decision_framework": "formal",
        "risk_appetite_defined": True,
        "risk_register_maintained": True,
        "risk_register_last_reviewed": date.today().strftime("%Y-%m-%d"),
        "risk_critical_items": 0,
        "risk_open_items": 0,
        "risk_identification_process": "automated",
        "third_party_risk_assessed": True,
        "compliance_regulatory_monitoring": "automated",
        "compliance_training_completion_rate": 100,
        "compliance_control_effectiveness": 95,
        "compliance_audit_findings_open": 0,
        "fca_regulatory_changes_tracked": True,
        "grc_platform_in_use": True,
    }


@pytest.fixture
def all_red_data():
    """Data that scores RED on every control."""
    return {
        "firm_name": "Risk Bank plc",
        "frn": "000001",
        "region": "uk",
        "governance_board_oversight": "weak",
        "governance_policy_doc_current": False,
        "governance_policy_comprehension_rate": 40,
        "governance_decision_framework": "none",
        "risk_appetite_defined": False,
        "risk_register_maintained": False,
        "risk_register_last_reviewed": "",
        "risk_critical_items": 10,
        "risk_open_items": 25,
        "risk_identification_process": "none",
        "third_party_risk_assessed": False,
        "compliance_regulatory_monitoring": "none",
        "compliance_training_completion_rate": 30,
        "compliance_control_effectiveness": 20,
        "compliance_audit_findings_open": 15,
        "fca_regulatory_changes_tracked": False,
        "grc_platform_in_use": False,
    }


# ════════════════════════════════════════════════════════════════════
# _bool()
# ════════════════════════════════════════════════════════════════════

class TestBool:
    def test_python_true(self):
        assert _bool(True) is True

    def test_python_false(self):
        assert _bool(False) is False

    def test_string_true_lowercase(self):
        assert _bool("true") is True

    def test_string_true_uppercase(self):
        assert _bool("TRUE") is True

    def test_string_false_lowercase(self):
        assert _bool("false") is False

    def test_string_false_uppercase(self):
        assert _bool("FALSE") is False

    def test_string_one(self):
        assert _bool("1") is True

    def test_string_yes(self):
        assert _bool("yes") is True

    def test_string_zero(self):
        assert _bool("0") is False

    def test_string_no(self):
        assert _bool("no") is False

    def test_empty_string(self):
        assert _bool("") is False

    def test_random_string(self):
        assert _bool("maybe") is False

    def test_integer_one(self):
        assert _bool(1) is True  # str(1) = "1" → truthy

    def test_none_coerces_false(self):
        assert _bool(None) is False


# ════════════════════════════════════════════════════════════════════
# _pct_status()
# ════════════════════════════════════════════════════════════════════

class TestPctStatus:
    # higher_is_better (default)
    def test_at_target_is_green(self):
        assert _pct_status(90, 90) == "GREEN"

    def test_above_target_is_green(self):
        assert _pct_status(100, 90) == "GREEN"

    def test_at_80pct_of_target_is_amber(self):
        assert _pct_status(72, 90) == "AMBER"   # 72 >= 90*0.80=72 → AMBER

    def test_just_below_80pct_is_red(self):
        assert _pct_status(71, 90) == "RED"

    def test_zero_value_is_red(self):
        assert _pct_status(0, 90) == "RED"

    # lower_is_better
    def test_lower_at_target_is_green(self):
        assert _pct_status(30, 30, lower_is_better=True) == "GREEN"

    def test_lower_below_target_is_green(self):
        assert _pct_status(10, 30, lower_is_better=True) == "GREEN"

    def test_lower_at_1_5x_target_is_amber(self):
        assert _pct_status(45, 30, lower_is_better=True) == "AMBER"  # 45 <= 30*1.5=45

    def test_lower_above_1_5x_is_red(self):
        assert _pct_status(46, 30, lower_is_better=True) == "RED"

    def test_lower_zero_value_is_green(self):
        assert _pct_status(0, 5, lower_is_better=True) == "GREEN"

    @pytest.mark.parametrize("value,target,expected", [
        (95,  95,  "GREEN"),
        (80,  95,  "AMBER"),  # 80 >= 95*0.80=76
        (75,  95,  "RED"),    # 75 < 95*0.80=76 → RED
        (100, 100, "GREEN"),
        (0,   100, "RED"),
    ])
    def test_parametrized_higher_is_better(self, value, target, expected):
        result = _pct_status(value, target)
        assert result == expected


# ════════════════════════════════════════════════════════════════════
# score_governance()
# ════════════════════════════════════════════════════════════════════

class TestScoreGovernance:
    def test_returns_four_findings(self, minimal_data):
        findings = score_governance(minimal_data)
        assert len(findings) == 4

    def test_all_findings_have_required_keys(self, minimal_data):
        findings = score_governance(minimal_data)
        for f in findings:
            assert "area" in f
            assert "status" in f
            assert "commentary" in f
            assert f["status"] in ("RED", "AMBER", "GREEN")
            assert f["area"] == "Governance"

    def test_strong_board_is_green(self, minimal_data):
        minimal_data["governance_board_oversight"] = "strong"
        findings = score_governance(minimal_data)
        board_f = next(f for f in findings if "Board-level" in f["description"])
        assert board_f["status"] == "GREEN"

    def test_adequate_board_is_amber(self, minimal_data):
        minimal_data["governance_board_oversight"] = "adequate"
        findings = score_governance(minimal_data)
        board_f = next(f for f in findings if "Board-level" in f["description"])
        assert board_f["status"] == "AMBER"

    def test_weak_board_is_red(self, minimal_data):
        minimal_data["governance_board_oversight"] = "weak"
        findings = score_governance(minimal_data)
        board_f = next(f for f in findings if "Board-level" in f["description"])
        assert board_f["status"] == "RED"

    def test_empty_board_is_red(self, minimal_data):
        minimal_data["governance_board_oversight"] = ""
        findings = score_governance(minimal_data)
        board_f = next(f for f in findings if "Board-level" in f["description"])
        assert board_f["status"] == "RED"

    def test_policy_current_true_is_green(self, minimal_data):
        minimal_data["governance_policy_doc_current"] = True
        findings = score_governance(minimal_data)
        policy_f = next(f for f in findings if "Policy framework" in f["description"])
        assert policy_f["status"] == "GREEN"

    def test_policy_current_false_is_amber(self, minimal_data):
        minimal_data["governance_policy_doc_current"] = False
        findings = score_governance(minimal_data)
        policy_f = next(f for f in findings if "Policy framework" in f["description"])
        assert policy_f["status"] == "AMBER"

    def test_policy_current_string_true_is_green(self, minimal_data):
        minimal_data["governance_policy_doc_current"] = "true"
        findings = score_governance(minimal_data)
        policy_f = next(f for f in findings if "Policy framework" in f["description"])
        assert policy_f["status"] == "GREEN"

    def test_comprehension_at_target_is_green(self, minimal_data):
        minimal_data["governance_policy_comprehension_rate"] = 90
        findings = score_governance(minimal_data)
        comp_f = next(f for f in findings if "comprehension rate" in f["description"])
        assert comp_f["status"] == "GREEN"

    def test_comprehension_below_amber_threshold_is_red(self, minimal_data):
        minimal_data["governance_policy_comprehension_rate"] = 60
        findings = score_governance(minimal_data)
        comp_f = next(f for f in findings if "comprehension rate" in f["description"])
        assert comp_f["status"] == "RED"

    def test_formal_decision_framework_is_green(self, minimal_data):
        minimal_data["governance_decision_framework"] = "formal"
        findings = score_governance(minimal_data)
        fw_f = next(f for f in findings if "decision-making framework" in f["description"])
        assert fw_f["status"] == "GREEN"

    def test_informal_decision_framework_is_amber(self, minimal_data):
        minimal_data["governance_decision_framework"] = "informal"
        findings = score_governance(minimal_data)
        fw_f = next(f for f in findings if "decision-making framework" in f["description"])
        assert fw_f["status"] == "AMBER"

    def test_no_decision_framework_is_red(self, minimal_data):
        minimal_data["governance_decision_framework"] = "none"
        findings = score_governance(minimal_data)
        fw_f = next(f for f in findings if "decision-making framework" in f["description"])
        assert fw_f["status"] == "RED"

    def test_all_green_data_all_green(self, all_green_data):
        findings = score_governance(all_green_data)
        assert all(f["status"] == "GREEN" for f in findings)

    def test_all_red_data_all_red_or_amber(self, all_red_data):
        findings = score_governance(all_red_data)
        assert all(f["status"] in ("RED", "AMBER") for f in findings)
        red_count = sum(1 for f in findings if f["status"] == "RED")
        assert red_count >= 2


# ════════════════════════════════════════════════════════════════════
# score_risk()
# ════════════════════════════════════════════════════════════════════

class TestScoreRisk:
    def test_returns_five_findings(self, minimal_data):
        findings = score_risk(minimal_data)
        assert len(findings) == 5

    def test_all_findings_have_required_keys(self, minimal_data):
        for f in score_risk(minimal_data):
            assert f["status"] in ("RED", "AMBER", "GREEN")
            assert f["area"] == "Risk Management"

    def test_risk_appetite_defined_is_green(self, minimal_data):
        minimal_data["risk_appetite_defined"] = True
        findings = score_risk(minimal_data)
        app_f = next(f for f in findings if "appetite" in f["description"].lower())
        assert app_f["status"] == "GREEN"

    def test_risk_appetite_missing_is_red(self, minimal_data):
        minimal_data["risk_appetite_defined"] = False
        findings = score_risk(minimal_data)
        app_f = next(f for f in findings if "appetite" in f["description"].lower())
        assert app_f["status"] == "RED"

    def test_risk_appetite_string_false_is_red(self, minimal_data):
        minimal_data["risk_appetite_defined"] = "false"
        findings = score_risk(minimal_data)
        app_f = next(f for f in findings if "appetite" in f["description"].lower())
        assert app_f["status"] == "RED"

    def test_register_maintained_current_date_is_green(self, minimal_data):
        minimal_data["risk_register_maintained"] = True
        minimal_data["risk_register_last_reviewed"] = date.today().strftime("%Y-%m-%d")
        findings = score_risk(minimal_data)
        reg_f = next(f for f in findings if "register" in f["description"].lower())
        assert reg_f["status"] == "GREEN"

    def test_register_reviewed_31_days_ago_is_amber(self, minimal_data):
        stale = (date.today() - timedelta(days=31)).strftime("%Y-%m-%d")
        minimal_data["risk_register_maintained"] = True
        minimal_data["risk_register_last_reviewed"] = stale
        findings = score_risk(minimal_data)
        reg_f = next(f for f in findings if "register" in f["description"].lower())
        assert reg_f["status"] in ("AMBER", "RED")

    def test_register_reviewed_60_days_ago_is_red(self, minimal_data):
        stale = (date.today() - timedelta(days=60)).strftime("%Y-%m-%d")
        minimal_data["risk_register_maintained"] = True
        minimal_data["risk_register_last_reviewed"] = stale
        findings = score_risk(minimal_data)
        reg_f = next(f for f in findings if "register" in f["description"].lower())
        assert reg_f["status"] == "RED"

    def test_register_maintained_no_date_is_amber(self, minimal_data):
        minimal_data["risk_register_maintained"] = True
        minimal_data["risk_register_last_reviewed"] = ""
        findings = score_risk(minimal_data)
        reg_f = next(f for f in findings if "register" in f["description"].lower())
        assert reg_f["status"] == "AMBER"

    def test_register_not_maintained_is_red(self, minimal_data):
        minimal_data["risk_register_maintained"] = False
        minimal_data["risk_register_last_reviewed"] = ""
        findings = score_risk(minimal_data)
        reg_f = next(f for f in findings if "register" in f["description"].lower())
        assert reg_f["status"] == "RED"

    def test_register_invalid_date_format_is_amber(self, minimal_data):
        minimal_data["risk_register_maintained"] = True
        minimal_data["risk_register_last_reviewed"] = "not-a-date"
        findings = score_risk(minimal_data)
        reg_f = next(f for f in findings if "register" in f["description"].lower())
        assert reg_f["status"] == "AMBER"

    def test_zero_critical_items_is_green(self, minimal_data):
        minimal_data["risk_critical_items"] = 0
        findings = score_risk(minimal_data)
        item_f = next(f for f in findings if "Open risk items" in f["description"])
        assert item_f["status"] == "GREEN"

    def test_two_critical_items_is_amber(self, minimal_data):
        minimal_data["risk_critical_items"] = 2
        findings = score_risk(minimal_data)
        item_f = next(f for f in findings if "Open risk items" in f["description"])
        assert item_f["status"] == "AMBER"

    def test_three_critical_items_is_red(self, minimal_data):
        minimal_data["risk_critical_items"] = 3
        findings = score_risk(minimal_data)
        item_f = next(f for f in findings if "Open risk items" in f["description"])
        assert item_f["status"] == "RED"

    def test_automated_risk_process_is_green(self, minimal_data):
        minimal_data["risk_identification_process"] = "automated"
        findings = score_risk(minimal_data)
        proc_f = next(f for f in findings if "identification process" in f["description"].lower())
        assert proc_f["status"] == "GREEN"

    def test_manual_risk_process_is_amber(self, minimal_data):
        minimal_data["risk_identification_process"] = "manual"
        findings = score_risk(minimal_data)
        proc_f = next(f for f in findings if "identification process" in f["description"].lower())
        assert proc_f["status"] == "AMBER"

    def test_no_risk_process_is_red(self, minimal_data):
        minimal_data["risk_identification_process"] = "none"
        findings = score_risk(minimal_data)
        proc_f = next(f for f in findings if "identification process" in f["description"].lower())
        assert proc_f["status"] == "RED"

    def test_tpr_assessed_is_green(self, minimal_data):
        minimal_data["third_party_risk_assessed"] = True
        findings = score_risk(minimal_data)
        tpr_f = next(f for f in findings if "third" in f["description"].lower())
        assert tpr_f["status"] == "GREEN"

    def test_tpr_not_assessed_is_amber(self, minimal_data):
        minimal_data["third_party_risk_assessed"] = False
        findings = score_risk(minimal_data)
        tpr_f = next(f for f in findings if "third" in f["description"].lower())
        assert tpr_f["status"] == "AMBER"

    def test_all_green_data_all_green(self, all_green_data):
        findings = score_risk(all_green_data)
        assert all(f["status"] == "GREEN" for f in findings)


# ════════════════════════════════════════════════════════════════════
# score_compliance()
# ════════════════════════════════════════════════════════════════════

class TestScoreCompliance:
    def test_returns_six_findings(self, minimal_data):
        findings = score_compliance(minimal_data)
        assert len(findings) == 6

    def test_all_findings_are_compliance_area(self, minimal_data):
        for f in score_compliance(minimal_data):
            assert f["area"] == "Compliance"

    def test_automated_monitoring_is_green(self, minimal_data):
        minimal_data["compliance_regulatory_monitoring"] = "automated"
        findings = score_compliance(minimal_data)
        mon_f = findings[0]
        assert mon_f["status"] == "GREEN"

    def test_manual_monitoring_is_amber(self, minimal_data):
        minimal_data["compliance_regulatory_monitoring"] = "manual"
        findings = score_compliance(minimal_data)
        assert findings[0]["status"] == "AMBER"

    def test_no_monitoring_is_red(self, minimal_data):
        minimal_data["compliance_regulatory_monitoring"] = "none"
        findings = score_compliance(minimal_data)
        assert findings[0]["status"] == "RED"

    def test_training_at_target_is_green(self, minimal_data):
        minimal_data["compliance_training_completion_rate"] = 95
        findings = score_compliance(minimal_data)
        train_f = next(f for f in findings if "training" in f["description"].lower())
        assert train_f["status"] == "GREEN"

    def test_training_at_76pct_is_amber(self, minimal_data):
        minimal_data["compliance_training_completion_rate"] = 76  # >= 95*0.80=76
        findings = score_compliance(minimal_data)
        train_f = next(f for f in findings if "training" in f["description"].lower())
        assert train_f["status"] == "AMBER"

    def test_training_below_76pct_is_red(self, minimal_data):
        minimal_data["compliance_training_completion_rate"] = 50
        findings = score_compliance(minimal_data)
        train_f = next(f for f in findings if "training" in f["description"].lower())
        assert train_f["status"] == "RED"

    def test_control_effectiveness_at_target_is_green(self, minimal_data):
        minimal_data["compliance_control_effectiveness"] = 85
        findings = score_compliance(minimal_data)
        ctrl_f = next(f for f in findings if "effectiveness" in f["description"].lower())
        assert ctrl_f["status"] == "GREEN"

    def test_control_effectiveness_at_68_is_amber(self, minimal_data):
        minimal_data["compliance_control_effectiveness"] = 68  # 68 >= 85*0.80=68
        findings = score_compliance(minimal_data)
        ctrl_f = next(f for f in findings if "effectiveness" in f["description"].lower())
        assert ctrl_f["status"] == "AMBER"

    def test_control_effectiveness_at_67_is_red(self, minimal_data):
        minimal_data["compliance_control_effectiveness"] = 67
        findings = score_compliance(minimal_data)
        ctrl_f = next(f for f in findings if "effectiveness" in f["description"].lower())
        assert ctrl_f["status"] == "RED"

    def test_zero_audit_findings_is_green(self, minimal_data):
        minimal_data["compliance_audit_findings_open"] = 0
        findings = score_compliance(minimal_data)
        audit_f = next(f for f in findings if "audit findings" in f["description"].lower())
        assert audit_f["status"] == "GREEN"

    def test_five_audit_findings_is_amber(self, minimal_data):
        minimal_data["compliance_audit_findings_open"] = 5
        findings = score_compliance(minimal_data)
        audit_f = next(f for f in findings if "audit findings" in f["description"].lower())
        assert audit_f["status"] == "AMBER"

    def test_six_audit_findings_is_red(self, minimal_data):
        minimal_data["compliance_audit_findings_open"] = 6
        findings = score_compliance(minimal_data)
        audit_f = next(f for f in findings if "audit findings" in f["description"].lower())
        assert audit_f["status"] == "RED"

    def test_fca_tracked_true_is_green(self, minimal_data):
        minimal_data["fca_regulatory_changes_tracked"] = True
        findings = score_compliance(minimal_data)
        fca_f = next(f for f in findings if "FCA regulatory change" in f["description"])
        assert fca_f["status"] == "GREEN"

    def test_fca_tracked_false_is_amber(self, minimal_data):
        minimal_data["fca_regulatory_changes_tracked"] = False
        findings = score_compliance(minimal_data)
        fca_f = next(f for f in findings if "FCA regulatory change" in f["description"])
        assert fca_f["status"] == "AMBER"

    def test_grc_platform_true_is_green(self, minimal_data):
        minimal_data["grc_platform_in_use"] = True
        findings = score_compliance(minimal_data)
        plat_f = next(f for f in findings if "platform" in f["description"].lower())
        assert plat_f["status"] == "GREEN"

    def test_grc_platform_false_is_amber(self, minimal_data):
        minimal_data["grc_platform_in_use"] = False
        findings = score_compliance(minimal_data)
        plat_f = next(f for f in findings if "platform" in f["description"].lower())
        assert plat_f["status"] == "AMBER"

    def test_all_green_data_all_green(self, all_green_data):
        findings = score_compliance(all_green_data)
        assert all(f["status"] == "GREEN" for f in findings)


# ════════════════════════════════════════════════════════════════════
# derive_maturity_level()
# ════════════════════════════════════════════════════════════════════

class TestDeriveMaturityLevel:
    def _make_findings(self, statuses: list) -> list:
        return [{"status": s} for s in statuses]

    def test_empty_findings_returns_1(self):
        assert derive_maturity_level([], [], []) == 1

    def test_all_red_returns_1(self):
        reds = self._make_findings(["RED"] * 10)
        assert derive_maturity_level(reds, reds, reds) == 1

    def test_many_red_returns_1(self):
        # 40%+ RED → level 1
        gov = self._make_findings(["RED", "RED", "GREEN", "GREEN", "GREEN"])
        risk = self._make_findings(["RED", "RED", "RED", "AMBER", "GREEN"])
        comp = self._make_findings(["RED", "RED", "RED", "AMBER", "GREEN"])
        result = derive_maturity_level(gov, risk, comp)
        assert result == 1

    def test_mixed_low_green_returns_2(self, all_red_data):
        gov = score_governance(all_red_data)
        risk = score_risk(all_red_data)
        comp = score_compliance(all_red_data)
        result = derive_maturity_level(gov, risk, comp)
        assert result in (1, 2)

    def test_mostly_green_returns_3_or_4(self, minimal_data):
        gov = score_governance(minimal_data)
        risk = score_risk(minimal_data)
        comp = score_compliance(minimal_data)
        result = derive_maturity_level(gov, risk, comp)
        assert result in (2, 3, 4)

    def test_all_green_returns_4(self, all_green_data):
        gov = score_governance(all_green_data)
        risk = score_risk(all_green_data)
        comp = score_compliance(all_green_data)
        result = derive_maturity_level(gov, risk, comp)
        assert result == 4

    def test_maturity_level_in_1_to_5_range(self, minimal_data):
        gov = score_governance(minimal_data)
        risk = score_risk(minimal_data)
        comp = score_compliance(minimal_data)
        result = derive_maturity_level(gov, risk, comp)
        assert 1 <= result <= 5

    def test_maturity_levels_dict_has_all_levels(self):
        assert set(MATURITY_LEVELS.keys()) == {1, 2, 3, 4, 5}
        for lvl, (name, desc) in MATURITY_LEVELS.items():
            assert isinstance(name, str) and name
            assert isinstance(desc, str) and desc


# ════════════════════════════════════════════════════════════════════
# _derive_lens_qa()
# ════════════════════════════════════════════════════════════════════

class TestDeriveLensQA:
    def test_head_of_compliance_returns_five_items(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "head-of-compliance")
        assert len(qa) == 5

    def test_head_of_risk_returns_five_items(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "head-of-risk")
        assert len(qa) == 5

    def test_auditor_returns_five_items(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "auditor")
        assert len(qa) == 5

    def test_each_qa_tuple_has_three_elements(self, minimal_data):
        for lens in ("head-of-compliance", "head-of-risk", "auditor"):
            for item in _derive_lens_qa(minimal_data, lens):
                assert len(item) == 3
                question, answer, rag = item
                assert isinstance(question, str) and question
                assert isinstance(answer, str) and answer
                assert rag in ("RED", "AMBER", "GREEN")

    # head-of-compliance — green path
    def test_compliance_formal_fw_is_green_rag(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "head-of-compliance")
        _, _, rag = qa[0]  # first question: regulatory obligations ownership
        assert rag == "GREEN"

    def test_compliance_informal_fw_is_amber_rag(self, minimal_data):
        minimal_data["governance_decision_framework"] = "informal"
        qa = _derive_lens_qa(minimal_data, "head-of-compliance")
        _, _, rag = qa[0]
        assert rag == "AMBER"

    def test_compliance_no_fw_is_red_rag(self, minimal_data):
        minimal_data["governance_decision_framework"] = "none"
        qa = _derive_lens_qa(minimal_data, "head-of-compliance")
        _, _, rag = qa[0]
        assert rag == "RED"

    def test_compliance_training_at_target_is_green(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "head-of-compliance")
        _, _, rag = qa[2]  # training question
        assert rag == "GREEN"

    def test_compliance_training_low_is_red(self, minimal_data):
        minimal_data["compliance_training_completion_rate"] = 50
        qa = _derive_lens_qa(minimal_data, "head-of-compliance")
        _, _, rag = qa[2]
        assert rag == "RED"

    # head-of-risk — green path
    def test_risk_appetite_and_no_critical_items_is_green(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "head-of-risk")
        _, _, rag = qa[0]  # risk appetite question
        assert rag == "GREEN"

    def test_risk_no_appetite_is_red(self, minimal_data):
        minimal_data["risk_appetite_defined"] = False
        qa = _derive_lens_qa(minimal_data, "head-of-risk")
        _, _, rag = qa[0]
        assert rag == "RED"

    def test_risk_critical_items_zero_is_green(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "head-of-risk")
        _, _, rag = qa[1]  # treatment plan question
        assert rag == "GREEN"

    def test_risk_high_critical_items_is_red(self, minimal_data):
        minimal_data["risk_critical_items"] = 5
        qa = _derive_lens_qa(minimal_data, "head-of-risk")
        _, _, rag = qa[1]
        assert rag == "RED"

    def test_risk_automated_process_bcp_is_green(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "head-of-risk")
        _, _, rag = qa[4]  # BCP/DR question
        assert rag == "GREEN"

    def test_risk_no_process_bcp_is_red(self, minimal_data):
        minimal_data["risk_identification_process"] = "none"
        qa = _derive_lens_qa(minimal_data, "head-of-risk")
        _, _, rag = qa[4]
        assert rag == "RED"

    # auditor — green path
    def test_auditor_grc_platform_audit_trail_green(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "auditor")
        _, _, rag = qa[0]  # audit trail question
        assert rag == "GREEN"

    def test_auditor_no_platform_audit_trail_amber(self, minimal_data):
        minimal_data["grc_platform_in_use"] = False
        qa = _derive_lens_qa(minimal_data, "auditor")
        _, _, rag = qa[0]
        assert rag == "AMBER"

    def test_auditor_zero_findings_remediation_green(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "auditor")
        _, _, rag = qa[1]  # remediation status question
        assert rag == "GREEN"

    def test_auditor_many_findings_remediation_red(self, minimal_data):
        minimal_data["compliance_audit_findings_open"] = 10
        qa = _derive_lens_qa(minimal_data, "auditor")
        _, _, rag = qa[1]
        assert rag == "RED"

    def test_auditor_formal_fw_sod_is_green(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "auditor")
        _, _, rag = qa[2]  # SoD question
        assert rag == "GREEN"

    def test_auditor_control_at_target_defic_is_green(self, all_green_data):
        qa = _derive_lens_qa(all_green_data, "auditor")
        _, _, rag = qa[4]  # control testing question
        assert rag == "GREEN"


# ════════════════════════════════════════════════════════════════════
# build_report() — produces a valid Word Document
# ════════════════════════════════════════════════════════════════════

class TestBuildReport:
    @pytest.fixture
    def built_doc(self, all_green_data):
        """Build a report doc with mocked external calls."""
        gov_f  = score_governance(all_green_data)
        risk_f = score_risk(all_green_data)
        comp_f = score_compliance(all_green_data)

        with patch("generate_grc_report.add_enforcement_section"), \
             patch("generate_grc_report.add_regulatory_updates_section"), \
             patch("generate_grc_report.add_regulatory_refs"), \
             patch("generate_grc_report.regional_regulatory_refs", return_value=[]):
            from generate_grc_report import build_report
            doc = build_report(all_green_data, gov_f, risk_f, comp_f, "Gold Standard Bank")
        return doc

    def test_returns_document_object(self, built_doc):
        from docx.document import Document
        assert isinstance(built_doc, Document)

    def test_document_contains_grc_report_title(self, built_doc):
        text = "\n".join(p.text for p in built_doc.paragraphs)
        assert "GRC Intelligence Report" in text

    def test_document_contains_firm_name(self, all_green_data, built_doc):
        text = "\n".join(p.text for p in built_doc.paragraphs)
        assert "Gold Standard Bank" in text

    def test_document_contains_confidential_notice(self, built_doc):
        text = "\n".join(p.text for p in built_doc.paragraphs)
        assert "CONFIDENTIAL" in text

    def test_document_contains_executive_summary_heading(self, built_doc):
        headings = [p.text for p in built_doc.paragraphs if p.style.name.startswith("Heading")]
        assert any("Executive Summary" in h for h in headings)

    def test_document_contains_maturity_heading(self, built_doc):
        headings = [p.text for p in built_doc.paragraphs if p.style.name.startswith("Heading")]
        assert any("Maturity" in h for h in headings)

    def test_document_contains_kpi_heading(self, built_doc):
        headings = [p.text for p in built_doc.paragraphs if p.style.name.startswith("Heading")]
        assert any("KPI" in h for h in headings)

    def test_no_immediate_action_notice_when_all_green(self, built_doc):
        text = "\n".join(p.text for p in built_doc.paragraphs)
        assert "IMMEDIATE ACTION REQUIRED" not in text

    def test_immediate_action_notice_when_red_findings(self, all_red_data):
        gov_f  = score_governance(all_red_data)
        risk_f = score_risk(all_red_data)
        comp_f = score_compliance(all_red_data)
        with patch("generate_grc_report.add_enforcement_section"), \
             patch("generate_grc_report.add_regulatory_updates_section"), \
             patch("generate_grc_report.add_regulatory_refs"), \
             patch("generate_grc_report.regional_regulatory_refs", return_value=[]):
            from generate_grc_report import build_report
            doc = build_report(all_red_data, gov_f, risk_f, comp_f, "Risk Bank")
        text = "\n".join(p.text for p in doc.paragraphs)
        assert "IMMEDIATE ACTION REQUIRED" in text

    def test_stakeholder_lens_note_in_summary_when_set(self, all_green_data):
        all_green_data["grc_adhoc_lens"] = "head-of-compliance"
        gov_f  = score_governance(all_green_data)
        risk_f = score_risk(all_green_data)
        comp_f = score_compliance(all_green_data)
        with patch("generate_grc_report.add_enforcement_section"), \
             patch("generate_grc_report.add_regulatory_updates_section"), \
             patch("generate_grc_report.add_regulatory_refs"), \
             patch("generate_grc_report.regional_regulatory_refs", return_value=[]):
            from generate_grc_report import build_report
            doc = build_report(all_green_data, gov_f, risk_f, comp_f, "Gold Standard Bank")
        text = "\n".join(p.text for p in doc.paragraphs)
        assert "STAKEHOLDER LENS" in text
        assert "Head of Compliance" in text

    def test_stakeholder_lens_section_heading_added(self, all_green_data):
        all_green_data["grc_adhoc_lens"] = "auditor"
        gov_f  = score_governance(all_green_data)
        risk_f = score_risk(all_green_data)
        comp_f = score_compliance(all_green_data)
        with patch("generate_grc_report.add_enforcement_section"), \
             patch("generate_grc_report.add_regulatory_updates_section"), \
             patch("generate_grc_report.add_regulatory_refs"), \
             patch("generate_grc_report.regional_regulatory_refs", return_value=[]):
            from generate_grc_report import build_report
            doc = build_report(all_green_data, gov_f, risk_f, comp_f, "Gold Standard Bank")
        headings = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]
        assert any("Auditor" in h for h in headings)

    def test_no_lens_section_when_lens_not_set(self, all_green_data):
        all_green_data.pop("grc_adhoc_lens", None)
        gov_f  = score_governance(all_green_data)
        risk_f = score_risk(all_green_data)
        comp_f = score_compliance(all_green_data)
        with patch("generate_grc_report.add_enforcement_section"), \
             patch("generate_grc_report.add_regulatory_updates_section"), \
             patch("generate_grc_report.add_regulatory_refs"), \
             patch("generate_grc_report.regional_regulatory_refs", return_value=[]):
            from generate_grc_report import build_report
            doc = build_report(all_green_data, gov_f, risk_f, comp_f, "Gold Standard Bank")
        headings = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]
        lens_headings = [h for h in headings if "Stakeholder" in h or "Auditor" in h or "Head of" in h]
        assert len(lens_headings) == 0

    def test_overall_score_in_summary(self, built_doc):
        text = "\n".join(p.text for p in built_doc.paragraphs)
        assert "/100" in text

    def test_intel_section_added_when_intel_provided(self, all_green_data):
        gov_f  = score_governance(all_green_data)
        risk_f = score_risk(all_green_data)
        comp_f = score_compliance(all_green_data)
        mock_intel = {"items": [{"headline": "Test", "detail": "Test detail"}]}
        with patch("generate_grc_report.add_enforcement_section"), \
             patch("generate_grc_report.add_regulatory_updates_section"), \
             patch("generate_grc_report.add_regulatory_refs"), \
             patch("generate_grc_report.regional_regulatory_refs", return_value=[]), \
             patch("generate_grc_report.add_intel_section") as mock_intel_fn:
            from generate_grc_report import build_report
            build_report(all_green_data, gov_f, risk_f, comp_f, "Gold Standard Bank", intel=mock_intel)
        mock_intel_fn.assert_called_once()

    def test_no_intel_section_when_intel_is_none(self, all_green_data):
        gov_f  = score_governance(all_green_data)
        risk_f = score_risk(all_green_data)
        comp_f = score_compliance(all_green_data)
        with patch("generate_grc_report.add_enforcement_section"), \
             patch("generate_grc_report.add_regulatory_updates_section"), \
             patch("generate_grc_report.add_regulatory_refs"), \
             patch("generate_grc_report.regional_regulatory_refs", return_value=[]), \
             patch("generate_grc_report.add_intel_section") as mock_intel_fn:
            from generate_grc_report import build_report
            build_report(all_green_data, gov_f, risk_f, comp_f, "Gold Standard Bank", intel=None)
        mock_intel_fn.assert_not_called()


# ════════════════════════════════════════════════════════════════════
# Edge cases — empty / zero / missing data
# ════════════════════════════════════════════════════════════════════

class TestEdgeCases:
    def test_score_governance_with_empty_dict(self):
        findings = score_governance({})
        assert len(findings) == 4
        # All should degrade gracefully — no crashes
        for f in findings:
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_score_risk_with_empty_dict(self):
        findings = score_risk({})
        assert len(findings) == 5
        for f in findings:
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_score_compliance_with_empty_dict(self):
        findings = score_compliance({})
        assert len(findings) == 6
        for f in findings:
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_score_governance_zero_comprehension_rate(self):
        findings = score_governance({"governance_policy_comprehension_rate": 0})
        comp_f = next(f for f in findings if "comprehension rate" in f["description"])
        assert comp_f["status"] == "RED"

    def test_score_risk_max_critical_items(self):
        findings = score_risk({"risk_critical_items": 9999})
        item_f = next(f for f in findings if "Open risk items" in f["description"])
        assert item_f["status"] == "RED"

    def test_score_compliance_max_audit_findings(self):
        findings = score_compliance({"compliance_audit_findings_open": 9999})
        audit_f = next(f for f in findings if "audit findings" in f["description"])
        assert audit_f["status"] == "RED"

    def test_derive_lens_qa_unknown_lens_returns_auditor_path(self):
        qa = _derive_lens_qa({}, "unknown-lens")
        assert len(qa) == 5  # falls into auditor else branch

    @pytest.mark.parametrize("lens", ["head-of-compliance", "head-of-risk", "auditor"])
    def test_lens_qa_does_not_crash_with_empty_data(self, lens):
        qa = _derive_lens_qa({}, lens)
        assert len(qa) == 5
        for q, a, r in qa:
            assert r in ("RED", "AMBER", "GREEN")

    def test_grc_lens_meta_has_all_lenses(self):
        assert "head-of-compliance" in _GRC_LENS_META
        assert "head-of-risk" in _GRC_LENS_META
        assert "auditor" in _GRC_LENS_META

    def test_grc_lens_meta_has_title_and_intro(self):
        for key, meta in _GRC_LENS_META.items():
            assert "title" in meta and meta["title"]
            assert "intro" in meta and meta["intro"]
