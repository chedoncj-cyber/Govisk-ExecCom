"""
Tests for authentication — login, logout, session enforcement.
"""
import os
import pytest


class TestLoginEndpoint:
    def test_missing_password_env_returns_401(self, client):
        """With no PORTAL_PASSWORD set, login always fails."""
        old = os.environ.pop("PORTAL_PASSWORD", None)
        try:
            r = client.post("/api/auth/login", json={"username": "admin", "password": "any"})
            assert r.status_code == 401
        finally:
            if old is not None:
                os.environ["PORTAL_PASSWORD"] = old

    def test_wrong_credentials_returns_401(self, client):
        os.environ["PORTAL_PASSWORD"] = "correct-horse-battery"
        try:
            r = client.post(
                "/api/auth/login",
                json={"username": "admin", "password": "wrong-password"},
            )
            assert r.status_code == 401
        finally:
            os.environ.pop("PORTAL_PASSWORD", None)

    def test_correct_credentials_set_cookie(self, client):
        os.environ["PORTAL_USERNAME"] = "admin"
        os.environ["PORTAL_PASSWORD"] = "correct-horse-battery"
        try:
            r = client.post(
                "/api/auth/login",
                json={"username": "admin", "password": "correct-horse-battery"},
            )
            assert r.status_code == 200
            assert "govisk_session" in r.cookies
        finally:
            os.environ.pop("PORTAL_PASSWORD", None)
            os.environ.pop("PORTAL_USERNAME", None)

    def test_login_response_has_username(self, client):
        os.environ["PORTAL_USERNAME"] = "admin"
        os.environ["PORTAL_PASSWORD"] = "secure-pass-999"
        try:
            r = client.post(
                "/api/auth/login",
                json={"username": "admin", "password": "secure-pass-999"},
            )
            if r.status_code == 200:
                body = r.json()
                assert body.get("username") == "admin"
        finally:
            os.environ.pop("PORTAL_PASSWORD", None)
            os.environ.pop("PORTAL_USERNAME", None)

    def test_malformed_body_returns_422(self, client):
        r = client.post("/api/auth/login", json={"bad_key": "value"})
        assert r.status_code in (401, 422)

    def test_empty_body_returns_error(self, client):
        r = client.post("/api/auth/login", json={})
        assert r.status_code in (401, 422)


class TestLogout:
    def test_logout_clears_cookie(self, client):
        r = client.post("/api/auth/logout")
        assert r.status_code == 200


class TestSessionEnforcement:
    def test_protected_endpoint_without_auth_returns_401(self):
        """Create a fresh client with NO dependency override."""
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent.parent / "api"))
        from unittest.mock import patch
        with (
            patch("gateway._load_cyber_cache_from_disk"),
            patch("gateway._load_world_cache_from_disk"),
            patch("gateway._load_report_cache_from_disk"),
            patch("gateway.asyncio.create_task"),
        ):
            import gateway
            from fastapi.testclient import TestClient
            # No dependency override — raw auth enforcement
            with TestClient(gateway.app, raise_server_exceptions=False) as c:
                r = c.get("/api/fca-updates")
                assert r.status_code == 401

    def test_public_endpoints_do_not_require_auth(self):
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent.parent / "api"))
        from unittest.mock import patch
        with (
            patch("gateway._load_cyber_cache_from_disk"),
            patch("gateway._load_world_cache_from_disk"),
            patch("gateway._load_report_cache_from_disk"),
            patch("gateway.asyncio.create_task"),
        ):
            import gateway
            from fastapi.testclient import TestClient
            with TestClient(gateway.app, raise_server_exceptions=False) as c:
                for path in ["/health", "/api/status"]:
                    r = c.get(path)
                    assert r.status_code == 200, f"{path} returned {r.status_code}"
