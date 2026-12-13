"""
Unit tests for tools/generate_cass_health_check.py

Covers:
  - score_checks() — all CASS rule branches:
      CASS 7.13.4R  daily reconciliation
      CASS 7.18     acknowledgement letters
      CASS 7.19     diversification
      CASS 7.16     calculation method
      CASS 6.2      segregation
      CASS 6.6.4R   custody reconciliation
      CASS 1A.3     COOF (large firm only)
      CASS 7.11.32R interest on retail client money
      CASS 6.3.2A R custodian selection grounds
      CASS 15       payment/e-money safeguarding
      SUP 15.3      breach history
  - rag_counts() — distribution totals
  - regional routing bypass (non-uk region → score_regional_health_check called)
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

# score_regional_client_money is called at the end of score_checks — always patch
# it to return [] so tests are deterministic regardless of regional routing logic.
_PATCH_REGIONAL = "generate_cass_health_check.score_regional_client_money"

from generate_cass_health_check import score_checks, rag_counts


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _run(data: dict) -> list:
    """Run score_checks with regional side-effect patched out."""
    with patch(_PATCH_REGIONAL, return_value=[]):
        return score_checks(data)


def _find(findings: list, rule: str) -> dict:
    return next(f for f in findings if f["rule"] == rule)


def _today() -> str:
    return date.today().strftime("%Y-%m-%d")


def _days_ago(n: int) -> str:
    return (date.today() - timedelta(days=n)).strftime("%Y-%m-%d")


# ════════════════════════════════════════════════════════════════════
# Fixtures
# ════════════════════════════════════════════════════════════════════

@pytest.fixture
def clean_data():
    """All-green UK firm — no breaches, no CASS 15, no payment firm."""
    return {
        "firm_name": "Green Bank Ltd",
        "frn": "123456",
        "region": "",
        "last_cm_reconciliation_date": _today(),
        "acknowledgement_letters_in_place": True,
        "max_single_institution_percentage": 15,
        "client_money_calculation_method": "standard",
        "custody_assets_segregated": True,
        "last_custody_reconciliation_date": _today(),
        "cass_category": "medium",
        "has_retail_clients": True,
        "retail_interest_paid": True,
        "custodian_selection_grounds_recorded": True,
        "is_payment_or_emoney_firm": False,
        "cass_breaches_last_12_months": False,
    }


# ════════════════════════════════════════════════════════════════════
# CASS 7.13.4R — Daily client money reconciliation
# ════════════════════════════════════════════════════════════════════

class TestCass7DailyRecon:
    def test_today_is_green(self, clean_data):
        clean_data["last_cm_reconciliation_date"] = _today()
        f = _find(_run(clean_data), "CASS 7.13.4R")
        assert f["status"] == "GREEN"

    def test_yesterday_is_green(self, clean_data):
        clean_data["last_cm_reconciliation_date"] = _days_ago(1)
        f = _find(_run(clean_data), "CASS 7.13.4R")
        assert f["status"] == "GREEN"

    def test_two_days_ago_is_red(self, clean_data):
        clean_data["last_cm_reconciliation_date"] = _days_ago(2)
        f = _find(_run(clean_data), "CASS 7.13.4R")
        assert f["status"] == "RED"

    def test_no_date_is_red(self, clean_data):
        clean_data["last_cm_reconciliation_date"] = None
        f = _find(_run(clean_data), "CASS 7.13.4R")
        assert f["status"] == "RED"

    def test_missing_key_is_red(self, clean_data):
        clean_data.pop("last_cm_reconciliation_date", None)
        f = _find(_run(clean_data), "CASS 7.13.4R")
        assert f["status"] == "RED"

    def test_days_since_in_commentary_when_late(self, clean_data):
        clean_data["last_cm_reconciliation_date"] = _days_ago(5)
        f = _find(_run(clean_data), "CASS 7.13.4R")
        assert "5" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# CASS 7.18 — Acknowledgement letters
# ════════════════════════════════════════════════════════════════════

class TestCass7AckLetters:
    def test_true_is_green(self, clean_data):
        clean_data["acknowledgement_letters_in_place"] = True
        f = _find(_run(clean_data), "CASS 7.18")
        assert f["status"] == "GREEN"

    def test_false_is_red(self, clean_data):
        clean_data["acknowledgement_letters_in_place"] = False
        f = _find(_run(clean_data), "CASS 7.18")
        assert f["status"] == "RED"

    def test_none_is_amber(self, clean_data):
        clean_data["acknowledgement_letters_in_place"] = None
        f = _find(_run(clean_data), "CASS 7.18")
        assert f["status"] == "AMBER"

    def test_missing_key_is_amber(self, clean_data):
        clean_data.pop("acknowledgement_letters_in_place", None)
        f = _find(_run(clean_data), "CASS 7.18")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# CASS 7.19 — Diversification
# ════════════════════════════════════════════════════════════════════

class TestCass7Diversification:
    def test_20_pct_exactly_is_green(self, clean_data):
        clean_data["max_single_institution_percentage"] = 20
        f = _find(_run(clean_data), "CASS 7.19")
        assert f["status"] == "GREEN"

    def test_15_pct_is_green(self, clean_data):
        clean_data["max_single_institution_percentage"] = 15
        f = _find(_run(clean_data), "CASS 7.19")
        assert f["status"] == "GREEN"

    def test_21_pct_is_amber(self, clean_data):
        clean_data["max_single_institution_percentage"] = 21
        f = _find(_run(clean_data), "CASS 7.19")
        assert f["status"] == "AMBER"

    def test_100_pct_is_amber(self, clean_data):
        clean_data["max_single_institution_percentage"] = 100
        f = _find(_run(clean_data), "CASS 7.19")
        assert f["status"] == "AMBER"

    def test_none_is_amber(self, clean_data):
        clean_data["max_single_institution_percentage"] = None
        f = _find(_run(clean_data), "CASS 7.19")
        assert f["status"] == "AMBER"

    def test_pct_in_commentary(self, clean_data):
        clean_data["max_single_institution_percentage"] = 25
        f = _find(_run(clean_data), "CASS 7.19")
        assert "25" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# CASS 7.16 — Calculation method
# ════════════════════════════════════════════════════════════════════

class TestCass7CalcMethod:
    def test_standard_is_green(self, clean_data):
        clean_data["client_money_calculation_method"] = "standard"
        f = _find(_run(clean_data), "CASS 7.16")
        assert f["status"] == "GREEN"

    def test_alternative_with_fca_agreement_is_green(self, clean_data):
        clean_data["client_money_calculation_method"] = "alternative"
        clean_data["alternative_method_fca_agreed"] = True
        f = _find(_run(clean_data), "CASS 7.16")
        assert f["status"] == "GREEN"

    def test_alternative_without_fca_agreement_is_red(self, clean_data):
        clean_data["client_money_calculation_method"] = "alternative"
        clean_data["alternative_method_fca_agreed"] = False
        f = _find(_run(clean_data), "CASS 7.16")
        assert f["status"] == "RED"

    def test_alternative_missing_fca_flag_is_red(self, clean_data):
        clean_data["client_money_calculation_method"] = "alternative"
        clean_data.pop("alternative_method_fca_agreed", None)
        f = _find(_run(clean_data), "CASS 7.16")
        assert f["status"] == "RED"

    def test_unspecified_method_is_amber(self, clean_data):
        clean_data["client_money_calculation_method"] = ""
        f = _find(_run(clean_data), "CASS 7.16")
        assert f["status"] == "AMBER"

    def test_missing_method_is_amber(self, clean_data):
        clean_data.pop("client_money_calculation_method", None)
        f = _find(_run(clean_data), "CASS 7.16")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# CASS 6.2 — Custody asset segregation
# ════════════════════════════════════════════════════════════════════

class TestCass6Segregation:
    def test_segregated_true_is_green(self, clean_data):
        clean_data["custody_assets_segregated"] = True
        f = _find(_run(clean_data), "CASS 6.2")
        assert f["status"] == "GREEN"

    def test_segregated_false_is_red(self, clean_data):
        clean_data["custody_assets_segregated"] = False
        f = _find(_run(clean_data), "CASS 6.2")
        assert f["status"] == "RED"

    def test_segregated_none_is_amber(self, clean_data):
        clean_data["custody_assets_segregated"] = None
        f = _find(_run(clean_data), "CASS 6.2")
        assert f["status"] == "AMBER"

    def test_missing_key_is_amber(self, clean_data):
        clean_data.pop("custody_assets_segregated", None)
        f = _find(_run(clean_data), "CASS 6.2")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# CASS 6.6.4R — Custody reconciliation (25 business days)
# ════════════════════════════════════════════════════════════════════

class TestCass6CustodyRecon:
    def test_today_is_green(self, clean_data):
        clean_data["last_custody_reconciliation_date"] = _today()
        f = _find(_run(clean_data), "CASS 6.6.4R")
        assert f["status"] == "GREEN"

    def test_25_days_ago_is_green(self, clean_data):
        clean_data["last_custody_reconciliation_date"] = _days_ago(25)
        f = _find(_run(clean_data), "CASS 6.6.4R")
        assert f["status"] == "GREEN"

    def test_26_days_ago_is_red(self, clean_data):
        clean_data["last_custody_reconciliation_date"] = _days_ago(26)
        f = _find(_run(clean_data), "CASS 6.6.4R")
        assert f["status"] == "RED"

    def test_no_date_is_amber(self, clean_data):
        clean_data["last_custody_reconciliation_date"] = None
        f = _find(_run(clean_data), "CASS 6.6.4R")
        assert f["status"] == "AMBER"

    def test_missing_key_is_amber(self, clean_data):
        clean_data.pop("last_custody_reconciliation_date", None)
        f = _find(_run(clean_data), "CASS 6.6.4R")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# CASS 1A.3 — COOF (large CASS firms only)
# ════════════════════════════════════════════════════════════════════

class TestCoofRequirement:
    def test_large_firm_with_named_coof_and_review_is_green(self, clean_data):
        clean_data["cass_category"] = "large"
        clean_data["coof_individual_named"] = True
        clean_data["coof_last_review_date"] = _today()
        findings = _run(clean_data)
        coof_findings = [f for f in findings if "COOF" in f["description"]]
        assert len(coof_findings) == 1
        assert coof_findings[0]["status"] == "GREEN"

    def test_large_firm_without_coof_is_red(self, clean_data):
        clean_data["cass_category"] = "large"
        clean_data.pop("coof_individual_named", None)
        clean_data.pop("coof_last_review_date", None)
        findings = _run(clean_data)
        coof_findings = [f for f in findings if "COOF" in f["description"]]
        assert coof_findings[0]["status"] == "RED"

    def test_large_firm_with_coof_named_but_no_review_is_red(self, clean_data):
        clean_data["cass_category"] = "large"
        clean_data["coof_individual_named"] = True
        clean_data.pop("coof_last_review_date", None)
        findings = _run(clean_data)
        coof_findings = [f for f in findings if "COOF" in f["description"]]
        assert coof_findings[0]["status"] == "RED"

    def test_medium_firm_has_no_coof_finding(self, clean_data):
        clean_data["cass_category"] = "medium"
        findings = _run(clean_data)
        coof_findings = [f for f in findings if "COOF" in f["description"]]
        assert len(coof_findings) == 0

    def test_small_firm_has_no_coof_finding(self, clean_data):
        clean_data["cass_category"] = "small"
        findings = _run(clean_data)
        coof_findings = [f for f in findings if "COOF" in f["description"]]
        assert len(coof_findings) == 0


# ════════════════════════════════════════════════════════════════════
# CASS 7.11.32R — Interest on retail client money
# ════════════════════════════════════════════════════════════════════

class TestRetailClientInterest:
    def test_interest_paid_is_green(self, clean_data):
        clean_data["has_retail_clients"] = True
        clean_data["retail_interest_paid"] = True
        f = _find(_run(clean_data), "CASS 7.11.32 R")
        assert f["status"] == "GREEN"

    def test_interest_not_paid_but_notified_is_amber(self, clean_data):
        clean_data["has_retail_clients"] = True
        clean_data["retail_interest_paid"] = False
        clean_data["retail_interest_not_paid_notified"] = True
        f = _find(_run(clean_data), "CASS 7.11.32 R")
        assert f["status"] == "AMBER"

    def test_interest_not_paid_not_notified_is_red(self, clean_data):
        clean_data["has_retail_clients"] = True
        clean_data["retail_interest_paid"] = False
        clean_data["retail_interest_not_paid_notified"] = False
        f = _find(_run(clean_data), "CASS 7.11.32 R")
        assert f["status"] == "RED"

    def test_no_retail_clients_no_finding(self, clean_data):
        clean_data["has_retail_clients"] = False
        findings = _run(clean_data)
        interest_findings = [f for f in findings if f.get("rule") == "CASS 7.11.32 R"]
        assert len(interest_findings) == 0

    def test_retail_clients_default_true_when_missing(self, clean_data):
        """has_retail_clients defaults to True in the code, so finding is always added
        when the key is absent."""
        clean_data.pop("has_retail_clients", None)
        clean_data["retail_interest_paid"] = True
        findings = _run(clean_data)
        interest_findings = [f for f in findings if f.get("rule") == "CASS 7.11.32 R"]
        assert len(interest_findings) == 1


# ════════════════════════════════════════════════════════════════════
# CASS 6.3.2A R — Custodian selection grounds
# ════════════════════════════════════════════════════════════════════

class TestCustodianSelectionGrounds:
    def test_recorded_true_is_green(self, clean_data):
        clean_data["custodian_selection_grounds_recorded"] = True
        f = _find(_run(clean_data), "CASS 6.3.2A R")
        assert f["status"] == "GREEN"

    def test_recorded_false_is_red(self, clean_data):
        clean_data["custodian_selection_grounds_recorded"] = False
        f = _find(_run(clean_data), "CASS 6.3.2A R")
        assert f["status"] == "RED"

    def test_missing_key_produces_no_finding(self, clean_data):
        """When key is None, neither branch fires — no finding is added."""
        clean_data["custodian_selection_grounds_recorded"] = None
        findings = _run(clean_data)
        cust_findings = [f for f in findings if f.get("rule") == "CASS 6.3.2A R"]
        assert len(cust_findings) == 0


# ════════════════════════════════════════════════════════════════════
# CASS 15 — Payment / e-money safeguarding
# ════════════════════════════════════════════════════════════════════

class TestCass15PaymentSafeguarding:
    def test_non_payment_firm_has_no_cass15_findings(self, clean_data):
        clean_data["is_payment_or_emoney_firm"] = False
        findings = _run(clean_data)
        cass15 = [f for f in findings if "CASS 15" in f["area"]]
        assert len(cass15) == 0

    def test_payment_firm_all_compliant_produces_three_green(self, clean_data):
        clean_data["is_payment_or_emoney_firm"] = True
        clean_data["cass15_daily_reconciliation_in_place"] = True
        clean_data["cass15_monthly_return_submitted"] = True
        clean_data["cass15_safeguarding_audit_completed"] = True
        findings = _run(clean_data)
        cass15 = [f for f in findings if "CASS 15" in f["area"]]
        assert len(cass15) == 3
        assert all(f["status"] == "GREEN" for f in cass15)

    def test_payment_firm_no_daily_recon_is_red(self, clean_data):
        clean_data["is_payment_or_emoney_firm"] = True
        clean_data["cass15_daily_reconciliation_in_place"] = False
        clean_data["cass15_monthly_return_submitted"] = True
        clean_data["cass15_safeguarding_audit_completed"] = True
        recon = _find(_run(clean_data), "CASS 15.2 R")
        assert recon["status"] == "RED"

    def test_payment_firm_no_monthly_return_is_amber(self, clean_data):
        clean_data["is_payment_or_emoney_firm"] = True
        clean_data["cass15_daily_reconciliation_in_place"] = True
        clean_data["cass15_monthly_return_submitted"] = False
        clean_data["cass15_safeguarding_audit_completed"] = True
        f = _find(_run(clean_data), "CASS 15.3 R")
        assert f["status"] == "AMBER"

    def test_payment_firm_no_audit_is_amber(self, clean_data):
        clean_data["is_payment_or_emoney_firm"] = True
        clean_data["cass15_daily_reconciliation_in_place"] = True
        clean_data["cass15_monthly_return_submitted"] = True
        clean_data["cass15_safeguarding_audit_completed"] = False
        f = _find(_run(clean_data), "CASS 15.4 R")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# SUP 15.3 — Breach history
# ════════════════════════════════════════════════════════════════════

class TestBreachHistory:
    def test_no_breaches_is_green(self, clean_data):
        clean_data["cass_breaches_last_12_months"] = False
        f = _find(_run(clean_data), "SUP 15.3")
        assert f["status"] == "GREEN"

    def test_breach_true_is_red(self, clean_data):
        clean_data["cass_breaches_last_12_months"] = True
        clean_data["cass_breach_details"] = "CASS 7 reconciliation failure Q1"
        f = _find(_run(clean_data), "SUP 15.3")
        assert f["status"] == "RED"

    def test_breach_details_in_commentary(self, clean_data):
        clean_data["cass_breaches_last_12_months"] = True
        clean_data["cass_breach_details"] = "Settlement failure June 2026"
        f = _find(_run(clean_data), "SUP 15.3")
        assert "Settlement failure June 2026" in f["commentary"]

    def test_missing_key_no_breach_is_green(self, clean_data):
        clean_data.pop("cass_breaches_last_12_months", None)
        f = _find(_run(clean_data), "SUP 15.3")
        assert f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# Regional routing bypass
# ════════════════════════════════════════════════════════════════════

class TestRegionalRouting:
    def test_north_america_region_bypasses_uk_scoring(self, clean_data):
        """When a known regional slug is set, score_regional_health_check is called
        instead of the UK branch."""
        clean_data["region"] = "north-america"
        sentinel = [{"area": "Regional", "rule": "SEC", "description": "test",
                     "status": "GREEN", "commentary": "mocked"}]
        with patch("generate_cass_health_check.score_regional_health_check",
                   return_value=sentinel) as mock_reg:
            with patch(_PATCH_REGIONAL, return_value=[]):
                result = score_checks(clean_data)
        mock_reg.assert_called_once()
        assert result == sentinel

    def test_uk_region_uses_uk_scoring(self, clean_data):
        clean_data["region"] = ""  # not in _HC_SLUGS → UK path
        findings = _run(clean_data)
        # UK scoring produces multiple CASS findings
        assert len(findings) >= 6


# ════════════════════════════════════════════════════════════════════
# rag_counts()
# ════════════════════════════════════════════════════════════════════

class TestRagCounts:
    def test_counts_all_statuses(self):
        findings = [
            {"status": "GREEN"}, {"status": "GREEN"},
            {"status": "AMBER"},
            {"status": "RED"}, {"status": "RED"}, {"status": "RED"},
        ]
        c = rag_counts(findings)
        assert c["GREEN"] == 2
        assert c["AMBER"] == 1
        assert c["RED"] == 3

    def test_empty_findings_all_zero(self):
        c = rag_counts([])
        assert c == {"RED": 0, "AMBER": 0, "GREEN": 0}

    def test_all_green_data_all_green(self, clean_data):
        findings = _run(clean_data)
        c = rag_counts(findings)
        assert c["RED"] == 0

    def test_all_findings_have_valid_status(self, clean_data):
        for f in _run(clean_data):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_each_finding_has_required_keys(self, clean_data):
        for f in _run(clean_data):
            assert "area" in f
            assert "rule" in f
            assert "description" in f
            assert "status" in f
            assert "commentary" in f


# ════════════════════════════════════════════════════════════════════
# Edge cases — empty / missing data
# ════════════════════════════════════════════════════════════════════

class TestEdgeCases:
    def test_empty_dict_does_not_crash(self):
        findings = _run({})
        assert isinstance(findings, list)
        for f in findings:
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_all_findings_have_string_commentary(self):
        findings = _run({})
        for f in findings:
            assert isinstance(f["commentary"], str)

    @pytest.mark.parametrize("region", ["north-america", "latin-america",
                                         "asia-pacific", "europe", "africa"])
    def test_known_regional_slugs_trigger_regional_path(self, clean_data, region):
        clean_data["region"] = region
        with patch("generate_cass_health_check.score_regional_health_check",
                   return_value=[]) as mock_reg:
            with patch(_PATCH_REGIONAL, return_value=[]):
                score_checks(clean_data)
        mock_reg.assert_called_once()

    def test_unknown_region_uses_uk_path(self, clean_data):
        clean_data["region"] = "unknown-region-xyz"
        findings = _run(clean_data)
        assert len(findings) >= 6  # UK path runs normally
