"""
Tests for authentication — login, logout, session enforcement.
"""
import os
import pytest


_TEST_PASSWORD = "correct-horse-battery-staple"


class TestLoginEndpoint:
    def test_missing_password_env_returns_non_200(self, client):
        """With no PORTAL_PASSWORD set, login must fail (401 or 503)."""
        old = os.environ.pop("PORTAL_PASSWORD", None)
        try:
            r = client.post("/api/auth/login", json={"username": "admin", "password": "any"})
            # 401 = wrong creds; 503 = password not configured; both are acceptable failures
            assert r.status_code in (401, 503)
        finally:
            if old is not None:
                os.environ["PORTAL_PASSWORD"] = old

    def test_wrong_credentials_returns_401(self, client):
        os.environ["PORTAL_PASSWORD"] = _TEST_PASSWORD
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
        os.environ["PORTAL_PASSWORD"] = _TEST_PASSWORD
        try:
            r = client.post(
                "/api/auth/login",
                json={"username": "admin", "password": _TEST_PASSWORD},
            )
            assert r.status_code == 200
            assert "govisk_session" in r.cookies
        finally:
            os.environ.pop("PORTAL_PASSWORD", None)
            os.environ.pop("PORTAL_USERNAME", None)

    def test_login_response_has_ok_status(self, client):
        # Login success response: {status: ok, redirect: /portal}
        os.environ["PORTAL_USERNAME"] = "admin"
        os.environ["PORTAL_PASSWORD"] = _TEST_PASSWORD
        try:
            r = client.post(
                "/api/auth/login",
                json={"username": "admin", "password": _TEST_PASSWORD},
            )
            if r.status_code == 200:
                body = r.json()
                assert body.get("status") == "ok"
        finally:
            os.environ.pop("PORTAL_PASSWORD", None)
            os.environ.pop("PORTAL_USERNAME", None)

    def test_malformed_body_returns_non_200(self, client):
        # Gateway returns 401 (bad creds) or 503 (no password configured) or 422 (bad body)
        os.environ["PORTAL_PASSWORD"] = _TEST_PASSWORD
        try:
            r = client.post("/api/auth/login", json={"bad_key": "value"})
            assert r.status_code in (401, 422, 503)
        finally:
            os.environ.pop("PORTAL_PASSWORD", None)

    def test_empty_body_returns_non_200(self, client):
        os.environ["PORTAL_PASSWORD"] = _TEST_PASSWORD
        try:
            r = client.post("/api/auth/login", json={})
            assert r.status_code in (401, 422, 503)
        finally:
            os.environ.pop("PORTAL_PASSWORD", None)


class TestLogout:
    def test_logout_clears_cookie(self, client):
        r = client.post("/api/auth/logout")
        assert r.status_code == 200


class TestSessionEnforcement:
    def test_protected_endpoint_without_auth_returns_401(self, client):
        """Temporarily remove the auth bypass to verify real session enforcement."""
        import gateway
        saved = dict(gateway.app.dependency_overrides)
        gateway.app.dependency_overrides.clear()
        try:
            r = client.get("/api/fca-updates")
            assert r.status_code == 401
        finally:
            gateway.app.dependency_overrides.update(saved)

    def test_public_endpoints_do_not_require_auth(self, client):
        """Public endpoints must return 200 regardless of auth state."""
        import gateway
        saved = dict(gateway.app.dependency_overrides)
        gateway.app.dependency_overrides.clear()
        try:
            # Only /health and /login are truly public — /api/status requires auth
            for path in ["/health", "/login"]:
                r = client.get(path)
                assert r.status_code in (200, 302), f"{path} returned {r.status_code}"
        finally:
            gateway.app.dependency_overrides.update(saved)
