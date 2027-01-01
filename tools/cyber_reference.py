"""
Cyber Intelligence Reference Database
Threat intelligence from national cyber bodies across all GovRisk regions.
Updated: November 2026
Covers: NCSC · FCA/CBEST · ICO · CISA · FBI · CCCS · CERT.br · CSA ·
        JPCERT/CC · ACSC · ENISA · CERT-EU · BSI · ngCERT · CSIRT-SA
"""

SOURCED_DATE = "2026-12-11"

# =============================================================================
# CYBER BODY METADATA — per region slug
# =============================================================================
CYBER_BODIES = {
    "uk": [
        # ── Finance & Market Regulators ───────────────────────────────────────
        {"name": "Bank of England",  "full": "Bank of England — monetary/financial stability, payment systems, FMI oversight",       "url": "https://www.bankofengland.co.uk/"},
        {"name": "PRA",              "full": "Prudential Regulation Authority (BoE) — safety & soundness of banks, insurers, major investment firms", "url": "https://www.bankofengland.co.uk/prudential-regulation"},
        {"name": "FCA",              "full": "Financial Conduct Authority — conduct, consumer protection, market integrity, cryptoasset supervision", "url": "https://www.fca.org.uk/"},
        {"name": "PSR",              "full": "Payment Systems Regulator — competition & innovation in UK payment systems",           "url": "https://www.psr.org.uk/"},
        {"name": "TPR",              "full": "The Pensions Regulator — workplace pension scheme regulation",                         "url": "https://www.thepensionsregulator.gov.uk/"},
        {"name": "FSCS",             "full": "Financial Services Compensation Scheme — statutory compensation when authorised firms fail", "url": "https://www.fscs.org.uk/"},
        {"name": "FOS",              "full": "Financial Ombudsman Service — dispute resolution between financial businesses and customers", "url": "https://www.financial-ombudsman.org.uk/"},
        # ── Crown Dependencies ───────────────────────────────────────────────
        {"name": "JFSC",    "full": "Jersey Financial Services Commission — banking, funds, insurance, investment",  "url": "https://www.jerseyfsc.org/"},
        {"name": "GFSC-GG", "full": "Guernsey Financial Services Commission — banking, insurance, investment",       "url": "https://www.gfsc.gg/"},
        {"name": "IOMFSA",  "full": "Isle of Man Financial Services Authority — banking, insurance, investment",     "url": "https://www.iomfsa.im/"},
        # ── Gibraltar ────────────────────────────────────────────────────────
        {"name": "GFSC-GI", "full": "Gibraltar Financial Services Commission — banking, insurance, securities",      "url": "https://www.gfsc.gi/"},
        # ── Compliance, Financial Crime & AML ────────────────────────────────
        {"name": "FRC",              "full": "Financial Reporting Council — statutory auditors, accountants, actuaries; UK Corporate Governance & Stewardship Code", "url": "https://www.frc.org.uk/"},
        {"name": "OPBAS",            "full": "Office for Professional Body AML Supervision (within FCA) — oversees legal & accountancy PBS AML compliance", "url": "https://www.fca.org.uk/opbas"},
        {"name": "HMRC",             "full": "HM Revenue & Customs — AML supervisor for MSBs, estate agents, art market participants, non-PBS accountants", "url": "https://www.gov.uk/government/organisations/hm-revenue-customs"},
        {"name": "OFSI",             "full": "Office of Financial Sanctions Implementation (HM Treasury) — UK financial sanctions & asset freeze enforcement", "url": "https://www.gov.uk/government/organisations/office-of-financial-sanctions-implementation"},
        {"name": "OTSI",             "full": "Office of Trade Sanctions Implementation — UK trade sanctions compliance enforcement",  "url": "https://www.gov.uk/government/organisations/office-of-trade-sanctions-implementation"},
        {"name": "Gambling Commission","full": "Gambling Commission — gambling regulation & AML supervisor for casinos",             "url": "https://www.gamblingcommission.gov.uk/"},
        {"name": "CMA",              "full": "Competition and Markets Authority — competition & consumer protection including financial & digital markets", "url": "https://www.gov.uk/government/organisations/competition-and-markets-authority"},
        # ── Law Enforcement / Economic Crime ─────────────────────────────────
        {"name": "NCA",              "full": "National Crime Agency — serious organised crime, economic crime, money laundering investigations", "url": "https://www.nationalcrimeagency.gov.uk/"},
        {"name": "SFO",              "full": "Serious Fraud Office — serious fraud, bribery, and corruption prosecutions",           "url": "https://www.sfo.gov.uk/"},
        # ── Cyber Security & Data ─────────────────────────────────────────────
        {"name": "NCSC",             "full": "National Cyber Security Centre (GCHQ) — UK national technical authority; Cyber Assessment Framework, CBEST, incident response", "url": "https://www.ncsc.gov.uk/"},
        {"name": "FCA/CBEST",        "full": "FCA Cyber Threat-Led Penetration Testing (CBEST) — TLPT framework for systemically important firms", "url": "https://www.fca.org.uk/firms/cyber-resilience"},
        {"name": "ICO",              "full": "Information Commissioner's Office — UK GDPR, Data Protection Act 2018, NIS Regulations competent authority, MSP oversight", "url": "https://ico.org.uk/"},
        {"name": "Ofcom",            "full": "Office of Communications — telecoms & broadcasting regulation, digital infrastructure/network security, data centre cyber resilience", "url": "https://www.ofcom.org.uk/"},
        {"name": "NPSA",             "full": "National Protective Security Authority (formerly CPNI) — protective security advice for critical national infrastructure", "url": "https://www.npsa.gov.uk/"},
    ],
    "north-america": [
        {"name": "CISA",      "full": "Cybersecurity and Infrastructure Security Agency",   "url": "https://www.cisa.gov/"},
        {"name": "NSA/CNMF",  "full": "NSA / Cyber National Mission Force",                 "url": "https://www.nsa.gov/cybersecurity/"},
        {"name": "FBI Cyber", "full": "FBI Cyber Division",                                 "url": "https://www.fbi.gov/investigate/cyber"},
        {"name": "SEC",       "full": "Securities and Exchange Commission",                 "url": "https://www.sec.gov/cybersecurity"},
        {"name": "CCCS",      "full": "Canadian Centre for Cyber Security",                 "url": "https://www.cyber.gc.ca/"},
        {"name": "CSE",       "full": "Communications Security Establishment",              "url": "https://www.cse-cst.gc.ca/"},
        # ── United States ────────────────────────────────────────────────────
        {"name": "SEC",    "full": "Securities and Exchange Commission — securities markets regulation",             "url": "https://www.sec.gov/"},
        {"name": "CFTC",   "full": "Commodity Futures Trading Commission — derivatives markets",                    "url": "https://www.cftc.gov/"},
        {"name": "FRB",    "full": "Federal Reserve Board — banking supervision, monetary policy",                  "url": "https://www.federalreserve.gov/"},
        {"name": "OCC",    "full": "Office of the Comptroller of the Currency — national bank charters",            "url": "https://www.occ.gov/"},
        {"name": "FDIC",   "full": "Federal Deposit Insurance Corporation — deposit insurance, bank supervision",   "url": "https://www.fdic.gov/"},
        {"name": "CFPB",   "full": "Consumer Financial Protection Bureau — consumer financial protection",          "url": "https://www.consumerfinance.gov/"},
        {"name": "FINRA",  "full": "Financial Industry Regulatory Authority — broker-dealer SRO",                   "url": "https://www.finra.org/"},
        {"name": "FinCEN", "full": "Financial Crimes Enforcement Network — AML/CFT FIU (US)",                      "url": "https://www.fincen.gov/"},
        # ── Canada ────────────────────────────────────────────────────────────
        {"name": "OSFI",   "full": "Office of the Superintendent of Financial Institutions — prudential supervision","url": "https://www.osfi-bsif.gc.ca/"},
        {"name": "CSA",    "full": "Canadian Securities Administrators — provincial/territorial securities regulators council","url": "https://www.securities-administrators.ca/"},
        {"name": "OSC",    "full": "Ontario Securities Commission — Ontario capital markets regulator",             "url": "https://www.osc.ca/"},
        {"name": "AMF-QC", "full": "Autorité des marchés financiers (Quebec) — Quebec financial regulator",         "url": "https://lautorite.qc.ca/en/"},
        {"name": "FINTRAC","full": "Financial Transactions and Reports Analysis Centre of Canada — AML/CFT FIU",    "url": "https://www.fintrac-canafe.gc.ca/"},
    ],
    "latin-america": [
        {"name": "CERT.br",   "full": "Brazil National CERT (NIC.br)",                      "url": "https://www.cert.br/"},
        {"name": "ANPD",      "full": "Autoridade Nacional de Proteção de Dados",            "url": "https://www.gov.br/anpd/"},
        {"name": "UNAM-CERT", "full": "Mexico National CERT",                               "url": "https://www.cert.unam.mx/"},
        {"name": "CGCYBER",   "full": "Mexico Cyber Defence Command",                       "url": "https://www.gob.mx/sedena"},
        {"name": "GAFILAT",   "full": "Grupo de Acción Financiera de Latinoamérica",         "url": "https://www.gafilat.org/"},
        # ── Brazil ───────────────────────────────────────────────────────────
        {"name": "BCB",     "full": "Central Bank of Brazil (Banco Central do Brasil) — banking supervision, payment systems","url": "https://www.bcb.gov.br/en"},
        {"name": "CVM",     "full": "Securities and Exchange Commission of Brazil — capital markets",               "url": "https://www.gov.br/cvm/en"},
        # ── Argentina ────────────────────────────────────────────────────────
        {"name": "BCRA",    "full": "Central Bank of Argentina — banking regulation, monetary policy",              "url": "https://www.bcra.gob.ar/"},
        {"name": "CNV-AR",  "full": "National Securities Commission (Argentina) — capital markets",                 "url": "https://www.argentina.gob.ar/cnv"},
        # ── Chile ────────────────────────────────────────────────────────────
        {"name": "CMF",     "full": "Financial Market Commission (Chile) — banking, insurance, securities",         "url": "https://www.cmfchile.cl/"},
        # ── Colombia ─────────────────────────────────────────────────────────
        {"name": "SFC",     "full": "Financial Superintendency of Colombia — banking & securities",                 "url": "https://www.superfinanciera.gov.co/"},
        # ── Peru ─────────────────────────────────────────────────────────────
        {"name": "SBS",     "full": "Superintendency of Banking, Insurance and AFP (Peru) — banking & insurance",   "url": "https://www.sbs.gob.pe/"},
        {"name": "SMV-PE",  "full": "Superintendency of the Securities Market (Peru) — capital markets",            "url": "https://www.smv.gob.pe/"},
        # ── Other South America ───────────────────────────────────────────────
        {"name": "ASFI",    "full": "Financial System Supervisory Authority (Bolivia)",                             "url": "https://www.asfi.gob.bo/"},
        {"name": "SUPERCIAS","full": "Superintendency of Companies, Securities and Insurance (Ecuador)",            "url": "https://www.supercias.gob.ec/"},
        {"name": "BCP",     "full": "Central Bank of Paraguay — banking regulation",                                "url": "https://www.bcp.gov.py/"},
        {"name": "BCU",     "full": "Central Bank of Uruguay — banking supervision, monetary policy",               "url": "https://www.bcu.gub.uy/"},
        {"name": "SUDEBAN", "full": "Superintendency of Banking Sector Institutions (Venezuela)",                   "url": "https://www.sudeban.gob.ve/"},
    ],
    "asia-pacific": [
        {"name": "CSA",        "full": "Cyber Security Agency of Singapore",                "url": "https://www.csa.gov.sg/"},
        {"name": "MAS TRM",    "full": "MAS Technology Risk Management",                    "url": "https://www.mas.gov.sg/regulation/guidelines/technology-risk-management-guidelines"},
        {"name": "JPCERT/CC",  "full": "Japan CERT Coordination Centre",                    "url": "https://www.jpcert.or.jp/english/"},
        {"name": "NISC",       "full": "Japan National Incident Readiness & Strategy",      "url": "https://www.nisc.go.jp/eng/"},
        {"name": "CERT-In",    "full": "India Computer Emergency Response Team",            "url": "https://www.cert-in.org.in/"},
        {"name": "ASD/ACSC",   "full": "Australian Signals Directorate / ACSC",             "url": "https://www.cyber.gov.au/"},
        {"name": "CNCERT",     "full": "China National Computer Network Emergency Response","url": "https://www.cert.org.cn/"},
        # ── Japan ────────────────────────────────────────────────────────────
        {"name": "JFSA",   "full": "Financial Services Agency (Japan) — banking, securities, insurance supervision","url": "https://www.fsa.go.jp/en/"},
        {"name": "BOJ",    "full": "Bank of Japan — monetary policy, financial system oversight",                  "url": "https://www.boj.or.jp/en/"},
        # ── Hong Kong SAR ─────────────────────────────────────────────────────
        {"name": "HKMA",   "full": "Hong Kong Monetary Authority — banking supervision, monetary policy",         "url": "https://www.hkma.gov.hk/eng/"},
        {"name": "SFC-HK", "full": "Securities and Futures Commission (Hong Kong) — securities & futures markets","url": "https://www.sfc.hk/en/"},
        # ── South Korea ───────────────────────────────────────────────────────
        {"name": "FSC-KR", "full": "Financial Services Commission (South Korea) — financial sector policy & oversight","url": "https://www.fsc.go.kr/eng/"},
        {"name": "FSS",    "full": "Financial Supervisory Service (South Korea) — on-site examination & supervision","url": "https://www.fss.or.kr/eng/"},
        {"name": "BOK",    "full": "Bank of Korea — monetary policy, financial stability",                        "url": "https://www.bok.or.kr/eng/"},
        # ── China (Mainland) ──────────────────────────────────────────────────
        {"name": "PBOC",   "full": "People's Bank of China — monetary policy, payment systems",                   "url": "http://www.pbc.gov.cn/en/3688110/"},
        {"name": "NFRA",   "full": "National Financial Regulatory Administration (China) — banking & insurance supervision","url": "https://www.nfra.gov.cn/en/"},
        {"name": "CSRC",   "full": "China Securities Regulatory Commission — capital markets regulation",          "url": "http://www.csrc.gov.cn/csrc_en/"},
        # ── Taiwan ────────────────────────────────────────────────────────────
        {"name": "FSC-TW", "full": "Financial Supervisory Commission (Taiwan) — integrated financial regulator",  "url": "https://www.fsc.gov.tw/en/"},
        {"name": "CBC",    "full": "Central Bank of the Republic of China (Taiwan) — monetary policy",            "url": "https://www.cbc.gov.tw/en/"},
        # ── Macau SAR ─────────────────────────────────────────────────────────
        {"name": "AMCM",   "full": "Monetary Authority of Macao — banking supervision, monetary stability",       "url": "https://www.amcm.gov.mo/en/"},
        # ── Mongolia ──────────────────────────────────────────────────────────
        {"name": "BoM-MN", "full": "Bank of Mongolia — central bank, banking supervision",                        "url": "https://www.mongolbank.mn/en/"},
        {"name": "FRC-MN", "full": "Financial Regulatory Commission (Mongolia) — securities, insurance",          "url": "https://www.frc.mn/"},
        # ── Australia & New Zealand ───────────────────────────────────────────
        {"name": "ASIC",   "full": "Australian Securities and Investments Commission — market conduct & licensing","url": "https://asic.gov.au/"},
        {"name": "APRA",   "full": "Australian Prudential Regulation Authority — banks, insurers, super funds",   "url": "https://www.apra.gov.au/"},
        {"name": "AUSTRAC","full": "Australian Transaction Reports and Analysis Centre — AML/CTF FIU",             "url": "https://www.austrac.gov.au/"},
        {"name": "RBNZ",   "full": "Reserve Bank of New Zealand — central bank, banking supervision",             "url": "https://www.rbnz.govt.nz/"},
        {"name": "FMA-NZ", "full": "Financial Markets Authority (New Zealand) — securities markets conduct",      "url": "https://www.fma.govt.nz/"},
    ],
    "africa": [
        {"name": "ngCERT",     "full": "Nigeria Computer Emergency Response Team",          "url": "https://www.ngcert.gov.ng/"},
        {"name": "CSIRT-SA",   "full": "South Africa National CSIRT",                       "url": "https://www.csirt.org.za/"},
        {"name": "KE-CIRT/CC", "full": "Kenya CERT (Communications Authority)",             "url": "https://www.ca.go.ke/consumers/kecirtcc"},
        {"name": "AFRIPOL",    "full": "African Union Cybercrime Coordination",             "url": "https://www.afripol.africaunion.org/"},
        {"name": "SSASC",      "full": "South Africa State Security Agency",                "url": "https://www.ssa.gov.za/"},
        # ── Pan-African / Regional Bodies ────────────────────────────────────
        {"name": "AACB",   "full": "Association of African Central Banks — continental central bank coordination", "url": "https://www.aacb.org/"},
        {"name": "AfDB",   "full": "African Development Bank — regional development finance frameworks",           "url": "https://www.afdb.org/"},
        {"name": "CISNA",  "full": "Committee of Insurance, Securities and Non-Banking Financial Authorities (SADC)","url": "https://www.cisna.org/"},
        {"name": "EASRA",  "full": "East African Securities Regulatory Authorities — regional securities coordination","url": "https://www.easra.org/"},
        {"name": "WASRA",  "full": "West African Securities Regulators Association — regional securities coordination","url": "https://www.wasra.org/"},
        # ── Key National Regulators ───────────────────────────────────────────
        {"name": "SARB",   "full": "South African Reserve Bank — monetary policy, banking supervision",             "url": "https://www.resbank.co.za/"},
        {"name": "FSCA",   "full": "Financial Sector Conduct Authority (SA) — market conduct, CASP regulation",    "url": "https://www.fsca.co.za/"},
        {"name": "CBN",    "full": "Central Bank of Nigeria — banking regulation, payment systems",                 "url": "https://www.cbn.gov.ng/"},
        {"name": "CBK",    "full": "Central Bank of Kenya — monetary policy, banking & payment oversight",         "url": "https://www.centralbank.go.ke/"},
        {"name": "BoG",    "full": "Bank of Ghana — banking supervision, monetary policy",                         "url": "https://www.bog.gov.gh/"},
    ],
    "europe": [
        {"name": "ENISA",      "full": "EU Agency for Cybersecurity",                       "url": "https://www.enisa.europa.eu/"},
        {"name": "CERT-EU",    "full": "EU Institutions CERT",                              "url": "https://cert.europa.eu/"},
        {"name": "BSI",        "full": "German Federal Office for Information Security",    "url": "https://www.bsi.bund.de/EN/"},
        {"name": "ANSSI",      "full": "France National Information Systems Security Agency","url": "https://www.ssi.gouv.fr/en/"},
        {"name": "NCSC-NL",    "full": "Netherlands National Cyber Security Centre",        "url": "https://english.ncsc.nl/"},
        {"name": "CCN-CERT",   "full": "Spain National Cryptologic Centre CERT",            "url": "https://www.ccn-cert.cni.es/en/"},
        {"name": "Europol EC3","full": "European Cybercrime Centre",                        "url": "https://www.europol.europa.eu/about-europol/european-cybercrime-centre-ec3"},
        # ── Supranational (EU-Wide) ───────────────────────────────────────────
        {"name": "ECB/SSM", "full": "European Central Bank / Single Supervisory Mechanism — prudential supervision of eurozone banks","url": "https://www.bankingsupervision.europa.eu/"},
        {"name": "EBA",     "full": "European Banking Authority — single rulebook, capital & liquidity standards",  "url": "https://www.eba.europa.eu/"},
        {"name": "ESMA",    "full": "European Securities and Markets Authority — securities markets regulation",    "url": "https://www.esma.europa.eu/"},
        {"name": "EIOPA",   "full": "European Insurance and Occupational Pensions Authority",                       "url": "https://www.eiopa.europa.eu/"},
        # ── Austria ──────────────────────────────────────────────────────────
        {"name": "FMA-AT",  "full": "Financial Market Authority (Austria) — banking, insurance, securities",       "url": "https://www.fma.gv.at/en/"},
        # ── Belgium ──────────────────────────────────────────────────────────
        {"name": "FSMA",    "full": "Financial Services and Markets Authority (Belgium) — market conduct & investor protection","url": "https://www.fsma.be/en"},
        {"name": "NBB",     "full": "National Bank of Belgium — prudential supervision of banks & insurers",       "url": "https://www.nbb.be/en"},
        # ── Bulgaria ─────────────────────────────────────────────────────────
        {"name": "BNB",     "full": "Bulgarian National Bank — banking supervision, monetary policy",              "url": "https://www.bnb.bg/"},
        {"name": "FSC-BG",  "full": "Financial Supervision Commission (Bulgaria) — insurance, pensions, securities","url": "https://www.fsc.bg/en/"},
        # ── Croatia ──────────────────────────────────────────────────────────
        {"name": "HNB",     "full": "Croatian National Bank — banking supervision, monetary policy",               "url": "https://www.hnb.hr/en"},
        {"name": "HANFA",   "full": "Croatian Financial Services Supervisory Agency — insurance, securities, pensions","url": "https://www.hanfa.hr/en/"},
        # ── Cyprus ───────────────────────────────────────────────────────────
        {"name": "CBC",     "full": "Central Bank of Cyprus — banking supervision",                                "url": "https://www.centralbank.cy/en/"},
        {"name": "CySEC",   "full": "Cyprus Securities and Exchange Commission — securities, investment firms",    "url": "https://www.cysec.gov.cy/en-GB/"},
        # ── France ───────────────────────────────────────────────────────────
        {"name": "AMF",     "full": "Autorité des Marchés Financiers (France) — securities markets",               "url": "https://www.amf-france.org/en"},
        {"name": "ACPR",    "full": "Autorité de Contrôle Prudentiel et de Résolution (France) — banking & insurance prudential","url": "https://acpr.banque-france.fr/en"},
        # ── Germany ──────────────────────────────────────────────────────────
        {"name": "BaFin",   "full": "Federal Financial Supervisory Authority (Germany) — banking, insurance, securities","url": "https://www.bafin.de/EN/"},
        {"name": "Bundesbank","full": "Deutsche Bundesbank — banking supervision (joint with BaFin), monetary policy","url": "https://www.bundesbank.de/en/"},
        # ── Greece ───────────────────────────────────────────────────────────
        {"name": "BoG-GR",  "full": "Bank of Greece — banking supervision",                                       "url": "https://www.bankofgreece.gr/en/"},
        {"name": "HCMC",    "full": "Hellenic Capital Market Commission — securities markets regulation",          "url": "https://www.hcmc.gr/en_US/web/portal/home"},
        # ── Hungary ──────────────────────────────────────────────────────────
        {"name": "MNB",     "full": "Central Bank of Hungary (Magyar Nemzeti Bank) — integrated financial supervisor","url": "https://www.mnb.hu/en"},
        # ── Ireland ──────────────────────────────────────────────────────────
        {"name": "CBI",     "full": "Central Bank of Ireland — integrated financial regulator (banking, insurance, funds)","url": "https://www.centralbank.ie/"},
        # ── Italy ────────────────────────────────────────────────────────────
        {"name": "Bank of Italy","full": "Banca d'Italia — banking supervision, monetary policy",                  "url": "https://www.bancaditalia.it/en/"},
        {"name": "CONSOB",  "full": "Commissione Nazionale per le Società e la Borsa (Italy) — securities markets","url": "https://www.consob.it/web/consob-and-its-activities/consob"},
        # ── Liechtenstein ────────────────────────────────────────────────────
        {"name": "FMA-LI",  "full": "Financial Market Authority Liechtenstein — banking, insurance, securities",   "url": "https://www.fma-li.li/en/"},
        # ── Luxembourg ───────────────────────────────────────────────────────
        {"name": "CSSF",    "full": "Commission de Surveillance du Secteur Financier (Luxembourg) — banking, funds, securities","url": "https://www.cssf.lu/en/"},
        # ── Malta ────────────────────────────────────────────────────────────
        {"name": "MFSA",    "full": "Malta Financial Services Authority — integrated financial supervisor",        "url": "https://www.mfsa.mt/"},
        # ── Monaco ───────────────────────────────────────────────────────────
        {"name": "CCAF",    "full": "Commission de Contrôle des Activités Financières (Monaco) — financial activities supervision","url": "https://www.ccaf.mc/"},
        # ── Netherlands ──────────────────────────────────────────────────────
        {"name": "AFM",     "full": "Authority for the Financial Markets (Netherlands) — market conduct",          "url": "https://www.afm.nl/en"},
        {"name": "DNB",     "full": "De Nederlandsche Bank — prudential supervision of banks & insurers",         "url": "https://www.dnb.nl/en/"},
        # ── Portugal ─────────────────────────────────────────────────────────
        {"name": "BdP",     "full": "Banco de Portugal — banking supervision, monetary policy",                   "url": "https://www.bportugal.pt/en"},
        {"name": "CMVM",    "full": "Comissão do Mercado de Valores Mobiliários (Portugal) — securities markets", "url": "https://www.cmvm.pt/en/"},
        # ── Slovakia ─────────────────────────────────────────────────────────
        {"name": "NBS",     "full": "National Bank of Slovakia — integrated financial supervisor",                 "url": "https://nbs.sk/en/"},
        # ── Slovenia ─────────────────────────────────────────────────────────
        {"name": "BS",      "full": "Bank of Slovenia (Banka Slovenije) — banking supervision",                   "url": "https://www.bsi.si/en/"},
        {"name": "ATVP",    "full": "Securities Market Agency (Slovenia) — securities markets regulation",        "url": "https://www.a-tvp.si/en"},
        # ── Spain ────────────────────────────────────────────────────────────
        {"name": "BdE",     "full": "Banco de España — banking supervision, monetary policy",                     "url": "https://www.bde.es/wbe/en/"},
        {"name": "CNMV",    "full": "Comisión Nacional del Mercado de Valores (Spain) — securities markets",      "url": "https://www.cnmv.es/portal/home.aspx"},
        # ── Switzerland ──────────────────────────────────────────────────────
        {"name": "FINMA",   "full": "Swiss Financial Market Supervisory Authority — banking, insurance, securities","url": "https://www.finma.ch/en/"},
    ],
}

# =============================================================================
# UK — NCSC · FCA/CBEST · CPNI · ICO · OFCOM
# =============================================================================
UK_CYBER_NEWS = [
    {
        "date": "2026-12-09",
        "regulator": "NCSC",
        "country": "United Kingdom",
        "type": "Ransomware",
        "headline": "RansomHub attack hits major UK high-street bank — online banking disrupted for 18 hours",
        "detail": (
            "RansomHub ransomware group launched a confirmed attack on a major UK high-street bank in "
            "December 2026, encrypting back-office systems and disrupting online and mobile banking "
            "services for approximately 18 hours. The attack exploited a known Citrix NetScaler "
            "vulnerability (CVE-2026-3791) via an unpatched third-party IT supplier. NCSC activated "
            "its Cyber Incident Response capability and worked directly with the bank's CISO team. "
            "The PRA and FCA were notified within the 72-hour mandatory reporting window. "
            "Customer data not believed exfiltrated but investigation ongoing. Bank confirmed "
            "ransomware demand was not paid; systems restored from offline backups."
        ),
        "tags": ["RansomHub", "Ransomware", "UK Banking", "Citrix", "NCSC", "Disruption"],
        "severity": "RED",
        "url": "https://www.ncsc.gov.uk/collection/ransomware",
    },
    {
        "date": "2026-12-05",
        "regulator": "NCSC",
        "country": "United Kingdom",
        "type": "Data Breach",
        "headline": "DWP cyber attack — 3.4 million claimant records breached in state-sponsored intrusion",
        "detail": (
            "NCSC confirmed in December 2026 that the Department for Work and Pensions (DWP) suffered "
            "a significant cyber intrusion attributed to a state-sponsored threat actor. "
            "Data exfiltrated includes Universal Credit claimant records, NI numbers, bank account "
            "details used for benefit payments, and medical assessment data for 3.4 million individuals. "
            "The attack exploited a zero-day vulnerability in DWP's legacy case management system "
            "before defences were activated. The National Crime Agency (NCA) and NCSC are jointly "
            "investigating. Affected claimants being notified; banks instructed to monitor for "
            "fraudulent account changes citing DWP payment updates. HMRC placed on heightened alert."
        ),
        "tags": ["DWP", "Data Breach", "NCSC", "NCA", "Universal Credit", "NI Numbers", "State Actor"],
        "severity": "RED",
        "url": "https://www.ncsc.gov.uk/news/dwp-cyber-incident-advisory",
    },
    {
        "date": "2026-11-14",
        "regulator": "NCSC",
        "country": "United Kingdom",
        "type": "Phishing",
        "headline": "DWP impersonation phishing campaign targets 1.2 million UK residents — NCA investigation",
        "detail": (
            "NCA and NCSC issued a joint November 2026 alert on a large-scale phishing campaign "
            "impersonating DWP and HMRC to harvest banking credentials from benefit claimants. "
            "Victims receive SMS messages claiming their Universal Credit payment has been suspended "
            "and directing them to convincing spoofed DWP/HMRC portals. Over 1.2 million phishing "
            "messages sent; approximately 47,000 credential sets harvested. Financial institutions "
            "reporting a surge in account takeover attempts using DWP-related pretexts. Banks urged "
            "to flag any account changes accompanied by DWP payment references for manual review."
        ),
        "tags": ["DWP", "Phishing", "HMRC", "NCA", "NCSC", "Universal Credit", "Account Takeover"],
        "severity": "RED",
        "url": "https://www.ncsc.gov.uk/collection/phishing",
    },
    {
        "date": "2026-12-11",
        "regulator": "NCSC",
        "country": "United Kingdom",
        "type": "DDoS Attack",
        "headline": "Russian hacktivist group KillNet-2 launches DDoS attacks on UK payment systems and stock exchange",
        "detail": (
            "Russian hacktivist collective KillNet-2 claimed responsibility for a coordinated DDoS "
            "campaign in December 2026 targeting UK financial infrastructure, including the London "
            "Stock Exchange, Faster Payments infrastructure, and three major clearing banks. "
            "Attack traffic peaked at 1.2 Tbps. LSE experienced intermittent trading platform "
            "slowdowns for 2 hours. Faster Payments experienced brief delays on retail transactions. "
            "NCSC issued a TLP:WHITE advisory confirming the attacks and urging organisations to "
            "activate DDoS mitigation playbooks. GCHQ confirmed attribution to Russian state-linked actors."
        ),
        "tags": ["KillNet", "DDoS", "LSE", "Faster Payments", "NCSC", "Russia", "Critical Infrastructure"],
        "severity": "RED",
        "url": "https://www.ncsc.gov.uk/collection/ddos",
    },
    {
        "date": "2026-11-21",
        "regulator": "NCSC",
        "country": "United Kingdom",
        "type": "Supply Chain Attack",
        "headline": "Supply chain attack on UK financial sector — IT provider Capita-linked breach exposes 47 banks",
        "detail": (
            "NCSC confirmed a supply chain attack in November 2026 targeting a major UK IT and business "
            "process outsourcing provider serving the financial sector. The compromise — discovered via "
            "anomalous data transfer alerts — resulted in unauthorised access to systems of 47 UK "
            "financial institutions. Data potentially exfiltrated includes employee credentials, internal "
            "network diagrams, and partial customer account data. Threat actor assessed as a Chinese "
            "state-sponsored APT group. All 47 affected firms were directly contacted by NCSC and "
            "required to rotate all credentials, segment affected supplier connections, and conduct "
            "emergency penetration tests."
        ),
        "tags": ["Supply Chain", "APT", "China", "NCSC", "Outsourcing", "Financial Sector"],
        "severity": "RED",
        "url": "https://www.ncsc.gov.uk/collection/supply-chain-security",
    },
    {
        "date": "2026-11-07",
        "regulator": "NCSC",
        "country": "United Kingdom",
        "type": "Data Breach",
        "headline": "LockBit affiliate breaches UK pension administrator — 890,000 member records leaked",
        "detail": (
            "A LockBit affiliate claimed a data breach in November 2026 against a UK pension fund "
            "administrator managing assets for 890,000 scheme members. Stolen data includes full names, "
            "NI numbers, dates of birth, pension values, and bank account details used for pension "
            "payments. The attacker demanded £4.2 million ransom and published a 10GB sample on the "
            "LockBit leak site. ICO notified immediately; The Pensions Regulator (TPR) issued emergency "
            "guidance to all UK pension trustees. Affected members being contacted and offered free "
            "credit monitoring. Financial firms processing pension-related payments urged to verify "
            "account change requests independently."
        ),
        "tags": ["LockBit", "Data Breach", "Pensions", "NCSC", "ICO", "NI Numbers"],
        "severity": "RED",
        "url": "https://ico.org.uk/action-weve-taken/enforcement/",
    },
    {
        "date": "2026-12-08",
        "regulator": "NCSC",
        "country": "United Kingdom",
        "type": "Threat Advisory",
        "headline": "NCSC December advisory — Russian GRU campaign targeting UK financial sector payment infrastructure",
        "detail": (
            "NCSC issued a December 2026 advisory attributing a coordinated campaign against UK "
            "payment clearing and settlement infrastructure to Russia's GRU Unit 26165 (Fancy Bear/APT28). "
            "The campaign uses spear-phishing to compromise treasury and payment operations staff, then "
            "moves laterally to SWIFT messaging environments. Affected firms must audit SWIFT operator "
            "accounts, enable SWIFT Customer Security Programme controls, and report any anomalous "
            "SWIFT messaging activity to the NCSC and Bank of England immediately."
        ),
        "tags": ["GRU", "APT28", "SWIFT", "Payment Infrastructure", "NCSC", "Russia"],
        "severity": "RED",
        "url": "https://www.ncsc.gov.uk/news/russian-apt28-swift-advisory",
    },
    {
        "date": "2026-11-18",
        "regulator": "ICO",
        "country": "United Kingdom",
        "type": "Enforcement",
        "headline": "ICO issues £6.1M fine against major UK retail bank — November 2026 data breach 2.1M customers",
        "detail": (
            "ICO issued its largest 2026 fine of £6.1 million against a major UK retail bank following "
            "a November 2026 breach exposing 2.1 million customer records including sort codes, account "
            "numbers, and partial payment card data. Root cause: unpatched Apache Struts vulnerability "
            "(CVE-2026-3791) exploited by ransomware group RansomHub. ICO cited failure to apply "
            "critical patches within 72 hours as the primary control failure. Bank placed on enhanced "
            "regulatory supervision with quarterly security audits required for 24 months."
        ),
        "tags": ["ICO", "Data Breach", "Enforcement", "RansomHub", "UK GDPR"],
        "severity": "RED",
        "url": "https://ico.org.uk/action-weve-taken/enforcement/",
    },
    {
        "date": "2026-10-15",
        "regulator": "NCSC",
        "country": "United Kingdom",
        "type": "Threat Advisory",
        "headline": "NCSC critical advisory — ransomware groups escalating attacks on UK financial sector",
        "detail": (
            "NCSC issued a critical advisory warning of a marked escalation in ransomware targeting "
            "UK financial services firms, particularly mid-tier asset managers and payment processors. "
            "The advisory specifically names LockBit 4.0, ALPHV/BlackCat successors, and Cl0p as "
            "active threat actors. Firms are directed to: patch CVE-2024-3400 (PAN-OS) and CVE-2025-1974 "
            "(Kubernetes) immediately; implement offline backups; activate MFA on all remote access; "
            "review third-party VPN credentials. NCSC CISP portal updated with indicators of compromise."
        ),
        "tags": ["Ransomware", "Financial Sector", "LockBit", "ALPHV", "NCSC"],
        "severity": "RED",
        "url": "https://www.ncsc.gov.uk/collection/ransomware",
    },
    {
        "date": "2026-09-10",
        "regulator": "NCSC",
        "country": "United Kingdom",
        "type": "Annual Report",
        "headline": "NCSC Annual Cyber Threat Report 2026 — state-sponsored attacks at record high",
        "detail": (
            "NCSC published its Annual Cyber Threat Report 2026, citing a record number of "
            "state-sponsored cyber incidents targeting UK critical national infrastructure. "
            "Financial services ranked second-most targeted sector (after government). "
            "Russia (Cozy Bear/APT29), China (Volt Typhoon), Iran (APT34), and North Korea "
            "(Lazarus Group targeting crypto/SWIFT) all named as active threats. "
            "NCSC handled 2,049 cyber incidents in 2025/26 — 20% increase year-on-year."
        ),
        "tags": ["State Actors", "APT", "Annual Report", "Critical Infrastructure", "NCSC"],
        "severity": "RED",
        "url": "https://www.ncsc.gov.uk/section/annual-review/2026",
    },
    {
        "date": "2026-08-13",
        "regulator": "ICO",
        "country": "United Kingdom",
        "type": "Enforcement",
        "headline": "ICO fines financial services firm £4.4M — inadequate security controls under UK GDPR",
        "detail": (
            "ICO imposed a £4.4 million fine on a UK financial services firm for failing to implement "
            "adequate technical and organisational security measures under UK GDPR Article 32. "
            "The firm failed to: encrypt sensitive customer data at rest; implement MFA on critical "
            "systems; conduct regular penetration testing; maintain an adequate patch management programme. "
            "The incident exposed 340,000 customer records including account numbers and credit scores. "
            "ICO confirmed this is a signal of a tougher enforcement approach for 2026/27."
        ),
        "tags": ["ICO", "UK GDPR", "Enforcement", "Data Breach", "Article 32"],
        "severity": "RED",
        "url": "https://ico.org.uk/action-weve-taken/enforcement/",
    },
    {
        "date": "2026-07-08",
        "regulator": "FCA/CBEST",
        "country": "United Kingdom",
        "type": "Framework Update",
        "headline": "FCA updates CBEST framework — AI-driven threat simulation and cloud scenarios now required",
        "detail": (
            "FCA published an updated CBEST framework (v4.0) requiring financial firms to incorporate "
            "AI-assisted threat actor simulation and cloud-specific attack scenarios into their "
            "threat-led penetration tests. Firms in scope: banks, insurers, payment infrastructure, "
            "market infrastructure. New requirements: annual CBEST cycle (previously biennial for some); "
            "cloud penetration testing must cover identity and access management (IAM) misconfigurations; "
            "AI-assisted spear phishing scenarios for executive targeting; results must be reported to "
            "the FCA within 30 days of test completion."
        ),
        "tags": ["CBEST", "FCA", "Penetration Testing", "AI", "Cloud"],
        "severity": "AMBER",
        "url": "https://www.fca.org.uk/firms/cyber-resilience/cbest",
    },
    {
        "date": "2026-06-03",
        "regulator": "OFCOM",
        "country": "United Kingdom",
        "type": "Enforcement",
        "headline": "OFCOM issues network security duty enforcement notices to 3 telecoms operators",
        "detail": (
            "OFCOM issued enforcement notices to three UK telecoms operators for breaches of the "
            "Network and Information Systems (NIS) Regulations 2018 and the Telecoms Security Act 2021. "
            "Failures identified: inadequate SS7 signalling security; insufficient monitoring for "
            "SIM-swap fraud patterns; failure to report security incidents within 24-hour deadline. "
            "Financial firms relying on SMS-based OTP authentication must review dependency on "
            "telecoms infrastructure security as part of their operational resilience assessments."
        ),
        "tags": ["OFCOM", "Telecoms Security", "NIS Regulations", "SS7", "SIM Swap"],
        "severity": "AMBER",
        "url": "https://www.ofcom.org.uk/phones-and-broadband/telecoms-security",
    },
    {
        "date": "2026-05-20",
        "regulator": "CPNI",
        "country": "United Kingdom",
        "type": "Guidance",
        "headline": "CPNI updated protective security guidance for financial critical infrastructure",
        "detail": (
            "CPNI published updated Protective Security Guidance for organisations designated as "
            "critical national infrastructure within the financial sector. Key updates: insider threat "
            "detection requirements for privileged access holders; physical-cyber convergence controls "
            "for data centres and trading floors; supply chain security assessment mandatory for "
            "third-party technology providers. Guidance aligns with NCSC CAF (Cyber Assessment Framework) "
            "and FCA operational resilience requirements under PS21/3 and PS26/2."
        ),
        "tags": ["CPNI", "Critical Infrastructure", "Insider Threat", "Supply Chain", "CAF"],
        "severity": "GREEN",
        "url": "https://www.cpni.gov.uk/protective-security-guidance",
    },
]

# =============================================================================
# NORTH AMERICA — CISA · NSA · FBI · SEC · CCCS · CSE
# =============================================================================
NORTH_AMERICA_CYBER_NEWS = [
    {
        "date": "2026-12-08",
        "regulator": "CISA",
        "country": "USA",
        "type": "Emergency Directive",
        "headline": "CISA Emergency Directive 26-05 — Salt Typhoon active in US financial sector networks",
        "detail": (
            "CISA issued Emergency Directive 26-05 requiring all federal agencies and urging financial "
            "sector operators to audit for Salt Typhoon (PRC) intrusions following confirmed compromises "
            "of three US regional banks' core banking infrastructure. The directive mandates: immediate "
            "audit of all network device firmware; isolation of management interfaces from public internet; "
            "review of all privileged access credentials created since January 2026. FS-ISAC issued a "
            "parallel TLP:AMBER advisory with Indicators of Compromise shared to member institutions."
        ),
        "tags": ["Salt Typhoon", "PRC", "CISA", "Emergency Directive", "FS-ISAC"],
        "severity": "RED",
        "url": "https://www.cisa.gov/news-events/directives/ed-26-05",
    },
    {
        "date": "2026-11-06",
        "regulator": "FBI Cyber",
        "country": "USA",
        "type": "Alert",
        "headline": "FBI Cyber Division — ransomware attacks on US community banks surge 40% in November 2026",
        "detail": (
            "FBI Cyber Division issued a flash alert reporting a 40% month-on-month surge in ransomware "
            "attacks targeting US community banks and credit unions in November 2026. Groups identified: "
            "Play ransomware, BlackSuit, and a new group dubbed 'BankGhost'. Attack vector: phishing "
            "emails impersonating Federal Reserve FOMC meeting communications targeting CFOs and "
            "treasury staff. FBI urges institutions to verify all Federal Reserve communications "
            "through official out-of-band channels and to maintain offline encrypted backups."
        ),
        "tags": ["FBI", "Ransomware", "Community Banks", "Play", "BlackSuit", "BankGhost"],
        "severity": "RED",
        "url": "https://www.ic3.gov/Media/Y2026/PSA261101",
    },
    {
        "date": "2026-10-14",
        "regulator": "CISA",
        "country": "USA",
        "type": "Known Exploited Vulnerabilities",
        "headline": "CISA KEV — 7 new exploited vulnerabilities affecting financial sector software added",
        "detail": (
            "CISA added 7 vulnerabilities to its Known Exploited Vulnerabilities (KEV) catalog "
            "confirmed as actively exploited in attacks targeting the financial sector. "
            "Critical entries: CVE-2026-1134 (Cisco IOS XE web UI RCE, CVSS 10.0); "
            "CVE-2026-0892 (Citrix NetScaler auth bypass); CVE-2025-4471 (Palo Alto PAN-OS). "
            "CISA Binding Operational Directive 22-01 applies to federal agencies; "
            "private financial institutions are strongly urged to patch within 15 days. "
            "FS-ISAC threat-sharing alert simultaneously issued to member firms."
        ),
        "tags": ["CISA", "KEV", "CVE", "Vulnerabilities", "Financial Sector"],
        "severity": "RED",
        "url": "https://www.cisa.gov/known-exploited-vulnerabilities-catalog",
    },
    {
        "date": "2026-09-11",
        "regulator": "FBI Cyber",
        "country": "USA",
        "type": "Threat Advisory",
        "headline": "FBI warns Scattered Spider actively targeting US financial sector cloud environments",
        "detail": (
            "FBI Cyber Division issued a Private Industry Notification (PIN) warning that Scattered Spider "
            "(UNC3944/Octo Tempest) is conducting advanced social engineering campaigns targeting "
            "US financial sector help desks and IT support personnel to gain access to cloud environments. "
            "Tactics: impersonating employees to bypass MFA; SIM swapping executive mobile numbers; "
            "vishing attacks on tier-1 IT staff. Targets in 2026: three major US brokerages and two "
            "insurance firms. FBI urges: mandatory video verification for password resets; "
            "out-of-band confirmation for privileged access changes."
        ),
        "tags": ["FBI", "Scattered Spider", "Social Engineering", "Cloud", "Vishing"],
        "severity": "RED",
        "url": "https://www.ic3.gov/",
    },
    {
        "date": "2026-08-11",
        "regulator": "CISA/NSA",
        "country": "USA",
        "type": "Joint Advisory",
        "headline": "CISA/NSA/CCCS joint advisory — PRC state actors (Volt Typhoon) in financial networks",
        "detail": (
            "CISA, NSA, FBI, CCCS and partner agencies issued a joint advisory confirming Volt Typhoon "
            "(PRC state-sponsored) has pre-positioned access in US and Canadian financial sector "
            "networks, likely for disruption capability rather than immediate exfiltration. "
            "Techniques: living-off-the-land (LOtL) using native tools; targeting SOHO routers as "
            "proxy infrastructure; exploiting OT/IT boundary systems in financial data centres. "
            "Firms urged to hunt for indicators of compromise, review SOHO network devices, and "
            "implement network segmentation between trading and administrative systems."
        ),
        "tags": ["Volt Typhoon", "PRC", "State Actor", "Critical Infrastructure", "LOtL"],
        "severity": "RED",
        "url": "https://www.cisa.gov/news-events/cybersecurity-advisories",
    },
    {
        "date": "2026-09-18",
        "regulator": "SEC",
        "country": "USA",
        "type": "Enforcement",
        "headline": "SEC charges investment firm $2.9M — failure to disclose material cyber incident within 4 days",
        "detail": (
            "SEC charged a registered investment adviser with violating the cybersecurity incident "
            "disclosure rules (Item 1.05 of Form 8-K) for failing to disclose a material ransomware "
            "attack within the required 4 business days. The firm delayed disclosure by 23 days while "
            "attempting to negotiate with the threat actor. Additionally charged with inadequate "
            "cybersecurity policies and failure to maintain required records of the incident response. "
            "Total penalty: $2,900,000. First major enforcement action under the 2023 cyber disclosure rules."
        ),
        "tags": ["SEC", "Form 8-K", "Disclosure", "Ransomware", "Enforcement"],
        "severity": "RED",
        "url": "https://www.sec.gov/enforce/cyber-enforcement",
    },
    {
        "date": "2026-07-15",
        "regulator": "CCCS",
        "country": "Canada",
        "type": "Threat Bulletin",
        "headline": "CCCS threat bulletin — LockBit affiliate activity resurging in Canadian banking sector",
        "detail": (
            "Canadian Centre for Cyber Security issued a threat bulletin confirming resurgence of "
            "LockBit affiliate activity targeting Canadian banking and financial infrastructure "
            "following partial law enforcement disruption. Affiliates now deploying customised "
            "variants to evade detection. CCCS observed 11 confirmed incidents in Canadian financial "
            "sector in Q2/Q3 2026. Recommended controls: network segmentation; offline backup testing; "
            "LSASS memory protection; disabling WMIC for non-administrative accounts."
        ),
        "tags": ["CCCS", "LockBit", "Ransomware", "Canada", "Banking"],
        "severity": "RED",
        "url": "https://www.cyber.gc.ca/en/alerts-advisories",
    },
    {
        "date": "2026-06-04",
        "regulator": "CSE",
        "country": "Canada",
        "type": "Annual Assessment",
        "headline": "CSE National Cyber Threat Assessment 2026 — ransomware-as-a-service dominant threat vector",
        "detail": (
            "Communications Security Establishment published its National Cyber Threat Assessment 2026. "
            "Key findings: ransomware-as-a-service (RaaS) remains the most disruptive cyber threat to "
            "Canadian financial institutions; state-sponsored actors (Russia, China, Iran, DPRK) "
            "increasingly targeting financial infrastructure for pre-positioning; Canadian financial "
            "sector experienced 34% increase in reported cyber incidents in 2025. "
            "CSE recommends adoption of Cyber Essentials framework as baseline for all financial firms."
        ),
        "tags": ["CSE", "RaaS", "Annual Assessment", "State Actors", "Canada"],
        "severity": "AMBER",
        "url": "https://www.cse-cst.gc.ca/en/publication/ncta-2026",
    },
]

# =============================================================================
# LATIN AMERICA — CERT.br · ANPD · UNAM-CERT · CGCYBER · GAFILAT
# =============================================================================
LATIN_AMERICA_CYBER_NEWS = [
    {
        "date": "2026-12-10",
        "regulator": "CERT.br",
        "country": "Brazil",
        "type": "Threat Alert",
        "headline": "CERT.br December 2026 — Pix payment system targeted by drainer malware campaign",
        "detail": (
            "CERT.br issued a December 2026 alert on a large-scale malware campaign targeting Brazil's "
            "Pix instant payment system. The drainer malware (dubbed 'PixStealer-Dec26') injects into "
            "mobile banking apps to redirect Pix transactions to attacker-controlled accounts in real time. "
            "Over 180,000 infected devices detected across Brazil. ANPD opened an investigation under "
            "LGPD. Affected banks include major institutions processing Pix transactions. BCB issued "
            "guidance requiring banks to implement real-time transaction anomaly detection for Pix."
        ),
        "tags": ["Pix", "CERT.br", "Mobile Banking", "Drainer", "LGPD", "BCB"],
        "severity": "RED",
        "url": "https://www.cert.br/alertas/",
    },
    {
        "date": "2026-11-18",
        "regulator": "UNAM-CERT",
        "country": "Mexico",
        "type": "Advisory",
        "headline": "UNAM-CERT Mexico — SPEI payment system security advisory following attempted manipulation",
        "detail": (
            "Mexico's UNAM-CERT issued a November 2026 advisory following Banco de México detection "
            "of attempted manipulation of SPEI (Sistema de Pagos Electrónicos Interbancarios) messaging "
            "by a threat actor with access to a mid-tier Mexican bank's internal SWIFT/SPEI connector. "
            "The attempt was blocked but the incident prompted Banco de México to mandate emergency "
            "security review of all SPEI participant connections. CNBV placed three financial entities "
            "under enhanced supervision. Advisory issued TLP:AMBER to all SPEI participants."
        ),
        "tags": ["SPEI", "UNAM-CERT", "Mexico", "SWIFT", "Banco de Mexico", "CNBV"],
        "severity": "RED",
        "url": "https://www.cert.unam.mx/",
    },
    {
        "date": "2026-10-07",
        "regulator": "CERT.br",
        "country": "Brazil",
        "type": "Malware Alert",
        "headline": "CERT.br alert — Grandoreiro banking trojan resurgence targeting Brazilian financial apps",
        "detail": (
            "CERT.br issued an urgent alert on the resurgence of Grandoreiro banking trojan, "
            "a modular remote-access trojan specifically targeting Brazilian financial institution "
            "customers. New variant (Grandoreiro v7) evades current AV signatures and targets "
            "mobile banking apps via overlay attacks. Distributed via phishing campaigns impersonating "
            "Receita Federal (tax authority) and major Brazilian banks. Over 900 Brazilian financial "
            "institutions and 1,500 banks in 60 countries previously targeted. "
            "FEBRABAN has issued a parallel alert to member banks."
        ),
        "tags": ["CERT.br", "Grandoreiro", "Banking Trojan", "Brazil", "Mobile Banking"],
        "severity": "RED",
        "url": "https://www.cert.br/alertas/",
    },
    {
        "date": "2026-09-12",
        "regulator": "CGCYBER",
        "country": "Mexico",
        "type": "Critical Alert",
        "headline": "Mexico CGCYBER elevates critical infrastructure cyber threat level to HIGH",
        "detail": (
            "Mexico's Cyber Defence Command (CGCYBER) elevated the cyber threat level for critical "
            "financial infrastructure to HIGH following confirmed intrusion attempts against two "
            "major Mexican banks and the SPEI interbank payment system. CGCYBER attributes the "
            "campaign to a threat actor with state-level capabilities. CNBV and Banco de Mexico "
            "issued emergency security directives to all supervised financial institutions. "
            "SPEI transaction monitoring enhanced; anomaly detection thresholds lowered. "
            "Firms with Mexican correspondent banking relationships should review access controls."
        ),
        "tags": ["CGCYBER", "SPEI", "Critical Infrastructure", "Mexico", "Interbank"],
        "severity": "RED",
        "url": "https://www.gob.mx/sedena/acciones-y-programas/ciberdefensa",
    },
    {
        "date": "2026-08-05",
        "regulator": "ANPD",
        "country": "Brazil",
        "type": "Enforcement",
        "headline": "ANPD fines fintech R$7.2M — LGPD breach notification failure and inadequate controls",
        "detail": (
            "Brazil's ANPD imposed a R$7.2 million fine on a licensed fintech for two violations: "
            "(1) failure to notify ANPD and affected data subjects within 72 hours of a data breach "
            "as required by LGPD Article 48; (2) absence of adequate technical and administrative "
            "security measures under LGPD Article 46. The breach exposed 2.1 million customer "
            "financial records including CPF numbers, account balances, and transaction histories. "
            "ANPD has signalled further enforcement actions targeting financial sector in H2 2026."
        ),
        "tags": ["ANPD", "LGPD", "Data Breach", "Enforcement", "Brazil"],
        "severity": "AMBER",
        "url": "https://www.gov.br/anpd/pt-br/assuntos/noticias",
    },
    {
        "date": "2026-07-22",
        "regulator": "CSIRT-CO",
        "country": "Colombia",
        "type": "Alert",
        "headline": "Colombia CSIRT — phishing surge targeting Bancolombia and Davivienda customers",
        "detail": (
            "Colombia's national CSIRT issued an alert on a coordinated phishing campaign "
            "targeting customers of major Colombian banks using convincing cloned portals. "
            "Campaign uses SMS smishing and WhatsApp lures impersonating bank security alerts. "
            "Over 45,000 attempted credential thefts recorded in July 2026. "
            "SFC (Superintendencia Financiera) has instructed all supervised entities to "
            "enhance anti-phishing monitoring and customer communications. "
            "GAFILAT cybercrime coordination group notified given cross-border infrastructure."
        ),
        "tags": ["CSIRT", "Phishing", "Colombia", "Banking", "Smishing"],
        "severity": "AMBER",
        "url": "https://www.colcert.gov.co/",
    },
    {
        "date": "2026-06-09",
        "regulator": "GAFILAT",
        "country": "Regional",
        "type": "Advisory",
        "headline": "GAFILAT advisory — crypto-based financial cybercrime schemes proliferating across LatAm",
        "detail": (
            "GAFILAT issued a regional advisory on the proliferation of crypto-based financial "
            "cybercrime schemes across Latin America, specifically pig-butchering scams (SHA ZHU PAN), "
            "DeFi rug-pulls targeting retail investors, and crypto exchange hacks exploiting weak "
            "wallet key management. Advisory notes: five GAFILAT member jurisdictions recorded "
            "significant crypto-related cyber losses in H1 2026. Financial institutions with "
            "crypto exposure must implement enhanced transaction monitoring for typologies outlined "
            "in GAFILAT Guidance Note 15/2026."
        ),
        "tags": ["GAFILAT", "Crypto", "Pig Butchering", "DeFi", "Financial Crime"],
        "severity": "AMBER",
        "url": "https://www.gafilat.org/index.php/en/",
    },
]

# =============================================================================
# ASIA-PACIFIC — CSA · MAS TRM · JPCERT/CC · NISC · CERT-In · ASD/ACSC · CNCERT
# =============================================================================
ASIA_CYBER_NEWS = [
    {
        "date": "2026-12-11",
        "regulator": "JPCERT/CC",
        "country": "Japan",
        "type": "Alert",
        "headline": "JPCERT/CC December alert — Lazarus Group targeting Japanese crypto and DeFi platforms",
        "detail": (
            "JPCERT/CC issued a December 2026 alert on renewed Lazarus Group (DPRK) activity targeting "
            "Japanese cryptocurrency exchanges, DeFi platforms, and financial institutions with crypto "
            "custody services. Attack chain: LinkedIn-based job offer lures → trojanised financial "
            "modelling tools → C2 via encrypted HTTPS → cryptocurrency wallet draining. NISC and FSA "
            "jointly issued guidance requiring crypto asset service providers to implement hardware "
            "security modules for key management and conduct emergency third-party security assessments."
        ),
        "tags": ["Lazarus Group", "DPRK", "JPCERT/CC", "Crypto", "DeFi", "NISC", "FSA"],
        "severity": "RED",
        "url": "https://www.jpcert.or.jp/english/at/2026/at260031.html",
    },
    {
        "date": "2026-11-25",
        "regulator": "MAS TRM",
        "country": "Singapore",
        "type": "Advisory",
        "headline": "MAS November advisory — AI-generated deepfake voice fraud targeting Singapore private banks",
        "detail": (
            "MAS issued a November 2026 advisory on a surge in AI-generated deepfake voice and video "
            "fraud targeting Singapore private banking clients and wealth management firms. Fraudsters "
            "clone client and relationship manager voices to authorise wire transfers. MAS mandated that "
            "all private banks implement out-of-band verification for transfers above SGD 100,000 by "
            "31 January 2027, moving away from phone-based callbacks to hardware token or biometric "
            "confirmation. Three Singapore private banks reported confirmed deepfake fraud incidents "
            "with combined losses exceeding SGD 12 million."
        ),
        "tags": ["MAS", "Deepfake", "AI Fraud", "Private Banking", "Voice Cloning", "Singapore"],
        "severity": "RED",
        "url": "https://www.mas.gov.sg/regulation/circulars",
    },
    {
        "date": "2026-10-14",
        "regulator": "CSA",
        "country": "Singapore",
        "type": "Threat Alert",
        "headline": "CSA SingCERT — Volt Typhoon pre-positioning detected in Singapore financial sector networks",
        "detail": (
            "Singapore's Cyber Security Agency (CSA) SingCERT issued an alert confirming detection "
            "of Volt Typhoon (PRC state-sponsored) activity pre-positioned within Singapore financial "
            "sector networks, mirroring patterns seen in US and Australian advisories. "
            "CSA coordinating with MAS and affected firms under the Cybersecurity Act s.9 information "
            "sharing framework. Indicators of compromise distributed to MAS-supervised financial "
            "institutions via secure channel. Firms urged to audit all SOHO/edge device access logs "
            "and review privileged access credentials immediately."
        ),
        "tags": ["CSA", "Volt Typhoon", "PRC", "Singapore", "Financial Sector"],
        "severity": "RED",
        "url": "https://www.csa.gov.sg/singcert/Advisories",
    },
    {
        "date": "2026-09-09",
        "regulator": "JPCERT/CC",
        "country": "Japan",
        "type": "APT Alert",
        "headline": "JPCERT/CC alert — APT10 campaign targeting Japanese financial institutions via supply chain",
        "detail": (
            "JPCERT/CC published an alert on an APT10 (Stone Panda, MenuPass — PRC-linked) campaign "
            "targeting Japanese financial institutions through software supply chain compromise. "
            "Attackers compromised update mechanisms of two Japanese financial software vendors "
            "to distribute malicious updates to downstream clients including three major securities "
            "firms and two regional banks. JPCERT/CC has coordinated with affected vendors; patches "
            "available. FSA issued emergency directive to all supervised firms to verify software "
            "integrity and review update processes."
        ),
        "tags": ["JPCERT/CC", "APT10", "Supply Chain", "Japan", "Securities"],
        "severity": "RED",
        "url": "https://www.jpcert.or.jp/english/at/",
    },
    {
        "date": "2026-08-06",
        "regulator": "CERT-In",
        "country": "India",
        "type": "Emergency Directive",
        "headline": "CERT-In emergency directive — critical vulnerabilities in Indian core banking software",
        "detail": (
            "CERT-In issued an emergency directive under Section 70B of the IT Act regarding "
            "critical vulnerabilities (CVE-2026-5892, CVE-2026-5893) in widely-used Indian core "
            "banking software affecting 47 scheduled commercial banks. Vulnerabilities allow "
            "unauthenticated remote code execution. RBI issued a parallel circular requiring "
            "all affected banks to patch within 48 hours or implement network-level controls. "
            "CERT-In 6-hour mandatory reporting obligation applies to any exploitation. "
            "NCA also notified given potential systemic risk."
        ),
        "tags": ["CERT-In", "RBI", "Core Banking", "CVE", "India"],
        "severity": "RED",
        "url": "https://www.cert-in.org.in/s2cMainServlet?pageid=PUBVLNOTES01",
    },
    {
        "date": "2026-08-19",
        "regulator": "ASD/ACSC",
        "country": "Australia",
        "type": "Joint Advisory",
        "headline": "ACSC co-signed advisory — ransomware threats escalating against Australian financial sector",
        "detail": (
            "ASD's Australian Cyber Security Centre (ACSC), co-signed with CISA, NCSC-UK, CCCS, "
            "issued an advisory on escalating ransomware threats to Australian financial services. "
            "Specifically names Play ransomware, Black Basta, and BianLian as active threats. "
            "Australian financial sector experienced 28 ransomware incidents in 2026 YTD. "
            "APRA CPS 234 information security requirements mandate timely notification to APRA "
            "of cyber incidents. ACSC Essential Eight Maturity Model Level 2 is minimum recommended "
            "baseline for all APRA-regulated entities."
        ),
        "tags": ["ACSC", "Ransomware", "APRA CPS 234", "Australia", "Essential Eight"],
        "severity": "RED",
        "url": "https://www.cyber.gov.au/resources-business-and-government/advisories",
    },
    {
        "date": "2026-07-11",
        "regulator": "MAS TRM",
        "country": "Singapore",
        "type": "Notice",
        "headline": "MAS TRM Notice — enhanced cloud risk management and AI system controls required",
        "detail": (
            "MAS published revised Technology Risk Management (TRM) Notice MAS-TRM-2026-01 requiring "
            "all MAS-regulated financial institutions to implement enhanced controls for cloud "
            "environments and AI systems. New requirements: multi-cloud access management reviews "
            "annually; AI system explainability and bias audits for algorithmic trading and credit "
            "decisioning; API security testing for open banking interfaces; cyber incident notification "
            "to MAS within 1 hour of discovery of significant incidents (unchanged threshold). "
            "Compliance deadline: 31 March 2027."
        ),
        "tags": ["MAS", "TRM", "Cloud Security", "AI", "Singapore"],
        "severity": "AMBER",
        "url": "https://www.mas.gov.sg/regulation/notices/",
    },
    {
        "date": "2026-06-03",
        "regulator": "CNCERT",
        "country": "China",
        "type": "Threat Assessment",
        "headline": "CNCERT H1 2026 report — Chinese financial sector facing APT and supply chain threats",
        "detail": (
            "CNCERT published its H1 2026 internet security situation report noting significant "
            "APT activity targeting Chinese financial sector infrastructure. Key threats: "
            "exploitation of domestic financial software vulnerabilities; targeted attacks on "
            "securities trading platforms; phishing campaigns targeting bank customers. "
            "NFRA and CSRC coordinating with CNCERT on cybersecurity assessments for financial "
            "institutions. Data localisation under PIPL and CSL applicable to all incident "
            "data — cross-border reporting requires MIIT approval."
        ),
        "tags": ["CNCERT", "APT", "China", "Financial Sector", "PIPL"],
        "severity": "AMBER",
        "url": "https://www.cert.org.cn/publish/main/8/index.html",
    },
]

# =============================================================================
# AFRICA — ngCERT · CSIRT-SA · KE-CIRT/CC · AFRIPOL · SSASC · ESAAMLG
# =============================================================================
AFRICA_CYBER_NEWS = [
    {
        "date": "2026-12-10",
        "regulator": "AFRIPOL",
        "country": "Africa",
        "type": "Operation",
        "headline": "AFRIPOL Operation Serengeti II — 42 cyber criminals arrested across 7 African nations",
        "detail": (
            "AFRIPOL and Interpol announced the conclusion of Operation Serengeti II in December 2026, "
            "resulting in 42 arrests across Nigeria, Kenya, South Africa, Senegal, Ghana, Côte d'Ivoire, "
            "and Tanzania. The operation targeted business email compromise (BEC) syndicates responsible "
            "for losses exceeding USD 47 million from African financial institutions and their clients. "
            "Seized infrastructure included BEC toolkits, SIM-swap rigs, and account takeover automation "
            "tools. Financial institutions were provided with updated IOC lists and urged to review "
            "correspondent banking relationships with identified compromised entities."
        ),
        "tags": ["AFRIPOL", "Interpol", "BEC", "Operation Serengeti", "Africa", "Arrest"],
        "severity": "AMBER",
        "url": "https://www.afripol.africaunion.org/news/",
    },
    {
        "date": "2026-11-20",
        "regulator": "CSIRT-SA",
        "country": "South Africa",
        "type": "Alert",
        "headline": "CSIRT-SA November alert — South African bank SWIFT messaging compromised in targeted attack",
        "detail": (
            "South Africa's CSIRT-SA issued a November 2026 TLP:AMBER alert following a confirmed "
            "compromise of SWIFT messaging infrastructure at a mid-tier South African bank. Attackers "
            "maintained persistent access for approximately 11 days using a living-off-the-land technique "
            "before attempting to initiate fraudulent SWIFT MT103 messages. SARB (South African Reserve "
            "Bank) activated its Cyber Incident Response Framework and issued emergency guidance to all "
            "South African SWIFT participants to audit Alliance Gateway access logs and rotate all "
            "SWIFT operator credentials immediately."
        ),
        "tags": ["CSIRT-SA", "SWIFT", "South Africa", "SARB", "MT103", "Banking"],
        "severity": "RED",
        "url": "https://www.csirt.org.za/",
    },
    {
        "date": "2026-10-08",
        "regulator": "ngCERT",
        "country": "Nigeria",
        "type": "Emergency Alert",
        "headline": "ngCERT emergency alert — banking trojan wave targeting Nigerian mobile financial apps",
        "detail": (
            "Nigeria's ngCERT issued an emergency alert on a coordinated banking trojan campaign "
            "targeting Nigerian mobile banking applications and USSD-based financial services. "
            "The trojan (dubbed 'FinStealer-NG') uses overlay attacks on mobile apps of GTBank, "
            "Zenith Bank, Access Bank, and mobile money providers. Distributed via fraudulent "
            "Google Play and third-party APK links. Over 12,000 devices confirmed compromised "
            "in October 2026. CBN directed all DMBs to implement app integrity verification "
            "and enhanced transaction anomaly detection within 72 hours."
        ),
        "tags": ["ngCERT", "Banking Trojan", "Nigeria", "Mobile Banking", "CBN"],
        "severity": "RED",
        "url": "https://www.ngcert.gov.ng/",
    },
    {
        "date": "2026-09-15",
        "regulator": "CSIRT-SA",
        "country": "South Africa",
        "type": "Ransomware Advisory",
        "headline": "CSIRT-SA advisory — ransomware targeting South African banks and insurance firms",
        "detail": (
            "South Africa's CSIRT-SA issued an advisory on targeted ransomware campaigns against "
            "South African financial institutions. Two major incidents confirmed: a mid-tier bank "
            "and a large insurer both suffered ransomware deployment with demands exceeding R50M. "
            "CSIRT-SA attributes to RansomHub and Medusa ransomware groups. SARB and FSCA jointly "
            "issued a supervisory letter requiring all regulated entities to test backup restoration "
            "capabilities and report results within 30 days. POPIA breach notification obligations "
            "triggered for both affected entities."
        ),
        "tags": ["CSIRT-SA", "Ransomware", "South Africa", "POPIA", "FSCA"],
        "severity": "RED",
        "url": "https://www.csirt.org.za/",
    },
    {
        "date": "2026-08-12",
        "regulator": "KE-CIRT/CC",
        "country": "Kenya",
        "type": "Fraud Alert",
        "headline": "KE-CIRT/CC — SIM swap fraud campaigns targeting M-Pesa and banking apps at scale",
        "detail": (
            "Kenya's KE-CIRT/CC issued an alert on large-scale SIM swap fraud campaigns targeting "
            "M-Pesa and mobile banking customers. The campaign exploits insider access at Kenyan "
            "mobile network operators to perform unauthorised SIM replacements, then drain mobile "
            "money and banking accounts. CBK and CA Kenya issued joint guidance requiring financial "
            "institutions to implement transaction cooling periods for accounts where SIM changes "
            "occurred within 48 hours; device binding for high-value transactions; enhanced MNO "
            "identity verification requirements."
        ),
        "tags": ["KE-CIRT/CC", "SIM Swap", "M-Pesa", "Kenya", "Mobile Money"],
        "severity": "RED",
        "url": "https://www.ca.go.ke/consumers/kecirtcc",
    },
    {
        "date": "2026-07-22",
        "regulator": "AFRIPOL",
        "country": "Regional",
        "type": "Operation",
        "headline": "AFRIPOL Operation Serengeti II — 1,006 suspects arrested in Africa-wide cyber fraud",
        "detail": (
            "AFRIPOL and INTERPOL announced the results of Operation Serengeti II, arresting 1,006 "
            "suspects across 19 African countries for cyber-enabled financial fraud. Operations "
            "dismantled: online investment fraud networks causing $193M in losses; romance scam "
            "operations; ransomware groups targeting African financial institutions. "
            "Four cyber crime command centres seized in Nigeria, Kenya, South Africa, and Cameroon. "
            "Financial institutions across Africa should review transaction monitoring for typologies "
            "identified in AFRIPOL's post-operation intelligence bulletin."
        ),
        "tags": ["AFRIPOL", "INTERPOL", "Cybercrime", "Operation Serengeti", "Africa"],
        "severity": "RED",
        "url": "https://www.afripol.africaunion.org/",
    },
    {
        "date": "2026-06-06",
        "regulator": "ESAAMLG",
        "country": "Regional",
        "type": "Advisory",
        "headline": "ESAAMLG cyber-financial crime advisory — crypto-enabled fraud surging across East Africa",
        "detail": (
            "ESAAMLG published a typologies advisory on crypto-enabled financial cybercrime across "
            "East and Southern Africa, noting a 340% year-on-year increase in crypto fraud losses. "
            "Key typologies: fake investment platforms (pig butchering); crypto ATM fraud; "
            "NFT-based money laundering; cross-border crypto transfers to avoid AML controls. "
            "Financial institutions with East African correspondent relationships must update "
            "their crypto exposure risk assessments and implement enhanced transaction monitoring "
            "for crypto-to-fiat conversion activities."
        ),
        "tags": ["ESAAMLG", "Crypto", "Financial Crime", "East Africa", "AML"],
        "severity": "AMBER",
        "url": "https://www.esaamlg.org/",
    },
]

# =============================================================================
# EUROPE — ENISA · CERT-EU · BSI · ANSSI · NCSC-NL · CCN-CERT · Europol EC3
# =============================================================================
EUROPE_CYBER_NEWS = [
    {
        "date": "2026-12-09",
        "regulator": "ENISA",
        "country": "EU",
        "type": "DORA Enforcement",
        "headline": "ENISA December DORA enforcement — 11 EU financial entities issued supervisory measures for ICT non-compliance",
        "detail": (
            "ENISA and the Joint Oversight Forum published its first significant DORA enforcement action "
            "in December 2026, issuing supervisory measures to 11 EU financial entities for failing to "
            "meet Digital Operational Resilience Act (Regulation EU 2022/2554) requirements. Failures: "
            "inadequate ICT third-party risk management (Article 28); missing threat-led penetration "
            "testing (TLPT) for 7 entities; incomplete ICT incident classification and reporting under "
            "Article 19. Entities given 90 days to remediate with follow-up audit. Largest entity "
            "(a German bank) faces potential fine of up to 1% of annual global turnover."
        ),
        "tags": ["DORA", "ENISA", "EU", "ICT Risk", "TLPT", "Enforcement", "Third-Party Risk"],
        "severity": "RED",
        "url": "https://www.enisa.europa.eu/news/enisa-news/dora-enforcement-dec-2026",
    },
    {
        "date": "2026-11-14",
        "regulator": "CERT-EU",
        "country": "EU",
        "type": "Advisory",
        "headline": "CERT-EU November advisory — Russian Sandworm targeting EU payment clearing infrastructure",
        "detail": (
            "CERT-EU issued a November 2026 advisory (TLP:AMBER) on Russian Sandworm (GRU Unit 74455) "
            "activity targeting EU payment clearing and settlement systems. Sandworm has been observed "
            "using a new wiper variant 'AcidPour-EU' in pre-positioning attacks against EU financial "
            "market infrastructure. ESMA and ECB jointly urged financial market infrastructures (FMIs) "
            "to review network segmentation between internet-facing systems and core clearing engines, "
            "and to test incident response plans for a full clearing system outage scenario. "
            "Four EU member state CERTs confirmed related intrusion attempts."
        ),
        "tags": ["Sandworm", "GRU", "CERT-EU", "AcidPour", "EU FMI", "Clearing", "Russia"],
        "severity": "RED",
        "url": "https://cert.europa.eu/publications/threat-intelligence/",
    },
    {
        "date": "2026-10-10",
        "regulator": "ENISA",
        "country": "EU",
        "type": "Annual Threat Landscape",
        "headline": "ENISA Threat Landscape 2026 — ransomware remains #1 threat to EU financial sector",
        "detail": (
            "ENISA published its annual Threat Landscape 2026 report identifying ransomware as the "
            "most significant cyber threat to EU financial services for the fourth consecutive year. "
            "Key findings: 54% increase in ransomware attacks against EU financial institutions; "
            "DDoS attacks against EU banking sector doubled following geopolitical tensions; "
            "AI-generated phishing (spear-phishing at scale) identified as an emerging critical threat. "
            "Report notes DORA has improved incident reporting — ENISA received 847 major ICT incident "
            "reports from EU financial entities in the first 6 months of DORA implementation."
        ),
        "tags": ["ENISA", "Threat Landscape", "Ransomware", "DDoS", "DORA"],
        "severity": "RED",
        "url": "https://www.enisa.europa.eu/publications/enisa-threat-landscape-2026",
    },
    {
        "date": "2026-09-18",
        "regulator": "CERT-EU",
        "country": "EU",
        "type": "Critical Advisory",
        "headline": "CERT-EU — APT29 (Cozy Bear) campaign targeting EU financial institutions and ECB networks",
        "detail": (
            "CERT-EU issued a CRITICAL advisory on an APT29 (Cozy Bear — Russia SVR) campaign "
            "targeting EU financial institutions and infrastructure connected to the European Central "
            "Bank and EBA. Attack vector: spear-phishing of senior finance ministry officials; "
            "exploitation of CVE-2026-2891 (Microsoft Exchange zero-day) for initial access. "
            "CERT-EU coordinating with Europol EC3 and national NCAs. Affected EU member states: "
            "Germany, France, Netherlands, and Belgium. Firms with ECB/EBA connectivity should "
            "urgently review access logs and implement emergency network monitoring."
        ),
        "tags": ["CERT-EU", "APT29", "Cozy Bear", "ECB", "Russia"],
        "severity": "RED",
        "url": "https://cert.europa.eu/publications/threat-intelligence/",
    },
    {
        "date": "2026-09-24",
        "regulator": "BSI",
        "country": "Germany",
        "type": "Warning",
        "headline": "BSI Cyber-Sicherheitswarnung — critical vulnerability in German banking infrastructure",
        "detail": (
            "Germany's BSI issued a Cyber-Sicherheitswarnung (Threat Level RED) on a critical "
            "vulnerability in EBICS (Electronic Banking Internet Communication Standard) client "
            "software used by German banks for secure payment file transfer. Vulnerability allows "
            "man-in-the-middle attacks on EBICS sessions. BaFin and Deutsche Bundesbank issued "
            "joint circular to all German credit institutions. Firms must update EBICS client "
            "software to patched version within 5 business days or implement compensating controls. "
            "BSI estimates 2,400 German financial institutions use affected software."
        ),
        "tags": ["BSI", "EBICS", "Germany", "Banking", "Vulnerability"],
        "severity": "RED",
        "url": "https://www.bsi.bund.de/EN/Themen/Unternehmen-und-Organisationen/Cyber-Sicherheitslage/Cyber-Sicherheitswarnungen/cyber-sicherheitswarnungen_node.html",
    },
    {
        "date": "2026-08-19",
        "regulator": "Europol EC3",
        "country": "EU",
        "type": "Operation",
        "headline": "Europol EC3 Operation BIOS — €40M crypto fraud network dismantled across 12 EU countries",
        "detail": (
            "Europol's European Cybercrime Centre (EC3) coordinated Operation BIOS, dismantling "
            "a €40 million crypto investment fraud network operating across 12 EU member states. "
            "Operation resulted in 68 arrests, seizure of €12M in crypto assets, and takedown of "
            "29 fraudulent investment platforms. The network used AI-generated personas, "
            "deepfake celebrity endorsements, and fake trading platforms to defraud over 4,000 victims. "
            "EC3 has shared typologies with FS-ISAC EU and national financial intelligence units. "
            "AMLA cooperation framework being invoked for asset recovery across borders."
        ),
        "tags": ["Europol EC3", "Crypto Fraud", "Operation BIOS", "AI Deepfake", "EU"],
        "severity": "RED",
        "url": "https://www.europol.europa.eu/media-press/newsroom/news/",
    },
    {
        "date": "2026-07-15",
        "regulator": "ANSSI",
        "country": "France",
        "type": "Threat Advisory",
        "headline": "ANSSI alerte — Russian APT Sandworm targeting French financial sector since Q2 2026",
        "detail": (
            "France's ANSSI (Agence nationale de la sécurité des systèmes d'information) published "
            "an advisory identifying Sandworm (Russian GRU Unit 74455) activity targeting French "
            "financial sector infrastructure since Q2 2026, coinciding with geopolitical tensions. "
            "Techniques: destructive NotPetya-variant malware pre-positioning; targeting network "
            "monitoring systems to blind defenders before destructive payload delivery. "
            "ANSSI urges French financial institutions to implement network segmentation, "
            "review OT/IT boundary controls, and test incident response playbooks for destructive "
            "cyber scenarios within 90 days."
        ),
        "tags": ["ANSSI", "Sandworm", "GRU", "France", "Destructive Malware"],
        "severity": "AMBER",
        "url": "https://www.ssi.gouv.fr/en/publication/",
    },
    {
        "date": "2026-06-24",
        "regulator": "ENISA/DORA NCAs",
        "country": "EU",
        "type": "Regulatory Intelligence",
        "headline": "DORA implementation — 847 major ICT incidents reported in first 6 months, classification gaps found",
        "detail": (
            "ENISA and DORA NCAs published a mid-year assessment of DORA ICT incident reporting "
            "in the first 6 months of implementation. 847 major incidents reported across EU financial "
            "entities — below expected volumes, indicating classification gaps. NCAs identified: "
            "firms under-classifying incidents due to threshold ambiguity; inconsistent use of "
            "initial/intermediate/final reporting timelines; inadequate documentation of third-party "
            "ICT provider involvement. ESMA, EBA, and EIOPA issuing Q&A guidance to address "
            "classification inconsistencies before Q4 2026 supervisory review."
        ),
        "tags": ["DORA", "ICT Incident", "ENISA", "NCA", "Reporting"],
        "severity": "AMBER",
        "url": "https://www.eba.europa.eu/regulation-and-policy/operational-resilience/digital-operational-resilience-act-dora",
    },
]

# =============================================================================
# Combined lookup
# =============================================================================
CYBER_NEWS = {
    "uk":            UK_CYBER_NEWS,
    "north-america": NORTH_AMERICA_CYBER_NEWS,
    "latin-america": LATIN_AMERICA_CYBER_NEWS,
    "asia-pacific":  ASIA_CYBER_NEWS,
    "africa":        AFRICA_CYBER_NEWS,
    "europe":        EUROPE_CYBER_NEWS,
}

CYBER_REGION_META = {
    "uk": {
        "title": "United Kingdom — Cyber Intelligence",
        "bodies": "BoE · PRA · FCA · PSR · OPBAS · HMRC · OFSI · OTSI · CMA · NCA · SFO · JFSC · GFSC-GG · IOMFSA · GFSC-GI | NCSC · FCA/CBEST · ICO · Ofcom · NPSA",
    },
    "north-america": {
        "title": "North America — Cyber Intelligence",
        "bodies": "SEC · CFTC · FRB · OCC · FDIC · CFPB · FINRA · FinCEN · OSFI · CSA · OSC · AMF-QC · FINTRAC | CISA · FBI Cyber · NSA/CNMF · CCCS · CSE",
    },
    "latin-america": {
        "title": "Latin America — Cyber Intelligence",
        "bodies": "BCB · CVM · CMF Chile · SFC Colombia · SBS Peru · SMV-PE · BCRA · CNV-AR · BCU Uruguay · BCP Paraguay · GAFILAT | CERT.br · ANPD · UNAM-CERT",
    },
    "asia-pacific": {
        "title": "Asia-Pacific — Cyber Intelligence",
        "bodies": "JFSA · BOJ · HKMA · SFC HK · FSC-KR · FSS · BOK · PBOC · NFRA · CSRC · FSC-TW · ASIC · APRA · AUSTRAC · RBNZ · FMA NZ | CSA · JPCERT/CC · ASD/ACSC · CNCERT",
    },
    "africa": {
        "title": "Africa — Cyber Intelligence",
        "bodies": "SARB · FSCA · CBN · CBK · BoG · AfDB · CISNA · EASRA · WASRA | ngCERT · CSIRT-SA · KE-CIRT/CC · AFRIPOL",
    },
    "europe": {
        "title": "Europe — Cyber Intelligence",
        "bodies": "ECB/SSM · EBA · ESMA · EIOPA · BaFin · Bundesbank · AMF · ACPR · CONSOB · Bank of Italy · BdE · CNMV · AFM · DNB · CSSF · CBI · FINMA · MFSA · CySEC · MNB | ENISA · CERT-EU · BSI · ANSSI · Europol EC3",
    },
}

# ===========================================================================
# NEW REGIONS — CYBER BODIES
# ===========================================================================

CYBER_BODIES["middle-east"] = [
    {"name": "UAE Cyber Security Council / TRA", "full": "UAE Telecommunications & Digital Government Regulatory Authority", "url": "https://www.csc.gov.ae/en"},
    {"name": "NESA",        "full": "National Electronic Security Authority (UAE)",             "url": "https://nesa.ae/"},
    {"name": "aeCERT",      "full": "UAE Computer Emergency Response Team",                     "url": "https://www.aecert.ae/"},
    {"name": "NCA",         "full": "Saudi National Cybersecurity Authority",                   "url": "https://nca.gov.sa/en"},
    {"name": "CITC",        "full": "Saudi Communications, Space & Technology Commission",      "url": "https://www.cst.gov.sa/en"},
    {"name": "QCERT",       "full": "Qatar Computer Emergency Response Team",                   "url": "https://www.mcit.gov.qa/en/departments/qcert"},
    {"name": "NCSC-IL",     "full": "Israel National Cyber Directorate",                        "url": "https://www.gov.il/en/departments/the-national-cyber-directorate"},
    # ── UAE ──────────────────────────────────────────────────────────────
    {"name": "CBUAE",  "full": "Central Bank of the UAE — banking supervision, payment systems",               "url": "https://www.centralbank.ae/en/"},
    {"name": "SCA",    "full": "Securities and Commodities Authority (UAE) — capital markets",                  "url": "https://www.sca.gov.ae/en/"},
    {"name": "DFSA",   "full": "Dubai Financial Services Authority (DIFC) — DIFC financial services regulation","url": "https://www.dfsa.ae/"},
    {"name": "FSRA",   "full": "Financial Services Regulatory Authority (ADGM) — Abu Dhabi Global Market",    "url": "https://www.adgm.com/fsra"},
    # ── Saudi Arabia ─────────────────────────────────────────────────────
    {"name": "SAMA",   "full": "Saudi Central Bank — banking, insurance, payment systems regulation",         "url": "https://www.sama.gov.sa/en-US/"},
    {"name": "CMA-SA", "full": "Capital Market Authority (Saudi Arabia) — capital markets regulation",        "url": "https://cma.org.sa/en/"},
    # ── Qatar ─────────────────────────────────────────────────────────────
    {"name": "QCB",    "full": "Qatar Central Bank — banking supervision, monetary policy",                   "url": "https://www.qcb.gov.qa/"},
    {"name": "QFMA",   "full": "Qatar Financial Markets Authority — securities markets regulation",            "url": "https://www.qfma.org.qa/"},
    {"name": "QFCRA",  "full": "Qatar Financial Centre Regulatory Authority — QFC financial services",        "url": "https://www.qfcra.com/"},
    # ── Bahrain ───────────────────────────────────────────────────────────
    {"name": "CBB",    "full": "Central Bank of Bahrain — banking, insurance, capital markets (integrated)",  "url": "https://www.cbb.gov.bh/"},
    # ── Kuwait ───────────────────────────────────────────────────────────
    {"name": "CBK-KW", "full": "Central Bank of Kuwait — banking supervision, monetary policy",               "url": "https://www.cbk.gov.kw/en/"},
    {"name": "CMA-KW", "full": "Capital Markets Authority (Kuwait) — securities markets",                     "url": "https://www.cma.gov.kw/en/"},
    # ── Oman ─────────────────────────────────────────────────────────────
    {"name": "CBO",    "full": "Central Bank of Oman — banking supervision, monetary policy",                 "url": "https://www.cbo.gov.om/"},
    {"name": "FSA-OM", "full": "Financial Services Authority (Oman) — capital markets, insurance, pensions",  "url": "https://www.cma.gov.om/"},
    # ── Israel ────────────────────────────────────────────────────────────
    {"name": "BOI",    "full": "Bank of Israel — banking supervision, monetary policy",                       "url": "https://www.boi.org.il/en/"},
    {"name": "ISA",    "full": "Israel Securities Authority — capital markets regulation",                     "url": "https://www.isa.gov.il/en/"},
    {"name": "CMISA",  "full": "Capital Market, Insurance and Savings Authority (Israel) — pension, insurance","url": "https://www.gov.il/en/departments/the-capital-market-insurance-and-savings-authority"},
    # ── Jordan ────────────────────────────────────────────────────────────
    {"name": "CBJ",    "full": "Central Bank of Jordan — banking supervision, monetary policy",               "url": "https://www.cbj.gov.jo/"},
    {"name": "JSC",    "full": "Jordan Securities Commission — capital markets regulation",                   "url": "https://www.jsc.gov.jo/Pages/default.aspx"},
    # ── Lebanon ───────────────────────────────────────────────────────────
    {"name": "BDL",    "full": "Banque du Liban — banking regulation (crisis context)",                       "url": "https://www.bdl.gov.lb/"},
    # ── Turkey ────────────────────────────────────────────────────────────
    {"name": "CBRT",   "full": "Central Bank of the Republic of Türkiye — monetary policy, payment systems",  "url": "https://www.tcmb.gov.tr/wps/wcm/connect/EN/"},
    {"name": "BDDK",   "full": "Banking Regulation and Supervision Agency (Türkiye) — banking supervision",   "url": "https://www.bddk.org.tr/websitesi/english.aspx"},
    {"name": "CMB",    "full": "Capital Markets Board of Türkiye (SPK) — securities markets",                 "url": "https://www.cmb.gov.tr/"},
    # ── Iraq ─────────────────────────────────────────────────────────────
    {"name": "CBI-IQ", "full": "Central Bank of Iraq — banking regulation, monetary policy",                  "url": "https://www.cbi.iq/index.php/"},
    {"name": "ISC",    "full": "Iraq Securities Commission — capital markets regulation",                     "url": "http://www.isc.gov.iq/"},
    # ── Iran ─────────────────────────────────────────────────────────────
    {"name": "CBI-IR", "full": "Central Bank of the Islamic Republic of Iran — banking regulation",           "url": "https://www.cbi.ir/"},
    {"name": "SEO",    "full": "Securities and Exchange Organization (Iran) — capital markets",               "url": "https://www.seo.ir/"},
]

CYBER_BODIES["south-asia"] = [
    {"name": "CERT-In",     "full": "Indian Computer Emergency Response Team",                  "url": "https://www.cert-in.org.in/"},
    {"name": "C3i Hub",     "full": "IIT Kanpur Cybersecurity Centre of Excellence",            "url": "https://c3ihub.org/"},
    {"name": "PakCERT",     "full": "Pakistan CERT (NTC)",                                      "url": "https://www.ntc.net.pk/pakCERT.php"},
    {"name": "BGD e-GOV CIRT", "full": "Bangladesh Computer Incident Response Team",           "url": "https://www.bgdecert.gov.bd/"},
    {"name": "DSCI",        "full": "Data Security Council of India (NASSCOM)",                 "url": "https://www.dsci.in/"},
    # ── India ────────────────────────────────────────────────────────────
    {"name": "RBI",    "full": "Reserve Bank of India — banking regulation, monetary policy, payment systems", "url": "https://www.rbi.org.in/"},
    {"name": "SEBI",   "full": "Securities and Exchange Board of India — capital markets regulation",          "url": "https://www.sebi.gov.in/"},
    {"name": "IFSCA",  "full": "International Financial Services Centres Authority (GIFT City) — IFSC regulation","url": "https://ifsca.gov.in/"},
    # ── Pakistan ─────────────────────────────────────────────────────────
    {"name": "SBP",    "full": "State Bank of Pakistan — banking regulation, monetary policy",                "url": "https://www.sbp.org.pk/"},
    {"name": "SECP",   "full": "Securities and Exchange Commission of Pakistan — capital markets, NBFCs, insurance","url": "https://www.secp.gov.pk/"},
    # ── Bangladesh ───────────────────────────────────────────────────────
    {"name": "BB",     "full": "Bangladesh Bank — central bank, banking supervision",                         "url": "https://www.bb.org.bd/"},
    {"name": "BSEC",   "full": "Bangladesh Securities and Exchange Commission — capital markets",              "url": "https://www.sec.gov.bd/"},
    # ── Sri Lanka ────────────────────────────────────────────────────────
    {"name": "CBSL",   "full": "Central Bank of Sri Lanka — banking supervision, monetary policy",            "url": "https://www.cbsl.gov.lk/en"},
    {"name": "SEC-LK", "full": "Securities and Exchange Commission of Sri Lanka — capital markets",           "url": "https://www.sec.gov.lk/"},
    # ── Nepal ────────────────────────────────────────────────────────────
    {"name": "NRB",    "full": "Nepal Rastra Bank — central bank, banking supervision",                       "url": "https://www.nrb.org.np/"},
    {"name": "SEBON",  "full": "Securities Board of Nepal — capital markets regulation",                      "url": "https://www.sebon.gov.np/"},
    # ── Maldives ─────────────────────────────────────────────────────────
    {"name": "MMA",    "full": "Maldives Monetary Authority — central bank, banking supervision",             "url": "https://www.mma.gov.mv/"},
    {"name": "CMDA",   "full": "Capital Market Development Authority (Maldives) — capital markets",          "url": "https://www.cmda.gov.mv/"},
    # ── Bhutan ───────────────────────────────────────────────────────────
    {"name": "RMA",    "full": "Royal Monetary Authority of Bhutan — central bank, financial regulation",    "url": "https://www.rma.org.bt/"},
]

CYBER_BODIES["southeast-asia"] = [
    {"name": "CSA",         "full": "Cyber Security Agency of Singapore",                       "url": "https://www.csa.gov.sg/"},
    {"name": "ID-SIRTII/CC","full": "Indonesia Security Incident Response Team on Internet Infrastructure", "url": "https://idsirtii.or.id/"},
    {"name": "ThaiCERT",    "full": "Thailand Computer Emergency Response Team (ETDA)",         "url": "https://www.thaicert.or.th/"},
    {"name": "MyCERT",      "full": "Malaysian Computer Emergency Response Team",               "url": "https://www.mycert.org.my/"},
    {"name": "DICT-CIRT",   "full": "Philippines Department of ICT Cyber Incident Response Team","url": "https://www.dict.gov.ph/"},
    # ── Singapore ────────────────────────────────────────────────────────
    {"name": "MAS",    "full": "Monetary Authority of Singapore — integrated financial regulator",             "url": "https://www.mas.gov.sg/"},
    # ── Indonesia ────────────────────────────────────────────────────────
    {"name": "BI",     "full": "Bank Indonesia — central bank, payment systems oversight",                    "url": "https://www.bi.go.id/en/"},
    {"name": "OJK",    "full": "Otoritas Jasa Keuangan (Indonesia) — banking, capital markets, insurance",   "url": "https://www.ojk.go.id/en/"},
    # ── Malaysia ─────────────────────────────────────────────────────────
    {"name": "BNM",    "full": "Bank Negara Malaysia — central bank, banking regulation",                     "url": "https://www.bnm.gov.my/"},
    {"name": "SC-MY",  "full": "Securities Commission Malaysia — capital markets regulation",                 "url": "https://www.sc.com.my/"},
    {"name": "LabuanFSA","full": "Labuan Financial Services Authority — Labuan IBFC offshore financial centre","url": "https://www.labuanfsa.gov.my/"},
    # ── Thailand ─────────────────────────────────────────────────────────
    {"name": "BOT",    "full": "Bank of Thailand — central bank, banking supervision",                        "url": "https://www.bot.or.th/en/"},
    {"name": "SEC-TH", "full": "Securities and Exchange Commission Thailand — capital markets",               "url": "https://www.sec.or.th/EN/"},
    # ── Philippines ──────────────────────────────────────────────────────
    {"name": "BSP",    "full": "Bangko Sentral ng Pilipinas — central bank, banking regulation",              "url": "https://www.bsp.gov.ph/"},
    {"name": "SEC-PH", "full": "Securities and Exchange Commission Philippines — capital markets",            "url": "https://www.sec.gov.ph/"},
    # ── Vietnam ──────────────────────────────────────────────────────────
    {"name": "SBV",    "full": "State Bank of Vietnam — central bank, banking supervision",                   "url": "https://www.sbv.gov.vn/homepage/en/"},
    {"name": "SSC",    "full": "State Securities Commission of Vietnam — capital markets",                    "url": "https://www.ssc.gov.vn/"},
    # ── Cambodia ─────────────────────────────────────────────────────────
    {"name": "NBC",    "full": "National Bank of Cambodia — central bank, banking supervision",               "url": "https://www.nbc.gov.kh/english/"},
    {"name": "SERC",   "full": "Securities and Exchange Regulator of Cambodia — capital markets",             "url": "https://www.serc.gov.kh/"},
    # ── Myanmar ──────────────────────────────────────────────────────────
    {"name": "CBM",    "full": "Central Bank of Myanmar — banking regulation, monetary policy",               "url": "https://www.cbm.gov.mm/"},
    # ── Brunei ───────────────────────────────────────────────────────────
    {"name": "BDCB",   "full": "Brunei Darussalam Central Bank — banking supervision",                        "url": "https://www.bdcb.gov.bn/"},
    # ── Laos ─────────────────────────────────────────────────────────────
    {"name": "BOL",    "full": "Bank of the Lao PDR — central bank, banking supervision",                     "url": "https://www.bol.gov.la/en/"},
]

CYBER_BODIES["eastern-europe"] = [
    {"name": "CERT-UA",     "full": "Ukraine Computer Emergency Response Team",                 "url": "https://cert.gov.ua/"},
    {"name": "BI.ZONE",     "full": "Sberbank Cyber Security Centre (Russia)",                  "url": "https://bi.zone/"},
    {"name": "KZ-CERT",     "full": "Kazakhstan CERT (MTSZI)",                                  "url": "https://www.kz-cert.kz/"},
    {"name": "Europol EC3", "full": "European Cybercrime Centre (liaison)",                     "url": "https://www.europol.europa.eu/about-europol/european-cybercrime-centre-ec3"},
    # ── Poland ───────────────────────────────────────────────────────────
    {"name": "KNF",    "full": "Polish Financial Supervision Authority — banking, capital markets, insurance", "url": "https://www.knf.gov.pl/en/"},
    # ── Czech Republic ────────────────────────────────────────────────────
    {"name": "CNB",    "full": "Czech National Bank — central bank, integrated financial supervisor",          "url": "https://www.cnb.cz/en/"},
    # ── Romania ──────────────────────────────────────────────────────────
    {"name": "BNR",    "full": "National Bank of Romania — banking supervision, monetary policy",              "url": "https://www.bnr.ro/Home.aspx"},
    {"name": "ASF",    "full": "Financial Supervisory Authority (Romania) — insurance, pensions, securities",  "url": "https://www.asfromania.ro/en/"},
    # ── Ukraine ───────────────────────────────────────────────────────────
    {"name": "NBU",    "full": "National Bank of Ukraine — banking supervision, monetary policy",              "url": "https://bank.gov.ua/en/"},
    {"name": "NSSMC",  "full": "National Securities and Stock Market Commission (Ukraine) — capital markets",  "url": "https://www.nssmc.gov.ua/en/"},
    # ── Russia ───────────────────────────────────────────────────────────
    {"name": "CBR",    "full": "Central Bank of the Russian Federation (Bank of Russia) — integrated regulator","url": "https://www.cbr.ru/eng/"},
    # ── Serbia ────────────────────────────────────────────────────────────
    {"name": "NBS",    "full": "National Bank of Serbia — banking supervision, monetary policy",               "url": "https://www.nbs.rs/en/"},
    # ── Albania ───────────────────────────────────────────────────────────
    {"name": "BoA",    "full": "Bank of Albania — central bank, banking supervision",                         "url": "https://www.bankofalbania.org/"},
    {"name": "AFSA-AL","full": "Albanian Financial Supervisory Authority — insurance, securities, pensions",   "url": "https://www.afsa.gov.al/en/"},
    # ── Belarus ───────────────────────────────────────────────────────────
    {"name": "NBRB",   "full": "National Bank of the Republic of Belarus — banking regulation",               "url": "https://www.nbrb.by/engl/"},
    # ── Bosnia & Herzegovina ──────────────────────────────────────────────
    {"name": "CBBH",   "full": "Central Bank of Bosnia and Herzegovina — monetary authority",                  "url": "https://www.cbbh.ba/"},
    # ── Kosovo ────────────────────────────────────────────────────────────
    {"name": "CBK-KS", "full": "Central Bank of the Republic of Kosovo — banking supervision",                "url": "https://bqk-kos.org/?lang=en"},
    # ── Moldova ───────────────────────────────────────────────────────────
    {"name": "NBM",    "full": "National Bank of Moldova — banking supervision, monetary policy",             "url": "https://www.bnm.md/en/"},
    {"name": "CNPF",   "full": "National Commission for Financial Markets (Moldova) — non-bank financial",   "url": "https://www.cnpf.md/en/"},
    # ── Montenegro ───────────────────────────────────────────────────────
    {"name": "CBCG",   "full": "Central Bank of Montenegro — banking supervision",                            "url": "https://www.cbcg.me/en/"},
    # ── North Macedonia ───────────────────────────────────────────────────
    {"name": "NBRNM",  "full": "National Bank of the Republic of North Macedonia — banking supervision",      "url": "https://www.nbrm.mk/"},
    # ── Slovakia ─────────────────────────────────────────────────────────
    {"name": "NBS-SK", "full": "National Bank of Slovakia — integrated financial supervisor",                 "url": "https://nbs.sk/en/"},
]

CYBER_BODIES["nordic-baltic"] = [
    {"name": "NCSC-NO",     "full": "Norwegian National Cyber Security Centre",                 "url": "https://www.nsm.no/ncsc-no/"},
    {"name": "NCSC-SE",     "full": "Swedish National Cyber Security Centre (SÄPO/MUST)",       "url": "https://www.ncsc.se/"},
    {"name": "NCSC-FI",     "full": "Finnish National Cyber Security Centre (Traficom)",        "url": "https://www.kyberturvallisuuskeskus.fi/en/"},
    {"name": "CERT-EE",     "full": "Estonian Information System Authority",                    "url": "https://www.ria.ee/en/cyber-security/cert-ee.html"},
    {"name": "CERT-LV",     "full": "CERT Latvia",                                              "url": "https://www.cert.lv/en"},
    {"name": "CERT-LT / NKSC", "full": "National Cyber Security Centre of Lithuania",          "url": "https://www.nksc.lt/en/"},
    # ── Norway ───────────────────────────────────────────────────────────
    {"name": "Finanstilsynet-NO","full": "Financial Supervisory Authority of Norway — banking, insurance, securities","url": "https://www.finanstilsynet.no/en/"},
    # ── Denmark ──────────────────────────────────────────────────────────
    {"name": "Finanstilsynet-DK","full": "Danish Financial Supervisory Authority — banking, securities, insurance","url": "https://www.finanstilsynet.dk/en/"},
    # ── Sweden ───────────────────────────────────────────────────────────
    {"name": "FI",     "full": "Finansinspektionen (Sweden) — banking, insurance, securities regulation",    "url": "https://www.fi.se/en/"},
    # ── Finland ──────────────────────────────────────────────────────────
    {"name": "Fin-FSA","full": "Finnish Financial Supervisory Authority (Finanssivalvonta) — banking, insurance, securities","url": "https://www.finanssivalvonta.fi/en/"},
    # ── Iceland ──────────────────────────────────────────────────────────
    {"name": "CB-IS",  "full": "Central Bank of Iceland (Seðlabanki Íslands) — banking supervision, monetary policy","url": "https://www.cb.is/"},
    # ── Estonia ──────────────────────────────────────────────────────────
    {"name": "Finantsinspektsioon","full": "Estonian Financial Supervision and Resolution Authority — banking, insurance, securities","url": "https://www.fi.ee/en"},
    # ── Latvia ───────────────────────────────────────────────────────────
    {"name": "Latvijas Banka","full": "Bank of Latvia / Latvijas Banka — central bank, financial stability supervisor","url": "https://www.bank.lv/en/"},
    # ── Lithuania ────────────────────────────────────────────────────────
    {"name": "Lietuvos bankas","full": "Bank of Lithuania (Lietuvos bankas) — central bank, integrated financial supervisor","url": "https://www.lb.lt/en/"},
]

CYBER_BODIES["caribbean"] = [
    {"name": "EC-CERT",     "full": "Eastern Caribbean CERT (OECS)",                            "url": "https://www.oecs.org/"},
    {"name": "CIRT-TT",     "full": "Trinidad and Tobago CSIRT",                                "url": "https://www.ttcsirt.org/"},
    {"name": "JPCSA",       "full": "Jamaica Cyber Incident Response (MICAF)",                  "url": "https://micaf.gov.jm/cyber-security"},
    {"name": "OAS/CICTE",   "full": "OAS Cybersecurity Programme (Americas)",                   "url": "https://www.oas.org/en/sms/cicte/"},
    # ── Regional (OECS) ───────────────────────────────────────────────────
    {"name": "ECCB",   "full": "Eastern Caribbean Central Bank — monetary union central bank (8 OECS member states)","url": "https://www.eccb-centralbank.org/"},
    {"name": "ECSRC",  "full": "Eastern Caribbean Securities Regulatory Commission — OECS securities markets","url": "https://www.ecsrc.com/"},
    # ── Cayman Islands ────────────────────────────────────────────────────
    {"name": "CIMA",   "full": "Cayman Islands Monetary Authority — banking, insurance, securities, VASP regulation","url": "https://www.cima.ky/"},
    # ── Bermuda ───────────────────────────────────────────────────────────
    {"name": "BMA",    "full": "Bermuda Monetary Authority — banking, insurance, investment business, digital assets","url": "https://www.bma.bm/"},
    # ── Bahamas ───────────────────────────────────────────────────────────
    {"name": "Central Bank of The Bahamas","full": "Central Bank of The Bahamas — banking supervision",      "url": "https://www.centralbankbahamas.com/"},
    {"name": "SCB",    "full": "Securities Commission of The Bahamas — capital markets & VASP regulation",   "url": "https://www.scb.gov.bs/"},
    # ── BVI ───────────────────────────────────────────────────────────────
    {"name": "BVIFSC", "full": "British Virgin Islands Financial Services Commission — banking, funds, insurance","url": "https://www.bvifsc.vg/"},
    # ── Jamaica ───────────────────────────────────────────────────────────
    {"name": "BOJ",    "full": "Bank of Jamaica — central bank, banking supervision",                         "url": "https://boj.org.jm/"},
    {"name": "FSC-JA", "full": "Financial Services Commission (Jamaica) — securities, insurance, pensions",   "url": "https://www.fscjamaica.org/"},
    # ── Trinidad & Tobago ─────────────────────────────────────────────────
    {"name": "CBTT",   "full": "Central Bank of Trinidad and Tobago — banking supervision, monetary policy",  "url": "https://www.central-bank.org.tt/"},
    {"name": "TTSEC",  "full": "Trinidad and Tobago Securities and Exchange Commission — capital markets",    "url": "https://www.ttsec.org.tt/"},
    # ── Barbados ─────────────────────────────────────────────────────────
    {"name": "CBB-BD", "full": "Central Bank of Barbados — banking supervision",                              "url": "https://www.centralbank.org.bb/"},
    # ── Aruba ────────────────────────────────────────────────────────────
    {"name": "CBA-AW", "full": "Central Bank of Aruba — banking & insurance supervision",                    "url": "https://www.cba.aw/"},
    # ── Curacao & Sint Maarten ────────────────────────────────────────────
    {"name": "CBCS",   "full": "Central Bank of Curaçao and Sint Maarten — banking & insurance supervision", "url": "https://www.centralbank.cw/"},
    # ── Dominican Republic ────────────────────────────────────────────────
    {"name": "SIMV",   "full": "Superintendency of the Securities Market (Dominican Republic)",               "url": "https://www.simv.gob.do/"},
    # ── Turks & Caicos ────────────────────────────────────────────────────
    {"name": "TCIFSC", "full": "Turks and Caicos Islands Financial Services Commission — financial services regulation","url": "https://www.tcifsc.tc/"},
]

CYBER_BODIES["oceania"] = [
    {"name": "ASD/ACSC",    "full": "Australian Signals Directorate / Cyber Security Centre",   "url": "https://www.cyber.gov.au/"},
    {"name": "CERT NZ",     "full": "New Zealand Computer Emergency Response Team",             "url": "https://www.cert.govt.nz/"},
    {"name": "GCSB",        "full": "New Zealand Government Communications Security Bureau",    "url": "https://www.gcsb.govt.nz/"},
    {"name": "AFP Cyber",   "full": "Australian Federal Police Cybercrime Operations",          "url": "https://www.afp.gov.au/what-we-do/crime-types/cyber-crime"},
    {"name": "PIFSC",       "full": "Pacific Islands Financial Supervision Commission",         "url": "https://www.pifsc.org/"},
    # ── Australia ────────────────────────────────────────────────────────
    {"name": "ASIC",   "full": "Australian Securities and Investments Commission — market conduct & licensing","url": "https://asic.gov.au/"},
    {"name": "APRA",   "full": "Australian Prudential Regulation Authority — banks, insurers, super funds",   "url": "https://www.apra.gov.au/"},
    {"name": "RBA",    "full": "Reserve Bank of Australia — monetary policy, payments system oversight",      "url": "https://www.rba.gov.au/"},
    {"name": "AUSTRAC","full": "Australian Transaction Reports and Analysis Centre — AML/CTF FIU",             "url": "https://www.austrac.gov.au/"},
    # ── New Zealand ──────────────────────────────────────────────────────
    {"name": "RBNZ",   "full": "Reserve Bank of New Zealand — central bank, banking supervision",             "url": "https://www.rbnz.govt.nz/"},
    {"name": "FMA-NZ", "full": "Financial Markets Authority (New Zealand) — securities markets conduct",      "url": "https://www.fma.govt.nz/"},
]

# ===========================================================================
# NEW REGIONS — CYBER NEWS
# ===========================================================================

MIDDLE_EAST_CYBER_NEWS = [
    {
        "date": "2026-11-14",
        "regulator": "NCA (Saudi Arabia)",
        "country": "Saudi Arabia",
        "type": "APT / State-Sponsored Threat",
        "headline": "NCA attributes destructive wiper malware campaign against Saudi financial sector to Iranian APT-34",
        "detail": (
            "Saudi Arabia's National Cybersecurity Authority has issued a threat intelligence advisory "
            "attributing a wiper malware campaign targeting three Saudi commercial banks to Iranian APT-34 "
            "(OilRig). The campaign used spear-phishing emails impersonating SAMA regulatory communications "
            "to deliver the payload. SAMA has instructed all licensed banks to implement emergency email "
            "authentication controls (DMARC enforcement) and conduct immediate endpoint scans."
        ),
        "tags": ["APT", "Wiper Malware", "Iran", "Financial Sector", "SAMA"],
        "severity": "RED",
        "url": "https://nca.gov.sa/en/threats",
    },
    {
        "date": "2026-10-22",
        "regulator": "CBUAE",
        "country": "UAE",
        "type": "Regulatory — Cyber Obligation",
        "headline": "CBUAE issues Cyber Resilience Regulation mandating 4-hour incident notification for Tier 1 banks",
        "detail": (
            "The Central Bank of the UAE has enacted binding Cyber Resilience Regulations requiring all "
            "Category A licensed banks and payment firms to notify CBUAE within four hours of a material "
            "cyber incident affecting customer data or payment systems. The regulation aligns with DORA "
            "Article 19 notification timelines. Banks must maintain a dedicated 24/7 Cyber Incident "
            "Hotline registered with CBUAE."
        ),
        "tags": ["Operational Resilience", "Incident Notification", "DORA-aligned", "Banking"],
        "severity": "AMBER",
        "url": "https://www.centralbank.ae/en/regulatory-and-supervisory-framework",
    },
    {
        "date": "2026-09-18",
        "regulator": "DFSA",
        "country": "UAE (DIFC)",
        "type": "Cyber Governance",
        "headline": "DFSA publishes Technology Risk Module mandating annual TLPT for systemically important firms",
        "detail": (
            "The Dubai Financial Services Authority has introduced a new Technology Risk Module (TRM) into "
            "the DFSA Rulebook, requiring all systemically important firms to conduct Threat-Led Penetration "
            "Testing annually using CBEST or TIBER-EU methodology. Firms with assets exceeding USD 10 "
            "billion must use DFSA-accredited testing firms. The TRM also introduces binding cloud "
            "outsourcing notification requirements with a 20-business-day pre-implementation notice period."
        ),
        "tags": ["TLPT", "Technology Risk", "Operational Resilience", "Cloud", "CBEST"],
        "severity": "AMBER",
        "url": "https://www.dfsa.ae/rules-and-materials/rulebooks/ter",
    },
    {
        "date": "2026-07-09",
        "regulator": "NCSC-IL",
        "country": "Israel",
        "type": "Ransomware / Geopolitical",
        "headline": "NCSC-IL warns Israeli banks of coordinated DDoS and ransomware campaigns linked to geopolitical escalation",
        "detail": (
            "Israel's National Cyber Directorate has issued a critical advisory warning the financial "
            "sector of coordinated multi-vector cyber attacks including DDoS and ransomware deployment "
            "timed to geopolitical events. Three Israeli fintech firms experienced service disruption. "
            "NCSC-IL has activated its Financial Sector Cyber Coordination Protocol, requiring mandatory "
            "daily threat indicator sharing with the Bank of Israel's operational resilience unit."
        ),
        "tags": ["Ransomware", "DDoS", "Geopolitical Risk", "Critical Infrastructure"],
        "severity": "RED",
        "url": "https://www.gov.il/en/departments/the-national-cyber-directorate",
    },
]

SOUTH_ASIA_CYBER_NEWS = [
    {
        "date": "2026-11-08",
        "regulator": "CERT-In / RBI",
        "country": "India",
        "type": "Regulatory — Mandatory Reporting",
        "headline": "CERT-In 6-hour breach reporting rule extended to payment aggregators and NBFCs",
        "detail": (
            "India's CERT-In has extended its mandatory 6-hour cyber incident reporting obligation to cover "
            "all SEBI-registered intermediaries, NBFCs with assets exceeding INR 1,000 crore, and licensed "
            "payment aggregators. The extension follows a 2025 review identifying significant underreporting "
            "in the fintech segment. RBI has aligned its own breach notification circular to match the "
            "CERT-In timeline."
        ),
        "tags": ["Breach Reporting", "CERT-In", "NBFC", "Fintech", "Regulatory"],
        "severity": "RED",
        "url": "https://www.cert-in.org.in/",
    },
    {
        "date": "2026-10-14",
        "regulator": "RBI",
        "country": "India",
        "type": "Cyber Governance",
        "headline": "RBI Master Direction on IT Governance mandates zero-trust architecture roadmap for all scheduled banks",
        "detail": (
            "The Reserve Bank of India's updated Master Direction on IT Governance and Risk requires all "
            "Scheduled Commercial Banks to submit board-approved Zero Trust Architecture roadmaps by "
            "June 2027. The direction follows findings from the 2026 Annual RBI Cyber Security Assessment "
            "that 60% of banks continued to rely on perimeter-based security models. Banks must achieve "
            "measurable micro-segmentation milestones annually."
        ),
        "tags": ["Zero Trust", "IT Governance", "RBI", "Banking", "Architecture"],
        "severity": "AMBER",
        "url": "https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx",
    },
    {
        "date": "2026-08-21",
        "regulator": "Bangladesh Bank",
        "country": "Bangladesh",
        "type": "SWIFT / Financial Crime",
        "headline": "Bangladesh Bank SWIFT system targeted by APT actor — USD 12M fraudulent transfer attempt blocked",
        "detail": (
            "Bangladesh Bank has disclosed that its SWIFT messaging infrastructure was targeted by an APT "
            "actor using credentials harvested through a supply chain compromise of a third-party SWIFT "
            "service bureau. The attempted transfer of USD 12 million to Southeast Asian intermediary "
            "accounts was blocked by SWIFT's Payment Controls Service. The incident echoes the 2016 "
            "Bangladesh Bank cyber heist and has prompted SWIFT to issue emergency CSP customer advisories."
        ),
        "tags": ["SWIFT", "APT", "Supply Chain", "Financial Crime", "Payment Fraud"],
        "severity": "RED",
        "url": "https://www.bb.org.bd/",
    },
    {
        "date": "2026-06-18",
        "regulator": "SBP",
        "country": "Pakistan",
        "type": "Mobile Banking Fraud",
        "headline": "SBP issues emergency directive on SIM-swap fraud targeting Raast instant payment system users",
        "detail": (
            "State Bank of Pakistan has issued an emergency directive requiring all banks offering Raast "
            "instant payment services to implement SIM-swap verification checks before processing transfers "
            "above PKR 25,000. The directive follows a surge in SIM-swap fraud exploiting mobile number "
            "portability weaknesses, with reported losses exceeding PKR 2.3 billion across the sector "
            "in Q2 2026. Banks must deploy real-time SIM age verification APIs within 90 days."
        ),
        "tags": ["SIM Swap", "Mobile Banking", "Payment Fraud", "Raast", "Consumer Protection"],
        "severity": "AMBER",
        "url": "https://www.sbp.org.pk/",
    },
]

SOUTHEAST_ASIA_CYBER_NEWS = [
    {
        "date": "2026-11-19",
        "regulator": "CSA / MAS",
        "country": "Singapore",
        "type": "APT / Financial Sector",
        "headline": "CSA and MAS issue joint advisory on APT-UNC3524 targeting Singapore private banking platforms",
        "detail": (
            "Singapore's Cyber Security Agency and MAS have issued a joint intelligence advisory identifying "
            "persistent intrusion activity by APT-UNC3524 targeting wealth management platforms of Singapore "
            "private banks. The threat actor employs living-off-the-land techniques using legitimate remote "
            "management tools to avoid detection. MAS has invoked its Technology and Cyber Risk Notice "
            "requiring all affected firm segments to conduct immediate compromise assessments."
        ),
        "tags": ["APT", "Wealth Management", "Private Banking", "Nation-State", "CSA", "MAS"],
        "severity": "RED",
        "url": "https://www.csa.gov.sg/resources/advisories",
    },
    {
        "date": "2026-10-07",
        "regulator": "OJK",
        "country": "Indonesia",
        "type": "Data Breach / Regulatory",
        "headline": "OJK mandates post-breach audit following exposure of 15 million customer records at Indonesian state bank",
        "detail": (
            "Indonesia's OJK has ordered a mandatory independent cyber audit of a state-owned bank "
            "following a data breach exposing 15 million customer records including identity numbers and "
            "account balances on a darknet forum. The breach was attributed to an unpatched API "
            "vulnerability in the bank's mobile banking backend. OJK has introduced emergency data breach "
            "notification requirements pending passage of the Personal Data Protection Law secondary regulations."
        ),
        "tags": ["Data Breach", "API Security", "Personal Data", "OJK", "Regulatory Action"],
        "severity": "RED",
        "url": "https://www.ojk.go.id/en/berita-dan-kegiatan/siaran-pers",
    },
    {
        "date": "2026-09-11",
        "regulator": "BNM",
        "country": "Malaysia",
        "type": "Cyber Governance",
        "headline": "BNM RMiT Policy revised to require annual cyber resilience assessments mapped to NIST CSF 2.0",
        "detail": (
            "Bank Negara Malaysia has revised its Risk Management in Technology (RMiT) Policy Document to "
            "require all licensed financial institutions to conduct annual cyber resilience assessments mapped "
            "explicitly to NIST Cybersecurity Framework version 2.0. Assessment results must be presented "
            "to the Board Risk Committee and submitted as a structured report to BNM by 31 March each year. "
            "Third-party assessors must be pre-approved by BNM."
        ),
        "tags": ["RMiT", "NIST CSF 2.0", "Cyber Governance", "BNM", "Board Oversight"],
        "severity": "AMBER",
        "url": "https://www.bnm.gov.my/policy-documents",
    },
]

EASTERN_EUROPE_CYBER_NEWS = [
    {
        "date": "2026-11-21",
        "regulator": "CERT-UA / NATO CCDCOE",
        "country": "Ukraine",
        "type": "Wartime APT / Critical Infrastructure",
        "headline": "CERT-UA tracks Sandworm (APT44) destructive campaign against Ukrainian banking SWIFT infrastructure",
        "detail": (
            "Ukraine's CERT-UA has published technical indicators attributing a destructive campaign "
            "targeting Ukrainian commercial bank SWIFT operator workstations to Sandworm (APT44, GRU Unit "
            "74455). The campaign deployed a new AcidRain wiper variant targeting network-attached storage "
            "used as SWIFT transaction archives. CERT-UA and NATO CCDCOE have shared indicators with "
            "Five Eyes partners and all SWIFT Customer Security Programme members."
        ),
        "tags": ["Sandworm", "APT44", "SWIFT", "Wiper", "GRU", "Wartime Cyber", "Ukraine"],
        "severity": "RED",
        "url": "https://cert.gov.ua/",
    },
    {
        "date": "2026-10-15",
        "regulator": "AFSA / KZ-CERT",
        "country": "Kazakhstan",
        "type": "Ransomware",
        "headline": "LockBit 4.0 affiliate campaign targets two Kazakhstani commercial banks — AFSA activates incident protocol",
        "detail": (
            "Kazakhstan's AFSA has activated its financial sector cyber incident protocol following confirmed "
            "ransomware attacks against two Kazakhstani commercial banks by a LockBit 4.0 affiliate. "
            "Customer-facing services were disrupted for approximately 36 hours. AFSA has mandated all "
            "licensed banks to validate offline backup integrity and test restoration procedures within "
            "30 days. KZ-CERT has shared decryption intelligence with allied CERTs."
        ),
        "tags": ["LockBit", "Ransomware", "Kazakhstan", "Banking", "Incident Response"],
        "severity": "RED",
        "url": "https://www.kz-cert.kz/",
    },
    {
        "date": "2026-08-04",
        "regulator": "CBR",
        "country": "Russia",
        "type": "Financial Crime / Cyber",
        "headline": "Central Bank of Russia reports surge in social engineering fraud targeting retail payment apps post-sanctions",
        "detail": (
            "The Bank of Russia's FinCERT unit has reported a 340% year-on-year increase in social "
            "engineering fraud exploiting the absence of international verification services following "
            "sanctions-related disconnections. Attackers exploit gaps in real-time cross-border transaction "
            "screening. CBR has mandated enhanced behavioural analytics for retail payment authentication."
        ),
        "tags": ["Social Engineering", "Payment Fraud", "Sanctions Impact", "FinCERT", "Russia"],
        "severity": "AMBER",
        "url": "https://www.cbr.ru/eng/",
    },
]

NORDIC_BALTIC_CYBER_NEWS = [
    {
        "date": "2026-11-13",
        "regulator": "NCSC-NO / Finanstilsynet",
        "country": "Norway",
        "type": "DORA / Regulatory",
        "headline": "Norway's Finanstilsynet issues first DORA-equivalent TLPT findings — four major banks require remediation",
        "detail": (
            "Norway's Financial Supervisory Authority has published thematic findings from its inaugural "
            "cycle of DORA-aligned Threat-Led Penetration Testing across the eight largest Norwegian banks. "
            "Four institutions received findings requiring remediation, including inadequate detection "
            "capabilities in core banking API layers and gaps in cloud security posture for Azure-hosted "
            "workloads. Finanstilsynet has set a 90-day remediation window with mandatory re-test."
        ),
        "tags": ["DORA", "TLPT", "Banking", "Cloud Security", "Norway"],
        "severity": "AMBER",
        "url": "https://www.finanstilsynet.no/en/",
    },
    {
        "date": "2026-10-28",
        "regulator": "NCSC-SE / FI",
        "country": "Sweden",
        "type": "APT / State-Sponsored",
        "headline": "Sweden NCSC attributes intrusion campaign against Riksbank and pension funds to Russian APT-29",
        "detail": (
            "Sweden's National Cyber Security Centre has attributed a persistent intrusion campaign to a "
            "Russian SVR-affiliated threat actor (Cozy Bear / APT29) targeting Sveriges Riksbank and three "
            "pension fund administrators. The campaign used OAuth token theft via Microsoft 365 to establish "
            "persistent access. FI has issued an emergency bulletin requiring all asset managers to audit "
            "Microsoft 365 conditional access policies."
        ),
        "tags": ["APT29", "SVR", "Russia", "OAuth", "Pension Funds", "Microsoft 365"],
        "severity": "RED",
        "url": "https://www.ncsc.se/",
    },
    {
        "date": "2026-09-05",
        "regulator": "CERT-EE / Finantsinspektsioon",
        "country": "Estonia",
        "type": "AI-Enabled Fraud",
        "headline": "Estonian CERT-EE warns of AI-generated deepfake fraud targeting e-banking authentication in Baltic states",
        "detail": (
            "Estonia's RIA/CERT-EE has issued a cross-Baltic advisory on a surge in deepfake video calls "
            "impersonating bank executives and customers to defeat video-KYC re-authentication procedures. "
            "The threat actor uses commercially available AI voice and video synthesis tools to generate "
            "real-time synthetic media during calls. Baltic supervisors have jointly recommended that banks "
            "implement liveness detection challenges and step-up authentication for high-value transaction authorisations."
        ),
        "tags": ["Deepfake", "AI Fraud", "Video KYC", "Authentication", "Baltic States"],
        "severity": "RED",
        "url": "https://www.ria.ee/en/cyber-security/cert-ee.html",
    },
    {
        "date": "2026-07-16",
        "regulator": "NCSC-FI / FIN-FSA",
        "country": "Finland",
        "type": "Ransomware",
        "headline": "Finnish financial sector targeted in Cl0p ransomware campaign exploiting managed file transfer vulnerabilities",
        "detail": (
            "Finland's NCSC has confirmed that three Finnish financial institutions were affected by a "
            "Cl0p ransomware affiliate campaign exploiting zero-day vulnerabilities in a secure managed "
            "file transfer solution used for interbank settlement document exchange. Data was exfiltrated "
            "but not encrypted. FIN-FSA has mandated all licensed entities to audit managed file transfer "
            "solutions for similar supply chain exposure and report findings within 15 business days."
        ),
        "tags": ["Cl0p", "Ransomware", "MFT", "Supply Chain", "Zero-Day", "Finland"],
        "severity": "AMBER",
        "url": "https://www.kyberturvallisuuskeskus.fi/en/",
    },
]

CARIBBEAN_CYBER_NEWS = [
    {
        "date": "2026-11-06",
        "regulator": "BMA",
        "country": "Bermuda",
        "type": "Ransomware / Insurance Sector",
        "headline": "BMA activates cyber incident protocol after ransomware attack disrupts Bermuda reinsurance market data exchange",
        "detail": (
            "The Bermuda Monetary Authority has activated its Cyber Incident Response Protocol following "
            "a ransomware attack on a centralised reinsurance market data exchange platform used by 23 "
            "BMA-licensed (re)insurers. The attack disrupted premium settlement and claims data exchange "
            "for 72 hours. BMA has required all affected entities to file Material Cyber Incident reports "
            "and conduct post-incident forensic reviews."
        ),
        "tags": ["Ransomware", "Reinsurance", "Market Infrastructure", "BMA", "Bermuda"],
        "severity": "RED",
        "url": "https://www.bma.bm/",
    },
    {
        "date": "2026-10-20",
        "regulator": "CIMA",
        "country": "Cayman Islands",
        "type": "Crypto / Smart Contract Exploit",
        "headline": "CIMA-licensed DeFi protocol exploited for USD 48M via oracle manipulation attack",
        "detail": (
            "The Cayman Islands Monetary Authority has opened a formal enforcement investigation into a "
            "Cayman-registered DeFi protocol after a smart contract oracle manipulation attack resulted "
            "in USD 48 million in customer losses. CIMA is assessing whether the protocol's AML/CFT "
            "obligations were met and whether the exploit constitutes a notifiable cyber incident under "
            "the VASP Regulations 2026."
        ),
        "tags": ["DeFi", "Oracle Manipulation", "Smart Contract", "Crypto", "VASP", "Cayman"],
        "severity": "RED",
        "url": "https://www.cima.ky/",
    },
    {
        "date": "2026-08-12",
        "regulator": "CIRT-TT / CBTT",
        "country": "Trinidad & Tobago",
        "type": "BEC / Financial Crime",
        "headline": "Trinidad CIRT-TT reports surge in Business Email Compromise targeting Caribbean correspondent banking",
        "detail": (
            "Trinidad and Tobago's national CIRT has reported a 280% increase in Business Email Compromise "
            "attacks targeting Caribbean banks' correspondent banking email workflows. Attackers intercept "
            "payment instruction emails and substitute beneficiary account details, with average losses of "
            "USD 340,000 per incident. CBTT has issued guidance requiring dual-channel beneficiary "
            "verification for all international wire transfers above TTD 100,000."
        ),
        "tags": ["BEC", "Correspondent Banking", "Wire Fraud", "Email Security", "Caribbean"],
        "severity": "AMBER",
        "url": "https://www.ttcsirt.org/",
    },
]

OCEANIA_CYBER_NEWS = [
    {
        "date": "2026-11-25",
        "regulator": "ASD/ACSC",
        "country": "Australia",
        "type": "Critical Infrastructure / Legislative",
        "headline": "ACSC activates Critical Infrastructure Act powers requiring 12-hour incident notification from Australian banks",
        "detail": (
            "Australia's ASD/ACSC has invoked its powers under the Security of Critical Infrastructure "
            "Act 2022 to mandate 12-hour cyber incident notification from all Big Four banks and "
            "systemically important financial market infrastructures following intelligence about a "
            "credible nation-state threat campaign targeting payment clearing systems. ACSC is sharing "
            "threat indicators in real time through the Cyber Threat Intelligence Sharing platform."
        ),
        "tags": ["Critical Infrastructure Act", "ACSC", "12-Hour Notification", "Nation-State", "Banking"],
        "severity": "RED",
        "url": "https://www.cyber.gov.au/",
    },
    {
        "date": "2026-10-09",
        "regulator": "APRA",
        "country": "Australia",
        "type": "CPS 234 / Governance",
        "headline": "APRA CPS 234 thematic review finds 40% of non-major banks have material third-party ICT control gaps",
        "detail": (
            "APRA's thematic review of CPS 234 (Information Security) compliance among Tier 2 and Tier 3 "
            "authorised deposit-taking institutions found that 40% had material gaps in their assessment "
            "of third-party ICT provider security capabilities. Common deficiencies included accepting "
            "vendor SOC 2 reports older than 12 months and failure to test third-party incident response "
            "integration. APRA has issued targeted remediation letters."
        ),
        "tags": ["CPS 234", "Third-Party Risk", "ICT Security", "APRA", "ADI"],
        "severity": "AMBER",
        "url": "https://www.apra.gov.au/prudential-standards",
    },
    {
        "date": "2026-09-23",
        "regulator": "GCSB / RBNZ",
        "country": "New Zealand",
        "type": "APT / Financial Sector",
        "headline": "GCSB attributes intrusion into NZ registered bank to Chinese state-sponsored APT-40",
        "detail": (
            "New Zealand's GCSB has publicly attributed a persistent intrusion into a New Zealand-registered "
            "bank's corporate network to APT-40 (a Chinese state-sponsored actor). The actor maintained "
            "access for approximately four months, exfiltrating corporate strategy documents and "
            "correspondent banking relationship data. RBNZ has issued a supervisory directive requiring "
            "all registered banks to review network detection and response capabilities."
        ),
        "tags": ["APT-40", "China", "Nation-State", "New Zealand", "Banking", "GCSB"],
        "severity": "RED",
        "url": "https://www.gcsb.govt.nz/",
    },
    {
        "date": "2026-07-30",
        "regulator": "AUSTRAC",
        "country": "Australia",
        "type": "AI-Enabled Financial Crime",
        "headline": "AUSTRAC typology report identifies AI-generated synthetic identity fraud as fastest-growing AML-cyber threat",
        "detail": (
            "AUSTRAC has published a financial intelligence typology report on AI-enabled synthetic identity "
            "fraud, identifying cases where generative AI tools are used to create entirely fictitious "
            "identities with consistent digital footprints across social media, credit reference, and "
            "document databases. The report notes that conventional CDD processes fail to detect synthetic "
            "identities at a rate of approximately 23% in tested scenarios. AUSTRAC recommends biometric "
            "liveness detection as a countermeasure."
        ),
        "tags": ["Synthetic Identity", "AI Fraud", "AML", "Typology", "AUSTRAC", "GenAI"],
        "severity": "AMBER",
        "url": "https://www.austrac.gov.au/business/how-comply-and-report/guidance-and-education/financial-crime-guides",
    },
]

# ---------------------------------------------------------------------------
# UPDATE COMBINED LOOKUP DICTS — CYBER
# ---------------------------------------------------------------------------

CYBER_NEWS["middle-east"]    = MIDDLE_EAST_CYBER_NEWS
CYBER_NEWS["south-asia"]     = SOUTH_ASIA_CYBER_NEWS
CYBER_NEWS["southeast-asia"] = SOUTHEAST_ASIA_CYBER_NEWS
CYBER_NEWS["eastern-europe"] = EASTERN_EUROPE_CYBER_NEWS
CYBER_NEWS["nordic-baltic"]  = NORDIC_BALTIC_CYBER_NEWS
CYBER_NEWS["caribbean"]      = CARIBBEAN_CYBER_NEWS
CYBER_NEWS["oceania"]        = OCEANIA_CYBER_NEWS

CYBER_REGION_META["middle-east"] = {
    "title": "Middle East & North Africa — Cyber Intelligence",
    "bodies": "CBUAE · SCA · DFSA · FSRA · SAMA · CMA-SA · QCB · QFCRA · CBB · CBK-KW · CMA-KW · CBO · BOI · ISA · CBJ · BDL · CBRT · BDDK · CMB Turkey · QCB Qatar | UAECTRA · NESA · aeCERT · NCA Saudi · QCERT · NCSC-IL · MENAFATF",
}
CYBER_REGION_META["south-asia"] = {
    "title": "South Asia — Cyber Intelligence",
    "bodies": "RBI · SEBI · IFSCA · SBP · SECP · BB · BSEC · CBSL · SEC-LK · NRB Nepal · SEBON · MMA · CMDA · RMA Bhutan | CERT-In · C3i Hub · PakCERT · BGD e-GOV CIRT",
}
CYBER_REGION_META["southeast-asia"] = {
    "title": "Southeast Asia — Cyber Intelligence",
    "bodies": "MAS · BI · OJK · BNM · SC-MY · Labuan FSA · BOT · SEC-TH · BSP · SEC-PH · SBV · SSC Vietnam · NBC Cambodia · CBM Myanmar · BDCB Brunei · BOL Laos | CSA · MyCERT · ID-SIRTII/CC · ThaiCERT · DICT-CIRT",
}
CYBER_REGION_META["eastern-europe"] = {
    "title": "Eastern Europe & Central Asia — Cyber Intelligence",
    "bodies": "KNF · CNB Czech · BNR · ASF Romania · NBU · NSSMC · CBR Russia · NBS Serbia · BoA Albania · AFSA-AL · NBRB Belarus · CBBH · CBK-KS · NBM Moldova · CNPF · CBCG · NBRNM · NBS-SK | CERT-UA · BI.ZONE · KZ-CERT · Europol EC3",
}
CYBER_REGION_META["nordic-baltic"] = {
    "title": "Nordic & Baltic States — Cyber Intelligence",
    "bodies": "Finanstilsynet-NO · Finanstilsynet-DK · FI Sweden · Fin-FSA Finland · CB Iceland · Finantsinspektsioon EE · Latvijas Banka · Lietuvos bankas | NCSC-NO · NCSC-SE · NCSC-FI · CERT-EE · CERT-LV · CERT-LT",
}
CYBER_REGION_META["caribbean"] = {
    "title": "Caribbean & Offshore Centres — Cyber Intelligence",
    "bodies": "ECCB · ECSRC · CIMA · BMA · SCB Bahamas · BVIFSC · BOJ Jamaica · FSC-JA · CBTT · TTSEC · CBB-BD · CBA-AW · CBCS · SIMV DR · TCIFSC | EC-CERT · CIRT-TT · JPCSA · OAS/CICTE · CFATF",
}
CYBER_REGION_META["oceania"] = {
    "title": "Oceania & Pacific — Cyber Intelligence",
    "bodies": "ASIC · APRA · RBA · AUSTRAC · RBNZ · FMA NZ | ASD/ACSC · CERT NZ · GCSB · AFP Cyber",
}

# ===========================================================================
# WAVE 2 — 10 MORE REGIONS — CYBER
# ===========================================================================

CYBER_BODIES["central-america"] = [
    {"name": "SUGEF CIRT",    "full": "Costa Rica SUGEF Cyber Incident Response Unit",             "url": "https://www.sugef.fi.cr/"},
    {"name": "MICITT CSIRT",  "full": "Costa Rica Ministry of ICT CSIRT",                          "url": "https://www.micitt.go.cr/"},
    {"name": "OAS/CICTE",     "full": "OAS Cybersecurity Programme for Americas",                  "url": "https://www.oas.org/en/sms/cicte/"},
    {"name": "CIRT-Panama",   "full": "Panama CERT (AIG)",                                         "url": "https://www.aig.gob.pa/"},
    # ── Mexico ───────────────────────────────────────────────────────────
    {"name": "CNBV",   "full": "National Banking and Securities Commission (Mexico) — banking & securities",  "url": "https://www.gob.mx/cnbv"},
    {"name": "Banxico","full": "Banco de México — central bank, monetary policy, payment systems",            "url": "https://www.banxico.org.mx/"},
    # ── Guatemala ────────────────────────────────────────────────────────
    {"name": "SIB",    "full": "Superintendency of Banks of Guatemala — banking supervision",                 "url": "https://www.sib.gob.gt/"},
    {"name": "BdG",    "full": "Bank of Guatemala — central bank, monetary policy",                           "url": "https://www.banguat.gob.gt/"},
    # ── El Salvador ──────────────────────────────────────────────────────
    {"name": "SSF",    "full": "Superintendency of the Financial System (El Salvador) — banking, insurance, securities","url": "https://www.ssf.gob.sv/"},
    {"name": "BCR",    "full": "Central Reserve Bank of El Salvador — monetary authority",                   "url": "https://www.bcr.gob.sv/"},
    # ── Honduras ─────────────────────────────────────────────────────────
    {"name": "CNBS",   "full": "National Banking and Insurance Commission (Honduras) — banking & insurance",  "url": "https://www.cnbs.gob.hn/"},
    # ── Costa Rica ───────────────────────────────────────────────────────
    {"name": "SUGEF",  "full": "General Superintendency of Financial Entities (Costa Rica) — banking supervision","url": "https://www.sugef.fi.cr/"},
    {"name": "SUGEVAL","full": "General Superintendency of Securities (Costa Rica) — capital markets",        "url": "https://www.sugeval.fi.cr/"},
    {"name": "CONASSIF","full": "National Financial System Supervisory Council (Costa Rica) — meta-regulator","url": "https://www.conassif.fi.cr/"},
    # ── Panama ───────────────────────────────────────────────────────────
    {"name": "SBP",    "full": "Superintendency of Banks of Panama — banking & trust company supervision",   "url": "https://www.superbancos.gob.pa/"},
    {"name": "SMV-PA", "full": "Superintendency of the Securities Market (Panama) — capital markets",        "url": "https://www.smv.gob.pa/"},
    # ── Nicaragua ────────────────────────────────────────────────────────
    {"name": "SIBOIF", "full": "Superintendency of Banks and Other Financial Institutions (Nicaragua)",       "url": "https://www.siboif.gob.ni/"},
    # ── Belize ───────────────────────────────────────────────────────────
    {"name": "CBB-BZ", "full": "Central Bank of Belize — banking supervision, monetary policy",              "url": "https://www.centralbank.org.bz/"},
    {"name": "FSC-BZ", "full": "Financial Services Commission (Belize) — international financial services",  "url": "https://www.fsc.gov.bz/"},
]

CYBER_BODIES["north-africa"] = [
    {"name": "CERT-EG",       "full": "Egypt National CERT (NTRA)",                                "url": "https://www.ntra.gov.eg/"},
    {"name": "maCERT",        "full": "Morocco Computer Emergency Response Team (DGSSI)",          "url": "https://www.dgssi.gov.ma/"},
    {"name": "ANSI",          "full": "Tunisia National Information Security Authority",            "url": "https://www.ansi.tn/"},
    {"name": "DZ-CERT",       "full": "Algeria Computer Emergency Response Team",                  "url": "https://www.ics-cert.dz/"},
    # ── Egypt ────────────────────────────────────────────────────────────
    {"name": "CBE",    "full": "Central Bank of Egypt — banking supervision, monetary policy",                "url": "https://www.cbe.org.eg/en/"},
    {"name": "FRA",    "full": "Financial Regulatory Authority (Egypt) — non-banking financial services",    "url": "https://www.fra.gov.eg/"},
    # ── Morocco ──────────────────────────────────────────────────────────
    {"name": "BAM",    "full": "Bank Al-Maghrib (Morocco) — central bank, banking supervision",               "url": "https://www.bkam.ma/en/"},
    {"name": "AMMC",   "full": "Autorité Marocaine du Marché des Capitaux — Moroccan capital markets authority","url": "https://www.ammc.ma/en"},
    # ── Tunisia ──────────────────────────────────────────────────────────
    {"name": "BCT",    "full": "Banque Centrale de Tunisie — central bank, banking supervision",              "url": "https://www.bct.gov.tn/bct/siteprod/english/index.jsp"},
    {"name": "CMF-TN", "full": "Conseil du Marché Financier (Tunisia) — capital markets regulation",         "url": "https://www.cmf.org.tn/"},
    # ── Algeria ──────────────────────────────────────────────────────────
    {"name": "BdA",    "full": "Bank of Algeria — central bank, banking supervision",                        "url": "https://www.bank-of-algeria.dz/"},
    {"name": "COSOB",  "full": "Commission d'Organisation et de Surveillance des Opérations de Bourse (Algeria)","url": "https://www.cosob.org/"},
    # ── Libya ────────────────────────────────────────────────────────────
    {"name": "CBL",    "full": "Central Bank of Libya — banking regulation, monetary policy",                "url": "https://cbl.gov.ly/en/"},
    # ── Mauritania ───────────────────────────────────────────────────────
    {"name": "BCM",    "full": "Central Bank of Mauritania (Banque Centrale de Mauritanie) — banking supervision","url": "https://www.bcm.mr/"},
    # ── Sudan ────────────────────────────────────────────────────────────
    {"name": "CBOS",   "full": "Central Bank of Sudan — banking regulation (Islamic finance system)",        "url": "https://www.cbos.gov.sd/en"},
]

CYBER_BODIES["west-africa"] = [
    {"name": "NGCERT",        "full": "Nigeria Computer Emergency Response Team",                  "url": "https://www.ngcert.gov.ng/"},
    {"name": "NCF",           "full": "Nigeria Cybersecurity Fund (CBN/NCC)",                      "url": "https://www.cbn.gov.ng/"},
    {"name": "CERT-GH",       "full": "Ghana CERT (Ghana Cyber Security Authority)",               "url": "https://www.csa.gov.gh/"},
    {"name": "CI-CERT",       "full": "Cote d'Ivoire CERT (ANSCI)",                                "url": "https://www.ansci.ci/"},
    {"name": "GIABA",         "full": "ECOWAS AML/CFT FATF-style body (cyber-financial crime)",    "url": "https://www.giaba.org/"},
    # ── Regional (WAEMU/UEMOA) ────────────────────────────────────────────
    {"name": "BCEAO",   "full": "Central Bank of West African States — WAEMU monetary union central bank",   "url": "https://www.bceao.int/"},
    {"name": "CB-UMOA", "full": "Banking Commission of the West African Monetary Union — banking supervision","url": "https://www.bceao.int/"},
    {"name": "AMF-UMOA","full": "Financial Market Authority of WAMU — securities markets (covers 8 UEMOA states)","url": "https://www.amf-umoa.org/"},
    # ── Nigeria ───────────────────────────────────────────────────────────
    {"name": "CBN",     "full": "Central Bank of Nigeria — banking regulation, payment systems",             "url": "https://www.cbn.gov.ng/"},
    {"name": "SEC-NG",  "full": "Securities and Exchange Commission Nigeria — capital markets",              "url": "https://sec.gov.ng/"},
    # ── Ghana ────────────────────────────────────────────────────────────
    {"name": "BoG",     "full": "Bank of Ghana — central bank, banking supervision",                         "url": "https://www.bog.gov.gh/"},
    {"name": "SEC-GH",  "full": "Securities and Exchange Commission Ghana — capital markets",                "url": "https://www.sec.gov.gh/"},
    # ── Other ECOWAS Members ─────────────────────────────────────────────
    {"name": "BCV",     "full": "Bank of Cabo Verde — central bank, banking supervision",                    "url": "https://www.bcv.cv/"},
    {"name": "CBG-GM",  "full": "Central Bank of The Gambia — banking supervision",                         "url": "https://www.cbg.gm/"},
    {"name": "BCRG",    "full": "Central Bank of the Republic of Guinea — banking regulation",               "url": "https://www.bcrg-guinee.org/"},
    {"name": "CBL-LR",  "full": "Central Bank of Liberia — banking supervision",                             "url": "https://www.cbl.org.lr/"},
    {"name": "BSL",     "full": "Bank of Sierra Leone — central bank, banking supervision",                  "url": "https://www.bsl.gov.sl/"},
]

CYBER_BODIES["east-africa"] = [
    {"name": "KE-CIRT/CC",    "full": "Kenya Computer Incident Response Team Coordination Centre", "url": "https://www.ke-cirt.go.ke/"},
    {"name": "NITA-U",        "full": "National Information Technology Authority Uganda",           "url": "https://www.nita.go.ug/"},
    {"name": "BNR-CIRT",      "full": "Rwanda National Bank Cyber Incident Response",              "url": "https://www.bnr.rw/"},
    {"name": "ETHCERT",       "full": "Ethiopian Information Network Security Agency",              "url": "https://www.insa.gov.et/"},
    {"name": "TZNCERT",       "full": "Tanzania National Computer Emergency Response Team",        "url": "https://www.tzncert.go.tz/"},
    # ── Kenya ────────────────────────────────────────────────────────────
    {"name": "CBK",    "full": "Central Bank of Kenya — banking supervision, payment systems",               "url": "https://www.centralbank.go.ke/"},
    {"name": "CMA-KE", "full": "Capital Markets Authority (Kenya) — securities markets regulation",          "url": "https://www.cma.or.ke/"},
    # ── Tanzania ─────────────────────────────────────────────────────────
    {"name": "BoT-TZ", "full": "Bank of Tanzania — central bank, banking supervision",                       "url": "https://www.bot.go.tz/"},
    {"name": "CMSA",   "full": "Capital Markets and Securities Authority (Tanzania) — securities markets",   "url": "https://www.cmsa.go.tz/"},
    # ── Uganda ───────────────────────────────────────────────────────────
    {"name": "BoU",    "full": "Bank of Uganda — central bank, banking supervision",                          "url": "https://www.bou.or.ug/"},
    {"name": "CMA-UG", "full": "Capital Markets Authority (Uganda) — securities markets",                    "url": "https://www.cmauganda.co.ug/"},
    # ── Rwanda ───────────────────────────────────────────────────────────
    {"name": "BNR",    "full": "National Bank of Rwanda — central bank, integrated financial supervisor",    "url": "https://www.bnr.rw/"},
    {"name": "CMA-RW", "full": "Capital Market Authority (Rwanda) — securities markets",                     "url": "https://www.cma.rw/"},
    # ── Ethiopia ─────────────────────────────────────────────────────────
    {"name": "NBE",    "full": "National Bank of Ethiopia — central bank, banking regulation",               "url": "https://nbe.gov.et/"},
    {"name": "ECMA",   "full": "Ethiopian Capital Market Authority — capital markets (newly established)",   "url": "https://www.ecma.gov.et/"},
    # ── Other East African States ─────────────────────────────────────────
    {"name": "BRB",    "full": "Bank of the Republic of Burundi — banking supervision",                      "url": "https://www.brb.bi/"},
    {"name": "BCD",    "full": "Central Bank of Djibouti — banking supervision",                              "url": "https://www.banque-centrale.dj/"},
    {"name": "CBS-SO", "full": "Central Bank of Somalia — banking regulation",                               "url": "https://www.centralbank.gov.so/"},
    {"name": "BoSS",   "full": "Bank of South Sudan — central bank, banking regulation",                     "url": "https://www.bss.gov.ss/"},
]

CYBER_BODIES["southern-africa"] = [
    {"name": "CSIRT-SA",       "full": "South Africa Government CSIRT",                            "url": "https://www.gov.za/csirt"},
    {"name": "SARB Prudential","full": "SARB Prudential Authority Cyber Risk Supervision",         "url": "https://www.resbank.co.za/en/home/what-we-do/prudential-authority"},
    {"name": "RBZ-CERT",       "full": "Zimbabwe Reserve Bank CERT",                               "url": "https://www.rbz.co.zw/"},
    {"name": "BOZ Cyber",      "full": "Bank of Zambia Cyber Risk Unit",                           "url": "https://www.boz.zm/"},
    {"name": "NAMCERT",        "full": "Namibia CERT (MICT)",                                      "url": "https://www.mict.gov.na/"},
    # ── South Africa ─────────────────────────────────────────────────────
    {"name": "SARB",   "full": "South African Reserve Bank — monetary policy, prudential banking supervision","url": "https://www.resbank.co.za/"},
    {"name": "PA-SA",  "full": "Prudential Authority (South Africa / SARB) — prudential supervision of banks & insurers","url": "https://www.resbank.co.za/en/home/what-we-do/prudential-authority"},
    {"name": "FSCA",   "full": "Financial Sector Conduct Authority (SA) — market conduct, crypto asset regulation","url": "https://www.fsca.co.za/"},
    # ── Angola ───────────────────────────────────────────────────────────
    {"name": "BNA",    "full": "National Bank of Angola — central bank, banking supervision",                "url": "https://www.bna.ao/"},
    {"name": "CMC-AO", "full": "Capital Market Commission (Angola) — capital markets",                      "url": "https://www.cmc.gv.ao/"},
    # ── Botswana ─────────────────────────────────────────────────────────
    {"name": "BoB",    "full": "Bank of Botswana — central bank, banking supervision",                       "url": "https://www.bankofbotswana.bw/"},
    {"name": "NBFIRA", "full": "Non-Bank Financial Institutions Regulatory Authority (Botswana)",            "url": "https://www.nbfira.org.bw/"},
    # ── Eswatini ─────────────────────────────────────────────────────────
    {"name": "CBE-SZ", "full": "Central Bank of Eswatini — banking supervision",                             "url": "https://www.centralbank.org.sz/"},
    {"name": "FSRA-SZ","full": "Financial Services Regulatory Authority (Eswatini) — integrated financial supervisor","url": "https://www.fsra.co.sz/"},
    # ── Lesotho ──────────────────────────────────────────────────────────
    {"name": "CBL-LS", "full": "Central Bank of Lesotho — banking supervision",                              "url": "https://www.centralbank.org.ls/"},
    # ── Malawi ───────────────────────────────────────────────────────────
    {"name": "RBM",    "full": "Reserve Bank of Malawi — central bank, banking supervision",                 "url": "https://www.rbm.mw/"},
    # ── Mozambique ───────────────────────────────────────────────────────
    {"name": "BM",     "full": "Bank of Mozambique (Banco de Moçambique) — banking supervision",            "url": "https://www.bancomoc.mz/"},
    # ── Namibia ──────────────────────────────────────────────────────────
    {"name": "BoN",    "full": "Bank of Namibia — central bank, banking supervision",                        "url": "https://www.bon.com.na/"},
    {"name": "NAMFISA","full": "Namibia Financial Institutions Supervisory Authority — non-bank financial",  "url": "https://www.namfisa.com.na/"},
    # ── Zambia ───────────────────────────────────────────────────────────
    {"name": "BoZ",    "full": "Bank of Zambia — central bank, banking supervision",                         "url": "https://www.boz.zm/"},
    {"name": "SEC-ZM", "full": "Securities and Exchange Commission Zambia — capital markets",                "url": "https://www.sec.gov.zm/"},
    # ── Zimbabwe ─────────────────────────────────────────────────────────
    {"name": "RBZ",    "full": "Reserve Bank of Zimbabwe — central bank, banking regulation, ZiG CBDC",     "url": "https://www.rbz.co.zw/"},
    {"name": "SECZ",   "full": "Securities and Exchange Commission of Zimbabwe — capital markets",           "url": "https://www.secz.co.zw/"},
]

CYBER_BODIES["central-africa"] = [
    {"name": "COBAC Cyber",   "full": "COBAC Banking Supervision Cyber Risk Unit",                 "url": "https://www.beac.int/"},
    {"name": "ANTIC",         "full": "Cameroon National Agency for ICT",                          "url": "https://www.antic.cm/"},
    {"name": "BCC Fintech",   "full": "DRC Central Bank Financial Technology Supervisory Unit",    "url": "https://www.bcc.cd/"},
    # ── Regional (CEMAC) ──────────────────────────────────────────────────
    {"name": "BEAC",   "full": "Bank of Central African States — CEMAC regional central bank",               "url": "https://www.beac.int/"},
    {"name": "COBAC",  "full": "Central African Banking Commission — banking supervision for 6 CEMAC states","url": "https://www.beac.int/"},
    {"name": "COSUMAF","full": "Financial Market Supervisory Commission of Central Africa — CEMAC capital markets","url": "https://www.cosumaf.org/"},
    # ── DRC (non-CEMAC) ───────────────────────────────────────────────────
    {"name": "BCC",    "full": "Banque Centrale du Congo (DRC) — central bank, banking supervision",         "url": "https://www.bcc.cd/"},
    # ── São Tomé and Príncipe ─────────────────────────────────────────────
    {"name": "BCSTP",  "full": "Central Bank of São Tomé and Príncipe — banking supervision",                "url": "https://www.bcstp.st/"},
]

CYBER_BODIES["central-asia"] = [
    {"name": "KZ-CERT",       "full": "Kazakhstan CERT (MTSZI / AIFC)",                            "url": "https://www.kz-cert.kz/"},
    {"name": "AFSA CyberLab", "full": "Astana International Financial Centre Cyber Lab",           "url": "https://afsa.kz/en/"},
    {"name": "UzCERT",        "full": "Uzbekistan Computer Emergency Response Team",               "url": "https://www.uzcert.uz/"},
    {"name": "SCO RATS",      "full": "Shanghai Cooperation Organisation Regional Anti-Terrorist Structure (cyber)", "url": "https://ecrats.org/en/"},
    # ── Kazakhstan ───────────────────────────────────────────────────────
    {"name": "NBK",    "full": "National Bank of Kazakhstan — central bank, banking supervision",             "url": "https://nationalbank.kz/?switch=english"},
    {"name": "ARDFM",  "full": "Agency for Regulation and Development of Financial Market (Kazakhstan) — securities, insurance","url": "https://www.afr.gov.kz/en"},
    {"name": "AFSA",   "full": "Astana Financial Services Authority (AIFC) — AIFC financial services regulation","url": "https://afsa.kz/en/"},
    # ── Uzbekistan ───────────────────────────────────────────────────────
    {"name": "CBU",    "full": "Central Bank of the Republic of Uzbekistan — banking regulation, monetary policy","url": "https://www.cbu.uz/en/"},
    {"name": "NAPP",   "full": "National Agency of Perspective Projects (Uzbekistan) — fintech, crypto regulation","url": "https://napp.uz/en/"},
    # ── Kyrgyzstan ───────────────────────────────────────────────────────
    {"name": "NBKR",   "full": "National Bank of the Kyrgyz Republic — banking supervision",                 "url": "https://www.nbkr.kg/index.jsp?lang=ENG"},
    {"name": "FMRSS",  "full": "Financial Market Regulation and Supervision Service (Kyrgyzstan) — securities, insurance","url": "https://www.fsa.kg/"},
    # ── Tajikistan ───────────────────────────────────────────────────────
    {"name": "NBT",    "full": "National Bank of Tajikistan — banking supervision, monetary policy",         "url": "https://www.nbt.tj/en/"},
    # ── Turkmenistan ─────────────────────────────────────────────────────
    {"name": "CBT",    "full": "Central Bank of Turkmenistan — banking regulation",                          "url": "https://www.cbt.tm/"},
]

CYBER_BODIES["caucasus"] = [
    {"name": "CERT-GE",        "full": "Georgia CERT (Data Exchange Agency)",                      "url": "https://www.dea.gov.ge/"},
    {"name": "CERT-AM",        "full": "Armenia CERT (UITE)",                                      "url": "https://www.cert.am/"},
    {"name": "AzCERT",         "full": "Azerbaijan E-Government Development Center CERT",          "url": "https://www.e-cirt.az/"},
    {"name": "CBAR CyberUnit", "full": "Central Bank of Azerbaijan Cyber Risk Supervision Unit",   "url": "https://www.cbar.az/en/"},
    # ── Georgia ──────────────────────────────────────────────────────────
    {"name": "NBG",    "full": "National Bank of Georgia — central bank, integrated financial supervisor",   "url": "https://www.nbg.gov.ge/en/"},
    # ── Armenia ──────────────────────────────────────────────────────────
    {"name": "CBA",    "full": "Central Bank of Armenia — banking supervision, monetary policy",              "url": "https://www.cba.am/en/"},
    # ── Azerbaijan ───────────────────────────────────────────────────────
    {"name": "CBAR",   "full": "Central Bank of the Republic of Azerbaijan — banking regulation, payment systems","url": "https://www.cbar.az/en/"},
]

CYBER_BODIES["indian-ocean"] = [
    {"name": "CERT-MU",       "full": "Mauritius Computer Emergency Response Team",                "url": "https://www.cert-mu.org.mu/"},
    {"name": "FSC CyberUnit", "full": "Mauritius Financial Services Commission Cyber Risk Unit",   "url": "https://www.fscmauritius.org/"},
    {"name": "FSA-SC Cyber",  "full": "Seychelles FSA Cyber Oversight",                            "url": "https://www.fsaseychelles.sc/"},
    {"name": "MNDF Cyber",    "full": "Maldives National Defence Force Cyber Wing",                "url": "https://www.mndf.gov.mv/"},
    # ── Mauritius ────────────────────────────────────────────────────────
    {"name": "BOM",    "full": "Bank of Mauritius — central bank, banking supervision",                      "url": "https://www.bom.mu/"},
    {"name": "FSC-MU", "full": "Financial Services Commission (Mauritius) — global business, securities, insurance","url": "https://www.fscmauritius.org/"},
    # ── Seychelles ───────────────────────────────────────────────────────
    {"name": "CBS",    "full": "Central Bank of Seychelles — central bank, banking supervision",              "url": "https://www.cbs.sc/"},
    {"name": "FSA-SC", "full": "Financial Services Authority (Seychelles) — non-bank financial services, VASP regulation","url": "https://www.fsaseychelles.sc/"},
    # ── Maldives ─────────────────────────────────────────────────────────
    {"name": "MMA",    "full": "Maldives Monetary Authority — central bank, banking supervision",             "url": "https://www.mma.gov.mv/"},
    {"name": "CMDA",   "full": "Capital Market Development Authority (Maldives) — capital markets",          "url": "https://www.cmda.gov.mv/"},
    # ── Comoros ──────────────────────────────────────────────────────────
    {"name": "BCC-KM", "full": "Central Bank of Comoros (Banque Centrale des Comores) — banking supervision","url": "https://www.banque-comores.km/"},
    # ── Madagascar ───────────────────────────────────────────────────────
    {"name": "BFM",    "full": "Central Bank of Madagascar (Banque Centrale de Madagascar) — banking regulation","url": "https://www.banky-foiben.mg/en/"},
    {"name": "CSBF",   "full": "Commission de Supervision Bancaire et Financière (Madagascar) — financial supervision","url": "https://www.csbf.mg/"},
]

CYBER_BODIES["pacific-islands"] = [
    {"name": "PIRT",          "full": "Pacific Islands Regional CERT (PITA / ITU)",                "url": "https://www.itu.int/en/ITU-D/Regional-Presence/AsiaPacific/"},
    {"name": "RBF CyberUnit", "full": "Reserve Bank of Fiji Cyber Risk Unit",                     "url": "https://www.rbf.gov.fj/"},
    {"name": "BPNG Cyber",    "full": "Bank of Papua New Guinea ICT Risk Unit",                    "url": "https://www.bankpng.gov.pg/"},
    {"name": "PIFSC",         "full": "Pacific Islands Financial Supervision Commission",          "url": "https://www.pifsc.org/"},
    {"name": "RBV Cyber",     "full": "Reserve Bank of Vanuatu Cyber Risk Oversight",             "url": "https://www.rbv.gov.vu/"},
    # ── Fiji ─────────────────────────────────────────────────────────────
    {"name": "RBF",    "full": "Reserve Bank of Fiji — central bank, banking supervision",                   "url": "https://www.rbf.gov.fj/"},
    # ── Papua New Guinea ──────────────────────────────────────────────────
    {"name": "BPNG",   "full": "Bank of Papua New Guinea — central bank, banking regulation",                "url": "https://www.bankpng.gov.pg/"},
    {"name": "SCPNG",  "full": "Securities Commission of Papua New Guinea — capital markets",                "url": "https://www.scpng.gov.pg/"},
    # ── Vanuatu ──────────────────────────────────────────────────────────
    {"name": "RBV",    "full": "Reserve Bank of Vanuatu — central bank, banking supervision",                "url": "https://www.rbv.gov.vu/"},
    {"name": "VFSC",   "full": "Vanuatu Financial Services Commission — company registration, financial services","url": "https://www.vfsc.vu/"},
    # ── Solomon Islands ───────────────────────────────────────────────────
    {"name": "CBSI",   "full": "Central Bank of Solomon Islands — banking supervision, monetary policy",     "url": "https://www.cbsi.com.sb/"},
    # ── Samoa ────────────────────────────────────────────────────────────
    {"name": "CBS-WS", "full": "Central Bank of Samoa — banking supervision, monetary policy",               "url": "https://www.cbs.gov.ws/"},
    {"name": "SIFA",   "full": "Samoa International Finance Authority — international business & offshore",   "url": "https://www.sifa.ws/"},
    # ── Tonga ────────────────────────────────────────────────────────────
    {"name": "NRBT",   "full": "National Reserve Bank of Tonga — central bank, banking supervision",         "url": "https://www.reservebank.to/"},
    # ── Cook Islands ─────────────────────────────────────────────────────
    {"name": "FSC-CK", "full": "Financial Supervisory Commission (Cook Islands) — banking, insurance, financial services","url": "https://www.fsc.gov.ck/"},
    # ── Marshall Islands ─────────────────────────────────────────────────
    {"name": "Banking Commission-MH","full": "Banking Commission of the Marshall Islands — banking regulation","url": "https://www.rmi.gov/"},
    # ── Palau ────────────────────────────────────────────────────────────
    {"name": "FIC-PW", "full": "Financial Institutions Commission (Palau) — banking & financial regulation", "url": "https://www.palaugov.pw/"},
]

# ---------------------------------------------------------------------------
# WAVE 2 CYBER NEWS
# ---------------------------------------------------------------------------

CENTRAL_AMERICA_CYBER_NEWS = [
    {
        "date": "2026-11-14",
        "regulator": "MICITT CSIRT",
        "country": "Costa Rica",
        "type": "Ransomware / State Attack",
        "headline": "Costa Rica MICITT CSIRT confirms Akira ransomware targeting financial ministry systems",
        "detail": (
            "Costa Rica's MICITT CSIRT has confirmed the Akira ransomware group targeting financial "
            "ministry IT systems, echoing the 2022 Conti national emergency. OAS/CICTE has deployed "
            "incident response support. SUGEF has issued emergency guidance for financial institutions "
            "to validate network segmentation from government system connections."
        ),
        "tags": ["Ransomware", "Akira", "Government", "Critical Infrastructure", "OAS"],
        "severity": "RED",
        "url": "https://www.oas.org/en/sms/cicte/",
    },
    {
        "date": "2026-09-18",
        "regulator": "SSF El Salvador",
        "country": "El Salvador",
        "type": "Crypto / Cyber Risk",
        "headline": "IMF audit of Chivo Bitcoin wallet identifies API authentication and key management gaps",
        "detail": (
            "An IMF-requested technical audit of Chivo Wallet's infrastructure has identified significant "
            "cybersecurity gaps including outdated API authentication and insufficient cryptographic key "
            "management. The SSF has mandated engagement of a qualified cybersecurity firm to implement "
            "PCI DSS-aligned controls and ISO 27001 certification by mid-2027."
        ),
        "tags": ["Bitcoin", "Chivo", "API Security", "PCI DSS", "El Salvador", "IMF"],
        "severity": "AMBER",
        "url": "https://www.ssf.gob.sv/",
    },
]

NORTH_AFRICA_CYBER_NEWS = [
    {
        "date": "2026-11-20",
        "regulator": "CERT-EG / CBE",
        "country": "Egypt",
        "type": "APT / State-Sponsored",
        "headline": "Egypt CERT-EG attributes LittleLooter malware campaign against Egyptian banks to APT-C-23",
        "detail": (
            "Egypt's National CERT has attributed a persistent intrusion campaign against three Egyptian "
            "commercial banks to APT-C-23 using Arabic-language financial document lures to deploy "
            "LittleLooter malware. CBE has issued emergency hardening requirements for internet-facing "
            "banking portals and mandatory multi-factor authentication for privileged access."
        ),
        "tags": ["APT", "Banking", "Spear-Phishing", "Egypt", "LittleLooter"],
        "severity": "RED",
        "url": "https://www.ntra.gov.eg/",
    },
    {
        "date": "2026-10-08",
        "regulator": "maCERT / DGSSI",
        "country": "Morocco",
        "type": "Cyber Governance",
        "headline": "Morocco DGSSI issues National Cybersecurity Directive aligning financial sector with NIS2 standards",
        "detail": (
            "Morocco's DGSSI has issued a National Cybersecurity Directive requiring operators of "
            "essential services (including all licensed banks) to implement NIS2-equivalent security "
            "measures by 2027. Requirements include mandatory incident notification within 24 hours, "
            "supply chain risk assessments, and annual penetration testing. BAM has co-signed."
        ),
        "tags": ["NIS2", "Cyber Governance", "Incident Notification", "Morocco", "DGSSI"],
        "severity": "AMBER",
        "url": "https://www.dgssi.gov.ma/",
    },
]

WEST_AFRICA_CYBER_NEWS = [
    {
        "date": "2026-11-25",
        "regulator": "CBN / NGCERT",
        "country": "Nigeria",
        "type": "BEC / Financial Fraud",
        "headline": "NGCERT and CBN report USD 180M in BEC losses targeting Nigerian bank SWIFT correspondent networks",
        "detail": (
            "Nigeria's NGCERT and CBN have published a joint threat report identifying USD 180 million "
            "in losses from Business Email Compromise attacks targeting correspondent banking SWIFT "
            "payment networks in 2026. CBN has mandated dual-authorisation for all SWIFT MT103 messages "
            "above NGN 10 million."
        ),
        "tags": ["BEC", "SWIFT", "Correspondent Banking", "Nigeria", "Financial Fraud"],
        "severity": "RED",
        "url": "https://www.ngcert.gov.ng/",
    },
    {
        "date": "2026-10-14",
        "regulator": "CSA Ghana",
        "country": "Ghana",
        "type": "Mobile Money Fraud",
        "headline": "Ghana CSA warns of SIM-swap attacks targeting Mobile Money interoperability platform",
        "detail": (
            "Ghana's Cyber Security Authority has issued a warning about a surge in SIM-swap attacks "
            "targeting the newly expanded Mobile Money interoperability platform. CSA and BoG have "
            "jointly mandated 48-hour SIM-change verification delays for all mobile money operators."
        ),
        "tags": ["SIM Swap", "Mobile Money", "Social Engineering", "Ghana", "CSA"],
        "severity": "AMBER",
        "url": "https://www.csa.gov.gh/",
    },
]

EAST_AFRICA_CYBER_NEWS = [
    {
        "date": "2026-11-18",
        "regulator": "KE-CIRT/CC / CBK",
        "country": "Kenya",
        "type": "API Fraud / Fintech",
        "headline": "Kenya KE-CIRT warns of mass API credential exploitation targeting digital banking platforms",
        "detail": (
            "Kenya's KE-CIRT/CC has issued a critical advisory on mass exploitation of API credentials "
            "targeting digital banking platforms and mobile money APIs via credential stuffing. CBK has "
            "mandated FIDO2/passkey authentication for all digital banking APIs handling transactions "
            "above KES 1,000."
        ),
        "tags": ["API Security", "Credential Stuffing", "Digital Banking", "Kenya", "KE-CIRT"],
        "severity": "RED",
        "url": "https://www.ke-cirt.go.ke/",
    },
    {
        "date": "2026-09-28",
        "regulator": "INSA Ethiopia",
        "country": "Ethiopia",
        "type": "State-Sponsored / APT",
        "headline": "Ethiopian INSA reports Chinese APT campaign targeting newly liberalised banking sector entrants",
        "detail": (
            "Ethiopia's INSA has reported a Chinese APT conducting reconnaissance against newly licensed "
            "foreign banks, focused on extracting trade finance data and customer account information. "
            "INSA has issued mandatory security baseline requirements for all newly licensed foreign banks "
            "within 30 days of commencing operations."
        ),
        "tags": ["APT", "China", "Banking", "Trade Finance", "Ethiopia", "INSA"],
        "severity": "RED",
        "url": "https://www.insa.gov.et/",
    },
]

SOUTHERN_AFRICA_CYBER_NEWS = [
    {
        "date": "2026-11-28",
        "regulator": "SARB / FSCA",
        "country": "South Africa",
        "type": "Ransomware / Banking",
        "headline": "SARB activates FSSCI after ransomware disrupts interbank settlement at two South African banks",
        "detail": (
            "SARB has activated the Financial Sector Cyber Security Committee incident protocol after "
            "ransomware attacks disrupted interbank settlement at two mid-tier commercial banks via a "
            "vulnerability in a shared third-party settlement reconciliation system. SARB has instructed "
            "all banks to validate patch status of outsourced settlement infrastructure within 72 hours."
        ),
        "tags": ["Ransomware", "Settlement", "Third-Party Risk", "SARB", "South Africa", "FSSCI"],
        "severity": "RED",
        "url": "https://www.resbank.co.za/en/home/what-we-do/prudential-authority",
    },
    {
        "date": "2026-10-14",
        "regulator": "FSCA",
        "country": "South Africa",
        "type": "Crypto / CASP Cyber",
        "headline": "FSCA-licensed CASP loses USD 23M in hot wallet exploit — mandatory cold storage rules proposed",
        "detail": (
            "An FSCA-licensed Crypto Asset Service Provider has suffered a USD 23 million hot wallet "
            "exploit through a compromised multisig signing key. FSCA has opened an emergency "
            "supervisory investigation and proposed mandatory cold storage rules requiring at least "
            "95% of customer digital assets in offline custody."
        ),
        "tags": ["Crypto", "CASP", "Hot Wallet", "Cold Storage", "FSCA", "South Africa"],
        "severity": "RED",
        "url": "https://www.fsca.co.za/",
    },
]

CENTRAL_AFRICA_CYBER_NEWS = [
    {
        "date": "2026-10-22",
        "regulator": "COBAC / ANTIC",
        "country": "Cameroon",
        "type": "Mobile Money Fraud",
        "headline": "COBAC and ANTIC report coordinated SIM-swap campaign across CEMAC mobile money corridor",
        "detail": (
            "COBAC and Cameroon's ANTIC have published a coordinated alert on a SIM-swap fraud campaign "
            "targeting mobile money users across the CEMAC corridor exploiting inconsistent KYC at "
            "mobile network operator retail agents. COBAC has issued emergency guidance requiring "
            "24-hour SIM-change cooling periods for all mobile money providers."
        ),
        "tags": ["SIM Swap", "Mobile Money", "CEMAC", "COBAC", "ANTIC", "Cameroon"],
        "severity": "AMBER",
        "url": "https://www.beac.int/",
    },
]

CENTRAL_ASIA_CYBER_NEWS = [
    {
        "date": "2026-11-10",
        "regulator": "AFSA / KZ-CERT",
        "country": "Kazakhstan",
        "type": "VASP / Insider Threat",
        "headline": "Kazakhstan AFSA-licensed crypto exchange loses USD 31M in cold wallet theft via insider threat",
        "detail": (
            "AFSA has suspended a licensed VASP's licence following a USD 31 million cold wallet theft "
            "attributed to an insider threat from a former IT administrator. AFSA has issued mandatory "
            "personnel security requirements including background checks for infrastructure access roles "
            "and dual-control signing for all asset movements above USD 500,000."
        ),
        "tags": ["VASP", "Insider Threat", "Cold Wallet", "Kazakhstan", "AFSA", "Crypto"],
        "severity": "RED",
        "url": "https://afsa.kz/en/",
    },
    {
        "date": "2026-09-05",
        "regulator": "UzCERT",
        "country": "Uzbekistan",
        "type": "APT / Banking",
        "headline": "UzCERT attributes Lazarus Group (DPRK) campaign targeting newly privatised Uzbek banks",
        "detail": (
            "UzCERT has published technical indicators attributing a campaign targeting IT infrastructure "
            "of newly privatised Uzbek banks to Lazarus Group (DPRK APT38) using SWIFT-targeting "
            "BeagleBoyz TTPs. NBU has issued emergency SWIFT Customer Security Programme "
            "self-attestation requirements ahead of schedule."
        ),
        "tags": ["Lazarus", "DPRK", "SWIFT", "APT38", "Uzbekistan", "Banking"],
        "severity": "RED",
        "url": "https://www.uzcert.uz/",
    },
]

CAUCASUS_CYBER_NEWS = [
    {
        "date": "2026-11-02",
        "regulator": "CERT-GE / NBG",
        "country": "Georgia",
        "type": "Wartime Cyber / DDoS",
        "headline": "GRU-linked DDoS campaign targets TBC Bank and Bank of Georgia during EU accession vote",
        "detail": (
            "Georgia's CERT-GE has attributed a sustained DDoS campaign against TBC Bank and Bank of "
            "Georgia to Russian GRU-linked threat actors, timed to coincide with Georgian government EU "
            "accession votes. Both banks maintained core services through CDN mitigation. CERT-GE has "
            "requested EU ENISA and NATO CCDCOE analytical support."
        ),
        "tags": ["DDoS", "GRU", "Russia", "Georgia", "Banking", "Geopolitical", "NATO CCDCOE"],
        "severity": "RED",
        "url": "https://www.dea.gov.ge/",
    },
    {
        "date": "2026-09-18",
        "regulator": "CBA Armenia",
        "country": "Armenia",
        "type": "AI-Enabled Fraud",
        "headline": "CBA Armenia warns of AI-generated Armenian-language voice phishing targeting retail banking",
        "detail": (
            "Central Bank of Armenia has issued an advisory on AI-generated vishing attacks using "
            "Armenian-language deepfake audio impersonating bank customer service agents, harvesting "
            "OTP codes and credentials. CBA has recommended step-up authentication for high-value "
            "transactions and training customers to verify bank identity through official callback procedures."
        ),
        "tags": ["AI Fraud", "Vishing", "Deepfake", "Armenia", "CBA", "OTP"],
        "severity": "AMBER",
        "url": "https://www.cba.am/en/",
    },
]

INDIAN_OCEAN_CYBER_NEWS = [
    {
        "date": "2026-11-08",
        "regulator": "CERT-MU / FSC",
        "country": "Mauritius",
        "type": "Offshore Sector / Data Breach",
        "headline": "Mauritius CERT-MU discloses breach of GBC administration platform affecting 4,000 structures",
        "detail": (
            "Mauritius CERT-MU has disclosed a cyber breach affecting a licensed Management Company's "
            "client administration platform, exposing data on approximately 4,000 global business "
            "company structures including UBO records and banking instructions. FSC has opened a "
            "supervisory investigation and mandated ISO 27001 certification for all management "
            "companies within 18 months."
        ),
        "tags": ["Data Breach", "Offshore", "Management Company", "UBO", "Mauritius", "FSC"],
        "severity": "RED",
        "url": "https://www.cert-mu.org.mu/",
    },
    {
        "date": "2026-09-25",
        "regulator": "FSA Seychelles",
        "country": "Seychelles",
        "type": "Crypto Exchange Hack",
        "headline": "Seychelles-registered exchange loses USD 67M in hot wallet exploit — FSA activates emergency protocol",
        "detail": (
            "The FSA of Seychelles has activated emergency supervisory procedures after a "
            "Seychelles-registered crypto exchange suffered a USD 67 million hot wallet exploit. "
            "The FSA has frozen the exchange's licence pending investigation — the exchange had not "
            "completed registration under the new VASP regime."
        ),
        "tags": ["Crypto", "Hot Wallet", "VASP", "Seychelles", "FSA", "Exchange Hack"],
        "severity": "RED",
        "url": "https://www.fsaseychelles.sc/",
    },
]

PACIFIC_ISLANDS_CYBER_NEWS = [
    {
        "date": "2026-11-04",
        "regulator": "ACSC / PIRT",
        "country": "Pacific (Regional)",
        "type": "APT / Critical Infrastructure",
        "headline": "ACSC and ITU PIRT warn Pacific Island banks of Volt Typhoon pre-positioning activity",
        "detail": (
            "Australia's ASD/ACSC and the ITU Pacific Regional Office have jointly warned Pacific "
            "Island financial institutions of pre-positioning activity by China-linked Volt Typhoon, "
            "targeting undersea cable infrastructure and banking system access. The advisory recommends "
            "Pacific central banks implement immediate network segmentation audits."
        ),
        "tags": ["Volt Typhoon", "APT", "China", "Pacific", "Critical Infrastructure", "ACSC"],
        "severity": "RED",
        "url": "https://www.cyber.gov.au/",
    },
    {
        "date": "2026-09-15",
        "regulator": "RBF",
        "country": "Fiji",
        "type": "Mobile Banking Fraud",
        "headline": "Reserve Bank of Fiji reports 410% increase in fake banking app fraud targeting rural mobile users",
        "detail": (
            "Fiji's Reserve Bank has reported a 410% increase in mobile banking fraud related to "
            "counterfeit banking applications distributed via WhatsApp and social media. RBF has "
            "mandated all licensed banks to register official app distribution channels and implement "
            "app integrity verification within 90 days."
        ),
        "tags": ["Fake App", "Mobile Banking", "Social Media", "Fiji", "RBF", "OTP"],
        "severity": "AMBER",
        "url": "https://www.rbf.gov.fj/",
    },
]

# ---------------------------------------------------------------------------
# UPDATE COMBINED LOOKUP DICTS — WAVE 2 CYBER
# ---------------------------------------------------------------------------

CYBER_NEWS["central-america"]  = CENTRAL_AMERICA_CYBER_NEWS
CYBER_NEWS["north-africa"]     = NORTH_AFRICA_CYBER_NEWS
CYBER_NEWS["west-africa"]      = WEST_AFRICA_CYBER_NEWS
CYBER_NEWS["east-africa"]      = EAST_AFRICA_CYBER_NEWS
CYBER_NEWS["southern-africa"]  = SOUTHERN_AFRICA_CYBER_NEWS
CYBER_NEWS["central-africa"]   = CENTRAL_AFRICA_CYBER_NEWS
CYBER_NEWS["central-asia"]     = CENTRAL_ASIA_CYBER_NEWS
CYBER_NEWS["caucasus"]         = CAUCASUS_CYBER_NEWS
CYBER_NEWS["indian-ocean"]     = INDIAN_OCEAN_CYBER_NEWS
CYBER_NEWS["pacific-islands"]  = PACIFIC_ISLANDS_CYBER_NEWS

CYBER_REGION_META["central-america"] = {
    "title": "Central America — Cyber Intelligence",
    "bodies": "CNBV · Banxico · SIB Guatemala · BdG · SSF El Salvador · BCR · CNBS Honduras · SUGEF · SUGEVAL · CONASSIF · SBP Panama · SMV-PA · SIBOIF · CBB-BZ · FSC-BZ | MICITT CSIRT · CIRT-Panama · OAS/CICTE",
}
CYBER_REGION_META["north-africa"] = {
    "title": "North Africa — Cyber Intelligence",
    "bodies": "CBE · FRA Egypt · BAM Morocco · AMMC · BCT · CMF-TN · BdA Algeria · COSOB · CBL Libya · BCM Mauritania · CBOS Sudan | CERT-EG · maCERT · ANSI Tunisia · DZ-CERT",
}
CYBER_REGION_META["west-africa"] = {
    "title": "West Africa — Cyber Intelligence",
    "bodies": "BCEAO · CB-UMOA · AMF-UMOA · CBN · SEC-NG · BoG · SEC-GH · BCV Cabo Verde · CBG Gambia · BCRG Guinea · CBL Liberia · BSL Sierra Leone | NGCERT · CERT-GH · CI-CERT · GIABA",
}
CYBER_REGION_META["east-africa"] = {
    "title": "East Africa — Cyber Intelligence",
    "bodies": "CBK · CMA-KE · BoT-TZ · CMSA Tanzania · BoU · CMA-UG · BNR Rwanda · CMA-RW · NBE Ethiopia · ECMA · BRB Burundi · BCD Djibouti · CBS-SO Somalia · BoSS | KE-CIRT/CC · ETHCERT · TZNCERT · NITA-U",
}
CYBER_REGION_META["southern-africa"] = {
    "title": "Southern Africa — Cyber Intelligence",
    "bodies": "SARB · PA-SA · FSCA · BNA Angola · CMC-AO · BoB Botswana · NBFIRA · CBE-SZ · FSRA-SZ · CBL-LS · RBM Malawi · BM Mozambique · BoN · NAMFISA · BoZ · SEC-ZM · RBZ · SECZ | CSIRT-SA · SARB Prudential · RBZ-CERT · NAMCERT",
}
CYBER_REGION_META["central-africa"] = {
    "title": "Central Africa — Cyber Intelligence",
    "bodies": "BEAC · COBAC · COSUMAF · BCC DRC · BCSTP | COBAC Cyber · ANTIC Cameroon · BCC Fintech Unit",
}
CYBER_REGION_META["central-asia"] = {
    "title": "Central Asia — Cyber Intelligence",
    "bodies": "NBK · ARDFM · AFSA AIFC · CBU Uzbekistan · NAPP · NBKR · FMRSS · NBT Tajikistan · CBT Turkmenistan | KZ-CERT · AFSA CyberLab · UzCERT",
}
CYBER_REGION_META["caucasus"] = {
    "title": "Caucasus — Cyber Intelligence",
    "bodies": "NBG Georgia · CBA Armenia · CBAR Azerbaijan | CERT-GE · CERT-AM · AzCERT · CBAR CyberUnit",
}

CYBER_REGION_META["indian-ocean"] = {
    "title": "Indian Ocean Islands — Cyber Intelligence",
    "bodies": "BOM Mauritius · FSC-MU · CBS Seychelles · FSA-SC · MMA Maldives · CMDA · BCC-KM Comoros · BFM Madagascar · CSBF Madagascar | CERT-MU · FSC CyberUnit · FSA-SC Cyber",
}
CYBER_REGION_META["pacific-islands"] = {
    "title": "Pacific Islands — Cyber Intelligence",
    "bodies": "RBF Fiji · BPNG · SCPNG · RBV Vanuatu · VFSC · CBSI Solomon Islands · CBS-WS Samoa · SIFA · NRBT Tonga · FSC-CK Cook Islands · FIC-PW Palau | PIRT · RBF CyberUnit · BPNG Cyber",
}
