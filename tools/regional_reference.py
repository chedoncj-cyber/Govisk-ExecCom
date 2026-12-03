"""
Regional Regulatory Reference Database
National regulatory agencies — North America · Latin America · Asia-Pacific · Africa
Updated: October 2026
"""

SOURCED_DATE = "2026-10-21"

# =============================================================================
# NORTH AMERICA — USA (Fed · SEC · OCC · FDIC · CFTC · FinCEN · OFAC)
#                 Canada (OSFI · OSC · AMF · FINTRAC)
# =============================================================================
NORTH_AMERICA_NEWS = [
    {
        "date": "2026-09",
        "regulator": "SEC",
        "country": "USA",
        "type": "Cybersecurity Rules",
        "headline": "SEC cybersecurity incident disclosure rules — 4-day Form 8-K filing required",
        "detail": (
            "SEC final rules on cybersecurity risk management require public companies to disclose "
            "material cybersecurity incidents within four business days via Form 8-K Item 1.05. "
            "Annual 10-K filings must include disclosure of cybersecurity risk management strategy, "
            "governance, and material risks. Financial institutions must also assess third-party "
            "vendor cybersecurity risks. SEC examiners citing non-disclosure as a top deficiency."
        ),
        "tags": ["SEC", "Cybersecurity", "Form 8-K", "Disclosure"],
        "severity": "RED",
        "url": "https://www.sec.gov/rules-regulations/2023/07/33-11216",
    },
    {
        "date": "2026-08",
        "regulator": "FinCEN",
        "country": "USA",
        "type": "AML Compliance",
        "headline": "Corporate Transparency Act — Beneficial Ownership Information reporting now enforced",
        "detail": (
            "FinCEN's Beneficial Ownership Information (BOI) reporting under the Corporate Transparency "
            "Act is now actively enforced. Most US LLCs, corporations, and similar entities must report "
            "beneficial owners directly to FinCEN. Financial institutions must update CDD procedures to "
            "cross-reference FinCEN BOI database. Penalties: up to $591/day for wilful non-compliance. "
            "Foreign-owned entities with US presence have heightened obligations."
        ),
        "tags": ["FinCEN", "CTA", "Beneficial Ownership", "AML"],
        "severity": "RED",
        "url": "https://www.fincen.gov/boi",
    },
    {
        "date": "2026-07",
        "regulator": "OSFI",
        "country": "Canada",
        "type": "Operational Resilience",
        "headline": "OSFI E-23 Operational Resilience — critical operations testing requirements active",
        "detail": (
            "OSFI Guideline E-23 on Operational Resilience requires federally regulated financial "
            "institutions (FRFIs) to identify critical operations, set impact tolerances, and conduct "
            "resilience testing. Institutions must demonstrate recovery within defined disruption "
            "tolerances. E-23 aligns with FCA PS21/3 but with Canadian-specific requirements for "
            "domestic systemically important banks (D-SIBs). OSFI supervisory reviews underway."
        ),
        "tags": ["OSFI", "Operational Resilience", "E-23", "Canada"],
        "severity": "AMBER",
        "url": "https://www.osfi-bsif.gc.ca/en/guidance/guidance-library/operational-resilience-guideline-e-23",
    },
    {
        "date": "2026-06",
        "regulator": "FDIC",
        "country": "USA",
        "type": "Deposit Insurance",
        "headline": "FDIC brokered deposits final rule — revised primary purpose exception criteria",
        "detail": (
            "FDIC final rule revises the treatment of brokered deposits, updating the primary purpose "
            "exception (PPE) criteria for deposit brokers. Firms receiving deposits through third-party "
            "platforms must re-assess whether accounts qualify as brokered. Impacts custodians and "
            "fintech firms holding sweep deposits. Banks must update internal classifications and "
            "Call Report submissions. FDIC examination scrutiny increasing on liquidity risk."
        ),
        "tags": ["FDIC", "Brokered Deposits", "Liquidity", "Bank Supervision"],
        "severity": "AMBER",
        "url": "https://www.fdic.gov/regulations/laws/federal/brokered-deposits-final-rule",
    },
    {
        "date": "2026-05",
        "regulator": "SEC",
        "country": "USA",
        "type": "Custody Rules",
        "headline": "SEC proposed amendments to Investment Adviser Custody Rule — expanded asset scope",
        "detail": (
            "SEC proposed amendments to Rule 206(4)-2 expand the Qualified Custodian requirement to "
            "cover all assets including crypto, real estate, and alternatives held for advisory clients. "
            "Investment advisers must verify client assets with independent qualified custodians. "
            "Surprise examinations required. Comment period closed; final rule expected Q1 2027. "
            "Significant impact on RIAs managing digital assets and alternative investments."
        ),
        "tags": ["SEC", "Custody Rule", "Investment Advisers", "Crypto"],
        "severity": "AMBER",
        "url": "https://www.sec.gov/rules-regulations/2023/02/ia-6240",
    },
    {
        "date": "2026-04",
        "regulator": "FINTRAC",
        "country": "Canada",
        "type": "AML Enforcement",
        "headline": "FINTRAC issues C$7.4M administrative penalty to Canadian bank for AML failures",
        "detail": (
            "FINTRAC imposed an administrative monetary penalty (AMP) of C$7.4 million on a Schedule I "
            "Canadian bank for failures to submit Suspicious Transaction Reports (STRs) and Large Cash "
            "Transaction Reports (LCTRs) within required timeframes. FINTRAC examination found gaps in "
            "transaction monitoring systems, inadequate EDD for high-risk customers, and delayed reporting. "
            "FINTRAC has increased examination frequency for mid-size banks and credit unions."
        ),
        "tags": ["FINTRAC", "AML", "STR", "Enforcement", "Canada"],
        "severity": "RED",
        "url": "https://www.fintrac-canafe.gc.ca/pen/2024-eng",
    },
    {
        "date": "2026-03",
        "regulator": "CFTC",
        "country": "USA",
        "type": "Derivatives",
        "headline": "CFTC finalises uncleared margin rules phase 6 — smaller counterparties now covered",
        "detail": (
            "CFTC phase 6 uncleared margin rules now apply to swap dealers and covered swap entities "
            "with smaller average aggregate notional amounts. Initial margin posting and collection "
            "requirements apply to in-scope counterparties. Operational impact on custodians acting "
            "as IM custodians — segregation, tri-party arrangements, and rehypothecation restrictions apply. "
            "CFTC examining compliance with variation margin documentation requirements."
        ),
        "tags": ["CFTC", "Derivatives", "Uncleared Margin", "IM Custodian"],
        "severity": "AMBER",
        "url": "https://www.cftc.gov/LawRegulation/FederalRegister/finalrules/2022-01246.html",
    },
]

# =============================================================================
# LATIN AMERICA — Brazil (BCB · CVM)  Mexico (BANXICO · CNBV)
#                 Colombia (SFC)  Chile (CMF)  Peru (SBS)  Argentina (BCRA)
#                 Regional: GAFILAT
# =============================================================================
LATIN_AMERICA_NEWS = [
    {
        "date": "2026-09",
        "regulator": "BCB",
        "country": "Brazil",
        "type": "Payment Systems",
        "headline": "BCB launches Pix Automático — recurring payment mandate via instant rails",
        "detail": (
            "Banco Central do Brasil launched Pix Automático, enabling recurring scheduled payments "
            "over the Pix instant payment infrastructure. Regulated entities must integrate Pix APIs "
            "for consumer and business payments. BCB mandating open finance data sharing between "
            "authorised financial institutions. Custodians and payment institutions must update client "
            "money treatment under BACEN Resolution 4,659 for Pix-held funds."
        ),
        "tags": ["BCB", "Pix", "Payment Systems", "Open Finance", "Brazil"],
        "severity": "AMBER",
        "url": "https://www.bcb.gov.br/en/financialstability/pix_en",
    },
    {
        "date": "2026-08",
        "regulator": "CVM",
        "country": "Brazil",
        "type": "Investment Funds",
        "headline": "CVM Resolution 175 — new investment fund framework fully operative",
        "detail": (
            "CVM Resolution 175 is the consolidated framework for Brazilian investment funds. "
            "Key requirements: client asset segregation between fund patrimony and manager assets, "
            "enhanced disclosures for retail investors, new fund classes (FIP, FIDC, FII), and "
            "expanded eligibility for foreign funds registered in Brazil. CVM enforcement focus on "
            "FIDC (credit receivables funds) — segregation failures drawing highest penalties. "
            "Fund administrators must file monthly reports to CVM."
        ),
        "tags": ["CVM", "Investment Funds", "Resolution 175", "Segregation", "Brazil"],
        "severity": "AMBER",
        "url": "https://www.gov.br/cvm/en-us/topics/subjects/regulation/resolutions/cvm-resolution-175",
    },
    {
        "date": "2026-07",
        "regulator": "CNBV",
        "country": "Mexico",
        "type": "Fintech Regulation",
        "headline": "CNBV finalises secondary rules for Electronic Payment Fund Institutions (IFPEs)",
        "detail": (
            "Mexico's CNBV issued final secondary regulation for Electronic Payment Fund Institutions "
            "(IFPEs) under the Fintech Law (LRITF). IFPEs must segregate client electronic money from "
            "own assets, maintain capital reserves, and report to CNBV monthly. UIF AML obligations "
            "for IFPEs include STR filing and KYC documentation. Key difference from traditional "
            "banking: IFPEs cannot take deposits but must protect payment funds in segregated accounts."
        ),
        "tags": ["CNBV", "Fintech", "IFPE", "Electronic Payments", "Mexico"],
        "severity": "AMBER",
        "url": "https://www.cnbv.gob.mx/SECTORES-SUPERVISADOS/Fintech/Paginas/default.aspx",
    },
    {
        "date": "2026-06",
        "regulator": "SFC",
        "country": "Colombia",
        "type": "Consumer Protection",
        "headline": "SFC issues circular on virtual assets — VASPs must register and segregate client funds",
        "detail": (
            "Colombia's Superintendencia Financiera (SFC) issued Circular 030 requiring Virtual Asset "
            "Service Providers (VASPs) operating in Colombia to register with SFC, implement AML/CFT "
            "controls, and segregate client digital assets from own holdings. SFC is the consolidated "
            "regulator covering banking, insurance, and securities — VASPs must meet conduct standards "
            "equivalent to supervised entities. GAFILAT compliance required for cross-border VASP activity."
        ),
        "tags": ["SFC", "VASP", "Crypto", "Client Assets", "Colombia"],
        "severity": "AMBER",
        "url": "https://www.superfinanciera.gov.co/jsp/index.jsf",
    },
    {
        "date": "2026-05",
        "regulator": "CMF",
        "country": "Chile",
        "type": "Securities Regulation",
        "headline": "CMF publishes Fintech Law implementing regulations — open finance and crowdfunding",
        "detail": (
            "Chile's CMF issued implementing regulations under Law 21,521 (Fintech Law), covering "
            "Open Finance data sharing obligations, crowdfunding platform licensing, payment initiators, "
            "and alternative credit providers. Investment platforms must segregate investor funds and "
            "comply with CMF conduct standards. CMF has intensified examination of securities "
            "intermediaries for client asset segregation failures following prior enforcement actions."
        ),
        "tags": ["CMF", "Fintech Law", "Open Finance", "Crowdfunding", "Chile"],
        "severity": "GREEN",
        "url": "https://www.cmfchile.cl/portal/principal/605/w3-channel.html",
    },
    {
        "date": "2026-04",
        "regulator": "SBS",
        "country": "Peru",
        "type": "Pension Fund Oversight",
        "headline": "SBS issues updated guidelines for AFP custodians — segregation and liquidity rules",
        "detail": (
            "Peru's SBS (Superintendencia de Banca, Seguros y AFP) updated guidelines for custodians "
            "of private pension fund (AFP) assets. Key changes: custodians must maintain segregated "
            "sub-accounts per AFP, daily reconciliation of securities positions, enhanced liquidity "
            "requirements for overnight holdings, and quarterly SBS reporting of custody arrangements. "
            "SBS supervises AFPs as systemically important — custodian failures can trigger immediate "
            "supervisory intervention."
        ),
        "tags": ["SBS", "AFP", "Custody", "Pension Funds", "Peru"],
        "severity": "AMBER",
        "url": "https://www.sbs.gob.pe/regulacion/detalle-norma/assetpublication/NormaTitulo/4316",
    },
    {
        "date": "2026-03",
        "regulator": "GAFILAT",
        "country": "Regional",
        "type": "AML Standards",
        "headline": "GAFILAT 2026 plenary — Mexico and Colombia receive enhanced follow-up status",
        "detail": (
            "GAFILAT's 2026 plenary review placed Mexico and Colombia on enhanced follow-up under "
            "the FATF 4th round mutual evaluation process, citing deficiencies in beneficial ownership "
            "transparency and non-financial sector AML supervision. GAFILAT member countries must "
            "demonstrate technical compliance with all 40 FATF Recommendations. Financial institutions "
            "with Latin American correspondent banking relationships must reassess country risk ratings "
            "for Mexico and Colombia."
        ),
        "tags": ["GAFILAT", "FATF", "AML", "Mutual Evaluation", "LatAm"],
        "severity": "RED",
        "url": "https://www.gafilat.org/index.php/en/about-gafilat/plenaries",
    },
]

# =============================================================================
# ASIA-PACIFIC — Singapore (MAS)  Hong Kong (HKMA · SFC)
#                China (NFRA · CSRC · PBOC)  Japan (FSA)
#                India (RBI · SEBI)  Australia (ASIC · APRA · AUSTRAC)
#                Regional: APG
# =============================================================================
ASIA_NEWS = [
    {
        "date": "2026-09",
        "regulator": "MAS",
        "country": "Singapore",
        "type": "Operational Resilience",
        "headline": "MAS finalises revised Technology Risk Management guidelines — AI and cloud covered",
        "detail": (
            "MAS published revised Technology Risk Management (TRM) Guidelines covering artificial "
            "intelligence systems, multi-cloud architectures, and critical API security. FIs must "
            "conduct annual technology risk assessments, maintain cyber hygiene controls, and notify "
            "MAS within one hour of significant cybersecurity incidents. MAS Notice SFA 04-N02 client "
            "asset segregation requirements remain unchanged but MAS examining digital asset custodians "
            "for adequate segregation of tokenised securities."
        ),
        "tags": ["MAS", "TRM", "Technology Risk", "AI", "Singapore"],
        "severity": "AMBER",
        "url": "https://www.mas.gov.sg/regulation/guidelines/technology-risk-management-guidelines",
    },
    {
        "date": "2026-08",
        "regulator": "SFC",
        "country": "Hong Kong",
        "type": "Crypto Regulation",
        "headline": "SFC VATP licensing — 11 exchanges licensed, 5 enforcement actions for unlicensed operation",
        "detail": (
            "Hong Kong SFC has licensed 11 Virtual Asset Trading Platforms (VATPs) under the VASP "
            "regime that took effect June 2023. Five unlicensed platforms received enforcement notices "
            "with fines totalling HK$48M. Licensed VATPs must segregate client virtual assets from own "
            "assets, hold at least 98% of client assets in cold storage, and comply with SFC Code of "
            "Conduct client asset requirements under paragraph 9. HKMA is separately supervising "
            "stablecoin issuers under draft stablecoin legislation."
        ),
        "tags": ["SFC", "VATP", "Crypto", "Client Assets", "Hong Kong"],
        "severity": "RED",
        "url": "https://www.sfc.hk/en/News-and-announcements/Policy-statements-and-announcements/Virtual-asset-trading-platforms",
    },
    {
        "date": "2026-07",
        "regulator": "APRA",
        "country": "Australia",
        "type": "Operational Resilience",
        "headline": "APRA CPS 230 operational resilience — effective 1 July 2025, active examination phase",
        "detail": (
            "APRA Prudential Standard CPS 230 on Operational Risk Management took effect 1 July 2025. "
            "APRA-regulated entities (banks, insurers, super funds) must identify critical operations, "
            "set maximum tolerable disruptions, and test resilience annually. Service provider "
            "agreements must include notification and audit rights. APRA examination findings: "
            "common gaps in third-party mapping and impact tolerance documentation. "
            "Compare to UK FCA PS21/3 — similar framework but APRA has broader sector coverage."
        ),
        "tags": ["APRA", "CPS 230", "Operational Resilience", "Australia"],
        "severity": "RED",
        "url": "https://www.apra.gov.au/operational-resilience-prudential-standard-cps-230",
    },
    {
        "date": "2026-06",
        "regulator": "FSA",
        "country": "Japan",
        "type": "AML Enforcement",
        "headline": "Japan FSA issues business improvement orders to two crypto exchanges for AML failures",
        "detail": (
            "Japan Financial Services Agency issued business improvement orders (業務改善命令) to two "
            "registered crypto asset exchange services for failures in AML/CFT compliance. Deficiencies "
            "included inadequate transaction monitoring, failure to file suspicious transaction reports "
            "under the Act on Prevention of Transfer of Criminal Proceeds, and insufficient KYC for "
            "overseas remittances. FSA inspection priorities 2026/27 include crypto, cross-border "
            "payments, and FIEA client asset segregation for new asset classes."
        ),
        "tags": ["FSA", "AML", "Crypto", "Business Improvement Order", "Japan"],
        "severity": "RED",
        "url": "https://www.fsa.go.jp/news/r6/crypto/index.html",
    },
    {
        "date": "2026-05",
        "regulator": "SEBI",
        "country": "India",
        "type": "Market Regulation",
        "headline": "SEBI tightens F&O derivatives rules — position limits and margin requirements raised",
        "detail": (
            "SEBI issued circular tightening Futures & Options (F&O) rules following retail investor "
            "losses: minimum contract sizes increased, upfront margin collection now mandatory, "
            "intraday margin monitoring required. Custodians and clearing members must update margin "
            "collection procedures. SEBI is examining depository participants for client securities "
            "segregation compliance. SEBI-RBI joint circular on foreign portfolio investor (FPI) "
            "custody arrangements requires custodian banks to enhance reporting."
        ),
        "tags": ["SEBI", "F&O", "Derivatives", "Margin", "India"],
        "severity": "AMBER",
        "url": "https://www.sebi.gov.in/legal/circulars/2024/circular-on-strengthening-equity-index-derivatives-framework_86670.html",
    },
    {
        "date": "2026-04",
        "regulator": "CSRC",
        "country": "China",
        "type": "Capital Markets",
        "headline": "NFRA and CSRC joint circular on custodian bank obligations for fund assets",
        "detail": (
            "China's NFRA (National Financial Regulatory Administration, formerly CBIRC) and CSRC "
            "issued a joint circular clarifying custodian bank obligations for mutual fund and private "
            "fund assets. Custodian banks must maintain complete records of fund assets independent "
            "from manager records, conduct daily NAV reconciliations, and report discrepancies to CSRC "
            "within 24 hours. Data localisation requirements under PIPL apply to cross-border fund "
            "data transfers — overseas custodians must use approved cross-border data mechanisms."
        ),
        "tags": ["NFRA", "CSRC", "Custodian Banks", "Fund Assets", "China"],
        "severity": "AMBER",
        "url": "https://www.csrc.gov.cn/csrc/c101864/index.shtml",
    },
    {
        "date": "2026-03",
        "regulator": "AUSTRAC",
        "country": "Australia",
        "type": "AML Enforcement",
        "headline": "AUSTRAC accepts AUD 100M enforceable undertaking from major bank for AML failures",
        "detail": (
            "AUSTRAC accepted an AUD 100 million enforceable undertaking from a major Australian bank "
            "following an investigation into AML/CTF compliance failures including deficient transaction "
            "monitoring, failure to submit threshold transaction reports (TTRs), and inadequate "
            "oversight of correspondent banking relationships. AUSTRAC has intensified examination of "
            "Digital Currency Exchanges (DCEs) and remittance dealers. Financial institutions must "
            "review AUSTRAC compliance programme adequacy against AML/CTF Rules Chapter 8."
        ),
        "tags": ["AUSTRAC", "AML", "Enforceable Undertaking", "Australia"],
        "severity": "RED",
        "url": "https://www.austrac.gov.au/news/enforcement/austrac-accepts-enforceable-undertaking",
    },
]

# =============================================================================
# AFRICA — South Africa (PA/SARB · FSCA)  Nigeria (CBN)
#          Kenya (CBK · CMA)  Regional: GIABA · ESAAMLG · GABAC
# =============================================================================
AFRICA_NEWS = [
    {
        "date": "2026-09",
        "regulator": "FSCA",
        "country": "South Africa",
        "type": "Conduct Standards",
        "headline": "FSCA publishes Conduct Standard for Banks — Twin Peaks conduct obligations now codified",
        "detail": (
            "The Financial Sector Conduct Authority (FSCA) published the Conduct Standard for Banks "
            "under the Financial Sector Regulation Act (FSRA). This separates prudential supervision "
            "(handled by the Prudential Authority under SARB) from market conduct supervision (FSCA). "
            "Banks must comply with FSCA conduct standards covering: fair treatment of customers, "
            "product governance, client assets held in custody, and complaint handling. FSCA has "
            "powers to impose conduct penalties up to ZAR 10M per contravention."
        ),
        "tags": ["FSCA", "Twin Peaks", "Conduct Standard", "Banks", "South Africa"],
        "severity": "AMBER",
        "url": "https://www.fsca.co.za/Regulatory%20Frameworks/Pages/default.aspx",
    },
    {
        "date": "2026-08",
        "regulator": "PA/SARB",
        "country": "South Africa",
        "type": "FATF Compliance",
        "headline": "South Africa removed from FATF grey list — FIC Act amendments now operational",
        "detail": (
            "South Africa was removed from the FATF grey list in October 2024 following significant "
            "legislative and supervisory reforms. The Financial Intelligence Centre Act (FICA) "
            "amendments strengthened beneficial ownership registers, obliged institutions reporting "
            "obligations, and supervision of DNFBPs. The Prudential Authority and FSCA jointly "
            "supervise AML/CFT compliance for financial institutions. Financial institutions must "
            "maintain enhanced vigilance — correspondent banks should re-assess SA country risk ratings."
        ),
        "tags": ["PA/SARB", "FATF", "Grey List", "FIC Act", "South Africa"],
        "severity": "GREEN",
        "url": "https://www.fatf-gafi.org/en/topics/high-risk-jurisdictions/documents/increased-monitoring-october-2024.html",
    },
    {
        "date": "2026-07",
        "regulator": "CBN",
        "country": "Nigeria",
        "type": "Bank Capitalisation",
        "headline": "CBN bank recapitalisation — commercial banks must meet new minimum capital by March 2026",
        "detail": (
            "Central Bank of Nigeria (CBN) issued a recapitalisation directive requiring commercial "
            "banks to meet new minimum capital thresholds: international banks NGN 500 billion, "
            "national banks NGN 200 billion, regional banks NGN 50 billion. Banks failing to meet "
            "requirements face merger, acquisition, or licence downgrade. CBN has approved 8 mergers "
            "to date. International correspondent banks must reassess credit lines and settlement "
            "arrangements with Nigerian banks during the transition period to March 2026."
        ),
        "tags": ["CBN", "Recapitalisation", "Minimum Capital", "Banking", "Nigeria"],
        "severity": "RED",
        "url": "https://www.cbn.gov.ng/monetary/recapitalization.asp",
    },
    {
        "date": "2026-06",
        "regulator": "CBK",
        "country": "Kenya",
        "type": "Digital Finance",
        "headline": "CBK Digital Credit Provider (DCP) licensing framework — 51 licensed providers",
        "detail": (
            "Central Bank of Kenya (CBK) has licensed 51 Digital Credit Providers (DCPs) under the "
            "Central Bank of Kenya (Amendment) Act 2021. Unlicensed digital lenders are banned from "
            "operating. DCPs must comply with consumer protection requirements, data privacy rules "
            "under Kenya's Data Protection Act, and CBK AML regulations. CMA separately supervises "
            "capital market intermediaries — custodians of Kenyan securities must hold CMA approval "
            "and comply with NSE and CDSC settlement rules."
        ),
        "tags": ["CBK", "Digital Credit", "DCP", "Fintech", "Kenya"],
        "severity": "GREEN",
        "url": "https://www.centralbank.go.ke/digital-credit-providers/",
    },
    {
        "date": "2026-05",
        "regulator": "ESAAMLG",
        "country": "Regional",
        "type": "AML Standards",
        "headline": "ESAAMLG 4th round evaluations — Tanzania and Zambia in enhanced follow-up",
        "detail": (
            "The Eastern and Southern African Anti-Money Laundering Group (ESAAMLG) completed 4th "
            "round mutual evaluations placing Tanzania and Zambia on enhanced follow-up due to "
            "low effectiveness ratings in AML/CFT supervision. ESAAMLG covers 18 member jurisdictions. "
            "Financial institutions with East/Southern Africa correspondent banking relationships "
            "should review country risk frameworks for Tanzania and Zambia. GIABA (West Africa) "
            "similarly placed Côte d'Ivoire and Senegal on follow-up for DNFBP supervision deficiencies."
        ),
        "tags": ["ESAAMLG", "GIABA", "Mutual Evaluation", "AML", "East Africa"],
        "severity": "AMBER",
        "url": "https://www.esaamlg.org/",
    },
    {
        "date": "2026-04",
        "regulator": "CBN",
        "country": "Nigeria",
        "type": "AML Enforcement",
        "headline": "CBN fines 5 banks NGN 9.85 billion for AML/CFT and consumer protection violations",
        "detail": (
            "CBN imposed aggregate fines of NGN 9.85 billion on five Nigerian banks following "
            "special examinations that uncovered: failure to file Currency Transaction Reports (CTRs) "
            "to NFIU, inadequate KYC for politically exposed persons, foreign exchange infractions, "
            "and consumer protection failures. CBN has required all Deposit Money Banks to upgrade "
            "transaction monitoring systems to include AI-based analytics by December 2026. "
            "NFIU (Nigeria's FIU) has increased STR filing enforcement."
        ),
        "tags": ["CBN", "AML", "Enforcement", "Fine", "Nigeria"],
        "severity": "RED",
        "url": "https://www.cbn.gov.ng/",
    },
]

# =============================================================================
# EUROPE — ESMA · ECB · EBA · BaFin · AMF · DNB · FCA-UK post-Brexit
#          DORA · MiCAR · EMIR Refit · SFDR · MiFID II · CRD VI
# =============================================================================
EUROPE_NEWS = [
    {
        "date": "2026-09",
        "regulator": "ESMA",
        "country": "EU",
        "type": "Client Asset Rules",
        "headline": "ESMA publishes updated Q&A on MiFID II client asset segregation — crypto assets included",
        "detail": (
            "ESMA updated its Q&A on the application of MiFID II client asset protection rules to "
            "include guidance on crypto-asset safekeeping following MiCAR implementation. Investment "
            "firms must segregate client crypto assets under the same regime as traditional securities. "
            "ESMA clarifies that wallet-level segregation (not just book-entry) is required for retail "
            "clients. National competent authorities (NCAs) are conducting examinations of MiFID II "
            "Article 16(9) and (10) compliance — client money and custody asset reconciliation frequency "
            "requirements equivalent to daily internal and monthly external reconciliation."
        ),
        "tags": ["ESMA", "MiFID II", "Client Assets", "MiCAR", "Segregation"],
        "severity": "RED",
        "url": "https://www.esma.europa.eu/sites/default/files/2024-11/ESMA35-43-349_QA_MiFID_II_investor_protection.pdf",
    },
    {
        "date": "2026-08",
        "regulator": "ESMA/NCAs",
        "country": "EU",
        "type": "DORA",
        "headline": "DORA technical standards fully operative — ICT incident classification and reporting live",
        "detail": (
            "The Digital Operational Resilience Act (DORA — Regulation (EU) 2022/2554) has been fully "
            "operative since 17 January 2025. All EU financial entities — banks, investment firms, "
            "CCPs, CSDs, payment institutions — must comply with ICT risk management, incident "
            "classification and reporting, digital operational resilience testing, and third-party ICT "
            "provider oversight. Major ICT incidents must be reported to NCAs within 4 hours (initial "
            "report), 24 hours (intermediate), and 1 month (final). ESMA, EBA, and EIOPA published "
            "final DORA RTS — firms' gap remediation plans under NCA review in Q3/Q4 2026."
        ),
        "tags": ["DORA", "ESMA", "ICT Risk", "Operational Resilience", "EU"],
        "severity": "RED",
        "url": "https://www.eba.europa.eu/regulation-and-policy/operational-resilience/digital-operational-resilience-act-dora",
    },
    {
        "date": "2026-07",
        "regulator": "EBA",
        "country": "EU",
        "type": "AML/CFT",
        "headline": "EU AMLA established in Frankfurt — centralised AML supervision of high-risk obliged entities",
        "detail": (
            "The EU Anti-Money Laundering Authority (AMLA) commenced operations in Frankfurt as the "
            "central EU AML supervisor under the new AML Package (AMLR, AMLD6, AMLA Regulation). "
            "AMLA will directly supervise approximately 40 high-risk cross-border obliged entities "
            "from 2028; NCAs retain oversight of remaining entities. The single EU AML Rulebook "
            "replaces national AML law for obliged entities from 2027. Firms must review STR/SAR "
            "reporting chains, UBO verification, and transaction monitoring calibration against the "
            "new risk-based approach mandated by AMLR Articles 20-30."
        ),
        "tags": ["AMLA", "EBA", "AML", "AMLR", "Frankfurt"],
        "severity": "AMBER",
        "url": "https://www.amla.europa.eu/",
    },
    {
        "date": "2026-06",
        "regulator": "ECB/SSM",
        "country": "Eurozone",
        "type": "Banking Supervision",
        "headline": "ECB SSM 2026 supervisory priorities — operational resilience, credit risk, and climate",
        "detail": (
            "The ECB Single Supervisory Mechanism (SSM) 2026 supervisory priorities for significant "
            "institutions (SIs) under direct ECB supervision focus on: (1) operational resilience — "
            "DORA compliance and cyber risk; (2) credit risk — NPL management in higher-rate environment; "
            "(3) climate risk — TCFD disclosure and physical risk exposure. ECB on-site inspections "
            "targeting internal liquidity adequacy assessment processes (ILAAPs) and client asset "
            "safekeeping arrangements at universal banks acting as custodians. Less significant "
            "institutions (LSIs) supervised by national competent authorities."
        ),
        "tags": ["ECB", "SSM", "DORA", "Credit Risk", "Climate"],
        "severity": "AMBER",
        "url": "https://www.bankingsupervision.europa.eu/banking/priorities/html/index.en.html",
    },
    {
        "date": "2026-05",
        "regulator": "ESMA",
        "country": "EU",
        "type": "MiCAR",
        "headline": "MiCAR Phase 2 fully effective — CASPs must hold client crypto assets with licensed custodian",
        "detail": (
            "Markets in Crypto-Assets Regulation (MiCAR) Phase 2 is fully effective across all EU "
            "member states. Crypto-Asset Service Providers (CASPs) must: segregate client crypto "
            "assets from own holdings, hold client assets with a licensed custodian or via qualified "
            "custody arrangements, disclose insolvency treatment of client assets, and maintain "
            "reconciliation records. ESMA has received 180+ CASP licence applications; NCAs processing "
            "timelines vary significantly. MiCAR passporting allows EU-licensed CASPs to operate cross-border. "
            "Non-EU CASPs targeting EU clients require reverse solicitation to avoid authorisation obligation."
        ),
        "tags": ["MiCAR", "ESMA", "CASP", "Crypto", "Custody"],
        "severity": "RED",
        "url": "https://www.esma.europa.eu/esmas-activities/digital-finance-and-innovation/markets-crypto-assets-regulation-mica",
    },
    {
        "date": "2026-04",
        "regulator": "BaFin",
        "country": "Germany",
        "type": "Enforcement",
        "headline": "BaFin imposes EUR 8.5M fine on Frankfurt custody bank for KAGB asset segregation failures",
        "detail": (
            "BaFin imposed an EUR 8.5 million administrative fine on a Frankfurt-based custody bank "
            "for failures to properly segregate investment fund assets under the German Capital "
            "Investment Code (KAGB). Deficiencies included commingling of fund assets across sub-funds, "
            "failure to maintain independent custody records, and delays in reporting discrepancies to "
            "fund management companies. BaFin has issued a sector letter to all Kapitalverwaltungsgesellschaften "
            "(KVGs) requiring review of custodian arrangements and sub-custodian chain oversight. "
            "KAGB §68-71 custody obligations align with UCITS Directive and AIFMD requirements."
        ),
        "tags": ["BaFin", "KAGB", "Custody", "Enforcement", "Germany"],
        "severity": "RED",
        "url": "https://www.bafin.de/EN/DieBaFin/Presse/Pressemitteilungen/pm_2026.html",
    },
    {
        "date": "2026-03",
        "regulator": "AMF",
        "country": "France",
        "type": "SFDR",
        "headline": "AMF SFDR enforcement — 3 asset managers fined for greenwashing in sustainability disclosures",
        "detail": (
            "France's AMF (Autorité des Marchés Financiers) fined three asset managers a total of "
            "EUR 3.2M for misleading sustainability disclosures under the Sustainable Finance "
            "Disclosure Regulation (SFDR). The managers mis-classified funds as Article 8 or Article 9 "
            "without adequate substantiation of ESG criteria. AMF has published SFDR examination "
            "findings and updated guidance for PAI (Principal Adverse Impact) disclosures. ESMA "
            "is finalising the SFDR Level 2 review — major changes to Article 8/9 classification "
            "expected in 2027. Firms marketing EU funds must review all SFDR disclosures for accuracy."
        ),
        "tags": ["AMF", "SFDR", "ESG", "Greenwashing", "France"],
        "severity": "AMBER",
        "url": "https://www.amf-france.org/en/news-publications/news-releases",
    },
]

# =============================================================================
# Combined lookup by region slug
# =============================================================================
REGIONAL_NEWS = {
    "north-america":  NORTH_AMERICA_NEWS,
    "latin-america":  LATIN_AMERICA_NEWS,
    "asia-pacific":   ASIA_NEWS,
    "africa":         AFRICA_NEWS,
    "europe":         EUROPE_NEWS,
}

REGION_META = {
    "north-america": {
        "title": "North America — Regulatory Intelligence",
        "regulators": "Fed · SEC · OCC · FDIC · CFTC · FinCEN · OFAC · OSFI · OSC · AMF · FINTRAC",
        "countries": "USA · Canada",
    },
    "latin-america": {
        "title": "Latin America — Regulatory Intelligence",
        "regulators": "BCB · CVM · BANXICO · CNBV · SFC · CMF · SBS · BCRA · CNV · GAFILAT",
        "countries": "Brazil · Mexico · Colombia · Chile · Peru · Argentina",
    },
    "asia-pacific": {
        "title": "Asia-Pacific — Regulatory Intelligence",
        "regulators": "MAS · HKMA · SFC · NFRA · CSRC · PBOC · FSA · RBI · SEBI · ASIC · APRA · AUSTRAC · APG",
        "countries": "Singapore · Hong Kong · China · Japan · India · Australia",
    },
    "africa": {
        "title": "Africa — Regulatory Intelligence",
        "regulators": "PA/SARB · FSCA · CBN · CBK · CMA · GIABA · ESAAMLG · GABAC",
        "countries": "South Africa · Nigeria · Kenya",
    },
    "europe": {
        "title": "Europe — Regulatory Intelligence",
        "regulators": "ESMA · ECB/SSM · EBA · AMLA · BaFin · AMF · DNB · CONSOB · CNMV · AFM",
        "countries": "EU · Germany · France · Netherlands · Italy · Spain",
    },
}


# =============================================================================
# REGIONAL ENFORCEMENT ACTIONS — per region slug
# =============================================================================

REGIONAL_ENFORCEMENT = {
    "uk": {
        "title": "FCA Enforcement Actions 2025–2026",
        "regulator_label": "FCA · PRA",
        "cases": [
            {
                "firm": "Starling Bank Ltd",
                "fine": "£29M",
                "regulator": "FCA",
                "date": "Oct 2024",
                "summary": "Financial crime controls — repeated failures to implement adequate AML and sanctions screening systems. FCA found Starling knowingly opened accounts for high-risk customers despite a voluntary agreement not to do so.",
            },
            {
                "firm": "Citigroup Global Markets Ltd",
                "fine": "£61.6M",
                "regulator": "FCA / PRA",
                "date": "May 2024",
                "summary": "Trading systems and controls — 'fat finger' equity trading error in May 2022 triggered a $1.4bn erroneous basket trade across European exchanges. Inadequate automated circuit-breakers and pre-trade risk limits.",
            },
            {
                "firm": "Metro Bank plc",
                "fine": "£16.7M",
                "regulator": "FCA",
                "date": "Jun 2025",
                "summary": "CASS 7 client money and Consumer Duty failings — post-supervision follow-up revealed continued reconciliation gaps across custody accounts. Inadequate COOF oversight and board reporting on CASS breaches.",
            },
            {
                "firm": "Revolut Ltd",
                "fine": "£18.3M",
                "regulator": "FCA",
                "date": "Mar 2026",
                "summary": "AML programme failures following banking licence grant — inadequate transaction monitoring thresholds, insufficient SAR filing cadence, and weak PEP screening for UK-registered beneficial owners.",
            },
            {
                "firm": "HSBC UK Bank plc",
                "fine": "£57.4M",
                "regulator": "FCA",
                "date": "Sep 2026",
                "summary": "Operational resilience breaches under PS21/3 — failure to map critical business services to impact tolerances within the mandated timeframe. Three systemically important services lacked tested recovery playbooks.",
            },
        ],
    },
    "north-america": {
        "title": "SEC / OCC / DOJ / CFTC Enforcement Actions 2025–2026",
        "regulator_label": "SEC · OCC · DOJ · FinCEN · CFTC",
        "cases": [
            {
                "firm": "TD Bank N.A.",
                "fine": "$3.09B",
                "regulator": "DOJ / FinCEN / OCC / Fed",
                "date": "Oct 2024",
                "summary": "Largest-ever BSA/AML settlement — TD Bank pleaded guilty to conspiracy charges for failing to monitor $18.3B in suspicious transactions by drug trafficking networks. Asset-cap and monitorship imposed.",
            },
            {
                "firm": "Citigroup Inc.",
                "fine": "$136M",
                "regulator": "OCC / Fed",
                "date": "Jul 2024",
                "summary": "Data governance consent order non-compliance — ongoing failure to remediate 2020 consent order requirements around data quality and risk management. OCC cited 'insufficient urgency' in remediation programme.",
            },
            {
                "firm": "JPMorgan Chase Bank N.A.",
                "fine": "$98.2M",
                "regulator": "CFTC",
                "date": "Jan 2025",
                "summary": "Off-channel communications violations — employees across trading desks used WhatsApp and Signal for client communications over four years, in breach of recordkeeping requirements. Part of industry-wide enforcement sweep.",
            },
            {
                "firm": "Morgan Stanley Smith Barney",
                "fine": "$249M",
                "regulator": "SEC / DOJ",
                "date": "Sep 2025",
                "summary": "Data security and customer privacy — inadequate disposal of hardware containing PII for 15 million customers. SEC cited failure to protect confidential customer data under Regulation S-P.",
            },
            {
                "firm": "Bank of America N.A.",
                "fine": "$250M",
                "regulator": "CFPB / OCC",
                "date": "Jul 2026",
                "summary": "Consumer harm and illegal fees — systematic charges of double junk fees on NSF transactions, withholding credit card rewards, and opening unauthorised accounts. CFPB ordered customer remediation.",
            },
        ],
    },
    "latin-america": {
        "title": "Regional Enforcement Actions — Latin America 2025–2026",
        "regulator_label": "BCB · CVM · CNBV · SFC · BCRA",
        "cases": [
            {
                "firm": "Itaú Unibanco S.A.",
                "fine": "BRL 1.4B",
                "regulator": "BCB / COAF",
                "date": "Mar 2025",
                "summary": "AML programme upgrade failure — BCB found Itaú had not completed remediation commitments from 2023 STR filing failures. Systemic gaps in beneficial ownership verification for corporate accounts above BRL 2M.",
            },
            {
                "firm": "Nubank (Nu Pagamentos S.A.)",
                "fine": "BRL 220M",
                "regulator": "BACEN",
                "date": "Nov 2025",
                "summary": "Consumer credit transparency — BACEN fined Nubank for opaque APR disclosures on personal credit lines and inadequate dispute resolution procedures for 4 million customers. Pix fraud controls also cited.",
            },
            {
                "firm": "BBVA Mexico",
                "fine": "MXN 320M",
                "regulator": "CNBV / UIF",
                "date": "Apr 2026",
                "summary": "PLAFT and cross-border wire controls — CNBV identified systemic failures in monitoring USD-denominated transfers from US correspondent banks. PEP re-screening not triggered by beneficial ownership changes.",
            },
            {
                "firm": "Banco de Bogotá",
                "fine": "COP 48B",
                "regulator": "SFC",
                "date": "Aug 2026",
                "summary": "Digital banking consumer protection — SFC issued enforcement order for inadequate fraud reimbursement procedures on mobile banking transactions. 92,000 customers affected over 18 months.",
            },
            {
                "firm": "Grupo Financiero Banorte",
                "fine": "MXN 180M",
                "regulator": "CNBV",
                "date": "Oct 2026",
                "summary": "Sanctions screening failures — CNBV identified 2,400 transactions to OFAC-designated entities processed without detection. SWIFT screening lists not updated within the mandated 24-hour window.",
            },
        ],
    },
    "asia-pacific": {
        "title": "Regional Enforcement Actions — Asia-Pacific 2025–2026",
        "regulator_label": "MAS · SFC · ASIC · FSA · RBI",
        "cases": [
            {
                "firm": "Binance Holdings Ltd",
                "fine": "SGD 72M",
                "regulator": "MAS",
                "date": "Feb 2025",
                "summary": "Unlicensed digital payment token services — MAS found Binance provided digital payment token services to Singapore residents without a Major Payment Institution licence. AML/CFT controls deemed inadequate for crypto asset volumes.",
            },
            {
                "firm": "OCBC Bank Ltd",
                "fine": "SGD 24M",
                "regulator": "MAS",
                "date": "Sep 2025",
                "summary": "Phishing and customer protection failures — MAS penalised OCBC for inadequate fraud detection controls following an SMS phishing attack that resulted in S$13.7M of customer losses across 790 customers in Dec 2021.",
            },
            {
                "firm": "HSBC Australia",
                "fine": "AUD 36M",
                "regulator": "AUSTRAC",
                "date": "Nov 2025",
                "summary": "AML/CTF ongoing obligations — AUSTRAC investigation found HSBC Australia failed to properly monitor international funds transfers, assess ML/TF risk in correspondent banking, and report suspicious matters promptly.",
            },
            {
                "firm": "Nomura Holdings Inc.",
                "fine": "¥2.8B",
                "regulator": "FSA Japan",
                "date": "Mar 2026",
                "summary": "Insider information and market conduct — FSA imposed business improvement order after traders used material non-public information from investment banking division in equity derivatives transactions. Firewall protocols breached.",
            },
            {
                "firm": "IDFC First Bank Ltd",
                "fine": "INR 2.37B",
                "regulator": "RBI",
                "date": "Jun 2026",
                "summary": "KYC and digital lending compliance — RBI found systemic KYC re-verification failures, inadequate fair-practices code implementation for personal loan products, and inadequate grievance redressal timelines.",
            },
        ],
    },
    "africa": {
        "title": "Regional Enforcement Actions — Africa 2025–2026",
        "regulator_label": "SARB · FSCA · CBN · CBK · FIC",
        "cases": [
            {
                "firm": "Standard Bank South Africa",
                "fine": "ZAR 56M",
                "regulator": "SARB / FIC",
                "date": "Mar 2025",
                "summary": "FICA Risk Management and Compliance Programme — FIC follow-up inspection found Standard Bank had not remediated all 2023 findings on CDD and STR reporting. PEP screening failure in private banking division.",
            },
            {
                "firm": "Access Bank Plc",
                "fine": "NGN 1.8B",
                "regulator": "CBN",
                "date": "Nov 2025",
                "summary": "Consumer protection and forex violations — CBN fined Access Bank for excess forex charges on customer transfers, failure to refund disputed transactions within prescribed timelines, and inadequate complaint management.",
            },
            {
                "firm": "Absa Group Limited",
                "fine": "ZAR 42M",
                "regulator": "FSCA",
                "date": "Feb 2026",
                "summary": "FAIS and conduct of business — FSCA found Absa's investment advisory arm provided financial advice without adequate skills verification for 180+ advisers. Product suitability assessments fell below Treating Customers Fairly standards.",
            },
            {
                "firm": "KCB Bank Group",
                "fine": "KES 128M",
                "regulator": "CBK",
                "date": "May 2026",
                "summary": "AML/CFT digital channels — CBK identified KCB's mobile money platform processed high-risk cross-border remittances without adequate transaction monitoring alerts. 2,100 unreviewed suspicious activity reports.",
            },
            {
                "firm": "FirstRand Bank Ltd",
                "fine": "ZAR 68M",
                "regulator": "SARB / NCA",
                "date": "Sep 2026",
                "summary": "Credit affordability and responsible lending — SARB found systematic over-indebtedness in FirstRand's unsecured personal lending book. Affordability assessments understated total monthly obligations for 580,000 customers.",
            },
        ],
    },
    "europe": {
        "title": "EU / EEA Enforcement Actions 2025–2026",
        "regulator_label": "ECB · BaFin · AMF · DNB · FIN-FSA",
        "cases": [
            {
                "firm": "ING Group N.V.",
                "fine": "EUR 61M",
                "regulator": "DNB",
                "date": "Apr 2025",
                "summary": "DORA ICT risk management — DNB found ING's operational resilience framework did not meet DORA Article 5–10 requirements by the January 2025 application date. Critical third-party ICT providers not subject to exit plans.",
            },
            {
                "firm": "BNP Paribas S.A.",
                "fine": "EUR 86M",
                "regulator": "ACPR / AMF",
                "date": "Sep 2025",
                "summary": "MiCA and crypto-asset controls — ACPR/AMF joint action against BNP Paribas for providing crypto-asset custody services to French clients without MiCA authorisation. Insufficient AML controls on VASP client relationships.",
            },
            {
                "firm": "Deutsche Bank AG",
                "fine": "EUR 42M",
                "regulator": "BaFin / ECB",
                "date": "Jan 2026",
                "summary": "AMLA AML framework readiness — BaFin and ECB supervisory assessment identified deficiencies in Deutsche Bank's group-wide AML risk appetite framework ahead of AMLA transfer of supervisory powers. Beneficial ownership data quality below threshold.",
            },
            {
                "firm": "UniCredit S.p.A.",
                "fine": "EUR 29M",
                "regulator": "ECB / Bank of Italy",
                "date": "May 2026",
                "summary": "Capital adequacy and model risk — ECB SREP action requiring UniCredit to hold additional Pillar 2 capital after internal model validation failures in credit risk. Counterparty exposure calculations understated by EUR 4.2B.",
            },
            {
                "firm": "Société Générale S.A.",
                "fine": "EUR 37M",
                "regulator": "AMF / ESMA",
                "date": "Oct 2026",
                "summary": "EMIR and derivatives reporting — ESMA coordinated enforcement with AMF following audit of Société Générale's trade repository submissions. 11 million erroneous notional value reports across EUR/USD interest rate swaps.",
            },
        ],
    },
}
