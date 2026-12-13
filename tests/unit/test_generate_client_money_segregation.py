"""
Unit tests for tools/generate_client_money_segregation.py

Covers score_checks() — all branches:
  Account designation (CASS 7.17.2R)
  Acknowledgement letters (CASS 7.18.3R) — True/False/None
  Reconciliation frequency: daily=GREEN else RED (CASS 7.13.4R)
  Last internal reconciliation: ≤1 day GREEN, >1 day RED, missing AMBER
  External reconciliation: ≤25 days GREEN, >25 days AMBER, missing AMBER
  Reconciliation breaks: unresolved=RED, clear=GREEN
  Calculation method: standard/alternative+agreed/alternative+no-agreement/unknown
  Diversification: ≤20%=GREEN, >20%=AMBER, missing=AMBER
  Affiliated entities (conditional finding)
  Third-party agents (conditional finding)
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

_PATCH_REGIONAL = "generate_client_money_segregation.score_regional_client_money"

from generate_client_money_segregation import score_checks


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


def _clean() -> dict:
    today = date.today()
    return {
        "firm_name": "Test Bank",
        "all_accounts_designated": True,
        "acknowledgement_letters_all_accounts": True,
        "internal_reconciliation_frequency": "daily",
        "last_internal_reconciliation_date": today.strftime("%Y-%m-%d"),
        "last_external_reconciliation_date": (today - timedelta(days=10)).strftime("%Y-%m-%d"),
        "reconciliation_breaks_identified": False,
        "calculation_method": "standard",
        "max_single_institution_pct": 15,
        "accounts_with_affiliated_entities": False,
        "third_party_agent_arrangements": False,
    }


# ════════════════════════════════════════════════════════════════════
# Account designation (CASS 7.17.2R)
# ════════════════════════════════════════════════════════════════════

class TestAccountDesignation:
    def test_all_designated_is_green(self):
        f = _find_desc(_run(_clean()), "All client money accounts properly designated")
        assert f["status"] == "GREEN"

    def test_not_designated_is_red(self):
        d = _clean(); d["all_accounts_designated"] = False
        f = _find_desc(_run(d), "All client money accounts properly designated")
        assert f["status"] == "RED"

    def test_missing_key_is_red(self):
        d = _clean(); d.pop("all_accounts_designated", None)
        f = _find_desc(_run(d), "All client money accounts properly designated")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Acknowledgement letters (CASS 7.18.3R)
# ════════════════════════════════════════════════════════════════════

class TestAcknowledgementLetters:
    def test_letters_all_in_place_is_green(self):
        f = _find_desc(_run(_clean()), "Acknowledgement letters")
        assert f["status"] == "GREEN"

    def test_letters_missing_is_red(self):
        d = _clean(); d["acknowledgement_letters_all_accounts"] = False
        f = _find_desc(_run(d), "Acknowledgement letters")
        assert f["status"] == "RED"

    def test_letters_unknown_is_amber(self):
        d = _clean(); d["acknowledgement_letters_all_accounts"] = None
        f = _find_desc(_run(d), "Acknowledgement letters")
        assert f["status"] == "AMBER"

    def test_letters_missing_key_is_amber(self):
        d = _clean(); d.pop("acknowledgement_letters_all_accounts", None)
        f = _find_desc(_run(d), "Acknowledgement letters")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Reconciliation frequency (CASS 7.13.4R)
# ════════════════════════════════════════════════════════════════════

class TestReconciliationFrequency:
    def test_daily_is_green(self):
        f = _find_desc(_run(_clean()), "Internal reconciliation performed daily")
        assert f["status"] == "GREEN"

    def test_weekly_is_red(self):
        d = _clean(); d["internal_reconciliation_frequency"] = "weekly"
        f = _find_desc(_run(d), "Internal reconciliation performed daily")
        assert f["status"] == "RED"

    def test_monthly_is_red(self):
        d = _clean(); d["internal_reconciliation_frequency"] = "monthly"
        f = _find_desc(_run(d), "Internal reconciliation performed daily")
        assert f["status"] == "RED"

    def test_mixed_case_daily_is_still_green(self):
        d = _clean(); d["internal_reconciliation_frequency"] = "Daily"
        f = _find_desc(_run(d), "Internal reconciliation performed daily")
        assert f["status"] == "GREEN"  # tool uses .lower() — case-insensitive

    def test_missing_frequency_is_red(self):
        d = _clean(); d.pop("internal_reconciliation_frequency", None)
        f = _find_desc(_run(d), "Internal reconciliation performed daily")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Last internal reconciliation date (CASS 7.13.4R)
# ════════════════════════════════════════════════════════════════════

class TestInternalReconciliationCurrency:
    def test_today_is_green(self):
        f = _find_desc(_run(_clean()), "Internal reconciliation current")
        assert f["status"] == "GREEN"

    def test_yesterday_is_green(self):
        d = _clean()
        d["last_internal_reconciliation_date"] = (date.today() - timedelta(days=1)).strftime("%Y-%m-%d")
        f = _find_desc(_run(d), "Internal reconciliation current")
        assert f["status"] == "GREEN"

    def test_two_days_ago_is_red(self):
        d = _clean()
        d["last_internal_reconciliation_date"] = (date.today() - timedelta(days=2)).strftime("%Y-%m-%d")
        f = _find_desc(_run(d), "Internal reconciliation current")
        assert f["status"] == "RED"

    def test_missing_date_is_amber(self):
        d = _clean(); d.pop("last_internal_reconciliation_date", None)
        f = _find_desc(_run(d), "Internal reconciliation current")
        assert f["status"] == "AMBER"

    def test_none_date_is_amber(self):
        d = _clean(); d["last_internal_reconciliation_date"] = None
        f = _find_desc(_run(d), "Internal reconciliation current")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# External reconciliation (CASS 7.15)
# ════════════════════════════════════════════════════════════════════

class TestExternalReconciliation:
    def test_within_25_days_is_green(self):
        d = _clean()
        d["last_external_reconciliation_date"] = (date.today() - timedelta(days=10)).strftime("%Y-%m-%d")
        f = _find_desc(_run(d), "External reconciliation performed")
        assert f["status"] == "GREEN"

    def test_exactly_25_days_is_green(self):
        d = _clean()
        d["last_external_reconciliation_date"] = (date.today() - timedelta(days=25)).strftime("%Y-%m-%d")
        f = _find_desc(_run(d), "External reconciliation performed")
        assert f["status"] == "GREEN"

    def test_26_days_is_amber(self):
        d = _clean()
        d["last_external_reconciliation_date"] = (date.today() - timedelta(days=26)).strftime("%Y-%m-%d")
        f = _find_desc(_run(d), "External reconciliation performed")
        assert f["status"] == "AMBER"

    def test_missing_external_recon_is_amber(self):
        d = _clean(); d.pop("last_external_reconciliation_date", None)
        f = _find_desc(_run(d), "External reconciliation performed")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Reconciliation breaks (CASS 7.13)
# ════════════════════════════════════════════════════════════════════

class TestReconciliationBreaks:
    def test_no_breaks_is_green(self):
        f = _find_desc(_run(_clean()), "No unresolved reconciliation breaks")
        assert f["status"] == "GREEN"

    def test_breaks_identified_is_red(self):
        d = _clean(); d["reconciliation_breaks_identified"] = True
        f = _find_desc(_run(d), "No unresolved reconciliation breaks")
        assert f["status"] == "RED"

    def test_break_details_in_commentary(self):
        d = _clean()
        d["reconciliation_breaks_identified"] = True
        d["break_details"] = "£500,000 discrepancy at Barclays"
        f = _find_desc(_run(d), "No unresolved reconciliation breaks")
        assert "£500,000 discrepancy at Barclays" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Calculation method (CASS 7.16)
# ════════════════════════════════════════════════════════════════════

class TestCalculationMethod:
    def test_standard_method_is_green(self):
        f = _find_desc(_run(_clean()), "Client money calculation method")
        assert f["status"] == "GREEN"

    def test_alternative_with_fca_agreement_is_green(self):
        d = _clean()
        d["calculation_method"] = "alternative"
        d["alternative_method_fca_agreed"] = True
        f = _find_desc(_run(d), "Alternative calculation method")
        assert f["status"] == "GREEN"

    def test_alternative_without_fca_agreement_is_red(self):
        d = _clean()
        d["calculation_method"] = "alternative"
        d["alternative_method_fca_agreed"] = False
        f = _find_desc(_run(d), "Alternative calculation method")
        assert f["status"] == "RED"

    def test_alternative_missing_agreement_key_is_red(self):
        d = _clean()
        d["calculation_method"] = "alternative"
        f = _find_desc(_run(d), "Alternative calculation method")
        assert f["status"] == "RED"

    def test_unknown_method_is_amber(self):
        d = _clean(); d["calculation_method"] = "bespoke"
        f = _find_desc(_run(d), "Calculation method")
        assert f["status"] == "AMBER"

    def test_missing_method_key_is_amber(self):
        d = _clean(); d.pop("calculation_method", None)
        f = _find_desc(_run(d), "Calculation method")
        assert f["status"] == "AMBER"

    def test_method_case_insensitive_standard(self):
        d = _clean(); d["calculation_method"] = "Standard"
        f = _find_desc(_run(d), "calculation method")
        assert f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# Diversification (CASS 7.19)
# ════════════════════════════════════════════════════════════════════

class TestDiversification:
    def test_15_pct_is_green(self):
        f = _find_desc(_run(_clean()), "Diversification")
        assert f["status"] == "GREEN"

    def test_20_pct_is_green(self):
        d = _clean(); d["max_single_institution_pct"] = 20
        f = _find_desc(_run(d), "Diversification")
        assert f["status"] == "GREEN"

    def test_21_pct_is_amber(self):
        d = _clean(); d["max_single_institution_pct"] = 21
        f = _find_desc(_run(d), "Diversification")
        assert f["status"] == "AMBER"

    def test_50_pct_is_amber(self):
        d = _clean(); d["max_single_institution_pct"] = 50
        f = _find_desc(_run(d), "Diversification")
        assert f["status"] == "AMBER"

    def test_missing_pct_is_amber(self):
        d = _clean(); d.pop("max_single_institution_pct", None)
        f = _find_desc(_run(d), "Diversification")
        assert f["status"] == "AMBER"

    def test_pct_in_commentary(self):
        d = _clean(); d["max_single_institution_pct"] = 35
        f = _find_desc(_run(d), "Diversification")
        assert "35" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Affiliated entities (conditional)
# ════════════════════════════════════════════════════════════════════

class TestAffiliatedEntities:
    def test_no_affiliated_no_finding(self):
        d = _clean(); d["accounts_with_affiliated_entities"] = False
        findings = _run(d)
        aff = [f for f in findings if "affiliated" in f["description"].lower()]
        assert len(aff) == 0

    def test_affiliated_adds_amber_finding(self):
        d = _clean(); d["accounts_with_affiliated_entities"] = True
        findings = _run(d)
        aff = [f for f in findings if "affiliated" in f["description"].lower()]
        assert len(aff) == 1
        assert aff[0]["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Third-party agents (conditional)
# ════════════════════════════════════════════════════════════════════

class TestThirdPartyAgents:
    def test_no_agents_no_finding(self):
        d = _clean(); d["third_party_agent_arrangements"] = False
        findings = _run(d)
        agents = [f for f in findings if "agent" in f["description"].lower()]
        assert len(agents) == 0

    def test_agents_adds_amber_finding(self):
        d = _clean(); d["third_party_agent_arrangements"] = True
        findings = _run(d)
        agents = [f for f in findings if "agent" in f["description"].lower()]
        assert len(agents) == 1
        assert agents[0]["status"] == "AMBER"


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

    def test_regional_findings_appended(self):
        sentinel = [{"area": "Regional", "rule": "FCA", "description": "test",
                     "status": "GREEN", "commentary": "mocked"}]
        with patch(_PATCH_REGIONAL, return_value=sentinel):
            findings = score_checks(_clean())
        assert any(f["area"] == "Regional" for f in findings)

    def test_empty_dict_does_not_crash(self):
        findings = _run({})
        assert isinstance(findings, list)
        assert len(findings) >= 7
