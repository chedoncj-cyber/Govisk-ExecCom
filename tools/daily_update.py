"""
Govisk ExecCom — Daily Regulatory Intelligence Update
Scans 29+ regulatory topics across 6 regions in parallel.
All queries target official government/regulatory handbook websites.

Regions: UK · North America · Europe · Latin America · Asia-Pacific · Africa
Writes:  .tmp/daily_intelligence.json

Run:  python tools/daily_update.py [--no-scan]
Task: Windows Task Scheduler "Govisk ExecCom Daily Update" at 07:00
API:  GET /api/daily-briefing  •  POST /api/daily-update (SSE)
"""
import argparse
import io
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

# Force UTF-8 stdout so emoji/unicode lines don't crash on Windows cp1252
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
else:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE_DIR = Path(__file__).parent.parent
_data_root = os.getenv("DATA_DIR")
TMP_DIR = Path(_data_root) if _data_root else BASE_DIR / ".tmp"
TMP_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(Path(__file__).parent))
from dotenv import load_dotenv
load_dotenv(dotenv_path=BASE_DIR / ".env")

# ─────────────────────────────────────────────────────────────────────────────
# TOPICS  —  7 UK  ·  3 North America  ·  3 Europe  ·  3 Latin America
#            6 Asia-Pacific  ·  4 Africa  =  26 total
# All queries target official government/regulatory handbook websites directly.
# ─────────────────────────────────────────────────────────────────────────────
TOPICS = [

    # ═════════════════════════════════════════════════════════════════════════
    # UK / FCA
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "fca_enforcement",
        "title": "FCA Enforcement Priorities",
        "icon": "⚖",
        "category": "enforcement",
        "region": "UK",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the FCA's current enforcement priorities for UK regulated firms? "
            "Summarise the most significant FCA Final Notices from 2023-2024, the rule breaches "
            "most commonly cited, and what compliance failures attract the largest penalties. "
            "Include 3-5 specific enforcement cases with penalty amounts and rules breached."
        ),
    },
    {
        "id": "cass_updates",
        "title": "CASS Key Rules & Requirements",
        "icon": "📋",
        "category": "rules",
        "region": "UK",
        "preferred_providers": ["LLM7", "Mistral", "Perplexity"],
        "query": (
            "Summarise the most important current FCA CASS rules that firms must comply with. "
            "Cover CASS 7 client money reconciliation requirements, CASS 6 custody safeguarding, "
            "CASS 10 resolution packs, CASS 15 payment safeguarding, and the 2025-2026 changes "
            "including retail client interest obligations and custodian selection record-keeping. "
            "List the top 5 compliance actions firms must take."
        ),
    },
    {
        "id": "smcr_cocon",
        "title": "SM&CR & COCON Obligations",
        "icon": "👤",
        "category": "regime",
        "region": "UK",
        "preferred_providers": ["LLM7", "Mistral", "Groq"],
        "query": (
            "What are the key SM&CR Senior Manager obligations for CASS firms in the UK? "
            "Explain the CASS Operational Oversight Function prescribed responsibility, "
            "COCON conduct rules that apply to CASS, non-financial misconduct expectations "
            "under COCON 1.1.7FR, and how the FCA has been enforcing SM&CR recently. "
            "Include what documents Senior Managers must maintain."
        ),
    },
    {
        "id": "op_resilience",
        "title": "Operational Resilience Requirements",
        "icon": "🛡",
        "category": "cyber",
        "region": "UK",
        "preferred_providers": ["LLM7", "Mistral", "Groq"],
        "query": (
            "What must UK financial services firms do to meet FCA operational resilience requirements? "
            "Cover PS21/3 important business service mapping, impact tolerances, self-assessment, "
            "CBEST cyber resilience testing eligibility, third-party and outsourcing risk under "
            "PS26/2, and the DORA requirements applying to UK firms. "
            "List the 5 most critical operational resilience actions."
        ),
    },
    {
        "id": "client_money_market",
        "title": "Client Money & Custody Risks",
        "icon": "£",
        "category": "cass",
        "region": "UK",
        "preferred_providers": ["LLM7", "Perplexity", "Mistral"],
        "query": (
            "What are the most common CASS client money and custody failures identified by the FCA? "
            "Describe the top reconciliation control weaknesses, the most frequent acknowledgement "
            "letter failures, concentration risk issues, and what the FCA expects firms to do about "
            "the new CASS 7.11.32R retail client interest rule and CASS 6.3.2A R custodian "
            "selection grounds recording requirement. Include a practical compliance checklist."
        ),
    },
    {
        "id": "consumer_duty",
        "title": "Consumer Duty for CASS Firms",
        "icon": "🏛",
        "category": "consumer",
        "region": "UK",
        "preferred_providers": ["Mistral", "LLM7", "Groq"],
        "query": (
            "How does FCA Consumer Duty apply to CASS firms holding client money and custody assets? "
            "Explain the four Consumer Duty outcomes, what the FCA expects in outcomes monitoring, "
            "price and value fair treatment for client money interest, the Consumer Support outcome "
            "and what it means for CASS operational processes. "
            "List 5 specific Consumer Duty obligations for investment firms."
        ),
    },
    {
        "id": "ps26_incident",
        "title": "Incident & Third-Party Reporting",
        "icon": "📡",
        "category": "incident",
        "region": "UK",
        "preferred_providers": ["Perplexity", "LLM7", "Groq"],
        "query": (
            "What are the FCA requirements for operational incident reporting and third-party risk? "
            "Explain the current FCA regime for notifying the regulator of operational incidents, "
            "what triggers a material outsourcing notification, DORA requirements for UK-connected "
            "firms, and the timeline for the PS26/2 enhanced incident reporting regime "
            "taking effect March 2027. Include what records firms must keep."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # North America — USA (Fed · SEC · OCC · FDIC · CFTC) + Canada (OSFI · FINTRAC)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "sec_finra",
        "title": "USA — SEC, FINRA, CFTC",
        "icon": "🏛",
        "category": "north_america",
        "region": "North America",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "From sec.gov, finra.org, and cftc.gov: what are the latest regulatory priorities, "
            "examination findings, and enforcement actions from the SEC, FINRA, and CFTC for "
            "US broker-dealers, investment advisers, and custodians? "
            "Cover the SEC's current examination priorities, Regulation Best Interest (Reg BI) "
            "compliance deficiencies, SEC Rule 15c3-3 client asset safeguarding requirements, "
            "FINRA regulatory notices on operations and custody, CFTC derivatives compliance, "
            "and recent penalty amounts in enforcement actions."
        ),
    },
    {
        "id": "us_banking_federal",
        "title": "USA — Fed, OCC, FDIC & AML",
        "icon": "🏦",
        "category": "north_america",
        "region": "North America",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "From federalreserve.gov, occ.gov, fdic.gov, fincen.gov, and ofac.treas.gov: "
            "what are the latest supervisory priorities, guidance, and enforcement actions "
            "from the Federal Reserve System, OCC, FDIC, FinCEN, and OFAC? "
            "Cover Federal Reserve supervision of bank holding companies, OCC supervisory focus "
            "for national banks and federal savings associations, FDIC safety-and-soundness priorities, "
            "FinCEN beneficial ownership reporting under the Corporate Transparency Act, "
            "and OFAC SDN list updates and recent civil monetary penalties."
        ),
    },
    {
        "id": "canada_osfi",
        "title": "Canada — CIRO, OSFI, OSC/AMF & FINTRAC",
        "icon": "🍁",
        "category": "north_america",
        "region": "North America",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "From ciro.ca, osfi-bsif.gc.ca, osc.ca, lautorite.qc.ca, and fintrac-canafe.gc.ca: "
            "what are the latest regulatory guidance and compliance requirements from CIRO, OSFI, "
            "and FINTRAC for Canadian financial institutions? "
            "CIRO (Canadian Investment Regulatory Organization — formed 2023 from IIROC and MFDA merger) "
            "governs investment dealers and mutual fund dealers: cover CIRO Dealer Member Rules on "
            "client asset segregation, trust accounts for free credit balances, Form 1 capital reporting, "
            "and CIRO enforcement actions. "
            "Cover OSFI Guideline B-10 third-party risk management, OSFI E-23 operational "
            "resilience, FINTRAC AML/ATF reporting requirements, recent FINTRAC penalties, "
            "and how CIRO client asset rules compare to UK CASS 6/7."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # Europe — EU (ESMA/EBA/ECB) · Germany (BaFin) · France (AMF/ACPR)
    #          Ireland (CBI) · Luxembourg (CSSF) · Switzerland (FINMA)
    # MiFID II · EMIR · DORA · PSD2/PSD3 · EMD2
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "esma_mifid",
        "title": "EU — ESMA, EBA & ECB Banking Supervision",
        "icon": "🇪🇺",
        "category": "europe",
        "region": "Europe",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "From esma.europa.eu, eba.europa.eu, and bankingsupervision.europa.eu: "
            "what are the latest regulatory guidance, Q&As, and enforcement actions from ESMA, EBA, "
            "and the ECB's Single Supervisory Mechanism (SSM)? "
            "MiFID II is the EU equivalent of UK CASS for investment firms — cover: "
            "ESMA guidance on MiFID II Article 16 + Delegated Regulation (EU) 2017/593 client asset "
            "segregation requirements (EU equivalent of UK CASS 6/7), "
            "the key difference from UK CASS: EU relies on statutory segregation under civil law (no trust), "
            "less prescriptive than the UK CASS Sourcebook, "
            "EBA guidelines on outsourcing and operational resilience, "
            "ECB SSM supervisory priorities for significant institutions, "
            "EU DORA (Digital Operational Resilience Act) implementation status and upcoming deadlines, "
            "EU AML package — AMLA (Anti-Money Laundering Authority) setup timeline, "
            "and recent ESMA/EBA enforcement and fine data."
        ),
    },
    {
        "id": "eu_psd3_emar",
        "title": "EU — PSD3, EMAR & E-Money Safeguarding",
        "icon": "🇪🇺",
        "category": "europe",
        "region": "Europe",
        "preferred_providers": ["Perplexity", "Groq", "Cohere"],
        "query": (
            "From ec.europa.eu, esma.europa.eu, and eba.europa.eu: "
            "what is the current status of PSD3 (Payment Services Directive 3) and EMAR "
            "(E-Money and Payments Institutional Regulation) in the EU, and how do these replace "
            "PSD2 and the E-Money Directive for safeguarding client funds? "
            "EU payment institutions must segregate client funds in dedicated bank accounts or "
            "cover them with insurance — this is the EU equivalent of UK PSRs 2017 / CASS 15. "
            "Cover: PSD3 safeguarding rules timeline and key changes from PSD2, "
            "EMAR requirements for e-money institutions and how they compare to UK EMRs, "
            "recent NCA enforcement on payment institution safeguarding failures across the EU, "
            "and MiCA (Markets in Crypto-Assets Regulation) implementation status for crypto-asset "
            "service providers."
        ),
    },
    {
        "id": "bafin_amf_cbi",
        "title": "Europe — BaFin, AMF/ACPR, CBI, CSSF & FINMA",
        "icon": "🌍",
        "category": "europe",
        "region": "Europe",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "From bafin.de, amf-france.org, acpr.banque-france.fr, centralbank.ie, "
            "cssf.lu, and finma.ch: "
            "what are the latest enforcement actions, supervisory priorities, and rule updates "
            "from Europe's major national financial regulators? "
            "Cover: BaFin Germany MiFID II client asset enforcement and WpHG breaches, "
            "AMF France market integrity enforcement and client money findings, "
            "ACPR France banking supervision and AML enforcement, "
            "Central Bank of Ireland (CBI) Client Asset Regulations 2015 enforcement — "
            "CBI rules most closely mirror UK CASS and are particularly relevant post-Brexit, "
            "CSSF Luxembourg fund manager and UCITS client asset requirements, "
            "FINMA Switzerland FinSA/FinIA client protection enforcement, "
            "and any EU-wide coordination on MiFID II client asset supervision."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # Latin America — Brazil · Mexico · Colombia · Chile · Peru · Argentina
    # Regional body: GAFILAT
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "brazil_cvm",
        "title": "Brazil — BCB & CVM",
        "icon": "🌎",
        "category": "latin_america",
        "region": "Latin America",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "From bcb.gov.br and cvm.gov.br: what are the latest regulatory updates and compliance "
            "requirements from Brazil's Banco Central do Brasil (BCB) and the Comissão de Valores "
            "Mobiliários (CVM)? "
            "Cover BCB operational resilience circulars, BCB's integration of local payment systems "
            "(PIX regulation), CVM Resolution 175 for investment funds and client asset segregation, "
            "CVM enforcement actions and penalty amounts, COAF AML reporting obligations, "
            "and key compliance requirements for international firms with Brazil operations."
        ),
    },
    {
        "id": "mexico_cnbv",
        "title": "Mexico — Banco de México & CNBV",
        "icon": "🌎",
        "category": "latin_america",
        "region": "Latin America",
        "preferred_providers": ["Perplexity", "Cerebras", "Groq"],
        "query": (
            "From banxico.org.mx and cnbv.gob.mx: what are the latest regulatory requirements "
            "and enforcement actions from Mexico's Banco de México (central bank) and the Comisión "
            "Nacional Bancaria y de Valores (CNBV)? "
            "Cover Banco de México payment system and currency regulations, CNBV securities firm "
            "licensing and client asset protection rules, CNBV AML obligations under LFPIORPI, "
            "recent CNBV enforcement actions and administrative sanctions, "
            "Mexico's Fintech Law regulatory framework, and FATF compliance status."
        ),
    },
    {
        "id": "latam_andes",
        "title": "Colombia · Chile · Peru · Argentina",
        "icon": "🌎",
        "category": "latin_america",
        "region": "Latin America",
        "preferred_providers": ["Perplexity", "Groq", "Cohere"],
        "query": (
            "From superfinanciera.gov.co, cmfchile.cl, sbs.gob.pe, and bcra.gob.ar: "
            "what are the latest regulatory updates from Colombia's Superintendencia Financiera "
            "(SFC), Chile's Comisión para el Mercado Financiero (CMF), "
            "Peru's Superintendencia de Banca Seguros y AFP (SBS), and Argentina's BCRA/CNV? "
            "The SFC in Colombia is a consolidated regulator covering banking, insurance, and securities. "
            "The SBS in Peru regulates banks, insurance providers, and private pension funds (AFP). "
            "Cover recent enforcement actions, AML compliance under GAFILAT standards, "
            "client asset protection rules, and pension fund oversight obligations."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # Asia-Pacific — Singapore · Hong Kong · China · Japan · India · Australia
    # Regional body: APG (Asia/Pacific Group on Money Laundering)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "singapore_mas",
        "title": "Singapore — MAS",
        "icon": "🌏",
        "category": "asia",
        "region": "Asia",
        "preferred_providers": ["Perplexity", "OpenRouter", "Groq"],
        "query": (
            "From mas.gov.sg: what are the latest MAS (Monetary Authority of Singapore) regulatory "
            "guidelines, circulars, and enforcement actions? "
            "MAS is simultaneously the central bank and integrated financial regulator covering "
            "banking, insurance, and securities. "
            "Cover recent MAS circulars on technology risk management (TRM guidelines), "
            "MAS Notice SFA 04-N02 client asset segregation requirements and deficiencies found, "
            "MAS AML/CFT Notice enforcement and civil penalties, MAS outsourcing guidelines updates, "
            "Singapore's digital asset and crypto regulatory framework, "
            "and APG mutual evaluation findings for Singapore."
        ),
    },
    {
        "id": "hong_kong_hkma",
        "title": "Hong Kong — HKMA & SFC",
        "icon": "🌏",
        "category": "asia",
        "region": "Asia",
        "preferred_providers": ["Perplexity", "OpenRouter", "GitHub"],
        "query": (
            "From hkma.gov.hk and sfc.hk: what are the latest regulatory circulars, supervisory "
            "priorities, and enforcement actions from the HKMA and SFC in Hong Kong? "
            "The HKMA handles banking supervision while the SFC regulates securities markets. "
            "Cover SFC Code of Conduct client asset requirements (paragraph 9) and recent SFC "
            "disciplinary actions with penalty amounts, HKMA Supervisory Policy Manual updates "
            "on operational resilience and outsourcing (TM-G-2), AML/CFT requirements under "
            "the Anti-Money Laundering and Counter-Terrorist Financing Ordinance, "
            "Hong Kong's Virtual Asset Service Provider licensing regime, "
            "and cross-border compliance obligations for international firms."
        ),
    },
    {
        "id": "china_nfra",
        "title": "China — NFRA, CSRC & PBOC",
        "icon": "🌏",
        "category": "asia",
        "region": "Asia",
        "preferred_providers": ["Perplexity", "Cerebras", "OpenRouter"],
        "query": (
            "From nfra.gov.cn, csrc.gov.cn, and pbc.gov.cn: what are the latest regulatory "
            "requirements and enforcement actions from China's financial regulators? "
            "The NFRA (National Financial Regulatory Administration) supervises banking and insurance. "
            "The CSRC (China Securities Regulatory Commission) manages capital markets. "
            "The PBOC (People's Bank of China) handles monetary policy and payment systems. "
            "Cover NFRA/CSRC client fund and securities segregation rules, PBOC AML enforcement, "
            "China's data localisation requirements under PIPL and DSL affecting financial firms, "
            "QFII/RQFII program updates, and key compliance risks for international firms in China."
        ),
    },
    {
        "id": "japan_fsa",
        "title": "Japan — FSA",
        "icon": "🌏",
        "category": "asia",
        "region": "Asia",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "From fsa.go.jp: what are the latest FSA (Financial Services Agency Japan) regulatory "
            "guidelines, inspection priorities, and enforcement actions? "
            "Japan's FSA is an integrated regulator overseeing banking, securities, and exchange. "
            "Cover FSA current inspection priorities for securities firms and investment managers, "
            "FIEA (Financial Instruments and Exchange Act) client asset segregation requirements, "
            "FSA cybersecurity guidelines and recent incident enforcement, "
            "AML requirements under the Act on Prevention of Transfer of Criminal Proceeds, "
            "Japan's crypto-asset exchange regulation, and recent FSA enforcement penalties."
        ),
    },
    {
        "id": "india_sebi",
        "title": "India — RBI & SEBI",
        "icon": "🌏",
        "category": "asia",
        "region": "Asia",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "From rbi.org.in and sebi.gov.in: what are the latest regulatory priorities, "
            "circulars, and enforcement actions from India's RBI and SEBI? "
            "The Reserve Bank of India (RBI) regulates banking and payment systems. "
            "The Securities and Exchange Board of India (SEBI) oversees capital markets. "
            "Cover RBI operational resilience and cybersecurity guidelines for banks, "
            "SEBI requirements for client asset segregation and custodians, "
            "RBI AML/KYC Master Directions and recent enforcement, "
            "SEBI's mutual fund and portfolio management service regulations, "
            "India's data localisation requirements, and key risks for foreign firms."
        ),
    },
    {
        "id": "australia_asic",
        "title": "Australia — ASIC & APRA",
        "icon": "🌏",
        "category": "asia",
        "region": "Asia",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "From asic.gov.au, apra.gov.au, and austrac.gov.au: what are the latest regulatory "
            "guidance, enforcement actions, and compliance requirements from ASIC, APRA, and AUSTRAC? "
            "Cover ASIC client money requirements under Corporations Act 2001 Division 2 and recent "
            "ASIC enforcement actions, APRA Prudential Standard CPS 230 on operational resilience "
            "(effective July 2025) and common deficiencies identified, "
            "AUSTRAC AML/CTF enforcement actions and penalty amounts, "
            "how Australian client asset rules compare to UK CASS and MAS requirements, "
            "and APG mutual evaluation findings for Australia."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # Africa — South Africa (Twin Peaks) · Nigeria · Kenya
    # Regional AML bodies: GIABA · ESAAMLG · GABAC
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "south_africa_fsca",
        "title": "South Africa — PA/SARB & FSCA",
        "icon": "🌍",
        "category": "africa",
        "region": "Africa",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "From resbank.co.za and fsca.co.za: what are the latest regulatory requirements and "
            "enforcement actions from South Africa's Twin Peaks regulatory model? "
            "The Prudential Authority (PA), under the South African Reserve Bank (SARB), ensures "
            "safety and soundness of financial institutions. "
            "The Financial Sector Conduct Authority (FSCA) focuses on market conduct and consumer protection. "
            "Cover recent PA/SARB supervisory priorities for banks and insurers, "
            "FSCA conduct standards for financial institutions and enforcement actions, "
            "South Africa's Financial Intelligence Centre (FIC) AML requirements, "
            "Twin Peaks framework implementation updates, and FATF grey-list compliance status."
        ),
    },
    {
        "id": "nigeria_cbn",
        "title": "Nigeria — CBN Monetary Policy & Banking Regulation",
        "icon": "🌍",
        "category": "africa",
        "region": "Africa",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "From cbn.gov.ng: what are the latest CBN (Central Bank of Nigeria) monetary policy "
            "decisions, banking supervision circulars, and regulatory enforcement actions in 2025-2026? "
            "Cover CBN Monetary Policy Committee (MPC) rate decisions and their impact on banks, "
            "CBN prudential guidelines updates for deposit money banks, "
            "CBN foreign exchange policy and recent FX regulations, "
            "CBN cybersecurity and operational resilience frameworks for banks, "
            "recent CBN fines and sanctions against non-compliant institutions, "
            "and CBN AML/CFT compliance requirements for international correspondent banks."
        ),
    },
    {
        "id": "nigeria_sec_fintech",
        "title": "Nigeria — SEC Capital Markets & Fintech Regulation",
        "icon": "🌍",
        "category": "africa",
        "region": "Africa",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "From sec.gov.ng and nfiu.gov.ng: what are the latest regulatory developments from "
            "Nigeria's Securities and Exchange Commission (SEC) and the Nigeria Financial Intelligence "
            "Unit (NFIU) in 2025-2026? "
            "Cover SEC Nigeria capital market rules and client asset protection requirements, "
            "SEC digital assets and crypto regulation framework (Investments and Securities Act 2025), "
            "NFIU AML/CFT compliance requirements and suspicious transaction reporting, "
            "GIABA (FATF body for West Africa) mutual evaluation findings for Nigeria, "
            "and key compliance requirements for foreign firms operating in Nigerian capital markets."
        ),
    },
    {
        "id": "kenya_east_africa",
        "title": "Kenya · East & Southern Africa",
        "icon": "🌍",
        "category": "africa",
        "region": "Africa",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "From centralbank.go.ke, cma.or.ke, esaamlg.org, and giaba.org: "
            "what are the latest regulatory requirements from Kenya's financial regulators and "
            "the East and Southern African AML regional bodies? "
            "The Central Bank of Kenya (CBK) regulates commercial banking while the Capital "
            "Markets Authority (CMA) supervises securities markets. "
            "The ESAAMLG (Eastern and Southern African Anti-Money Laundering Group) oversees "
            "AML compliance across East and Southern Africa. "
            "GIABA coordinates West African AML compliance across 16 member nations. "
            "Cover CBK supervisory priorities, CMA enforcement, ESAAMLG mutual evaluation "
            "findings, and AML compliance standards for international firms across the region."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # LIVE CYBER ATTACKS — one topic per region, Perplexity-first (web search)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "cyber_attacks_uk",
        "title": "UK — Live Cyber Attacks & Incidents",
        "icon": "🚨",
        "category": "cyber_attacks",
        "region": "UK",
        "preferred_providers": ["Perplexity", "LLM7", "Groq"],
        "query": (
            "What are the most recent cyber attacks, data breaches, and ransomware incidents "
            "targeting UK financial services, government departments (DWP, HMRC, NHS), "
            "and critical national infrastructure in 2026? "
            "Include: attack type, victim organisation, threat actor (if attributed), "
            "data exposed or systems affected, NCSC advisories issued, and FCA/ICO notifications made. "
            "Cite: ncsc.gov.uk, bbc.co.uk, sky.com, ft.com, reuters.com, bloomberg.com, "
            "theguardian.com, thetimes.co.uk, independent.co.uk, dailymail.co.uk, "
            "computerweekly.com, theregister.com, darkreading.com, securityweek.com, infosecurity-magazine.com."
        ),
    },
    {
        "id": "cyber_attacks_north_america",
        "title": "North America — Live Cyber Attacks & Incidents",
        "icon": "🚨",
        "category": "cyber_attacks",
        "region": "North America",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "What are the most recent cyber attacks, ransomware incidents, and data breaches "
            "targeting US and Canadian banks, financial institutions, and government agencies in 2026? "
            "Include: attack type, victim, threat actor attribution, data or systems affected, "
            "CISA advisories, FBI alerts, and SEC/FINRA cyber incident disclosures. "
            "Cite: cisa.gov, fbi.gov, reuters.com, bloomberg.com, wsj.com, cnbc.com, cnn.com, "
            "nytimes.com, washingtonpost.com, politico.com, thehill.com, "
            "krebsonsecurity.com, darkreading.com, securityweek.com, therecord.media, bleepingcomputer.com."
        ),
    },
    {
        "id": "cyber_attacks_europe",
        "title": "Europe — Live Cyber Attacks & Incidents",
        "icon": "🚨",
        "category": "cyber_attacks",
        "region": "Europe",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "What are the most recent cyber attacks, ransomware incidents, and data breaches "
            "targeting EU banks, financial institutions, and government entities in 2026? "
            "Include: attack type, victim, threat actor (APT groups, ransomware gangs), "
            "ENISA threat landscape updates, DORA-reportable incidents, ECB cyber assessments, "
            "and national CERT advisories from Germany (BSI), France (ANSSI), Netherlands (NCSC-NL). "
            "Cite: reuters.com, ft.com, dw.com, euronews.com, bloomberg.com, bbc.com, "
            "politico.eu, thelocal.de, lemonde.fr, corriere.it, elpais.com, "
            "enisa.europa.eu, theregister.com, darkreading.com, securityweek.com, heise.de."
        ),
    },
    {
        "id": "cyber_attacks_latin_america",
        "title": "Latin America — Live Cyber Attacks & Incidents",
        "icon": "🚨",
        "category": "cyber_attacks",
        "region": "Latin America",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "What are the most recent cyber attacks, ransomware incidents, and data breaches "
            "targeting banks and financial institutions in Brazil, Mexico, Colombia, Chile, "
            "Peru, and Argentina in 2026? "
            "Include: attack type, victim organisation, threat actor, systems or data affected, "
            "regulatory notifications to BCB, CNBV, SFC, CMF, or BCRA, "
            "and any CERT/CSIRT advisories from the region. "
            "Cite: reuters.com, bloomberg.com, bbc.com, apnews.com, cnn.com, "
            "infobae.com, folha.uol.com.br, eluniversal.com.mx, larepublica.co, "
            "latinnewsdaily.com, darkreading.com, securityweek.com, therecord.media."
        ),
    },
    {
        "id": "cyber_attacks_asia_pacific",
        "title": "Asia-Pacific — Live Cyber Attacks & Incidents",
        "icon": "🚨",
        "category": "cyber_attacks",
        "region": "Asia",
        "preferred_providers": ["Perplexity", "OpenRouter", "Groq"],
        "query": (
            "What are the most recent cyber attacks, ransomware incidents, and data breaches "
            "targeting banks and financial institutions in Singapore, Hong Kong, Japan, India, "
            "China, South Korea, and Australia in 2026? "
            "Include: attack type, victim, threat actor (state-sponsored APTs, criminal groups), "
            "MAS TRM incident notifications, HKMA cyber alerts, RBI/SEBI disclosures, "
            "JPCERT advisories, and ASD/ACSC threat bulletins for Australia. "
            "Cite: reuters.com, bloomberg.com, scmp.com, nikkei.com, cnbc.com, bbc.com, "
            "straitstimes.com, channelnewsasia.com, thehindu.com, economictimes.indiatimes.com, "
            "smh.com.au, afr.com, therecord.media, darkreading.com, securityweek.com."
        ),
    },
    {
        "id": "cyber_attacks_africa",
        "title": "Africa — Live Cyber Attacks & Incidents",
        "icon": "🚨",
        "category": "cyber_attacks",
        "region": "Africa",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "What are the most recent cyber attacks, ransomware incidents, and data breaches "
            "targeting banks, mobile money platforms, and financial institutions in South Africa, "
            "Nigeria, Kenya, Ghana, and other African countries in 2026? "
            "Include: attack type, victim, threat actor, data or funds stolen, "
            "SARB/PA cyber notifications, CBN cybersecurity circular updates, "
            "and responses from AfricaCERT or national CERTs. "
            "Cite: reuters.com, bloomberg.com, bbc.com, aljazeera.com, ft.com, "
            "businessday.ng, dailymaverick.co.za, theafricareport.com, africanews.com, "
            "techcabal.com, disruptafrica.com, darkreading.com, securityweek.com, therecord.media."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # MIDDLE EAST — CBUAE · DFSA · SAMA · QCB · MENAFATF
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "me_regulatory_updates",
        "title": "Middle East — Regulatory Enforcement & AML",
        "icon": "🕌",
        "category": "enforcement",
        "region": "Middle East",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from CBUAE, DFSA, FSRA (ADGM), SAMA, CMA Saudi Arabia, QCB, QFCRA, and CBB Bahrain "
            "in 2026? Include fines, licence revocations, AML failures, crypto-asset regulation, "
            "and MENAFATF mutual evaluation follow-up actions. "
            "Cite: arabnews.com, gulfnews.com, zawya.com, thenationalnews.com, reuters.com, "
            "ft.com, bloomberg.com, dfsa.ae, sama.gov.sa, cbuae.gov.ae."
        ),
    },
    {
        "id": "me_cyber_threats",
        "title": "Middle East — Cyber Threats & Operational Resilience",
        "icon": "🛡",
        "category": "cyber",
        "region": "Middle East",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity threats and incidents targeting financial "
            "services in UAE, Saudi Arabia, Qatar, Bahrain, Kuwait, and Oman in 2026? "
            "Include: threat actors, attack types, CBUAE CSCA framework updates, SAMA CSCC circular "
            "changes, UAE NESA compliance deadlines, and national CERT advisories. "
            "Cite: arabnews.com, zawya.com, thenationalnews.com, gulfnews.com, darkreading.com, "
            "securityweek.com, therecord.media, bleepingcomputer.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # EASTERN EUROPE — KNF · CNB · BNR · NBU · MONEYVAL
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "ee_regulatory_updates",
        "title": "Eastern Europe — Regulatory & AML Enforcement",
        "icon": "🌍",
        "category": "enforcement",
        "region": "Eastern Europe",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT developments "
            "from KNF (Poland), CNB (Czech Republic), BNR (Romania), NBU (Ukraine), NBS (Serbia), "
            "and MONEYVAL in 2026? Include DORA compliance status, MiCA implementation, "
            "crypto-asset regulation, and sanctions enforcement related to Russia/Belarus. "
            "Cite: reuters.com, ft.com, bloomberg.com, euractiv.com, polishmarket.pl, "
            "knf.gov.pl, cnb.cz, bnr.ro."
        ),
    },
    {
        "id": "ee_cyber_threats",
        "title": "Eastern Europe — Cyber Threats & Financial Crime",
        "icon": "🛡",
        "category": "cyber",
        "region": "Eastern Europe",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and financial crime threats "
            "targeting banks and financial services in Poland, Czech Republic, Romania, Hungary, "
            "Bulgaria, Ukraine, and Serbia in 2026? Include state-sponsored threats, ransomware "
            "targeting financial institutions, CERT-PL and CERT-UA advisories, and NBU/BNR "
            "cyber circulars. "
            "Cite: reuters.com, euractiv.com, darkreading.com, therecord.media, securityweek.com, "
            "cert.pl, cert.gov.ua, bleepingcomputer.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # NORDIC & BALTIC — Finanstilsynet · FI · Fin-FSA · Finantsinspektsioon
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "nb_regulatory_updates",
        "title": "Nordic & Baltic — Regulatory Enforcement & DORA",
        "icon": "🌨️",
        "category": "enforcement",
        "region": "Nordic & Baltic",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and compliance updates "
            "from Finanstilsynet (Norway/Denmark), Finansinspektionen (Sweden), Fin-FSA (Finland), "
            "Finantsinspektsioon (Estonia), FKTK (Latvia), and LB (Lithuania) in 2026? "
            "Include DORA operational resilience compliance, AML/CFT enforcement, MiCA rollout, "
            "and cross-border Baltic financial crime investigations. "
            "Cite: reuters.com, ft.com, bloomberg.com, dn.se, hs.fi, postimees.ee, delfi.lv, "
            "finanstilsynet.no, fi.se."
        ),
    },
    {
        "id": "nb_cyber_threats",
        "title": "Nordic & Baltic — Cyber Threats & Financial Security",
        "icon": "🛡",
        "category": "cyber",
        "region": "Nordic & Baltic",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and threats targeting banks and "
            "financial institutions in Norway, Sweden, Denmark, Finland, Estonia, Latvia, and "
            "Lithuania in 2026? Include state-sponsored threats (Russia-linked), DDoS attacks on "
            "financial infrastructure, NCSC-FI, NSM Norway, and CERT-SE advisories. "
            "Cite: reuters.com, therecord.media, darkreading.com, securityweek.com, "
            "hs.fi, dn.se, aftenposten.no, postimees.ee."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # SOUTH ASIA — RBI · SEBI · SBP · IFSCA
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "sa_regulatory_updates",
        "title": "South Asia — Regulatory Enforcement & FinTech",
        "icon": "🌏",
        "category": "enforcement",
        "region": "South Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and compliance updates "
            "from RBI, SEBI, IFSCA (GIFT City), SBP (Pakistan), SECP, Bangladesh Bank, and CBSL "
            "(Sri Lanka) in 2026? Include fintech regulation, crypto-asset restrictions, FATF "
            "grey list compliance for Pakistan/Bangladesh, and UPI expansion. "
            "Cite: reuters.com, ft.com, bloomberg.com, economictimes.indiatimes.com, "
            "livemint.com, dawn.com, dailystar.net, rbi.org.in, sebi.gov.in."
        ),
    },
    {
        "id": "sa_cyber_threats",
        "title": "South Asia — Cyber Threats & Financial Crime",
        "icon": "🛡",
        "category": "cyber",
        "region": "South Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and financial fraud threats "
            "targeting banks in India, Pakistan, Bangladesh, and Sri Lanka in 2026? "
            "Include UPI fraud, digital banking cyberattacks, CERT-In advisories, RBI cyber "
            "circulars, mobile banking scams, and state-sponsored intrusions. "
            "Cite: economictimes.indiatimes.com, livemint.com, reuters.com, darkreading.com, "
            "therecord.media, cert-in.org.in, dawn.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # SOUTHEAST ASIA — MAS · BNM · OJK · BOT · BSP
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "sea_regulatory_updates",
        "title": "Southeast Asia — Regulatory Enforcement & Digital Assets",
        "icon": "🌏",
        "category": "enforcement",
        "region": "Southeast Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions from MAS (Singapore), "
            "BNM (Malaysia), OJK (Indonesia), BOT (Thailand), BSP (Philippines), and SBV (Vietnam) "
            "in 2026? Include digital payment regulation, crypto-asset licensing, AML enforcement, "
            "JAFIC cooperation, and cross-border financial crime investigations. "
            "Cite: reuters.com, ft.com, bloomberg.com, straitstimes.com, thestar.com.my, "
            "kompas.com, bangkokpost.com, businessworld.com.ph, mas.gov.sg."
        ),
    },
    {
        "id": "sea_cyber_threats",
        "title": "Southeast Asia — Cyber Threats & Scam Networks",
        "icon": "🛡",
        "category": "cyber",
        "region": "Southeast Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity threats and scam operations targeting "
            "financial services in Singapore, Malaysia, Indonesia, Thailand, Philippines, and "
            "Vietnam in 2026? Include pig butchering scams, banking trojans, telco-finance fraud, "
            "MAS TRM compliance updates, and national CERT advisories. "
            "Cite: straitstimes.com, channelnewsasia.com, thestar.com.my, reuters.com, "
            "darkreading.com, therecord.media, securityweek.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CARIBBEAN & OFFSHORE — CIMA · BMA · ECCB · CFATF
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "cb_regulatory_updates",
        "title": "Caribbean & Offshore — Regulatory Enforcement & CFATF",
        "icon": "🌊",
        "category": "enforcement",
        "region": "Caribbean",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from CIMA (Cayman Islands), BMA (Bermuda), ECCB, BVIFSC, FSC Jamaica, CBTT, "
            "and CFATF in 2026? Include offshore financial centre regulation, crypto-asset "
            "licensing, FATF compliance, correspondent banking de-risking, and sanctions screening. "
            "Cite: reuters.com, ft.com, bloomberg.com, jamaicaobserver.com, loopnews.com, "
            "cima.ky, bma.bm, bvifsc.vg, cfatf-gafic.org."
        ),
    },
    {
        "id": "cb_cyber_threats",
        "title": "Caribbean & Offshore — Cyber Threats & Financial Crime",
        "icon": "🛡",
        "category": "cyber",
        "region": "Caribbean",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity threats and financial crime incidents "
            "targeting banks and financial services in the Caribbean and offshore financial centres "
            "(Cayman Islands, Bermuda, BVI, Bahamas, Jamaica, Trinidad) in 2026? "
            "Include ransomware, fraud schemes targeting offshore banks, and CARICOM CIRT advisories. "
            "Cite: reuters.com, ft.com, therecord.media, darkreading.com, jamaicaobserver.com, "
            "loopnews.com, securityweek.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # WEST AFRICA — CBN · BoG · BCEAO · GIABA
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "wa_regulatory_updates",
        "title": "West Africa — Regulatory Enforcement & GIABA",
        "icon": "🌍",
        "category": "enforcement",
        "region": "West Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from CBN (Nigeria), SEC Nigeria, BoG (Ghana), BCEAO, CB-UMOA, and GIABA in 2026? "
            "Include mobile money regulation, crypto-asset restrictions, FATF grey list compliance, "
            "fintech licensing, and cross-border financial crime enforcement in West Africa. "
            "Cite: reuters.com, ft.com, bloomberg.com, businessday.ng, myjoyonline.com, "
            "vanguardngr.com, businessghana.com, africanews.com, cbn.gov.ng."
        ),
    },
    {
        "id": "wa_cyber_threats",
        "title": "West Africa — Cyber Threats & Financial Fraud",
        "icon": "🛡",
        "category": "cyber",
        "region": "West Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and financial fraud schemes "
            "targeting banks in Nigeria, Ghana, Senegal, Côte d'Ivoire, and other West African "
            "countries in 2026? Include BEC fraud, mobile banking attacks, ngCERT advisories, "
            "GH-CERT updates, and CBN cyber circulars. "
            "Cite: businessday.ng, techcabal.com, myjoyonline.com, reuters.com, darkreading.com, "
            "therecord.media, disruptafrica.com, vanguardngr.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # EAST AFRICA — CBK · BNR · NBE · ESAAMLG
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "ea_regulatory_updates",
        "title": "East Africa — Regulatory Enforcement & ESAAMLG",
        "icon": "🌍",
        "category": "enforcement",
        "region": "East Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from CBK (Kenya), CMA Kenya, BNR (Rwanda), NBE (Ethiopia), BoU (Uganda), BoT "
            "(Tanzania), and ESAAMLG in 2026? Include mobile money regulation, fintech licensing, "
            "M-Pesa compliance, FATF mutual evaluation follow-up, and cross-border EAC financial "
            "integration updates. "
            "Cite: reuters.com, ft.com, businessdailyafrica.com, standardmedia.co.ke, "
            "newtimes.co.rw, thereporteethiopia.com, monitor.co.ug, esaamlg.org."
        ),
    },
    {
        "id": "ea_cyber_threats",
        "title": "East Africa — Cyber Threats & Mobile Banking Security",
        "icon": "🛡",
        "category": "cyber",
        "region": "East Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and threats targeting banks "
            "and mobile money platforms in Kenya, Rwanda, Ethiopia, Uganda, Tanzania, and "
            "other East African countries in 2026? Include M-Pesa fraud, KE-CIRT advisories, "
            "BNR/RW-CSIRT updates, mobile banking SIM-swap attacks, and ransomware incidents. "
            "Cite: businessdailyafrica.com, techcabal.com, therecord.media, darkreading.com, "
            "reuters.com, standardmedia.co.ke, newtimes.co.rw."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # NORTH AFRICA — CBE · BAM · BCT · AMMC
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "naf_regulatory_updates",
        "title": "North Africa — Regulatory Enforcement & MENAFATF",
        "icon": "🌍",
        "category": "enforcement",
        "region": "North Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from CBE (Egypt), FRA Egypt, BAM (Morocco), AMMC Morocco, BCT (Tunisia), "
            "Bank of Algeria, and MENAFATF in 2026? Include Egypt's crypto-asset regulation, "
            "Morocco's fintech expansion, Algeria's payment reform, and FATF compliance status. "
            "Cite: reuters.com, ft.com, bloomberg.com, ahram.org.eg, moroccoworldnews.com, "
            "tap.info.tn, zawya.com, arabnews.com, cbe.org.eg."
        ),
    },
    {
        "id": "naf_cyber_threats",
        "title": "North Africa — Cyber Threats & Financial Security",
        "icon": "🛡",
        "category": "cyber",
        "region": "North Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and financial fraud threats "
            "targeting banks in Egypt, Morocco, Tunisia, Algeria, and Libya in 2026? "
            "Include CBE cyber circulars, MA-CERT Morocco advisories, state-sponsored threats, "
            "phishing campaigns targeting digital banking, and MCIT Egypt cybersecurity updates. "
            "Cite: ahram.org.eg, moroccoworldnews.com, reuters.com, darkreading.com, "
            "therecord.media, zawya.com, tap.info.tn."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # SOUTHERN AFRICA — SARB · FSCA · BNA · BoB
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "saf_regulatory_updates",
        "title": "Southern Africa — Regulatory Enforcement & ESAAMLG",
        "icon": "🌍",
        "category": "enforcement",
        "region": "Southern Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from SARB, PA, FSCA (South Africa), BNA (Angola), BoB (Botswana), NBFIRA, BoN "
            "(Namibia), NAMFISA, BoZ (Zambia), and RBZ (Zimbabwe) in 2026? Include South Africa's "
            "FATF grey list exit progress, Zambia's fintech regulation, and ESAAMLG updates. "
            "Cite: reuters.com, ft.com, bloomberg.com, dailymaverick.co.za, businesslive.co.za, "
            "namibian.com.na, herald.co.zw, lusakatimes.com, sarb.co.za, fsca.co.za."
        ),
    },
    {
        "id": "saf_cyber_threats",
        "title": "Southern Africa — Cyber Threats & Financial Crime",
        "icon": "🛡",
        "category": "cyber",
        "region": "Southern Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and financial crime threats "
            "targeting banks in South Africa, Botswana, Namibia, Zambia, Zimbabwe, and Angola "
            "in 2026? Include SARB cyber guidance, CSIRT-SA advisories, FSCA cyber circulars, "
            "banking fraud statistics, and state-sponsored intrusions. "
            "Cite: dailymaverick.co.za, businesslive.co.za, therecord.media, darkreading.com, "
            "reuters.com, securityweek.com, itweb.co.za."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CENTRAL AFRICA — BEAC · COBAC · GABAC
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "caf_regulatory_updates",
        "title": "Central Africa — Regulatory Enforcement & GABAC",
        "icon": "🌍",
        "category": "enforcement",
        "region": "Central Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from BEAC (Central African states), COBAC, COSUMAF, BCC (DRC), BCSTP, and GABAC "
            "in 2026? Include Cameroon, DRC, Congo-Brazzaville, Gabon, and CAR regulatory "
            "developments, mobile money expansion, and FATF compliance status. "
            "Cite: reuters.com, ft.com, africanews.com, rfi.fr, theafricareport.com, "
            "jeuneafrique.com, businessincameroon.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CENTRAL AMERICA — SUGEF · CNBS · SBP Panama
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "ca_regulatory_updates",
        "title": "Central America — Regulatory Enforcement & GAFILAT",
        "icon": "🌎",
        "category": "enforcement",
        "region": "Central America",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from SUGEF (Costa Rica), CNBS (Honduras), SBP Panama, SSF El Salvador, SMV Panama, "
            "SIB (Guatemala), and GAFILAT in 2026? Include Bitcoin adoption in El Salvador, "
            "Panama's offshore regulation reforms, crypto-asset licensing, and FATF compliance. "
            "Cite: reuters.com, ft.com, bloomberg.com, prensa.com, laprensa.hn, "
            "nacion.com, estrategiaynegocios.net, gafilat.org."
        ),
    },
    {
        "id": "ca_cyber_threats",
        "title": "Central America — Cyber Threats & Financial Security",
        "icon": "🛡",
        "category": "cyber",
        "region": "Central America",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and financial fraud threats "
            "targeting banks in Costa Rica, Panama, El Salvador, Honduras, Guatemala, and "
            "Nicaragua in 2026? Include ransomware against government financial systems, "
            "CSIRT-CR advisories, BEC fraud, and banking malware campaigns. "
            "Cite: reuters.com, prensa.com, nacion.com, laprensa.hn, therecord.media, "
            "darkreading.com, securityweek.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # OCEANIA — ASIC · APRA · RBNZ · AUSTRAC
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "oc_regulatory_updates",
        "title": "Oceania — Regulatory Enforcement & AML",
        "icon": "🦘",
        "category": "enforcement",
        "region": "Oceania",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from ASIC, APRA, AUSTRAC, RBA, RBNZ, and FMA New Zealand in 2026? "
            "Include crypto-asset regulation, AUSTRAC AML enforcement, APRA CPS 234 cyber "
            "compliance, ASIC enforcement actions against fintechs, and cross-Tasman regulation. "
            "Cite: reuters.com, ft.com, bloomberg.com, afr.com, smh.com.au, nzherald.co.nz, "
            "asic.gov.au, apra.gov.au, austrac.gov.au, rbnz.govt.nz."
        ),
    },
    {
        "id": "oc_cyber_threats",
        "title": "Oceania — Cyber Threats & Financial Security",
        "icon": "🛡",
        "category": "cyber",
        "region": "Oceania",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents targeting financial services "
            "in Australia and New Zealand in 2026? Include ASD/ACSC advisories, CERT NZ updates, "
            "APRA CPS 234 breach notifications, state-sponsored intrusions (China/Russia), "
            "ransomware against Australian banks, and banking fraud statistics. "
            "Cite: afr.com, smh.com.au, nzherald.co.nz, darkreading.com, therecord.media, "
            "cyber.gov.au, securityweek.com, reuters.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CENTRAL ASIA — NBK · AFSA · CBU
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "cas_regulatory_updates",
        "title": "Central Asia — Regulatory Enforcement & EAG",
        "icon": "🏔️",
        "category": "enforcement",
        "region": "Central Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from NBK (Kazakhstan), ARDFM, AFSA (AIFC), CBU (Uzbekistan), NBKR (Kyrgyzstan), "
            "NBT (Tajikistan), and EAG in 2026? Include Kazakhstan's fintech hub development, "
            "Uzbekistan's digital banking reform, crypto mining regulation, and FATF compliance. "
            "Cite: reuters.com, ft.com, bloomberg.com, astana.kz, kun.uz, "
            "inform.kz, kabar.kg, therecord.media."
        ),
    },
    {
        "id": "cas_cyber_threats",
        "title": "Central Asia — Cyber Threats & Financial Crime",
        "icon": "🛡",
        "category": "cyber",
        "region": "Central Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and financial fraud threats "
            "targeting banks in Kazakhstan, Uzbekistan, Kyrgyzstan, Tajikistan, and Turkmenistan "
            "in 2026? Include KZ-CERT advisories, NBK cyber circulars, state-sponsored threats, "
            "and digital payment fraud. "
            "Cite: reuters.com, therecord.media, darkreading.com, inform.kz, kun.uz, "
            "securityweek.com, kabar.kg."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CAUCASUS — NBG · CBA · CBAR · MONEYVAL
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "cau_regulatory_updates",
        "title": "Caucasus — Regulatory Enforcement & MONEYVAL",
        "icon": "🏔️",
        "category": "enforcement",
        "region": "Caucasus",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from NBG (Georgia), ISS (Georgia), CBA (Armenia), CBAR (Azerbaijan), and MONEYVAL "
            "in 2026? Include Georgia's EU accession financial alignment, Armenia's fintech growth, "
            "Azerbaijan's crypto regulation, and sanctions circumvention risks. "
            "Cite: reuters.com, ft.com, bloombergquint.com, civil.ge, armradio.am, "
            "azernews.az, moneyval.coe.int."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # INDIAN OCEAN — BOM · FSC Mauritius · CBS Seychelles
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "io_regulatory_updates",
        "title": "Indian Ocean Islands — Regulatory Enforcement & ESAAMLG",
        "icon": "🌊",
        "category": "enforcement",
        "region": "Indian Ocean",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from BOM (Mauritius), FSC Mauritius, CBS Seychelles, FSA Seychelles, MMA Maldives, "
            "and BCC Comoros in 2026? Include Mauritius's FATF grey list exit, Seychelles offshore "
            "centre regulation, Maldives fintech growth, and ESAAMLG compliance updates. "
            "Cite: reuters.com, ft.com, bloomberg.com, lexpress.mu, seychellesnewsagency.com, "
            "avas.mv, esaamlg.org, bom.intnet.mu."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # FATF — Global AML/CFT watchlist & plenary intelligence
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "fatf_watchlist",
        "title": "FATF — Grey List, Black List & Plenary Updates",
        "icon": "🚩",
        "category": "sanctions",
        "region": "Global",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "From fatf-gafi.org: what are the latest FATF plenary outcomes, grey list (Jurisdictions "
            "Under Increased Monitoring) additions/removals, and black list (High-Risk Jurisdictions) "
            "changes? Cover the most recent FATF plenary session outcomes, which countries were added "
            "to or removed from the grey list, any new FATF mutual evaluation report findings, "
            "FATF's latest recommendations on virtual assets (Recommendation 15 / Travel Rule), "
            "and the practical compliance implications for UK-regulated firms with correspondent "
            "banking relationships or exposure to watchlisted jurisdictions. "
            "Include FATF grey list countries as of latest plenary and correspondent banking "
            "de-risking obligations. "
            "Cite: fatf-gafi.org, reuters.com, ft.com, bloomberg.com, wolterskluwer.com, "
            "acams.org, globalfinancialintegrity.org."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # UK PSR — Payment Systems Regulator (separate from FCA)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "uk_psr",
        "title": "UK PSR — Payment Systems & Open Banking",
        "icon": "💳",
        "category": "rules",
        "region": "UK",
        "preferred_providers": ["LLM7", "Perplexity", "Mistral"],
        "query": (
            "From psr.org.uk and openbanking.org.uk: what are the latest PSR (Payment Systems "
            "Regulator) regulatory directions, enforcement actions, and policy updates? "
            "The PSR is entirely separate from the FCA and regulates payment systems including "
            "Faster Payments, CHAPS, BACS, Mastercard, and Visa in the UK. "
            "Cover PSR's authorised push payment (APP) fraud reimbursement mandate (effective "
            "October 2024), PSR market reviews on card acquiring and cross-border interchange, "
            "PSR enforcement actions and directions to payment system participants, "
            "Open Banking Implementation Entity (OBIE) compliance requirements, "
            "FCA/PSR joint action on payment firm safeguarding failures, "
            "and what firms processing UK payments must do to comply with PSR directions. "
            "Cite: psr.org.uk, fca.org.uk, openbanking.org.uk, ft.com, reuters.com, "
            "computerweekly.com, finextra.com, paymentseye.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # UK PRA — Prudential Regulation Authority / Bank of England
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "uk_pra",
        "title": "UK PRA — Prudential Supervision & Basel III",
        "icon": "🏦",
        "category": "rules",
        "region": "UK",
        "preferred_providers": ["LLM7", "Perplexity", "Mistral"],
        "query": (
            "From bankofengland.co.uk and prarulebook.co.uk: what are the latest PRA "
            "(Prudential Regulation Authority) supervisory statements, policy statements, "
            "and enforcement decisions for UK banks, building societies, and investment firms? "
            "Cover PRA's implementation of Basel 3.1 (UK version of Basel III finalisation) "
            "timeline and capital requirement changes, PRA annual cyclical scenario (ACS) stress "
            "test results and implications, PRA supervisory priorities for model risk, "
            "liquidity risk, and credit risk management, PRA rules on ring-fencing and "
            "structural reform compliance, PRA enforcement actions and skilled person reviews, "
            "and what banks must do to meet PRA expectations under SS1/23 and PS17/23. "
            "Cite: bankofengland.co.uk, prarulebook.co.uk, ft.com, reuters.com, bloomberg.com, "
            "cityam.com, risk.net."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # UK OFSI / Sanctions — Live intelligence (separate from corpus scraper)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "uk_sanctions_ofsi",
        "title": "UK Sanctions — OFSI, HMT & UN Designations",
        "icon": "🛑",
        "category": "sanctions",
        "region": "UK",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "From gov.uk/ofsi and assets.publishing.service.gov.uk: what are the most recent "
            "UK financial sanctions designations, licence decisions, and OFSI enforcement actions? "
            "Cover: new asset freeze designations issued by HM Treasury (Russia, Iran, Belarus, "
            "Myanmar, Sudan, and other regimes), OFSI monetary penalties imposed for sanctions "
            "breaches and the firms penalised, UN Security Council sanctions regime updates "
            "implemented into UK law, any changes to the Russia (Sanctions) (EU Exit) Regulations, "
            "UK derogation and licensing decisions, and what compliance obligations apply to UK "
            "financial institutions for sanctions screening under the Policing and Crime Act 2017. "
            "Also cover EU sanctions package updates (sanctions.ec.europa.eu) and OFAC SDN "
            "designations with UK nexus. "
            "Cite: gov.uk, ft.com, reuters.com, bloomberg.com, lawfaremedia.org, "
            "sanctionsnews.com, globalwitness.org, fcpablog.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # GLOBAL CRYPTO / DIGITAL ASSETS — unified regulatory view
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "crypto_global",
        "title": "Global Crypto & Digital Asset Regulation",
        "icon": "₿",
        "category": "crypto",
        "region": "Global",
        "preferred_providers": ["Perplexity", "LLM7", "Groq"],
        "query": (
            "What are the most significant global regulatory developments for crypto-assets, "
            "digital assets, and virtual asset service providers (VASPs) in 2026? "
            "Cover: UK FCA crypto registration and PS24/13 financial promotions enforcement "
            "(site:fca.org.uk), EU MiCA (Markets in Crypto-Assets Regulation) implementation "
            "status and ESMA regulatory technical standards, SEC crypto enforcement actions "
            "(spot Bitcoin ETF implications, custody rule for investment advisers), "
            "MAS Digital Payment Token licensing and Travel Rule enforcement, HKMA/SFC VASP "
            "licensing regime, BIS Project mBridge and central bank digital currency (CBDC) "
            "developments, FATF Recommendation 15 Travel Rule compliance gaps globally, "
            "and stablecoin regulation under UK HMT proposals. "
            "Include specific enforcement actions with penalty amounts. "
            "Cite: fca.org.uk, esma.europa.eu, sec.gov, mas.gov.sg, bis.org, "
            "ft.com, reuters.com, bloomberg.com, coindesk.com, theblock.co."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # ESG / SUSTAINABLE FINANCE — UK SDR · EU SFDR · ISSB · SEC climate
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "esg_sustainable_finance",
        "title": "ESG & Sustainable Finance Regulation",
        "icon": "🌱",
        "category": "esg",
        "region": "Global",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory developments for ESG, sustainable finance, "
            "and climate-related disclosure obligations for financial services firms in 2026? "
            "Cover: UK FCA Sustainability Disclosure Requirements (SDR) and investment labels "
            "implementation — anti-greenwashing rule (PS23/16) enforcement and FCA review findings, "
            "UK TCFD (Task Force on Climate-related Financial Disclosures) mandatory reporting "
            "requirements for financial institutions, EU SFDR (Sustainable Finance Disclosure "
            "Regulation) Level 2 application and ESMA greenwashing investigation outcomes, "
            "ISSB IFRS S1/S2 climate and sustainability reporting standards adoption timeline, "
            "SEC climate disclosure rule status (after litigation), "
            "PRA/FCA climate scenario analysis (CBES) expectations for banks and insurers, "
            "and EU Green Bond Standard and Taxonomy Regulation updates. "
            "Cite: fca.org.uk, bankofengland.co.uk, esma.europa.eu, sec.gov, "
            "ifrs.org, ft.com, reuters.com, bloomberg.com, esgtoday.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # NYDFS — New York Department of Financial Services (most powerful US state regulator)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "nydfs",
        "title": "USA — NYDFS Cybersecurity, Crypto & Enforcement",
        "icon": "🗽",
        "category": "north_america",
        "region": "North America",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "From dfs.ny.gov: what are the latest enforcement actions, regulatory guidance, and "
            "compliance requirements from the New York Department of Financial Services (NYDFS)? "
            "NYDFS is the most aggressive US state financial regulator with authority over all "
            "firms operating in New York — including international banks' NY branches. "
            "Cover: NYDFS Part 500 Cybersecurity Regulation compliance deadlines and recent "
            "enforcement actions (amended Part 500 took effect December 2023 — Class A company "
            "requirements, annual penetration testing, 72-hour ransomware notification), "
            "NYDFS Virtual Currency (BitLicense) enforcement and new crypto guidance, "
            "NYDFS consent orders and civil monetary penalties against banks and insurers, "
            "NYDFS anti-money laundering transaction monitoring programme (ATMOP) violations, "
            "and what international banks with NY branches must do to meet NYDFS expectations. "
            "Cite: dfs.ny.gov, reuters.com, bloomberg.com, wsj.com, lawfaremedia.org, "
            "darkreading.com, therecord.media, securityweek.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # MARKET ABUSE — UK MAR · EU MAR · insider trading enforcement
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "market_abuse",
        "title": "Market Abuse — UK/EU MAR & Insider Trading",
        "icon": "📉",
        "category": "enforcement",
        "region": "UK",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "From fca.org.uk and esma.europa.eu: what are the most recent market abuse and "
            "insider trading enforcement actions under UK MAR (UK Market Abuse Regulation) "
            "and EU MAR, and what are the key compliance obligations for financial firms? "
            "Cover: FCA market abuse enforcement — Final Notices and criminal prosecutions for "
            "insider dealing, market manipulation, and unlawful disclosure of inside information, "
            "FCA suspicious transaction and order reports (STORs) regime — reporting obligations "
            "and common deficiencies, ESMA market surveillance and MAR Q&As, "
            "UK MAR Article 17 disclosure requirements for listed companies and adviser obligations, "
            "FCA's use of data analytics and AI in market surveillance, "
            "and what investment firms must do to meet their MAR surveillance and reporting "
            "obligations including wall-crossing procedures and MNPI controls. "
            "Cite: fca.org.uk, esma.europa.eu, ft.com, reuters.com, bloomberg.com, "
            "cityam.com, legalweek.com, law360.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # PACIFIC ISLANDS — RBF · BPNG · APG
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "pi_regulatory_updates",
        "title": "Pacific Islands — Regulatory Enforcement & APG",
        "icon": "🏝️",
        "category": "enforcement",
        "region": "Pacific Islands",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant regulatory enforcement actions and AML/CFT updates "
            "from RBF (Fiji), BPNG (Papua New Guinea), SCPNG, RBV (Vanuatu), VFSC, CBSI "
            "(Solomon Islands), and APG in 2026? Include Pacific de-risking, correspondent "
            "banking challenges, digital remittance regulation, and FATF compliance. "
            "Cite: reuters.com, ft.com, bloomberg.com, fijitimes.com, postcourier.com.pg, "
            "vanuatudaily.com, apgml.org, rbf.gov.fj."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # NORTH AMERICA — ESG · Fintech (gap topics beyond existing 5)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "na_esg_climate",
        "title": "North America — ESG, Climate Risk & Disclosure",
        "icon": "🌱",
        "category": "esg",
        "region": "North America",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "What are the latest ESG, climate risk, and sustainable finance regulatory developments "
            "in North America in 2026? Cover: SEC climate disclosure rule status after litigation "
            "(site:sec.gov), US banking regulators' climate-related financial risk guidance "
            "(Fed, OCC, FDIC principles for climate risk management), OSFI Guideline B-15 "
            "climate risk management for Canadian financial institutions and implementation status, "
            "NGFS scenario analysis adoption by US/Canadian banks, State-level ESG rules "
            "(California SB 253/261 climate disclosure laws), "
            "and what US/Canadian financial firms must do to meet climate disclosure obligations. "
            "Cite: sec.gov, federalreserve.gov, occ.gov, osfi-bsif.gc.ca, ft.com, reuters.com, "
            "bloomberg.com, esgtoday.com, wsj.com."
        ),
    },
    {
        "id": "na_fintech",
        "title": "North America — Fintech, Open Banking & CFPB",
        "icon": "📱",
        "category": "fintech",
        "region": "North America",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "What are the latest fintech, open banking, and digital payments regulatory developments "
            "in the US and Canada in 2026? Cover: CFPB Section 1033 Personal Financial Data Rights "
            "rule — open banking implementation and industry compliance timeline, "
            "OCC fintech charter litigation status and special purpose national bank charters, "
            "CFPB enforcement actions against fintechs, buy-now-pay-later (BNPL) regulation, "
            "Federal Reserve FedNow service adoption by banks and payment fintechs, "
            "Canada open banking framework (Department of Finance consultation outcomes), "
            "OSFI guidance for federally regulated financial institutions adopting AI/ML, "
            "and US state money transmitter licensing for fintechs. "
            "Cite: consumerfinance.gov, occ.gov, federalreserve.gov, ft.com, reuters.com, "
            "bloomberg.com, americanbanker.com, finextra.com, tearsheet.co."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # EUROPE — Insurance · Crypto/MiCA deep (gap topics beyond existing 4)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "eu_insurance_solvency",
        "title": "Europe — Insurance, Solvency II & EIOPA",
        "icon": "🏛",
        "category": "insurance",
        "region": "Europe",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "From eiopa.europa.eu: what are the latest EIOPA regulatory guidance, supervisory "
            "statements, and enforcement actions for EU insurance and reinsurance firms? "
            "Cover: Solvency II review — Omnibus II Directive changes and national implementation "
            "timeline, EIOPA Insurance Stress Test 2025/26 results, EIOPA supervisory convergence "
            "priorities on internal models and ORSA, EIOPA guidance on cyber underwriting risk, "
            "IORP II (pensions) compliance for occupational pension schemes, "
            "and IAIS global insurance capital standards (ICS) interaction with Solvency II. "
            "Cite: eiopa.europa.eu, ft.com, reuters.com, bloomberg.com, risk.net, "
            "insurancejournal.com, artemis.bm."
        ),
    },
    {
        "id": "eu_crypto_mica",
        "title": "Europe — MiCA Implementation & Crypto Enforcement",
        "icon": "₿",
        "category": "crypto",
        "region": "Europe",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "What is the current implementation status of EU MiCA (Markets in Crypto-Assets "
            "Regulation) and what enforcement actions have EU national competent authorities "
            "taken against crypto-asset service providers in 2026? "
            "Cover: MiCA full application from December 2024 — ESMA regulatory technical "
            "standards (RTS) and implementing technical standards (ITS) finalization, "
            "major CASPs that have obtained or been denied EU MiCA authorisation, "
            "ESMA and national authority enforcement against unregistered crypto services, "
            "stablecoin (e-money token) issuer compliance under MiCA Title III, "
            "MiCA Travel Rule (Transfer of Funds Regulation) implementation across EU, "
            "and cross-border crypto service provider passport usage. "
            "Cite: esma.europa.eu, eba.europa.eu, bafin.de, ft.com, reuters.com, "
            "coindesk.com, theblock.co, cointelegraph.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # LATIN AMERICA — Crypto/CBDC · Fintech (gap topics beyond existing 4)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "latam_crypto_cbdc",
        "title": "Latin America — Crypto, CBDCs & Digital Assets",
        "icon": "₿",
        "category": "crypto",
        "region": "Latin America",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "What are the latest crypto-asset and central bank digital currency (CBDC) regulatory "
            "developments in Latin America in 2026? Cover: Brazil DREX (digital real) CBDC pilot — "
            "BCB's wholesale CBDC rollout and participant bank obligations, "
            "CVM and BCB crypto-asset regulation under the Brazilian Virtual Assets Act, "
            "Mexico's crypto regulation under the Fintech Law and Banxico CBDC research, "
            "El Salvador Bitcoin adoption status — IMF loan conditions and BTC legal tender review, "
            "Argentina VASP registration under CNV and crypto capital controls, "
            "FATF Travel Rule compliance for LatAm VASPs, "
            "GAFILAT AML recommendations for virtual asset service providers, "
            "and regional crypto exchange enforcement actions. "
            "Cite: bcb.gov.br, cvm.gov.br, banxico.org.mx, bcr.gob.sv, reuters.com, "
            "bloomberg.com, coindesk.com, theblock.co, infobae.com."
        ),
    },
    {
        "id": "latam_fintech",
        "title": "Latin America — Fintech, Open Banking & Digital Payments",
        "icon": "📱",
        "category": "fintech",
        "region": "Latin America",
        "preferred_providers": ["Perplexity", "Groq", "Cohere"],
        "query": (
            "What are the latest fintech and digital payments regulatory developments in Latin "
            "America in 2026? Cover: Brazil PIX open payments network — BCB updates, fraud "
            "prevention rules, and international expansion, Brazil Open Finance (BACEN Open "
            "Banking) Phase 4 implementation and API standards, Mexico SPEI/DiMo instant payment "
            "systems and CNBV fintech licensing enforcement, Colombia TransUnion/Fintech Law "
            "implementation, Chile CMF fintech regulation framework, "
            "regional super-app competition (Nubank, MercadoPago, Rappi) regulatory responses, "
            "and GAFILAT anti-money laundering obligations for LatAm fintechs. "
            "Cite: bcb.gov.br, banxico.org.mx, superfinanciera.gov.co, cmfchile.cl, "
            "reuters.com, bloomberg.com, ft.com, finextra.com, iupana.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # ASIA-PACIFIC — Crypto · ESG (gap topics beyond existing 7)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "apac_crypto",
        "title": "Asia-Pacific — Crypto, Digital Assets & Travel Rule",
        "icon": "₿",
        "category": "crypto",
        "region": "Asia",
        "preferred_providers": ["Perplexity", "OpenRouter", "Groq"],
        "query": (
            "What are the latest crypto-asset and virtual asset service provider (VASP) regulatory "
            "developments across Asia-Pacific (beyond Singapore and Hong Kong) in 2026? "
            "Cover: South Korea FSC/FSSI virtual asset framework — VASP licensing, travel rule, "
            "and enforcement under the Virtual Asset User Protection Act, "
            "Indonesia OJK crypto regulation transition from Bappebti and exchange licensing, "
            "Thailand SEC crypto licensing and enforcement actions, "
            "AUSTRAC VASP reporting obligations and Australian CASP licensing regime, "
            "Philippines BSP virtual asset service provider registration framework, "
            "Vietnam SBV crypto regulation status, Japan FSA VASP Travel Rule implementation, "
            "and APG (Asia/Pacific AML Group) recommendations for regional VASPs. "
            "Cite: fsc.go.kr, ojk.go.id, sec.or.th, austrac.gov.au, bsp.gov.ph, "
            "fsa.go.jp, reuters.com, bloomberg.com, coindesk.com, theblock.co."
        ),
    },
    {
        "id": "apac_esg",
        "title": "Asia-Pacific — ESG, Green Finance & Climate Disclosure",
        "icon": "🌱",
        "category": "esg",
        "region": "Asia",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "What are the latest ESG, sustainable finance, and climate-related disclosure "
            "regulatory developments across Asia-Pacific in 2026? Cover: MAS Singapore green "
            "and sustainability-linked loan/bond taxonomy and verification requirements, "
            "HKMA climate risk management (CRMS) supervisory expectations and TCFD reporting, "
            "SEBI India ESG disclosure requirements for listed companies and ESG rating providers, "
            "APRA CPS 229 climate vulnerability assessment requirements for Australian banks, "
            "JFSA Japan sustainable finance roadmap and transition finance framework, "
            "China green bond taxonomy alignment with EU taxonomy and PBOC green loan statistics, "
            "and ASEAN Taxonomy for Sustainable Finance implementation. "
            "Cite: mas.gov.sg, hkma.gov.hk, sebi.gov.in, apra.gov.au, fsa.go.jp, "
            "reuters.com, bloomberg.com, ft.com, esgtoday.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # AFRICA — Crypto/Fintech · ESG (gap topics beyond existing 5)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "africa_crypto_fintech",
        "title": "Africa — Crypto, Mobile Money & Fintech Regulation",
        "icon": "📱",
        "category": "crypto",
        "region": "Africa",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "What are the latest crypto-asset, mobile money, and fintech regulatory developments "
            "across Africa in 2026? Cover: Nigeria SEC digital assets framework under the "
            "Investments and Securities Act 2025 — VASP licensing and exchange regulation, "
            "CBN eNaira CBDC adoption and new use cases, Ghana Bank of Ghana eCedi pilot status, "
            "South Africa CASP (Crypto Asset Service Provider) licensing under FSCA — "
            "which firms are registered and enforcement against unregistered providers, "
            "Kenya Capital Markets Authority sandbox and crypto guidance, "
            "MTN Mobile Money (MoMo) and Airtel Money regulatory compliance across Africa, "
            "GIABA and ESAAMLG AML recommendations for African VASPs, "
            "and pan-African financial inclusion vs. crypto risk balance. "
            "Cite: sec.gov.ng, cbn.gov.ng, fsca.co.za, bog.gov.gh, cma.or.ke, "
            "reuters.com, ft.com, techcabal.com, disruptafrica.com, theafricareport.com."
        ),
    },
    {
        "id": "africa_esg",
        "title": "Africa — ESG, Green Finance & Sustainable Banking",
        "icon": "🌱",
        "category": "esg",
        "region": "Africa",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "What are the latest ESG, green finance, and sustainable banking regulatory "
            "developments across Africa in 2026? Cover: South Africa SARB/PA climate risk "
            "management guidance for banks and insurers, FSCA sustainable finance disclosure "
            "requirements, Johannesburg Stock Exchange (JSE) sustainability reporting standards, "
            "Nigeria SEC green bond framework and CBN sustainable banking principles enforcement, "
            "Kenya NSE green bonds and green finance taxonomy development, "
            "AfDB (African Development Bank) green bond issuance and climate finance flows, "
            "NGFS scenario analysis adoption by African central banks, "
            "and African countries' climate commitments under COP and Paris Agreement implementation. "
            "Cite: sarb.co.za, fsca.co.za, sec.gov.ng, cbn.gov.ng, nse.co.ke, "
            "reuters.com, bloomberg.com, ft.com, theafricareport.com, esgtoday.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # MIDDLE EAST — Crypto/VARA · Fintech/Open Finance (gap topics)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "me_crypto_vara",
        "title": "Middle East — Crypto, VARA & Digital Asset Regulation",
        "icon": "₿",
        "category": "crypto",
        "region": "Middle East",
        "preferred_providers": ["Perplexity", "LLM7", "Groq"],
        "query": (
            "What are the latest crypto-asset and virtual asset regulatory developments in the "
            "Middle East in 2026? Cover: UAE VARA (Virtual Assets Regulatory Authority) — "
            "VASP licensing, enforcement actions, and market-maker/broker regulation in Dubai, "
            "ADGM FSRA virtual asset framework and licensed exchanges in Abu Dhabi, "
            "Saudi Arabia VDA (Virtual Digital Assets) regulatory framework under CMA, "
            "Qatar QFC crypto-asset framework and QFCRA virtual asset guidance, "
            "Bahrain CBB virtual asset rules and licensed exchanges, "
            "FATF Travel Rule compliance for Middle East VASPs and MENAFATF recommendations, "
            "and cross-border crypto sanctions evasion risks. "
            "Cite: vara.ae, fsra.ae, cma.org.sa, qfcra.com, cbb.gov.bh, reuters.com, "
            "bloomberg.com, arabnews.com, zawya.com, coindesk.com."
        ),
    },
    {
        "id": "me_fintech_openfinance",
        "title": "Middle East — Fintech, Open Finance & Digital Banking",
        "icon": "📱",
        "category": "fintech",
        "region": "Middle East",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest fintech, open finance, and digital banking regulatory developments "
            "in the Middle East in 2026? Cover: CBUAE Open Finance Framework — API standards and "
            "third-party provider licensing for UAE banks, DFSA Innovation Testing Licence (ITL) "
            "regime and Digital Lab outcomes, SAMA fintech regulatory sandbox and open banking "
            "strategy in Saudi Arabia, QCB Qatar fintech framework, "
            "regional neo-bank licensing (Zand Bank, Wio Bank, Rize) and digital banking charter "
            "requirements, DIFC FinTech Hive regulatory outcomes, "
            "and GCC cross-border fintech passporting initiatives. "
            "Cite: cbuae.gov.ae, dfsa.ae, sama.gov.sa, qcb.gov.qa, ft.com, reuters.com, "
            "bloomberg.com, arabnews.com, zawya.com, finextra.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # EASTERN EUROPE — Crypto · Sanctions evasion (gap topics)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "ee_crypto",
        "title": "Eastern Europe — Crypto, MiCA Rollout & VASP Licensing",
        "icon": "₿",
        "category": "crypto",
        "region": "Eastern Europe",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest crypto-asset and MiCA implementation developments in Eastern "
            "Europe in 2026? Cover: Poland KNF VASP registration — enforcement against "
            "unregistered exchanges and licensed operators, Czech Republic CNB MiCA supervision "
            "approach, Romania BNR and ASF crypto framework, "
            "Baltic states VASP licensing (Estonia FIU, Lithuania LB, Latvia FKTK) — "
            "post-FATF grey list watch cleanup and crypto platform deregistrations, "
            "Hungary MNB crypto supervision, Bulgaria FSC CASP oversight, "
            "MiCA Travel Rule (TFR) enforcement across EU member states, "
            "and sanctions evasion via crypto for Russia/Belarus circumvention risks flagged by EBA. "
            "Cite: knf.gov.pl, cnb.cz, bnr.ro, fi.ee, lb.lt, fktk.lv, reuters.com, "
            "ft.com, coindesk.com, therecord.media."
        ),
    },
    {
        "id": "ee_sanctions_evasion",
        "title": "Eastern Europe — Russia/Belarus Sanctions Evasion Risk",
        "icon": "🛑",
        "category": "sanctions",
        "region": "Eastern Europe",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant Russia and Belarus sanctions evasion risks and "
            "enforcement actions involving Eastern European financial systems in 2026? "
            "Cover: third-country routing of sanctioned goods/funds through Poland, Romania, "
            "Hungary, and Baltic states, OFAC and OFSI secondary sanctions risks for CEE banks "
            "with Russia/Belarus exposure, ECB SSM supervisory expectations for EU banks "
            "on Russia-linked exposures, MONEYVAL findings on sanctions compliance in CEE, "
            "debanking of Russian-connected clients and correspondent banking de-risking, "
            "and enforcement actions against CEE banks for sanctions violations. "
            "Cite: reuters.com, ft.com, bloomberg.com, euractiv.com, occrp.org, "
            "sanctionsnews.com, globalwitness.org, knf.gov.pl, ecb.europa.eu."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # NORDIC & BALTIC — Crypto · ESG (gap topics)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "nb_crypto",
        "title": "Nordic & Baltic — Crypto, MiCA & VASP Licensing",
        "icon": "₿",
        "category": "crypto",
        "region": "Nordic & Baltic",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest crypto-asset and MiCA regulatory developments in the Nordic "
            "and Baltic states in 2026? Cover: Sweden FI VASP supervision and enforcement against "
            "unlicensed exchanges, Denmark Finanstilsynet crypto licensing and MiCA readiness, "
            "Finland Fin-FSA crypto provider registration and consumer warnings, "
            "Norway Finanstilsynet crypto regulation (Norway is EEA but not EU — specific MiCA "
            "implementation timeline), Nordea/SEB/DNB and other major Nordic banks' crypto "
            "custody services and regulatory treatment, Estonia FIU historic VASP cleanups and "
            "current licensed operator list, Latvian and Lithuanian crypto hubs post-cleanup, "
            "and Nordic crypto fraud and investment scam statistics. "
            "Cite: fi.se, finanstilsynet.dk, finanstilsynet.no, finanssivalvonta.fi, "
            "fi.ee, fktk.lv, lb.lt, reuters.com, coindesk.com, dn.se."
        ),
    },
    {
        "id": "nb_esg",
        "title": "Nordic & Baltic — ESG, Green Finance & Sustainable Bonds",
        "icon": "🌱",
        "category": "esg",
        "region": "Nordic & Baltic",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest ESG, sustainable finance, and green bond regulatory developments "
            "in the Nordic and Baltic states in 2026? The Nordics are global leaders in sustainable "
            "finance — this is a critical intelligence area for Nordic-exposed firms. "
            "Cover: Sweden FI ESG supervision and greenwashing enforcement under SFDR, "
            "Norway's Government Pension Fund Global (GPFG/Oil Fund) ESG exclusion decisions, "
            "Denmark FSA SFDR Level 2 implementation and SFDR PAI reporting enforcement, "
            "Nordic green bond issuance statistics and EU Green Bond Standard compliance, "
            "Baltic states' SFDR application as EU members, "
            "and UNPRI Nordic signatory compliance monitoring. "
            "Cite: fi.se, finanstilsynet.dk, finanstilsynet.no, finanssivalvonta.fi, "
            "unpri.org, reuters.com, ft.com, bloomberg.com, esgtoday.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # SOUTH ASIA — Crypto/CBDC · Fintech (gap topics)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "sa_crypto_cbdc",
        "title": "South Asia — Crypto, e-Rupee CBDC & Digital Assets",
        "icon": "₿",
        "category": "crypto",
        "region": "South Asia",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "What are the latest crypto-asset and central bank digital currency (CBDC) regulatory "
            "developments in South Asia in 2026? Cover: India RBI Digital Rupee (e-Rupee) wholesale "
            "and retail pilot — adoption by banks and RBI rollout timeline, "
            "India crypto taxation under section 115BBH (30% tax) and 194S TDS — compliance "
            "burden and exchange reporting, SEBI crypto custody framework for listed firms, "
            "IFSCA GIFT City VASP and crypto framework as India's offshore fintech hub, "
            "Pakistan SBP crypto ban status and potential regulatory reversal, "
            "Bangladesh Bank crypto restrictions, Sri Lanka CBSL digital currency research, "
            "and APG recommendations for South Asian VASP Travel Rule compliance. "
            "Cite: rbi.org.in, sebi.gov.in, ifsca.gov.in, sbp.org.pk, reuters.com, "
            "ft.com, economictimes.indiatimes.com, livemint.com, coindesk.com."
        ),
    },
    {
        "id": "sa_fintech",
        "title": "South Asia — Fintech, UPI & Digital Banking Regulation",
        "icon": "📱",
        "category": "fintech",
        "region": "South Asia",
        "preferred_providers": ["Perplexity", "Groq", "Cerebras"],
        "query": (
            "What are the latest fintech and digital banking regulatory developments in South "
            "Asia in 2026? Cover: India UPI (Unified Payments Interface) — NPCI regulatory "
            "updates, international UPI expansion (Singapore, France, UAE, Mauritius), "
            "RBI digital lending guidelines — compliance for BNPL and lending apps, "
            "RBI Account Aggregator framework — open banking for data sharing, "
            "SEBI investor protection in digital/algo trading platforms, "
            "Bangladesh Bank mobile financial services (bKash, Nagad) regulatory framework, "
            "Pakistan RAAST instant payment system and SBP fintech licensing, "
            "Sri Lanka digital banking licences and mobile money regulation. "
            "Cite: rbi.org.in, npci.org.in, sebi.gov.in, sbp.org.pk, reuters.com, "
            "ft.com, economictimes.indiatimes.com, ft.com, finextra.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # SOUTHEAST ASIA — Crypto · Fintech/Super Apps (gap topics)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "sea_crypto",
        "title": "Southeast Asia — Crypto, DPT Licensing & Travel Rule",
        "icon": "₿",
        "category": "crypto",
        "region": "Southeast Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Groq"],
        "query": (
            "What are the latest crypto-asset regulatory developments across Southeast Asia in 2026? "
            "Cover: MAS Singapore Digital Payment Token (DPT) licensed service providers — "
            "approvals, refusals, and enforcement against unlicensed operators, MAS Travel Rule "
            "enforcement for crypto transfers, Malaysia SC digital asset exchange (DAX) licensing "
            "and investor protection, Thailand SEC crypto exchange supervision and enforcement, "
            "Philippines BSP virtual asset service provider (VASP) registration and AML compliance, "
            "Indonesia OJK crypto asset trading regulation (transition from Bappebti), "
            "Vietnam SBV crypto restrictions and sandbox proposals, "
            "and regional pig-butchering scam operations using crypto. "
            "Cite: mas.gov.sg, sc.com.my, sec.or.th, bsp.gov.ph, ojk.go.id, reuters.com, "
            "bloomberg.com, straitstimes.com, coindesk.com, therecord.media."
        ),
    },
    {
        "id": "sea_fintech_superapps",
        "title": "Southeast Asia — Fintech, Super Apps & Digital Banking",
        "icon": "📱",
        "category": "fintech",
        "region": "Southeast Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest fintech, digital banking, and super app regulatory developments "
            "across Southeast Asia in 2026? Cover: Singapore MAS digital banking licences — "
            "GXS Bank, MariBank, Trust Bank performance and regulatory compliance, "
            "Malaysia BNM digital banking licences — Boost Bank, GXBank, agrobank digital, "
            "Indonesia OJK digital bank regulation (POJK 12/2021) and neobank supervision, "
            "Philippines BSP open finance framework implementation, "
            "Thailand BOT payment regulatory framework and PromptPay developments, "
            "regional super-app regulatory treatment (Grab Financial, Sea/SeaMoney, Gojek), "
            "and cross-border QR payment linkages (SG-TH-MY-ID-PH). "
            "Cite: mas.gov.sg, bnm.gov.my, ojk.go.id, bsp.gov.ph, bot.or.th, reuters.com, "
            "straitstimes.com, channelnewsasia.com, finextra.com, techinasia.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CARIBBEAN & OFFSHORE — Crypto · Tax Transparency (gap topics)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "cb_crypto",
        "title": "Caribbean & Offshore — Crypto, Offshore Funds & VASPs",
        "icon": "₿",
        "category": "crypto",
        "region": "Caribbean",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest crypto-asset regulatory developments in Caribbean offshore "
            "financial centres in 2026? Cover: Cayman Islands CIMA virtual asset service "
            "provider (VASP) registration and enforcement — Cayman is a leading crypto fund "
            "domicile globally, BVI FSC VASP regulatory sandbox and licensed operators, "
            "Bermuda BMA digital asset business licence regime and enforcement, "
            "Bahamas SCB digital asset business licensing, "
            "CFATF AML recommendations for Caribbean VASPs and Travel Rule compliance, "
            "correspondent bank de-risking impact on Caribbean crypto firms, "
            "and offshore crypto fund structures and regulatory risk. "
            "Cite: cima.ky, bvifsc.vg, bma.bm, scb.gov.bs, cfatf-gafic.org, reuters.com, "
            "ft.com, bloomberg.com, coindesk.com, law360.com."
        ),
    },
    {
        "id": "cb_tax_transparency",
        "title": "Caribbean & Offshore — Tax Transparency, CRS & FATCA",
        "icon": "🔍",
        "category": "enforcement",
        "region": "Caribbean",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant tax transparency and automatic exchange of information "
            "regulatory developments for Caribbean offshore financial centres in 2026? "
            "Cover: OECD Common Reporting Standard (CRS) compliance and exchange statistics for "
            "Cayman, BVI, Bermuda, and Bahamas, FATCA (US Foreign Account Tax Compliance Act) "
            "enforcement — IRS reporting by Caribbean financial institutions, "
            "OECD BEPS Pillar Two global minimum tax 15% implementation in offshore centres, "
            "EU blacklist and greylist status for Caribbean territories, "
            "Pandora Papers and offshore disclosure fallout — enforcement actions, "
            "OECD Global Forum on Transparency peer review ratings, "
            "and UK overseas territories beneficial ownership register implementation. "
            "Cite: oecd.org, irs.gov, ft.com, reuters.com, bloomberg.com, "
            "taxjustice.net, globalfinancialintegrity.org, occrp.org."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # WEST AFRICA — Crypto/Mobile Money (gap topic)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "wa_crypto_mobile",
        "title": "West Africa — Crypto, eNaira & Mobile Money Regulation",
        "icon": "📱",
        "category": "crypto",
        "region": "West Africa",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "What are the latest crypto-asset and mobile money regulatory developments in West "
            "Africa in 2026? Cover: Nigeria SEC digital assets regulatory framework under the "
            "Investments and Securities Act 2025 — VASPs licensed in Nigeria and enforcement "
            "against Binance and unlicensed exchanges, CBN eNaira CBDC — adoption metrics, "
            "new use cases, and agent network expansion, Ghana Bank of Ghana eCedi wholesale "
            "CBDC pilot progress and retail digital currency plans, "
            "MTN Mobile Money (MoMo) regulatory compliance in Nigeria, Ghana, and WAEMU zone, "
            "Orange Money and Airtel Money AML/CFT compliance, "
            "GIABA AML recommendations for West African VASP Travel Rule compliance, "
            "and Senegal/Côte d'Ivoire BCEAO digital franc developments. "
            "Cite: sec.gov.ng, cbn.gov.ng, bog.gov.gh, bceao.int, giaba.org, reuters.com, "
            "ft.com, techcabal.com, disruptafrica.com, businessday.ng."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # EAST AFRICA — Crypto/Digital Payments (gap topic)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "ea_crypto_digital",
        "title": "East Africa — Crypto, M-Pesa Ecosystem & Fintech",
        "icon": "📱",
        "category": "crypto",
        "region": "East Africa",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "What are the latest crypto-asset and digital payments regulatory developments in "
            "East Africa in 2026? Cover: Kenya CMA and CBK crypto regulation — CMA's invitation "
            "for public input on virtual assets and licensing framework development, "
            "M-Pesa (Safaricom) regulatory compliance, AML obligations, and regional expansion "
            "(Ethiopia, Mozambique, DRC), Safaricom M-Pesa super-app evolution and CBK oversight, "
            "Rwanda BNR digital finance strategy and crypto guidance, "
            "Tanzania BoT mobile money regulation and digital banking licences, "
            "Uganda BoU mobile money supervision, Ethiopia NBE fintech licensing, "
            "East African Community (EAC) cross-border payment integration, "
            "and ESAAMLG AML recommendations for East African VASPs. "
            "Cite: centralbank.go.ke, cma.or.ke, bnr.rw, bot.go.tz, bou.or.ug, "
            "reuters.com, businessdailyafrica.com, techcabal.com, esaamlg.org."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # NORTH AFRICA — Crypto/Fintech (gap topic)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "naf_crypto_fintech",
        "title": "North Africa — Crypto, Fintech & Digital Banking",
        "icon": "📱",
        "category": "crypto",
        "region": "North Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest crypto-asset and fintech regulatory developments in North Africa "
            "in 2026? Cover: Egypt CBE digital banking licences and open banking strategy, "
            "Egypt FRA crypto regulation status — currently in draft and investment authority "
            "sandbox, Morocco BAM open banking framework and crypto regulation (Morocco lifted "
            "its crypto ban in 2024 — current AMMC licensing status), "
            "Morocco Casablanca Finance City as a fintech hub and regulatory sandbox, "
            "Tunisia BCT digital finance strategy and BIAT/ATB digital banking, "
            "Algeria payments reform and EasyPay/Algérie Poste digital expansion, "
            "MENAFATF AML recommendations for North African VASPs, "
            "and regional mobile money penetration and regulatory treatment. "
            "Cite: cbe.org.eg, bkam.ma, ammc.ma, bct.gov.tn, menafatf.org, reuters.com, "
            "ft.com, ahram.org.eg, moroccoworldnews.com, finextra.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # SOUTHERN AFRICA — Crypto/ESG (gap topic)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "saf_crypto_esg",
        "title": "Southern Africa — Crypto Licensing & Green Finance",
        "icon": "₿",
        "category": "crypto",
        "region": "Southern Africa",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "What are the latest crypto-asset and ESG/green finance regulatory developments in "
            "Southern Africa in 2026? Cover: South Africa FSCA Crypto Asset Service Provider "
            "(CASP) licensing — approved providers, enforcement against unlicensed exchanges, "
            "and mandatory reporting requirements effective 2024, "
            "SARB Project Khokha wholesale CBDC research and Project mBridge participation, "
            "Namibia NAMFISA crypto and fintech regulatory sandbox, "
            "Botswana BoB virtual asset regulatory framework, "
            "Zimbabwe RBZ Zimbabwe Gold (ZiG) digital currency and payment system, "
            "SARB climate-related financial risk guidance for South African banks and insurers, "
            "JSE green bonds and sustainability disclosure obligations, "
            "and ESAAMLG AML compliance for Southern African VASPs. "
            "Cite: fsca.co.za, resbank.co.za, namfisa.com.na, rbz.co.zw, reuters.com, "
            "ft.com, dailymaverick.co.za, businesslive.co.za, itweb.co.za."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CENTRAL AFRICA — Cyber Threats + Crypto/Fintech (BOTH missing)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "caf_cyber_threats",
        "title": "Central Africa — Cyber Threats & Financial Security",
        "icon": "🛡",
        "category": "cyber",
        "region": "Central Africa",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "What are the most significant cybersecurity incidents and financial fraud threats "
            "targeting banks, mobile money platforms, and financial institutions in Central Africa "
            "(DRC, Cameroon, Gabon, Congo-Brazzaville, CAR, Chad, Equatorial Guinea) in 2026? "
            "Include ransomware against government financial systems, mobile money fraud, "
            "BEC fraud targeting state enterprises, national CERT advisories, "
            "and BEAC cybersecurity framework developments. "
            "Cite: reuters.com, ft.com, africanews.com, rfi.fr, theafricareport.com, "
            "jeuneafrique.com, businessincameroon.com, darkreading.com, therecord.media."
        ),
    },
    {
        "id": "caf_crypto_mobile",
        "title": "Central Africa — Mobile Money, Crypto & Fintech",
        "icon": "📱",
        "category": "fintech",
        "region": "Central Africa",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest mobile money, crypto-asset, and fintech regulatory developments "
            "in Central Africa in 2026? Cover: BEAC CEMAC zone digital payments reform — "
            "mobile money regulation across Cameroon, DRC, Gabon, CAR, and Congo-Brazzaville, "
            "Orange Money and MTN MoMo regulatory compliance in CEMAC zone, "
            "DRC BCC (Banque Centrale du Congo) digital finance and mobile banking strategy, "
            "COBAC cross-border payment integration and AML compliance, "
            "GABAC AML recommendations for Central African VASPs, "
            "and fintech startup licensing in Cameroon and Gabon. "
            "Cite: beac.int, bcc.cd, cosumaf.org, gabac.org, reuters.com, "
            "ft.com, africanews.com, theafricareport.com, jeuneafrique.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CENTRAL AMERICA — Crypto/Remittances (gap topic)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "ca_crypto_remittances",
        "title": "Central America — Crypto, Remittances & Digital Finance",
        "icon": "₿",
        "category": "crypto",
        "region": "Central America",
        "preferred_providers": ["Perplexity", "Groq", "OpenRouter"],
        "query": (
            "What are the latest crypto-asset and remittance regulatory developments in Central "
            "America in 2026? Cover: El Salvador Bitcoin adoption — IMF standby arrangement "
            "conditions, BTC legal tender review, Chivo wallet operational status, "
            "and Banco Central de Reserva (BCR) crypto regulatory updates, "
            "Panama crypto regulation — National Assembly bill status and SBP guidance, "
            "Guatemala SIB crypto regulatory sandbox and digital payments, "
            "GAFILAT VASP Travel Rule compliance for Central American states, "
            "remittance corridors (US-Mexico-Central America) and crypto-remittance services "
            "(Strike, Bitso, AirTM) regulatory treatment, "
            "and correspondent banking de-risking impact on Central American banks. "
            "Cite: bcr.gob.sv, superbancos.gob.pa, sib.gob.gt, gafilat.org, reuters.com, "
            "ft.com, bloomberg.com, prensa.com, nacion.com, coindesk.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # OCEANIA — Crypto · ESG/Climate (gap topics)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "oc_crypto",
        "title": "Oceania — Crypto, CASP Licensing & Digital Assets",
        "icon": "₿",
        "category": "crypto",
        "region": "Oceania",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "What are the latest crypto-asset regulatory developments in Australia and New Zealand "
            "in 2026? Cover: Australia Treasury consultation on crypto-asset regulation — "
            "proposed CASP (Crypto Asset Secondary Service Provider) licensing framework and "
            "timeline, ASIC enforcement actions against unlicensed crypto platforms, "
            "AUSTRAC registered digital currency exchange (DCE) compliance and AML enforcement, "
            "Australian Senate crypto inquiry recommendations and government response, "
            "RBA wholesale CBDC (eAUD) Project Acacia status and use cases, "
            "New Zealand FMA crypto service provider licensing consultation, "
            "and APG (Asia/Pacific AML Group) recommendations for Australian/NZ VASPs. "
            "Cite: treasury.gov.au, asic.gov.au, austrac.gov.au, rba.gov.au, fma.govt.nz, "
            "reuters.com, afr.com, smh.com.au, coindesk.com, theblock.co."
        ),
    },
    {
        "id": "oc_esg_climate",
        "title": "Oceania — ESG, Climate Finance & Mandatory Disclosure",
        "icon": "🌱",
        "category": "esg",
        "region": "Oceania",
        "preferred_providers": ["Perplexity", "Groq", "Mistral"],
        "query": (
            "What are the latest ESG, climate finance, and mandatory climate disclosure regulatory "
            "developments in Australia and New Zealand in 2026? Cover: Australia Treasury Laws "
            "Amendment (Financial Market Infrastructure and Other Measures) Act — mandatory "
            "climate-related disclosure obligations for large entities (phased from 2025-2027), "
            "ASIC enforcement approach for climate disclosure and greenwashing, "
            "APRA CPG 229 climate vulnerability assessment — bank and insurer implementation, "
            "RBA climate stress scenario analysis for financial stability, "
            "New Zealand mandatory climate reporting under the Financial Sector (Climate-related "
            "Disclosures and Other Matters) Amendment Act, "
            "and ISSB IFRS S2 adoption timeline in Australia and NZ. "
            "Cite: treasury.gov.au, asic.gov.au, apra.gov.au, rba.gov.au, xrb.govt.nz, "
            "reuters.com, afr.com, smh.com.au, ft.com, esgtoday.com."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CENTRAL ASIA — Crypto/Digital Assets · Sanctions Evasion (gap topics)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "cas_crypto",
        "title": "Central Asia — Crypto, AIFC Hub & Digital Assets",
        "icon": "₿",
        "category": "crypto",
        "region": "Central Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest crypto-asset regulatory developments in Central Asia in 2026? "
            "Cover: Kazakhstan AFSA (Astana Financial Services Authority) digital asset "
            "regulation — VASP licensing, Binance Kazakhstan operations, and crypto mining "
            "regulation by the government (Kazakhstan is a top global Bitcoin mining country), "
            "Kazakhstan AIFC (Astana International Financial Centre) as a fintech/crypto hub, "
            "Uzbekistan CBU virtual assets regulation and licensed exchanges, "
            "Kyrgyzstan NBKR crypto payment pilot, "
            "EAG (Eurasian AML Group) recommendations for Central Asian VASPs, "
            "and Russia-linked crypto sanctions evasion via Central Asian exchanges. "
            "Cite: nationalbank.kz, afsa.kz, cbu.uz, nbkr.kg, eurasiangroup.org, reuters.com, "
            "ft.com, bloomberg.com, astana.kz, coindesk.com."
        ),
    },
    {
        "id": "cas_sanctions_evasion",
        "title": "Central Asia — Russia Sanctions Evasion & AML Risk",
        "icon": "🛑",
        "category": "sanctions",
        "region": "Central Asia",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant Russia sanctions evasion risks involving Central Asian "
            "financial systems in 2026? Central Asia is a key vector for Russia/Belarus sanctions "
            "circumvention — this is a major compliance risk for correspondent banks. "
            "Cover: OFAC and OFSI alerts on Russia-linked transactions routed via Kazakhstan, "
            "Kyrgyzstan, Uzbekistan, and Armenia, secondary sanctions risk for Central Asian "
            "banks maintaining Russia correspondent relationships, "
            "IMF and World Bank warnings on Central Asian banks' Russia exposure, "
            "SWIFT messaging data on Central Asia-Russia transaction volumes, "
            "US Treasury SDN designations of Central Asian entities for sanctions evasion, "
            "and EAG (Eurasian AML Group) effectiveness in detecting sanctions circumvention. "
            "Cite: reuters.com, ft.com, bloomberg.com, occrp.org, sanctionsnews.com, "
            "globalwitness.org, treasury.gov, eurasiangroup.org."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CAUCASUS — Cyber Threats + Crypto/Sanctions (BOTH missing)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "cau_cyber_threats",
        "title": "Caucasus — Cyber Threats & Financial Security",
        "icon": "🛡",
        "category": "cyber",
        "region": "Caucasus",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity incidents and financial threats targeting "
            "banks and financial institutions in Georgia, Armenia, and Azerbaijan in 2026? "
            "Include state-sponsored intrusions (Russia-linked, Iran-linked threat actors), "
            "ransomware against Georgian and Armenian banking infrastructure, "
            "CERT-Georgia and CERT-AM advisories, "
            "cyber incidents related to the ongoing Armenia-Azerbaijan political tensions, "
            "and NBG/CBA/CBAR cybersecurity requirements for financial institutions. "
            "Cite: reuters.com, ft.com, civil.ge, armradio.am, azernews.az, "
            "therecord.media, darkreading.com, securityweek.com, occrp.org."
        ),
    },
    {
        "id": "cau_crypto_sanctions",
        "title": "Caucasus — Crypto, Fintech & Sanctions Circumvention Risk",
        "icon": "₿",
        "category": "crypto",
        "region": "Caucasus",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest crypto-asset and sanctions circumvention risks involving the "
            "Caucasus region (Georgia, Armenia, Azerbaijan) in 2026? "
            "Cover: Georgia ISS VASP regulation and Tbilisi as a crypto hub for Russian "
            "nationals relocating post-2022 sanctions, Armenia CBA crypto regulatory framework "
            "and Armenian banking sector Russia exposure, Azerbaijan CBAR/FIMSA crypto guidance, "
            "MONEYVAL findings on Caucasus AML/CFT compliance, "
            "OFAC SDN designations of Caucasus entities for Russia sanctions evasion, "
            "and Georgia's EU accession financial sector alignment obligations. "
            "Cite: nbg.gov.ge, cba.am, cbar.az, fimsa.gov.az, moneyval.coe.int, reuters.com, "
            "ft.com, civil.ge, armradio.am, occrp.org."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # INDIAN OCEAN — Cyber Threats + Crypto/Fintech (BOTH missing)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "io_cyber_threats",
        "title": "Indian Ocean Islands — Cyber Threats & Financial Security",
        "icon": "🛡",
        "category": "cyber",
        "region": "Indian Ocean",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity threats and financial fraud incidents "
            "targeting banks and financial institutions in Mauritius, Seychelles, Maldives, "
            "Comoros, and other Indian Ocean islands in 2026? "
            "Include ransomware against offshore banking infrastructure, digital banking fraud, "
            "phishing campaigns targeting offshore wealth management clients, "
            "CERT-MU (Mauritius) and national CERT advisories, "
            "BOM and FSC Mauritius cybersecurity requirements for financial institutions, "
            "and cross-border financial crime exploiting Indian Ocean offshore centres. "
            "Cite: reuters.com, ft.com, lexpress.mu, seychellesnewsagency.com, "
            "darkreading.com, therecord.media, securityweek.com, bom.intnet.mu."
        ),
    },
    {
        "id": "io_crypto_fintech",
        "title": "Indian Ocean — Crypto, Fintech Hub & Tax Transparency",
        "icon": "₿",
        "category": "crypto",
        "region": "Indian Ocean",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest crypto-asset, fintech, and tax transparency regulatory "
            "developments in Indian Ocean financial centres in 2026? "
            "Cover: Mauritius FSC virtual asset and initial token offering licence regime — "
            "licensed VASPs and enforcement, Mauritius FATF grey list exit (removed 2024) — "
            "ongoing enhanced monitoring obligations, BOM Mauritius digital currency strategy, "
            "Seychelles FSA virtual asset service provider regulation and enforcement, "
            "Maldives MMA fintech strategy, ESAAMLG compliance for Indian Ocean VASPs, "
            "OECD CRS/FATCA automatic exchange compliance for Mauritius and Seychelles, "
            "and Indian Ocean offshore centre EU blacklist status. "
            "Cite: fscmauritius.org, bom.intnet.mu, fsaseychelles.sc, mma.gov.mv, "
            "esaamlg.org, reuters.com, ft.com, lexpress.mu, oecd.org."
        ),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # PACIFIC ISLANDS — Cyber Threats + Crypto/Remittances (BOTH missing)
    # ═════════════════════════════════════════════════════════════════════════
    {
        "id": "pi_cyber_threats",
        "title": "Pacific Islands — Cyber Threats & Financial Security",
        "icon": "🛡",
        "category": "cyber",
        "region": "Pacific Islands",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the most significant cybersecurity threats and financial fraud incidents "
            "targeting banks, government agencies, and financial institutions in the Pacific "
            "Islands (Fiji, Papua New Guinea, Vanuatu, Solomon Islands, Samoa, Tonga) in 2026? "
            "Include ransomware attacks against Pacific government financial systems, "
            "digital banking fraud targeting remittance recipients, "
            "China-linked cyber operations against Pacific Island nations (a growing concern "
            "given China's Pacific infrastructure investment), CERT-PG and national advisories, "
            "and RBF/BPNG cybersecurity requirements for financial institutions. "
            "Cite: reuters.com, ft.com, fijitimes.com, postcourier.com.pg, therecord.media, "
            "darkreading.com, securityweek.com, rnz.co.nz, abc.net.au."
        ),
    },
    {
        "id": "pi_crypto_remittances",
        "title": "Pacific Islands — Crypto, Remittances & De-Risking",
        "icon": "📱",
        "category": "fintech",
        "region": "Pacific Islands",
        "preferred_providers": ["Perplexity", "LLM7", "Mistral"],
        "query": (
            "What are the latest crypto-asset, remittance, and financial inclusion regulatory "
            "developments in the Pacific Islands in 2026? "
            "Remittances are the largest source of foreign exchange for many Pacific states, "
            "and correspondent banking de-risking has severely impacted Pacific financial access. "
            "Cover: correspondent bank de-risking — which Pacific banks have lost correspondent "
            "relationships and regulatory responses, World Bank/ADB remittance cost reduction "
            "initiatives, crypto-remittance services (Strike, Bitso, Coins.ph) regulatory "
            "treatment in Fiji, PNG, and Solomon Islands, "
            "RBF Fiji digital payments strategy, BPNG PNG fintech regulatory sandbox, "
            "Vanuatu VFSC VASP regulation and offshore financial centre status, "
            "and APG recommendations for Pacific Islands financial inclusion vs AML compliance. "
            "Cite: rbf.gov.fj, bankpng.gov.pg, vfsc.vu, apgml.org, worldbank.org, "
            "reuters.com, rnz.co.nz, abc.net.au, fijitimes.com."
        ),
    },
]

PLACEHOLDER = (
    "Scan skipped (--no-scan mode). Run without --no-scan and with at least one "
    "AI provider key in .env to fetch live regulatory intelligence."
)


_DEEPSEEK_ENRICH_PROMPT = """\
You are a financial regulatory compliance analyst. You have been given raw regulatory intelligence \
for the topic "{title}" ({region}). Extract and structure the key findings.

Raw intelligence:
{summary}

Respond in this EXACT JSON format (no markdown, no code fences):
{{
  "risk_level": "HIGH|MEDIUM|LOW",
  "key_actions": ["action 1", "action 2", "action 3"],
  "compliance_deadline": "e.g. Q1 2027 or Immediate or Ongoing",
  "insight": "2-3 sentence synthesised insight that adds analytical depth beyond the raw text"
}}"""


def _enrich_topic(raw: dict) -> dict:
    """Enrich a raw scan with structured analysis using an EU/UK-hosted provider.
    Uses Mistral (EU-hosted, FR) or the standard UK fallback chain.
    DeepSeek (CN) is excluded — UK GDPR Art.44 international transfer restriction.
    """
    import os, json as _json
    from ai_connector import chat_regulatory
    summary = raw.get("summary", "")
    if not summary or raw.get("error"):
        return raw
    prompt = _DEEPSEEK_ENRICH_PROMPT.format(
        title=raw.get("title", ""),
        region=raw.get("region", ""),
        summary=summary[:2000],
    )
    # Prefer Mistral (EU-FR) or Groq; explicitly exclude DeepSeek via order
    enrich_order = ["Mistral", "Groq", "Cerebras", "Anthropic", "Cohere", "GitHub", "LLM7", "OpenRouter"]
    try:
        result = chat_regulatory(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            prefer_web_search=False,
            provider_hint="Mistral" if os.getenv("MISTRAL_API_KEY") else None,
        )
        enriched_by = result.get("provider", "AI")
        content = result.get("content", "").strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        enriched = _json.loads(content)
        return {
            **raw,
            "risk_level":          enriched.get("risk_level", ""),
            "key_actions":         enriched.get("key_actions", []),
            "compliance_deadline": enriched.get("compliance_deadline", ""),
            "insight":             enriched.get("insight", ""),
            "enriched_by":         enriched_by,
        }
    except Exception as e:
        return {**raw, "enrich_error": str(e)}


def _scan_topic(topic: dict, no_scan: bool) -> dict:
    if no_scan:
        return {
            **topic,
            "summary": PLACEHOLDER,
            "citations": [],
            "provider": None,
            "error": "no_scan",
            "scanned_at": datetime.now().isoformat(),
        }

    try:
        from ai_connector import scan_topic_with_fallback
        preferred = topic.get("preferred_providers", [])
        provider_hint = preferred[0] if preferred else None
        region = topic.get("region", "UK")
        # Map topic regions to ai_connector system prompt keys
        _REGION_MAP = {
            "UK":            "UK",
            "North America": "Americas",
            "Latin America": "Americas",
            "Europe":        "UK",      # EU regulatory tone closest to UK system prompt
            "Asia":          "Asia",
            "Africa":        "Africa",
            "Global":        "UK",      # Global topics default to UK-tone system prompt
        }
        ai_region = _REGION_MAP.get(region, "UK")
        # Append expanded news channel list: cover all regions via AI data layer
        _REGION_NEWS = {
            "UK": (
                "reuters.com, bloomberg.com, ft.com, bbc.co.uk, sky.com, theguardian.com, "
                "thetimes.co.uk, independent.co.uk, cityam.com, moneymarketing.co.uk, "
                "computerweekly.com, theregister.com, darkreading.com, infosecurity-magazine.com"
            ),
            "North America": (
                "reuters.com, bloomberg.com, wsj.com, cnbc.com, cnn.com, nytimes.com, "
                "washingtonpost.com, politico.com, americanbanker.com, thehill.com, "
                "krebsonsecurity.com, darkreading.com, securityweek.com, therecord.media, bleepingcomputer.com"
            ),
            "Europe": (
                "reuters.com, ft.com, bloomberg.com, bbc.com, dw.com, euronews.com, "
                "politico.eu, thelocal.de, lemonde.fr, corriere.it, elpais.com, "
                "heise.de, theregister.com, darkreading.com, securityweek.com"
            ),
            "Latin America": (
                "reuters.com, bloomberg.com, bbc.com, apnews.com, cnn.com, "
                "infobae.com, folha.uol.com.br, eluniversal.com.mx, larepublica.co, "
                "latinnewsdaily.com, darkreading.com, securityweek.com, therecord.media"
            ),
            "Asia": (
                "reuters.com, bloomberg.com, scmp.com, nikkei.com, cnbc.com, bbc.com, "
                "straitstimes.com, channelnewsasia.com, thehindu.com, economictimes.indiatimes.com, "
                "smh.com.au, afr.com, therecord.media, darkreading.com, securityweek.com"
            ),
            "Africa": (
                "reuters.com, bloomberg.com, bbc.com, aljazeera.com, ft.com, "
                "businessday.ng, dailymaverick.co.za, theafricareport.com, africanews.com, "
                "techcabal.com, darkreading.com, securityweek.com, therecord.media"
            ),
            "Global": (
                "reuters.com, bloomberg.com, ft.com, bbc.com, wsj.com, "
                "fatf-gafi.org, bis.org, fsb.org, coindesk.com, theblock.co, "
                "acams.org, darkreading.com, therecord.media, securityweek.com"
            ),
        }
        region_news = _REGION_NEWS.get(region, _REGION_NEWS["UK"])
        query = topic["query"] + (
            f" Supplement official regulator sources with live news from: {region_news}."
            " Also check global standards: bis.org (Basel Committee), fsb.org (Financial Stability Board),"
            " oecd.org, worldbank.org, opencorporates.com."
            " Prioritise primary regulator publications first, then news channels for recency and verification."
        )
        result = scan_topic_with_fallback(
            query, topic["id"],
            provider_hint=provider_hint,
            region=ai_region,
        )
        raw = {
            **topic,
            "summary": result.get("summary", ""),
            "citations": result.get("citations", []),
            "provider": result.get("provider"),
            "error": result.get("error"),
            "scanned_at": datetime.now().isoformat(),
        }
        return _enrich_topic(raw)
    except Exception as e:
        return {
            **topic,
            "summary": f"Scan failed: {e}",
            "citations": [],
            "provider": None,
            "error": str(e),
            "scanned_at": datetime.now().isoformat(),
        }


def _save_to_caucus(briefing: dict) -> int:
    """Append every snippet + source URL from this run to the accumulating Data
    Caucus store (caucus_snippets.json). Deduplicated by URL and snippet text;
    the store only grows, so intelligence persists across runs."""
    caucus_path = TMP_DIR / "caucus_snippets.json"
    existing: list = []
    if caucus_path.exists():
        try:
            with open(caucus_path, encoding="utf-8") as f:
                existing = json.load(f)
            if not isinstance(existing, list):
                existing = []
        except Exception:
            existing = []

    seen_urls = {e.get("url", "") for e in existing if isinstance(e, dict) and e.get("url")}
    seen_text = {(e.get("snippet", "") or "")[:80].lower() for e in existing if isinstance(e, dict)}
    date = briefing.get("generated_date", "")
    added = 0

    for topic in briefing.get("topics", []) or []:
        if not topic or topic.get("error"):
            continue
        title = topic.get("title", "")
        region = topic.get("region", "")
        provider = topic.get("provider", "")
        content = str(topic.get("content") or topic.get("summary") or "").strip()
        cites = [c for c in (topic.get("citations") or []) if isinstance(c, str) and c.startswith("http")]

        # Snippet entry (first URL attached if present)
        key = content[:80].lower()
        if content and key not in seen_text:
            seen_text.add(key)
            existing.append({
                "snippet": content[:1200], "url": cites[0] if cites else "",
                "title": title, "region": region, "date": date, "source": provider,
            })
            added += 1
        # Every source URL as its own retrievable entry
        for u in cites:
            if u not in seen_urls:
                seen_urls.add(u)
                existing.append({
                    "snippet": "", "url": u, "title": title,
                    "region": region, "date": date, "source": provider,
                })
                added += 1

    # Cap growth (keep most recent 5000) and persist.
    existing = existing[-5000:]
    try:
        with open(caucus_path, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=2, ensure_ascii=False)
    except Exception as exc:
        print(f"[daily_update] ⚠ caucus save failed: {exc}")
    return added


def run(no_scan: bool = False) -> dict:
    n = len(TOPICS)
    region_counts = {}
    for t in TOPICS:
        region_counts[t["region"]] = region_counts.get(t["region"], 0) + 1
    regions_str = " · ".join(f"{r}: {c}" for r, c in region_counts.items())
    print(f"[daily_update] Starting — {datetime.now().strftime('%Y-%m-%d %H:%M')} — {n} topics ({regions_str})")

    results: list = [None] * n

    # Scan topics with limited concurrency to avoid rate-limiting all providers simultaneously.
    # 3 workers = enough parallelism for speed without hitting per-provider RPM caps.
    workers = min(n, 3)
    with ThreadPoolExecutor(max_workers=workers) as executor:
        future_to_idx = {
            executor.submit(_scan_topic, topic, no_scan): i
            for i, topic in enumerate(TOPICS)
        }
        for future in as_completed(future_to_idx):
            idx = future_to_idx[future]
            result = future.result()
            results[idx] = result
            provider_note = f" via {result['provider']}" if result.get("provider") else ""
            status = "✓" if not result.get("error") else "⚠"
            print(f"[daily_update]   {status} [{idx+1}/{n}] {result['title']}{provider_note}")

    # Retry pass — topics that failed due to rate limits get a second attempt after a pause.
    failed_idxs = [i for i, r in enumerate(results) if r and r.get("error") in ("all_failed", "no_provider")]
    if failed_idxs and not no_scan:
        print(f"[daily_update] {len(failed_idxs)} topics rate-limited — retrying in 60s…")
        time.sleep(60)
        with ThreadPoolExecutor(max_workers=2) as executor:
            retry_futures = {
                executor.submit(_scan_topic, TOPICS[i], no_scan): i
                for i in failed_idxs
            }
            for future in as_completed(retry_futures):
                idx = retry_futures[future]
                result = future.result()
                results[idx] = result
                provider_note = f" via {result['provider']}" if result.get("provider") else ""
                status = "✓" if not result.get("error") else "⚠"
                print(f"[daily_update]   retry {status} [{idx+1}/{n}] {result['title']}{provider_note}")

    briefing = {
        "generated_at": datetime.now().isoformat(),
        "generated_date": datetime.now().strftime("%d %b %Y"),
        "generated_time": datetime.now().strftime("%H:%M"),
        "no_scan": no_scan,
        "topics": results,
        "topics_scanned": sum(1 for r in results if r and not r.get("error")),
        "providers_used": list({r["provider"] for r in results if r and r.get("provider")}),
        "regions": list(region_counts.keys()),
    }

    out_path = TMP_DIR / "daily_intelligence.json"
    success_rate = briefing["topics_scanned"] / n if n else 0

    # Preserve last good data if this run was a total failure (< 20% success).
    # This prevents a bad run from wiping out a previous successful briefing.
    if success_rate < 0.2 and out_path.exists():
        print(f"[daily_update] ⚠ Only {briefing['topics_scanned']}/{n} topics scanned (<20%) — keeping previous data.")
        with open(out_path, encoding="utf-8") as f:
            return json.load(f)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(briefing, f, indent=2, ensure_ascii=False)

    # Always persist every snippet + source URL to the accumulating Data Caucus
    # so intelligence is never lost between runs (daily_intelligence.json is
    # overwritten each run; the caucus store only grows, deduplicated).
    caucus_added = _save_to_caucus(briefing)

    print(f"[daily_update] Done. {briefing['topics_scanned']}/{n} topics scanned. "
          f"Providers: {', '.join(briefing['providers_used']) or 'none'}")
    print(f"[daily_update] Saved to: {out_path}")
    print(f"[daily_update] Data Caucus: +{caucus_added} snippets/URLs persisted "
          f"({TMP_DIR / 'caucus_snippets.json'})")
    return briefing


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Daily regulatory intelligence update")
    parser.add_argument("--no-scan", action="store_true", help="Skip AI scanning (for testing)")
    args = parser.parse_args()
    run(no_scan=args.no_scan)
