"""
Unit tests for tools/generate_cass_oversight.py

Covers score_checks() — all branches:
  COOF individual (large firm=RED when missing, others=AMBER)
  COOF qualifications (large=RED, small/medium=AMBER when missing)
  COOF independence — dual-role compliance officer
  Annual COOF report to board (>365d RED; fresh GREEN; missing RED if large else AMBER)
  Board minutes confirming COOF report
  Last COOF review of CASS arrangements (≤365d GREEN, >365d AMBER, missing AMBER)
  Outstanding COOF recommendations (list/truthy=RED, empty=GREEN)
"""

import sys
from pathlib import Path
from datetime import date, timedelta
from unittest.mock import patch

import pytest

# ── path setup ───────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

_PATCH_REGIONAL = "generate_cass_oversight.score_regional_client_money"
_PATCH_OVERSIGHT_REGIONAL = "generate_cass_oversight.score_regional_oversight"

from generate_cass_oversight import score_checks


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _run(data: dict) -> list:
    with patch(_PATCH_REGIONAL, return_value=[]):
        return score_checks(data)


def _find_rule(findings: list, rule: str) -> dict:
    return next(f for f in findings if f["rule"] == rule)


def _find_desc(findings: list, fragment: str) -> dict:
    return next(f for f in findings if fragment.lower() in f["description"].lower())


def _clean(large: bool = True) -> dict:
    today = date.today()
    return {
        "firm_name": "Test Bank",
        "cass_category": "large" if large else "medium",
        "coof_individual_name": "Jane Smith",
        "coof_individual_qualified": True,
        "coof_also_compliance_officer": False,
        "last_coof_report_to_board_date": (today - timedelta(days=90)).strftime("%Y-%m-%d"),
        "board_minutes_confirm_coof_report": True,
        "last_coof_review_of_cass_date": (today - timedelta(days=180)).strftime("%Y-%m-%d"),
        "outstanding_coof_recommendations": None,
    }


# ════════════════════════════════════════════════════════════════════
# COOF named individual
# ════════════════════════════════════════════════════════════════════

class TestCOOFIndividual:
    def test_named_individual_is_green(self):
        f = _find_desc(_run(_clean()), "Named COOF individual appointed")
        assert f["status"] == "GREEN"

    def test_missing_large_firm_is_red(self):
        d = _clean(large=True); d["coof_individual_name"] = None
        f = _find_desc(_run(d), "Named COOF individual appointed")
        assert f["status"] == "RED"

    def test_missing_medium_firm_is_amber(self):
        d = _clean(large=False); d["coof_individual_name"] = None
        f = _find_desc(_run(d), "COOF oversight arrangements")
        assert f["status"] == "AMBER"

    def test_named_medium_firm_is_green(self):
        d = _clean(large=False)
        f = _find_desc(_run(d), "COOF oversight arrangements")
        assert f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# COOF qualifications
# ════════════════════════════════════════════════════════════════════

class TestCOOFQualifications:
    def test_qualified_is_green(self):
        f = _find_desc(_run(_clean()), "appropriate CASS skills")
        assert f["status"] == "GREEN"

    def test_unqualified_large_is_red(self):
        d = _clean(large=True); d["coof_individual_qualified"] = False
        f = _find_desc(_run(d), "appropriate CASS skills")
        assert f["status"] == "RED"

    def test_unqualified_medium_is_amber(self):
        d = _clean(large=False); d["coof_individual_qualified"] = False
        f = _find_desc(_run(d), "appropriate CASS skills")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# COOF independence
# ════════════════════════════════════════════════════════════════════

class TestCOOFIndependence:
    def test_independent_is_green(self):
        f = _find_desc(_run(_clean()), "not solely reliant on compliance")
        assert f["status"] == "GREEN"

    def test_dual_role_is_amber(self):
        d = _clean(); d["coof_also_compliance_officer"] = True
        f = _find_desc(_run(d), "not solely reliant on compliance")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Annual COOF report to board
# ════════════════════════════════════════════════════════════════════

class TestCOOFReport:
    def test_recent_report_is_green(self):
        f = _find_desc(_run(_clean()), "Annual COOF report to governing body")
        assert f["status"] == "GREEN"

    def test_overdue_report_is_red(self):
        d = _clean()
        d["last_coof_report_to_board_date"] = (date.today() - timedelta(days=400)).strftime("%Y-%m-%d")
        f = _find_desc(_run(d), "Annual COOF report to governing body")
        assert f["status"] == "RED"

    def test_missing_report_large_is_red(self):
        d = _clean(large=True); d["last_coof_report_to_board_date"] = None
        f = _find_desc(_run(d), "Annual COOF report to governing body")
        assert f["status"] == "RED"

    def test_missing_report_medium_is_amber(self):
        d = _clean(large=False); d["last_coof_report_to_board_date"] = None
        f = _find_desc(_run(d), "Annual COOF report to governing body")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Board minutes
# ════════════════════════════════════════════════════════════════════

class TestBoardMinutes:
    def test_minutes_confirmed_is_green(self):
        f = _find_desc(_run(_clean()), "Board/committee minutes confirm")
        assert f["status"] == "GREEN"

    def test_no_minutes_is_amber(self):
        d = _clean(); d["board_minutes_confirm_coof_report"] = False
        f = _find_desc(_run(d), "Board/committee minutes confirm")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# COOF review of CASS arrangements
# ════════════════════════════════════════════════════════════════════

class TestCOOFReviewCASS:
    def test_recent_review_is_green(self):
        f = _find_desc(_run(_clean()), "COOF review of CASS arrangements")
        assert f["status"] == "GREEN"

    def test_overdue_review_is_amber(self):
        d = _clean()
        d["last_coof_review_of_cass_date"] = (date.today() - timedelta(days=400)).strftime("%Y-%m-%d")
        f = _find_desc(_run(d), "COOF review of CASS arrangements")
        assert f["status"] == "AMBER"

    def test_missing_review_is_amber(self):
        d = _clean(); d.pop("last_coof_review_of_cass_date", None)
        f = _find_desc(_run(d), "COOF review of CASS arrangements")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Outstanding recommendations
# ════════════════════════════════════════════════════════════════════

class TestOutstandingRecommendations:
    def test_no_outstanding_is_green(self):
        f = _find_desc(_run(_clean()), "COOF outstanding recommendations")
        assert f["status"] == "GREEN"

    def test_list_outstanding_is_red(self):
        d = _clean(); d["outstanding_coof_recommendations"] = ["Rec 1", "Rec 2"]
        f = _find_desc(_run(d), "COOF outstanding recommendations")
        assert f["status"] == "RED"

    def test_count_in_commentary(self):
        d = _clean(); d["outstanding_coof_recommendations"] = ["A", "B", "C"]
        f = _find_desc(_run(d), "COOF outstanding recommendations")
        assert "3" in f["commentary"]

    def test_integer_outstanding_is_red(self):
        d = _clean(); d["outstanding_coof_recommendations"] = 4
        f = _find_desc(_run(d), "COOF outstanding recommendations")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Overall structure
# ════════════════════════════════════════════════════════════════════

class TestOverallStructure:
    def test_all_findings_have_required_keys(self):
        for f in _run(_clean()):
            assert all(k in f for k in ("area", "rule", "description", "status", "commentary"))

    def test_all_statuses_valid(self):
        for f in _run(_clean()):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_empty_dict_does_not_crash(self):
        findings = _run({})
        assert isinstance(findings, list)
        assert len(findings) >= 6
