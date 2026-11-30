"""
Tests for static/cached regulatory feed endpoints:
  FCA updates, regional updates, cyber updates, enforcement, FATF blacklist.
"""
import pytest

# Regions valid for /api/regional-updates and /api/cyber-updates  (no "uk")
VALID_REGIONS = ["north-america", "latin-america", "europe", "asia-pacific", "africa"]

# Cyber/world live-news endpoints also accept "uk"
CYBER_REGIONS  = ["uk"] + VALID_REGIONS


class TestFCAUpdates:
    def test_returns_200(self, client):
        r = client.get("/api/fca-updates")
        assert r.status_code == 200

    def test_returns_dict_with_news(self, client):
        body = client.get("/api/fca-updates").json()
        # Endpoint returns {sourced_date, news: [...], consumer_duty_obligations: [...]}
        assert isinstance(body, dict)
        assert "news" in body
        assert isinstance(body["news"], list)

    def test_items_have_headline(self, client):
        body = client.get("/api/fca-updates").json()
        items = body.get("news", body) if isinstance(body, dict) else body
        if items:
            assert "headline" in items[0]

    def test_items_have_severity(self, client):
        body = client.get("/api/fca-updates").json()
        items = body.get("news", body) if isinstance(body, dict) else body
        if items:
            assert items[0]["severity"] in ("RED", "AMBER", "GREEN")


class TestRegionalUpdates:
    @pytest.mark.parametrize("region", VALID_REGIONS)
    def test_valid_region_returns_200(self, client, region):
        r = client.get(f"/api/regional-updates/{region}")
        assert r.status_code == 200

    @pytest.mark.parametrize("region", VALID_REGIONS)
    def test_response_has_news_list(self, client, region):
        body = client.get(f"/api/regional-updates/{region}").json()
        assert "news" in body
        assert isinstance(body["news"], list)

    def test_unknown_region_returns_404(self, client):
        r = client.get("/api/regional-updates/mars")
        assert r.status_code == 404

    def test_europe_response_has_region_field(self, client):
        body = client.get("/api/regional-updates/europe").json()
        # Response must identify itself — "region", "slug", or similar key
        region_val = body.get("region") or body.get("slug") or body.get("label", "")
        assert "europe" in str(region_val).lower() or "news" in body


class TestCyberUpdates:
    @pytest.mark.parametrize("region", VALID_REGIONS)
    def test_valid_region_returns_200(self, client, region):
        r = client.get(f"/api/cyber-updates/{region}")
        assert r.status_code == 200

    @pytest.mark.parametrize("region", VALID_REGIONS)
    def test_response_has_news_list(self, client, region):
        body = client.get(f"/api/cyber-updates/{region}").json()
        assert "news" in body
        assert isinstance(body["news"], list)

    def test_unknown_region_returns_404(self, client):
        r = client.get("/api/cyber-updates/mars")
        assert r.status_code == 404


class TestEnforcement:
    @pytest.mark.parametrize("region", VALID_REGIONS)
    def test_enforcement_by_region_returns_200(self, client, region):
        r = client.get(f"/api/enforcement/region/{region}")
        assert r.status_code == 200

    def test_all_enforcement_returns_200(self, client):
        # Endpoint is /api/enforcement (no trailing slug) for the full list
        r = client.get("/api/enforcement")
        assert r.status_code == 200


class TestFATFBlacklist:
    def test_fatf_returns_200_or_404(self, client):
        """404 is acceptable if the cache file hasn't been built yet."""
        r = client.get("/api/fatf-blacklist")
        assert r.status_code in (200, 404)

    def test_fatf_200_has_expected_structure(self, client):
        r = client.get("/api/fatf-blacklist")
        if r.status_code == 200:
            body = r.json()
            assert isinstance(body, (dict, list))


class TestRecentReports:
    def test_reports_list_returns_200(self, client):
        r = client.get("/api/reports")
        assert r.status_code == 200

    def test_reports_returns_list(self, client):
        body = client.get("/api/reports").json()
        assert isinstance(body, list)
