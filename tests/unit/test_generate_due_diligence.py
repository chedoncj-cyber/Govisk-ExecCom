"""
Unit tests for tools/generate_due_diligence.py

Covers:
  - score_checks() — all branches:
      FCA registration (registered / not-required / required / unknown)
      Active FCA ban / prohibition
      Prior regulatory actions
      Criminal convictions
      Sanctions screening (OFSI/OFAC)
      Financial soundness (CCJ / bankruptcy)
      Professional qualifications
      CASS third-party checks (triggered by purpose containing "cass")
  - overall_verdict() — PASS / CONDITIONAL / FAIL logic
  - Edge cases: empty data, None values, case sensitivity
"""

import sys
from pathlib import Path

import pytest

# ── path setup ───────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

from generate_due_diligence import score_checks, overall_verdict


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _find_desc(findings: list, fragment: str) -> dict:
    return next(f for f in findings if fragment.lower() in f["description"].lower())


def _clean_individual() -> dict:
    """All-green individual due diligence — no red flags."""
    return {
        "firm_name": "GovRisk Client Ltd",
        "subject_name": "John Smith",
        "subject_type": "individual",
        "purpose": "senior manager approval",
        "fca_registered": True,
        "fca_frn_or_irn": "ABC123456",
        "active_fca_ban_or_prohibition": False,
        "prior_regulatory_actions": None,
        "criminal_convictions": None,
        "sanctions_match": None,
        "ccjs_or_bankruptcy": None,
        "professional_qualifications_verified": True,
        "fca_registration_required": False,
    }


def _clean_cass() -> dict:
    """All-green CASS third-party due diligence."""
    d = _clean_individual()
    d["purpose"] = "CASS supplier assessment"
    d["supplier_fca_authorised"] = True
    d["written_agreement_in_place"] = True
    return d


# ════════════════════════════════════════════════════════════════════
# FCA Registration
# ════════════════════════════════════════════════════════════════════

class TestFCARegistration:
    def test_registered_true_is_green(self, ):
        d = _clean_individual()
        d["fca_registered"] = True
        f = _find_desc(score_checks(d), "FCA registered")
        assert f["status"] == "GREEN"

    def test_frn_in_commentary(self):
        d = _clean_individual()
        d["fca_registered"] = True
        d["fca_frn_or_irn"] = "987654"
        f = _find_desc(score_checks(d), "FCA registered")
        assert "987654" in f["commentary"]

    def test_not_registered_and_required_is_red(self):
        d = _clean_individual()
        d["fca_registered"] = False
        d["fca_registration_required"] = True
        f = _find_desc(score_checks(d), "FCA registered")
        assert f["status"] == "RED"

    def test_not_registered_and_not_required_is_amber(self):
        d = _clean_individual()
        d["fca_registered"] = False
        d["fca_registration_required"] = False
        f = _find_desc(score_checks(d), "FCA registered")
        assert f["status"] == "AMBER"

    def test_registration_unknown_is_amber(self):
        d = _clean_individual()
        d["fca_registered"] = None
        f = _find_desc(score_checks(d), "FCA registration confirmed")
        assert f["status"] == "AMBER"

    def test_missing_registration_key_is_amber(self):
        d = _clean_individual()
        d.pop("fca_registered", None)
        f = _find_desc(score_checks(d), "FCA registration confirmed")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Active FCA ban / prohibition
# ════════════════════════════════════════════════════════════════════

class TestActiveBan:
    def test_no_ban_is_green(self):
        f = _find_desc(score_checks(_clean_individual()), "prohibition")
        assert f["status"] == "GREEN"

    def test_active_ban_is_red(self):
        d = _clean_individual()
        d["active_fca_ban_or_prohibition"] = True
        f = _find_desc(score_checks(d), "prohibition")
        assert f["status"] == "RED"

    def test_ban_commentary_contains_warning(self):
        d = _clean_individual()
        d["active_fca_ban_or_prohibition"] = True
        f = _find_desc(score_checks(d), "prohibition")
        assert "BAN" in f["commentary"] or "PROHIBITION" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Prior regulatory actions
# ════════════════════════════════════════════════════════════════════

class TestPriorActions:
    def test_no_prior_actions_is_green(self):
        f = _find_desc(score_checks(_clean_individual()), "Prior regulatory actions")
        assert f["status"] == "GREEN"

    def test_prior_action_string_is_amber(self):
        d = _clean_individual()
        d["prior_regulatory_actions"] = "2019 fine for CASS breach"
        f = _find_desc(score_checks(d), "Prior regulatory actions")
        assert f["status"] == "AMBER"

    def test_prior_action_detail_in_commentary(self):
        d = _clean_individual()
        d["prior_regulatory_actions"] = "2019 fine"
        f = _find_desc(score_checks(d), "Prior regulatory actions")
        assert "2019 fine" in f["commentary"]

    def test_prior_actions_false_is_green(self):
        d = _clean_individual()
        d["prior_regulatory_actions"] = False
        f = _find_desc(score_checks(d), "Prior regulatory actions")
        assert f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# Criminal convictions
# ════════════════════════════════════════════════════════════════════

class TestCriminalConvictions:
    def test_no_convictions_is_green(self):
        f = _find_desc(score_checks(_clean_individual()), "Criminal convictions")
        assert f["status"] == "GREEN"

    def test_conviction_is_red(self):
        d = _clean_individual()
        d["criminal_convictions"] = "Fraud 2015"
        f = _find_desc(score_checks(d), "Criminal convictions")
        assert f["status"] == "RED"

    def test_conviction_detail_in_commentary(self):
        d = _clean_individual()
        d["criminal_convictions"] = "Insider trading conviction"
        f = _find_desc(score_checks(d), "Criminal convictions")
        assert "Insider trading conviction" in f["commentary"]

    def test_missing_key_is_green(self):
        d = _clean_individual()
        d.pop("criminal_convictions", None)
        f = _find_desc(score_checks(d), "Criminal convictions")
        assert f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# Sanctions screening
# ════════════════════════════════════════════════════════════════════

class TestSanctionsScreening:
    def test_no_match_is_green(self):
        f = _find_desc(score_checks(_clean_individual()), "OFSI/OFAC")
        assert f["status"] == "GREEN"

    def test_sanctions_match_is_red(self):
        d = _clean_individual()
        d["sanctions_match"] = "OFSI Consolidated List — Acme Corp"
        f = _find_desc(score_checks(d), "OFSI/OFAC")
        assert f["status"] == "RED"

    def test_sanctions_match_detail_in_commentary(self):
        d = _clean_individual()
        d["sanctions_match"] = "OFSI match: entity123"
        f = _find_desc(score_checks(d), "OFSI/OFAC")
        assert "OFSI match: entity123" in f["commentary"]

    def test_missing_key_is_green(self):
        d = _clean_individual()
        d.pop("sanctions_match", None)
        f = _find_desc(score_checks(d), "OFSI/OFAC")
        assert f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# Financial soundness
# ════════════════════════════════════════════════════════════════════

class TestFinancialSoundness:
    def test_no_ccj_is_green(self):
        f = _find_desc(score_checks(_clean_individual()), "CCJ")
        assert f["status"] == "GREEN"

    def test_ccj_is_red(self):
        d = _clean_individual()
        d["ccjs_or_bankruptcy"] = "CCJ awarded 2022 — £50,000"
        f = _find_desc(score_checks(d), "CCJ")
        assert f["status"] == "RED"

    def test_ccj_detail_in_commentary(self):
        d = _clean_individual()
        d["ccjs_or_bankruptcy"] = "Bankruptcy order 2020"
        f = _find_desc(score_checks(d), "CCJ")
        assert "Bankruptcy order 2020" in f["commentary"]

    def test_missing_key_is_green(self):
        d = _clean_individual()
        d.pop("ccjs_or_bankruptcy", None)
        f = _find_desc(score_checks(d), "CCJ")
        assert f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# Professional qualifications
# ════════════════════════════════════════════════════════════════════

class TestProfessionalQualifications:
    def test_verified_true_is_green(self):
        f = _find_desc(score_checks(_clean_individual()), "qualifications")
        assert f["status"] == "GREEN"

    def test_not_verified_is_amber(self):
        d = _clean_individual()
        d["professional_qualifications_verified"] = False
        f = _find_desc(score_checks(d), "qualifications")
        assert f["status"] == "AMBER"

    def test_missing_key_is_amber(self):
        d = _clean_individual()
        d.pop("professional_qualifications_verified", None)
        f = _find_desc(score_checks(d), "qualifications")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# CASS third-party checks (purpose must contain "cass")
# ════════════════════════════════════════════════════════════════════

class TestCassThirdParty:
    def test_cass_purpose_adds_two_cass_findings(self):
        findings = score_checks(_clean_cass())
        cass_f = [f for f in findings if f["area"] == "CASS Third-Party"]
        assert len(cass_f) == 2

    def test_non_cass_purpose_no_cass_findings(self):
        d = _clean_individual()
        d["purpose"] = "senior manager approval"
        findings = score_checks(d)
        cass_f = [f for f in findings if f["area"] == "CASS Third-Party"]
        assert len(cass_f) == 0

    def test_cass_purpose_case_insensitive(self):
        d = _clean_cass()
        d["purpose"] = "CASS SUPPLIER CHECK"
        findings = score_checks(d)
        cass_f = [f for f in findings if f["area"] == "CASS Third-Party"]
        assert len(cass_f) == 2

    def test_supplier_fca_authorised_is_green(self):
        f = _find_desc(score_checks(_clean_cass()), "CASS supplier is FCA authorised")
        assert f["status"] == "GREEN"

    def test_supplier_not_authorised_is_red(self):
        d = _clean_cass()
        d["supplier_fca_authorised"] = False
        f = _find_desc(score_checks(d), "CASS supplier is FCA authorised")
        assert f["status"] == "RED"

    def test_written_agreement_in_place_is_green(self):
        f = _find_desc(score_checks(_clean_cass()), "Written agreement")
        assert f["status"] == "GREEN"

    def test_no_written_agreement_is_red(self):
        d = _clean_cass()
        d["written_agreement_in_place"] = False
        f = _find_desc(score_checks(d), "Written agreement")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# overall_verdict()
# ════════════════════════════════════════════════════════════════════

class TestOverallVerdict:
    def test_all_green_returns_pass(self):
        findings = [{"status": "GREEN"}] * 5
        assert overall_verdict(findings).startswith("PASS")

    def test_any_amber_returns_conditional(self):
        findings = [{"status": "GREEN"}, {"status": "AMBER"}]
        assert overall_verdict(findings).startswith("CONDITIONAL")

    def test_any_red_returns_fail(self):
        findings = [{"status": "GREEN"}, {"status": "RED"}]
        assert overall_verdict(findings).startswith("FAIL")

    def test_red_overrides_amber(self):
        findings = [{"status": "AMBER"}, {"status": "RED"}, {"status": "GREEN"}]
        assert overall_verdict(findings).startswith("FAIL")

    def test_pass_on_clean_individual(self):
        verdict = overall_verdict(score_checks(_clean_individual()))
        assert verdict.startswith("PASS")

    def test_fail_on_sanctioned_subject(self):
        d = _clean_individual()
        d["sanctions_match"] = "OFSI match"
        verdict = overall_verdict(score_checks(d))
        assert verdict.startswith("FAIL")

    def test_conditional_on_unverified_quals(self):
        d = _clean_individual()
        d["professional_qualifications_verified"] = False
        verdict = overall_verdict(score_checks(d))
        assert verdict.startswith("CONDITIONAL")


# ════════════════════════════════════════════════════════════════════
# Overall structure
# ════════════════════════════════════════════════════════════════════

class TestOverallStructure:
    def test_individual_non_cass_has_seven_findings(self):
        assert len(score_checks(_clean_individual())) == 7

    def test_cass_purpose_adds_two_findings(self):
        assert len(score_checks(_clean_cass())) == 9

    def test_all_findings_have_required_keys(self):
        for f in score_checks(_clean_cass()):
            assert all(k in f for k in ("area", "rule", "description", "status", "commentary"))

    def test_all_statuses_are_valid(self):
        for f in score_checks(_clean_individual()):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_empty_dict_does_not_crash(self):
        findings = score_checks({})
        assert isinstance(findings, list)
        assert len(findings) >= 7

    def test_empty_dict_all_statuses_valid(self):
        for f in score_checks({}):
            assert f["status"] in ("RED", "AMBER", "GREEN")
