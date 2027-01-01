"""
Perplexity Web Intelligence Scanner
Queries Perplexity's sonar model (live web search) for up-to-date regulatory
information relevant to CASS, FCA, and banking security reports.

Usage (standalone):
    python tools/perplexity_scan.py --topic "CASS 7 client money updates 2026"
    python tools/perplexity_scan.py --report country_risk --region "N. America" --country "United States"

Usage (imported by other tools):
    from tools.perplexity_scan import scan_regulatory_topic, build_regulatory_context
"""

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent.parent
# Use explicit path so load_dotenv finds .env regardless of CWD (subprocess safety)
load_dotenv(dotenv_path=BASE_DIR / ".env")
TMP_DIR = BASE_DIR / ".tmp"
TMP_DIR.mkdir(exist_ok=True)

PERPLEXITY_BASE_URL = "https://api.perplexity.ai"
# Perplexity Agent API (/v1/responses) web-search model id. The old "sonar-pro"
# returns HTTP 400 "model not supported" on /v1/responses and 403 on the legacy
# /chat/completions — which silently killed all live web search (daily feeds,
# cyber/world reports). Verified against GET /v1/models.
PERPLEXITY_MODEL = "perplexity/sonar"
# Endpoint preference order — tried in sequence until one succeeds:
#   1. Agent API (new, Dec 2026+)
#   2. Chat Completions (OpenAI-compatible, legacy fallback)
_PERPLEXITY_ENDPOINTS = [
    "https://api.perplexity.ai/v1/responses",   # Agent API (preferred)
    "https://api.perplexity.ai/chat/completions", # OpenAI-compat fallback
]
PERPLEXITY_RESPONSES_URL = _PERPLEXITY_ENDPOINTS[0]  # kept for backwards compat

# ── Official regulatory handbook & source material URLs per region ─────────────
# These are fed into scan queries so Perplexity fetches content directly from
# official government / regulatory sources rather than secondary commentary.
OFFICIAL_SOURCES = {
    "UK": [
        "site:handbook.fca.org.uk",
        "site:fca.org.uk",
        "site:bankofengland.co.uk",
    ],
    "N. America": [
        "site:sec.gov",
        "site:cftc.gov",
        "site:finra.org",
        "site:federalreserve.gov",
        "site:sipc.org",
    ],
    "Latin America": [
        "site:bcb.gov.br",
        "site:bcra.gob.ar",
        "site:cnbv.gob.mx",
        "site:cmfchile.cl",
        "site:superfinanciera.gov.co",
    ],
    "Asia Pacific": [
        "site:sfc.hk",
        "site:asic.gov.au",
        "site:mas.gov.sg",
        "site:fsa.go.jp",
    ],
    "Europe": [
        "site:esma.europa.eu",
        "site:eba.europa.eu",
        "site:bafin.de",
        "site:amf-france.org",
        "site:centralbank.ie",
        "site:bankingsupervision.europa.eu",
    ],
    "Africa": [
        "site:fsca.co.za",
        "site:resbank.co.za",
        "site:sec.gov.ng",
        "site:cbn.gov.ng",
        "site:cma.or.ke",
        "site:fscmauritius.org",
    ],
    "Middle East": [
        "site:centralbank.ae",
        "site:dfsa.ae",
        "site:fsra.ae",
        "site:sama.gov.sa",
        "site:cma.org.sa",
        "site:qfcra.com",
        "site:cbb.gov.bh",
        "site:menafatf.org",
    ],
    "South Asia": [
        "site:rbi.org.in",
        "site:sebi.gov.in",
        "site:ifsca.gov.in",
        "site:sbp.org.pk",
        "site:secp.gov.pk",
        "site:bb.org.bd",
        "site:cbsl.gov.lk",
    ],
    "Southeast Asia": [
        "site:mas.gov.sg",
        "site:bnm.gov.my",
        "site:ojk.go.id",
        "site:bot.or.th",
        "site:bsp.gov.ph",
        "site:sbv.gov.vn",
    ],
    "Eastern Europe": [
        "site:knf.gov.pl",
        "site:cnb.cz",
        "site:bnr.ro",
        "site:bank.gov.ua",
        "site:eba.europa.eu",
        "site:esma.europa.eu",
        "site:coe.int",
    ],
    "Nordic Baltic": [
        "site:finanstilsynet.no",
        "site:finanstilsynet.dk",
        "site:fi.se",
        "site:finanssivalvonta.fi",
        "site:fi.ee",
        "site:fktk.lv",
        "site:lb.lt",
    ],
    "Caribbean": [
        "site:cima.ky",
        "site:bma.bm",
        "site:bvifsc.vg",
        "site:fscjamaica.org",
        "site:eccb-centralbank.org",
        "site:cfatf-gafic.org",
    ],
    "Oceania": [
        "site:asic.gov.au",
        "site:apra.gov.au",
        "site:austrac.gov.au",
        "site:rbnz.govt.nz",
        "site:fma.govt.nz",
    ],
    "Central America": [
        "site:sugef.fi.cr",
        "site:superbancos.gob.pa",
        "site:ssf.gob.sv",
        "site:cnbs.gob.hn",
        "site:sib.gob.gt",
        "site:gafilat.org",
    ],
    "North Africa": [
        "site:cbe.org.eg",
        "site:fra.gov.eg",
        "site:bkam.ma",
        "site:ammc.ma",
        "site:bct.gov.tn",
        "site:menafatf.org",
    ],
    "West Africa": [
        "site:cbn.gov.ng",
        "site:sec.gov.ng",
        "site:bog.gov.gh",
        "site:bceao.int",
        "site:giaba.org",
    ],
    "East Africa": [
        "site:centralbank.go.ke",
        "site:cma.or.ke",
        "site:bnr.rw",
        "site:nbe.gov.et",
        "site:bou.or.ug",
        "site:bot.go.tz",
        "site:esaamlg.org",
    ],
    "Southern Africa": [
        "site:resbank.co.za",
        "site:fsca.co.za",
        "site:bna.ao",
        "site:bankofbotswana.bw",
        "site:namfisa.com.na",
        "site:boz.zm",
        "site:esaamlg.org",
    ],
    "Central Africa": [
        "site:beac.int",
        "site:bcc.cd",
        "site:cosumaf.org",
        "site:gabac.org",
    ],
    "Central Asia": [
        "site:nationalbank.kz",
        "site:afsa.kz",
        "site:cbu.uz",
        "site:nbkr.kg",
        "site:eurasiangroup.org",
    ],
    "Caucasus": [
        "site:nbg.gov.ge",
        "site:cba.am",
        "site:cbar.az",
        "site:fimsa.gov.az",
        "site:coe.int",
    ],
    "Indian Ocean": [
        "site:bom.mu",
        "site:fscmauritius.org",
        "site:cbs.sc",
        "site:fsaseychelles.sc",
        "site:mma.gov.mv",
        "site:esaamlg.org",
    ],
    "Pacific Islands": [
        "site:rbf.gov.fj",
        "site:bankpng.gov.pg",
        "site:sc.gov.pg",
        "site:vfsc.vu",
        "site:cbsi.com.sb",
        "site:apgml.org",
    ],
}

# ── Region-specific scan topic templates ──────────────────────────────────────
REGIONAL_SCAN_TOPICS = {
    "N. America": [
        "SEC Rule 15c3-3 customer protection rule updates {year} site:sec.gov",
        "CFTC Rule 1.20 FCM segregation requirements {year} site:cftc.gov",
        "SIPC investor protection coverage updates {year} site:sipc.org",
        "FINRA broker-dealer client asset rules {year} site:finra.org",
        "US SEC enforcement broker custody violations {year}",
        "Federal Reserve capital requirements banking {year} site:federalreserve.gov",
        "US FinCEN AML Bank Secrecy Act enforcement {year}",
    ],
    "United States": [
        "SEC Rule 15c3-3 customer protection rule updates {year} site:sec.gov",
        "CFTC Rule 1.20 FCM segregation requirements {year} site:cftc.gov",
        "SIPC investor protection coverage updates {year} site:sipc.org",
        "FINRA broker-dealer enforcement actions {year} site:finra.org",
        "OFAC SDN list sanctions updates {year} site:treasury.gov",
    ],
    "Canada": [
        "OSFI capital requirements updates {year} site:osfi-bsif.gc.ca",
        "CIRO Canadian Investment Regulatory Organization dealer member rules client asset protection {year} site:ciro.ca",
        "CIRO Form 1 client asset segregation reporting requirements {year}",
        "Canada FINTRAC AML reporting requirements {year}",
    ],
    "Latin America": [
        "Banco Central do Brasil payment services regulation {year} site:bcb.gov.br",
        "Brazil Law 12865 patrimônio separado fintech update {year}",
        "BCRA Argentina client asset segregation {year} site:bcra.gob.ar",
        "CNBV Mexico Fintech Law 2018 updates {year} site:cnbv.gob.mx",
        "CMF Chile financial services regulation {year} site:cmfchile.cl",
        "SFC Colombia regulation finanzas {year} site:superfinanciera.gov.co",
        "LATAM cross-border client money regulations {year}",
    ],
    "Brazil": [
        "Banco Central do Brasil regulation {year} site:bcb.gov.br",
        "CVM Brazil securities enforcement {year} site:gov.br/cvm",
        "Brazil Law 12865 payment services updates {year}",
    ],
    "Argentina": [
        "BCRA Communiqué A 6859 PSP client asset segregation {year} site:bcra.gob.ar",
        "CNV Argentina securities regulation {year}",
    ],
    "Mexico": [
        "CNBV Mexico financial services regulation {year} site:cnbv.gob.mx",
        "Banxico Mexico fintech law payments {year} site:banxico.org.mx",
        "Mexico Ley Fintech 2018 enforcement updates {year}",
    ],
    "Chile": [
        "CMF Chile financial markets commission {year} site:cmfchile.cl",
        "Chile Law 21521 fintech financial services {year}",
    ],
    "Colombia": [
        "Superintendencia Financiera Colombia {year} site:superfinanciera.gov.co",
        "SFC Colombia client asset protection rules {year}",
    ],
    "Asia Pacific": [
        "SFC Hong Kong client money securities rules {year} site:sfc.hk",
        "ASIC client money reporting rules {year} site:asic.gov.au",
        "MAS Singapore SFA trust account safeguarding {year} site:mas.gov.sg",
        "FSA Japan FIEA customer asset separation {year} site:fsa.go.jp",
        "APAC cross-border client asset regulations {year}",
        "MAS Notice SFA 04-N18 digital token custody {year} site:mas.gov.sg",
    ],
    "Hong Kong": [
        "SFC Hong Kong client money securities rules {year} site:sfc.hk",
        "HKMA banking supervision client assets {year} site:hkma.gov.hk",
        "SFC Hong Kong enforcement actions {year} site:sfc.hk",
    ],
    "Australia": [
        "ASIC client money reporting rules {year} site:asic.gov.au",
        "APRA prudential requirements banks {year} site:apra.gov.au",
        "AUSTRAC AML CTF enforcement {year} site:austrac.gov.au",
    ],
    "Singapore": [
        "MAS SFA trust account safeguarding PSA {year} site:mas.gov.sg",
        "MAS Technology Risk Management Guidelines {year} site:mas.gov.sg",
        "MAS Notice SFA 04-N18 custody guidance {year} site:mas.gov.sg",
    ],
    "Japan": [
        "FSA Japan FIEA financial instruments exchange law {year} site:fsa.go.jp",
        "Japan FSA customer asset protection regulations {year} site:fsa.go.jp",
    ],
    "India": [
        "SEBI securities regulation client assets {year} site:sebi.gov.in",
        "RBI banking regulations digital payments {year} site:rbi.org.in",
    ],
    "Europe": [
        "ESMA MiFID II Article 16 client asset segregation enforcement {year} site:esma.europa.eu",
        "MiFID II Delegated Regulation EU 2017/593 client asset rules update {year}",
        "EBA banking authority capital requirements DORA {year} site:eba.europa.eu",
        "ECB banking supervision SSM supervisory priorities {year} site:bankingsupervision.europa.eu",
        "EU DORA Digital Operational Resilience Act implementation {year} site:esma.europa.eu",
        "PSD3 EMAR payment services safeguarding rules EU {year} site:ec.europa.eu",
        "EU AMLA Anti-Money Laundering Authority timeline {year}",
        "BaFin Germany financial enforcement actions {year} site:bafin.de",
        "AMF France financial market regulation {year} site:amf-france.org",
        "Central Bank Ireland client asset regulations enforcement {year} site:centralbank.ie",
    ],
    "Germany": [
        "BaFin Germany enforcement actions {year} site:bafin.de",
        "BaFin WpHG securities trading regulation {year} site:bafin.de",
        "Germany MiFID II client asset implementation {year}",
    ],
    "France": [
        "AMF France financial market regulation {year} site:amf-france.org",
        "ACPR France banking supervision {year}",
        "France MiFID II client money enforcement {year}",
    ],
    "Ireland": [
        "Central Bank Ireland client asset regulations {year} site:centralbank.ie",
        "CBI Ireland MiFID II enforcement {year} site:centralbank.ie",
        "Ireland client asset regulations 2015 updates {year}",
    ],
    "Luxembourg": [
        "CSSF Luxembourg fund regulation {year} site:cssf.lu",
        "Luxembourg UCITS fund manager client assets {year}",
    ],
    "Switzerland": [
        "FINMA Switzerland FinSA FinIA updates {year} site:finma.ch",
        "FINMA enforcement actions financial services {year} site:finma.ch",
    ],
    "Africa": [
        "FSCA South Africa financial sector conduct {year} site:fsca.co.za",
        "SARB South Africa Prudential Authority banking supervision {year} site:resbank.co.za",
        "South Africa COFI Bill Conduct of Financial Institutions client asset trust property {year}",
        "SEC Nigeria capital markets regulation ISA {year} site:sec.gov.ng",
        "CBN Nigeria banking sector updates {year} site:cbn.gov.ng",
        "CMA Kenya capital markets regulation {year} site:cma.or.ke",
        "FSC Mauritius VAITOS Act virtual asset digital asset regulation {year} site:fscmauritius.org",
        "Africa FATF mutual evaluation AML compliance {year} site:fatf-gafi.org",
        "ESAAMLG East Southern Africa AML CFT updates {year}",
        "GIABA West Africa AML CFT updates Nigeria Ghana Senegal {year}",
        "BCEAO WAEMU banking regulation West Africa {year} site:bceao.int",
        "BEAC CEMAC banking regulation Central Africa {year} site:beac.int",
    ],
    "South Africa": [
        "FSCA South Africa FAIS Act client asset trust property {year} site:fsca.co.za",
        "SARB Prudential Authority South Africa banking supervision {year} site:resbank.co.za",
        "South Africa Financial Markets Act client securities segregation {year}",
        "South Africa COFI Bill conduct financial institutions {year}",
        "South Africa FATF grey list status updates {year} site:fatf-gafi.org",
        "FICA Financial Intelligence Centre Act South Africa AML {year}",
    ],
    "Nigeria": [
        "SEC Nigeria investment securities act {year} site:sec.gov.ng",
        "CBN Nigeria banking regulation payment services {year} site:cbn.gov.ng",
        "Nigeria FATF AML compliance {year} site:fatf-gafi.org",
    ],
    "Kenya": [
        "CMA Kenya capital markets authority regulation {year} site:cma.or.ke",
        "CBK Kenya central bank regulation {year} site:centralbank.go.ke",
        "Kenya FATF ESAAMLG AML compliance {year}",
    ],
    "Mauritius": [
        "FSC Mauritius financial services commission {year} site:fscmauritius.org",
        "BOM Mauritius bank of mauritius regulation {year} site:bom.mu",
        "Mauritius FATF AML compliance gateway Africa {year}",
    ],
    "Egypt": [
        "EFSA Egypt financial supervisory authority {year} site:efsa.gov.eg",
        "CBE Egypt central bank regulation {year} site:cbe.org.eg",
    ],
    "Ghana": [
        "SEC Ghana securities regulation {year} site:sec.gov.gh",
        "Bank of Ghana financial supervision {year} site:bog.gov.gh",
    ],
    "Middle East": [
        "CBUAE Central Bank UAE financial regulation AML cyber {year} site:centralbank.ae",
        "DFSA Dubai Financial Services Authority regulatory updates {year} site:dfsa.ae",
        "SAMA Saudi Arabia banking cyber AML regulation {year} site:sama.gov.sa",
        "QFCRA Qatar financial centre regulatory updates {year} site:qfcra.com",
        "UAE AML Law enforcement financial crime FATF {year}",
        "MENAFATF Middle East North Africa AML compliance {year} site:menafatf.org",
    ],
    "South Asia": [
        "RBI Reserve Bank India cybersecurity banking regulation {year} site:rbi.org.in",
        "SEBI India securities regulation enforcement {year} site:sebi.gov.in",
        "IFSCA GIFT City financial services regulation {year} site:ifsca.gov.in",
        "SBP Pakistan banking regulation AML cyber {year} site:sbp.org.pk",
        "Bangladesh Bank AML CFT regulations {year} site:bb.org.bd",
        "India FATF mutual evaluation AML compliance {year}",
    ],
    "Southeast Asia": [
        "MAS Singapore financial services regulation technology risk {year} site:mas.gov.sg",
        "BNM Malaysia banking regulation RMiT AML {year} site:bnm.gov.my",
        "OJK Indonesia financial services regulation AML {year} site:ojk.go.id",
        "BOT Thailand banking regulation cyber AML {year} site:bot.or.th",
        "BSP Philippines banking regulation AML compliance {year} site:bsp.gov.ph",
        "ASEAN financial regulation cross-border compliance {year}",
    ],
    "Eastern Europe": [
        "DORA Digital Operational Resilience Act implementation Eastern Europe {year} site:eba.europa.eu",
        "MiCA crypto-asset regulation Poland Czech Romania {year} site:esma.europa.eu",
        "KNF Poland financial supervision AML enforcement {year} site:knf.gov.pl",
        "CNB Czech National Bank banking regulation {year} site:cnb.cz",
        "BNR Romania banking regulation AML compliance {year} site:bnr.ro",
        "MONEYVAL Eastern Europe AML CFT mutual evaluation {year} site:coe.int",
    ],
    "Nordic Baltic": [
        "Finanstilsynet Norway Denmark financial supervision DORA AML {year} site:finanstilsynet.no",
        "Finansinspektionen Sweden financial regulation AML enforcement {year} site:fi.se",
        "Fin-FSA Finland financial supervision custody AML {year} site:finanssivalvonta.fi",
        "Finantsinspektsioon Estonia AML financial supervision {year} site:fi.ee",
        "FKTK Latvia financial supervision AML enforcement {year} site:fktk.lv",
        "LB Bank Lithuania payment institutions AML {year} site:lb.lt",
    ],
    "Caribbean": [
        "CIMA Cayman Islands regulatory updates AML digital assets {year} site:cima.ky",
        "BMA Bermuda financial regulation digital assets insurance {year} site:bma.bm",
        "BVIFSC British Virgin Islands regulatory AML updates {year} site:bvifsc.vg",
        "CFATF Caribbean AML CFT mutual evaluation {year} site:cfatf-gafic.org",
        "Caribbean offshore financial centres regulation compliance {year}",
    ],
    "Oceania": [
        "ASIC Australia financial services regulation enforcement {year} site:asic.gov.au",
        "APRA CPS 230 234 operational information security requirements {year} site:apra.gov.au",
        "AUSTRAC AML CTF Act 2024 amendments enforcement {year} site:austrac.gov.au",
        "RBNZ New Zealand banking prudential requirements {year} site:rbnz.govt.nz",
        "FMA New Zealand AML financial markets regulation {year} site:fma.govt.nz",
    ],
    "Central America": [
        "SUGEF Costa Rica financial regulation AML supervision {year} site:sugef.fi.cr",
        "SBP Panama banking supervision AML regulation {year} site:superbancos.gob.pa",
        "El Salvador Bitcoin Law financial regulation compliance {year}",
        "GAFILAT Central America AML CFT mutual evaluation {year} site:gafilat.org",
        "Central America financial regulation FATF compliance {year}",
    ],
    "North Africa": [
        "CBE Egypt central bank regulation AML cyber {year} site:cbe.org.eg",
        "BAM Morocco bank financial regulation AML {year} site:bkam.ma",
        "AMMC Morocco capital markets regulation {year} site:ammc.ma",
        "BCT Tunisia central bank regulation AML compliance {year} site:bct.gov.tn",
        "MENAFATF North Africa AML CFT evaluation {year} site:menafatf.org",
    ],
    "West Africa": [
        "CBN Nigeria central bank AML regulation cyber {year} site:cbn.gov.ng",
        "SEC Nigeria digital assets regulation enforcement {year} site:sec.gov.ng",
        "Bank of Ghana financial supervision AML {year} site:bog.gov.gh",
        "BCEAO WAEMU West Africa monetary regulation {year} site:bceao.int",
        "GIABA West Africa AML CFT mutual evaluation {year} site:giaba.org",
    ],
    "East Africa": [
        "CBK Kenya central bank regulation AML cyber {year} site:centralbank.go.ke",
        "BNR Rwanda national bank regulation AML fintech {year} site:bnr.rw",
        "ESAAMLG East Africa AML CFT mutual evaluation {year} site:esaamlg.org",
        "East Africa financial regulation compliance updates {year}",
    ],
    "Southern Africa": [
        "SARB South Africa Prudential Authority banking {year} site:resbank.co.za",
        "FSCA South Africa conduct regulation COFI {year} site:fsca.co.za",
        "South Africa FATF grey list status remediation {year} site:fatf-gafi.org",
        "ESAAMLG Southern Africa AML CFT evaluation {year} site:esaamlg.org",
        "NAMFISA Namibia financial supervision AML {year} site:namfisa.com.na",
    ],
    "Central Africa": [
        "BEAC CEMAC Central Africa banking regulation {year} site:beac.int",
        "COBAC Central African Banking Commission supervision {year}",
        "BCC DRC Congo financial regulation AML {year} site:bcc.cd",
        "GABAC Central Africa AML CFT evaluation {year} site:gabac.org",
    ],
    "Central Asia": [
        "NBK Kazakhstan National Bank regulation AML {year} site:nationalbank.kz",
        "AFSA AIFC Astana financial centre regulation {year} site:afsa.kz",
        "CBU Uzbekistan central bank regulation fintech {year} site:cbu.uz",
        "EAG Eurasian Group AML CFT evaluation Central Asia {year} site:eurasiangroup.org",
    ],
    "Caucasus": [
        "NBG Georgia national bank regulation AML virtual assets {year} site:nbg.gov.ge",
        "CBA Armenia central bank regulation AML {year} site:cba.am",
        "CBAR Azerbaijan central bank regulation AML {year} site:cbar.az",
        "MONEYVAL Caucasus AML CFT mutual evaluation {year} site:coe.int",
    ],
    "Indian Ocean": [
        "BOM Mauritius Bank regulation AML {year} site:bom.mu",
        "FSC Mauritius VAITOS virtual assets financial services {year} site:fscmauritius.org",
        "Mauritius FATF AML compliance post-greylist {year} site:fatf-gafi.org",
        "Seychelles FSA digital assets regulation AML {year} site:fsaseychelles.sc",
        "ESAAMLG Indian Ocean AML CFT evaluation {year} site:esaamlg.org",
    ],
    "Pacific Islands": [
        "RBF Fiji financial regulation AML compliance {year} site:rbf.gov.fj",
        "BPNG Papua New Guinea banking regulation AML {year} site:bankpng.gov.pg",
        "VFSC Vanuatu financial services regulation AML {year} site:vfsc.vu",
        "APG Asia Pacific Group AML CFT mutual evaluation Pacific Islands {year} site:apgml.org",
    ],
}

# ── FATF, OFSI, global blacklist topics (cross-cutting) ───────────────────────
GLOBAL_INTELLIGENCE_TOPICS = [
    "FATF high risk jurisdictions blacklist {year} site:fatf-gafi.org",
    "FATF grey list updated countries {year} site:fatf-gafi.org",
    "OFSI UK financial sanctions list updates {year} site:gov.uk",
    "OFAC SDN list new designations {year} site:treasury.gov",
    "Basel AML index country risk scores {year}",
]

# Pre-built scan topics per report type
REPORT_SCAN_TOPICS = {
    "cass_health_check": [
        "FCA CASS 6 custody asset rule updates {year}",
        "FCA CASS 7 client money reconciliation changes {year}",
        "FCA enforcement actions CASS breaches {year}",
        "FCA CASS handbook amendments {year}",
    ],
    "cass_resolution_pack": [
        "FCA CASS 10 resolution pack requirements updates {year}",
        "FCA client asset return resolution planning {year}",
    ],
    "client_money_segregation": [
        "FCA CASS 7 client money segregation enforcement {year}",
        "FCA client money rules changes {year}",
    ],
    "cass_breach_log": [
        "FCA CASS breach notification SUP 15.3 updates {year}",
        "FCA enforcement CASS breach fines penalties {year}",
    ],
    "cass_oversight": [
        "FCA COOF CASS operational oversight function updates {year}",
        "FCA CASS 1A oversight requirements {year}",
    ],
    "threat_intelligence_banking": [
        "banking sector fraud threats UK {year}",
        "FCA financial crime enforcement banking {year}",
        "UK banking insider threat incidents {year}",
        "sanctions evasion financial services UK {year}",
    ],
    "cyber_threat_assessment": [
        "FCA CBEST cyber resilience requirements {year}",
        "FCA PS21/3 operational resilience banking {year}",
        "UK banking cyber attacks incidents {year}",
        "FCA cyber security enforcement actions {year}",
    ],
    "fca_incident_response": [
        "FCA 72 hour breach notification requirements {year}",
        "FCA operational incident reporting banking {year}",
        "FCA SUP 15 notification rules updates {year}",
    ],
    "due_diligence": [
        "FCA fit and proper assessment requirements {year}",
        "FCA third party supplier due diligence CASS {year}",
        "FCA SM&CR senior manager certification updates {year}",
    ],
    "country_risk": [
        "OFSI UK financial sanctions updates {year}",
        "OFAC sanctions list changes {year}",
        "UK cross-border client asset risk {year}",
    ],
    "executive_protection": [
        "FCA SM&CR senior manager enforcement actions {year}",
        "UK banking executive security threats {year}",
        "FCA accountability regime updates {year}",
    ],
    "physical_security_audit": [
        "FCA operational resilience physical security banking {year}",
        "FCA PS6/21 operational resilience requirements {year}",
        "UK bank branch office security incidents {year}",
    ],
    # ── GRC Panel reports — global standards queries (regional topics auto-appended)
    "gc_policy_governance": [
        "financial institution policy governance regulatory standards requirements {year}",
        "COSO ERM policy management ISO 37301 compliance management financial services {year}",
    ],
    "gc_risk_operations": [
        "enterprise risk operations regulatory requirements financial services KRI KPI {year}",
        "COSO ERM risk register treatment plan regulatory standards {year}",
    ],
    "gc_incident_oversight": [
        "financial institution incident management regulatory reporting requirements {year}",
        "operational incident oversight root cause analysis regulatory standards {year}",
    ],
    "gc_risk_intelligence": [
        "financial services risk intelligence regulatory horizon scanning requirements {year}",
        "emerging risk identification regulatory intelligence feeds standards {year}",
    ],
    "gc_control_monitoring": [
        "internal control monitoring effectiveness testing regulatory requirements {year}",
        "COSO IC-IF control monitoring standards financial services {year}",
    ],
    "gc_control_automation": [
        "control automation GRC technology financial services regulatory requirements {year}",
        "automated controls DORA operational resilience requirements {year}",
    ],
    "idr_access_governance": [
        "identity access management governance regulatory requirements financial services {year}",
        "access reviews recertification SoD separation of duties regulatory standards {year}",
    ],
    "idr_privileged_oversight": [
        "privileged access management PAM regulatory requirements financial services {year}",
        "privileged account oversight CIS NIST AC-6 MFA requirements {year}",
    ],
    "idr_third_party_risk": [
        "third party risk management TPRM regulatory requirements outsourcing {year}",
        "critical third party oversight vendor assessment regulatory standards {year}",
    ],
    "idr_operational_risk": [
        "operational risk management regulatory requirements BCP DR financial services {year}",
        "Basel III operational risk capital RTO RPO requirements {year}",
    ],
    "idr_data_governance": [
        "data governance regulatory requirements GDPR data classification financial services {year}",
        "data protection privacy regulation DPO appointment requirements {year}",
    ],
    "idr_regulatory_risk": [
        "regulatory risk management compliance obligations tracking financial services {year}",
        "regulatory change management enforcement actions compliance gaps {year}",
    ],
    "grc_enterprise_risk": [
        "enterprise risk management ERM regulatory requirements COSO ISO 31000 {year}",
        "strategic risk appetite board risk committee regulatory standards {year}",
    ],
    "grc_compliance_mgmt": [
        "compliance management programme regulatory requirements financial services {year}",
        "ISO 37301 compliance management system implementation obligations {year}",
    ],
    "grc_policy_management": [
        "policy management programme governance regulatory requirements {year}",
        "policy library document control regulatory standards financial services {year}",
    ],
    "grc_third_party_oversight": [
        "third party oversight supply chain governance regulatory requirements {year}",
        "outsourcing register exit plans concentration risk regulatory standards {year}",
    ],
    "grc_awareness_training": [
        "security awareness training regulatory requirements financial services {year}",
        "mandatory training compliance phishing simulation FCA SYSC requirements {year}",
    ],
    "grc_executive_reporting": [
        "executive reporting board GRC regulatory requirements financial services {year}",
        "management information board pack regulatory governance standards {year}",
    ],
}


_perplexity_working_endpoint: str | None = None  # cached after first successful call


def _call_perplexity_agent(
    system_prompt: str,
    user_message: str,
    model: str = PERPLEXITY_MODEL,
    max_tokens: int = 600,
) -> dict:
    """
    Call Perplexity with automatic endpoint detection and fallback.
    Tries _PERPLEXITY_ENDPOINTS in order, caches the working endpoint in memory
    so subsequent calls skip the probe entirely.
    - /v1/responses  → Agent API format  (preferred, Dec 2026+)
    - /chat/completions → OpenAI-compat  (fallback if Agent API unavailable)
    """
    global _perplexity_working_endpoint
    import httpx

    api_key = os.getenv("PERPLEXITY_API_KEY", "")
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_message})

    endpoints_to_try = (
        [_perplexity_working_endpoint] if _perplexity_working_endpoint
        else _PERPLEXITY_ENDPOINTS
    )
    last_exc: Exception | None = None

    for endpoint in endpoints_to_try:
        is_agent_api = "/v1/responses" in endpoint
        body = (
            {"model": model, "input": messages, "max_output_tokens": max_tokens}
            if is_agent_api
            else {"model": model, "messages": messages, "max_tokens": max_tokens}
        )
        try:
            with httpx.Client(timeout=90.0) as client:
                resp = client.post(
                    endpoint,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                    },
                    json=body,
                )
                # 4xx that signal deprecation/endpoint-not-found → try next
                if resp.status_code in (403, 404, 410):
                    last_exc = Exception(f"HTTP {resp.status_code} on {endpoint}: {resp.text[:200]}")
                    continue
                resp.raise_for_status()
                data = resp.json()
                _perplexity_working_endpoint = endpoint  # remember for next call

            # Parse response — both formats
            content = ""
            citations: list[str] = []
            if is_agent_api:
                for item in data.get("output", []):
                    if item.get("type") == "message":
                        for c in item.get("content", []):
                            if c.get("type") in ("output_text", "text"):
                                content += c.get("text", "")
                            for ann in c.get("annotations", []):
                                url = ann.get("url", "")
                                if isinstance(url, str) and url.startswith("http"):
                                    citations.append(url)
                    elif item.get("type") == "web_search_call":
                        for r in item.get("results", []):
                            url = r.get("url", "") if isinstance(r, dict) else ""
                            if url.startswith("http"):
                                citations.append(url)
            else:
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            # Top-level citations field present in both API versions
            if not citations:
                citations = [c for c in data.get("citations", []) if isinstance(c, str) and c.startswith("http")]

            return {
                "content": content,
                "citations": list(dict.fromkeys(citations)),
                "model": model,
                "provider": "Perplexity",
            }
        except Exception as exc:
            last_exc = exc
            continue

    raise last_exc or RuntimeError("All Perplexity endpoints failed")


# ── Backward-compatible OpenAI-style client wrapper ───────────────────────────
# gateway.py imports get_client() and calls client.chat.completions.create(...)
# This wrapper routes those calls to the new Agent API without changing gateway.py.

class _PerplexityMessage:
    def __init__(self, content: str):
        self.content = content


class _PerplexityChoice:
    def __init__(self, content: str):
        self.message = _PerplexityMessage(content)


class _PerplexityCompletionResponse:
    def __init__(self, content: str, citations: list):
        self.choices = [_PerplexityChoice(content)]
        self.citations = citations


class _PerplexityAgentCompletions:
    def create(self, model: str, messages: list, max_tokens: int = 600, **_kwargs):
        system = next((m["content"] for m in messages if m.get("role") == "system"), "")
        user_msgs = [m for m in messages if m.get("role") != "system"]
        user_text = user_msgs[-1]["content"] if user_msgs else ""
        result = _call_perplexity_agent(system, user_text, model=PERPLEXITY_MODEL, max_tokens=max_tokens)
        return _PerplexityCompletionResponse(result["content"], result["citations"])


class _PerplexityAgentChat:
    def __init__(self):
        self.completions = _PerplexityAgentCompletions()


class _PerplexityAgentClient:
    """
    Drop-in replacement for the OpenAI client targeting Perplexity.
    Routes client.chat.completions.create() calls to the Agent API (/responses).
    gateway.py uses this without any code changes required.
    """
    def __init__(self):
        self.chat = _PerplexityAgentChat()


def get_client() -> "_PerplexityAgentClient":
    """Return an Agent-API-backed client compatible with OpenAI's chat.completions interface."""
    api_key = os.getenv("PERPLEXITY_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "PERPLEXITY_API_KEY not set in .env\n"
            "Get your key at: https://www.perplexity.ai/settings/api"
        )
    return _PerplexityAgentClient()


def _build_system_prompt(region: str = None, country: str = None) -> str:
    """Build a region-aware system prompt for the intelligence scan."""
    base = (
        "You are a global financial regulatory intelligence analyst specialising in "
        "client asset protection, AML/CFT, and banking security. "
        "Always cite official government or regulatory body sources with URLs. "
        "Format: 2-4 bullet points of key findings, then list sources. "
        "Focus on the most recent and material developments. "
        "Prioritise information from official regulatory handbook and government websites."
    )
    if region and region not in ("Other", "UK"):
        base += (
            f" This scan is specifically for the {region} region"
            + (f" — {country}" if country else "")
            + ". Focus on the regulatory framework applicable in that jurisdiction "
            "rather than UK FCA/CASS rules unless the query specifically mentions them."
        )
    else:
        base += (
            " Focus on FCA regulations, CASS rules, and UK financial services. "
            "Reference the FCA Handbook at handbook.fca.org.uk where applicable."
        )
    return base


def _query_corpus_for_topic(topic_raw: str, region: str = None) -> dict | None:
    """
    Query the intel corpus DB for data relevant to a topic string.
    Returns a formatted scan result dict, or None if the corpus has no data.

    Priority:
      1. fca_policy  — FCA Consultation Papers, Policy Statements, Thematic Reviews
      2. fca_enforcement — FCA enforcement notices (CASS-flagged or by topic)
      3. regulatory_actions — regional enforcement from 23-body scraper
      4. fca_handbook (if table exists) — actual CASS/FCA rule text
    """
    try:
        import sqlite3
        import sys
        from pathlib import Path as _Path
        sys.path.insert(0, str(_Path(__file__).parent))
        from intel_corpus_db import get_intel_db
        db = get_intel_db()

        t = topic_raw.lower()
        rows: list[dict] = []
        citations: list[str] = []
        source_label = "GovRisk Intel Corpus"

        with db._conn() as cx:
            # ── 1. FCA Policy (CPs, PSs, DPs, TRs) ──────────────────────────
            is_cass = any(k in t for k in ["cass", "custody", "client money", "segregation", "client asset"])
            is_enforcement = any(k in t for k in ["enforcement", "breach", "fine", "penalty", "action"])
            is_handbook = any(k in t for k in ["handbook", "rule", "update", "amend", "change", "schedule"])

            if is_cass or is_handbook:
                r = cx.execute("""
                    SELECT title, ref, type, issued_date, description, url
                    FROM fca_policy
                    WHERE (
                        LOWER(title) LIKE '%cass%' OR LOWER(description) LIKE '%cass%'
                        OR LOWER(title) LIKE '%client asset%' OR LOWER(title) LIKE '%client money%'
                        OR LOWER(title) LIKE '%custody%' OR LOWER(topics) LIKE '%cass%'
                    )
                    ORDER BY issued_date DESC
                    LIMIT 6
                """).fetchall()
                for row in r:
                    rows.append(dict(row))
                    if row["url"]:
                        citations.append(row["url"])
                source_label = "FCA Policy Publications (fca.org.uk)"

            # ── 2. FCA Enforcement (CASS-related) ───────────────────────────
            if is_enforcement or is_cass:
                try:
                    enf = cx.execute("""
                        SELECT entity, notice_type, issued_date, summary, url, rules_breached, amount
                        FROM fca_enforcement
                        WHERE cass_related = 1 OR LOWER(summary) LIKE '%cass%'
                        ORDER BY issued_date DESC
                        LIMIT 4
                    """).fetchall()
                    for row in enf:
                        rows.append(dict(row))
                        if row["url"]:
                            citations.append(row["url"])
                except Exception:
                    pass  # table may not exist yet

            # ── 3. FCA Handbook rule text (if populated) ─────────────────────
            try:
                hb = cx.execute("""
                    SELECT title, chapter, section, rule_text, url, issued_date
                    FROM fca_handbook
                    WHERE (
                        LOWER(title) LIKE '%cass%'
                        OR LOWER(chapter) LIKE '%cass%'
                        OR LOWER(rule_text) LIKE '%cass%'
                    )
                    ORDER BY issued_date DESC
                    LIMIT 4
                """).fetchall()
                for row in hb:
                    rows.append(dict(row))
                    if row["url"]:
                        citations.append(row["url"])
                if hb:
                    source_label = "FCA Handbook (handbook.fca.org.uk)"
            except Exception:
                pass  # table not yet populated

            # ── 4. Regional enforcement actions ─────────────────────────────
            if region and region not in ("uk", "UK", ""):
                reg_key = region.lower().replace(" ", "-")
                ra = cx.execute("""
                    SELECT regulator, action_type, entity, issued_date, summary, url, currency, amount
                    FROM regulatory_actions
                    WHERE LOWER(region) = ?
                    ORDER BY issued_date DESC
                    LIMIT 6
                """, (reg_key,)).fetchall()
                for row in ra:
                    rows.append(dict(row))
                    if row["url"]:
                        citations.append(row["url"])
                if ra:
                    source_label = f"Regional Regulatory Corpus ({region})"
            elif not rows:
                # Generic regulatory_actions search
                ra = cx.execute("""
                    SELECT regulator, action_type, entity, issued_date, summary, url
                    FROM regulatory_actions
                    WHERE regulator = 'FCA'
                    ORDER BY issued_date DESC
                    LIMIT 4
                """).fetchall()
                for row in ra:
                    rows.append(dict(row))
                    if row["url"]:
                        citations.append(row["url"])

        if not rows:
            return None  # corpus empty — caller will fall through to AI

        # Format corpus rows into a readable summary
        lines = []
        for r in rows[:6]:
            if "title" in r and "ref" in r:
                # FCA Policy
                ref = r.get("ref") or ""
                title = r.get("title", "")
                dt = r.get("issued_date", "")
                desc = (r.get("description") or "")[:200]
                lines.append(f"• [{ref}] {title} ({dt}): {desc}")
            elif "chapter" in r:
                # FCA Handbook
                lines.append(f"• {r.get('title','')} {r.get('chapter','')} {r.get('section','')}: {str(r.get('rule_text',''))[:200]}")
            elif "notice_type" in r:
                # FCA Enforcement
                amt = f" — £{r.get('amount',0):,.0f}" if r.get("amount") else ""
                lines.append(f"• FCA {r.get('notice_type','').replace('_',' ').title()}: {r.get('entity','')} ({r.get('issued_date','')}){amt}. {str(r.get('summary',''))[:180]}")
            else:
                # Regional enforcement
                amt = f" — {r.get('currency','')}{r.get('amount',0):,.0f}" if r.get("amount") else ""
                lines.append(f"• {r.get('regulator','')}: {r.get('entity','')} ({r.get('issued_date','')}){amt}. {str(r.get('summary',''))[:180]}")

        fetch_dates = [r.get("fetched_at", "") for r in rows if r.get("fetched_at")]
        last_fetch = max(fetch_dates)[:10] if fetch_dates else "unknown"

        summary = (
            f"Source: {source_label} (corpus last updated: {last_fetch}). "
            f"{len(rows)} relevant records found:\n\n" + "\n".join(lines)
        )

        return {
            "topic": topic_raw,
            "summary": summary,
            "citations": list(dict.fromkeys(c for c in citations if c)),
            "model": "corpus",
            "provider": "GovRisk Intel Corpus",
            "scanned_date": date.today().isoformat(),
        }

    except Exception as e:
        return None  # corpus unavailable — fall through


def scan_regulatory_topic(topic: str, context: str = "", region: str = None, country: str = None) -> dict:
    """
    Query the best available provider for a single regulatory topic.
    Priority: Perplexity (live web) → Corpus DB → AI fallback.
    Returns dict with summary and citations.
    """
    year = date.today().year
    user_prompt = topic.format(year=year)
    if context:
        user_prompt += f"\n\nContext: {context}"

    system_prompt = _build_system_prompt(region, country)

    # ── 1. Perplexity (live web search — most up-to-date) ────────────────────
    if os.getenv("PERPLEXITY_API_KEY"):
        try:
            result = _call_perplexity_agent(system_prompt, user_prompt, max_tokens=600)
            return {
                "topic": user_prompt,
                "summary": result["content"],
                "citations": result["citations"],
                "model": result["model"],
                "provider": result["provider"],
                "scanned_date": date.today().isoformat(),
            }
        except Exception as e:
            print(f"Perplexity Agent API failed ({e}), falling back to corpus...")

    # ── 2. Corpus DB (scraped FCA/regional data — no LLM cutoff) ─────────────
    corpus_result = _query_corpus_for_topic(user_prompt, region=region)
    if corpus_result:
        return corpus_result

    # ── 3. AI fallback (last resort — may have training cutoff) ──────────────
    # Only reached if BOTH Perplexity is unavailable AND corpus is empty.
    # To populate corpus: run RUN_ENFORCEMENT_SCRAPERS.bat on your Desktop.
    try:
        from ai_connector import scan_topic_with_fallback
        result = scan_topic_with_fallback(topic)
        return result
    except Exception as e:
        return {
            "topic": user_prompt,
            "summary": (
                "Live intelligence unavailable. To enable live data: "
                "(1) Set PERPLEXITY_API_KEY in .env for live web search, OR "
                "(2) Run RUN_ENFORCEMENT_SCRAPERS.bat to populate the local corpus with "
                "FCA enforcement notices, FCA policy publications, and 23-region regulatory data. "
                f"({e})"
            ),
            "citations": [],
            "model": None,
            "provider": None,
            "scanned_date": date.today().isoformat(),
        }


# Slug → REGIONAL_SCAN_TOPICS key mapping (portal sends slugs; dict uses human labels)
_REGION_SLUG_MAP: dict[str, str] = {
    "uk":              "UK",
    "north-america":   "N. America",
    "latin-america":   "Latin America",
    "asia-pacific":    "Asia Pacific",
    "europe":          "Europe",
    "africa":          "Africa",
    "middle-east":     "Middle East",
    "south-asia":      "South Asia",
    "southeast-asia":  "Southeast Asia",
    "eastern-europe":  "Eastern Europe",
    "nordic-baltic":   "Nordic Baltic",
    "caribbean":       "Caribbean",
    "oceania":         "Oceania",
    "central-america": "Central America",
    "north-africa":    "North Africa",
    "west-africa":     "West Africa",
    "east-africa":     "East Africa",
    "southern-africa": "Southern Africa",
    "central-africa":  "Central Africa",
    "central-asia":    "Central Asia",
    "caucasus":        "Caucasus",
    "indian-ocean":    "Indian Ocean",
    "pacific-islands": "Pacific Islands",
}


def _normalise_region(region: str) -> str:
    """Convert region slug to REGIONAL_SCAN_TOPICS key; pass through if already a valid key."""
    if not region:
        return region
    return _REGION_SLUG_MAP.get(region.lower().strip(), region)


def get_regional_topics(region: str = None, country: str = None) -> list[str]:
    """
    Return regional scan topics for the given region/country.
    Tries country-specific first, then region-level, then empty list.
    Accepts both slug form (e.g. 'middle-east') and label form (e.g. 'Middle East').
    """
    topics = []
    if country and country in REGIONAL_SCAN_TOPICS:
        topics.extend(REGIONAL_SCAN_TOPICS[country])
    region_key = _normalise_region(region)
    if region_key and region_key in REGIONAL_SCAN_TOPICS:
        for t in REGIONAL_SCAN_TOPICS[region_key]:
            if t not in topics:
                topics.append(t)
    return topics


def build_regulatory_context(
    report_type: str,
    extra_topics: list[str] = None,
    region: str = None,
    country: str = None,
    max_workers: int = 4,
) -> dict:
    """
    Run all pre-built scan topics for a report type in parallel, augmented with
    regional and country-specific live-web topics when region/country are provided.

    Returns a dict of {topic: result} and saves to .tmp/<report_type>_intel.json.
    max_workers controls parallelism — 4 is safe for Perplexity's rate limits.
    """
    topics = list(REPORT_SCAN_TOPICS.get(report_type, []))

    # Inject regional topics — queries target official regulatory websites
    regional_topics = get_regional_topics(region, country)
    for t in regional_topics:
        if t not in topics:
            topics.append(t)

    # Country risk reports get FATF/sanctions global scan
    if report_type == "country_risk":
        for t in GLOBAL_INTELLIGENCE_TOPICS:
            if t not in topics:
                topics.append(t)

    if extra_topics:
        topics = topics + extra_topics

    if not topics:
        print(f"No scan topics for report type: {report_type}")
        return {}

    region_label = f" [{country or region}]" if (country or region) else ""
    print(f"Scanning {len(topics)} regulatory topics via Perplexity (parallel ×{max_workers}){region_label}...")

    def _scan_one(topic: str) -> tuple[str, dict]:
        year = date.today().year
        label = topic.format(year=year)
        try:
            return label, scan_regulatory_topic(topic, region=region, country=country)
        except Exception as e:
            print(f"    WARNING: scan failed for [{label}] — {e}")
            return label, {"topic": label, "summary": f"Scan failed: {e}", "citations": []}

    results: dict = {}
    completed = 0
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(_scan_one, t): t for t in topics}
        for future in as_completed(futures):
            completed += 1
            label, result = future.result()
            results[label] = result
            print(f"  [{completed}/{len(topics)}] {label} — {result.get('provider', 'fallback')}")

    output_path = TMP_DIR / f"{report_type}_intel.json"
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Intelligence saved to: {output_path}")

    return results


def format_intel_for_report(intel: dict) -> str:
    """
    Convert Perplexity scan results into a formatted string for inclusion in a report.
    """
    if not intel:
        return "No regulatory intelligence data available."

    lines = [f"Regulatory Intelligence — Scanned {date.today().strftime('%d %B %Y')}\n"]
    for topic, result in intel.items():
        lines.append(f"\n### {topic}")
        lines.append(result.get("summary", "No summary available."))
        citations = result.get("citations", [])
        if citations:
            lines.append("\nSources:")
            for c in citations:
                lines.append(f"  - {c}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Perplexity Regulatory Web Scanner")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--topic", help="Single topic to scan")
    group.add_argument("--report", help=f"Report type to scan all topics for. Options: {list(REPORT_SCAN_TOPICS.keys())}")
    args = parser.parse_args()

    if args.topic:
        print(f"Scanning: {args.topic}")
        result = scan_regulatory_topic(args.topic)
        print(f"\n{result['summary']}")
        if result["citations"]:
            print("\nSources:")
            for c in result["citations"]:
                print(f"  - {c}")
    else:
        intel = build_regulatory_context(args.report)
        print(f"\nIntelligence report:\n{format_intel_for_report(intel)}")


if __name__ == "__main__":
    main()
