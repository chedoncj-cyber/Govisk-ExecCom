"""
Country Intelligence Engine — GovRisk ExecCom v4

Provides per-country intelligence aggregation across 12 categories:
  investment, crime, GDP, technology, health, minerals, food,
  education, politics, currency, media, infrastructure

Uses the Multi-Provider Routing Layer (provider_router.py) with:
  - Parallel search across all configured providers (Perplexity, Tavily,
    Brave, Exa, Newsdata, GNews, GDELT)
  - Data Caucus RAG rating (all synthesis providers vote)
  - Country-level drill-down from region cards

GDPR/SOC2: No China-based providers. All data EU/US hosted.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

log = logging.getLogger("country_intelligence")

# ── Region → Countries mapping ────────────────────────────────────────────────
REGION_COUNTRIES: dict[str, list[dict[str, str]]] = {
    "uk": [
        {"code": "GB", "name": "United Kingdom", "flag": "🇬🇧"},
        {"code": "JE", "name": "Jersey",          "flag": "🇯🇪"},
        {"code": "GG", "name": "Guernsey",        "flag": "🇬🇬"},
        {"code": "IM", "name": "Isle of Man",     "flag": "🇮🇲"},
        {"code": "GI", "name": "Gibraltar",       "flag": "🇬🇮"},
    ],
    "europe": [
        {"code": "DE", "name": "Germany",         "flag": "🇩🇪"},
        {"code": "FR", "name": "France",          "flag": "🇫🇷"},
        {"code": "IT", "name": "Italy",           "flag": "🇮🇹"},
        {"code": "ES", "name": "Spain",           "flag": "🇪🇸"},
        {"code": "NL", "name": "Netherlands",     "flag": "🇳🇱"},
        {"code": "BE", "name": "Belgium",         "flag": "🇧🇪"},
        {"code": "SE", "name": "Sweden",          "flag": "🇸🇪"},
        {"code": "CH", "name": "Switzerland",     "flag": "🇨🇭"},
        {"code": "AT", "name": "Austria",         "flag": "🇦🇹"},
        {"code": "PL", "name": "Poland",          "flag": "🇵🇱"},
        {"code": "PT", "name": "Portugal",        "flag": "🇵🇹"},
        {"code": "IE", "name": "Ireland",         "flag": "🇮🇪"},
        {"code": "LU", "name": "Luxembourg",      "flag": "🇱🇺"},
        {"code": "MT", "name": "Malta",           "flag": "🇲🇹"},
        {"code": "CY", "name": "Cyprus",          "flag": "🇨🇾"},
    ],
    "north-america": [
        {"code": "US", "name": "United States",   "flag": "🇺🇸"},
        {"code": "CA", "name": "Canada",          "flag": "🇨🇦"},
        {"code": "MX", "name": "Mexico",          "flag": "🇲🇽"},
    ],
    "latin-america": [
        {"code": "BR", "name": "Brazil",          "flag": "🇧🇷"},
        {"code": "AR", "name": "Argentina",       "flag": "🇦🇷"},
        {"code": "CO", "name": "Colombia",        "flag": "🇨🇴"},
        {"code": "CL", "name": "Chile",           "flag": "🇨🇱"},
        {"code": "PE", "name": "Peru",            "flag": "🇵🇪"},
        {"code": "EC", "name": "Ecuador",         "flag": "🇪🇨"},
        {"code": "UY", "name": "Uruguay",         "flag": "🇺🇾"},
        {"code": "PY", "name": "Paraguay",        "flag": "🇵🇾"},
        {"code": "BO", "name": "Bolivia",         "flag": "🇧🇴"},
        {"code": "VE", "name": "Venezuela",       "flag": "🇻🇪"},
    ],
    "asia-pacific": [
        {"code": "SG", "name": "Singapore",       "flag": "🇸🇬"},
        {"code": "HK", "name": "Hong Kong",       "flag": "🇭🇰"},
        {"code": "JP", "name": "Japan",           "flag": "🇯🇵"},
        {"code": "AU", "name": "Australia",       "flag": "🇦🇺"},
        {"code": "NZ", "name": "New Zealand",     "flag": "🇳🇿"},
        {"code": "KR", "name": "South Korea",     "flag": "🇰🇷"},
        {"code": "TW", "name": "Taiwan",          "flag": "🇹🇼"},
        {"code": "IN", "name": "India",           "flag": "🇮🇳"},
    ],
    "africa": [
        {"code": "ZA", "name": "South Africa",    "flag": "🇿🇦"},
        {"code": "NG", "name": "Nigeria",         "flag": "🇳🇬"},
        {"code": "KE", "name": "Kenya",           "flag": "🇰🇪"},
        {"code": "GH", "name": "Ghana",           "flag": "🇬🇭"},
        {"code": "EG", "name": "Egypt",           "flag": "🇪🇬"},
        {"code": "MA", "name": "Morocco",         "flag": "🇲🇦"},
        {"code": "ET", "name": "Ethiopia",        "flag": "🇪🇹"},
        {"code": "TZ", "name": "Tanzania",        "flag": "🇹🇿"},
    ],
    "middle-east": [
        {"code": "AE", "name": "UAE",             "flag": "🇦🇪"},
        {"code": "SA", "name": "Saudi Arabia",    "flag": "🇸🇦"},
        {"code": "QA", "name": "Qatar",           "flag": "🇶🇦"},
        {"code": "KW", "name": "Kuwait",          "flag": "🇰🇼"},
        {"code": "BH", "name": "Bahrain",         "flag": "🇧🇭"},
        {"code": "OM", "name": "Oman",            "flag": "🇴🇲"},
        {"code": "IL", "name": "Israel",          "flag": "🇮🇱"},
        {"code": "JO", "name": "Jordan",          "flag": "🇯🇴"},
        {"code": "TR", "name": "Turkey",          "flag": "🇹🇷"},
    ],
    "south-asia": [
        {"code": "IN", "name": "India",           "flag": "🇮🇳"},
        {"code": "PK", "name": "Pakistan",        "flag": "🇵🇰"},
        {"code": "BD", "name": "Bangladesh",      "flag": "🇧🇩"},
        {"code": "LK", "name": "Sri Lanka",       "flag": "🇱🇰"},
        {"code": "NP", "name": "Nepal",           "flag": "🇳🇵"},
        {"code": "MV", "name": "Maldives",        "flag": "🇲🇻"},
        {"code": "BT", "name": "Bhutan",          "flag": "🇧🇹"},
    ],
    "southeast-asia": [
        {"code": "SG", "name": "Singapore",       "flag": "🇸🇬"},
        {"code": "MY", "name": "Malaysia",        "flag": "🇲🇾"},
        {"code": "TH", "name": "Thailand",        "flag": "🇹🇭"},
        {"code": "ID", "name": "Indonesia",       "flag": "🇮🇩"},
        {"code": "PH", "name": "Philippines",     "flag": "🇵🇭"},
        {"code": "VN", "name": "Vietnam",         "flag": "🇻🇳"},
        {"code": "KH", "name": "Cambodia",        "flag": "🇰🇭"},
        {"code": "MM", "name": "Myanmar",         "flag": "🇲🇲"},
        {"code": "BN", "name": "Brunei",          "flag": "🇧🇳"},
    ],
    "eastern-europe": [
        {"code": "PL", "name": "Poland",          "flag": "🇵🇱"},
        {"code": "CZ", "name": "Czech Republic",  "flag": "🇨🇿"},
        {"code": "HU", "name": "Hungary",         "flag": "🇭🇺"},
        {"code": "RO", "name": "Romania",         "flag": "🇷🇴"},
        {"code": "SK", "name": "Slovakia",        "flag": "🇸🇰"},
        {"code": "BG", "name": "Bulgaria",        "flag": "🇧🇬"},
        {"code": "HR", "name": "Croatia",         "flag": "🇭🇷"},
        {"code": "RS", "name": "Serbia",          "flag": "🇷🇸"},
        {"code": "UA", "name": "Ukraine",         "flag": "🇺🇦"},
    ],
    "nordic-baltic": [
        {"code": "SE", "name": "Sweden",          "flag": "🇸🇪"},
        {"code": "NO", "name": "Norway",          "flag": "🇳🇴"},
        {"code": "DK", "name": "Denmark",         "flag": "🇩🇰"},
        {"code": "FI", "name": "Finland",         "flag": "🇫🇮"},
        {"code": "IS", "name": "Iceland",         "flag": "🇮🇸"},
        {"code": "EE", "name": "Estonia",         "flag": "🇪🇪"},
        {"code": "LV", "name": "Latvia",          "flag": "🇱🇻"},
        {"code": "LT", "name": "Lithuania",       "flag": "🇱🇹"},
    ],
    "caribbean": [
        {"code": "JM", "name": "Jamaica",         "flag": "🇯🇲"},
        {"code": "TT", "name": "Trinidad & Tobago","flag": "🇹🇹"},
        {"code": "BB", "name": "Barbados",        "flag": "🇧🇧"},
        {"code": "KY", "name": "Cayman Islands",  "flag": "🇰🇾"},
        {"code": "BS", "name": "Bahamas",         "flag": "🇧🇸"},
        {"code": "VG", "name": "BVI",             "flag": "🇻🇬"},
        {"code": "AG", "name": "Antigua & Barbuda","flag": "🇦🇬"},
    ],
    "oceania": [
        {"code": "AU", "name": "Australia",       "flag": "🇦🇺"},
        {"code": "NZ", "name": "New Zealand",     "flag": "🇳🇿"},
        {"code": "FJ", "name": "Fiji",            "flag": "🇫🇯"},
        {"code": "PG", "name": "Papua New Guinea","flag": "🇵🇬"},
        {"code": "WS", "name": "Samoa",           "flag": "🇼🇸"},
    ],
    "central-america": [
        {"code": "PA", "name": "Panama",          "flag": "🇵🇦"},
        {"code": "CR", "name": "Costa Rica",      "flag": "🇨🇷"},
        {"code": "GT", "name": "Guatemala",       "flag": "🇬🇹"},
        {"code": "HN", "name": "Honduras",        "flag": "🇭🇳"},
        {"code": "SV", "name": "El Salvador",     "flag": "🇸🇻"},
        {"code": "NI", "name": "Nicaragua",       "flag": "🇳🇮"},
        {"code": "BZ", "name": "Belize",          "flag": "🇧🇿"},
    ],
    "north-africa": [
        {"code": "EG", "name": "Egypt",           "flag": "🇪🇬"},
        {"code": "MA", "name": "Morocco",         "flag": "🇲🇦"},
        {"code": "TN", "name": "Tunisia",         "flag": "🇹🇳"},
        {"code": "DZ", "name": "Algeria",         "flag": "🇩🇿"},
        {"code": "LY", "name": "Libya",           "flag": "🇱🇾"},
    ],
    "west-africa": [
        {"code": "NG", "name": "Nigeria",         "flag": "🇳🇬"},
        {"code": "GH", "name": "Ghana",           "flag": "🇬🇭"},
        {"code": "SN", "name": "Senegal",         "flag": "🇸🇳"},
        {"code": "CI", "name": "Côte d'Ivoire",   "flag": "🇨🇮"},
        {"code": "ML", "name": "Mali",            "flag": "🇲🇱"},
        {"code": "BF", "name": "Burkina Faso",    "flag": "🇧🇫"},
        {"code": "NE", "name": "Niger",           "flag": "🇳🇪"},
        {"code": "GN", "name": "Guinea",          "flag": "🇬🇳"},
    ],
    "east-africa": [
        {"code": "KE", "name": "Kenya",           "flag": "🇰🇪"},
        {"code": "ET", "name": "Ethiopia",        "flag": "🇪🇹"},
        {"code": "TZ", "name": "Tanzania",        "flag": "🇹🇿"},
        {"code": "UG", "name": "Uganda",          "flag": "🇺🇬"},
        {"code": "RW", "name": "Rwanda",          "flag": "🇷🇼"},
        {"code": "DJ", "name": "Djibouti",        "flag": "🇩🇯"},
        {"code": "SO", "name": "Somalia",         "flag": "🇸🇴"},
    ],
    "southern-africa": [
        {"code": "ZA", "name": "South Africa",    "flag": "🇿🇦"},
        {"code": "ZW", "name": "Zimbabwe",        "flag": "🇿🇼"},
        {"code": "ZM", "name": "Zambia",          "flag": "🇿🇲"},
        {"code": "BW", "name": "Botswana",        "flag": "🇧🇼"},
        {"code": "NA", "name": "Namibia",         "flag": "🇳🇦"},
        {"code": "MW", "name": "Malawi",          "flag": "🇲🇼"},
        {"code": "MZ", "name": "Mozambique",      "flag": "🇲🇿"},
        {"code": "SZ", "name": "Eswatini",        "flag": "🇸🇿"},
        {"code": "LS", "name": "Lesotho",         "flag": "🇱🇸"},
    ],
    "central-africa": [
        {"code": "CM", "name": "Cameroon",        "flag": "🇨🇲"},
        {"code": "CD", "name": "DR Congo",        "flag": "🇨🇩"},
        {"code": "CG", "name": "Congo",           "flag": "🇨🇬"},
        {"code": "GA", "name": "Gabon",           "flag": "🇬🇦"},
        {"code": "CF", "name": "CAR",             "flag": "🇨🇫"},
        {"code": "TD", "name": "Chad",            "flag": "🇹🇩"},
        {"code": "GQ", "name": "Eq. Guinea",      "flag": "🇬🇶"},
    ],
    "central-asia": [
        {"code": "KZ", "name": "Kazakhstan",      "flag": "🇰🇿"},
        {"code": "UZ", "name": "Uzbekistan",      "flag": "🇺🇿"},
        {"code": "TM", "name": "Turkmenistan",    "flag": "🇹🇲"},
        {"code": "KG", "name": "Kyrgyzstan",      "flag": "🇰🇬"},
        {"code": "TJ", "name": "Tajikistan",      "flag": "🇹🇯"},
    ],
    "caucasus": [
        {"code": "AZ", "name": "Azerbaijan",      "flag": "🇦🇿"},
        {"code": "GE", "name": "Georgia",         "flag": "🇬🇪"},
        {"code": "AM", "name": "Armenia",         "flag": "🇦🇲"},
    ],
    "indian-ocean": [
        {"code": "MU", "name": "Mauritius",       "flag": "🇲🇺"},
        {"code": "SC", "name": "Seychelles",      "flag": "🇸🇨"},
        {"code": "MV", "name": "Maldives",        "flag": "🇲🇻"},
        {"code": "RE", "name": "Réunion",         "flag": "🇷🇪"},
        {"code": "MG", "name": "Madagascar",      "flag": "🇲🇬"},
    ],
    "pacific-islands": [
        {"code": "FJ", "name": "Fiji",            "flag": "🇫🇯"},
        {"code": "PG", "name": "Papua New Guinea","flag": "🇵🇬"},
        {"code": "SB", "name": "Solomon Islands", "flag": "🇸🇧"},
        {"code": "VU", "name": "Vanuatu",         "flag": "🇻🇺"},
        {"code": "TO", "name": "Tonga",           "flag": "🇹🇴"},
        {"code": "WS", "name": "Samoa",           "flag": "🇼🇸"},
        {"code": "KI", "name": "Kiribati",        "flag": "🇰🇮"},
    ],
}

# 12 intelligence categories per country
INTEL_CATEGORIES = [
    "investment",
    "crime",
    "gdp",
    "technology",
    "health",
    "minerals",
    "food",
    "education",
    "politics",
    "currency",
    "media",
    "infrastructure",
]

# Map category to search query terms
CATEGORY_QUERY_TERMS: dict[str, str] = {
    "investment":     "investment foreign direct capital markets finance",
    "crime":          "crime corruption fraud organised criminal enforcement",
    "gdp":            "GDP economy growth recession trade deficit surplus",
    "technology":     "technology innovation fintech digital AI regulation",
    "health":         "health healthcare pandemic outbreak WHO WHO regulation",
    "minerals":       "minerals resources mining oil gas commodities extraction",
    "food":           "food security agriculture prices supply chain famine",
    "education":      "education schools university literacy workforce skills",
    "politics":       "politics government election president parliament law",
    "currency":       "currency exchange rate inflation central bank monetary",
    "media":          "media press freedom journalism social media trending news",
    "infrastructure": "infrastructure transport roads ports energy grid",
}


async def get_country_intel(
    country_name: str,
    region: str,
    categories: list[str] | None = None,
) -> dict[str, Any]:
    """
    Aggregate intelligence for a single country across all requested categories.

    Args:
        country_name: e.g. "Nigeria"
        region:       e.g. "west-africa"
        categories:   subset of INTEL_CATEGORIES (default: all 12)

    Returns:
        {
            "country": str,
            "region":  str,
            "rag":     {"rating": "RED"|"AMBER"|"GREEN", "confidence": float, ...},
            "news":    [{"headline", "summary", "url", "date", "source", "category"}],
            "category_summaries": {category: str},
        }
    """
    from tools.provider_router import router  # lazy import to avoid circular

    cats = categories or INTEL_CATEGORIES

    # Build category queries in parallel
    async def _search_category(cat: str) -> tuple[str, list[dict]]:
        terms = CATEGORY_QUERY_TERMS.get(cat, cat)
        query = f"{country_name} {terms} 2026"
        items = await router.search_all(query, region)
        for item in items:
            item["category"] = cat
        return cat, items

    cat_tasks = [_search_category(c) for c in cats]
    cat_results = await asyncio.gather(*cat_tasks, return_exceptions=True)

    all_news: list[dict] = []
    cat_news: dict[str, list[dict]] = {}
    for res in cat_results:
        if isinstance(res, Exception):
            log.warning(f"country_intel_search_failed country={country_name}: {res}")
            continue
        cat, items = res
        cat_news[cat] = items
        all_news.extend(items)

    # Deduplicate by headline prefix
    seen: set[str] = set()
    deduped: list[dict] = []
    for item in all_news:
        key = item.get("headline", "")[:60].lower().strip()
        if key and key not in seen:
            seen.add(key)
            deduped.append(item)

    # Build synthesis content (top 8 headlines)
    content = " | ".join(
        item["headline"] for item in deduped[:8]
    )

    # Data Caucus RAG rating
    rag = await router.rag_caucus(content, country_name) if content else {
        "rating": "AMBER", "confidence": 0.0, "votes": {}, "providers": {}, "flag_for_review": True
    }

    # Per-category summaries (use synthesise, not caucus, for speed)
    async def _summarise_category(cat: str) -> tuple[str, str]:
        items = cat_news.get(cat, [])
        if not items:
            return cat, ""
        c = " | ".join(i["headline"] for i in items[:5])
        summary = await router.synthesise(c, region, cat)
        return cat, summary

    sum_tasks = [_summarise_category(c) for c in cats if cat_news.get(c)]
    sum_results = await asyncio.gather(*sum_tasks, return_exceptions=True)
    category_summaries: dict[str, str] = {}
    for res in sum_results:
        if isinstance(res, Exception):
            continue
        cat, text = res
        if text:
            category_summaries[cat] = text

    return {
        "country":            country_name,
        "region":             region,
        "rag":                rag,
        "news":               deduped[:20],
        "category_summaries": category_summaries,
    }


def get_countries_for_region(region: str) -> list[dict[str, str]]:
    """Return list of {code, name, flag} for a region slug."""
    return REGION_COUNTRIES.get(region, [])


def all_regions() -> list[str]:
    """Return all region slugs."""
    return list(REGION_COUNTRIES.keys())
