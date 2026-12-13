"""
Unit tests for tools/generate_cass_resolution_pack.py

Covers score_checks() — all branches:
  CRP document exists
  48-hour accessibility (True=GREEN, False=RED, None=AMBER)
  Named responsible individual
  CRP contents — 4 items (client_asset_schedule + ack_letters = RED when missing;
                            recon_records + system_creds = AMBER when missing)
  Annual review (≤365d GREEN, >365d RED, missing RED)
  CRP tested (True=GREEN, False=AMBER)
  Secure off-site storage (True=GREEN, False=AMBER)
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

_PATCH_REGIONAL = "generate_cass_resolution_pack.score_regional_client_money"

from generate_cass_resolution_pack import score_checks


# ════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════

def _run(data: dict) -> list:
    with patch(_PATCH_REGIONAL, return_value=[]):
        return score_checks(data)


def _find_desc(findings: list, fragment: str) -> dict:
    return next(f for f in findings if fragment.lower() in f["description"].lower())


def _clean() -> dict:
    today = date.today()
    return {
        "firm_name": "Test Bank",
        "crp_document_exists": True,
        "crp_accessible_48hrs": True,
        "crp_responsible_individual": "John Smith",
        "client_asset_schedule": True,
        "acknowledgement_letters": True,
        "reconciliation_records": True,
        "system_access_credentials": True,
        "crp_last_review_date": (today - timedelta(days=90)).strftime("%Y-%m-%d"),
        "crp_tested": True,
        "crp_last_test_date": (today - timedelta(days=30)).strftime("%Y-%m-%d"),
        "crp_secure_offsite_storage": True,
    }


# ════════════════════════════════════════════════════════════════════
# CRP existence
# ════════════════════════════════════════════════════════════════════

class TestCRPExistence:
    def test_exists_is_green(self):
        f = _find_desc(_run(_clean()), "Formal CRP document exists")
        assert f["status"] == "GREEN"

    def test_missing_is_red(self):
        d = _clean(); d["crp_document_exists"] = False
        f = _find_desc(_run(d), "Formal CRP document exists")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# 48-hour accessibility
# ════════════════════════════════════════════════════════════════════

class TestAccessibility:
    def test_accessible_is_green(self):
        f = _find_desc(_run(_clean()), "accessible within 48 hours")
        assert f["status"] == "GREEN"

    def test_not_accessible_is_red(self):
        d = _clean(); d["crp_accessible_48hrs"] = False
        f = _find_desc(_run(d), "accessible within 48 hours")
        assert f["status"] == "RED"

    def test_unknown_is_amber(self):
        d = _clean(); d["crp_accessible_48hrs"] = None
        f = _find_desc(_run(d), "accessible within 48 hours")
        assert f["status"] == "AMBER"

    def test_missing_key_is_amber(self):
        d = _clean(); d.pop("crp_accessible_48hrs", None)
        f = _find_desc(_run(d), "accessible within 48 hours")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Named responsible individual
# ════════════════════════════════════════════════════════════════════

class TestResponsibleIndividual:
    def test_named_is_green(self):
        f = _find_desc(_run(_clean()), "Named individual responsible")
        assert f["status"] == "GREEN"

    def test_no_name_is_amber(self):
        d = _clean(); d["crp_responsible_individual"] = None
        f = _find_desc(_run(d), "Named individual responsible")
        assert f["status"] == "AMBER"

    def test_name_in_commentary(self):
        d = _clean(); d["crp_responsible_individual"] = "Alice Jones"
        f = _find_desc(_run(d), "Named individual responsible")
        assert "Alice Jones" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# CRP contents
# ════════════════════════════════════════════════════════════════════

class TestCRPContents:
    def test_all_contents_present_is_green(self):
        findings = _run(_clean())
        content_findings = [f for f in findings if f["area"] == "CRP Contents"]
        for f in content_findings:
            assert f["status"] == "GREEN"

    def test_client_asset_schedule_missing_is_red(self):
        d = _clean(); d["client_asset_schedule"] = False
        f = _find_desc(_run(d), "Client asset schedule included")
        assert f["status"] == "RED"

    def test_acknowledgement_letters_missing_is_red(self):
        d = _clean(); d["acknowledgement_letters"] = False
        f = _find_desc(_run(d), "Acknowledgement letters included")
        assert f["status"] == "RED"

    def test_reconciliation_records_missing_is_amber(self):
        d = _clean(); d["reconciliation_records"] = False
        f = _find_desc(_run(d), "Reconciliation records included")
        assert f["status"] == "AMBER"

    def test_system_access_credentials_missing_is_amber(self):
        d = _clean(); d["system_access_credentials"] = False
        f = _find_desc(_run(d), "System access credentials included")
        assert f["status"] == "AMBER"


# ════════════════════════════════════════════════════════════════════
# Annual review
# ════════════════════════════════════════════════════════════════════

class TestAnnualReview:
    def test_recent_review_is_green(self):
        f = _find_desc(_run(_clean()), "CRP reviewed in last 12 months")
        assert f["status"] == "GREEN"

    def test_overdue_review_is_red(self):
        d = _clean()
        d["crp_last_review_date"] = (date.today() - timedelta(days=400)).strftime("%Y-%m-%d")
        f = _find_desc(_run(d), "CRP reviewed in last 12 months")
        assert f["status"] == "RED"

    def test_missing_review_is_red(self):
        d = _clean(); d.pop("crp_last_review_date", None)
        f = _find_desc(_run(d), "CRP reviewed in last 12 months")
        assert f["status"] == "RED"


# ════════════════════════════════════════════════════════════════════
# CRP testing
# ════════════════════════════════════════════════════════════════════

class TestCRPTesting:
    def test_tested_is_green(self):
        f = _find_desc(_run(_clean()), "CRP dry-run tested")
        assert f["status"] == "GREEN"

    def test_not_tested_is_amber(self):
        d = _clean(); d["crp_tested"] = False
        f = _find_desc(_run(d), "CRP dry-run tested")
        assert f["status"] == "AMBER"

    def test_last_test_date_in_commentary(self):
        d = _clean(); d["crp_last_test_date"] = "2026-10-01"
        f = _find_desc(_run(d), "CRP dry-run tested")
        assert "2026-10-01" in f["commentary"]


# ════════════════════════════════════════════════════════════════════
# Secure storage
# ════════════════════════════════════════════════════════════════════

class TestSecureStorage:
    def test_secure_storage_is_green(self):
        f = _find_desc(_run(_clean()), "Secure and off-site")
        assert f["status"] == "GREEN"

    def test_no_secure_storage_is_amber(self):
        d = _clean(); d["crp_secure_offsite_storage"] = False
        f = _find_desc(_run(d), "Secure and off-site")
        assert f["status"] == "AMBER"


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

    def test_full_pass_scenario(self):
        for f in _run(_clean()):
            assert f["status"] == "GREEN", f"{f['description']} should be GREEN"

    def test_empty_dict_does_not_crash(self):
        findings = _run({})
        assert isinstance(findings, list)
        assert len(findings) >= 7
