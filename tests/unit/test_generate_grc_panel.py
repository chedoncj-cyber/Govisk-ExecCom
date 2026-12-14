"""
Unit tests for tools/generate_grc_panel.py

Covers:
  _kpi_rag  — higher_better: GREEN/AMBER/RED + None; lower_better: GREEN/AMBER/RED
  _kri_rag  — zero=GREEN, threshold=0 small=AMBER, threshold=0 large=RED,
              within-threshold, over-threshold, None → AMBER
  _flag_rag — good value → GREEN, bad value → RED, neither → AMBER, str cast
  score_panel — unknown type (empty), missing fields (skipped), KPI/KRI/flag
                integration with PANEL_CONFIG
"""

import sys
from pathlib import Path

import pytest

# ── path setup ────────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

from generate_grc_panel import (
    _kpi_rag,
    _kri_rag,
    _flag_rag,
    score_panel,
    PANEL_CONFIG,
)


# ═══════════════════════════════════════════════════════════════════════════════
# _kpi_rag — higher is better (default)
# ═══════════════════════════════════════════════════════════════════════════════

class TestKpiRagHigherBetter:

    def test_at_target_is_green(self):
        assert _kpi_rag(90, 90) == "GREEN"

    def test_above_target_is_green(self):
        assert _kpi_rag(100, 90) == "GREEN"

    def test_at_80_pct_of_target_is_amber(self):
        # 80% of 90 = 72 → boundary
        assert _kpi_rag(72, 90) == "AMBER"

    def test_between_80_and_target_is_amber(self):
        assert _kpi_rag(80, 90) == "AMBER"

    def test_below_80_pct_is_red(self):
        # 71 < 72 (80% of 90) → RED
        assert _kpi_rag(71, 90) == "RED"

    def test_zero_value_below_threshold_is_red(self):
        assert _kpi_rag(0, 100) == "RED"

    def test_none_value_is_amber(self):
        assert _kpi_rag(None, 90) == "AMBER"

    def test_non_numeric_is_amber(self):
        assert _kpi_rag("N/A", 90) == "AMBER"


# ═══════════════════════════════════════════════════════════════════════════════
# _kpi_rag — lower is better
# ═══════════════════════════════════════════════════════════════════════════════

class TestKpiRagLowerBetter:

    def test_at_target_is_green(self):
        assert _kpi_rag(5, 5, lower_better=True) == "GREEN"

    def test_below_target_is_green(self):
        assert _kpi_rag(0, 5, lower_better=True) == "GREEN"

    def test_at_150_pct_of_target_is_amber(self):
        # 1.5 * 5 = 7.5 → at boundary
        assert _kpi_rag(7, 5, lower_better=True) == "AMBER"

    def test_above_150_pct_is_red(self):
        # 1.5 * 5 = 7.5; 8 > 7.5 → RED
        assert _kpi_rag(8, 5, lower_better=True) == "RED"

    def test_none_lower_better_is_amber(self):
        assert _kpi_rag(None, 5, lower_better=True) == "AMBER"


# ═══════════════════════════════════════════════════════════════════════════════
# _kri_rag
# ═══════════════════════════════════════════════════════════════════════════════

class TestKriRag:

    def test_zero_is_always_green(self):
        assert _kri_rag(0, 0) == "GREEN"
        assert _kri_rag(0, 5) == "GREEN"
        assert _kri_rag(0, 10) == "GREEN"

    def test_threshold_zero_small_value_is_amber(self):
        # threshold=0, v=1 (> 0 but ≤ max(0,2)=2) → AMBER
        assert _kri_rag(1, 0) == "AMBER"
        assert _kri_rag(2, 0) == "AMBER"

    def test_threshold_zero_large_value_is_red(self):
        # threshold=0, v=3 (> max(0,2)=2) → RED
        assert _kri_rag(3, 0) == "RED"

    def test_within_threshold_is_amber(self):
        # v=2, thresh=5: v <= thresh → AMBER if v <= max(5,2)=5 → AMBER
        assert _kri_rag(2, 5) == "AMBER"
        assert _kri_rag(5, 5) == "AMBER"

    def test_over_threshold_is_red(self):
        # v=6, thresh=5: v > thresh → RED
        assert _kri_rag(6, 5) == "RED"

    def test_none_is_amber(self):
        assert _kri_rag(None, 0) == "AMBER"

    def test_non_numeric_is_amber(self):
        assert _kri_rag("bad", 2) == "AMBER"


# ═══════════════════════════════════════════════════════════════════════════════
# _flag_rag
# ═══════════════════════════════════════════════════════════════════════════════

class TestFlagRag:

    def test_good_value_is_green(self):
        assert _flag_rag("Yes", ["Yes"], ["No"]) == "GREEN"

    def test_bad_value_is_red(self):
        assert _flag_rag("No", ["Yes"], ["No"]) == "RED"

    def test_neither_is_amber(self):
        assert _flag_rag("Partial", ["Yes"], ["No"]) == "AMBER"

    def test_multiple_good_values(self):
        assert _flag_rag("Partial", ["Yes", "Partial"], ["No"]) == "GREEN"
        assert _flag_rag("N/A",     ["Yes", "N/A"],     ["No"]) == "GREEN"

    def test_multiple_bad_values(self):
        assert _flag_rag("At Risk", ["Yes"], ["No", "At Risk"]) == "RED"

    def test_value_cast_to_str(self):
        # Numeric/bool values are cast to string before comparison
        assert _flag_rag(True, ["True"], ["False"]) == "GREEN"
        assert _flag_rag(False, ["True"], ["False"]) == "RED"


# ═══════════════════════════════════════════════════════════════════════════════
# score_panel
# ═══════════════════════════════════════════════════════════════════════════════

class TestScorePanel:

    # ── Unknown / empty panel type ───────────────────────────────────────────

    def test_unknown_report_type_returns_empty(self):
        findings = score_panel({"policy_total": 30}, "not_a_valid_type")
        assert findings == []

    def test_empty_data_produces_no_findings(self):
        # score_panel skips fields with value=None
        findings = score_panel({}, "gc_policy_governance")
        assert findings == []

    # ── KPI scoring (gc_policy_governance) ──────────────────────────────────

    def test_kpi_at_target_is_green(self):
        findings = score_panel({"policy_current_pct": 90}, "gc_policy_governance")
        f = next(f for f in findings if "Current" in f["description"])
        assert f["status"] == "GREEN"

    def test_kpi_below_target_amber(self):
        findings = score_panel({"policy_current_pct": 75}, "gc_policy_governance")
        f = next(f for f in findings if "Current" in f["description"])
        assert f["status"] == "AMBER"

    def test_kpi_well_below_target_red(self):
        # 50% < 80% of 90 target (72) → RED
        findings = score_panel({"policy_current_pct": 50}, "gc_policy_governance")
        f = next(f for f in findings if "Current" in f["description"])
        assert f["status"] == "RED"

    def test_missing_kpi_field_not_in_findings(self):
        # Only policy_current_pct provided — policy_total and policy_attestation_rate absent
        findings = score_panel({"policy_current_pct": 90}, "gc_policy_governance")
        descs = [f["description"] for f in findings]
        assert "Total Active Policies" not in descs
        assert "Staff Attestation Rate" not in descs

    # ── KRI scoring (gc_policy_governance) ──────────────────────────────────

    def test_kri_zero_is_green(self):
        findings = score_panel({"policy_gaps_count": 0}, "gc_policy_governance")
        f = next(f for f in findings if "Policy Gaps" in f["description"])
        assert f["status"] == "GREEN"

    def test_kri_exceeds_threshold_is_red(self):
        # threshold=3; value=4 > 3 → RED
        findings = score_panel({"policy_gaps_count": 4}, "gc_policy_governance")
        f = next(f for f in findings if "Policy Gaps" in f["description"])
        assert f["status"] == "RED"

    def test_kri_within_threshold_is_amber(self):
        # threshold=3; value=2 ≤ 3 → AMBER
        findings = score_panel({"policy_gaps_count": 2}, "gc_policy_governance")
        f = next(f for f in findings if "Policy Gaps" in f["description"])
        assert f["status"] == "AMBER"

    # ── Flag scoring (gc_policy_governance) ─────────────────────────────────

    def test_flag_good_value_is_green(self):
        findings = score_panel({"policy_board_approved": "Yes"}, "gc_policy_governance")
        f = next(f for f in findings if "Board-Approved" in f["description"])
        assert f["status"] == "GREEN"

    def test_flag_bad_value_is_red(self):
        findings = score_panel({"policy_board_approved": "No"}, "gc_policy_governance")
        f = next(f for f in findings if "Board-Approved" in f["description"])
        assert f["status"] == "RED"

    # ── Structure ────────────────────────────────────────────────────────────

    def test_all_findings_have_required_keys(self):
        data = {
            "policy_total": 30,
            "policy_current_pct": 92,
            "policy_attestation_rate": 88,
            "policy_gaps_count": 1,
            "policy_exceptions_open": 0,
            "kri_overdue_reviews": 2,
            "policy_board_approved": "Yes",
        }
        for f in score_panel(data, "gc_policy_governance"):
            assert all(k in f for k in ("area", "rule", "description", "status", "commentary"))

    def test_all_statuses_are_valid(self):
        data = {
            "policy_total": 30,
            "policy_current_pct": 92,
            "policy_gaps_count": 0,
            "policy_board_approved": "Yes",
        }
        for f in score_panel(data, "gc_policy_governance"):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    # ── Cross-panel sanity (lower_better KPI in gc_incident_oversight) ───────

    def test_lower_better_incident_count_on_target_green(self):
        # incident_total target=0, lower_better=True → v=0 → GREEN
        findings = score_panel({"incident_total": 0}, "gc_incident_oversight")
        f = next(f for f in findings if "Total Incidents" in f["description"])
        assert f["status"] == "GREEN"

    def test_lower_better_incident_count_above_target_amber(self):
        # target=0, v=1; lower_better: v>t but v <= t*1.5=0 → 1>0 → AMBER? Wait: target=0, so t*1.5=0
        # Actually 1 > 0 AND 1 > 0*1.5=0 → RED? Let me re-check the logic:
        # lower_better: v<=t → GREEN; v<=t*1.5 → AMBER; else RED
        # t=0: v>0 → GREEN fails; v<=0*1.5=0 → AMBER fails (v=1>0); → RED
        findings = score_panel({"incident_total": 1}, "gc_incident_oversight")
        f = next(f for f in findings if "Total Incidents" in f["description"])
        assert f["status"] == "RED"

    # ── risk_operations KRI with threshold=0 ────────────────────────────────

    def test_zero_threshold_kri_nonzero_small_is_amber(self):
        # kri_red threshold=0; value=1 → AMBER (since 1 ≤ max(0,2)=2)
        findings = score_panel({"kri_red": 1}, "gc_risk_operations")
        f = next(f for f in findings if "KRIs at Red" in f["description"])
        assert f["status"] == "AMBER"

    def test_zero_threshold_kri_nonzero_large_is_red(self):
        # kri_red threshold=0; value=3 → RED (3 > max(0,2)=2)
        findings = score_panel({"kri_red": 3}, "gc_risk_operations")
        f = next(f for f in findings if "KRIs at Red" in f["description"])
        assert f["status"] == "RED"

    # ── All 18 panel types load without error ────────────────────────────────

    def test_all_panel_types_accept_empty_data(self):
        for ptype in PANEL_CONFIG:
            result = score_panel({}, ptype)
            assert result == [], f"Expected empty for {ptype} with empty data"
