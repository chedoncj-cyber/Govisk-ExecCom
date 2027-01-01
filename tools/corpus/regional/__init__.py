"""
GovRisk — Global Regulator Registry
Metadata for all 40+ regulatory bodies across the 23 platform regions.
Used by scrapers and portal UI.
"""

REGULATOR_REGISTRY: dict[str, dict] = {
    # ── North America ──────────────────────────────────────────────────────────
    "SEC":     {"full": "US Securities & Exchange Commission",        "region": "north-america", "iso2": "US",  "type": "securities"},
    "FINCEN":  {"full": "Financial Crimes Enforcement Network",       "region": "north-america", "iso2": "US",  "type": "aml"},
    "OCC":     {"full": "Office of the Comptroller of the Currency",  "region": "north-america", "iso2": "US",  "type": "banking"},
    "FINTRAC": {"full": "Financial Transactions & Reports Analysis Centre of Canada", "region": "north-america", "iso2": "CA", "type": "aml"},
    "OSFI":    {"full": "Office of the Superintendent of Financial Institutions", "region": "north-america", "iso2": "CA", "type": "banking"},
    "CNBV":    {"full": "Comisión Nacional Bancaria y de Valores",    "region": "north-america", "iso2": "MX",  "type": "securities"},

    # ── Europe ─────────────────────────────────────────────────────────────────
    "EBA":     {"full": "European Banking Authority",                 "region": "europe",        "iso2": "EU",  "type": "banking"},
    "ESMA":    {"full": "European Securities and Markets Authority",  "region": "europe",        "iso2": "EU",  "type": "securities"},
    "BAFIN":   {"full": "Bundesanstalt für Finanzdienstleistungsaufsicht", "region": "europe",   "iso2": "DE",  "type": "general"},
    "AMF":     {"full": "Autorité des marchés financiers (France)",   "region": "europe",        "iso2": "FR",  "type": "securities"},
    "AFM":     {"full": "Autoriteit Financiële Markten",              "region": "europe",        "iso2": "NL",  "type": "securities"},
    "DNB":     {"full": "De Nederlandsche Bank",                      "region": "europe",        "iso2": "NL",  "type": "banking"},
    "CONSOB":  {"full": "Commissione Nazionale per le Società e la Borsa", "region": "europe",   "iso2": "IT",  "type": "securities"},
    "CNMV":    {"full": "Comisión Nacional del Mercado de Valores",   "region": "europe",        "iso2": "ES",  "type": "securities"},

    # ── Nordic-Baltic ──────────────────────────────────────────────────────────
    "FI_SE":   {"full": "Finansinspektionen (Sweden)",                "region": "nordic-baltic", "iso2": "SE",  "type": "general"},
    "FT_NO":   {"full": "Finanstilsynet (Norway)",                    "region": "nordic-baltic", "iso2": "NO",  "type": "general"},
    "FT_DK":   {"full": "Finanstilsynet (Denmark)",                   "region": "nordic-baltic", "iso2": "DK",  "type": "general"},
    "FIN_FSA": {"full": "Finanssivalvonta (Finland)",                 "region": "nordic-baltic", "iso2": "FI",  "type": "general"},

    # ── Asia-Pacific ───────────────────────────────────────────────────────────
    "FSA_JP":  {"full": "Financial Services Agency (Japan)",          "region": "asia-pacific",  "iso2": "JP",  "type": "general"},
    "FSS_KR":  {"full": "Financial Supervisory Service (Korea)",      "region": "asia-pacific",  "iso2": "KR",  "type": "general"},
    "HKMA":    {"full": "Hong Kong Monetary Authority",               "region": "asia-pacific",  "iso2": "HK",  "type": "banking"},
    "SFC_HK":  {"full": "Securities and Futures Commission (HK)",     "region": "asia-pacific",  "iso2": "HK",  "type": "securities"},

    # ── Oceania ────────────────────────────────────────────────────────────────
    "ASIC":    {"full": "Australian Securities & Investments Commission", "region": "oceania",   "iso2": "AU",  "type": "securities"},
    "APRA":    {"full": "Australian Prudential Regulation Authority", "region": "oceania",       "iso2": "AU",  "type": "banking"},
    "FMA_NZ":  {"full": "Financial Markets Authority (New Zealand)",  "region": "oceania",       "iso2": "NZ",  "type": "general"},

    # ── Southeast Asia ─────────────────────────────────────────────────────────
    "MAS":     {"full": "Monetary Authority of Singapore",            "region": "southeast-asia","iso2": "SG",  "type": "general"},
    "SC_MY":   {"full": "Securities Commission Malaysia",             "region": "southeast-asia","iso2": "MY",  "type": "securities"},
    "OJK":     {"full": "Otoritas Jasa Keuangan (Indonesia)",         "region": "southeast-asia","iso2": "ID",  "type": "general"},
    "BSP":     {"full": "Bangko Sentral ng Pilipinas",                "region": "southeast-asia","iso2": "PH",  "type": "banking"},

    # ── South Asia ─────────────────────────────────────────────────────────────
    "SEBI":    {"full": "Securities and Exchange Board of India",     "region": "south-asia",    "iso2": "IN",  "type": "securities"},
    "RBI":     {"full": "Reserve Bank of India",                      "region": "south-asia",    "iso2": "IN",  "type": "banking"},
    "SECP":    {"full": "Securities and Exchange Commission of Pakistan", "region": "south-asia", "iso2": "PK",  "type": "securities"},

    # ── Middle East ────────────────────────────────────────────────────────────
    "DFSA":    {"full": "Dubai Financial Services Authority",         "region": "middle-east",   "iso2": "AE",  "type": "general"},
    "FSRA":    {"full": "Financial Services Regulatory Authority (ADGM)", "region": "middle-east","iso2": "AE", "type": "general"},
    "CBUAE":   {"full": "Central Bank of the UAE",                    "region": "middle-east",   "iso2": "AE",  "type": "banking"},
    "CMA_SA":  {"full": "Capital Market Authority (Saudi Arabia)",    "region": "middle-east",   "iso2": "SA",  "type": "securities"},
    "CBB":     {"full": "Central Bank of Bahrain",                    "region": "middle-east",   "iso2": "BH",  "type": "banking"},
    "QFCRA":   {"full": "Qatar Financial Centre Regulatory Authority","region": "middle-east",   "iso2": "QA",  "type": "general"},

    # ── Africa ─────────────────────────────────────────────────────────────────
    "FSCA":    {"full": "Financial Sector Conduct Authority (SA)",    "region": "southern-africa","iso2": "ZA", "type": "general"},
    "CBN":     {"full": "Central Bank of Nigeria",                    "region": "west-africa",   "iso2": "NG",  "type": "banking"},
    "SEC_NG":  {"full": "Securities & Exchange Commission Nigeria",   "region": "west-africa",   "iso2": "NG",  "type": "securities"},
    "CMA_KE":  {"full": "Capital Markets Authority (Kenya)",          "region": "east-africa",   "iso2": "KE",  "type": "securities"},

    # ── North Africa ───────────────────────────────────────────────────────────
    "FRA_EG":  {"full": "Financial Regulatory Authority (Egypt)",     "region": "north-africa",  "iso2": "EG",  "type": "general"},
    "AMMC":    {"full": "Autorité Marocaine du Marché des Capitaux",  "region": "north-africa",  "iso2": "MA",  "type": "securities"},

    # ── Latin America ──────────────────────────────────────────────────────────
    "CVM":     {"full": "Comissão de Valores Mobiliários (Brazil)",   "region": "latin-america", "iso2": "BR",  "type": "securities"},
    "BCB":     {"full": "Banco Central do Brasil",                    "region": "latin-america", "iso2": "BR",  "type": "banking"},
    "CNV_AR":  {"full": "Comisión Nacional de Valores (Argentina)",   "region": "latin-america", "iso2": "AR",  "type": "securities"},
    "SFC_CO":  {"full": "Superintendencia Financiera de Colombia",    "region": "latin-america", "iso2": "CO",  "type": "general"},
    "CMF_CL":  {"full": "Comisión para el Mercado Financiero (Chile)","region": "latin-america", "iso2": "CL",  "type": "general"},

    # ── Caribbean / Offshore ───────────────────────────────────────────────────
    "CIMA":    {"full": "Cayman Islands Monetary Authority",          "region": "caribbean",     "iso2": "KY",  "type": "general"},
    "BMA":     {"full": "Bermuda Monetary Authority",                 "region": "caribbean",     "iso2": "BM",  "type": "general"},
    "FSC_BVI": {"full": "Financial Services Commission (BVI)",        "region": "caribbean",     "iso2": "VG",  "type": "general"},
    "CBTT":    {"full": "Central Bank of Trinidad & Tobago",          "region": "caribbean",     "iso2": "TT",  "type": "banking"},

    # ── Eastern Europe ─────────────────────────────────────────────────────────
    "KNF":     {"full": "Komisja Nadzoru Finansowego (Poland)",       "region": "eastern-europe","iso2": "PL",  "type": "general"},
    "NBU":     {"full": "National Bank of Ukraine",                   "region": "eastern-europe","iso2": "UA",  "type": "banking"},

    # ── Central Asia ───────────────────────────────────────────────────────────
    "AFSA":    {"full": "Astana Financial Services Authority (Kazakhstan)", "region": "central-asia", "iso2": "KZ", "type": "general"},
}


def regulator_meta(code: str) -> dict:
    return REGULATOR_REGISTRY.get(code.upper(), {
        "full": code, "region": "other", "iso2": "XX", "type": "general"
    })
