"""
Unit tests for tools/generate_blacklist_report.py

Covers:
  _fatf_status         — BLACK / GREY / CLEAN classification
  score_jurisdiction   — FATF findings + sanctions overlay, multi-country
  score_aml_controls   — 6 controls: screening, EDD, PEP, adverse media, SoF, BO
  score_reporting      — SAR filing logic, AML training thresholds, AML risk assessment dates
  score_correspondent  — no relationships (empty return), listed/unlisted, shell bank check
"""

import sys
from pathlib import Path
from datetime import date, timedelta

import pytest

# ── path setup ────────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

from generate_blacklist_report import (
    _fatf_status,
    score_jurisdiction,
    score_aml_controls,
    score_reporting,
    score_correspondent_banking,
    FATF_BLACK_LIST,
    FATF_GREY_LIST,
    SANCTIONS_COUNTRIES,
)


# ═══════════════════════════════════════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════════════════════════════════════

def _find(findings: list, fragment: str) -> dict:
    """Return the first finding whose description contains fragment (case-insensitive)."""
    return next(f for f in findings if fragment.lower() in f["description"].lower())


def _all_statuses_valid(findings: list) -> bool:
    return all(f["status"] in ("RED", "AMBER", "GREEN") for f in findings)


def _has_required_keys(finding: dict) -> bool:
    return all(k in finding for k in ("area", "rule", "description", "status", "commentary"))


# ═══════════════════════════════════════════════════════════════════════════════
# _fatf_status
# ═══════════════════════════════════════════════════════════════════════════════

class TestFatfStatus:
    def test_blacklisted_country_is_black(self):
        # Every member of FATF_BLACK_LIST must return BLACK
        for country in FATF_BLACK_LIST:
            status, desc = _fatf_status(country)
            assert status == "BLACK", f"Expected BLACK for {country}"
            assert "Black List" in desc

    def test_iran_is_black(self):
        status, desc = _fatf_status("Iran")
        assert status == "BLACK"
        assert "mandatory counter-measures" in desc.lower() or "Black List" in desc

    def test_greylisted_country_is_grey(self):
        for country in list(FATF_GREY_LIST)[:3]:  # spot-check 3
            status, desc = _fatf_status(country)
            assert status == "GREY", f"Expected GREY for {country}"
            assert "Grey List" in desc

    def test_nigeria_is_grey(self):
        status, desc = _fatf_status("Nigeria")
        assert status == "GREY"
        assert "Enhanced Due Diligence" in desc or "EDD" in desc

    def test_clean_country_is_clean(self):
        status, desc = _fatf_status("Germany")
        assert status == "CLEAN"
        assert "not currently listed" in desc.lower()

    def test_uk_is_clean(self):
        status, desc = _fatf_status("United Kingdom")
        assert status == "CLEAN"

    def test_whitespace_trimmed(self):
        # Countries with leading/trailing spaces should still match
        status, _ = _fatf_status("  Iran  ")
        assert status == "BLACK"


# ═══════════════════════════════════════════════════════════════════════════════
# score_jurisdiction
# ═══════════════════════════════════════════════════════════════════════════════

class TestScoreJurisdiction:

    def test_blacklisted_country_gives_red_fatf(self):
        f = _find(score_jurisdiction({"countries_involved": "Iran"}), "Iran")
        assert f["status"] == "RED"

    def test_greylisted_country_gives_amber_fatf(self):
        f = _find(score_jurisdiction({"countries_involved": "Nigeria"}), "Nigeria")
        assert f["status"] == "AMBER"

    def test_clean_country_gives_green_fatf(self):
        f = _find(score_jurisdiction({"countries_involved": "Germany"}), "Germany")
        assert f["status"] == "GREEN"

    def test_sanctioned_country_adds_red_sanctions_finding(self):
        findings = score_jurisdiction({"countries_involved": "Russia"})
        # Should have both a FATF finding and a RED sanctions finding
        sanc = [f for f in findings if "sanctions" in f["description"].lower() and "Russia" in f["description"]]
        assert len(sanc) == 1
        assert sanc[0]["status"] == "RED"

    def test_clean_unsanctioned_country_gives_green_sanctions(self):
        findings = score_jurisdiction({"countries_involved": "Germany"})
        sanc = [f for f in findings if "sanctions" in f["description"].lower() and "Germany" in f["description"]]
        assert len(sanc) == 1
        assert sanc[0]["status"] == "GREEN"

    def test_multiple_countries_produce_findings_for_each(self):
        findings = score_jurisdiction({"countries_involved": "Germany, Nigeria, Iran"})
        # 2 findings per country (FATF + sanctions) = 6 total
        assert len(findings) == 6

    def test_semicolon_separator_also_works(self):
        findings = score_jurisdiction({"countries_involved": "Germany; Nigeria"})
        assert len(findings) == 4

    def test_empty_countries_falls_back_to_country_field(self):
        findings = score_jurisdiction({"countries_involved": "", "country": "Iran"})
        assert any("Iran" in f["description"] for f in findings)

    def test_sanctions_applicable_flag_overrides(self):
        findings = score_jurisdiction({"countries_involved": "Germany", "sanctions_applicable": True})
        sanc = [f for f in findings if "sanctions" in f["description"].lower()]
        assert sanc[0]["status"] == "RED"

    def test_all_findings_have_required_keys(self):
        for f in score_jurisdiction({"countries_involved": "Iran, Germany"}):
            assert _has_required_keys(f)


# ═══════════════════════════════════════════════════════════════════════════════
# score_aml_controls
# ═══════════════════════════════════════════════════════════════════════════════

def _clean_aml() -> dict:
    return {
        "sanctions_screening_performed": True,
        "sanctions_screening_tool": "World-Check",
        "edd_procedures_in_place": True,
        "pep_screening_performed": True,
        "adverse_media_screening": True,
        "source_of_funds_verified": True,
        "beneficial_owner_identified": True,
    }


class TestScoreAmlControls:

    def test_full_clean_all_green(self):
        for f in score_aml_controls(_clean_aml()):
            assert f["status"] == "GREEN", f"Expected GREEN for {f['description']}"

    def test_no_screening_gives_red(self):
        d = _clean_aml(); d["sanctions_screening_performed"] = False
        f = _find(score_aml_controls(d), "sanctions screening")
        assert f["status"] == "RED"

    def test_screening_no_tool_gives_amber(self):
        d = _clean_aml(); d["sanctions_screening_tool"] = ""
        f = _find(score_aml_controls(d), "sanctions screening")
        assert f["status"] == "AMBER"

    def test_no_edd_gives_red(self):
        d = _clean_aml(); d["edd_procedures_in_place"] = False
        f = _find(score_aml_controls(d), "enhanced due diligence")
        assert f["status"] == "RED"

    def test_no_pep_gives_amber(self):
        d = _clean_aml(); d["pep_screening_performed"] = False
        f = _find(score_aml_controls(d), "politically exposed")
        assert f["status"] == "AMBER"

    def test_no_adverse_media_gives_amber(self):
        d = _clean_aml(); d["adverse_media_screening"] = False
        f = _find(score_aml_controls(d), "adverse media")
        assert f["status"] == "AMBER"

    def test_no_sof_gives_red(self):
        d = _clean_aml(); d["source_of_funds_verified"] = False
        f = _find(score_aml_controls(d), "source of funds")
        assert f["status"] == "RED"

    def test_no_beneficial_owner_gives_red(self):
        d = _clean_aml(); d["beneficial_owner_identified"] = False
        f = _find(score_aml_controls(d), "beneficial owner")
        assert f["status"] == "RED"

    def test_all_findings_have_required_keys(self):
        for f in score_aml_controls(_clean_aml()):
            assert _has_required_keys(f)

    def test_all_statuses_valid(self):
        assert _all_statuses_valid(score_aml_controls(_clean_aml()))


# ═══════════════════════════════════════════════════════════════════════════════
# score_reporting
# ═══════════════════════════════════════════════════════════════════════════════

def _clean_reporting() -> dict:
    today = date.today()
    return {
        "sar_filing_required": False,
        "sar_filed": False,
        "aml_training_completion_rate": 95,
        "last_aml_risk_assessment_date": today.strftime("%Y-%m-%d"),
    }


class TestScoreReporting:

    def test_sar_required_and_filed_is_green(self):
        d = _clean_reporting()
        d.update({"sar_filing_required": True, "sar_filed": True})
        f = _find(score_reporting(d), "SAR")
        assert f["status"] == "GREEN"

    def test_sar_required_not_filed_is_red(self):
        d = _clean_reporting()
        d.update({"sar_filing_required": True, "sar_filed": False})
        f = _find(score_reporting(d), "SAR")
        assert f["status"] == "RED"

    def test_sar_not_required_is_green(self):
        f = _find(score_reporting(_clean_reporting()), "SAR")
        assert f["status"] == "GREEN"

    def test_aml_training_90_plus_is_green(self):
        f = _find(score_reporting(_clean_reporting()), "training completion rate")
        assert f["status"] == "GREEN"

    def test_aml_training_80_is_amber(self):
        d = _clean_reporting(); d["aml_training_completion_rate"] = 80
        f = _find(score_reporting(d), "training completion rate")
        assert f["status"] == "AMBER"

    def test_aml_training_50_is_red(self):
        d = _clean_reporting(); d["aml_training_completion_rate"] = 50
        f = _find(score_reporting(d), "training completion rate")
        assert f["status"] == "RED"

    def test_aml_risk_assessment_recent_is_green(self):
        d = _clean_reporting()
        d["last_aml_risk_assessment_date"] = (date.today() - timedelta(days=30)).strftime("%Y-%m-%d")
        f = _find(score_reporting(d), "risk assessment")
        assert f["status"] == "GREEN"

    def test_aml_risk_assessment_overdue_is_amber(self):
        d = _clean_reporting()
        d["last_aml_risk_assessment_date"] = (date.today() - timedelta(days=400)).strftime("%Y-%m-%d")
        f = _find(score_reporting(d), "risk assessment")
        assert f["status"] == "AMBER"

    def test_aml_risk_assessment_missing_is_red(self):
        d = _clean_reporting(); d.pop("last_aml_risk_assessment_date", None)
        f = _find(score_reporting(d), "risk assessment")
        assert f["status"] == "RED"

    def test_aml_risk_assessment_invalid_date_is_amber(self):
        d = _clean_reporting(); d["last_aml_risk_assessment_date"] = "not-a-date"
        f = _find(score_reporting(d), "risk assessment")
        assert f["status"] == "AMBER"

    def test_aml_training_rate_in_commentary(self):
        d = _clean_reporting(); d["aml_training_completion_rate"] = 75
        f = _find(score_reporting(d), "training completion rate")
        assert "75" in f["commentary"]

    def test_all_findings_have_required_keys(self):
        for f in score_reporting(_clean_reporting()):
            assert _has_required_keys(f)

    def test_all_statuses_valid(self):
        assert _all_statuses_valid(score_reporting(_clean_reporting()))


# ═══════════════════════════════════════════════════════════════════════════════
# score_correspondent_banking
# ═══════════════════════════════════════════════════════════════════════════════

class TestScoreCorrespondentBanking:

    def test_no_correspondent_relationships_returns_empty(self):
        findings = score_correspondent_banking({"correspondent_bank_relationships": False})
        assert findings == []

    def test_missing_key_returns_empty(self):
        findings = score_correspondent_banking({})
        assert findings == []

    def test_correspondent_in_listed_jurisdiction_is_red(self):
        d = {
            "correspondent_bank_relationships": True,
            "correspondent_bank_in_listed_jurisdiction": True,
            "shell_bank_check_performed": True,
        }
        f = _find(score_correspondent_banking(d), "correspondent bank in")
        assert f["status"] == "RED"

    def test_correspondent_not_in_listed_jurisdiction_is_green(self):
        d = {
            "correspondent_bank_relationships": True,
            "correspondent_bank_in_listed_jurisdiction": False,
            "shell_bank_check_performed": True,
        }
        f = _find(score_correspondent_banking(d), "correspondent banking jurisdiction")
        assert f["status"] == "GREEN"

    def test_shell_bank_check_performed_is_green(self):
        d = {
            "correspondent_bank_relationships": True,
            "correspondent_bank_in_listed_jurisdiction": False,
            "shell_bank_check_performed": True,
        }
        f = _find(score_correspondent_banking(d), "shell bank")
        assert f["status"] == "GREEN"

    def test_shell_bank_check_missing_is_red(self):
        d = {
            "correspondent_bank_relationships": True,
            "correspondent_bank_in_listed_jurisdiction": False,
            "shell_bank_check_performed": False,
        }
        f = _find(score_correspondent_banking(d), "shell bank")
        assert f["status"] == "RED"

    def test_correspondent_findings_have_required_keys(self):
        d = {
            "correspondent_bank_relationships": True,
            "correspondent_bank_in_listed_jurisdiction": False,
            "shell_bank_check_performed": True,
        }
        for f in score_correspondent_banking(d):
            assert _has_required_keys(f)
