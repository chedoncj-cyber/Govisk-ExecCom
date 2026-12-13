"""
Unit tests for tools/generate_threat_intelligence_banking.py

Covers:
  - score_threats() — baseline severity mapping (7 categories)
  - Sanctions elevation for international geographic footprint
  - Crypto elevation for crypto business lines
  - SEVERITY_RAG mapping (HIGH→RED, MEDIUM→AMBER, LOW→GREEN)
  - Edge cases: empty data, empty lists, None values
"""

import sys
from pathlib import Path

import pytest

# ── path setup ───────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

from generate_threat_intelligence_banking import (
    score_threats,
    THREAT_CATEGORIES,
    SEVERITY_RAG,
)


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _find_desc(findings: list, fragment: str) -> dict:
    return next(f for f in findings if fragment.lower() in f["description"].lower())


# ════════════════════════════════════════════════════════════════════
# Baseline — no business lines, UK-only
# ════════════════════════════════════════════════════════════════════

class TestBaselineScoring:
    def test_returns_seven_findings(self):
        findings = score_threats({})
        assert len(findings) == len(THREAT_CATEGORIES)

    def test_all_findings_have_required_keys(self):
        for f in score_threats({}):
            assert "area" in f
            assert "rule" in f
            assert "description" in f
            assert "status" in f
            assert "commentary" in f

    def test_all_statuses_are_valid_rag(self):
        for f in score_threats({}):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_all_findings_area_is_threat_assessment(self):
        for f in score_threats({}):
            assert f["area"] == "Threat Assessment"

    def test_all_findings_rule_is_fca_fcg(self):
        for f in score_threats({}):
            assert f["rule"] == "FCA FCG"

    def test_app_fraud_is_red_by_default(self):
        f = _find_desc(score_threats({}), "Authorised Push Payment")
        assert f["status"] == "RED"

    def test_insider_threat_is_red_by_default(self):
        f = _find_desc(score_threats({}), "Insider Threat")
        assert f["status"] == "RED"

    def test_sanctions_evasion_is_red_by_default(self):
        f = _find_desc(score_threats({}), "Sanctions Evasion")
        assert f["status"] == "RED"

    def test_account_takeover_is_red_by_default(self):
        f = _find_desc(score_threats({}), "Account Takeover")
        assert f["status"] == "RED"

    def test_trade_finance_fraud_is_amber_by_default(self):
        f = _find_desc(score_threats({}), "Trade Finance")
        assert f["status"] == "AMBER"

    def test_crypto_is_amber_by_default(self):
        f = _find_desc(score_threats({}), "Crypto")
        assert f["status"] == "AMBER"

    def test_fca_supervisory_risk_is_amber_by_default(self):
        f = _find_desc(score_threats({}), "FCA Supervisory")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Sanctions elevation — international geographic footprint
# ════════════════════════════════════════════════════════════════════

class TestSanctionsElevation:
    def test_uk_footprint_sanctions_is_red_base(self):
        f = _find_desc(score_threats({"geographic_footprint": "UK"}), "Sanctions")
        assert f["status"] == "RED"

    def test_international_footprint_sanctions_stays_red(self):
        f = _find_desc(score_threats({"geographic_footprint": "International"}), "Sanctions")
        assert f["status"] == "RED"

    def test_international_commentary_extended(self):
        f = _find_desc(score_threats({"geographic_footprint": "International"}), "Sanctions")
        assert "International footprint" in f["commentary"]

    def test_uk_commentary_not_extended(self):
        f = _find_desc(score_threats({"geographic_footprint": "UK"}), "Sanctions")
        assert "International footprint" not in f["commentary"]

    def test_international_case_insensitive(self):
        f = _find_desc(score_threats({"geographic_footprint": "international operations"}), "Sanctions")
        assert "International footprint" in f["commentary"]

    def test_emea_footprint_not_elevated(self):
        f = _find_desc(score_threats({"geographic_footprint": "EMEA"}), "Sanctions")
        # "international" not in "EMEA" → no elevation
        assert "International footprint" not in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Crypto elevation — crypto business lines
# ════════════════════════════════════════════════════════════════════

class TestCryptoElevation:
    def test_no_business_lines_crypto_is_amber(self):
        f = _find_desc(score_threats({}), "Crypto")
        assert f["status"] == "AMBER"

    def test_crypto_business_line_elevates_to_red(self):
        data = {"business_lines": ["Crypto Trading", "Retail Banking"]}
        f = _find_desc(score_threats(data), "Crypto")
        assert f["status"] == "RED"

    def test_crypto_commentary_extended(self):
        data = {"business_lines": ["Crypto Custody"]}
        f = _find_desc(score_threats(data), "Crypto")
        assert "Crypto-related business lines identified" in f["commentary"]

    def test_non_crypto_business_lines_no_elevation(self):
        data = {"business_lines": ["Retail Banking", "Wealth Management"]}
        f = _find_desc(score_threats(data), "Crypto")
        assert f["status"] == "AMBER"
        assert "Crypto-related business lines identified" not in f["commentary"]

    def test_crypto_line_case_insensitive(self):
        data = {"business_lines": ["CRYPTO Exchange"]}
        f = _find_desc(score_threats(data), "Crypto")
        assert f["status"] == "RED"

    def test_empty_business_lines_no_elevation(self):
        data = {"business_lines": []}
        f = _find_desc(score_threats(data), "Crypto")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# SEVERITY_RAG mapping
# ════════════════════════════════════════════════════════════════════

class TestSeverityRagMapping:
    def test_high_maps_to_red(self):
        assert SEVERITY_RAG["HIGH"] == "RED"

    def test_medium_maps_to_amber(self):
        assert SEVERITY_RAG["MEDIUM"] == "AMBER"

    def test_low_maps_to_green(self):
        assert SEVERITY_RAG["LOW"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# Combined elevation — both crypto and international
# ════════════════════════════════════════════════════════════════════

class TestCombinedElevation:
    def test_both_elevations_applied_simultaneously(self):
        data = {
            "geographic_footprint": "International",
            "business_lines": ["Crypto Trading"],
        }
        findings = score_threats(data)
        sanctions_f = _find_desc(findings, "Sanctions")
        crypto_f    = _find_desc(findings, "Crypto")
        assert sanctions_f["status"] == "RED"
        assert "International footprint" in sanctions_f["commentary"]
        assert crypto_f["status"] == "RED"
        assert "Crypto-related business lines identified" in crypto_f["commentary"]

    def test_non_elevated_findings_unchanged(self):
        data = {
            "geographic_footprint": "International",
            "business_lines": ["Crypto Trading"],
        }
        # Insider Threat is always HIGH/RED — not affected by either elevation path
        f = _find_desc(score_threats(data), "Insider Threat")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Edge cases
# ════════════════════════════════════════════════════════════════════

class TestEdgeCases:
    def test_empty_data_returns_seven_findings(self):
        assert len(score_threats({})) == 7

    def test_none_business_lines_handled(self):
        """business_lines defaulting to [] when key is missing."""
        findings = score_threats({"business_lines": None})
        assert len(findings) == 7

    def test_all_findings_have_non_empty_commentary(self):
        for f in score_threats({}):
            assert f["commentary"].strip()

    def test_all_findings_have_non_empty_description(self):
        for f in score_threats({}):
            assert f["description"].strip()

    @pytest.mark.parametrize("cat,expected_status", [
        ("Authorised Push Payment (APP) Fraud",   "RED"),
        ("Trade Finance Fraud",                   "AMBER"),
        ("Insider Threat",                        "RED"),
        ("Sanctions Evasion",                     "RED"),
        ("Crypto-related Financial Crime",        "AMBER"),
        ("Account Takeover / Social Engineering", "RED"),
        ("FCA Supervisory Risk",                  "AMBER"),
    ])
    def test_base_severity_per_category(self, cat, expected_status):
        findings = score_threats({})
        f = next(f for f in findings if f["description"] == cat)
        assert f["status"] == expected_status
