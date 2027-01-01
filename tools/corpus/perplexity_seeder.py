"""
GovRisk Corpus Seeder — AI-powered
Queries the multi-provider AI connector for specific regulatory rules and stores
structured responses as CorpusChunks. Works with Cohere, Groq, Cerebras, Gemini,
Anthropic — whichever provider answers first. No live-search needed: regulatory
handbook text is stable and well-represented in LLM training data.
"""

import os
import time
from typing import AsyncIterator

from dotenv import load_dotenv

load_dotenv()

from .scraper_base import CorpusChunk, CorpusScraper

# ---------------------------------------------------------------------------
# FCA CASS/Handbook rule queries — the specific rules every CASS report needs
# ---------------------------------------------------------------------------

FCA_RULE_QUERIES = [
    # CASS 6 — Custody
    ("CASS 6", "CASS 6 custody asset segregation requirements FCA Handbook safe custody assets", "CASS 6", "cass_health_check,due_diligence"),
    ("CASS 6.1", "CASS 6.1 application scope custody asset rules FCA", "CASS 6", "cass_health_check"),
    ("CASS 6.2", "CASS 6.2 FCA custody asset registration firm requirements", "CASS 6", "cass_health_check"),
    ("CASS 6.6", "CASS 6.6 FCA reconciliation safe custody records requirements", "CASS 6", "cass_health_check"),
    # CASS 7 — Client Money
    ("CASS 7", "CASS 7 client money rules FCA Handbook segregation requirements overview", "CASS 7", "cass_health_check,client_money_segregation"),
    ("CASS 7.1", "CASS 7.1 client money application scope FCA authorised firms", "CASS 7", "client_money_segregation"),
    ("CASS 7.3", "CASS 7.3 FCA client money trust statutory trust segregation", "CASS 7", "client_money_segregation"),
    ("CASS 7.9", "CASS 7.9 FCA primary pooling event secondary pooling client money distribution", "CASS 7", "cass_resolution_pack"),
    ("CASS 7.11", "CASS 7.11 FCA client money bank acknowledgement letter CASS 7 third party", "CASS 7", "client_money_segregation"),
    ("CASS 7.13", "CASS 7.13 FCA client money reconciliation internal external requirements", "CASS 7", "cass_health_check"),
    ("CASS 7.15", "CASS 7.15 FCA client money received paid out treatment mixed remittance", "CASS 7", "client_money_segregation"),
    ("CASS 7.16", "CASS 7.16 FCA client money outstanding items reconciliation discrepancy", "CASS 7", "cass_health_check"),
    # CASS 7A
    ("CASS 7A", "CASS 7A FCA client money distribution transfer insolvency rules", "CASS 7A", "cass_resolution_pack"),
    # CASS 10
    ("CASS 10", "CASS 10 FCA CASS resolution pack requirements contents client asset return", "CASS 10", "cass_resolution_pack"),
    ("CASS 10.2", "CASS 10.2 FCA CASS resolution pack contents record keeping requirements", "CASS 10", "cass_resolution_pack"),
    # CASS 1A
    ("CASS 1A", "CASS 1A FCA CASS operational oversight function COOF requirements", "CASS", "cass_oversight"),
    # COOP/SYSC
    ("SYSC 4.1", "SYSC 4.1 FCA senior management arrangements governance internal control", "governance", "grc_report,executive_protection"),
    ("SYSC 6.1", "SYSC 6.1 FCA compliance function requirements financial services", "compliance", "grc_report"),
    ("SYSC 7.1", "SYSC 7.1 FCA risk management systems internal control requirements", "risk", "grc_report"),
    # SUP 15
    ("SUP 15.3", "SUP 15.3 FCA notification rules breach reporting requirements firms", "supervision", "fca_incident_response,cass_breach_log"),
    ("SUP 15.7", "SUP 15.7 FCA CASS breach notification 72 hours operational incident", "supervision", "fca_incident_response"),
    # SM&CR
    ("SM&CR", "FCA SM&CR Senior Manager Certification Regime individual accountability conduct rules", "SM&CR", "executive_protection,grc_report"),
    ("FIT", "FCA FIT sourcebook fit and proper test approved persons criteria", "SM&CR", "due_diligence,executive_protection"),
    # DEPP
    ("DEPP 6", "FCA DEPP 6 enforcement policy financial penalty disgorgement public censure", "enforcement", "cass_breach_log,fca_incident_response"),
    # PS21/3
    ("PS21/3", "FCA PS21/3 operational resilience policy statement impact tolerances important business services", "operational resilience", "physical_security_audit,cyber_threat_assessment"),
    ("CBEST", "Bank of England CBEST cyber resilience framework intelligence-led penetration testing", "cyber", "cyber_threat_assessment"),
    # Country risk / sanctions
    ("OFSI sanctions", "OFSI UK financial sanctions regime asset freeze designation enforcement penalties", "sanctions", "country_risk,blacklist_report"),
    ("FATF 40 Recs", "FATF 40 Recommendations AML CFT risk-based approach customer due diligence", "AML", "blacklist_report,threat_intelligence_banking"),
    ("AML UK", "FCA AML CTF requirements SYSC financial crime controls UK banks brokers", "AML", "threat_intelligence_banking,blacklist_report"),
    # GRC
    ("Governance FCA", "FCA governance requirements board senior management responsibility culture", "governance", "grc_report,grc_panel"),
    ("Third party FCA", "FCA outsourcing third party oversight requirements critical important functions", "outsourcing", "grc_third_party_oversight,due_diligence"),
]

# Additional FCA / UK regulatory queries for GRC, country risk, all regions
FCA_RULE_QUERIES_2 = [
    # Country risk / AML enhanced
    ("JMLSG Guidance", "JMLSG guidance on money laundering UK financial institutions due diligence requirements", "AML", "threat_intelligence_banking,blacklist_report,country_risk"),
    ("OFSI Sanctions", "OFSI UK financial sanctions regime asset freeze designation enforcement penalties requirements", "sanctions", "country_risk,blacklist_report"),
    ("EDD PEP", "FCA enhanced due diligence politically exposed persons PEP requirements SYSC financial crime", "AML", "due_diligence,country_risk"),
    # GRC — global standards applied to all reports/regions
    ("ISO 37301", "ISO 37301 compliance management system requirements financial services implementation", "compliance", "grc_report,grc_compliance_mgmt"),
    ("COSO ERM", "COSO enterprise risk management framework ERM financial services risk appetite governance", "risk", "grc_report,grc_enterprise_risk"),
    ("ISO 27001", "ISO 27001 information security management system ISMS requirements financial services", "cyber", "cyber_threat_assessment,grc_report"),
    ("NIST CSF", "NIST cybersecurity framework identify protect detect respond recover financial sector", "cyber", "cyber_threat_assessment"),
    ("DORA", "EU DORA Digital Operational Resilience Act requirements financial entities ICT risk management", "operational resilience", "cyber_threat_assessment,physical_security_audit"),
    # Physical security
    ("Physical Security FCA", "FCA PS6/21 physical operational resilience requirements banking branch office data centre", "physical security", "physical_security_audit"),
    ("BCP DR", "business continuity planning BCP disaster recovery DR regulatory requirements financial services FCA", "operational resilience", "physical_security_audit,grc_report"),
    # Threat intelligence
    ("CBEST Framework", "Bank of England CBEST intelligence-led cyber resilience testing framework TIBER-EU", "cyber", "cyber_threat_assessment"),
    ("Insider Threat", "insider threat financial services regulatory requirements FCA SYSC controls monitoring", "risk", "threat_intelligence_banking,executive_protection"),
    ("Fraud Prevention FCA", "FCA authorised push payment APP fraud prevention liability reimbursement requirements", "fraud", "threat_intelligence_banking"),
    # Africa-specific
    ("FATF ESAAMLG", "ESAAMLG Eastern Southern Africa AML CFT mutual evaluation requirements", "AML", "blacklist_report,country_risk"),
    ("CBN AML Nigeria", "CBN Nigeria anti-money laundering CFT regulations bank verification number BVN requirements", "AML", "threat_intelligence_banking,blacklist_report"),
    ("SARB PruD", "SARB Prudential Authority South Africa Banks Act prudential requirements capital liquidity", "banking regulation", "grc_report"),
    # APAC-specific
    ("MAS TRM", "MAS Singapore Technology Risk Management Guidelines TRM financial institutions cyber resilience", "cyber", "cyber_threat_assessment"),
    ("HKMA ORSO", "HKMA Supervisory Policy Manual TM-G-1 general principles technology risk management", "cyber", "cyber_threat_assessment"),
    ("ASIC Client Money", "ASIC client money reporting rules RG 212 requirements reconciliation breach reporting Australia", "CASS", "cass_health_check,client_money_segregation"),
    # Americas-specific
    ("SEC 15c3-3", "SEC Rule 15c3-3 customer protection rule possession control requirements broker-dealer", "client assets", "cass_health_check,client_money_segregation"),
    ("CFTC 1.20", "CFTC Rule 1.20 FCM customer fund segregation requirements daily reconciliation", "client assets", "client_money_segregation"),
    ("FinCEN AML", "FinCEN Bank Secrecy Act AML program requirements CDD customer due diligence rule", "AML", "threat_intelligence_banking,blacklist_report"),
]

# Global / FATF (blocked on direct scrape)
GLOBAL_RULE_QUERIES = [
    ("FATF blacklist", "FATF high-risk jurisdictions subject to increased monitoring grey list black list 2024 2025", "AML", "blacklist_report,country_risk", "FATF", "Global", "global"),
    ("FATF 40 AML", "FATF Recommendation 10 customer due diligence CDD requirements financial institutions", "AML", "threat_intelligence_banking", "FATF", "Global", "global"),
    ("FATF 15 PEPs", "FATF Recommendation 12 politically exposed persons PEP enhanced due diligence", "AML", "due_diligence,country_risk", "FATF", "Global", "global"),
    ("FATF 20 STR", "FATF Recommendation 20 suspicious transaction reporting STR financial institutions", "AML", "threat_intelligence_banking", "FATF", "Global", "global"),
    ("FATF wire transfer", "FATF Recommendation 16 wire transfer travel rule originator beneficiary information", "AML", "threat_intelligence_banking", "FATF", "Global", "global"),
    ("BIS capital", "Basel III capital requirements CET1 leverage ratio liquidity coverage ratio LCR NSFR", "banking supervision", "grc_report", "BIS/BCBS", "Global", "global"),
    ("FSB resolution", "FSB Key Attributes effective resolution regimes systemically important financial institutions", "financial stability", "grc_report", "FSB", "Global", "global"),
    ("FSB cyber", "FSB cyber incident reporting financial institutions lexicon G7 cyber expert group", "cyber", "cyber_threat_assessment", "FSB", "Global", "global"),
]


_SYSTEM_FCA = (
    "You are a UK financial regulatory expert specialising in FCA rules and CASS sourcebook. "
    "Provide a precise, technical summary of the specific regulatory rule asked about. "
    "Include: exact rule reference, what it requires, who it applies to, and key compliance obligations. "
    "Be factual and concise (200-300 words). No markdown headers."
)

_SYSTEM_GLOBAL = (
    "You are an international regulatory compliance expert. "
    "Provide a precise, factual summary of the global standard or requirement asked about. "
    "Include exact references, what it requires, and compliance obligations. "
    "Reference FATF, BIS, FSB, IOSCO etc. as appropriate. (200-300 words). No markdown headers."
)


class PerplexityCorpusSeeder(CorpusScraper):
    """
    Seeds the corpus by querying the multi-provider AI connector for specific rules.
    Uses Cohere / Groq / Cerebras / Gemini / Anthropic — whichever answers first.
    No live web search needed: regulatory text is stable in LLM training data.
    """

    def __init__(self, queries: list = None, rate_limit_rps: float = 0.5):
        super().__init__(rate_limit_rps=rate_limit_rps)
        self._queries = queries or FCA_RULE_QUERIES

    @property
    def jurisdiction(self) -> str:
        return "UK"

    @property
    def region(self) -> str:
        return "uk"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        import asyncio
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ai_connector import chat_regulatory

        for rule_ref, query, category, tags in self._queries:
            await asyncio.sleep(2.0)
            try:
                chunk = await asyncio.to_thread(
                    self._query_rule, chat_regulatory, rule_ref, query, category, tags
                )
                if chunk:
                    yield chunk
            except Exception as e:
                print(f"  [Seeder] {rule_ref}: {e}")

    def _query_rule(self, chat_fn, rule_ref: str, query: str, category: str, tags: str) -> CorpusChunk | None:
        try:
            result = chat_fn(
                messages=[{"role": "user", "content": query}],
                system_prompt=_SYSTEM_FCA,
                max_tokens=500,
            )
            text = (result.get("content") or "").strip()
            if not text or len(text) < 80:
                return None

            url = f"https://www.handbook.fca.org.uk/handbook/{rule_ref.replace(' ', '/').replace('.', '/')}/"
            return CorpusChunk(
                source="FCA Handbook (AI-sourced)",
                regulator="FCA",
                sourcebook=rule_ref.split(" ")[0] if " " in rule_ref else rule_ref,
                rule_ref=rule_ref,
                rule_type="FCA Rule",
                jurisdiction="UK",
                region="uk",
                text=text,
                title=f"{rule_ref} — {query[:60]}",
                url=url,
                tags=tags,
                category=category,
                severity_signal="HIGH" if any(w in text.lower() for w in ["must", "breach", "fail", "penalty"]) else "MEDIUM",
            )
        except Exception as e:
            print(f"    Seeder error for {rule_ref}: {e}")
            return None


class GlobalPerplexitySeeder(PerplexityCorpusSeeder):
    """Seeds global regulatory corpus (FATF, BIS, FSB) using AI connector."""

    def __init__(self, rate_limit_rps: float = 0.5):
        super().__init__(rate_limit_rps=rate_limit_rps)

    @property
    def jurisdiction(self) -> str:
        return "Global"

    @property
    def region(self) -> str:
        return "global"

    async def scrape(self) -> AsyncIterator[CorpusChunk]:
        import asyncio
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ai_connector import chat_regulatory

        for rule_ref, query, category, tags, regulator, jur, region in GLOBAL_RULE_QUERIES:
            await asyncio.sleep(2.0)
            try:
                chunk = await asyncio.to_thread(
                    self._query_global, chat_regulatory, rule_ref, query, category, tags, regulator, jur, region
                )
                if chunk:
                    yield chunk
            except Exception as e:
                print(f"  [GlobalSeeder] {rule_ref}: {e}")

    def _query_global(self, chat_fn, rule_ref, query, category, tags, regulator, jurisdiction, region) -> CorpusChunk | None:
        try:
            result = chat_fn(
                messages=[{"role": "user", "content": query}],
                system_prompt=_SYSTEM_GLOBAL,
                max_tokens=500,
            )
            text = (result.get("content") or "").strip()
            if not text or len(text) < 80:
                return None

            return CorpusChunk(
                source=f"{regulator} (AI-sourced)",
                regulator=regulator,
                sourcebook=regulator,
                rule_ref=rule_ref,
                rule_type="International Standard",
                jurisdiction=jurisdiction,
                region=region,
                text=text,
                title=f"{rule_ref} — {query[:60]}",
                url="",
                tags=tags,
                category=category,
                severity_signal="HIGH" if "blacklist" in tags or "must" in text.lower() else "MEDIUM",
            )
        except Exception as e:
            print(f"    GlobalSeeder error for {rule_ref}: {e}")
            return None


class Round2Seeder(PerplexityCorpusSeeder):
    """Second seed batch — GRC, country risk, Africa, APAC specifics, Americas."""

    def __init__(self, rate_limit_rps: float = 0.5):
        super().__init__(queries=FCA_RULE_QUERIES_2, rate_limit_rps=rate_limit_rps)

    @property
    def jurisdiction(self) -> str:
        return "Global"

    @property
    def region(self) -> str:
        return "global"

    def _query_rule(self, chat_fn, rule_ref, query, category, tags) -> "CorpusChunk | None":
        # For multi-region rules, don't set UK-specific jurisdiction
        try:
            import sys
            result = chat_fn(
                messages=[{"role": "user", "content": query}],
                system_prompt=(
                    "You are a global financial regulatory compliance expert. "
                    "Provide a precise, factual summary of the specific standard or requirement. "
                    "Include: exact reference, what it requires, who it applies to, compliance obligations. "
                    "Be factual and concise (200-300 words). No markdown headers."
                ),
                max_tokens=500,
            )
            text = (result.get("content") or "").strip()
            if not text or len(text) < 80:
                return None

            from .scraper_base import CorpusChunk
            return CorpusChunk(
                source=f"{rule_ref} (AI-sourced)",
                regulator=rule_ref.split(" ")[0],
                sourcebook=rule_ref,
                rule_ref=rule_ref,
                rule_type="Regulatory Standard",
                jurisdiction="Global",
                region="global",
                text=text,
                title=f"{rule_ref} — {query[:60]}",
                url="",
                tags=tags,
                category=category,
                severity_signal="HIGH" if any(w in text.lower() for w in ["must", "breach", "fail", "penalty", "mandatory"]) else "MEDIUM",
            )
        except Exception as e:
            print(f"    Seeder error for {rule_ref}: {e}")
            return None
