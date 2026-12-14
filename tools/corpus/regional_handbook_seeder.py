"""
Regional Regulatory Handbook Seeder — AI-powered corpus seeding for all 23 regions.

Each seeder class covers the primary regulatory handbook/rulebook for its region,
equivalent to how FCA Handbook is seeded for UK. Reports running in each region
will reference the correct regulatory framework when generating findings.

Regions covered:
  - EU                : MiFID II, DORA, AMLD6, CRD V, EMIR, ESMA, EBA
  - Asia-Pacific      : MAS, HKMA, ASIC/APRA, RBI, JFSA
  - Americas          : SEC, CFTC, FinCEN, OSFI, FINTRAC
  - Africa            : CBN, SARB/FSCA, CBK, FSCA, ESAAMLG
  - Middle East       : DFSA (Dubai), ADGM/FSRA, SAMA, CBUAE, QFCRA
  - South Asia        : RBI, SEBI, IFSCA, SBP, SECP, Bangladesh Bank, CBSL
  - Southeast Asia    : MAS, BNM, OJK, BOT, BSP, SBV
  - Eastern Europe    : KNF, CNB, BNR, NBU, DORA, MiCA, MONEYVAL
  - Nordic & Baltic   : Finanstilsynet, FI, Fin-FSA, Finantsinspektsioon, FKTK, LB
  - Caribbean         : CIMA, BMA, ECCB, BVIFSC, FSC Jamaica, CFATF
  - Oceania           : ASIC, APRA, AUSTRAC, RBNZ, FMA
  - Central America   : SUGEF, SBP Panama, SSF, GAFILAT
  - North Africa      : CBE, BAM, BCT, Bank of Algeria, MENAFATF
  - West Africa       : CBN, BoG, BCEAO, GIABA
  - East Africa       : CBK, BNR Rwanda, NBE, BoU, ESAAMLG
  - Southern Africa   : SARB, FSCA, BNA, NAMFISA, BoZ, ESAAMLG
  - Central Africa    : BEAC, COBAC, BCC, GABAC
  - Central Asia      : NBK, AFSA (AIFC), CBU, EAG
  - Caucasus          : NBG, CBA, CBAR, MONEYVAL
  - Indian Ocean      : BOM, FSC Mauritius, CBS Seychelles, MMA Maldives, ESAAMLG
  - Pacific Islands   : RBF, BPNG, VFSC, APG
"""

import asyncio
import sys
from pathlib import Path
from typing import AsyncIterator

sys.path.insert(0, str(Path(__file__).parent.parent))

from .scraper_base import CorpusChunk, CorpusScraper

# ── System prompts ────────────────────────────────────────────────────────────

_SYS_EU = (
    "You are a European Union financial regulatory expert specialising in ESMA, EBA, and ECB rules. "
    "Provide a precise, technical summary of the specific EU regulation or directive asked about. "
    "Include: exact regulation/directive reference, what it requires, who it applies to, "
    "and key compliance obligations under EU law. Be factual and concise (200-300 words). "
    "No markdown headers."
)

_SYS_APAC = (
    "You are an Asia-Pacific financial regulatory expert specialising in MAS, HKMA, ASIC, APRA, RBI, and JFSA rules. "
    "Provide a precise, technical summary of the specific regulatory notice, guideline, or rule asked about. "
    "Include: exact rule reference, the regulatory body, what it requires, who it applies to, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_AMERICAS = (
    "You are a North and Latin American financial regulatory expert specialising in SEC, CFTC, FinCEN, "
    "OSFI, FINTRAC, and other US/Canadian/Latin American regulators. "
    "Provide a precise, technical summary of the specific rule or regulation asked about. "
    "Include: exact rule/regulation reference, the regulatory body, what it requires, "
    "who it applies to, and key compliance obligations. Be factual and concise (200-300 words). "
    "No markdown headers."
)

_SYS_AFRICA = (
    "You are an African financial regulatory expert specialising in CBN (Nigeria), SARB, FSCA "
    "(South Africa), CBK (Kenya), and other sub-Saharan and North African regulators. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_MIDEAST = (
    "You are a Middle East and North Africa (MENA) financial regulatory expert specialising in "
    "DFSA (Dubai), ADGM/FSRA (Abu Dhabi), SAMA (Saudi Arabia), CBUAE (UAE), and QFCRA (Qatar). "
    "Provide a precise, technical summary of the specific rulebook or regulation asked about. "
    "Include: exact rulebook/rule reference, the regulatory body, what it requires, "
    "who it applies to, and key compliance obligations. Be factual and concise (200-300 words). "
    "No markdown headers."
)


# ── EU Handbook Queries ───────────────────────────────────────────────────────

EU_HANDBOOK_QUERIES = [
    # MiFID II — investor protection, client assets
    ("MiFID II Art.16", "MiFID II Article 16 organisational requirements investment firms safeguarding client assets EU",
     "client assets", "cass_health_check,client_money_segregation,due_diligence", "ESMA", "European Union"),
    ("MiFID II Art.25", "MiFID II Article 25 suitability appropriateness obligations investment advice EU firms",
     "conduct", "grc_report,executive_protection", "ESMA", "European Union"),
    ("MiFIR reporting", "MiFIR transaction reporting obligations investment firms EU ESMA RTS 22 trade reporting",
     "reporting", "grc_report", "ESMA", "European Union"),
    # DORA — Digital Operational Resilience
    ("DORA Art.5", "DORA Digital Operational Resilience Act Article 5 ICT risk management framework requirements EU financial entities",
     "cyber", "cyber_threat_assessment,physical_security_audit", "EBA/ESMA/EIOPA", "European Union"),
    ("DORA Art.17", "DORA Article 17 ICT-related incident classification reporting major incident notification EU",
     "cyber", "fca_incident_response,cyber_threat_assessment", "EBA/ESMA/EIOPA", "European Union"),
    ("DORA Art.26", "DORA Article 26 digital operational resilience testing TLPT threat-led penetration testing EU",
     "cyber", "cyber_threat_assessment", "EBA/ESMA/EIOPA", "European Union"),
    # AMLD6 — Anti-Money Laundering
    ("AMLD6 CDD", "EU 6th Anti-Money Laundering Directive AMLD6 customer due diligence enhanced due diligence requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "EBA", "European Union"),
    ("AMLD6 UBO", "EU AMLD6 ultimate beneficial ownership UBO register requirements financial institutions verification",
     "AML", "due_diligence,country_risk", "EBA", "European Union"),
    ("AMLD6 PEPs", "EU AMLD6 politically exposed persons PEPs enhanced due diligence requirements financial institutions",
     "AML", "due_diligence,country_risk", "EBA", "European Union"),
    # EBA Guidelines
    ("EBA ITS SREP", "EBA SREP Guidelines supervisory review evaluation process internal capital adequacy ICAAP banks EU",
     "supervision", "grc_report,grc_enterprise_risk", "EBA", "European Union"),
    ("EBA AML risk", "EBA revised AML CFT guidelines risk factors ML TF customer due diligence financial institutions EU",
     "AML", "threat_intelligence_banking,blacklist_report", "EBA", "European Union"),
    ("EBA outsourcing", "EBA guidelines outsourcing arrangements financial institutions third-party risk management EU",
     "outsourcing", "grc_third_party_oversight,due_diligence", "EBA", "European Union"),
    # CRD V / CRR II
    ("CRD V governance", "CRD V Capital Requirements Directive governance risk management requirements EU banks internal controls",
     "governance", "grc_report,executive_protection", "EBA/ECB", "European Union"),
    # EMIR
    ("EMIR reporting", "EMIR European Market Infrastructure Regulation trade repository reporting derivatives financial counterparties",
     "reporting", "grc_report", "ESMA", "European Union"),
    # ECB SSM
    ("ECB SSM expectations", "ECB Banking Supervision SREP expectations governance risk management significant institutions",
     "supervision", "grc_report", "ECB SSM", "European Union"),
]


# ── Asia-Pacific Handbook Queries ─────────────────────────────────────────────

APAC_HANDBOOK_QUERIES = [
    # MAS — Singapore
    ("MAS TRM 2021", "MAS Technology Risk Management Guidelines 2021 Singapore financial institutions IT security cyber resilience",
     "cyber", "cyber_threat_assessment,grc_report", "MAS", "Singapore"),
    ("MAS Notice AML", "MAS Notice 626 Anti-Money Laundering Countering Financing Terrorism banks Singapore requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "MAS", "Singapore"),
    ("MAS SFR custody", "MAS Securities and Futures Regulations SFR client assets segregation custody Singapore requirements",
     "client assets", "cass_health_check,client_money_segregation", "MAS", "Singapore"),
    ("MAS RMIT", "MAS Risk Management in Technology Guidelines outsourcing cloud third party Singapore financial institutions",
     "outsourcing", "grc_third_party_oversight,cyber_threat_assessment", "MAS", "Singapore"),
    # HKMA — Hong Kong
    ("HKMA SPM TM-G-1", "HKMA Supervisory Policy Manual TM-G-1 general principles technology risk management Hong Kong banks",
     "cyber", "cyber_threat_assessment,grc_report", "HKMA", "Hong Kong"),
    ("HKMA SPM BI-1", "HKMA Supervisory Policy Manual BI-1 customer due diligence AML CFT requirements Hong Kong banks",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "HKMA", "Hong Kong"),
    ("HKMA SPM RE-1", "HKMA Supervisory Policy Manual RE-1 recovery planning resolution financial institutions Hong Kong",
     "resolution", "grc_report,cass_resolution_pack", "HKMA", "Hong Kong"),
    # ASIC / APRA — Australia
    ("ASIC RG 212", "ASIC Regulatory Guide 212 client money reporting rules breach reporting reconciliation Australia",
     "client assets", "cass_health_check,client_money_segregation", "ASIC", "Australia"),
    ("APRA CPS 234", "APRA Prudential Standard CPS 234 information security requirements Australian financial institutions",
     "cyber", "cyber_threat_assessment,grc_report", "APRA", "Australia"),
    ("APRA CPS 230", "APRA CPS 230 Operational Risk Management Prudential Standard operational resilience Australia 2025",
     "operational resilience", "physical_security_audit,grc_report", "APRA", "Australia"),
    ("APRA AML", "AUSTRAC AML CTF Act Australia anti-money laundering counter terrorism financing obligations reporting entities",
     "AML", "threat_intelligence_banking,blacklist_report", "AUSTRAC", "Australia"),
    # RBI — India
    ("RBI KYC Directions", "RBI Master Direction Know Your Customer KYC AML CFT requirements Indian banks financial institutions 2016 updated",
     "AML", "due_diligence,blacklist_report,threat_intelligence_banking", "RBI", "India"),
    ("RBI Cyber Framework", "RBI Cyber Security Framework commercial banks India CSITE VAPT cyber resilience score reporting",
     "cyber", "cyber_threat_assessment", "RBI", "India"),
    # JFSA — Japan
    ("JFSA FIEA", "JFSA Financial Instruments and Exchange Act FIEA client asset segregation requirements Japan securities",
     "client assets", "cass_health_check,client_money_segregation", "JFSA", "Japan"),
    ("JFSA AML", "JFSA Anti-Money Laundering CFT guidelines Japan financial institutions suspicious transaction reporting",
     "AML", "threat_intelligence_banking,blacklist_report", "JFSA", "Japan"),
]


# ── Americas Handbook Queries ─────────────────────────────────────────────────

AMERICAS_HANDBOOK_QUERIES = [
    # SEC — United States
    ("SEC 15c3-3", "SEC Rule 15c3-3 customer protection rule possession and control customer securities cash broker-dealers",
     "client assets", "cass_health_check,client_money_segregation", "SEC", "United States"),
    ("SEC 17a-5", "SEC Rule 17a-5 broker-dealer financial reporting requirements FOCUS report net capital rule",
     "reporting", "grc_report", "SEC", "United States"),
    ("SEC Reg S-P", "SEC Regulation S-P safeguards rule customer financial information privacy data protection broker-dealers",
     "data protection", "grc_report,executive_protection", "SEC", "United States"),
    ("SEC Cybersecurity 2023", "SEC cybersecurity risk management rules 2023 material incident disclosure requirements public companies",
     "cyber", "cyber_threat_assessment,fca_incident_response", "SEC", "United States"),
    # CFTC — United States
    ("CFTC 1.20", "CFTC Rule 1.20 FCM futures commission merchant customer fund segregation daily reconciliation requirements",
     "client assets", "client_money_segregation,cass_health_check", "CFTC", "United States"),
    ("CFTC 1.73", "CFTC Rule 1.73 FCM stress test segregated funds shortfall risk requirements",
     "client assets", "client_money_segregation", "CFTC", "United States"),
    # FinCEN — United States AML
    ("FinCEN BSA AML", "FinCEN Bank Secrecy Act anti-money laundering program requirements financial institutions CDD customer due diligence rule",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "FinCEN", "United States"),
    ("FinCEN CTR SAR", "FinCEN Currency Transaction Report CTR Suspicious Activity Report SAR filing requirements thresholds",
     "AML", "threat_intelligence_banking,fca_incident_response", "FinCEN", "United States"),
    ("FinCEN CDD Rule", "FinCEN Customer Due Diligence CDD Rule beneficial ownership identification verification requirements financial institutions 2018",
     "AML", "due_diligence,blacklist_report", "FinCEN", "United States"),
    # OSFI — Canada
    ("OSFI B-10", "OSFI Guideline B-10 third party risk management outsourcing arrangements Canadian financial institutions",
     "outsourcing", "grc_third_party_oversight,due_diligence", "OSFI", "Canada"),
    ("OSFI E-21", "OSFI Guideline E-21 operational resilience Canadian banks federally regulated financial institutions",
     "operational resilience", "physical_security_audit,grc_report", "OSFI", "Canada"),
    # FINTRAC — Canada
    ("FINTRAC AML", "FINTRAC Proceeds of Crime Money Laundering Terrorist Financing Act Canada AML program requirements reporting entities",
     "AML", "threat_intelligence_banking,blacklist_report", "FINTRAC", "Canada"),
    # Latin America
    ("GAFILAT AML", "GAFILAT FATF-style regional body Latin America AML CFT mutual evaluation requirements",
     "AML", "blacklist_report,country_risk", "GAFILAT", "Latin America"),
]


# ── Africa Handbook Queries ───────────────────────────────────────────────────

AFRICA_HANDBOOK_QUERIES = [
    # CBN — Nigeria
    ("CBN AML CFT Regs", "CBN Anti-Money Laundering Combating Financing Terrorism Regulations Nigeria 2022 financial institutions requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CBN", "Nigeria"),
    ("CBN Risk Management", "CBN Risk Management Framework guidelines Nigerian banks operational risk governance internal controls",
     "risk", "grc_report,grc_enterprise_risk", "CBN", "Nigeria"),
    ("CBN Consumer Protection", "CBN Consumer Protection Framework financial institutions customer complaint resolution Nigeria",
     "conduct", "grc_report", "CBN", "Nigeria"),
    # SARB / FSCA — South Africa
    ("FSCA FAIS", "FSCA Financial Advisory and Intermediary Services Act FAIS South Africa fit and proper requirements",
     "conduct", "due_diligence,executive_protection", "FSCA", "South Africa"),
    ("SARB D3 capital", "SARB Banks Act Directive D3 capital adequacy requirements South African banks Basel III implementation",
     "prudential", "grc_report", "SARB", "South Africa"),
    ("FSCA FMA", "FSCA Financial Markets Act conduct of business requirements market conduct South Africa",
     "conduct", "grc_report", "FSCA", "South Africa"),
    # CBK — Kenya
    ("CBK Prudential", "Central Bank of Kenya CBK Prudential Guidelines banks mortgage finance companies risk management",
     "prudential", "grc_report,grc_enterprise_risk", "CBK", "Kenya"),
    ("CBK AML", "Central Bank of Kenya AML CFT Guidance Notes financial institutions suspicious transaction reporting requirements",
     "AML", "threat_intelligence_banking,blacklist_report", "CBK", "Kenya"),
    # ESAAMLG — Regional AML
    ("ESAAMLG mutual eval", "ESAAMLG Eastern Southern Africa AML CFT mutual evaluation requirements FATF-style regional body",
     "AML", "blacklist_report,country_risk", "ESAAMLG", "Africa"),
    # Egypt CBE
    ("CBE Egypt regulations", "Central Bank of Egypt CBE AML CFT regulations banking supervision requirements financial institutions",
     "AML", "threat_intelligence_banking,blacklist_report,country_risk", "CBE", "Egypt"),
]


# ── Middle East Handbook Queries ──────────────────────────────────────────────

MIDDLE_EAST_HANDBOOK_QUERIES = [
    # DFSA — Dubai Financial Services Authority
    ("DFSA COBS", "DFSA Conduct of Business Module COBS client assets custody client money rules Dubai DIFC",
     "client assets", "cass_health_check,client_money_segregation", "DFSA", "UAE (DIFC)"),
    ("DFSA AML", "DFSA Anti-Money Laundering Combating Financing Terrorism AML CFT Module Dubai DIFC financial services",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "DFSA", "UAE (DIFC)"),
    ("DFSA GEN", "DFSA General Module GEN authorisation requirements Dubai DIFC financial services firms",
     "governance", "grc_report,executive_protection", "DFSA", "UAE (DIFC)"),
    # ADGM / FSRA — Abu Dhabi Global Market
    ("FSRA COBS", "FSRA Financial Services Regulatory Authority Abu Dhabi Global Market ADGM conduct business client assets",
     "client assets", "cass_health_check,client_money_segregation", "FSRA", "UAE (ADGM)"),
    ("FSRA AML", "FSRA Abu Dhabi Global Market ADGM AML CFT rulebook customer due diligence sanctions screening requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "FSRA", "UAE (ADGM)"),
    # SAMA — Saudi Arabia
    ("SAMA AML", "SAMA Saudi Arabia Monetary Authority Anti-Money Laundering rules financial institutions KYC requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "SAMA", "Saudi Arabia"),
    ("SAMA cyber", "SAMA Saudi Arabia cyber security framework essential controls financial institutions banking sector",
     "cyber", "cyber_threat_assessment,grc_report", "SAMA", "Saudi Arabia"),
    # CBUAE — UAE Central Bank
    ("CBUAE AML", "CBUAE Central Bank UAE Anti-Money Laundering Combating Financing Terrorism Guidance financial institutions requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CBUAE", "United Arab Emirates"),
    ("CBUAE consumer protection", "CBUAE Central Bank UAE Consumer Protection Regulation financial institutions complaint handling",
     "conduct", "grc_report", "CBUAE", "United Arab Emirates"),
    # QFCRA — Qatar
    ("QFCRA AML", "QFCRA Qatar Financial Centre Regulatory Authority AML CFT rules customer due diligence requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "QFCRA", "Qatar"),
    ("QFCRA COBS", "QFCRA Conduct of Business Rules QFC client assets custody client money requirements Qatar",
     "client assets", "cass_health_check,client_money_segregation", "QFCRA", "Qatar"),
    # Bahrain CBB
    ("CBB AML", "CBB Central Bank Bahrain AML CFT Module financial institutions requirements customer due diligence",
     "AML", "threat_intelligence_banking,blacklist_report,country_risk", "CBB", "Bahrain"),
]


# ── Base Regional Seeder ──────────────────────────────────────────────────────

class RegionalHandbookSeeder(CorpusScraper):
    """
    AI-powered seeder for regional regulatory handbooks.
    Uses the multi-provider AI connector (same pattern as PerplexityCorpusSeeder).
    """

    def __init__(
        self,
        queries: list,
        jurisdiction: str,
        region: str,
        system_prompt: str,
        rate_limit_rps: float = 0.4,
    ):
        super().__init__(rate_limit_rps=rate_limit_rps)
        self._queries    = queries
        self._jur        = jurisdiction
        self._reg        = region
        self._sys_prompt = system_prompt

    @property
    def jurisdiction(self) -> str:
        return self._jur

    @property
    def region(self) -> str:
        return self._reg

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ai_connector import chat_regulatory_parallel

        for rule_ref, query, category, tags, regulator, country in self._queries:
            await asyncio.sleep(2.5)
            try:
                chunk = await asyncio.to_thread(
                    self._query_rule, chat_regulatory_parallel,
                    rule_ref, query, category, tags, regulator, country,
                )
                if chunk:
                    yield chunk
            except Exception as exc:
                print(f"  [RegionalSeeder-{self._jur}] {rule_ref}: {exc}")

    def _query_rule(
        self, chat_fn, rule_ref: str, query: str,
        category: str, tags: str, regulator: str, country: str,
    ) -> CorpusChunk | None:
        try:
            result = chat_fn(
                messages=[{"role": "user", "content": query}],
                system_prompt=self._sys_prompt,
                max_tokens=500,
            )
            text = (result.get("content") or "").strip()
            if not text or len(text) < 80:
                return None

            return CorpusChunk(
                source=f"{regulator} Handbook (AI-sourced)",
                regulator=regulator,
                sourcebook=rule_ref,
                rule_ref=rule_ref,
                rule_type="Regulatory Handbook",
                jurisdiction=country,
                region=self._reg,
                text=text,
                title=f"{rule_ref} — {query[:60]}",
                url="",
                tags=tags,
                category=category,
                severity_signal=(
                    "HIGH" if any(w in text.lower() for w in ["must", "breach", "fail", "penalty", "enforcement"])
                    else "MEDIUM"
                ),
            )
        except Exception as exc:
            print(f"    RegionalSeeder error [{self._jur}] {rule_ref}: {exc}")
            return None


# ── Concrete seeder classes ───────────────────────────────────────────────────

class EUHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(EU_HANDBOOK_QUERIES, "European Union", "europe", _SYS_EU)


class APACHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(APAC_HANDBOOK_QUERIES, "Asia Pacific", "asia-pacific", _SYS_APAC)


class AmericasHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(AMERICAS_HANDBOOK_QUERIES, "Americas", "north-america", _SYS_AMERICAS)


class AfricaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(AFRICA_HANDBOOK_QUERIES, "Africa", "africa", _SYS_AFRICA)


class MiddleEastHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(MIDDLE_EAST_HANDBOOK_QUERIES, "Middle East", "middle-east", _SYS_MIDEAST)


# ═══════════════════════════════════════════════════════════════════════════════
# NEW REGIONS — System Prompts
# ═══════════════════════════════════════════════════════════════════════════════

_SYS_SOUTH_ASIA = (
    "You are a South Asian financial regulatory expert specialising in RBI (India), SEBI, "
    "IFSCA (GIFT City), SBP (Pakistan), SECP, Bangladesh Bank, and CBSL (Sri Lanka). "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_SOUTHEAST_ASIA = (
    "You are a Southeast Asian financial regulatory expert specialising in MAS (Singapore), "
    "BNM (Malaysia), OJK (Indonesia), BOT (Thailand), BSP (Philippines), and SBV (Vietnam). "
    "Provide a precise, technical summary of the specific regulation or guideline asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_EASTERN_EUROPE = (
    "You are an Eastern European financial regulatory expert specialising in KNF (Poland), "
    "CNB (Czech Republic), BNR (Romania), NBU (Ukraine), NBS (Serbia), DORA, MiCA, and MONEYVAL. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, EU-law applicability, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_NORDIC_BALTIC = (
    "You are a Nordic and Baltic financial regulatory expert specialising in Finanstilsynet "
    "(Norway/Denmark), Finansinspektionen (Sweden), Fin-FSA (Finland), Finantsinspektsioon "
    "(Estonia), FKTK (Latvia), and LB (Lithuania). "
    "Provide a precise, technical summary of the specific regulation or guideline asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, DORA/MiCA applicability, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_CARIBBEAN = (
    "You are a Caribbean and offshore financial regulatory expert specialising in CIMA (Cayman Islands), "
    "BMA (Bermuda), ECCB, BVIFSC (British Virgin Islands), FSC Jamaica, CBTT (Trinidad & Tobago), "
    "and CFATF. "
    "Provide a precise, technical summary of the specific regulation or rulebook asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, offshore considerations, "
    "and key AML/client assets compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_OCEANIA = (
    "You are an Oceania financial regulatory expert specialising in ASIC, APRA, AUSTRAC (Australia), "
    "RBNZ, and FMA (New Zealand). "
    "Provide a precise, technical summary of the specific prudential standard or regulation asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_CENTRAL_AMERICA = (
    "You are a Central American financial regulatory expert specialising in SUGEF (Costa Rica), "
    "CNBS (Honduras), SBP Panama, SSF (El Salvador), SMV (Panama), SIB (Guatemala), and GAFILAT. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_NORTH_AFRICA = (
    "You are a North African financial regulatory expert specialising in CBE (Egypt), FRA (Egypt), "
    "BAM (Morocco), AMMC (Morocco), BCT (Tunisia), Bank of Algeria, and MENAFATF. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key AML/client assets compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_WEST_AFRICA = (
    "You are a West African financial regulatory expert specialising in CBN (Nigeria), SEC Nigeria, "
    "BoG (Ghana), BCEAO, CB-UMOA, and GIABA. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key AML/client assets compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_EAST_AFRICA = (
    "You are an East African financial regulatory expert specialising in CBK (Kenya), CMA Kenya, "
    "BNR (Rwanda), NBE (Ethiopia), BoU (Uganda), BoT (Tanzania), and ESAAMLG. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_SOUTHERN_AFRICA = (
    "You are a Southern African financial regulatory expert specialising in SARB, PA, FSCA "
    "(South Africa), BNA (Angola), BoB (Botswana), NAMFISA (Namibia), BoZ (Zambia), "
    "RBZ (Zimbabwe), and ESAAMLG. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_CENTRAL_AFRICA = (
    "You are a Central African financial regulatory expert specialising in BEAC, COBAC, "
    "COSUMAF (CEMAC), BCC (DRC), BCSTP (Sao Tome), and GABAC. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_CENTRAL_ASIA = (
    "You are a Central Asian financial regulatory expert specialising in NBK (Kazakhstan), "
    "ARDFM (Kazakhstan), AFSA (AIFC/Kazakhstan), CBU (Uzbekistan), NBKR (Kyrgyzstan), "
    "NBT (Tajikistan), and EAG (Eurasian AML Group). "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_CAUCASUS = (
    "You are a Caucasus financial regulatory expert specialising in NBG (Georgia), ISS (Georgia), "
    "CBA (Armenia), ACBA (Armenia), CBAR (Azerbaijan), FIMSA (Azerbaijan), and MONEYVAL. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, EU approximation context, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_INDIAN_OCEAN = (
    "You are an Indian Ocean Islands financial regulatory expert specialising in BOM (Mauritius), "
    "FSC Mauritius, CBS (Seychelles), FSA Seychelles, MMA (Maldives), BCC (Comoros), "
    "and ESAAMLG. "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)

_SYS_PACIFIC_ISLANDS = (
    "You are a Pacific Islands financial regulatory expert specialising in RBF (Fiji), "
    "FRCS (Fiji), BPNG (Papua New Guinea), SCPNG (PNG), RBV (Vanuatu), VFSC (Vanuatu), "
    "CBSI (Solomon Islands), and APG (Asia/Pacific Group on Money Laundering). "
    "Provide a precise, technical summary of the specific regulation or directive asked about. "
    "Include: exact rule reference, the regulatory body, jurisdiction, what it requires, "
    "and key AML/client assets compliance obligations. Be factual and concise (200-300 words). No markdown headers."
)


# ═══════════════════════════════════════════════════════════════════════════════
# NEW REGIONS — Query Lists
# ═══════════════════════════════════════════════════════════════════════════════

SOUTH_ASIA_HANDBOOK_QUERIES = [
    ("RBI KYC Directions", "RBI Master Direction Know Your Customer KYC AML CFT requirements Indian banks updated 2016 2023 amendments",
     "AML", "due_diligence,blacklist_report,threat_intelligence_banking", "RBI", "India"),
    ("RBI Cyber Framework 2023", "RBI Cyber Security Framework commercial banks India CSITE VAPT cyber resilience score reporting circular 2023",
     "cyber", "cyber_threat_assessment,grc_report", "RBI", "India"),
    ("SEBI AML 2023", "SEBI Anti-Money Laundering CFT circular 2023 securities brokers intermediaries KYC beneficial ownership India",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "SEBI", "India"),
    ("IFSCA Client Assets", "IFSCA International Financial Services Centres Authority client assets framework GIFT City India",
     "client assets", "cass_health_check,client_money_segregation", "IFSCA", "India"),
    ("SBP PSO PSP Regulations", "SBP State Bank Pakistan Payment System Operator Payment Service Provider Regulations AML CFT requirements",
     "AML", "threat_intelligence_banking,blacklist_report", "SBP", "Pakistan"),
    ("SECP AML Pakistan", "SECP Securities Exchange Commission Pakistan AML CFT regulations capital market intermediaries CDD",
     "AML", "due_diligence,blacklist_report", "SECP", "Pakistan"),
    ("Bangladesh Bank AML", "Bangladesh Bank Anti-Money Laundering Department AMLD guidelines CDD reporting requirements financial institutions",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "Bangladesh Bank", "Bangladesh"),
    ("CBSL AML Sri Lanka", "CBSL Central Bank Sri Lanka AML CFT Act 2006 financial institutions customer due diligence requirements",
     "AML", "threat_intelligence_banking,blacklist_report", "CBSL", "Sri Lanka"),
]

SOUTHEAST_ASIA_HANDBOOK_QUERIES = [
    ("MAS TRM 2021 SEA", "MAS Technology Risk Management Guidelines 2021 Singapore financial institutions IT security cyber resilience",
     "cyber", "cyber_threat_assessment,grc_report", "MAS", "Singapore"),
    ("MAS Notice 626 SEA", "MAS Notice 626 Anti-Money Laundering Countering Financing Terrorism banks Singapore requirements customer due diligence",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "MAS", "Singapore"),
    ("BNM RMiT 2020", "BNM Bank Negara Malaysia Risk Management in Technology RMiT 2020 financial institutions cyber operational resilience",
     "cyber", "cyber_threat_assessment,grc_report", "BNM", "Malaysia"),
    ("BNM AMLA AML", "BNM Anti-Money Laundering Anti-Terrorism Financing Proceeds of Unlawful Activities Act AMLATFPUAA Malaysia compliance",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BNM", "Malaysia"),
    ("OJK POJK AML", "OJK POJK 11/2022 Anti-Money Laundering Terrorism Financing Prevention Indonesia financial service institutions",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "OJK", "Indonesia"),
    ("OJK Financial Services", "OJK Otoritas Jasa Keuangan financial services conduct consumer protection Indonesia banks insurance",
     "conduct", "grc_report,executive_protection", "OJK", "Indonesia"),
    ("BOT Cyber Framework", "Bank of Thailand BOT cyber resilience financial institutions IT risk management framework requirements",
     "cyber", "cyber_threat_assessment,grc_report", "BOT", "Thailand"),
    ("BSP Philippines AML", "Bangko Sentral ng Pilipinas BSP Anti-Money Laundering Circular 2023 banks financial institutions requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BSP", "Philippines"),
]

EASTERN_EUROPE_HANDBOOK_QUERIES = [
    ("DORA ICT Risk EE", "DORA Digital Operational Resilience Act Article 5 ICT risk management framework requirements EU financial entities Poland Czech Romania",
     "cyber", "cyber_threat_assessment,grc_report", "EBA/ESMA/EIOPA", "European Union"),
    ("MiCA Crypto EE", "MiCA Markets in Crypto-Assets Regulation Title III IV V licensing requirements crypto-asset service providers EU Eastern Europe",
     "crypto", "grc_report,blacklist_report", "ESMA", "European Union"),
    ("KNF AML Poland", "KNF Komisja Nadzoru Finansowego AML CFT supervision guidelines Poland financial institutions 2024",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "KNF", "Poland"),
    ("CNB Czech AML", "CNB Czech National Bank AML CFT supervision obligations financial institutions Czech Republic AMLD6 implementation",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CNB", "Czech Republic"),
    ("BNR Romania AML", "BNR National Bank Romania AML CFT regulations credit institutions risk management requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BNR", "Romania"),
    ("NBU Ukraine Cyber", "NBU National Bank Ukraine Regulation 65/2021 information security cyber risk management requirements banks",
     "cyber", "cyber_threat_assessment,grc_report", "NBU", "Ukraine"),
    ("MONEYVAL EE", "MONEYVAL Council of Europe AML CFT mutual evaluation requirements Eastern Europe follow-up recommendations",
     "AML", "blacklist_report,country_risk", "MONEYVAL", "Eastern Europe"),
    ("DORA Art.17 EE", "DORA Article 17 ICT-related incident reporting major incident notification EU financial entities Eastern Europe",
     "cyber", "fca_incident_response,cyber_threat_assessment", "EBA/ESMA/EIOPA", "European Union"),
]

NORDIC_BALTIC_HANDBOOK_QUERIES = [
    ("DORA ICT NB", "DORA Digital Operational Resilience Act ICT risk management operational resilience requirements Nordic Baltic financial institutions",
     "cyber", "cyber_threat_assessment,grc_report", "EBA/ESMA/EIOPA", "European Union"),
    ("Finanstilsynet ICT", "Finanstilsynet Norway Denmark ICT outsourcing circular guidance financial institutions operational risk",
     "cyber", "cyber_threat_assessment,grc_third_party_oversight", "Finanstilsynet", "Norway/Denmark"),
    ("FI Sweden AML", "Finansinspektionen Sweden AML CFT supervision requirements banks financial institutions KYC CDD risk assessment",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "Finansinspektionen", "Sweden"),
    ("Fin-FSA Client Assets", "Fin-FSA Finland Financial Supervisory Authority client assets custody LAIF MiFID II requirements investment firms",
     "client assets", "cass_health_check,client_money_segregation", "Fin-FSA", "Finland"),
    ("Fin-FSA AML Finland", "Fin-FSA Finland AML CFT supervision guidance financial institutions Act on Detecting Money Laundering",
     "AML", "threat_intelligence_banking,blacklist_report", "Fin-FSA", "Finland"),
    ("FKTK Latvia AML", "FKTK Financial and Capital Market Commission Latvia AML CFT supervision requirements credit institutions",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "FKTK", "Latvia"),
    ("LB Lithuania AML", "LB Bank of Lithuania AML CFT requirements financial market participants payment institutions",
     "AML", "threat_intelligence_banking,blacklist_report", "LB", "Lithuania"),
    ("Finantsinspektsioon Estonia", "Finantsinspektsioon Estonia AML CFT supervision requirements credit institutions investment firms conduct",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "Finantsinspektsioon", "Estonia"),
]

CARIBBEAN_HANDBOOK_QUERIES = [
    ("CIMA AML 2023", "CIMA Cayman Islands Monetary Authority AML CFT Regulations 2023 regulated entities requirements CDD beneficial ownership",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CIMA", "Cayman Islands"),
    ("CIMA Client Assets", "CIMA Cayman Islands Securities Investment Business Act client assets custody segregation requirements",
     "client assets", "cass_health_check,client_money_segregation", "CIMA", "Cayman Islands"),
    ("BMA Digital Assets", "BMA Bermuda Monetary Authority Digital Asset Business Act 2018 amendments licensing AML requirements",
     "crypto", "grc_report,blacklist_report", "BMA", "Bermuda"),
    ("BMA AML Bermuda", "BMA Bermuda Monetary Authority AML CFT regulations financial institutions CDD enhanced due diligence",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BMA", "Bermuda"),
    ("BVIFSC AML BVI", "BVIFSC British Virgin Islands Financial Services Commission AML CFT Code 2023 requirements regulated persons",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BVIFSC", "British Virgin Islands"),
    ("ECCB Crypto Caribbean", "ECCB Eastern Caribbean Central Bank digital currency DCash AML framework financial institutions",
     "crypto", "grc_report,blacklist_report", "ECCB", "Eastern Caribbean"),
    ("CFATF Caribbean AML", "CFATF Caribbean Financial Action Task Force mutual evaluation recommendations AML CFT compliance",
     "AML", "blacklist_report,country_risk", "CFATF", "Caribbean"),
]

OCEANIA_HANDBOOK_QUERIES = [
    ("APRA CPS 234 OC", "APRA Prudential Standard CPS 234 information security requirements Australian authorised deposit-taking institutions insurers",
     "cyber", "cyber_threat_assessment,grc_report", "APRA", "Australia"),
    ("APRA CPS 230 OC", "APRA CPS 230 Operational Risk Management Prudential Standard operational resilience Australia 2025",
     "operational resilience", "physical_security_audit,grc_report", "APRA", "Australia"),
    ("AUSTRAC AML CTF OC", "AUSTRAC AML CTF Act 2006 amended 2024 anti-money laundering counter terrorism financing obligations reporting entities Australia",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "AUSTRAC", "Australia"),
    ("ASIC RG 212 OC", "ASIC Regulatory Guide 212 client money reporting rules breach reporting reconciliation Australia",
     "client assets", "cass_health_check,client_money_segregation", "ASIC", "Australia"),
    ("RBNZ Prudential 2024", "RBNZ Reserve Bank New Zealand Banking Prudential Requirements 2024 capital adequacy liquidity risk",
     "prudential", "grc_report", "RBNZ", "New Zealand"),
    ("FMA AML New Zealand", "FMA New Zealand Financial Markets Authority Anti-Money Laundering Act 2009 requirements supervised entities",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "FMA", "New Zealand"),
    ("RBNZ Cyber NZ", "RBNZ Reserve Bank New Zealand operational resilience cyber risk guidance banks registered entities",
     "cyber", "cyber_threat_assessment,grc_report", "RBNZ", "New Zealand"),
]

CENTRAL_AMERICA_HANDBOOK_QUERIES = [
    ("El Salvador Bitcoin", "El Salvador Bitcoin Law 2021 digital assets framework requirements financial institutions AML compliance",
     "crypto", "grc_report,blacklist_report,country_risk", "SSF", "El Salvador"),
    ("Panama LSPNRFD AML", "Panama Law on Special Supervision Subjects LSPNRFD AML 2023 non-financial businesses SBP requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "SBP", "Panama"),
    ("SUGEF Costa Rica", "SUGEF Superintendencia General de Entidades Financieras Costa Rica Reglamento CONASSIF 15-16 risk management AML",
     "AML", "threat_intelligence_banking,blacklist_report,grc_report", "SUGEF", "Costa Rica"),
    ("CNBS Honduras AML", "CNBS Honduras Comision Nacional de Bancos AML CFT regulations financial institutions requirements CDD",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CNBS", "Honduras"),
    ("GAFILAT AML CA", "GAFILAT FATF-style regional body Latin America Central America AML CFT mutual evaluation requirements correspondent banking",
     "AML", "blacklist_report,country_risk", "GAFILAT", "Central America"),
    ("SIB Guatemala AML", "SIB Superintendencia de Bancos Guatemala AML CFT regulations financial institutions requirements",
     "AML", "threat_intelligence_banking,blacklist_report", "SIB", "Guatemala"),
]

NORTH_AFRICA_HANDBOOK_QUERIES = [
    ("CBE AML Egypt", "CBE Central Bank of Egypt AML CFT Law 80/2002 amended 2023 financial institutions requirements customer due diligence",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CBE", "Egypt"),
    ("CBE Cyber Egypt", "Central Bank of Egypt CBE cyber security framework banks digital banking requirements supervisory circular 2023",
     "cyber", "cyber_threat_assessment,grc_report", "CBE", "Egypt"),
    ("BAM Crypto Morocco", "Bank Al-Maghrib BAM crypto-asset framework Morocco draft 2024 digital assets regulation financial institutions",
     "crypto", "grc_report,blacklist_report", "BAM", "Morocco"),
    ("BAM AML Morocco", "Bank Al-Maghrib BAM Morocco AML CFT regulations financial institutions CDD beneficial ownership requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BAM", "Morocco"),
    ("BCT Tunisia AML", "BCT Banque Centrale de Tunisie Circular 2021-07 digital payments AML CFT requirements financial institutions",
     "AML", "threat_intelligence_banking,blacklist_report", "BCT", "Tunisia"),
    ("MENAFATF North Africa", "MENAFATF Middle East North Africa FATF-style regional body mutual evaluation AML CFT compliance recommendations",
     "AML", "blacklist_report,country_risk", "MENAFATF", "North Africa"),
    ("Bank Algeria AML", "Bank of Algeria AML CFT regulations financial institutions requirements suspicious transaction reporting",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "Bank of Algeria", "Algeria"),
]

WEST_AFRICA_HANDBOOK_QUERIES = [
    ("CBN AML CFT WA", "CBN Anti-Money Laundering Combating Financing Terrorism Regulations Nigeria 2022 financial institutions requirements CDD",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CBN", "Nigeria"),
    ("CBN Cyber Nigeria", "CBN Nigeria cyber security framework financial institutions risk management guidelines banking sector 2023",
     "cyber", "cyber_threat_assessment,grc_report", "CBN", "Nigeria"),
    ("SEC Nigeria Digital Assets", "SEC Nigeria Digital Assets Rules 2022 virtual assets service providers VASP regulation AML requirements",
     "crypto", "grc_report,blacklist_report", "SEC Nigeria", "Nigeria"),
    ("BoG Ghana AML", "Bank of Ghana Payment Systems Act 2019 AML CFT guidance financial institutions customer due diligence requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BoG", "Ghana"),
    ("BCEAO UEMOA AML", "BCEAO Banque Centrale Etats Afrique Ouest Instruction 008-05-2015 AML CFT UEMOA financial institutions requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BCEAO", "West Africa (UEMOA)"),
    ("GIABA West Africa", "GIABA Intergovernmental Action Group Against Money Laundering West Africa mutual evaluation recommendations AML CFT",
     "AML", "blacklist_report,country_risk", "GIABA", "West Africa"),
]

EAST_AFRICA_HANDBOOK_QUERIES = [
    ("CBK AML Kenya", "Central Bank of Kenya CBK AML CFT Guidance Notes 2023 financial institutions suspicious transaction reporting requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CBK", "Kenya"),
    ("CBK Cyber Kenya", "CBK Central Bank Kenya Cybersecurity Guidance 2023 banks digital financial services operational resilience",
     "cyber", "cyber_threat_assessment,grc_report", "CBK", "Kenya"),
    ("BNR Rwanda AML", "BNR National Bank Rwanda AML CFT Law 2021 mobile money regulations financial institutions requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BNR", "Rwanda"),
    ("NBE Ethiopia Digital", "NBE National Bank Ethiopia Directive SBB/62/2021 digital payments mobile banking requirements",
     "AML", "threat_intelligence_banking,blacklist_report", "NBE", "Ethiopia"),
    ("BoU Uganda AML", "Bank of Uganda AML CFT Regulations 2015 financial institutions requirements customer due diligence",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BoU", "Uganda"),
    ("BoT Tanzania AML", "Bank of Tanzania AML CFT regulations financial institutions requirements suspicious transaction reporting",
     "AML", "threat_intelligence_banking,blacklist_report", "BoT", "Tanzania"),
    ("ESAAMLG East Africa", "ESAAMLG Eastern Southern Africa AML CFT mutual evaluation requirements FATF-style regional body East Africa",
     "AML", "blacklist_report,country_risk", "ESAAMLG", "East Africa"),
]

SOUTHERN_AFRICA_HANDBOOK_QUERIES = [
    ("SARB Crypto Directive", "SARB South African Reserve Bank Directive 7/2022 crypto-assets financial sector conduct requirements",
     "crypto", "grc_report,blacklist_report", "SARB", "South Africa"),
    ("FSCA FAIS SA", "FSCA Financial Advisory and Intermediary Services Act FAIS South Africa fit and proper requirements conduct",
     "conduct", "due_diligence,executive_protection", "FSCA", "South Africa"),
    ("PA Capital SA", "PA Prudential Authority South Africa D3 capital adequacy requirements Basel III banks",
     "prudential", "grc_report", "PA", "South Africa"),
    ("SARB FATF Remediation", "South Africa FATF grey list remediation Action Plan 2023-2025 AML CFT obligations financial sector",
     "AML", "blacklist_report,country_risk,threat_intelligence_banking", "SARB", "South Africa"),
    ("BoZ Zambia FinTech", "Bank of Zambia BoZ FinTech Regulatory Sandbox 2023 digital financial services AML compliance requirements",
     "AML", "grc_report,blacklist_report", "BoZ", "Zambia"),
    ("NAMFISA Namibia AML", "NAMFISA Namibia Financial Institutions Supervisory Authority AML CFT requirements non-banking financial institutions",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "NAMFISA", "Namibia"),
    ("ESAAMLG Southern Africa", "ESAAMLG Eastern Southern Africa AML CFT mutual evaluation follow-up Southern Africa FATF compliance",
     "AML", "blacklist_report,country_risk", "ESAAMLG", "Southern Africa"),
]

CENTRAL_AFRICA_HANDBOOK_QUERIES = [
    ("COBAC CEMAC AML", "COBAC Regulation R-2016/01 Credit Risk CEMAC AML CFT Regulation 01/16 Central African states financial institutions",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "COBAC", "Central Africa (CEMAC)"),
    ("BCC DRC Crypto", "BCC Banque Centrale du Congo Instruction 24 crypto-assets virtual currency DRC requirements financial institutions",
     "crypto", "grc_report,blacklist_report", "BCC", "DRC"),
    ("BCC DRC AML", "BCC Banque Centrale Congo AML CFT regulations financial institutions requirements suspicious transaction reporting",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BCC", "DRC"),
    ("BEAC CEMAC supervision", "BEAC Banque des Etats Afrique Centrale CEMAC banking supervision monetary policy AML CFT regulations",
     "AML", "threat_intelligence_banking,blacklist_report", "BEAC", "Central Africa (CEMAC)"),
    ("GABAC Central Africa", "GABAC Action Group Against Money Laundering Central Africa mutual evaluation AML CFT FATF compliance",
     "AML", "blacklist_report,country_risk", "GABAC", "Central Africa"),
]

CENTRAL_ASIA_HANDBOOK_QUERIES = [
    ("NBK AML Kazakhstan", "NBK National Bank Kazakhstan AML CFT Regulation internal control 2022 financial institutions requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "NBK", "Kazakhstan"),
    ("AFSA Client Assets", "AFSA Astana International Financial Centre Authority Client Assets Rulebook AIFC custody segregation requirements",
     "client assets", "cass_health_check,client_money_segregation", "AFSA", "Kazakhstan (AIFC)"),
    ("AFSA AML AIFC", "AFSA AIFC AML CFT rules financial institutions Astana International Financial Centre KYC requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "AFSA", "Kazakhstan (AIFC)"),
    ("CBU Uzbekistan Digital", "CBU Central Bank Uzbekistan Regulation remote banking digital services AML CFT requirements 2023",
     "AML", "threat_intelligence_banking,blacklist_report", "CBU", "Uzbekistan"),
    ("EAG Central Asia AML", "EAG Eurasian Group Money Laundering mutual evaluation recommendations Central Asia FATF compliance requirements",
     "AML", "blacklist_report,country_risk", "EAG", "Central Asia"),
    ("NBKR Kyrgyzstan AML", "NBKR National Bank Kyrgyz Republic AML CFT regulations financial institutions requirements CDD reporting",
     "AML", "threat_intelligence_banking,blacklist_report", "NBKR", "Kyrgyzstan"),
]

CAUCASUS_HANDBOOK_QUERIES = [
    ("NBG AML Georgia", "NBG National Bank Georgia Prudential Supervisory Order 165/2022 AML CFT requirements financial institutions",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "NBG", "Georgia"),
    ("NBG Virtual Assets", "NBG National Bank Georgia virtual asset service provider regulation 2023 AML CFT requirements",
     "crypto", "grc_report,blacklist_report", "NBG", "Georgia"),
    ("CBA AML Armenia", "CBA Central Bank Armenia AML CFT Guidelines 2023 financial institutions requirements customer due diligence",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CBA", "Armenia"),
    ("CBAR AML Azerbaijan", "CBAR Central Bank Azerbaijan AML CFT Law 2023 financial institutions requirements suspicious transaction",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CBAR", "Azerbaijan"),
    ("FIMSA Azerbaijan", "FIMSA Financial Market Supervisory Authority Azerbaijan capital markets insurance supervision requirements",
     "prudential", "grc_report", "FIMSA", "Azerbaijan"),
    ("MONEYVAL Caucasus", "MONEYVAL Council of Europe AML CFT mutual evaluation Georgia Armenia Azerbaijan 5th round follow-up",
     "AML", "blacklist_report,country_risk", "MONEYVAL", "Caucasus"),
]

INDIAN_OCEAN_HANDBOOK_QUERIES = [
    ("Mauritius AML 2024", "Mauritius Financial Services Act AML CFT Act 2024 post-FATF grey list exit requirements financial institutions",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BOM/FSC", "Mauritius"),
    ("FSC Mauritius VAITOS", "FSC Mauritius Virtual Asset and Initial Token Offering Services Act 2021 crypto-asset licensing AML",
     "crypto", "grc_report,blacklist_report", "FSC", "Mauritius"),
    ("FSC Mauritius Client Assets", "FSC Mauritius client assets custody segregation requirements investment dealers collective investment schemes",
     "client assets", "cass_health_check,client_money_segregation", "FSC", "Mauritius"),
    ("Seychelles Digital Assets", "Seychelles Financial Services Authority FSA Digital Assets Framework 2024 virtual asset service providers AML",
     "crypto", "grc_report,blacklist_report", "FSA", "Seychelles"),
    ("CBS Seychelles AML", "Central Bank of Seychelles CBS AML CFT regulations financial institutions requirements suspicious transaction reporting",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "CBS", "Seychelles"),
    ("MMA Maldives AML", "MMA Maldives Monetary Authority AML CFT Regulations 2023 financial institutions requirements customer due diligence",
     "AML", "threat_intelligence_banking,blacklist_report", "MMA", "Maldives"),
    ("ESAAMLG Indian Ocean", "ESAAMLG mutual evaluation Mauritius Seychelles Maldives Comoros AML CFT FATF compliance requirements",
     "AML", "blacklist_report,country_risk", "ESAAMLG", "Indian Ocean Islands"),
]

PACIFIC_ISLANDS_HANDBOOK_QUERIES = [
    ("RBF Fiji AML", "RBF Reserve Bank Fiji Financial Transactions Reporting Act AML guidelines customer due diligence requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "RBF", "Fiji"),
    ("BPNG PNG AML", "BPNG Bank Papua New Guinea AML Act 2015 Anti-Money Laundering requirements financial institutions",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "BPNG", "Papua New Guinea"),
    ("SCPNG PNG Capital Market", "SCPNG Securities Commission Papua New Guinea capital markets conduct supervision requirements",
     "conduct", "grc_report", "SCPNG", "Papua New Guinea"),
    ("VFSC Vanuatu AML", "VFSC Vanuatu Financial Services Commission AML CFT Guidelines 2023 financial institutions requirements",
     "AML", "threat_intelligence_banking,blacklist_report,due_diligence", "VFSC", "Vanuatu"),
    ("APG Pacific AML", "APG Asia Pacific Group Money Laundering mutual evaluation recommendations Pacific Islands AML CFT compliance",
     "AML", "blacklist_report,country_risk", "APG", "Pacific Islands"),
    ("CBSI Solomon Islands", "Central Bank Solomon Islands CBSI AML CFT regulations financial institutions requirements supervision",
     "AML", "threat_intelligence_banking,blacklist_report", "CBSI", "Solomon Islands"),
]


# ═══════════════════════════════════════════════════════════════════════════════
# NEW REGIONS — Seeder Classes
# ═══════════════════════════════════════════════════════════════════════════════

class SouthAsiaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(SOUTH_ASIA_HANDBOOK_QUERIES, "South Asia", "south-asia", _SYS_SOUTH_ASIA)


class SoutheastAsiaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(SOUTHEAST_ASIA_HANDBOOK_QUERIES, "Southeast Asia", "southeast-asia", _SYS_SOUTHEAST_ASIA)


class EasternEuropeHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(EASTERN_EUROPE_HANDBOOK_QUERIES, "Eastern Europe", "eastern-europe", _SYS_EASTERN_EUROPE)


class NordicBalticHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(NORDIC_BALTIC_HANDBOOK_QUERIES, "Nordic & Baltic", "nordic-baltic", _SYS_NORDIC_BALTIC)


class CaribbeanHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(CARIBBEAN_HANDBOOK_QUERIES, "Caribbean", "caribbean", _SYS_CARIBBEAN)


class OceaniaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(OCEANIA_HANDBOOK_QUERIES, "Oceania", "oceania", _SYS_OCEANIA)


class CentralAmericaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(CENTRAL_AMERICA_HANDBOOK_QUERIES, "Central America", "central-america", _SYS_CENTRAL_AMERICA)


class NorthAfricaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(NORTH_AFRICA_HANDBOOK_QUERIES, "North Africa", "north-africa", _SYS_NORTH_AFRICA)


class WestAfricaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(WEST_AFRICA_HANDBOOK_QUERIES, "West Africa", "west-africa", _SYS_WEST_AFRICA)


class EastAfricaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(EAST_AFRICA_HANDBOOK_QUERIES, "East Africa", "east-africa", _SYS_EAST_AFRICA)


class SouthernAfricaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(SOUTHERN_AFRICA_HANDBOOK_QUERIES, "Southern Africa", "southern-africa", _SYS_SOUTHERN_AFRICA)


class CentralAfricaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(CENTRAL_AFRICA_HANDBOOK_QUERIES, "Central Africa", "central-africa", _SYS_CENTRAL_AFRICA)


class CentralAsiaHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(CENTRAL_ASIA_HANDBOOK_QUERIES, "Central Asia", "central-asia", _SYS_CENTRAL_ASIA)


class CaucasusHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(CAUCASUS_HANDBOOK_QUERIES, "Caucasus", "caucasus", _SYS_CAUCASUS)


class IndianOceanHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(INDIAN_OCEAN_HANDBOOK_QUERIES, "Indian Ocean Islands", "indian-ocean", _SYS_INDIAN_OCEAN)


class PacificIslandsHandbookSeeder(RegionalHandbookSeeder):
    def __init__(self):
        super().__init__(PACIFIC_ISLANDS_HANDBOOK_QUERIES, "Pacific Islands", "pacific-islands", _SYS_PACIFIC_ISLANDS)


# ── All-regions convenience list ─────────────────────────────────────────────
ALL_REGIONAL_SEEDERS = [
    EUHandbookSeeder,
    APACHandbookSeeder,
    AmericasHandbookSeeder,
    AfricaHandbookSeeder,
    MiddleEastHandbookSeeder,
    SouthAsiaHandbookSeeder,
    SoutheastAsiaHandbookSeeder,
    EasternEuropeHandbookSeeder,
    NordicBalticHandbookSeeder,
    CaribbeanHandbookSeeder,
    OceaniaHandbookSeeder,
    CentralAmericaHandbookSeeder,
    NorthAfricaHandbookSeeder,
    WestAfricaHandbookSeeder,
    EastAfricaHandbookSeeder,
    SouthernAfricaHandbookSeeder,
    CentralAfricaHandbookSeeder,
    CentralAsiaHandbookSeeder,
    CaucasusHandbookSeeder,
    IndianOceanHandbookSeeder,
    PacificIslandsHandbookSeeder,
]

REGION_SEEDER_MAP: dict[str, type] = {
    "eu":              EUHandbookSeeder,
    "europe":          EUHandbookSeeder,
    "apac":            APACHandbookSeeder,
    "asia-pacific":    APACHandbookSeeder,
    "americas":        AmericasHandbookSeeder,
    "north-america":   AmericasHandbookSeeder,
    "latin-america":   AmericasHandbookSeeder,
    "africa":          AfricaHandbookSeeder,
    "middle-east":     MiddleEastHandbookSeeder,
    "mena":            MiddleEastHandbookSeeder,
    "south-asia":      SouthAsiaHandbookSeeder,
    "southeast-asia":  SoutheastAsiaHandbookSeeder,
    "eastern-europe":  EasternEuropeHandbookSeeder,
    "nordic-baltic":   NordicBalticHandbookSeeder,
    "caribbean":       CaribbeanHandbookSeeder,
    "oceania":         OceaniaHandbookSeeder,
    "central-america": CentralAmericaHandbookSeeder,
    "north-africa":    NorthAfricaHandbookSeeder,
    "west-africa":     WestAfricaHandbookSeeder,
    "east-africa":     EastAfricaHandbookSeeder,
    "southern-africa": SouthernAfricaHandbookSeeder,
    "central-africa":  CentralAfricaHandbookSeeder,
    "central-asia":    CentralAsiaHandbookSeeder,
    "caucasus":        CaucasusHandbookSeeder,
    "indian-ocean":    IndianOceanHandbookSeeder,
    "pacific-islands": PacificIslandsHandbookSeeder,
}
