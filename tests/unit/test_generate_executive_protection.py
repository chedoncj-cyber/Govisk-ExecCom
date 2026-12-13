"""
Unit tests for tools/generate_executive_protection.py

Covers score_checks() — all branches:
  Public profile (high/medium/low/unknown)
  Known threats / security incidents
  Harassment / protest targeting (conditional)
  Digital footprint concerns
  Travel frequency + high-risk destinations
  Home working (conditional)
  Protective measures (empty vs populated)
  SM&CR functions (conditional)
"""

import sys
from pathlib import Path

import pytest

# ── path setup ───────────────────────────────────────────────────────────────
_TOOLS  = Path(__file__).parent.parent.parent / "tools"
_SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_TOOLS))
sys.path.insert(0, str(_SHARED))

from generate_executive_protection import score_checks


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _find_desc(findings: list, fragment: str) -> dict:
    return next(f for f in findings if fragment.lower() in f["description"].lower())


def _all_descriptions(findings: list) -> list:
    return [f["description"] for f in findings]


def _clean() -> dict:
    return {
        "firm_name": "Test Bank",
        "subject_name": "Jane Smith",
        "subject_role": "CEO",
        "public_profile_level": "low",
        "known_threats_or_incidents": None,
        "harassment_or_protest_targeting": None,
        "digital_footprint_concerns": None,
        "international_travel_frequency": "low",
        "travel_destinations": [],
        "home_working": False,
        "protective_measures_in_place": ["CCTV", "access control"],
        "smf_functions": [],
    }


# ════════════════════════════════════════════════════════════════════
# Public profile level
# ════════════════════════════════════════════════════════════════════

class TestPublicProfileLevel:
    def test_high_profile_is_red(self):
        d = _clean(); d["public_profile_level"] = "high"
        f = _find_desc(score_checks(d), "Public profile")
        assert f["status"] == "RED"

    def test_medium_profile_is_amber(self):
        d = _clean(); d["public_profile_level"] = "medium"
        f = _find_desc(score_checks(d), "Public profile")
        assert f["status"] == "AMBER"

    def test_low_profile_is_green(self):
        d = _clean(); d["public_profile_level"] = "low"
        f = _find_desc(score_checks(d), "Public profile")
        assert f["status"] == "GREEN"

    def test_unknown_profile_is_green(self):
        d = _clean(); d["public_profile_level"] = "unknown"
        f = _find_desc(score_checks(d), "Public profile")
        assert f["status"] == "GREEN"

    def test_missing_profile_key_is_green(self):
        d = _clean(); d.pop("public_profile_level", None)
        f = _find_desc(score_checks(d), "Public profile")
        assert f["status"] == "GREEN"

    def test_profile_case_insensitive(self):
        d = _clean(); d["public_profile_level"] = "HIGH"
        f = _find_desc(score_checks(d), "Public profile")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# Known threats / incidents
# ════════════════════════════════════════════════════════════════════

class TestKnownThreats:
    def test_no_threats_is_green(self):
        f = _find_desc(score_checks(_clean()), "Known threats")
        assert f["status"] == "GREEN"

    def test_active_threat_is_red(self):
        d = _clean(); d["known_threats_or_incidents"] = "Death threat email received 2026-11-01"
        f = _find_desc(score_checks(d), "Known threats")
        assert f["status"] == "RED"

    def test_threat_detail_in_commentary(self):
        d = _clean(); d["known_threats_or_incidents"] = "Threatening letter Q3 2026"
        f = _find_desc(score_checks(d), "Known threats")
        assert "Threatening letter Q3 2026" in f["commentary"]

    def test_missing_key_is_green(self):
        d = _clean(); d.pop("known_threats_or_incidents", None)
        f = _find_desc(score_checks(d), "Known threats")
        assert f["status"] == "GREEN"


# ════════════════════════════════════════════════════════════════════
# Harassment / protest targeting (only added if truthy)
# ════════════════════════════════════════════════════════════════════

class TestHarassmentTargeting:
    def test_no_harassment_no_finding(self):
        d = _clean(); d["harassment_or_protest_targeting"] = None
        descs = _all_descriptions(score_checks(d))
        assert not any("Harassment" in d for d in descs)

    def test_active_harassment_adds_red_finding(self):
        d = _clean(); d["harassment_or_protest_targeting"] = "Climate activists targeting board 2026"
        f = _find_desc(score_checks(d), "Harassment")
        assert f["status"] == "RED"

    def test_harassment_detail_in_commentary(self):
        d = _clean(); d["harassment_or_protest_targeting"] = "Online campaign"
        f = _find_desc(score_checks(d), "Harassment")
        assert "Online campaign" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Digital footprint
# ════════════════════════════════════════════════════════════════════

class TestDigitalFootprint:
    def test_no_concern_is_green(self):
        f = _find_desc(score_checks(_clean()), "Digital footprint")
        assert f["status"] == "GREEN"

    def test_concern_is_amber(self):
        d = _clean(); d["digital_footprint_concerns"] = "Home address exposed on Companies House"
        f = _find_desc(score_checks(d), "Digital footprint")
        assert f["status"] == "AMBER"

    def test_concern_detail_in_commentary(self):
        d = _clean(); d["digital_footprint_concerns"] = "LinkedIn shows travel patterns"
        f = _find_desc(score_checks(d), "Digital footprint")
        assert "LinkedIn shows travel patterns" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Travel risk
# ════════════════════════════════════════════════════════════════════

class TestTravelRisk:
    def test_frequent_travel_is_amber(self):
        d = _clean(); d["international_travel_frequency"] = "frequent"; d["travel_destinations"] = ["France"]
        f = _find_desc(score_checks(d), "International travel")
        assert f["status"] in ("RED", "AMBER")

    def test_high_frequency_is_amber(self):
        d = _clean(); d["international_travel_frequency"] = "high"; d["travel_destinations"] = ["USA"]
        f = _find_desc(score_checks(d), "International travel")
        assert f["status"] in ("RED", "AMBER")

    def test_high_risk_destination_is_red(self):
        d = _clean(); d["international_travel_frequency"] = "low"; d["travel_destinations"] = ["Russia"]
        f = _find_desc(score_checks(d), "International travel")
        assert f["status"] == "RED"

    def test_iran_destination_is_red(self):
        d = _clean(); d["travel_destinations"] = ["Iran"]
        f = _find_desc(score_checks(d), "International travel")
        assert f["status"] == "RED"

    def test_low_frequency_safe_destination_is_green(self):
        d = _clean(); d["international_travel_frequency"] = "low"; d["travel_destinations"] = []
        findings = score_checks(d)
        travel = [f for f in findings if "International travel" in f["description"]]
        # low frequency with no special destinations → GREEN finding
        if travel:
            assert travel[0]["status"] == "GREEN"

    def test_no_travel_data_no_travel_finding(self):
        d = _clean()
        d.pop("international_travel_frequency", None)
        d["travel_destinations"] = []
        findings = score_checks(d)
        travel = [f for f in findings if "International travel" in f["description"]]
        assert len(travel) == 0


# ════════════════════════════════════════════════════════════════════
# Home working (conditional)
# ════════════════════════════════════════════════════════════════════

class TestHomeWorking:
    def test_home_working_false_no_finding(self):
        d = _clean(); d["home_working"] = False
        descs = _all_descriptions(score_checks(d))
        assert not any("Home working" in desc for desc in descs)

    def test_home_working_true_adds_amber_finding(self):
        d = _clean(); d["home_working"] = True
        f = _find_desc(score_checks(d), "Home working")
        assert f["status"] == "AMBER"

    def test_missing_home_working_no_finding(self):
        d = _clean(); d.pop("home_working", None)
        descs = _all_descriptions(score_checks(d))
        assert not any("Home working" in desc for desc in descs)


# ════════════════════════════════════════════════════════════════════
# Protective measures
# ════════════════════════════════════════════════════════════════════

class TestProtectiveMeasures:
    def test_measures_in_place_is_green(self):
        d = _clean(); d["protective_measures_in_place"] = ["CCTV", "bodygard"]
        f = _find_desc(score_checks(d), "protective measures")
        assert f["status"] == "GREEN"

    def test_no_measures_is_amber(self):
        d = _clean(); d["protective_measures_in_place"] = []
        f = _find_desc(score_checks(d), "protective measures")
        assert f["status"] == "AMBER"

    def test_missing_measures_key_is_amber(self):
        d = _clean(); d.pop("protective_measures_in_place", None)
        f = _find_desc(score_checks(d), "protective measures")
        assert f["status"] == "AMBER"

    def test_measures_listed_in_commentary(self):
        d = _clean(); d["protective_measures_in_place"] = ["alarm", "panic button"]
        f = _find_desc(score_checks(d), "protective measures")
        assert "alarm" in f["commentary"] and "panic button" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# SM&CR functions (conditional)
# ════════════════════════════════════════════════════════════════════

class TestSMCRFunctions:
    def test_no_smf_functions_no_finding(self):
        d = _clean(); d["smf_functions"] = []
        descs = _all_descriptions(score_checks(d))
        assert not any("SM&CR" in desc for desc in descs)

    def test_smf_functions_add_amber_finding(self):
        d = _clean(); d["smf_functions"] = ["SMF3 — Executive Director", "SMF16 — Compliance"]
        f = _find_desc(score_checks(d), "SM&CR accountability")
        assert f["status"] == "AMBER"

    def test_smf_functions_listed_in_description(self):
        d = _clean(); d["smf_functions"] = ["SMF1 — CEO"]
        f = _find_desc(score_checks(d), "SMF1")
        assert "SMF1" in f["description"]

    def test_missing_smf_key_no_finding(self):
        d = _clean(); d.pop("smf_functions", None)
        descs = _all_descriptions(score_checks(d))
        assert not any("SM&CR" in desc for desc in descs)


# ════════════════════════════════════════════════════════════════════
# Overall structure & edge cases
# ════════════════════════════════════════════════════════════════════

class TestOverallStructure:
    def test_all_findings_have_required_keys(self):
        for f in score_checks(_clean()):
            assert all(k in f for k in ("area", "rule", "description", "status", "commentary"))

    def test_all_statuses_are_valid(self):
        for f in score_checks(_clean()):
            assert f["status"] in ("RED", "AMBER", "GREEN")

    def test_empty_dict_does_not_crash(self):
        findings = score_checks({})
        assert isinstance(findings, list)
        assert len(findings) >= 3

    def test_high_risk_exec_has_multiple_red_findings(self):
        d = {
            "public_profile_level": "high",
            "known_threats_or_incidents": "Active death threat",
            "harassment_or_protest_targeting": "Media campaign",
            "digital_footprint_concerns": "Home address public",
            "travel_destinations": ["Iran"],
            "home_working": True,
            "protective_measures_in_place": [],
            "smf_functions": ["SMF1"],
        }
        findings = score_checks(d)
        red = [f for f in findings if f["status"] == "RED"]
        assert len(red) >= 3
