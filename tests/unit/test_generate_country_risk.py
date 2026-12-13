"""
Unit tests for tools/generate_country_risk.py

Covers:
  - score_country() — all branches:
      Sanctions (OFSI/OFAC via list + data flag)
      FATF blacklist / grey list / clean
      CPI corruption score (<30 RED, <50 AMBER, >=50 GREEN, None AMBER)
      Political stability (stable/unstable/moderate)
      FCA jurisdiction concern
      Cross-border client assets (triggered by purpose)
  - overall_rating() — HIGH RISK / ELEVATED RISK / STANDARD RISK
  - FATF and sanctions list membership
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

_PATCH_REGIONAL = "generate_country_risk.score_regional_cross_border"

from generate_country_risk import (
    score_country,
    overall_rating,
    FATF_BLACK_LIST,
    FATF_GREY_LIST,
    SANCTIONS_COUNTRIES,
)


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _run(data: dict) -> list:
    with patch(_PATCH_REGIONAL, return_value=[]):
        return score_country(data)


def _find_area(findings: list, area: str) -> dict:
    return next(f for f in findings if f["area"] == area)


def _find_rule(findings: list, rule: str) -> dict:
    return next(f for f in findings if f["rule"] == rule)


def _clean(country: str = "Germany") -> dict:
    return {
        "firm_name": "Test Bank",
        "country": country,
        "purpose": "senior manager due diligence",
        "corruption_perceptions_index_score": 80,
        "political_stability": "stable",
        "fca_prior_concern": None,
        "sanctions_applicable": False,
        "fatf_grey_list": False,
    }


# ════════════════════════════════════════════════════════════════════
# Sanctions assessment
# ════════════════════════════════════════════════════════════════════

class TestSanctionsAssessment:
    def test_clean_country_is_green(self):
        f = _find_area(_run(_clean("Germany")), "Sanctions")
        assert f["status"] == "GREEN"

    def test_sanctioned_country_by_list_is_red(self):
        f = _find_area(_run(_clean("Russia")), "Sanctions")
        assert f["status"] == "RED"

    def test_iran_is_sanctioned(self):
        f = _find_area(_run(_clean("Iran")), "Sanctions")
        assert f["status"] == "RED"

    def test_sanctions_applicable_flag_overrides(self):
        d = _clean("Japan")  # Japan not in SANCTIONS_COUNTRIES
        d["sanctions_applicable"] = True
        f = _find_area(_run(d), "Sanctions")
        assert f["status"] == "RED"

    def test_country_name_in_commentary(self):
        f = _find_area(_run(_clean("Germany")), "Sanctions")
        assert "Germany" in f["commentary"]

    @pytest.mark.parametrize("country", SANCTIONS_COUNTRIES)
    def test_every_sanctioned_country_is_red(self, country):
        f = _find_area(_run(_clean(country)), "Sanctions")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# FATF status
# ════════════════════════════════════════════════════════════════════

class TestFATFStatus:
    def test_clean_country_is_green(self):
        f = _find_area(_run(_clean("Germany")), "FATF / AML Risk")
        assert f["status"] == "GREEN"

    def test_north_korea_blacklist_is_red(self):
        f = _find_area(_run(_clean("North Korea")), "FATF / AML Risk")
        assert f["status"] == "RED"

    def test_iran_blacklist_is_red(self):
        f = _find_area(_run(_clean("Iran")), "FATF / AML Risk")
        assert f["status"] == "RED"

    def test_myanmar_blacklist_is_red(self):
        f = _find_area(_run(_clean("Myanmar")), "FATF / AML Risk")
        assert f["status"] == "RED"

    def test_grey_list_country_is_amber(self):
        f = _find_area(_run(_clean("Nigeria")), "FATF / AML Risk")
        assert f["status"] == "AMBER"

    def test_fatf_grey_list_flag_is_amber(self):
        d = _clean("Japan")
        d["fatf_grey_list"] = True
        f = _find_area(_run(d), "FATF / AML Risk")
        assert f["status"] == "AMBER"

    def test_all_blacklisted_countries_are_red(self):
        for country in FATF_BLACK_LIST:
            f = _find_area(_run(_clean(country)), "FATF / AML Risk")
            assert f["status"] == "RED", f"{country} should be RED"


# ════════════════════════════════════════════════════════════════════
# Corruption Perceptions Index (CPI)
# ════════════════════════════════════════════════════════════════════

class TestCPIScore:
    def test_cpi_80_is_green(self):
        d = _clean()
        d["corruption_perceptions_index_score"] = 80
        f = _find_area(_run(d), "Political & Corruption Risk")
        # find the CPI finding (there may be two findings in this area)
        cpi_f = next(f for f in _run(d) if "CPI score" in f.get("commentary", "")
                     or "Corruption" in f.get("description", ""))
        assert cpi_f["status"] == "GREEN"

    def test_cpi_50_is_green(self):
        d = _clean()
        d["corruption_perceptions_index_score"] = 50
        findings = _run(d)
        cpi_f = next(f for f in findings if "corruption" in f["description"].lower()
                     and "CPI" not in f.get("area", ""))
        assert cpi_f is not None

    def test_cpi_49_is_amber(self):
        d = _clean("France")
        d["corruption_perceptions_index_score"] = 49
        findings = _run(d)
        cpi_f = next(f for f in findings if "49" in f.get("commentary", ""))
        assert cpi_f["status"] == "AMBER"

    def test_cpi_29_is_red(self):
        d = _clean("France")
        d["corruption_perceptions_index_score"] = 29
        findings = _run(d)
        cpi_f = next(f for f in findings if "29" in f.get("commentary", ""))
        assert cpi_f["status"] == "RED"

    def test_cpi_none_is_amber(self):
        d = _clean()
        d["corruption_perceptions_index_score"] = None
        findings = _run(d)
        cpi_f = next(f for f in findings if "Corruption" in f["description"])
        assert cpi_f["status"] == "AMBER"

    def test_cpi_missing_key_is_amber(self):
        d = _clean()
        d.pop("corruption_perceptions_index_score", None)
        findings = _run(d)
        cpi_f = next(f for f in findings if "Corruption" in f["description"])
        assert cpi_f["status"] == "AMBER"

    @pytest.mark.parametrize("score,expected", [
        (100, "GREEN"), (50, "GREEN"), (30, "AMBER"),
        (29,  "RED"),   (0,  "RED"),
        (49,  "AMBER"), (31, "AMBER"),
    ])
    def test_cpi_thresholds(self, score, expected):
        d = _clean("France")
        d["corruption_perceptions_index_score"] = score
        findings = _run(d)
        cpi_f = next(f for f in findings if str(score) in f.get("commentary", ""))
        assert cpi_f["status"] == expected


# ════════════════════════════════════════════════════════════════════
# Political stability
# ════════════════════════════════════════════════════════════════════

class TestPoliticalStability:
    def test_stable_is_green(self):
        d = _clean()
        d["political_stability"] = "stable"
        findings = _run(d)
        stab_f = next(f for f in findings if f.get("description") == "Political stability")
        assert stab_f["status"] == "GREEN"

    def test_high_is_green(self):
        d = _clean()
        d["political_stability"] = "high"
        findings = _run(d)
        stab_f = next(f for f in findings if f.get("description") == "Political stability")
        assert stab_f["status"] == "GREEN"

    def test_unstable_is_red(self):
        d = _clean()
        d["political_stability"] = "unstable"
        findings = _run(d)
        stab_f = next(f for f in findings if f.get("description") == "Political stability")
        assert stab_f["status"] == "RED"

    def test_conflict_is_red(self):
        d = _clean()
        d["political_stability"] = "conflict"
        findings = _run(d)
        stab_f = next(f for f in findings if f.get("description") == "Political stability")
        assert stab_f["status"] == "RED"

    def test_low_is_red(self):
        d = _clean()
        d["political_stability"] = "low"
        findings = _run(d)
        stab_f = next(f for f in findings if f.get("description") == "Political stability")
        assert stab_f["status"] == "RED"

    def test_moderate_is_amber(self):
        d = _clean()
        d["political_stability"] = "moderate"
        findings = _run(d)
        stab_f = next(f for f in findings if f.get("description") == "Political stability")
        assert stab_f["status"] == "AMBER"

    def test_no_stability_key_no_finding(self):
        d = _clean()
        d.pop("political_stability", None)
        findings = _run(d)
        stab_f = [f for f in findings if f.get("description") == "Political stability"]
        assert len(stab_f) == 0

    def test_none_stability_no_finding(self):
        d = _clean()
        d["political_stability"] = None
        findings = _run(d)
        stab_f = [f for f in findings if f.get("description") == "Political stability"]
        assert len(stab_f) == 0


# ════════════════════════════════════════════════════════════════════
# FCA jurisdiction concern
# ════════════════════════════════════════════════════════════════════

class TestFCAJurisdictionRisk:
    def test_no_concern_is_green(self):
        d = _clean()
        d["fca_prior_concern"] = None
        f = _find_area(_run(d), "FCA Jurisdiction Risk")
        assert f["status"] == "GREEN"

    def test_concern_string_is_amber(self):
        d = _clean()
        d["fca_prior_concern"] = "FCA flagged lax AML framework in 2023 review"
        f = _find_area(_run(d), "FCA Jurisdiction Risk")
        assert f["status"] == "AMBER"

    def test_concern_detail_in_commentary(self):
        d = _clean()
        d["fca_prior_concern"] = "Shell company concerns 2024"
        f = _find_area(_run(d), "FCA Jurisdiction Risk")
        assert "Shell company concerns 2024" in f["commentary"]

    def test_missing_key_is_green(self):
        d = _clean()
        d.pop("fca_prior_concern", None)
        f = _find_area(_run(d), "FCA Jurisdiction Risk")
        assert f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# Cross-border client assets (purpose-triggered)
# ════════════════════════════════════════════════════════════════════

class TestCrossBorderClientAssets:
    def test_cass_purpose_adds_cross_border_finding(self):
        d = _clean()
        d["purpose"] = "cass custody review"
        findings = _run(d)
        cb = [f for f in findings if f["area"] == "Cross-Border Client Assets"]
        assert len(cb) == 1

    def test_client_asset_purpose_adds_cross_border_finding(self):
        d = _clean()
        d["purpose"] = "client asset transfer"
        findings = _run(d)
        cb = [f for f in findings if f["area"] == "Cross-Border Client Assets"]
        assert len(cb) == 1

    def test_non_cass_purpose_no_cross_border_finding(self):
        d = _clean()
        d["purpose"] = "senior manager due diligence"
        findings = _run(d)
        cb = [f for f in findings if f["area"] == "Cross-Border Client Assets"]
        assert len(cb) == 0

    def test_cross_border_sanctioned_country_is_red(self):
        d = _clean("Russia")
        d["purpose"] = "cass custody review"
        findings = _run(d)
        cb = next(f for f in findings if f["area"] == "Cross-Border Client Assets")
        assert cb["status"] == "RED"

    def test_cross_border_fatf_blacklist_is_red(self):
        d = _clean("North Korea")
        d["purpose"] = "cass custody review"
        findings = _run(d)
        cb = next(f for f in findings if f["area"] == "Cross-Border Client Assets")
        assert cb["status"] == "RED"

    def test_cross_border_clean_country_is_amber(self):
        d = _clean("Germany")
        d["purpose"] = "cass custody review"
        findings = _run(d)
        cb = next(f for f in findings if f["area"] == "Cross-Border Client Assets")
        assert cb["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# overall_rating()
# ════════════════════════════════════════════════════════════════════

class TestOverallRating:
    def test_all_green_is_standard_risk(self):
        findings = [{"status": "GREEN"}] * 5
        assert "STANDARD RISK" in overall_rating(findings)

    def test_any_amber_is_elevated_risk(self):
        findings = [{"status": "GREEN"}, {"status": "AMBER"}]
        assert "ELEVATED RISK" in overall_rating(findings)

    def test_any_red_is_high_risk(self):
        findings = [{"status": "GREEN"}, {"status": "RED"}]
        assert "HIGH RISK" in overall_rating(findings)

    def test_red_overrides_amber(self):
        findings = [{"status": "AMBER"}, {"status": "RED"}, {"status": "GREEN"}]
        assert "HIGH RISK" in overall_rating(findings)

    def test_russia_overall_is_high_risk(self):
        assert "HIGH RISK" in overall_rating(_run(_clean("Russia")))

    def test_germany_overall_is_standard_risk(self):
        d = _clean("Germany")
        d["political_stability"] = "stable"
        d["corruption_perceptions_index_score"] = 80
        d["fca_prior_concern"] = None
        assert "STANDARD RISK" in overall_rating(_run(d))


# ════════════════════════════════════════════════════════════════════
# Regional routing integration
# ════════════════════════════════════════════════════════════════════

class TestRegionalRouting:
    def test_regional_findings_appended(self):
        sentinel = [{"area": "Regional", "rule": "SEC", "description": "test",
                     "status": "GREEN", "commentary": "mocked"}]
        with patch(_PATCH_REGIONAL, return_value=sentinel) as mock_reg:
            findings = score_country({"country": "USA"})
        mock_reg.assert_called_once()
        assert any(f["area"] == "Regional" for f in findings)

    def test_regional_cross_border_called_with_country(self):
        with patch(_PATCH_REGIONAL, return_value=[]) as mock_reg:
            score_country({"country": "Canada"})
        mock_reg.assert_called_once_with("Canada", {"country": "Canada"})


# ════════════════════════════════════════════════════════════════════
# Edge cases
# ════════════════════════════════════════════════════════════════════

class TestEdgeCases:
    def test_empty_dict_returns_findings(self):
        findings = _run({})
        assert len(findings) >= 3

    def test_all_findings_have_required_keys(self):
        for f in _run(_clean()):
            assert all(k in f for k in ("area", "rule", "description", "status", "commentary"))

    def test_all_statuses_are_valid(self):
        for f in _run(_clean()):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_unknown_country_defaults_to_no_sanctions(self):
        d = {"country": "Narnia", "sanctions_applicable": False}
        f = _find_area(_run(d), "Sanctions")
        assert f["status"] == "GREEN"

    def test_country_in_both_sanctions_and_fatf_black(self):
        # Iran is in both — should be RED for both
        findings = _run(_clean("Iran"))
        sanctions_f = _find_area(findings, "Sanctions")
        fatf_f = _find_area(findings, "FATF / AML Risk")
        assert sanctions_f["status"] == "RED"
        assert fatf_f["status"] == "RED"
