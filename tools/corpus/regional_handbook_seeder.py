"""
Regional Regulatory Handbook Seeder — AI-powered corpus seeding for all regions.

Each seeder class covers the primary regulatory handbook/rulebook for its region,
equivalent to how FCA Handbook is seeded for UK. Reports running in each region
will reference the correct regulatory framework when generating findings.

Regions covered:
  - EU          : MiFID II, DORA, AMLD6, CRD V, EMIR, ESMA, EBA
  - Asia-Pacific : MAS, HKMA, ASIC/APRA, RBI, JFSA
  - Americas     : SEC, CFTC, FinCEN, OSFI, FINTRAC
  - Africa       : CBN, SARB/FSCA, CBK, FSCA, ESAAMLG
  - Middle East  : DFSA (Dubai), ADGM/FSRA, SAMA, CBUAE, QFCRA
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
        from ai_connector import chat_regulatory

        for rule_ref, query, category, tags, regulator, country in self._queries:
            await asyncio.sleep(2.5)
            try:
                chunk = await asyncio.to_thread(
                    self._query_rule, chat_regulatory,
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


# ── All-regions convenience list ─────────────────────────────────────────────
ALL_REGIONAL_SEEDERS = [
    EUHandbookSeeder,
    APACHandbookSeeder,
    AmericasHandbookSeeder,
    AfricaHandbookSeeder,
    MiddleEastHandbookSeeder,
]

REGION_SEEDER_MAP: dict[str, type] = {
    "eu":           EUHandbookSeeder,
    "europe":       EUHandbookSeeder,
    "apac":         APACHandbookSeeder,
    "asia-pacific": APACHandbookSeeder,
    "americas":     AmericasHandbookSeeder,
    "north-america":AmericasHandbookSeeder,
    "africa":       AfricaHandbookSeeder,
    "middle-east":  MiddleEastHandbookSeeder,
    "mena":         MiddleEastHandbookSeeder,
}
