"""
Unit tests for tools/generate_cass_breach_log.py

Covers:
  normalise_data() — form → breaches list normalisation
  score_checks() — all branches:
    Breach register maintained / absent
    No breaches (early return GREEN)
    Per-breach FCA notification (required+notified / required+missed / not-required)
    Remediation: complete / in-progress ≤30d / in-progress >30d / outstanding
    Root cause analysis performed / absent
    Repeat breach detection (same type >1 time)
  Regional routing bypass (region not in _BL_SLUGS → standard UK path)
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

_PATCH_REGIONAL = "generate_cass_breach_log.score_regional_client_money"
_PATCH_BREACH_REGIONAL = "generate_cass_breach_log.score_regional_breach_log"

from generate_cass_breach_log import score_checks, normalise_data


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _run(data: dict) -> list:
    with patch(_PATCH_REGIONAL, return_value=[]):
        return score_checks(data)


def _breach(
    breach_type: str = "reconciliation-gap",
    rule: str = "CASS 7.13.4R",
    date_str: str = None,
    fca_notified: bool = True,
    notification_required: bool = True,
    notification_date: str = "2026-12-01",
    remediation_status: str = "complete",
    root_cause_analysis: str = "Process failure",
) -> dict:
    return {
        "date": date_str or (date.today() - timedelta(days=5)).strftime("%Y-%m-%d"),
        "type": breach_type,
        "rule_breached": rule,
        "fca_notified": fca_notified,
        "notification_required": notification_required,
        "notification_date": notification_date,
        "remediation_status": remediation_status,
        "root_cause_analysis": root_cause_analysis,
    }


def _clean_with_breach(**kwargs) -> dict:
    return {
        "firm_name": "Test Bank",
        "breach_register_maintained": True,
        "breaches": [_breach(**kwargs)],
    }


# ════════════════════════════════════════════════════════════════════
# normalise_data()
# ════════════════════════════════════════════════════════════════════

class TestNormaliseData:
    def test_data_already_has_breaches_key_unchanged(self):
        data = {"breaches": [{"date": "2026-01-01"}], "extra": "val"}
        result = normalise_data(data)
        assert result is data

    def test_flat_form_data_wrapped_into_breach(self):
        data = {
            "breach_date": "2026-11-01",
            "rule_breached": "CASS 7.13.4R",
            "breach_type": "reconciliation-gap",
            "fca_notified": "true",
            "notification_required": "true",
            "notification_date": "2026-11-02",
            "remediation_status": "Closed",
            "root_cause_analysis": "System error",
        }
        result = normalise_data(data)
        assert "breaches" in result
        assert len(result["breaches"]) == 1
        b = result["breaches"][0]
        assert b["rule_breached"] == "CASS 7.13.4R"
        assert b["remediation_status"] == "complete"

    def test_remediation_status_mapping(self):
        for form_val, expected in [("Closed", "complete"), ("Monitoring", "in-progress"), ("Open", "open")]:
            data = {"breach_date": "2026-01-01", "rule_breached": "CASS", "remediation_status": form_val}
            result = normalise_data(data)
            assert result["breaches"][0]["remediation_status"] == expected

    def test_no_breach_data_returns_empty_breaches(self):
        data = {"firm_name": "Test Bank"}
        result = normalise_data(data)
        assert "breaches" not in result


# ════════════════════════════════════════════════════════════════════
# Breach register
# ════════════════════════════════════════════════════════════════════

class TestBreachRegister:
    def test_register_maintained_is_green(self):
        d = {"breach_register_maintained": True, "breaches": []}
        findings = _run(d)
        reg_f = next(f for f in findings if "breach register" in f["description"].lower())
        assert reg_f["status"] == "GREEN"

    def test_register_absent_is_red(self):
        d = {"breach_register_maintained": False, "breaches": []}
        findings = _run(d)
        reg_f = next(f for f in findings if "breach register" in f["description"].lower())
        assert reg_f["status"] == "RED"

    def test_register_string_true_is_green(self):
        d = {"breach_register_maintained": "yes", "breaches": []}
        findings = _run(d)
        reg_f = next(f for f in findings if "breach register" in f["description"].lower())
        assert reg_f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# No breaches early return
# ════════════════════════════════════════════════════════════════════

class TestNoBreaches:
    def test_empty_breaches_returns_green(self):
        d = {"breach_register_maintained": True, "breaches": []}
        findings = _run(d)
        history_f = next(f for f in findings if "CASS breaches" in f["description"])
        assert history_f["status"] == "GREEN"

    def test_missing_breaches_key_returns_green(self):
        d = {"breach_register_maintained": True}
        findings = _run(d)
        history_f = next(f for f in findings if "CASS breaches" in f["description"])
        assert history_f["status"] == "GREEN"

    def test_no_per_breach_findings_when_no_breaches(self):
        d = {"breach_register_maintained": True, "breaches": []}
        findings = _run(d)
        per_breach = [f for f in findings if "Breach 1" in f["area"]]
        assert len(per_breach) == 0


# ════════════════════════════════════════════════════════════════════
# FCA notification per-breach
# ════════════════════════════════════════════════════════════════════

class TestFCANotificationPerBreach:
    def test_notified_when_required_is_green(self):
        d = _clean_with_breach(fca_notified=True, notification_required=True)
        findings = _run(d)
        notif_f = next(f for f in findings if "FCA notified:" in f["description"])
        assert notif_f["status"] == "GREEN"

    def test_not_notified_when_required_is_red(self):
        d = _clean_with_breach(fca_notified=False, notification_required=True)
        findings = _run(d)
        missed_f = next(f for f in findings if "FCA notification MISSED" in f["description"])
        assert missed_f["status"] == "RED"

    def test_notification_not_required_no_notification_finding(self):
        d = _clean_with_breach(fca_notified=False, notification_required=False)
        findings = _run(d)
        notif_findings = [f for f in findings if "FCA" in f["description"]]
        assert len(notif_findings) == 0

    def test_notification_date_in_commentary(self):
        d = _clean_with_breach(fca_notified=True, notification_required=True,
                                notification_date="2026-11-25")
        findings = _run(d)
        notif_f = next(f for f in findings if "FCA notified:" in f["description"])
        assert "2026-11-25" in notif_f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Remediation status
# ════════════════════════════════════════════════════════════════════

class TestRemediation:
    def test_complete_is_green(self):
        d = _clean_with_breach(remediation_status="complete")
        findings = _run(d)
        rem_f = next(f for f in findings if "Remediation:" in f["description"])
        assert rem_f["status"] == "GREEN"

    def test_in_progress_within_30_days_is_amber(self):
        d = _clean_with_breach(
            remediation_status="in-progress",
            date_str=(date.today() - timedelta(days=10)).strftime("%Y-%m-%d"),
        )
        findings = _run(d)
        rem_f = next(f for f in findings if "Remediation:" in f["description"])
        assert rem_f["status"] == "AMBER"

    def test_in_progress_over_30_days_is_red(self):
        d = _clean_with_breach(
            remediation_status="in-progress",
            date_str=(date.today() - timedelta(days=35)).strftime("%Y-%m-%d"),
        )
        findings = _run(d)
        rem_f = next(f for f in findings if "Remediation:" in f["description"])
        assert rem_f["status"] == "RED"

    def test_outstanding_is_red(self):
        d = _clean_with_breach(remediation_status="open")
        findings = _run(d)
        rem_f = next(f for f in findings if "Remediation:" in f["description"])
        assert rem_f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Root cause analysis
# ════════════════════════════════════════════════════════════════════

class TestRootCauseAnalysis:
    def test_root_cause_present_is_green(self):
        d = _clean_with_breach(root_cause_analysis="System failure identified")
        findings = _run(d)
        rca_f = next(f for f in findings if "Root cause analysis" in f["description"])
        assert rca_f["status"] == "GREEN"

    def test_no_root_cause_is_amber(self):
        d = _clean_with_breach(root_cause_analysis="")
        findings = _run(d)
        rca_f = next(f for f in findings if "Root cause analysis" in f["description"])
        assert rca_f["status"] == "AMBER"

    def test_false_root_cause_is_amber(self):
        d = _clean_with_breach(root_cause_analysis=False)
        findings = _run(d)
        rca_f = next(f for f in findings if "Root cause analysis" in f["description"])
        assert rca_f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Repeat breaches
# ════════════════════════════════════════════════════════════════════

class TestRepeatBreaches:
    def test_no_repeats_is_green(self):
        d = {
            "breach_register_maintained": True,
            "breaches": [
                _breach(breach_type="reconciliation-gap"),
                _breach(breach_type="designation-failure"),
            ],
        }
        findings = _run(d)
        no_rep = next(f for f in findings if "No repeat breach types" in f["description"])
        assert no_rep["status"] == "GREEN"

    def test_repeat_breach_type_is_red(self):
        d = {
            "breach_register_maintained": True,
            "breaches": [
                _breach(breach_type="reconciliation-gap"),
                _breach(breach_type="reconciliation-gap"),
            ],
        }
        findings = _run(d)
        repeat_f = next(f for f in findings if "Repeat breach:" in f["description"])
        assert repeat_f["status"] == "RED"

    def test_repeat_breach_count_in_commentary(self):
        d = {
            "breach_register_maintained": True,
            "breaches": [
                _breach(breach_type="reconciliation-gap"),
                _breach(breach_type="reconciliation-gap"),
                _breach(breach_type="reconciliation-gap"),
            ],
        }
        findings = _run(d)
        repeat_f = next(f for f in findings if "Repeat breach:" in f["description"])
        assert "3" in repeat_f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Regional routing
# ════════════════════════════════════════════════════════════════════

class TestRegionalRouting:
    def test_north_america_region_routes_to_regional(self):
        d = {"region": "north-america", "breach_register_maintained": True, "breaches": []}
        sentinel = [{"area": "Regional", "rule": "FCA", "description": "test",
                     "status": "GREEN", "commentary": "mocked"}]
        with patch(_PATCH_BREACH_REGIONAL, return_value=sentinel) as mock_reg:
            findings = score_checks(d)
        mock_reg.assert_called_once()
        assert any(f["area"] == "Regional" for f in findings)

    def test_uk_region_uses_standard_path(self):
        d = {"region": "uk", "breach_register_maintained": True, "breaches": []}
        with patch(_PATCH_BREACH_REGIONAL) as mock_reg:
            with patch(_PATCH_REGIONAL, return_value=[]):
                findings = score_checks(d)
        mock_reg.assert_not_called()


# ════════════════════════════════════════════════════════════════════
# Overall structure
# ════════════════════════════════════════════════════════════════════

class TestOverallStructure:
    def test_all_findings_have_required_keys(self):
        for f in _run(_clean_with_breach()):
            assert all(k in f for k in ("area", "rule", "description", "status", "commentary"))

    def test_all_statuses_valid(self):
        for f in _run(_clean_with_breach()):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_empty_dict_does_not_crash(self):
        findings = _run({})
        assert isinstance(findings, list)
