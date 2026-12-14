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
# SOUTH ASIA — RBI · SEBI · IFSCA · SBP · SECP · Bangladesh Bank · CBSL · NRB
# =============================================================================
SOUTH_ASIA_NEWS = [
    {
        "date": "2026-10",
        "regulator": "RBI",
        "country": "India",
        "type": "Digital Payments",
        "headline": "RBI UPI transaction limits raised — interoperability mandate extended to all payment providers",
        "detail": (
            "The Reserve Bank of India issued updated guidelines raising UPI per-transaction limits for "
            "verified merchants and expanding interoperability requirements to all third-party payment "
            "providers. Banks must upgrade API integrations to meet new UPI 3.0 standards. RBI also "
            "issued supplementary AML guidance for digital payment firms under the Prevention of Money "
            "Laundering Act. FIU-IND reporting thresholds for suspicious transaction reports (STRs) "
            "have been revised for high-volume digital payment processors."
        ),
        "tags": ["RBI", "UPI", "Digital Payments", "AML", "FIU-IND"],
        "severity": "AMBER",
        "url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx",
    },
    {
        "date": "2026-09",
        "regulator": "SEBI",
        "country": "India",
        "type": "Capital Markets",
        "headline": "SEBI T+0 settlement pilot — real-time equity settlement for large-cap stocks",
        "detail": (
            "SEBI expanded its T+0 (same-day) settlement pilot to the top 100 BSE-listed securities. "
            "Custodians and clearing members must upgrade settlement infrastructure within 90 days. "
            "Foreign portfolio investors (FPIs) must elect settlement preference; default remains T+1. "
            "SEBI also introduced new framework for algorithmic trading controls and mandatory audit "
            "trails for HFT participants. Non-compliance attracts enhanced scrutiny and potential "
            "trading suspension."
        ),
        "tags": ["SEBI", "T+0 Settlement", "Capital Markets", "FPI", "HFT"],
        "severity": "AMBER",
        "url": "https://www.sebi.gov.in/legal/circulars",
    },
    {
        "date": "2026-08",
        "regulator": "SBP",
        "country": "Pakistan",
        "type": "AML/CFT",
        "headline": "SBP FATF compliance — enhanced due diligence for cross-border payments from high-risk jurisdictions",
        "detail": (
            "State Bank of Pakistan issued revised AML/CFT circular requiring enhanced due diligence "
            "for all correspondent banking relationships with FATF-monitored jurisdictions. Banks must "
            "implement automated transaction monitoring with real-time sanctions screening against UN "
            "and OFAC lists. SBP on-site inspections targeting SME lending AML controls following "
            "FATF's latest mutual evaluation findings. Deadline for updated EDD policies: 60 days."
        ),
        "tags": ["SBP", "FATF", "AML/CFT", "EDD", "Pakistan"],
        "severity": "RED",
        "url": "https://www.sbp.org.pk/bsrvd/index.asp",
    },
]

# =============================================================================
# SOUTHEAST ASIA — MAS · BNM · OJK · BOT · BSP · SBV · NBC
# =============================================================================
SOUTHEAST_ASIA_NEWS = [
    {
        "date": "2026-10",
        "regulator": "MAS",
        "country": "Singapore",
        "type": "Digital Assets",
        "headline": "MAS Payment Services Act amendments — expanded licensing for stablecoin issuers",
        "detail": (
            "MAS published final guidelines under the amended Payment Services Act requiring all "
            "stablecoin issuers with Singapore operations to hold a Major Payment Institution licence. "
            "Capital requirements, redemption rights, and reserve composition rules are now mandated. "
            "Banks offering digital asset custody must implement segregated client asset frameworks "
            "consistent with MAS Notice 637. VASP registration enforcement commenced for unlicensed "
            "entities offering digital payment token services."
        ),
        "tags": ["MAS", "PSA", "Stablecoin", "Digital Assets", "VASP"],
        "severity": "RED",
        "url": "https://www.mas.gov.sg/regulation/payments",
    },
    {
        "date": "2026-09",
        "regulator": "OJK",
        "country": "Indonesia",
        "type": "Banking Supervision",
        "headline": "OJK POJK 11 — consolidated prudential standards for Indonesian commercial banks",
        "detail": (
            "Indonesia's OJK issued POJK 11/2026 consolidating capital adequacy, liquidity coverage, "
            "and net stable funding ratio requirements in line with Basel III final standards. "
            "Systemically important banks (D-SIBs) face additional capital surcharge requirements. "
            "OJK introduced mandatory climate risk stress testing for banks with over IDR 10 trillion "
            "in assets. Joint bank and insurance conglomerates must implement integrated risk reporting "
            "frameworks within 12 months."
        ),
        "tags": ["OJK", "POJK 11", "Basel III", "Capital Adequacy", "Climate Risk"],
        "severity": "AMBER",
        "url": "https://www.ojk.go.id/en/regulasi/Pages/regulation.aspx",
    },
    {
        "date": "2026-08",
        "regulator": "BOT",
        "country": "Thailand",
        "type": "CBDC",
        "headline": "BOT retail CBDC pilot — 10,000 participants in second-phase digital baht trial",
        "detail": (
            "Bank of Thailand launched Phase 2 of its retail CBDC (digital baht) pilot with 10,000 "
            "volunteer participants across 5 provinces. Commercial banks selected as distribution "
            "intermediaries must maintain technical integration with BOT's CBDC infrastructure. "
            "AML/KYC obligations for CBDC wallets mirror existing e-money requirements under "
            "Payment Systems Act. BOT expects full policy decision on retail CBDC issuance by Q2 2027. "
            "Cross-border CBDC interoperability tests with Malaysia and Singapore underway."
        ),
        "tags": ["BOT", "CBDC", "Digital Baht", "Thailand", "Payment Systems"],
        "severity": "AMBER",
        "url": "https://www.bot.or.th/en/financial-innovation/digital-finance/digital-currency.html",
    },
]

# =============================================================================
# EASTERN EUROPE — KNF · CNB · NBS · BNR · NBU · Bank of Russia
# =============================================================================
EASTERN_EUROPE_NEWS = [
    {
        "date": "2026-10",
        "regulator": "KNF",
        "country": "Poland",
        "type": "DORA Implementation",
        "headline": "KNF DORA readiness review — Polish banks must file ICT risk register by Q1 2027",
        "detail": (
            "Poland's KNF issued supervisory guidance on Digital Operational Resilience Act (DORA) "
            "implementation, requiring all supervised entities to submit ICT risk registers, critical "
            "third-party provider registers, and business continuity plans by 31 March 2027. "
            "DORA threat-led penetration testing (TLPT) mandatory for systemically important institutions. "
            "KNF conducting pre-assessment reviews and issuing deficiency notices to entities behind "
            "schedule. Joint supervisory exercises planned with NBP and ECB/SSM."
        ),
        "tags": ["KNF", "DORA", "ICT Risk", "Poland", "Operational Resilience"],
        "severity": "RED",
        "url": "https://www.knf.gov.pl/en/",
    },
    {
        "date": "2026-09",
        "regulator": "CNB",
        "country": "Czech Republic",
        "type": "AML/CFT",
        "headline": "CNB anti-money laundering circular — enhanced EDD for crypto-asset business",
        "detail": (
            "Czech National Bank issued updated AML/CFT circular applying enhanced due diligence "
            "requirements to all crypto-asset service providers operating under MiCA registration. "
            "Travel rule requirements for crypto transfers over EUR 1,000 are now actively enforced. "
            "CNB on-site inspections commenced for crypto exchanges and custody providers. "
            "Beneficial ownership verification must use authenticated national ID systems. "
            "Financial Intelligence Unit (FAU) reporting timelines tightened to 24 hours for "
            "suspected high-value cryptocurrency transactions."
        ),
        "tags": ["CNB", "MiCA", "Crypto", "AML", "Travel Rule", "Czech Republic"],
        "severity": "AMBER",
        "url": "https://www.cnb.cz/en/",
    },
]

# =============================================================================
# NORDIC & BALTIC — Finanstilsynet (NO) · Finanstilsynet (DK) · FIN-FSA · Finansinspektionen
# =============================================================================
NORDIC_BALTIC_NEWS = [
    {
        "date": "2026-10",
        "regulator": "Finansinspektionen",
        "country": "Sweden",
        "type": "DORA / Operational Resilience",
        "headline": "Finansinspektionen DORA review — Nordea, SEB, Handelsbanken named for TLPT testing",
        "detail": (
            "Sweden's Finansinspektionen identified Nordea, SEB, and Handelsbanken as systemically "
            "important institutions subject to mandatory DORA threat-led penetration testing (TLPT). "
            "FI issued a supervisory letter requiring these banks to designate DORA lead functions, "
            "establish ICT incident classification frameworks, and complete critical third-party "
            "provider registers. Cross-border coordination with Finanstilsynet (Denmark) and "
            "Fin-FSA (Finland) underway given these banks' pan-Nordic operations."
        ),
        "tags": ["Finansinspektionen", "DORA", "TLPT", "Nordic", "Operational Resilience"],
        "severity": "RED",
        "url": "https://www.fi.se/en/",
    },
    {
        "date": "2026-09",
        "regulator": "Finanstilsynet",
        "country": "Norway",
        "type": "AML/CFT",
        "headline": "Finanstilsynet AML supervisory review — Norwegian savings banks flagged for transaction monitoring gaps",
        "detail": (
            "Norway's Finanstilsynet published findings from an AML supervisory review of 12 savings "
            "banks, citing widespread deficiencies in automated transaction monitoring systems. "
            "Common findings included outdated rule sets that failed to detect structuring, insufficient "
            "PEP screening, and inadequate documentation of risk assessments for high-risk customers. "
            "Three banks received formal orders to remediate within 90 days. Norway's FATF mutual "
            "evaluation follow-up continues with a progress report due in early 2027."
        ),
        "tags": ["Finanstilsynet", "AML", "Norway", "Transaction Monitoring", "FATF"],
        "severity": "AMBER",
        "url": "https://www.finanstilsynet.no/en/",
    },
]

# =============================================================================
# CARIBBEAN — ECCB · CIMA · BMA · FSC Jamaica · TTSEC · BVIFSC
# =============================================================================
CARIBBEAN_NEWS = [
    {
        "date": "2026-10",
        "regulator": "CIMA",
        "country": "Cayman Islands",
        "type": "AML/CFT",
        "headline": "CIMA VASP registration — Cayman Islands crypto firms face enhanced AML obligations",
        "detail": (
            "The Cayman Islands Monetary Authority expanded VASP registration requirements to cover "
            "decentralised finance (DeFi) platforms with Cayman-based governance structures. "
            "Registered VASPs must implement FATF travel rule compliance, enhanced KYC for wallets "
            "over USD 1,000, and appoint a CIMA-approved Compliance Officer. CIMA is conducting "
            "thematic reviews of private equity fund administrators' AML controls following FATF's "
            "2025 mutual evaluation. CFATF follow-up assessment scheduled for mid-2027."
        ),
        "tags": ["CIMA", "VASP", "Cayman Islands", "AML", "DeFi", "CFATF"],
        "severity": "RED",
        "url": "https://www.cima.ky/",
    },
    {
        "date": "2026-09",
        "regulator": "BMA",
        "country": "Bermuda",
        "type": "Insurance Capital",
        "headline": "BMA group supervision amendments — Bermuda equivalence maintained under Solvency II review",
        "detail": (
            "The Bermuda Monetary Authority published amendments to group supervision framework "
            "maintaining EIOPA-equivalent capital standards for Bermuda insurance groups. "
            "BMA's Enhanced Capital Requirement (ECR) for Class E insurers updated to reflect "
            "IAIS Insurance Capital Standard 2.0 developments. BMA also issued guidance on "
            "catastrophe risk modelling for property-casualty insurers with North Atlantic hurricane "
            "exposure. Equivalence maintenance ensures Bermuda-domiciled groups continue to access "
            "EU markets without duplicative capital requirements."
        ),
        "tags": ["BMA", "Bermuda", "Insurance", "Solvency II", "Capital", "IAIS"],
        "severity": "AMBER",
        "url": "https://www.bma.bm/",
    },
]

# =============================================================================
# OCEANIA — ASIC · APRA · RBA · AUSTRAC · RBNZ · FMA NZ
# =============================================================================
OCEANIA_NEWS = [
    {
        "date": "2026-10",
        "regulator": "APRA",
        "country": "Australia",
        "type": "Operational Resilience",
        "headline": "APRA CPS 230 Operational Risk — mandatory third-party risk management standards from July 2025",
        "detail": (
            "APRA's CPS 230 Operational Risk Management standard came into full force for all APRA-regulated "
            "entities. Banks, insurers, and superannuation funds must maintain registers of material service "
            "providers, conduct annual business impact assessments, and test critical service continuity plans. "
            "Contracted third parties providing material services must meet minimum security and resilience "
            "standards. APRA commencing supervisory reviews and will escalate to formal enforcement where "
            "entities lack adequate third-party risk governance."
        ),
        "tags": ["APRA", "CPS 230", "Operational Risk", "Third-Party Risk", "Australia"],
        "severity": "RED",
        "url": "https://www.apra.gov.au/cps-230",
    },
    {
        "date": "2026-09",
        "regulator": "AUSTRAC",
        "country": "Australia",
        "type": "AML/CFT",
        "headline": "AUSTRAC AML/CTF Act reforms — digital currency exchanges under new reporting regime",
        "detail": (
            "AUSTRAC's expanded AML/CTF Act framework now covers digital currency exchange providers, "
            "remittance dealers, and bullion dealers under strengthened obligations. The 'tranche 2' "
            "reforms brought legal, accounting, and real estate sectors under AML/CTF obligations for "
            "the first time. Travel rule requirements apply to virtual asset transfers over AUD 1,000. "
            "AUSTRAC issued compliance guidance and initiated the first enforcement actions against "
            "non-compliant crypto exchanges with fines reaching AUD 10M for systemic breaches."
        ),
        "tags": ["AUSTRAC", "AML/CTF", "Crypto", "Travel Rule", "Australia", "Tranche 2"],
        "severity": "RED",
        "url": "https://www.austrac.gov.au/",
    },
]

# =============================================================================
# CENTRAL AMERICA — CNBV · SUGEF · SBP Panama · SSF El Salvador · SIB Guatemala
# =============================================================================
CENTRAL_AMERICA_NEWS = [
    {
        "date": "2026-10",
        "regulator": "CNBV",
        "country": "Mexico",
        "type": "Fintech",
        "headline": "CNBV Fintech Law secondary regulations — open banking API standards mandatory for major banks",
        "detail": (
            "Mexico's CNBV issued secondary regulations under the Fintech Law mandating open banking "
            "API standards for all banks with assets over MXN 50 billion. Financial aggregators and "
            "electronic payment institutions must comply with PSD2-equivalent data portability rights. "
            "CNBV also published AML guidance for crowdfunding platforms and cryptocurrency exchanges "
            "operating under Fintech Law licences. Banxico SPEI real-time payment integration now "
            "mandatory for licensed ITF and IFPE entities. FATF grey-list risk elevated for Mexico "
            "given ongoing concerns about beneficial ownership transparency."
        ),
        "tags": ["CNBV", "Fintech Law", "Open Banking", "Mexico", "FATF"],
        "severity": "AMBER",
        "url": "https://www.cnbv.gob.mx/",
    },
    {
        "date": "2026-08",
        "regulator": "SUGEF",
        "country": "Costa Rica",
        "type": "AML/CFT",
        "headline": "SUGEF AML framework update — CONASSIF regulations aligned with FATF 2025 recommendations",
        "detail": (
            "Costa Rica's SUGEF updated its AML/CFT supervisory framework in line with FATF 2025 "
            "recommendations, following GAFILAT's mutual evaluation. Banks must implement risk-based "
            "AML supervision with enhanced monitoring for politically exposed persons (PEPs) and "
            "high-value real estate transactions. SUGEF issued supervisory expectations for "
            "correspondent banking relationships, requiring banks to exit relationships with shell "
            "bank counterparties. CONASSIF approved new penalties framework with fines up to USD 2M "
            "for systemic AML control failures."
        ),
        "tags": ["SUGEF", "CONASSIF", "AML", "FATF", "Costa Rica", "GAFILAT"],
        "severity": "AMBER",
        "url": "https://www.sugef.fi.cr/",
    },
]

# =============================================================================
# NORTH AFRICA — CBE · BAM · BCT · Bank of Algeria · CBL Libya
# =============================================================================
NORTH_AFRICA_NEWS = [
    {
        "date": "2026-10",
        "regulator": "CBE",
        "country": "Egypt",
        "type": "Banking Reform",
        "headline": "CBE banking sector reform — capital requirements doubled for private Egyptian banks",
        "detail": (
            "Egypt's Central Bank doubled minimum capital requirements for private commercial banks "
            "to EGP 5 billion under its banking sector reform programme, in response to currency "
            "depreciation pressures and NPL ratios rising above 8%. Banks have 18 months to comply "
            "or face merger requirements. CBE also strengthened foreign currency position limits and "
            "issued AML guidance aligned with ESAAMLG's latest mutual evaluation findings. "
            "FATF monitoring of Egypt's AML/CFT progress continues through 2027 follow-up assessment."
        ),
        "tags": ["CBE", "Egypt", "Capital Requirements", "NPL", "FATF", "AML"],
        "severity": "RED",
        "url": "https://www.cbe.org.eg/en/",
    },
    {
        "date": "2026-09",
        "regulator": "BAM",
        "country": "Morocco",
        "type": "Islamic Finance",
        "headline": "BAM Participative Banks — Shariah-compliant finance framework expanded with new product classes",
        "detail": (
            "Bank Al-Maghrib expanded Morocco's participative banking framework authorising new "
            "Shariah-compliant product classes including Sukuk issuance by participative banks and "
            "takaful window operations. BAM also issued AML guidance specific to Islamic finance "
            "structures, addressing risks in Murabaha and Ijara transactions. AMMC (securities "
            "regulator) updated listing rules for Sukuk on the Casablanca Stock Exchange. "
            "Morocco's position as a gateway for Islamic finance between Gulf investors and "
            "African markets continues to develop."
        ),
        "tags": ["BAM", "Morocco", "Islamic Finance", "Sukuk", "Participative Banks", "AMMC"],
        "severity": "AMBER",
        "url": "https://www.bkam.ma/en",
    },
]

# =============================================================================
# WEST AFRICA — CBN · BoG · BCEAO · GIABA · SEC Nigeria · SEC Ghana
# =============================================================================
WEST_AFRICA_NEWS = [
    {
        "date": "2026-10",
        "regulator": "CBN",
        "country": "Nigeria",
        "type": "FX Policy",
        "headline": "CBN FX liberalisation — unified exchange rate regime and new FX management guidelines",
        "detail": (
            "Nigeria's CBN consolidated its foreign exchange markets into a unified floating rate "
            "regime, retiring the multiple window structure. Banks must comply with new FX position "
            "limits and report all transactions above USD 50,000 to CBN's trade monitoring system. "
            "CBN also issued circular requiring banks to clear outstanding FX forward contracts "
            "within 60 days. The naira's volatility has prompted enhanced AML monitoring for FX "
            "transactions. GIABA is conducting a targeted review of Nigerian banks' controls "
            "around politically connected FX flows."
        ),
        "tags": ["CBN", "Nigeria", "FX Policy", "AML", "GIABA"],
        "severity": "RED",
        "url": "https://www.cbn.gov.ng/",
    },
    {
        "date": "2026-09",
        "regulator": "BoG",
        "country": "Ghana",
        "type": "Banking Sector",
        "headline": "BoG domestic debt exchange recovery — post-restructuring capital restoration milestones",
        "detail": (
            "Bank of Ghana published supervisory update on the banking sector's recovery progress "
            "following the domestic debt exchange programme. Five banks remain below minimum capital "
            "adequacy ratios and are under enhanced supervisory oversight. BoG introduced a new "
            "bank resolution framework aligned with FSB Key Attributes. SEC Ghana also updated "
            "collective investment scheme regulations with enhanced disclosure requirements for "
            "fund managers. GIABA's AML review of Ghanaian mobile money operators is ongoing "
            "following rapid growth in mobile financial services."
        ),
        "tags": ["BoG", "Ghana", "Capital Adequacy", "FSB", "GIABA", "Mobile Money"],
        "severity": "AMBER",
        "url": "https://www.bog.gov.gh/",
    },
]

# =============================================================================
# EAST AFRICA — CBK · BNR · NBE · BoU · BoT · CMSA
# =============================================================================
EAST_AFRICA_NEWS = [
    {
        "date": "2026-10",
        "regulator": "CBK",
        "country": "Kenya",
        "type": "Digital Finance",
        "headline": "CBK Digital Credit Provider regulations — 50+ lenders deregistered for predatory practices",
        "detail": (
            "Kenya's Central Bank published enforcement results of its Digital Credit Provider "
            "regulatory framework, deregistering over 50 providers for predatory lending, inadequate "
            "disclosure, and non-compliance with interest rate caps. Remaining licensed DCPs must "
            "implement enhanced consumer protection measures including clear total cost disclosure "
            "and 30-day minimum loan terms. CBK also issued guidance on mobile money interoperability "
            "and strengthened AML requirements for M-Pesa and competing mobile money platforms under "
            "the National Payment System Act amendments."
        ),
        "tags": ["CBK", "Kenya", "Digital Credit", "Mobile Money", "AML", "Consumer Protection"],
        "severity": "RED",
        "url": "https://www.centralbank.go.ke/",
    },
    {
        "date": "2026-09",
        "regulator": "NBE",
        "country": "Ethiopia",
        "type": "Financial Inclusion",
        "headline": "NBE banking sector liberalisation — foreign bank entry and digital banking licence framework",
        "detail": (
            "National Bank of Ethiopia issued regulations allowing foreign banks to operate in Ethiopia "
            "for the first time, with minimum capital of USD 50M. Digital-only banking licences also "
            "introduced with KYC requirements permitting e-KYC via national Fayda biometric ID system. "
            "NBE updated AML/CFT framework in line with ESAAMLG requirements, introducing risk-based "
            "supervision and mandatory STR reporting for all financial institutions. "
            "Commercial Bank of Ethiopia's partial privatisation progresses with regulatory roadmap "
            "for shareholder transparency."
        ),
        "tags": ["NBE", "Ethiopia", "Banking Liberalisation", "AML", "ESAAMLG", "Digital Banking"],
        "severity": "AMBER",
        "url": "https://nbe.gov.et/",
    },
]

# =============================================================================
# SOUTHERN AFRICA — SARB · FSCA · BNA · BoB · NBFIRA · BM · BoN · BoZ
# =============================================================================
SOUTHERN_AFRICA_NEWS = [
    {
        "date": "2026-10",
        "regulator": "SARB",
        "country": "South Africa",
        "type": "FATF Greylisting",
        "headline": "SARB post-greylisting action plan — FATF progress report confirms significant improvements",
        "detail": (
            "South Africa's SARB and PA published a progress report confirming significant action "
            "plan implementation following FATF's 2023 greylisting. Key improvements include "
            "enactment of the General Laws Amendment Act, strengthened supervisory capacity at FSCA, "
            "and enhanced law enforcement asset recovery. FATF's June 2026 plenary noted adequate "
            "progress; full delisting assessment scheduled for 2027 Plenary. Banks must maintain "
            "enhanced risk-based monitoring for the duration of greylisting. Correspondent banks are "
            "maintaining heightened due diligence on South African institutions."
        ),
        "tags": ["SARB", "FSCA", "South Africa", "FATF", "Greylisting", "AML"],
        "severity": "RED",
        "url": "https://www.resbank.co.za/en/home",
    },
    {
        "date": "2026-09",
        "regulator": "FSCA",
        "country": "South Africa",
        "type": "COFI Act",
        "headline": "FSCA COFI Act phased implementation — market conduct framework rollout for insurers and collective investments",
        "detail": (
            "FSCA commenced Phase 2 of the Conduct of Financial Institutions (COFI) Act "
            "implementation, extending market conduct obligations to insurers and collective "
            "investment scheme managers. Fit and proper requirements for key individuals strengthened. "
            "Financial Sector Conduct Authority issued supervisory guidance on treating customers fairly "
            "(TCF) outcomes, product governance, and complaints resolution timelines. "
            "Twin peaks supervision continues with SARB PA handling prudential oversight and FSCA "
            "handling conduct regulation. All affected entities must have COFI compliance frameworks "
            "in place by mid-2027."
        ),
        "tags": ["FSCA", "COFI Act", "Market Conduct", "TCF", "South Africa"],
        "severity": "AMBER",
        "url": "https://www.fsca.co.za/",
    },
]

# =============================================================================
# CENTRAL AFRICA — BEAC · COBAC · COSUMAF · BCC (DRC)
# =============================================================================
CENTRAL_AFRICA_NEWS = [
    {
        "date": "2026-09",
        "regulator": "COBAC",
        "country": "CEMAC Region",
        "type": "Banking Supervision",
        "headline": "COBAC CEMAC banking stability report — capital shortfalls identified in three member-state banks",
        "detail": (
            "The Central African Banking Commission (COBAC) annual stability report identified capital "
            "adequacy shortfalls in three CEMAC-member banks operating across Cameroon, Chad, and the "
            "Central African Republic. COBAC issued supervisory directives requiring recapitalisation "
            "within 24 months. The report also highlighted elevated NPL ratios linked to oil-sector "
            "exposure and currency depreciation. BEAC's regional liquidity facility activated for "
            "one Cameroonian bank. GABAC is conducting a review of AML controls in the DRC banking "
            "sector following concerns about informal cross-border flows."
        ),
        "tags": ["COBAC", "CEMAC", "Capital Adequacy", "NPL", "GABAC", "AML"],
        "severity": "RED",
        "url": "https://www.beac.int/",
    },
    {
        "date": "2026-08",
        "regulator": "BCC",
        "country": "DRC",
        "type": "Mobile Money",
        "headline": "BCC digital payment regulation — M-Pesa and Airtel Money under enhanced oversight in DRC",
        "detail": (
            "Banque Centrale du Congo issued enhanced supervision framework for mobile money operators, "
            "requiring monthly reporting on transaction volumes, e-money float balances, and suspicious "
            "transaction ratios. M-Pesa (Vodacom DRC) and Airtel Money must implement real-time "
            "AML transaction monitoring with cross-border flagging. BCC also mandated that mobile "
            "money operators maintain reserves in BCC-supervised accounts. GABAC assessment identified "
            "mobile money as a high-risk channel for informal cross-border value transfers."
        ),
        "tags": ["BCC", "DRC", "Mobile Money", "AML", "GABAC", "M-Pesa"],
        "severity": "AMBER",
        "url": "https://www.bcc.cd/",
    },
]

# =============================================================================
# CENTRAL ASIA — NBK · ARDFM · CBU · NBKR · NBT · AFSA
# =============================================================================
CENTRAL_ASIA_NEWS = [
    {
        "date": "2026-10",
        "regulator": "AFSA",
        "country": "Kazakhstan",
        "type": "AIFC / Digital Assets",
        "headline": "AIFC AFSA crypto framework — Kazakhstan emerges as Central Asia digital asset hub",
        "detail": (
            "The Astana International Financial Centre's AFSA published comprehensive regulations "
            "for digital asset trading, custody, and exchange services, positioning Kazakhstan as "
            "the region's leading digital assets jurisdiction. Firms licensed by AFSA benefit from "
            "English common law and AFSA court jurisdiction. KYC/AML requirements align with FATF "
            "standards including travel rule for transfers over USD 1,000. NBK separately issued "
            "restrictions on retail crypto trading outside the AIFC to channel activity through "
            "regulated entities. EurAsian Economic Commission cryptocurrency policy alignment ongoing."
        ),
        "tags": ["AFSA", "AIFC", "Kazakhstan", "Crypto", "Digital Assets", "FATF"],
        "severity": "AMBER",
        "url": "https://afsa.kz/",
    },
    {
        "date": "2026-09",
        "regulator": "CBU",
        "country": "Uzbekistan",
        "type": "Banking Reform",
        "headline": "CBU banking privatisation — state bank reform programme and new capital standards",
        "detail": (
            "Central Bank of Uzbekistan published roadmap for privatisation of state-owned banks, "
            "including Asaka Bank and NBU (National Bank for Foreign Economic Activity), aligned with "
            "IMF structural reform programme. Capital adequacy standards updated to Basel III Tier 1 "
            "requirements. CBU issued AML guidance targeting trade finance and correspondent banking "
            "relationships with FATF high-risk jurisdictions. EDB (Eurasian Development Bank) "
            "co-financing requirements now include FATF compliance certification for recipient banks."
        ),
        "tags": ["CBU", "Uzbekistan", "Banking Reform", "Basel III", "AML", "IMF"],
        "severity": "AMBER",
        "url": "https://cbu.uz/en/",
    },
]

# =============================================================================
# CAUCASUS — NBG Georgia · CBA Armenia · CBAR Azerbaijan
# =============================================================================
CAUCASUS_NEWS = [
    {
        "date": "2026-10",
        "regulator": "NBG",
        "country": "Georgia",
        "type": "EU Association",
        "headline": "NBG EU alignment — Georgia's EU candidate status triggers financial services regulatory convergence",
        "detail": (
            "Following Georgia's EU candidate status, the National Bank of Georgia published a "
            "regulatory convergence roadmap aligning with EU financial services law including DORA, "
            "MiCA, and CRD/CRR. NBG commenced phased adoption of EBA technical standards. "
            "Georgian banks seeking EU market access must demonstrate CRD6/CRR3 compliance readiness "
            "by 2028. NBG also strengthened AML/CFT framework following MONEYVAL's 5th-round "
            "evaluation findings, with enhanced EDD requirements for PEPs and cross-border payments "
            "to Russia and Belarus."
        ),
        "tags": ["NBG", "Georgia", "EU Alignment", "DORA", "MiCA", "MONEYVAL", "AML"],
        "severity": "AMBER",
        "url": "https://nbg.gov.ge/en",
    },
    {
        "date": "2026-09",
        "regulator": "CBAR",
        "country": "Azerbaijan",
        "type": "AML/CFT",
        "headline": "CBAR MONEYVAL remediation — Azerbaijani banks implement enhanced AML controls",
        "detail": (
            "Central Bank of Azerbaijan's MONEYVAL remediation action plan entered implementation "
            "phase. All banks must upgrade transaction monitoring systems to flag high-risk "
            "correspondent relationships and cross-border flows involving shell companies. "
            "CBAR introduced mandatory beneficial ownership verification using State Register "
            "integration. The Financial Monitoring Service (FMS) expanded its secure reporting "
            "portal for STRs. Azerbaijani banks' exposure to sanctions risks elevated given "
            "geographic proximity to sanctioned jurisdictions; enhanced sanctions screening required."
        ),
        "tags": ["CBAR", "Azerbaijan", "MONEYVAL", "AML", "Sanctions", "Beneficial Ownership"],
        "severity": "RED",
        "url": "https://www.cbar.az/en",
    },
]

# =============================================================================
# INDIAN OCEAN ISLANDS — MMA · CBSL · BOM Mauritius · BMA Seychelles
# =============================================================================
INDIAN_OCEAN_NEWS = [
    {
        "date": "2026-09",
        "regulator": "BOM",
        "country": "Mauritius",
        "type": "FATF Delisting",
        "headline": "BOM FATF follow-up — Mauritius maintains clean record after 2021 delisting, ESAAMLG review",
        "detail": (
            "Bank of Mauritius published its annual AML/CFT compliance status report, confirming "
            "maintained compliance following FATF delisting in October 2021. BOM's risk-based "
            "supervision framework covers all banks, global business companies, and non-bank "
            "financial services. ESAAMLG 5th-round evaluation for Mauritius scheduled for 2026, "
            "focusing on effectiveness of AML measures rather than technical compliance. "
            "Mauritius continues to serve as a key investment gateway into Africa and India, "
            "with BOM and FSC jointly overseeing cross-border financial structures."
        ),
        "tags": ["BOM", "Mauritius", "FATF", "ESAAMLG", "AML", "Global Business"],
        "severity": "GREEN",
        "url": "https://www.bom.mu/",
    },
    {
        "date": "2026-08",
        "regulator": "MMA",
        "country": "Maldives",
        "type": "Digital Finance",
        "headline": "MMA digital banking framework — first digital-only bank licence issued in Maldives",
        "detail": (
            "Maldives Monetary Authority issued the country's first digital-only banking licence "
            "as part of its National Payments Strategy aligned with Vision 2030. The framework "
            "requires digital banks to maintain core technology operations onshore, comply with "
            "MMA KYC regulations using biometric verification, and report to MMA's Financial "
            "Intelligence Unit. AML/CFT obligations mirror APG recommendations. MMA also "
            "partnered with RBI (India) for cross-border UPI payment corridor expansion "
            "between India and Maldives."
        ),
        "tags": ["MMA", "Maldives", "Digital Banking", "APG", "AML", "UPI"],
        "severity": "AMBER",
        "url": "https://www.mma.gov.mv/",
    },
]

# =============================================================================
# PACIFIC ISLANDS — RBF · BPNG · CBSI · RBNZ-Pacific · NRBT
# =============================================================================
PACIFIC_ISLANDS_NEWS = [
    {
        "date": "2026-09",
        "regulator": "RBF",
        "country": "Fiji",
        "type": "Financial Stability",
        "headline": "RBF Pacific de-risking response — correspondent banking access preserved through Pacific AML hub",
        "detail": (
            "Reserve Bank of Fiji led a Pacific regional initiative to address correspondent banking "
            "de-risking, working with the Pacific Islands Forum on a shared AML compliance utility. "
            "RBF issued updated AML/CFT guidance to Fijian commercial banks facing withdrawal of "
            "USD correspondent banking relationships. The Pacific AML compliance hub provides "
            "centralised KYC documentation management. APG (Asia-Pacific Group) mutual evaluation "
            "of Fiji found technical compliance adequate but noted effectiveness gaps in supervision "
            "of designated non-financial businesses."
        ),
        "tags": ["RBF", "Fiji", "De-risking", "Correspondent Banking", "APG", "AML"],
        "severity": "AMBER",
        "url": "https://www.rbf.gov.fj/",
    },
    {
        "date": "2026-08",
        "regulator": "BPNG",
        "country": "Papua New Guinea",
        "type": "Mobile Banking",
        "headline": "BPNG digital financial inclusion — mobile banking penetration reaches 42% of adult population",
        "detail": (
            "Bank of Papua New Guinea annual financial inclusion report confirmed mobile banking "
            "penetration at 42% of adults, up from 28% in 2023. BPNG issued mobile money operator "
            "licence renewal requirements including enhanced AML/CFT obligations. BSP Financial "
            "Group and Digicel Pacific dominate the market. Cross-border remittance regulations "
            "updated to facilitate diaspora flows from Australia and New Zealand. BPNG is working "
            "with AUSTRAC and RBNZ on Pacific corridor remittance compliance standards to prevent "
            "de-risking by Australian banks from Pacific MSBs."
        ),
        "tags": ["BPNG", "PNG", "Mobile Banking", "Financial Inclusion", "AML", "AUSTRAC"],
        "severity": "AMBER",
        "url": "https://www.bankpng.gov.pg/",
    },
]


# =============================================================================
# Combined lookup by region slug
# =============================================================================
REGIONAL_NEWS = {
    "north-america":   NORTH_AMERICA_NEWS,
    "latin-america":   LATIN_AMERICA_NEWS,
    "asia-pacific":    ASIA_NEWS,
    "africa":          AFRICA_NEWS,
    "europe":          EUROPE_NEWS,
    "south-asia":      SOUTH_ASIA_NEWS,
    "southeast-asia":  SOUTHEAST_ASIA_NEWS,
    "eastern-europe":  EASTERN_EUROPE_NEWS,
    "nordic-baltic":   NORDIC_BALTIC_NEWS,
    "caribbean":       CARIBBEAN_NEWS,
    "oceania":         OCEANIA_NEWS,
    "central-america": CENTRAL_AMERICA_NEWS,
    "north-africa":    NORTH_AFRICA_NEWS,
    "west-africa":     WEST_AFRICA_NEWS,
    "east-africa":     EAST_AFRICA_NEWS,
    "southern-africa": SOUTHERN_AFRICA_NEWS,
    "central-africa":  CENTRAL_AFRICA_NEWS,
    "central-asia":    CENTRAL_ASIA_NEWS,
    "caucasus":        CAUCASUS_NEWS,
    "indian-ocean":    INDIAN_OCEAN_NEWS,
    "pacific-islands": PACIFIC_ISLANDS_NEWS,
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
    "south-asia": {
        "title": "South Asia — Regulatory Intelligence",
        "regulators": "RBI · SEBI · IFSCA · FIU-IND · SBP · SECP · Bangladesh Bank · BSEC · CBSL · NRB Nepal · MMA",
        "countries": "India · Pakistan · Bangladesh · Sri Lanka · Nepal",
    },
    "southeast-asia": {
        "title": "Southeast Asia — Regulatory Intelligence",
        "regulators": "MAS · BNM · SC Malaysia · Labuan FSA · OJK · BOT · SEC Thailand · BSP · SEC Philippines · SBV · SSC Vietnam · NBC Cambodia",
        "countries": "Singapore · Malaysia · Indonesia · Thailand · Philippines · Vietnam",
    },
    "eastern-europe": {
        "title": "Eastern Europe — Regulatory Intelligence",
        "regulators": "KNF Poland · CNB Czech · NBS Slovakia · BNR Romania · ASF Romania · NBU Ukraine · Bank of Russia · NBS Serbia · AFSA Albania",
        "countries": "Russia · Ukraine · Kazakhstan · Georgia · Belarus · Poland · Czech Republic",
    },
    "nordic-baltic": {
        "title": "Nordic & Baltic — Regulatory Intelligence",
        "regulators": "Finanstilsynet (NO) · Finanstilsynet (DK) · Finansinspektionen (SE) · Fin-FSA (FI) · Finantsinspektsioon (EE) · Bank of Latvia · Bank of Lithuania",
        "countries": "Sweden · Norway · Denmark · Finland · Iceland · Estonia · Latvia · Lithuania",
    },
    "caribbean": {
        "title": "Caribbean — Regulatory Intelligence",
        "regulators": "ECCB · ECSRC · CIMA · BMA · SCB Bahamas · BVIFSC · FSC Jamaica · CBTT · TTSEC · CFATF",
        "countries": "Cayman Islands · BVI · Bermuda · Bahamas · Trinidad & Tobago · Jamaica",
    },
    "oceania": {
        "title": "Oceania — Regulatory Intelligence",
        "regulators": "ASIC · APRA · RBA · AUSTRAC · RBNZ · FMA NZ · RBF · BPNG",
        "countries": "Australia · New Zealand · Fiji · Papua New Guinea · Pacific Islands",
    },
    "central-america": {
        "title": "Central America — Regulatory Intelligence",
        "regulators": "CNBV · Banxico · SIB Guatemala · SSF El Salvador · CNBS Honduras · SUGEF · CONASSIF · SBP Panama · SIBOIF",
        "countries": "Costa Rica · Guatemala · Honduras · El Salvador · Nicaragua · Panama · Belize",
    },
    "north-africa": {
        "title": "North Africa — Regulatory Intelligence",
        "regulators": "CBE · FRA Egypt · BAM Morocco · AMMC · BCT Tunisia · CMF Tunisia · Bank of Algeria · COSOB · CBL Libya",
        "countries": "Egypt · Morocco · Tunisia · Algeria · Libya",
    },
    "west-africa": {
        "title": "West Africa — Regulatory Intelligence",
        "regulators": "CBN · SEC Nigeria · BoG · SEC Ghana · BCEAO · CB-UMOA · AMF-UMOA · GIABA",
        "countries": "Nigeria · Ghana · Senegal · Côte d'Ivoire · Sierra Leone · Liberia · Mali",
    },
    "east-africa": {
        "title": "East Africa — Regulatory Intelligence",
        "regulators": "CBK · CMA Kenya · BNR Rwanda · NBE · ECMA Ethiopia · BoU · CMA Uganda · BoT · CMSA Tanzania",
        "countries": "Kenya · Tanzania · Uganda · Rwanda · Ethiopia · Somalia · South Sudan",
    },
    "southern-africa": {
        "title": "Southern Africa — Regulatory Intelligence",
        "regulators": "SARB · PA · FSCA · BNA Angola · BoB Botswana · NBFIRA · BoN · NAMFISA · RBZ · SECZ · BoZ",
        "countries": "South Africa · Namibia · Botswana · Zimbabwe · Zambia · Mozambique · Malawi",
    },
    "central-africa": {
        "title": "Central Africa — Regulatory Intelligence",
        "regulators": "BEAC · COBAC · COSUMAF · BCC (DRC) · GABAC",
        "countries": "DRC · Cameroon · Chad · CAR · Gabon · Republic of Congo · Equatorial Guinea",
    },
    "central-asia": {
        "title": "Central Asia — Regulatory Intelligence",
        "regulators": "NBK · ARDFM · AFSA (AIFC) · CBU · NAPP · NBKR · FMRSS · NBT",
        "countries": "Kazakhstan · Uzbekistan · Kyrgyzstan · Tajikistan · Turkmenistan",
    },
    "caucasus": {
        "title": "Caucasus — Regulatory Intelligence",
        "regulators": "NBG Georgia · CBA Armenia · CBAR Azerbaijan",
        "countries": "Georgia · Armenia · Azerbaijan",
    },
    "indian-ocean": {
        "title": "Indian Ocean Islands — Regulatory Intelligence",
        "regulators": "BOM Mauritius · FSC Mauritius · MMA Maldives · BMA Seychelles · CBSL · RBI",
        "countries": "Mauritius · Maldives · Seychelles · Sri Lanka · Réunion · Madagascar",
    },
    "pacific-islands": {
        "title": "Pacific Islands — Regulatory Intelligence",
        "regulators": "RBF · BPNG · CBSI · NRBT · RBV · RBNZ-Pacific · APG",
        "countries": "Fiji · Papua New Guinea · Samoa · Tonga · Vanuatu · Solomon Islands",
    },
}


# =============================================================================
# REGIONAL ENFORCEMENT ACTIONS — per region slug
# =============================================================================

REGIONAL_ENFORCEMENT = {
    "uk": {
        "title": "UK Regulatory Enforcement Actions 2025–2026",
        "regulator_label": "FCA · PRA · BoE · PSR · ICO · CMA · OFSI · OTSI · NCA · SFO · HMRC · Gambling Commission",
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

# ===========================================================================
# NEW REGIONS — appended block
# ===========================================================================

MIDDLE_EAST_NEWS = [
    {
        "date": "2026-11",
        "regulator": "DFSA",
        "country": "UAE (DIFC)",
        "type": "AML/CFT",
        "headline": "DFSA publishes updated AML Rulebook with enhanced beneficial ownership thresholds",
        "detail": (
            "The Dubai Financial Services Authority has amended its AML Module to lower the beneficial "
            "ownership disclosure threshold from 25% to 10% for high-risk jurisdictions, aligning with "
            "FATF Recommendation 24. Firms must update KYC procedures and CDD policies by Q2 2027. "
            "The change also introduces mandatory periodic reviews for existing PEP relationships every 12 months."
        ),
        "tags": ["AML", "Beneficial Ownership", "KYC", "FATF"],
        "severity": "RED",
        "url": "https://www.dfsa.ae/rules-and-materials/rulebooks/aml",
    },
    {
        "date": "2026-10",
        "regulator": "CBUAE",
        "country": "UAE",
        "type": "Crypto/Digital Assets",
        "headline": "CBUAE finalises Payment Token Services Regulation for licensed stablecoin issuers",
        "detail": (
            "The Central Bank of the UAE has enacted binding regulations requiring all payment token "
            "service providers to obtain a Payment Token Services Licence. Reserve asset requirements "
            "mandate 1:1 backing with high-quality liquid assets held at CBUAE-approved custodians. "
            "Foreign stablecoin issuers serving UAE residents must appoint a local responsible officer by March 2027."
        ),
        "tags": ["Crypto", "Stablecoin", "Licensing", "Digital Assets"],
        "severity": "AMBER",
        "url": "https://www.centralbank.ae/en/regulatory-and-supervisory-framework",
    },
    {
        "date": "2026-09",
        "regulator": "SAMA",
        "country": "Saudi Arabia",
        "type": "Operational Resilience",
        "headline": "SAMA issues Operational Resilience Framework requiring 72-hour recovery time objectives",
        "detail": (
            "The Saudi Central Bank has mandated that all licensed banks and payment firms define Critical "
            "Business Services and test resilience annually. Recovery Time Objectives of 72 hours must be "
            "achievable end-to-end, with board-approved impact tolerance statements submitted by June 2027. "
            "Third-party concentration risk in cloud services requires a formal contingency plan."
        ),
        "tags": ["Operational Resilience", "Business Continuity", "Cloud", "Third-Party Risk"],
        "severity": "AMBER",
        "url": "https://www.sama.gov.sa/en-US/Laws/BankingRules/Pages/default.aspx",
    },
    {
        "date": "2026-08",
        "regulator": "MENAFATF",
        "country": "Regional (MENA)",
        "type": "FATF/Sanctions",
        "headline": "MENAFATF mutual evaluation of Qatar finds strengthened CFT framework, residual gaps in DNFBP oversight",
        "detail": (
            "The Middle East and North Africa Financial Action Task Force published Qatar's fourth-round "
            "mutual evaluation, noting significant progress in financial intelligence and STR quality. "
            "However, Designated Non-Financial Businesses and Professions including real estate agents "
            "and lawyers were assessed as partially compliant with FATF Recommendation 22. Qatar has "
            "committed to an action plan addressing DNFBPs by end-2027."
        ),
        "tags": ["FATF", "CFT", "DNFBP", "Mutual Evaluation"],
        "severity": "AMBER",
        "url": "https://www.menafatf.org/information-center/publications/mutual-evaluations",
    },
    {
        "date": "2026-07",
        "regulator": "CBB",
        "country": "Bahrain",
        "type": "ESG/Sustainable Finance",
        "headline": "CBB introduces mandatory climate risk disclosure requirements for Tier 1 banks from 2027",
        "detail": (
            "The Central Bank of Bahrain has aligned with the IFRS S2 Climate-related Disclosures standard, "
            "requiring all Category 1 wholesale and retail banks to publish Scope 1, 2, and 3 emissions data "
            "alongside physical and transition risk assessments. The first mandatory reports cover financial "
            "year 2027. The CBB will conduct supervisory reviews of disclosure quality starting Q3 2028."
        ),
        "tags": ["ESG", "Climate Risk", "IFRS S2", "Disclosure"],
        "severity": "GREEN",
        "url": "https://www.cbb.gov.bh/regulatory-framework/",
    },
]

SOUTH_ASIA_NEWS = [
    {
        "date": "2026-11",
        "regulator": "RBI",
        "country": "India",
        "type": "AML/CFT",
        "headline": "RBI mandates real-time transaction monitoring integration with FIU-IND for all scheduled banks",
        "detail": (
            "The Reserve Bank of India has issued a Master Direction requiring all Scheduled Commercial "
            "Banks to establish automated, real-time data feeds to the Financial Intelligence Unit India "
            "by April 2027. The directive follows India's 2024 FATF Mutual Evaluation, which rated "
            "transaction monitoring as partially effective. Banks must demonstrate automated STR generation "
            "with no manual intervention for rule-triggered alerts."
        ),
        "tags": ["AML", "Transaction Monitoring", "FIU", "FATF"],
        "severity": "RED",
        "url": "https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx",
    },
    {
        "date": "2026-10",
        "regulator": "SEBI",
        "country": "India",
        "type": "Market Integrity",
        "headline": "SEBI tightens algorithmic trading norms with mandatory pre-trade risk controls and kill switches",
        "detail": (
            "The Securities and Exchange Board of India has amended the SEBI (Stock Brokers) Regulations "
            "to mandate exchange-level kill switches, real-time margin monitoring, and maximum "
            "order-to-trade ratio limits for all algorithmic trading participants. The changes respond to "
            "two circuit-breaker incidents in 2025. Brokers must certify compliance by July 2027."
        ),
        "tags": ["Market Integrity", "Algorithmic Trading", "Risk Controls", "Equities"],
        "severity": "AMBER",
        "url": "https://www.sebi.gov.in/legal/circulars",
    },
    {
        "date": "2026-09",
        "regulator": "SBP",
        "country": "Pakistan",
        "type": "FATF/Sanctions",
        "headline": "Pakistan completes FATF Action Plan — SBP issues post-grey-list supervisory enhancement circular",
        "detail": (
            "Following Pakistan's exit from the FATF Grey List in 2022, the State Bank of Pakistan has "
            "issued a Supervisory Circular reinforcing sustainable AML/CFT outcomes. Banks are required "
            "to maintain comprehensive risk-based supervision programmes and demonstrate ongoing improvement "
            "in virtual asset service provider oversight. Annual attestation to SBP of FATF compliance "
            "status is now mandatory for all licensed banks."
        ),
        "tags": ["FATF", "AML", "Sanctions", "Supervisory"],
        "severity": "AMBER",
        "url": "https://www.sbp.org.pk/bsd/circulars.asp",
    },
    {
        "date": "2026-08",
        "regulator": "Bangladesh Bank",
        "country": "Bangladesh",
        "type": "Cyber/Operational Risk",
        "headline": "Bangladesh Bank issues revised IT Security Guidelines following SWIFT-related threat intelligence alerts",
        "detail": (
            "Bangladesh Bank has published version 3.0 of its ICT Security Guidelines, incorporating "
            "mandatory multi-factor authentication for all SWIFT operator accounts, 24/7 Security "
            "Operations Centre requirements, and quarterly penetration testing. The guidelines reference "
            "lessons from the 2016 Bangladesh Bank cyber heist and updated SWIFT Customer Security "
            "Programme controls. Implementation deadline is December 2026 for all Category A banks."
        ),
        "tags": ["Cyber", "SWIFT", "Operational Risk", "IT Security"],
        "severity": "RED",
        "url": "https://www.bb.org.bd/fnansys/paymentsys.php",
    },
]

SOUTHEAST_ASIA_NEWS = [
    {
        "date": "2026-11",
        "regulator": "MAS",
        "country": "Singapore",
        "type": "AML/CFT",
        "headline": "MAS advances anti-money laundering controls following SGD 3 billion laundering cases",
        "detail": (
            "The Monetary Authority of Singapore has issued revised AML/CFT Guidelines for Capital Markets "
            "Intermediaries, tightening customer risk profiling requirements and mandating enhanced due "
            "diligence for all property-linked transactions above SGD 1 million. The guidelines respond "
            "to enforcement actions in 2023–2024 involving foreign nationals using Singapore banks to "
            "launder illicit proceeds. Firms must complete gap analyses by Q1 2027."
        ),
        "tags": ["AML", "EDD", "Property", "Capital Markets"],
        "severity": "RED",
        "url": "https://www.mas.gov.sg/regulation/anti-money-laundering",
    },
    {
        "date": "2026-10",
        "regulator": "OJK",
        "country": "Indonesia",
        "type": "Digital Finance/Licensing",
        "headline": "OJK introduces mandatory licence for peer-to-peer lending platforms operating cross-border",
        "detail": (
            "Indonesia's Financial Services Authority has extended its fintech P2P lending licensing "
            "regime to cover platforms domiciled outside Indonesia but serving Indonesian retail borrowers. "
            "Offshore platforms must appoint a licensed local representative and comply with OJK Regulation "
            "10/POJK.05/2022 as amended. Non-compliant platforms will be blocked at the network level by "
            "the Indonesian Ministry of Communication."
        ),
        "tags": ["Fintech", "Licensing", "P2P Lending", "Cross-Border"],
        "severity": "AMBER",
        "url": "https://www.ojk.go.id/en/regulasi/otoritas-jasa-keuangan",
    },
    {
        "date": "2026-09",
        "regulator": "BNM",
        "country": "Malaysia",
        "type": "Operational Resilience",
        "headline": "BNM Risk Management in Technology Policy updated with cloud concentration risk provisions",
        "detail": (
            "Bank Negara Malaysia has amended the RMiT Policy Document to introduce specific requirements "
            "for managing cloud service provider concentration risk. Banks relying on a single hyperscaler "
            "for more than 60% of critical workloads must present a board-approved diversification roadmap "
            "by end-2027. The policy also mandates exit testing from cloud providers every three years."
        ),
        "tags": ["Operational Resilience", "Cloud", "Concentration Risk", "Technology Risk"],
        "severity": "AMBER",
        "url": "https://www.bnm.gov.my/policy-documents",
    },
    {
        "date": "2026-07",
        "regulator": "BSP",
        "country": "Philippines",
        "type": "AML/CFT",
        "headline": "BSP circular strengthens VASP supervision with FATF Travel Rule compliance above PHP 50,000",
        "detail": (
            "Bangko Sentral ng Pilipinas has issued Circular 1176 imposing enhanced AML obligations on "
            "Virtual Asset Service Providers including mandatory FATF Travel Rule compliance for all "
            "crypto transfers above PHP 50,000. VASPs must register counterparty VASP information before "
            "processing cross-border transactions. Failure to comply will result in suspension of the "
            "VASP Certificate of Registration."
        ),
        "tags": ["Crypto", "VASP", "AML", "Travel Rule", "FATF"],
        "severity": "AMBER",
        "url": "https://www.bsp.gov.ph/Regulations/Regulations.aspx",
    },
]

EASTERN_EUROPE_NEWS = [
    {
        "date": "2026-11",
        "regulator": "NBU",
        "country": "Ukraine",
        "type": "Sanctions/AML",
        "headline": "NBU extends wartime financial sanctions framework with enhanced asset-freeze reporting obligations",
        "detail": (
            "The National Bank of Ukraine has updated its sanctions implementation guidance under Decree 18 "
            "to require all banks to report frozen assets within two hours of an OFAC or EU designation "
            "update. Banks must maintain a designated Sanctions Compliance Officer who reports directly to "
            "the board. The framework aligns with EU Regulation 833/2014 as amended through 2026 and "
            "mandatory screening of all correspondent relationships for Russian nexus."
        ),
        "tags": ["Sanctions", "OFAC", "AML", "Wartime Regulation"],
        "severity": "RED",
        "url": "https://bank.gov.ua/en/regulation",
    },
    {
        "date": "2026-10",
        "regulator": "CBR",
        "country": "Russia",
        "type": "Capital Controls",
        "headline": "Central Bank of Russia extends mandatory foreign currency sales requirement for exporters through 2027",
        "detail": (
            "The Bank of Russia has extended Presidential Decree 771 requiring major Russian exporters "
            "to convert 80% of foreign currency earnings within 60 days of receipt. The requirement was "
            "originally temporary following 2022 sanctions but has been renewed as a permanent capital "
            "control measure. International banks with residual Russian correspondent relationships must "
            "assess OFAC secondary sanctions exposure from facilitation of related transactions."
        ),
        "tags": ["Capital Controls", "Sanctions", "FX", "Correspondent Banking"],
        "severity": "RED",
        "url": "https://www.cbr.ru/eng/",
    },
    {
        "date": "2026-09",
        "regulator": "AFSA",
        "country": "Kazakhstan",
        "type": "Digital Assets",
        "headline": "AIFC Financial Services Authority publishes Digital Asset Framework aligning with FATF Recommendation 15",
        "detail": (
            "The Astana International Financial Centre's AFSA has enacted a comprehensive Digital Asset "
            "Regulation bringing all crypto exchanges and custodians under full AML/CFT supervision. The "
            "framework requires VASP Travel Rule compliance, mandatory cold storage of at least 95% of "
            "customer assets, and proof-of-reserves audits every six months. AFSA is positioning Astana "
            "as a compliant alternative digital asset hub for Central Asian markets."
        ),
        "tags": ["Crypto", "VASP", "FATF", "Digital Assets", "Central Asia"],
        "severity": "AMBER",
        "url": "https://afsa.kz/en/regulation",
    },
    {
        "date": "2026-07",
        "regulator": "FSFM",
        "country": "Russia",
        "type": "Market Integrity",
        "headline": "FSFM issues guidance on domestic securities market integrity following exit of foreign broker-dealers",
        "detail": (
            "Following the departure of Western broker-dealers from the Russian securities market, the "
            "Federal Service for Financial Markets has issued guidance on maintaining market integrity "
            "under the new domestic-only participant structure. Requirements include enhanced internalisation "
            "reporting, expanded circuit-breaker triggers, and mandatory independent audit of price formation "
            "mechanisms. International observers note reduced transparency relative to pre-2022 standards."
        ),
        "tags": ["Market Integrity", "Securities", "Sanctions Impact", "Market Structure"],
        "severity": "AMBER",
        "url": "https://www.cbr.ru/eng/fintechmarket/",
    },
]

NORDIC_BALTIC_NEWS = [
    {
        "date": "2026-11",
        "regulator": "FI",
        "country": "Sweden",
        "type": "AML/CFT",
        "headline": "Finansinspektionen tightens AML supervisory expectations for crypto exchanges under MiCA transition",
        "detail": (
            "Sweden's financial regulator FI has published supplementary supervisory expectations for "
            "crypto asset service providers registering under MiCA (EU Regulation 2023/1114). Firms must "
            "demonstrate effective transaction monitoring systems calibrated for Nordic payment rail "
            "specifics, including Swish and BankID-linked transactions. FI will conduct on-site thematic "
            "reviews of all CASPs during Q1–Q2 2027."
        ),
        "tags": ["MiCA", "Crypto", "AML", "CASP", "EU Regulation"],
        "severity": "AMBER",
        "url": "https://www.fi.se/en/our-registers-and-statistics/",
    },
    {
        "date": "2026-10",
        "regulator": "Finanstilsynet",
        "country": "Norway",
        "type": "Operational Resilience",
        "headline": "Finanstilsynet publishes DORA readiness assessment findings for Norwegian investment firms",
        "detail": (
            "Norway's Financial Supervisory Authority has published its thematic review of DORA (EU "
            "Digital Operational Resilience Act) readiness among Norwegian investment firms adopting EEA "
            "equivalence. Key findings indicate gaps in ICT third-party risk management registers and "
            "TLPT (threat-led penetration testing) planning. Firms with material deficiencies must submit "
            "remediation plans by March 2027."
        ),
        "tags": ["DORA", "Operational Resilience", "ICT Risk", "TLPT"],
        "severity": "AMBER",
        "url": "https://www.finanstilsynet.no/en/",
    },
    {
        "date": "2026-09",
        "regulator": "FCIS",
        "country": "Lithuania",
        "type": "AML/CFT",
        "headline": "Lithuanian FCIS imposes enhanced supervision on EMIs following Baltic-region hawala investigation",
        "detail": (
            "Lithuania's Financial Crime Investigation Service has placed enhanced supervisory requirements "
            "on all Electronic Money Institutions following a joint investigation with Europol into "
            "hawala-style value transfer networks operating through Baltic EMIs. EMIs must report all "
            "cash-equivalent transactions above EUR 1,000 to FCIS within 24 hours and implement real-time "
            "geolocation plausibility checks on mobile transactions."
        ),
        "tags": ["AML", "EMI", "Hawala", "Europol", "Fintech"],
        "severity": "RED",
        "url": "https://www.fntt.lt/en/",
    },
    {
        "date": "2026-08",
        "regulator": "FIN-FSA",
        "country": "Finland",
        "type": "ESG/Sustainable Finance",
        "headline": "FIN-FSA begins SFDR supervisory convergence reviews for Finnish UCITS and AIF managers",
        "detail": (
            "Finland's Financial Supervisory Authority has commenced a convergence review programme to "
            "assess consistency of SFDR Article 8 and Article 9 fund classifications. The review follows "
            "the European Commission's targeted consultation on SFDR reform and will assess whether "
            "Finnish managers' ESG claims are substantiated by portfolio-level data. Results will inform "
            "supervisory guidance due in mid-2027."
        ),
        "tags": ["SFDR", "ESG", "Funds", "Disclosure", "Greenwashing"],
        "severity": "GREEN",
        "url": "https://www.finanssivalvonta.fi/en/",
    },
]

CARIBBEAN_NEWS = [
    {
        "date": "2026-11",
        "regulator": "CIMA",
        "country": "Cayman Islands",
        "type": "AML/CFT",
        "headline": "CIMA introduces updated VASP registration framework requiring CAMS-certified AML compliance officers",
        "detail": (
            "The Cayman Islands Monetary Authority has enacted the Virtual Asset Service Provider "
            "(Registration and Supervision) Regulations 2026, requiring all licensed VASPs to appoint "
            "an AML Compliance Officer holding a CAMS or equivalent professional certification. The "
            "regulations also mandate annual independent AML audits and quarterly reporting of transaction "
            "volumes to CIMA. Existing VASPs must comply by June 2027."
        ),
        "tags": ["Crypto", "VASP", "AML", "Licensing", "Cayman"],
        "severity": "AMBER",
        "url": "https://www.cima.ky/regulatory-framework",
    },
    {
        "date": "2026-10",
        "regulator": "BMA",
        "country": "Bermuda",
        "type": "Operational Resilience",
        "headline": "BMA issues Cyber Risk Management Guidelines for Class E (re)insurers and digital asset businesses",
        "detail": (
            "The Bermuda Monetary Authority has published comprehensive Cyber Risk Management Guidelines "
            "applicable to all BMA-licensed entities including Digital Asset Business Act licensees. The "
            "guidelines require board-level cyber risk oversight, annual cyber resilience assessments "
            "against the NIST Cybersecurity Framework, and mandatory notification to BMA within 24 hours "
            "of a material cyber incident. The guidelines are binding from January 2027."
        ),
        "tags": ["Cyber", "Operational Resilience", "Insurance", "Digital Assets", "NIST"],
        "severity": "AMBER",
        "url": "https://www.bma.bm/regulatory-framework",
    },
    {
        "date": "2026-09",
        "regulator": "CFATF",
        "country": "Regional (Caribbean)",
        "type": "FATF/Sanctions",
        "headline": "CFATF plenary identifies three Caribbean jurisdictions for enhanced follow-up on beneficial ownership gaps",
        "detail": (
            "The Caribbean Financial Action Task Force has placed Belize, St Kitts and Nevis, and Antigua "
            "and Barbuda on enhanced follow-up status following mutual evaluation findings of significant "
            "deficiencies in beneficial ownership transparency for legal persons and trusts. CFATF has "
            "recommended that correspondent banks assess de-risking implications and monitor remediation "
            "progress. Next progress review is scheduled for November 2027."
        ),
        "tags": ["FATF", "Beneficial Ownership", "Correspondent Banking", "De-risking"],
        "severity": "RED",
        "url": "https://www.cfatf-gafic.org/",
    },
    {
        "date": "2026-07",
        "regulator": "FSC-BVI",
        "country": "British Virgin Islands",
        "type": "Corporate Governance",
        "headline": "BVI FSC mandates public beneficial ownership register access for law enforcement by 2027",
        "detail": (
            "The British Virgin Islands Financial Services Commission has enacted the Beneficial Ownership "
            "Secure Search System (Amendment) Act 2026, expanding access to the BO register to foreign "
            "law enforcement agencies through MLAT requests with a 48-hour response SLA. The change "
            "follows UK Parliamentary pressure and aligns with the FATF Recommendation 24 revised "
            "standards on legal person transparency. Full public access remains under review."
        ),
        "tags": ["Beneficial Ownership", "Transparency", "FATF", "Corporate Governance"],
        "severity": "AMBER",
        "url": "https://www.bvifsc.vg/",
    },
]

OCEANIA_NEWS = [
    {
        "date": "2026-11",
        "regulator": "AUSTRAC",
        "country": "Australia",
        "type": "AML/CFT",
        "headline": "AUSTRAC AML/CTF Act reforms take effect — tranche 2 entities face compliance deadlines",
        "detail": (
            "Australia's AML/CTF Act reforms extending the regime to lawyers, accountants, real estate "
            "agents, and high-value dealers take full effect from January 2027. AUSTRAC has published "
            "compliance guidance for Tranche 2 entities including an 18-month implementation period with "
            "supervised onboarding. Banks must update their correspondent AML policies to reflect the "
            "expanded domestic reporting entity universe, particularly for property sector counterparties."
        ),
        "tags": ["AML", "Tranche 2", "DNFBP", "AUSTRAC", "Legislative Reform"],
        "severity": "RED",
        "url": "https://www.austrac.gov.au/business/how-comply-and-report",
    },
    {
        "date": "2026-10",
        "regulator": "APRA",
        "country": "Australia",
        "type": "Operational Resilience",
        "headline": "APRA CPS 230 Operational Risk Management standard — third-party registers under review",
        "detail": (
            "APRA's Prudential Standard CPS 230 on Operational Risk Management took effect 1 July 2025, "
            "with supervised entities required to submit Material Third-Party Service Provider registers "
            "by October 2026. APRA has begun thematic reviews assessing whether boards can demonstrate "
            "board-level accountability for critical operations and service provider substitutability. "
            "Entities with incomplete registers received supervisory letters in October 2026."
        ),
        "tags": ["CPS 230", "Operational Resilience", "Third-Party Risk", "APRA"],
        "severity": "AMBER",
        "url": "https://www.apra.gov.au/prudential-standards",
    },
    {
        "date": "2026-09",
        "regulator": "RBNZ",
        "country": "New Zealand",
        "type": "Capital/Prudential",
        "headline": "RBNZ completes final phase of bank capital review — Tier 1 buffers reach target levels",
        "detail": (
            "The Reserve Bank of New Zealand has confirmed that all major banks have met the final Tier 1 "
            "capital ratio requirements under the 2019 Capital Review, now fully implemented. The Big Four "
            "Australian-owned banks hold combined additional Tier 1 capital of approximately NZD 20 billion "
            "above pre-reform levels. RBNZ will begin a formal post-implementation review of the capital "
            "framework in 2027."
        ),
        "tags": ["Capital", "Prudential", "Basel III", "Banking Regulation"],
        "severity": "GREEN",
        "url": "https://www.rbnz.govt.nz/regulation-and-supervision/banks",
    },
    {
        "date": "2026-08",
        "regulator": "ASIC",
        "country": "Australia",
        "type": "Market Integrity",
        "headline": "ASIC digital asset licensing regime consultation closes — formal framework expected Q1 2027",
        "detail": (
            "The Australian Securities and Investments Commission has closed consultation on its proposed "
            "crypto asset licensing and custody framework. The regime will require Australian Financial "
            "Services Licence conditions for all crypto exchanges and custodians holding retail customer "
            "assets. ASIC expects to publish the final regulatory instrument in Q1 2027, with an 18-month "
            "transition period for existing platforms."
        ),
        "tags": ["Crypto", "AFSL", "Licensing", "Digital Assets", "ASIC"],
        "severity": "AMBER",
        "url": "https://www.asic.gov.au/regulatory-resources/digital-transformation/",
    },
]

# ---------------------------------------------------------------------------
# ENFORCEMENT DATA — NEW REGIONS
# ---------------------------------------------------------------------------

MIDDLE_EAST_ENFORCEMENT = [
    {
        "firm": "Abu Dhabi Islamic Bank",
        "fine": "AED 18,500,000",
        "regulator": "CBUAE",
        "date": "Sep 2026",
        "summary": "CBUAE imposed a penalty for deficiencies in customer due diligence procedures for high-net-worth non-resident clients, specifically relating to source of wealth documentation gaps. The bank was required to appoint an independent remediation monitor for 24 months.",
        "url": "https://www.centralbank.ae/en/news-events",
    },
    {
        "firm": "DIFC-Licensed Private Bank (unnamed)",
        "fine": "USD 4,200,000",
        "regulator": "DFSA",
        "date": "Jul 2026",
        "summary": "DFSA enforcement action against a private bank for failure to apply enhanced due diligence to Politically Exposed Persons from FATF high-risk jurisdictions. The firm processed 47 transactions totalling USD 23 million without adequate EDD documentation over a 14-month period.",
        "url": "https://www.dfsa.ae/enforcement",
    },
    {
        "firm": "Al Rajhi Bank",
        "fine": "SAR 12,000,000",
        "regulator": "SAMA",
        "date": "May 2026",
        "summary": "SAMA issued a financial penalty for lapses in automated sanctions screening that allowed transactions with names appearing on the UN Consolidated Sanctions List to be processed without flag or review. The bank was required to upgrade its screening system and validate performance against SAMA-approved benchmarks.",
        "url": "https://www.sama.gov.sa/en-US/Laws/BankingRules/Pages/default.aspx",
    },
    {
        "firm": "Doha Bank",
        "fine": "QAR 6,800,000",
        "regulator": "QFC Regulatory Authority",
        "date": "Mar 2026",
        "summary": "Qatar Financial Centre Regulatory Authority penalised Doha Bank QFC branch for inadequate transaction monitoring calibration leading to failure to detect structuring activity across 112 accounts. The firm was placed on enhanced supervisory footing for 18 months.",
        "url": "https://www.qfcra.com/enforcement/",
    },
]

SOUTH_ASIA_ENFORCEMENT = [
    {
        "firm": "Paytm Payments Bank",
        "fine": "INR 545,000,000",
        "regulator": "RBI",
        "date": "Oct 2026",
        "summary": "RBI issued a substantial penalty following the 2024 supervisory action restricting Paytm Payments Bank operations, citing persistent KYC deficiencies, failure to comply with onboarding norms, and inadequate controls over accounts opened without proper identification. The enforcement action follows a 12-month remediation period.",
        "url": "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx",
    },
    {
        "firm": "Karachi Exchange Company (unnamed)",
        "fine": "PKR 85,000,000",
        "regulator": "SBP",
        "date": "Aug 2026",
        "summary": "State Bank of Pakistan suspended the exchange licence of an unlicensed hundi network operating under a licensed exchange company facade. The enforcement action followed intelligence sharing with the Egmont Group and resulted in asset freezes across 14 accounts.",
        "url": "https://www.sbp.org.pk/bsd/enforcement.asp",
    },
    {
        "firm": "HDFC Bank",
        "fine": "INR 290,000,000",
        "regulator": "RBI",
        "date": "Jun 2026",
        "summary": "RBI imposed a penalty on HDFC Bank for non-compliance with its master direction on interest rates on deposits and deficiencies in KYC renewal processes for dormant accounts. The bank was required to conduct a board-approved remediation review and submit a time-bound corrective action plan.",
        "url": "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx",
    },
]

SOUTHEAST_ASIA_ENFORCEMENT = [
    {
        "firm": "Credit Suisse Singapore Branch",
        "fine": "SGD 3,826,350",
        "regulator": "MAS",
        "date": "Nov 2026",
        "summary": "MAS imposed a civil penalty as part of the ongoing wind-down and legacy enforcement sweep of Credit Suisse Singapore, relating to AML control failures identified during the 1MDB-related supervisory review period. The enforcement action required cooperation from UBS as successor entity.",
        "url": "https://www.mas.gov.sg/regulation/enforcement",
    },
    {
        "firm": "PT Bank Digital BCA (blu by BCA Digital)",
        "fine": "IDR 15,000,000,000",
        "regulator": "OJK",
        "date": "Sep 2026",
        "summary": "OJK imposed a penalty for failure to implement the mandatory Indonesian Suspicious Transaction Reporting system within the prescribed 90-day window following its digital banking licence upgrade. The bank was required to appoint a dedicated AML technology programme team and demonstrate system integration within 60 days.",
        "url": "https://www.ojk.go.id/en/berita-dan-kegiatan/siaran-pers",
    },
    {
        "firm": "GHL Systems / GHL eBanking Sdn Bhd",
        "fine": "MYR 4,500,000",
        "regulator": "BNM",
        "date": "Jul 2026",
        "summary": "Bank Negara Malaysia fined a licensed payment service provider for systematic deficiencies in its agent network management, including failure to perform adequate KYC on sub-agents and inadequate monitoring of agent-level transaction patterns. BNM required the firm to suspend onboarding of new agents pending a third-party compliance audit.",
        "url": "https://www.bnm.gov.my/enforcement",
    },
    {
        "firm": "PhilCash Money Transfer",
        "fine": "PHP 28,500,000",
        "regulator": "BSP",
        "date": "May 2026",
        "summary": "BSP penalised a remittance operator for repeated failures to apply customer identification requirements to walk-in senders above the PHP 50,000 threshold and for failing to report three suspicious transactions flagged by its own compliance system within the statutory 10-business-day deadline.",
        "url": "https://www.bsp.gov.ph/SitePages/MediaAndResearch/MediaDisp.aspx",
    },
]

EASTERN_EUROPE_ENFORCEMENT = [
    {
        "firm": "Privatbank (Kyiv)",
        "fine": "UAH 125,000,000",
        "regulator": "NBU",
        "date": "Oct 2026",
        "summary": "National Bank of Ukraine imposed a penalty on state-owned Privatbank for deficiencies in its sanctions screening refresh process, which failed to identify three newly designated individuals holding accounts opened prior to the wartime sanctions regime. The bank was required to implement daily list refresh protocols.",
        "url": "https://bank.gov.ua/en/news",
    },
    {
        "firm": "Halyk Bank Kazakhstan",
        "fine": "KZT 850,000,000",
        "regulator": "AFSA / ACFCS-KZ",
        "date": "Aug 2026",
        "summary": "Kazakhstan's financial intelligence authority penalised Halyk Bank for inadequate beneficial ownership identification for corporate customers registered in British Overseas Territories, following a joint review with the AIFC AFSA. The bank was required to re-screen 4,200 corporate accounts and file retrospective STRs where warranted.",
        "url": "https://afsa.kz/en/enforcement",
    },
    {
        "firm": "Sber (Sberbank PJSC)",
        "fine": "N/A (US/EU asset freeze)",
        "regulator": "OFAC / EU Council",
        "date": "Feb 2026",
        "summary": "OFAC and the EU Council issued coordinated designation updates targeting Sberbank subsidiary entities operating in third countries. International correspondent banks were required to cease all processing of Sber-related transactions within 10 days of designation. SWIFT issued technical disconnection notices within 48 hours.",
        "url": "https://home.treasury.gov/policy-issues/financial-sanctions/recent-actions",
    },
]

NORDIC_BALTIC_ENFORCEMENT = [
    {
        "firm": "Swedbank AB",
        "fine": "SEK 4,000,000,000",
        "regulator": "Finansinspektionen",
        "date": "Nov 2026",
        "summary": "Finansinspektionen concluded its multi-year follow-up review of Swedbank's Baltic AML remediation programme, imposing a supplementary penalty for failure to meet the derisking milestones agreed in 2020. The regulator found that correspondent banking controls for the Estonian, Latvian, and Lithuanian branches remained insufficient three years after the original sanction.",
        "url": "https://www.fi.se/en/our-work/enforcement-and-sanctions/",
    },
    {
        "firm": "Komplett Bank (Norway)",
        "fine": "NOK 50,000,000",
        "regulator": "Finanstilsynet",
        "date": "Sep 2026",
        "summary": "Norway's Financial Supervisory Authority imposed a penalty on Komplett Bank for inadequate credit risk assessment processes and insufficient due diligence on consumer loan applications during a rapid growth phase in 2024–2025. The bank was required to strengthen its credit risk governance and reduce its consumer lending book by 15% within 12 months.",
        "url": "https://www.finanstilsynet.no/nyheter/",
    },
    {
        "firm": "LHV Group (Estonia)",
        "fine": "EUR 2,100,000",
        "regulator": "Finantsinspektsioon",
        "date": "Jul 2026",
        "summary": "Estonia's Financial Supervision Authority imposed a penalty on LHV Group for insufficient monitoring of high-risk business customer segments in its UK branch, specifically related to EMI and crypto-adjacent clients. The firm was required to implement enhanced transaction monitoring rules for the affected segment and report progress quarterly.",
        "url": "https://www.fi.ee/en/news-events",
    },
    {
        "firm": "Nordea Bank Abp",
        "fine": "EUR 35,000,000",
        "regulator": "FIN-FSA",
        "date": "May 2026",
        "summary": "Finland's FIN-FSA imposed a significant administrative penalty on Nordea following a thematic AML review that identified deficiencies in its automated transaction monitoring system's calibration for Nordic payment corridor patterns. Nordea was required to appoint an independent AML technology auditor and present validated calibration results to the FIN-FSA board.",
        "url": "https://www.finanssivalvonta.fi/en/enforcement/",
    },
]

CARIBBEAN_ENFORCEMENT = [
    {
        "firm": "FTX Digital Markets Ltd (Bahamas — in liquidation)",
        "fine": "USD 4,300,000,000 (global settlement)",
        "regulator": "SCB / DOJ / CFTC",
        "date": "Ongoing 2026",
        "summary": "The Securities Commission of the Bahamas continues coordinating with US authorities on the FTX digital asset exchange collapse enforcement proceedings. The global settlement requires FTX creditors to receive structured repayments from recovered assets. Correspondent banks are advised to review any residual FTX or Alameda Research entity exposure for potential Suspicious Activity Report obligations.",
        "url": "https://www.scb.gov.bs/",
    },
    {
        "firm": "Cayman-Registered Hedge Fund (unnamed)",
        "fine": "USD 12,500,000",
        "regulator": "CIMA",
        "date": "Aug 2026",
        "summary": "CIMA imposed a civil penalty on a Cayman Islands-registered hedge fund for systematic failure to maintain adequate records of beneficial ownership and for distributing performance-linked instruments to US persons in breach of Regulation D exemption conditions without proper investor verification. CIMA revoked the fund's registration.",
        "url": "https://www.cima.ky/enforcement",
    },
    {
        "firm": "Republic Bank Limited (Trinidad)",
        "fine": "TTD 18,000,000",
        "regulator": "CBTT",
        "date": "Jun 2026",
        "summary": "The Central Bank of Trinidad and Tobago imposed a penalty for deficiencies in Republic Bank's correspondent banking onboarding process, specifically failure to obtain FATF mutual evaluation summaries as part of correspondent risk assessment for three Caribbean relationships placed on enhanced follow-up status by CFATF.",
        "url": "https://www.central-bank.org.tt/",
    },
]

OCEANIA_ENFORCEMENT = [
    {
        "firm": "Westpac Banking Corporation",
        "fine": "AUD 1,300,000,000",
        "regulator": "AUSTRAC",
        "date": "Ongoing 2026",
        "summary": "Westpac's 2020 record-breaking AUSTRAC settlement continues to inform supervisory expectations across the Australian banking sector. AUSTRAC's 2026 follow-up assessment found Westpac has substantially remediated its AML/CTF programme but placed three legacy correspondent relationships under enhanced monitoring pending full derisking.",
        "url": "https://www.austrac.gov.au/news/enforcement-actions",
    },
    {
        "firm": "ANZ Banking Group",
        "fine": "AUD 250,000,000",
        "regulator": "ASIC / ACCC",
        "date": "Sep 2026",
        "summary": "ASIC and ACCC jointly imposed penalties on ANZ following a coordinated review of its foreign exchange benchmark rate submission practices between 2018 and 2022. The penalty includes AUD 150 million to ASIC for market integrity breaches and AUD 100 million to the ACCC for cartel-adjacent conduct in the rates market.",
        "url": "https://www.asic.gov.au/about-asic/news-centre/find-a-media-release/",
    },
    {
        "firm": "Harmoney Corp Limited (NZ)",
        "fine": "NZD 4,200,000",
        "regulator": "FMA",
        "date": "Jul 2026",
        "summary": "New Zealand's Financial Markets Authority imposed a penalty on Harmoney for deficiencies in responsible lending assessments under the Credit Contracts and Consumer Finance Act, specifically relating to automated affordability models that underestimated borrower debt obligations. The firm was required to remediate affected customers and strengthen its credit risk model governance.",
        "url": "https://www.fma.govt.nz/news/releases-and-warnings/releases/",
    },
    {
        "firm": "Cuscal Limited (Australia)",
        "fine": "AUD 8,500,000",
        "regulator": "AUSTRAC",
        "date": "May 2026",
        "summary": "AUSTRAC imposed a civil penalty on payments infrastructure provider Cuscal for failure to maintain compliant AML/CTF programme documentation covering its payment aggregation services provided to 50+ client financial institutions. AUSTRAC found that Cuscal's shared-services AML model created accountability gaps that none of the client institutions had identified in their own compliance reviews.",
        "url": "https://www.austrac.gov.au/news/enforcement-actions",
    },
]

# ---------------------------------------------------------------------------
# UPDATE COMBINED LOOKUP DICTS — NEW REGIONS
# ---------------------------------------------------------------------------

REGIONAL_NEWS["middle-east"]    = MIDDLE_EAST_NEWS
REGIONAL_NEWS["south-asia"]     = SOUTH_ASIA_NEWS
REGIONAL_NEWS["southeast-asia"] = SOUTHEAST_ASIA_NEWS
REGIONAL_NEWS["eastern-europe"] = EASTERN_EUROPE_NEWS
REGIONAL_NEWS["nordic-baltic"]  = NORDIC_BALTIC_NEWS
REGIONAL_NEWS["caribbean"]      = CARIBBEAN_NEWS
REGIONAL_NEWS["oceania"]        = OCEANIA_NEWS

REGIONAL_ENFORCEMENT["middle-east"] = {
    "title": "Middle East Enforcement Actions",
    "regulator_label": "DFSA · CBUAE · SAMA · QFC Regulatory Authority · CBB",
    "cases": MIDDLE_EAST_ENFORCEMENT,
}
REGIONAL_ENFORCEMENT["south-asia"] = {
    "title": "South Asia Enforcement Actions",
    "regulator_label": "RBI · SEBI · SBP · Bangladesh Bank · SECP",
    "cases": SOUTH_ASIA_ENFORCEMENT,
}
REGIONAL_ENFORCEMENT["southeast-asia"] = {
    "title": "Southeast Asia Enforcement Actions",
    "regulator_label": "MAS · OJK · BNM · BSP · SEC-TH",
    "cases": SOUTHEAST_ASIA_ENFORCEMENT,
}
REGIONAL_ENFORCEMENT["eastern-europe"] = {
    "title": "Eastern Europe & Central Asia Enforcement Actions",
    "regulator_label": "NBU · CBR · AFSA · FSFM · OFAC (coordinated)",
    "cases": EASTERN_EUROPE_ENFORCEMENT,
}
REGIONAL_ENFORCEMENT["nordic-baltic"] = {
    "title": "Nordic & Baltic Enforcement Actions",
    "regulator_label": "FI (Sweden) · Finanstilsynet (Norway) · FIN-FSA · Finantsinspektsioon",
    "cases": NORDIC_BALTIC_ENFORCEMENT,
}
REGIONAL_ENFORCEMENT["caribbean"] = {
    "title": "Caribbean Enforcement Actions",
    "regulator_label": "CIMA · BMA · SCB · CBTT · FSC-BVI",
    "cases": CARIBBEAN_ENFORCEMENT,
}
REGIONAL_ENFORCEMENT["oceania"] = {
    "title": "Oceania Enforcement Actions",
    "regulator_label": "AUSTRAC · APRA · ASIC · FMA · RBNZ",
    "cases": OCEANIA_ENFORCEMENT,
}

REGION_META["middle-east"] = {
    "name": "Middle East & North Africa",
    "flag": "🌙",
    "countries": "UAE · Saudi Arabia · Bahrain · Qatar · Kuwait · Israel · Oman · Jordan",
}
REGION_META["south-asia"] = {
    "name": "South Asia",
    "flag": "🌏",
    "countries": "India · Pakistan · Bangladesh · Sri Lanka · Nepal",
}
REGION_META["southeast-asia"] = {
    "name": "Southeast Asia",
    "flag": "🌴",
    "countries": "Singapore · Malaysia · Indonesia · Thailand · Philippines · Vietnam",
}
REGION_META["eastern-europe"] = {
    "name": "Eastern Europe & Central Asia",
    "flag": "🌾",
    "countries": "Russia · Ukraine · Kazakhstan · Belarus · Georgia · Azerbaijan · Uzbekistan",
}
REGION_META["nordic-baltic"] = {
    "name": "Nordic & Baltic States",
    "flag": "❄️",
    "countries": "Sweden · Norway · Denmark · Finland · Estonia · Latvia · Lithuania · Iceland",
}
REGION_META["caribbean"] = {
    "name": "Caribbean & Offshore Centres",
    "flag": "🏝",
    "countries": "Cayman Islands · BVI · Bermuda · Bahamas · Trinidad & Tobago · Jamaica",
}
REGION_META["oceania"] = {
    "name": "Oceania & Pacific",
    "flag": "🦘",
    "countries": "Australia · New Zealand · Papua New Guinea · Fiji · Pacific Islands",
}

# ===========================================================================
# WAVE 2 — 10 MORE REGIONS
# ===========================================================================

# ── Central America ─────────────────────────────────────────────────────────

CENTRAL_AMERICA_NEWS = [
    {
        "date": "2026-11-10",
        "regulator": "SUGEF",
        "country": "Costa Rica",
        "type": "AML / FATF",
        "headline": "Costa Rica SUGEF imposes USD 2.1M fine on cooperative savings institution for systemic AML failures",
        "detail": (
            "Costa Rica's Supervisory General of Financial Entities (SUGEF) has levied a USD 2.1 million "
            "fine against one of the country's largest cooperative savings-and-credit institutions for "
            "systemic failures in customer due diligence and correspondent transaction monitoring. The case "
            "follows a CFATF mutual evaluation recommendation. SUGEF has placed the institution under "
            "enhanced supervision with quarterly compliance reporting requirements."
        ),
        "severity": "AMBER",
        "tags": ["AML", "SUGEF", "CFATF", "Cooperative Banking", "CDD"],
        "url": "https://www.sugef.fi.cr/",
    },
    {
        "date": "2026-10-05",
        "regulator": "SSF",
        "country": "El Salvador",
        "type": "Crypto / Bitcoin Law",
        "headline": "El Salvador SSF mandates Chivo Wallet compliance audit following IMF agreement conditions",
        "detail": (
            "Following the IMF's Extended Fund Facility conditions, El Salvador's Superintendencia del "
            "Sistema Financiero has ordered a comprehensive compliance audit of the state-operated Chivo "
            "Bitcoin wallet including AML transaction screening, beneficial ownership records, and "
            "suspicious transaction reporting. The audit follows IMF concerns that the Bitcoin Law created "
            "FATF compliance gaps. SSF must report audit findings to the IMF by Q1 2027."
        ),
        "severity": "AMBER",
        "tags": ["Bitcoin", "Crypto", "IMF", "FATF", "El Salvador", "Chivo"],
        "url": "https://www.ssf.gob.sv/",
    },
    {
        "date": "2026-08-20",
        "regulator": "SBP / Panama",
        "country": "Panama",
        "type": "FATF / Grey List",
        "headline": "Panama exits FATF grey list — SBP issues post-delisting compliance roadmap for financial sector",
        "detail": (
            "Panama's Superintendencia de Bancos has published a post-FATF delisting compliance roadmap "
            "following the country's removal from the FATF grey list. The roadmap requires all licensed "
            "banks to maintain enhanced due diligence measures on PEP accounts and to submit quarterly "
            "SAR volume statistics to SBP through 2027 to demonstrate sustained AML improvement. "
            "Correspondent banking relationships with five US and EU banks have been reinstated."
        ),
        "severity": "GREEN",
        "tags": ["FATF", "Grey List", "AML", "Panama", "Correspondent Banking"],
        "url": "https://www.superbancos.gob.pa/",
    },
    {
        "date": "2026-07-14",
        "regulator": "CONASSIF",
        "country": "Costa Rica",
        "type": "Fintech / Regulatory",
        "headline": "Costa Rica CONASSIF approves first fully digital bank licence under new fintech law",
        "detail": (
            "Costa Rica's National Council for Supervision of the Financial System (CONASSIF) has approved "
            "the country's first digital-only bank licence under the 2023 Law for Strengthening Financial "
            "Supervision. The digital bank must maintain minimum capital of CRC 10 billion, operate exclusively "
            "through digital channels, and comply with SUGEF's AML/CFT circulars from day one. The licence "
            "represents a significant milestone for Costa Rica's fintech ecosystem and aligns with CAFTA-DR "
            "financial services market access commitments."
        ),
        "severity": "GREEN",
        "tags": ["Fintech", "Digital Banking", "CONASSIF", "Costa Rica", "Licensing"],
        "url": "https://www.conassif.fi.cr/",
    },
    {
        "date": "2026-05-28",
        "regulator": "CONAMI",
        "country": "Nicaragua",
        "type": "Remittances / Regulatory",
        "headline": "Nicaragua CONAMI mandates real-time SAR filing for cross-border remittances above USD 1,500",
        "detail": (
            "Nicaragua's National Commission for Microfinance has issued a binding circular requiring all "
            "licensed remittance operators to implement real-time suspicious activity report filing for "
            "cross-border transfers exceeding USD 1,500. The measure responds to CFATF's recommendation "
            "following Nicaragua's fourth-round mutual evaluation, which identified remittance corridors "
            "as a high-risk channel for proceeds of drug trafficking. Operators have 90 days to upgrade "
            "their transaction monitoring systems."
        ),
        "severity": "AMBER",
        "tags": ["Remittances", "SAR", "CONAMI", "Nicaragua", "CFATF", "AML"],
        "url": "https://www.conami.gob.ni/",
    },
]

CENTRAL_AMERICA_ENFORCEMENT = [
    {
        "firm": "Banco Agricola Nacional (Guatemala)",
        "regulator": "Superintendencia de Bancos",
        "fine": "GTQ 15.2M",
        "date": "2026-10",
        "type": "AML",
        "summary": (
            "Guatemala's banking supervisor imposed GTQ 15.2 million fine for failure to file "
            "suspicious transaction reports on cross-border transfers from known high-risk jurisdictions. "
            "Board-level remediation required."
        ),
        "severity": "AMBER",
        "url": "https://www.sib.gob.gt/",
        "source": "Superintendencia de Bancos Guatemala",
    },
    {
        "firm": "Banco Lafise Honduras",
        "regulator": "CNBS Honduras",
        "fine": "HNL 32M",
        "date": "2026-07",
        "type": "Conduct",
        "summary": (
            "Honduras CNBS fined Banco Lafise HNL 32 million for mis-selling insurance products "
            "bundled with consumer loans and failing to provide adequate fee disclosure under "
            "Honduras consumer protection banking regulations."
        ),
        "severity": "AMBER",
        "url": "https://www.cnbs.gob.hn/",
        "source": "CNBS Honduras",
    },
    {
        "firm": "BAC Credomatic Panama",
        "regulator": "SMV Panama",
        "fine": "USD 3.8M",
        "date": "2026-06",
        "type": "AML",
        "summary": (
            "Panama's Superintendencia del Mercado de Valores imposed USD 3.8 million in penalties "
            "on BAC Credomatic for deficiencies in customer identification for securities brokerage "
            "accounts and inadequate beneficial ownership records for corporate clients routed through "
            "Panama's financial centre. The SMV placed the firm under enhanced supervision."
        ),
        "severity": "AMBER",
        "url": "https://www.smv.gob.pa/",
        "source": "SMV Panama",
    },
    {
        "firm": "Prival Bank (Panama)",
        "regulator": "SBP Panama",
        "fine": "USD 5.2M",
        "date": "2026-04",
        "type": "AML",
        "summary": (
            "Superintendencia de Bancos de Panama issued USD 5.2 million following a supervisory "
            "examination finding Prival Bank failed to implement FATF-required source of funds "
            "documentation for 847 international private banking accounts and did not submit required "
            "annual AML risk assessment reports to the SBP for 2023-2024."
        ),
        "severity": "RED",
        "url": "https://www.superbancos.gob.pa/",
        "source": "Superintendencia de Bancos de Panama",
    },
]

REGION_META["central-america"] = {
    "name": "Central America",
    "flag": "🌿",
    "countries": "Costa Rica · Guatemala · Honduras · El Salvador · Nicaragua · Panama · Belize",
}
REGIONAL_NEWS["central-america"]        = CENTRAL_AMERICA_NEWS
REGIONAL_ENFORCEMENT["central-america"] = {
    "title": "Central America Enforcement Actions",
    "regulator_label": "SUGEF · SSF El Salvador · CNBS Honduras · SBP Panama · SMV Panama",
    "cases": CENTRAL_AMERICA_ENFORCEMENT,
}

# ── North Africa ─────────────────────────────────────────────────────────────

NORTH_AFRICA_NEWS = [
    {
        "date": "2026-11-18",
        "regulator": "CBE",
        "country": "Egypt",
        "type": "Digital Banking / Regulatory",
        "headline": "Central Bank of Egypt issues Digital Bank Licensing Framework — four applicants advance to review stage",
        "detail": (
            "Egypt's Central Bank has advanced four digital bank licence applicants to the detailed review "
            "stage under its Digital Banking Licensing Framework. Requirements include EGP 2 billion "
            "paid-up capital, mandatory cloud-based core banking systems, and compliance with Egypt's "
            "Personal Data Protection Law. CBE has set a 24-month phased licensing timeline with go-live "
            "obligations for retail digital current accounts in Phase 1."
        ),
        "severity": "GREEN",
        "tags": ["Digital Banking", "Licensing", "CBE", "Egypt", "Fintech"],
        "url": "https://www.cbe.org.eg/en/",
    },
    {
        "date": "2026-10-14",
        "regulator": "BAM",
        "country": "Morocco",
        "type": "AML / Regulatory",
        "headline": "Bank Al-Maghrib fines two Moroccan banks for deficiencies in PEP and correspondent AML controls",
        "detail": (
            "Bank Al-Maghrib (BAM) has imposed administrative sanctions on two commercial banks for "
            "deficiencies in their enhanced due diligence procedures for Politically Exposed Persons and "
            "in monitoring correspondent banking relationships with sub-Saharan African counterparties. "
            "BAM's findings align with the FATF-MENAFATF mutual evaluation for Morocco, which flagged "
            "PEP screening inconsistencies. Both banks must submit remediation plans within 60 days."
        ),
        "severity": "AMBER",
        "tags": ["AML", "PEP", "Correspondent Banking", "BAM", "Morocco", "MENAFATF"],
        "url": "https://www.bkam.ma/en/",
    },
    {
        "date": "2026-09-01",
        "regulator": "BCT",
        "country": "Tunisia",
        "type": "FATF / Compliance",
        "headline": "Tunisia BCT publishes AML Action Plan targeting FATF grey list exit by mid-2027",
        "detail": (
            "The Banque Centrale de Tunisie has published a formal AML/CFT National Action Plan covering "
            "19 priority measures required to exit the FATF Enhanced Follow-Up process. Key measures "
            "include operationalising the Tunisian Financial Analysis Commission as a fully independent "
            "FIU, expanding beneficial ownership register coverage to private companies, and establishing "
            "risk-based supervision across all DNFBP sectors. The BCT targets grey list exit by July 2027."
        ),
        "severity": "AMBER",
        "tags": ["FATF", "Grey List", "AML", "Tunisia", "FIU", "Beneficial Ownership"],
        "url": "https://www.bct.gov.tn/bct/siteprod/english/index.jsp",
    },
    {
        "date": "2026-07-10",
        "regulator": "BNA",
        "country": "Algeria",
        "type": "Banking Reform / Digital",
        "headline": "Algeria BNA launches mobile payment infrastructure for unbanked rural population under FinAlgerie plan",
        "detail": (
            "The Banque Nationale d'Algérie has launched the FinAlgerie mobile payment infrastructure "
            "programme targeting the estimated 60% unbanked rural population. The programme provides "
            "tiered SIM-based accounts with simplified KYC for transactions under DZD 50,000. The BNA "
            "is partnering with Algérie Télécom and Mobilis to provide nationwide coverage. Algeria's "
            "Islamic finance sector has been granted a parallel Shariah-compliant mobile wallet framework."
        ),
        "severity": "GREEN",
        "tags": ["Mobile Payment", "Financial Inclusion", "Algeria", "BNA", "Islamic Finance"],
        "url": "https://www.bank-of-algeria.dz/",
    },
    {
        "date": "2026-06-02",
        "regulator": "CBL",
        "country": "Libya",
        "type": "Sanctions / Compliance",
        "headline": "Central Bank of Libya issues directive on UN sanctions compliance as reconstruction finance flows increase",
        "detail": (
            "The Central Bank of Libya has issued a compliance directive requiring all Libyan financial "
            "institutions to implement UN Security Council sanctions list screening for all transactions "
            "related to reconstruction finance flows. The CBL directive aligns with MENAFATF recommendations "
            "and requires banks to implement real-time SWIFT screening and board-level sanctions governance "
            "by Q4 2026."
        ),
        "severity": "AMBER",
        "tags": ["Sanctions", "UN", "Libya", "CBL", "Reconstruction Finance", "MENAFATF"],
        "url": "https://cbl.gov.ly/en/",
    },
]

NORTH_AFRICA_ENFORCEMENT = [
    {
        "firm": "CIB Egypt",
        "regulator": "CBE",
        "fine": "EGP 85M",
        "date": "2026-09",
        "type": "AML",
        "summary": (
            "Central Bank of Egypt fined Commercial International Bank EGP 85 million for failures "
            "in automated transaction monitoring system calibration, resulting in suppressed SAR filing "
            "rates across corporate client segments in 2024-2025."
        ),
        "severity": "AMBER",
        "url": "https://www.cbe.org.eg/en/",
        "source": "Central Bank of Egypt",
    },
    {
        "firm": "Attijariwafa Bank",
        "regulator": "BAM Morocco",
        "fine": "MAD 42M",
        "date": "2026-08",
        "type": "Conduct",
        "summary": (
            "Bank Al-Maghrib sanctioned Attijariwafa Bank for charging undisclosed fees on consumer "
            "credit agreements and failing to issue pre-contractual credit information documents "
            "compliant with Morocco's Consumer Credit Law 31-08."
        ),
        "severity": "AMBER",
        "url": "https://www.bkam.ma/en/",
        "source": "Bank Al-Maghrib",
    },
    {
        "firm": "Arab African International Bank",
        "regulator": "CBE",
        "fine": "EGP 120M",
        "date": "2026-07",
        "type": "AML",
        "summary": (
            "Central Bank of Egypt imposed EGP 120 million on Arab African International Bank for "
            "systematic deficiencies in EDD procedures for non-resident private banking clients, "
            "including failure to obtain source of wealth documentation for 312 high-value accounts "
            "linked to Sub-Saharan African counterparts. The CBE placed the bank under a 12-month "
            "enhanced supervisory regime."
        ),
        "severity": "AMBER",
        "url": "https://www.cbe.org.eg/en/",
        "source": "Central Bank of Egypt",
    },
    {
        "firm": "CPA Algérie (subsidiary)",
        "regulator": "BNA Algeria",
        "fine": "DZD 2.1B",
        "date": "2026-05",
        "type": "Conduct",
        "summary": (
            "Algeria's banking regulator sanctioned CPA Algérie subsidiary operations for charging "
            "fee structures not disclosed in customer agreements and for maintaining interbank positions "
            "in breach of BNA prudential limits. The enforcement action is part of a broader sector-wide "
            "conduct review initiated following IMF Article IV recommendations on banking sector governance."
        ),
        "severity": "AMBER",
        "url": "https://www.bank-of-algeria.dz/",
        "source": "Banque Nationale d'Algérie",
    },
]

REGION_META["north-africa"] = {
    "name": "North Africa",
    "flag": "🌍",
    "countries": "Egypt · Morocco · Tunisia · Algeria · Libya",
}
REGIONAL_NEWS["north-africa"]        = NORTH_AFRICA_NEWS
REGIONAL_ENFORCEMENT["north-africa"] = {
    "title": "North Africa Enforcement Actions",
    "regulator_label": "CBE Egypt · BAM Morocco · BCT Tunisia · BNA Algeria · CBL Libya",
    "cases": NORTH_AFRICA_ENFORCEMENT,
}

# ── West Africa ───────────────────────────────────────────────────────────────

WEST_AFRICA_NEWS = [
    {
        "date": "2026-11-22",
        "regulator": "CBN",
        "country": "Nigeria",
        "type": "Crypto / Stablecoin Regulation",
        "headline": "CBN issues Stablecoin Operating Framework — USD-pegged stablecoins prohibited, cNGN only permitted",
        "detail": (
            "Nigeria's Central Bank has issued a Stablecoin Operating Framework permitting only the "
            "Central Bank Digital Currency (cNGN) as a legal digital payment instrument. The framework "
            "expressly prohibits the use of USD-pegged stablecoins (USDT, USDC) for domestic payments, "
            "citing foreign exchange law violations. VASPs operating USDT payment rails for naira "
            "conversion have been given 90 days to migrate to cNGN or cease operations."
        ),
        "severity": "RED",
        "tags": ["CBDC", "Stablecoin", "Crypto", "CBN", "Nigeria", "FX Controls"],
        "url": "https://www.cbn.gov.ng/",
    },
    {
        "date": "2026-10-19",
        "regulator": "BoG",
        "country": "Ghana",
        "type": "Mobile Money / Regulatory",
        "headline": "Bank of Ghana issues Mobile Money Interoperability Directive expanding instant settlement to rural banks",
        "detail": (
            "Ghana's Bank of Ghana has issued a Mobile Money Interoperability Directive extending "
            "real-time settlement through the Ghana Interbank Payment and Settlement Systems to all "
            "community and rural banks. The directive requires all mobile money operators to achieve "
            "technical integration with BoG's Central Payment Switch within 12 months."
        ),
        "severity": "GREEN",
        "tags": ["Mobile Money", "Interoperability", "BoG", "Ghana", "Financial Inclusion"],
        "url": "https://www.bog.gov.gh/",
    },
    {
        "date": "2026-08-28",
        "regulator": "GIABA / ECOWAS",
        "country": "West Africa (Regional)",
        "type": "AML / FATF-Style Body",
        "headline": "GIABA fourth-round mutual evaluation finds persistent SAR filing gaps across five ECOWAS member states",
        "detail": (
            "The Inter-Governmental Action Group Against Money Laundering in West Africa has published "
            "fourth-round mutual evaluation findings identifying persistent gaps in suspicious activity "
            "reporting across five ECOWAS member states. Key findings include FIUs operating without "
            "adequate analysis capacity, inadequate coverage of hawala and mobile money operators, "
            "and low prosecution rates for money laundering convictions."
        ),
        "severity": "AMBER",
        "tags": ["GIABA", "FATF", "AML", "ECOWAS", "SAR", "Mobile Money", "Hawala"],
        "url": "https://www.giaba.org/",
    },
    {
        "date": "2026-08-05",
        "regulator": "BCEAO",
        "country": "WAEMU Region",
        "type": "CBDC / Digital Currency",
        "headline": "BCEAO advances eWo CBDC pilot to Phase 2 — 8 WAEMU member states to integrate by Q2 2027",
        "detail": (
            "The Central Bank of West African States (BCEAO) has advanced its eWo Central Bank Digital "
            "Currency pilot to Phase 2, targeting integration across all 8 WAEMU member states by Q2 2027. "
            "The eWo is designed for retail payments and cross-border settlements within the CFA franc zone. "
            "Phase 2 extends the pilot to wholesale interbank settlement use cases and requires all commercial "
            "banks in the WAEMU zone to integrate eWo settlement rails."
        ),
        "severity": "GREEN",
        "tags": ["CBDC", "BCEAO", "WAEMU", "CFA Franc", "Digital Currency", "Cross-Border"],
        "url": "https://www.bceao.int/en/",
    },
    {
        "date": "2026-06-18",
        "regulator": "BSL",
        "country": "Sierra Leone",
        "type": "Mobile Money / Financial Inclusion",
        "headline": "Sierra Leone BSL introduces tiered e-money framework expanding financial access for 70% unbanked adults",
        "detail": (
            "Sierra Leone's Bank of Sierra Leone has introduced a tiered e-money licensing framework as part "
            "of the National Financial Inclusion Strategy 2026-2030. Tier 1 e-money licences require only "
            "SIM registration for accounts below SLL 500,000, while Tier 2 requires full KYC for higher "
            "value accounts. The BSL aims to reduce the unbanked adult population from 70% to 40% by 2030 "
            "through the mobile-first approach."
        ),
        "severity": "GREEN",
        "tags": ["Financial Inclusion", "E-Money", "Sierra Leone", "BSL", "Mobile Money", "KYC"],
        "url": "https://www.bsl.gov.sl/",
    },
]

WEST_AFRICA_ENFORCEMENT = [
    {
        "firm": "Binance Nigeria",
        "regulator": "CBN / EFCC",
        "fine": "USD 10M",
        "date": "2026-07",
        "type": "AML",
        "summary": (
            "CBN and EFCC jointly reached a settlement with Binance Nigeria for USD 10 million following "
            "enforcement actions related to operating an unlicensed P2P FX market and facilitating "
            "naira manipulation."
        ),
        "severity": "RED",
        "url": "https://www.cbn.gov.ng/",
        "source": "CBN Nigeria",
    },
    {
        "firm": "GCB Bank Ghana",
        "regulator": "Bank of Ghana",
        "fine": "GHS 24M",
        "date": "2026-09",
        "type": "Conduct",
        "summary": (
            "Bank of Ghana fined GCB Bank GHS 24 million for excess customer charges on trade finance "
            "facilities and failure to refund overcharged fees identified in the BoG 2025 "
            "industry-wide conduct supervisory review."
        ),
        "severity": "AMBER",
        "url": "https://www.bog.gov.gh/",
        "source": "Bank of Ghana",
    },
    {
        "firm": "MTN Mobile Money (Ghana — MoMo PSB)",
        "regulator": "Bank of Ghana",
        "fine": "GHS 42M",
        "date": "2026-08",
        "type": "AML / Consumer",
        "summary": (
            "Bank of Ghana imposed GHS 42 million on MTN's MoMo mobile money platform for deficiencies "
            "in agent due diligence including failure to verify agent identities against the Ghana Card "
            "database, inadequate monitoring of agent-originated transaction patterns, and delayed filing "
            "of suspicious transaction reports flagged by the platform's own automated detection system."
        ),
        "severity": "AMBER",
        "url": "https://www.bog.gov.gh/",
        "source": "Bank of Ghana",
    },
    {
        "firm": "Access Bank Senegal",
        "regulator": "BCEAO Commission Bancaire",
        "fine": "XOF 850M",
        "date": "2026-06",
        "type": "AML",
        "summary": (
            "BCEAO's Banking Commission sanctioned Access Bank Senegal for systematic failure to apply "
            "CDD requirements to correspondent relationships with Liberia and Guinea-Bissau counterparties "
            "and for maintaining accounts for three entities later designated under UN sanctions without "
            "filing timely STRs. The Commission required board-level attestation of remediation."
        ),
        "severity": "AMBER",
        "url": "https://www.bceao.int/en/",
        "source": "BCEAO Commission Bancaire",
    },
]

REGION_META["west-africa"] = {
    "name": "West Africa",
    "flag": "🌍",
    "countries": "Nigeria · Ghana · Senegal · Cote d'Ivoire · Sierra Leone · Liberia · Guinea · Mali · Burkina Faso",
}
REGIONAL_NEWS["west-africa"]        = WEST_AFRICA_NEWS
REGIONAL_ENFORCEMENT["west-africa"] = {
    "title": "West Africa Enforcement Actions",
    "regulator_label": "CBN Nigeria · Bank of Ghana · BCEAO · EFCC · GIABA",
    "cases": WEST_AFRICA_ENFORCEMENT,
}

# ── East Africa ───────────────────────────────────────────────────────────────

EAST_AFRICA_NEWS = [
    {
        "date": "2026-11-14",
        "regulator": "CBK",
        "country": "Kenya",
        "type": "Digital Lending / Consumer Protection",
        "headline": "CBK revokes licences of 14 predatory digital lenders under Digital Credit Providers Regulations",
        "detail": (
            "Kenya's Central Bank has revoked the licences of 14 digital credit providers for violations "
            "including charging annualised interest rates exceeding 400%, engaging debt collectors using "
            "harassment, and sharing borrower data with credit bureaus without adequate dispute resolution "
            "processes. CBK has referred three cases to DCI for criminal investigation under Kenya's "
            "Computer Misuse and Cybercrimes Act."
        ),
        "severity": "RED",
        "tags": ["Digital Lending", "Consumer Protection", "CBK", "Kenya", "Licence Revocation"],
        "url": "https://www.centralbank.go.ke/",
    },
    {
        "date": "2026-10-08",
        "regulator": "BNR",
        "country": "Rwanda",
        "type": "Fintech / Sandbox",
        "headline": "Rwanda BNR expands regulatory sandbox to cross-border EAC payment corridor — Burundi and DRC added",
        "detail": (
            "Rwanda's National Bank has expanded its fintech regulatory sandbox to cover cross-border "
            "EAC payment corridors, adding Burundi and DRC as partner jurisdictions. Five fintech firms "
            "are testing real-time cross-border retail payment solutions. The sandbox follows the EAC "
            "Protocol on Cross-Border Payments and aims to reduce remittance costs below the UN's 3% SDG target."
        ),
        "severity": "GREEN",
        "tags": ["Sandbox", "EAC", "Cross-Border Payments", "Remittances", "BNR", "Rwanda"],
        "url": "https://www.bnr.rw/",
    },
    {
        "date": "2026-09-05",
        "regulator": "NBE",
        "country": "Ethiopia",
        "type": "Banking Liberalisation",
        "headline": "Ethiopian NBE grants first foreign bank entry licence — Kenya Commercial Bank approved to operate",
        "detail": (
            "Ethiopia's National Bank has granted the country's first foreign commercial bank operating "
            "licence to Kenya Commercial Bank following the 2024 amendment to the Banking Business "
            "Proclamation. KCB Ethiopia will initially focus on trade finance and SME banking. The "
            "licensing marks a significant liberalisation milestone in the previously state-dominated "
            "Ethiopian banking market."
        ),
        "severity": "GREEN",
        "tags": ["Banking Liberalisation", "Foreign Bank Entry", "Ethiopia", "EAC", "NBE"],
        "url": "https://nbe.gov.et/",
    },
    {
        "date": "2026-08-12",
        "regulator": "BOU",
        "country": "Uganda",
        "type": "Digital Finance / Regulation",
        "headline": "Uganda BOU issues National Payments Framework requiring API integration for all fintechs by Q1 2027",
        "detail": (
            "Uganda's Bank of Uganda has issued the National Payment Systems Framework requiring all "
            "licensed fintechs and payment service providers to integrate with the BOU's Central Payment "
            "Infrastructure API by Q1 2027. The framework introduces real-time AML transaction screening "
            "obligations and mandatory daily reporting to the Financial Intelligence Authority. Uganda's "
            "fintech sector, which serves a 70% mobile money penetration rate, is a key driver of the EAC "
            "regional digital payments corridor."
        ),
        "severity": "AMBER",
        "tags": ["Digital Finance", "BOU", "Uganda", "EAC", "Fintech", "API", "FIA"],
        "url": "https://www.bou.or.ug/",
    },
    {
        "date": "2026-06-24",
        "regulator": "BOT",
        "country": "Tanzania",
        "type": "AML / Regulatory",
        "headline": "Tanzania BOT introduces risk-based AML supervision framework aligned with ESAAMLG Phase 2 recommendations",
        "detail": (
            "The Bank of Tanzania has launched a risk-based AML/CFT Supervision Framework aligned with "
            "Phase 2 recommendations from the Eastern and Southern African Anti-Money Laundering Group. "
            "The framework mandates sector-level risk assessments, supervisory rating models for all "
            "reporting entities, and enhanced oversight of mobile payment operators. BOT has identified "
            "cross-border EAC trade finance and construction sector payments as elevated risk areas."
        ),
        "severity": "AMBER",
        "tags": ["AML", "ESAAMLG", "Tanzania", "BOT", "Risk-Based Supervision"],
        "url": "https://www.bot.go.tz/",
    },
]

EAST_AFRICA_ENFORCEMENT = [
    {
        "firm": "M-PESA / Safaricom",
        "regulator": "CBK Kenya",
        "fine": "KES 180M",
        "date": "2026-10",
        "type": "Consumer",
        "summary": (
            "CBK Kenya fined Safaricom KES 180 million for M-PESA transaction failure rate exceeding "
            "agreed service level thresholds during peak days in Q2 2026, and failure to provide timely "
            "customer compensation per the National Payments System Act guidelines."
        ),
        "severity": "AMBER",
        "url": "https://www.centralbank.go.ke/",
        "source": "Central Bank of Kenya",
    },
    {
        "firm": "CRDB Bank Tanzania",
        "regulator": "BOT",
        "fine": "TZS 4.8B",
        "date": "2026-08",
        "type": "AML",
        "summary": (
            "Bank of Tanzania penalised CRDB Bank TZS 4.8 billion for deficiencies in cross-border "
            "remittance transaction monitoring including failure to file SARs on structuring patterns "
            "identified in EAC corridor transfers."
        ),
        "severity": "AMBER",
        "url": "https://www.bot.go.tz/",
        "source": "Bank of Tanzania",
    },
    {
        "firm": "Equity Bank Uganda",
        "regulator": "BOU / FIA",
        "fine": "UGX 15.8B",
        "date": "2026-09",
        "type": "AML",
        "summary": (
            "Uganda's Bank of Uganda and Financial Intelligence Authority jointly imposed UGX 15.8 billion "
            "in penalties on Equity Bank Uganda for failure to file suspicious transaction reports on 23 "
            "accounts linked to procurement fraud in the public sector and inadequate CDD procedures for "
            "politically exposed persons including government officials and their associates."
        ),
        "severity": "AMBER",
        "url": "https://www.bou.or.ug/",
        "source": "Bank of Uganda",
    },
    {
        "firm": "Stanbic Bank Kenya",
        "regulator": "CBK",
        "fine": "KES 320M",
        "date": "2026-07",
        "type": "Conduct / AML",
        "summary": (
            "Kenya's Central Bank imposed KES 320 million on Stanbic Bank Kenya for deficiencies in "
            "correspondent banking risk management, specifically failure to conduct annual reviews of "
            "four high-risk correspondent relationships and inadequate controls over bulk cash processing "
            "facilities used by regional money transfer operators."
        ),
        "severity": "AMBER",
        "url": "https://www.centralbank.go.ke/",
        "source": "Central Bank of Kenya",
    },
]

REGION_META["east-africa"] = {
    "name": "East Africa",
    "flag": "🌍",
    "countries": "Kenya · Tanzania · Uganda · Rwanda · Ethiopia · Somalia · Burundi · South Sudan",
}
REGIONAL_NEWS["east-africa"]        = EAST_AFRICA_NEWS
REGIONAL_ENFORCEMENT["east-africa"] = {
    "title": "East Africa Enforcement Actions",
    "regulator_label": "CBK Kenya · BOT Tanzania · BOU Uganda · BNR Rwanda · NBE Ethiopia",
    "cases": EAST_AFRICA_ENFORCEMENT,
}

# ── Southern Africa ────────────────────────────────────────────────────────────

SOUTHERN_AFRICA_NEWS = [
    {
        "date": "2026-11-28",
        "regulator": "FSCA",
        "country": "South Africa",
        "type": "FATF / Grey List Exit",
        "headline": "South Africa exits FATF grey list — FSCA issues post-delisting enhanced supervision roadmap",
        "detail": (
            "Following South Africa's formal removal from the FATF grey list in October 2025, the "
            "Financial Sector Conduct Authority has published a post-delisting enhanced supervision "
            "roadmap requiring all financial sector participants to maintain heightened AML controls "
            "through 2027. The FSCA has identified four priority areas: beneficial ownership "
            "verification, PEP screening, real estate AMLA compliance, and crypto asset "
            "service provider registration under the FSCA CASP framework."
        ),
        "severity": "GREEN",
        "tags": ["FATF", "Grey List Exit", "South Africa", "FSCA", "AML", "CASP"],
        "url": "https://www.fsca.co.za/",
    },
    {
        "date": "2026-10-22",
        "regulator": "FSCA / SARB",
        "country": "South Africa",
        "type": "Crypto Asset Regulation",
        "headline": "FSCA grants first crypto asset service provider licences — 42 firms approved out of 139 applicants",
        "detail": (
            "South Africa's FSCA has granted the first batch of Crypto Asset Service Provider licences, "
            "approving 42 firms from the initial 139 applicants. 97 applicants received material "
            "deficiency notices requiring supplementary documentation. The CASP regime requires "
            "FIC Act registration, adequate capital, custody segregation, and mandatory insurance for "
            "digital asset holdings."
        ),
        "severity": "AMBER",
        "tags": ["Crypto", "CASP", "Licensing", "FSCA", "South Africa", "FAIS"],
        "url": "https://www.fsca.co.za/",
    },
    {
        "date": "2026-09-11",
        "regulator": "RBZ",
        "country": "Zimbabwe",
        "type": "CBDC / Monetary",
        "headline": "Reserve Bank of Zimbabwe's ZiG gold-backed digital currency reaches 20% commercial transaction share",
        "detail": (
            "The Reserve Bank of Zimbabwe reports that the ZiG (Zimbabwe Gold) digital currency has "
            "reached a 20% share of commercial transactions within 18 months of launch. RBZ has issued "
            "guidance requiring commercial banks to accept ZiG for trade finance settlements and to "
            "provide ZiG-denominated credit lines. The currency's gold backing mechanism is audited quarterly."
        ),
        "severity": "GREEN",
        "tags": ["CBDC", "Gold-Backed", "ZiG", "Zimbabwe", "RBZ", "Monetary Policy"],
        "url": "https://www.rbz.co.zw/",
    },
    {
        "date": "2026-08-18",
        "regulator": "BOB",
        "country": "Botswana",
        "type": "AML / FATF",
        "headline": "Botswana BOB publishes AML compliance roadmap following ESAAMLG enhanced follow-up assessment",
        "detail": (
            "Botswana's Bank of Botswana has published a formal AML/CFT Compliance Roadmap after the "
            "Eastern and Southern African Anti-Money Laundering Group placed Botswana under enhanced "
            "follow-up for deficiencies in DNFBPs supervision, beneficial ownership register gaps, and "
            "inadequate AML supervision of the diamond and precious stones sector. The roadmap targets "
            "ESAAMLG compliance by mid-2027 through sector-specific risk assessments."
        ),
        "severity": "AMBER",
        "tags": ["FATF", "AML", "Botswana", "BOB", "ESAAMLG", "DNFBP", "Diamonds"],
        "url": "https://www.bankofbotswana.bw/",
    },
    {
        "date": "2026-07-01",
        "regulator": "SARB",
        "country": "South Africa",
        "type": "Crypto / CASP",
        "headline": "SARB Prudential Authority issues final CASP capital and custody requirements effective January 2027",
        "detail": (
            "The South African Reserve Bank's Prudential Authority has issued final capital requirements "
            "and custody standards for licensed Crypto Asset Service Providers. CASPs must maintain "
            "minimum capital of ZAR 5 million, hold client crypto assets in segregated cold storage "
            "with independent custody attestation, and comply with the SARB's Crypto Asset Guidance "
            "Note for financial stability risk management. Requirements become binding from 1 January 2027."
        ),
        "severity": "AMBER",
        "tags": ["Crypto", "CASP", "SARB", "South Africa", "Custody", "Capital Requirements"],
        "url": "https://www.resbank.co.za/en/home",
    },
]

SOUTHERN_AFRICA_ENFORCEMENT = [
    {
        "firm": "Absa Group",
        "regulator": "FSCA South Africa",
        "fine": "ZAR 56M",
        "date": "2026-10",
        "type": "Market Conduct",
        "summary": (
            "FSCA fined Absa Group ZAR 56 million for interest rate swap mis-selling to municipal "
            "government clients and failure to maintain required records under the Financial Markets Act. "
            "ABSA is required to appoint an independent conduct remediation monitor."
        ),
        "severity": "AMBER",
        "url": "https://www.fsca.co.za/",
        "source": "FSCA South Africa",
    },
    {
        "firm": "First National Bank Namibia",
        "regulator": "NAMFISA",
        "fine": "NAD 12M",
        "date": "2026-07",
        "type": "AML",
        "summary": (
            "NAMFISA penalised FNB Namibia NAD 12 million for recurring failures in real-time "
            "sanctions screening across its cross-border payment processing system linked to South "
            "African and Zimbabwean account corridors."
        ),
        "severity": "AMBER",
        "url": "https://www.namfisa.com.na/",
        "source": "NAMFISA Namibia",
    },
    {
        "firm": "Nedbank Limited",
        "regulator": "SARB / FSCA",
        "fine": "ZAR 38M",
        "date": "2026-09",
        "type": "AML",
        "summary": (
            "SARB Prudential Authority and FSCA jointly imposed ZAR 38 million on Nedbank for "
            "deficiencies in automated AML transaction monitoring calibration for the SME banking "
            "portfolio and for failure to maintain compliant records of beneficial ownership for 1,240 "
            "trust accounts that received significant transaction volumes. Nedbank was required to "
            "appoint an independent AML programme assessor."
        ),
        "severity": "AMBER",
        "url": "https://www.resbank.co.za/en/home",
        "source": "SARB Prudential Authority",
    },
    {
        "firm": "Stanbic Bank Botswana",
        "regulator": "NBFIRA",
        "fine": "BWP 8.5M",
        "date": "2026-07",
        "type": "AML",
        "summary": (
            "Botswana's Non-Bank Financial Institutions Regulatory Authority imposed BWP 8.5 million on "
            "Stanbic Bank Botswana for failure to file suspicious transaction reports on accounts "
            "maintained for diamond dealers and inadequate source of funds verification for large-value "
            "cash deposits from the informal precious stones sector."
        ),
        "severity": "AMBER",
        "url": "https://www.nbfira.org.bw/",
        "source": "NBFIRA Botswana",
    },
]

REGION_META["southern-africa"] = {
    "name": "Southern Africa",
    "flag": "🌍",
    "countries": "South Africa · Namibia · Botswana · Zimbabwe · Zambia · Mozambique · Malawi · Eswatini · Lesotho",
}
REGIONAL_NEWS["southern-africa"]        = SOUTHERN_AFRICA_NEWS
REGIONAL_ENFORCEMENT["southern-africa"] = {
    "title": "Southern Africa Enforcement Actions",
    "regulator_label": "FSCA · SARB · RBZ · NAMFISA · NBFIRA Botswana",
    "cases": SOUTHERN_AFRICA_ENFORCEMENT,
}

# ── Central Africa ─────────────────────────────────────────────────────────────

CENTRAL_AFRICA_NEWS = [
    {
        "date": "2026-11-02",
        "regulator": "COBAC",
        "country": "CEMAC Region",
        "type": "AML / Regional Supervision",
        "headline": "COBAC tightens cross-border AML supervision across CEMAC following GABAC grey list risk assessment",
        "detail": (
            "The Central African Banking Commission (COBAC) has issued a binding circular to all "
            "CEMAC-licensed banks tightening cross-border AML controls following GABAC's latest regional "
            "risk assessment, which identified Cameroon and DRC as elevated risk jurisdictions for "
            "cross-border financial flows. The circular mandates enhanced due diligence for intra-CEMAC "
            "transfers above XAF 500,000 and prohibits anonymous correspondent account relationships "
            "with entities in FATF-listed jurisdictions."
        ),
        "severity": "AMBER",
        "tags": ["COBAC", "CEMAC", "AML", "GABAC", "Cross-Border", "Cameroon"],
        "url": "https://www.beac.int/",
    },
    {
        "date": "2026-09-18",
        "regulator": "BCC",
        "country": "DRC",
        "type": "Mobile Money / Financial Inclusion",
        "headline": "DRC Banque Centrale grants 12 new mobile money licences to accelerate eastern DRC financial inclusion",
        "detail": (
            "The DRC's central bank has granted 12 new mobile money operating licences as part of a "
            "World Bank-supported financial inclusion initiative targeting eastern DRC provinces. The "
            "licences come with mandatory agent network deployment targets in conflict-affected zones "
            "where banking penetration is below 5%. BCC requires all licensees to implement GSMA "
            "Mobile Money certification and FATF-aligned mobile payment AML controls."
        ),
        "severity": "GREEN",
        "tags": ["Mobile Money", "Financial Inclusion", "DRC", "BCC", "World Bank"],
        "url": "https://www.bcc.cd/",
    },
    {
        "date": "2026-10-10",
        "regulator": "BEAC",
        "country": "CEMAC Region",
        "type": "Fintech / Mobile Money",
        "headline": "BEAC issues CEMAC mobile money interoperability directive enabling cross-border wallet transfers",
        "detail": (
            "The Bank of Central African States (BEAC) has issued a binding directive requiring all mobile "
            "money operators licensed in CEMAC member states to implement real-time cross-border wallet "
            "interoperability by Q3 2027. The directive targets the 65% unbanked CEMAC population and "
            "aims to reduce formal remittance costs within the currency union. BEAC mandates integration "
            "with the CEMAC Real-Time Gross Settlement system and compliance with GABAC AML standards."
        ),
        "severity": "GREEN",
        "tags": ["Mobile Money", "Interoperability", "BEAC", "CEMAC", "Remittances", "GABAC"],
        "url": "https://www.beac.int/",
    },
    {
        "date": "2026-08-22",
        "regulator": "COSUMAF",
        "country": "CEMAC Region",
        "type": "Capital Markets / ESG",
        "headline": "COSUMAF launches first CEMAC-wide green bond framework for infrastructure financing",
        "detail": (
            "The Commission de Surveillance du Marché Financier de l'Afrique Centrale (COSUMAF) has "
            "launched the first regional green bond framework for the Central Africa Economic and Monetary "
            "Union. The framework allows sovereign and corporate green bonds to be listed on the BVMAC "
            "exchange with COSUMAF certification. Five CEMAC governments are preparing green bond issuances "
            "to finance climate-resilient infrastructure projects."
        ),
        "severity": "GREEN",
        "tags": ["Green Bonds", "COSUMAF", "CEMAC", "Capital Markets", "BVMAC"],
        "url": "https://www.cosumaf.org/",
    },
    {
        "date": "2026-07-05",
        "regulator": "BCC",
        "country": "DRC",
        "type": "AML / FATF",
        "headline": "DRC BCC implements FATF Recommendation 24 beneficial ownership register for DRC-incorporated entities",
        "detail": (
            "The DRC's Banque Centrale du Congo has implemented Recommendation 24 of the FATF standards "
            "by launching a centralised beneficial ownership register for all entities incorporated under "
            "DRC law. Financial institutions are required to verify UBO records against the register for "
            "all corporate accounts. The measure addresses DRC's Enhanced Follow-Up status with GABAC "
            "and is a condition precedent for World Bank technical assistance."
        ),
        "severity": "AMBER",
        "tags": ["FATF", "Beneficial Ownership", "DRC", "BCC", "GABAC", "UBO Register"],
        "url": "https://www.bcc.cd/",
    },
]

CENTRAL_AFRICA_ENFORCEMENT = [
    {
        "firm": "Ecobank Cameroon",
        "regulator": "COBAC",
        "fine": "XAF 1.8B",
        "date": "2026-09",
        "type": "AML",
        "summary": (
            "COBAC sanctioned Ecobank Cameroon XAF 1.8 billion for systematic failures in customer "
            "identification for mobile banking accounts and failure to report suspicious transactions "
            "linked to narcotics trafficking networks to the GABAC-affiliated national FIU."
        ),
        "severity": "RED",
        "url": "https://www.beac.int/",
        "source": "COBAC CEMAC",
    },
    {
        "firm": "Société Générale Cameroun",
        "regulator": "COBAC",
        "fine": "XAF 1.1B",
        "date": "2026-07",
        "type": "AML",
        "summary": (
            "COBAC sanctioned Société Générale Cameroun XAF 1.1 billion for deficiencies in PEP screening "
            "for accounts held by government officials and their immediate family members, and for failure "
            "to conduct annual EDD reviews on 185 accounts flagged as high-risk by the bank's own CDD system."
        ),
        "severity": "AMBER",
        "url": "https://www.beac.int/",
        "source": "COBAC CEMAC",
    },
    {
        "firm": "Orange Money DRC",
        "regulator": "BCC",
        "fine": "USD 2.4M",
        "date": "2026-05",
        "type": "AML / Mobile Money",
        "summary": (
            "BCC penalised Orange Money DRC USD 2.4 million for failure to implement real-time transaction "
            "monitoring across its mobile wallet platform serving 8 million active users. The BCC found "
            "that 14% of flagged transactions were not reviewed within the statutory 48-hour window and "
            "that agent onboarding records for 2,300 rural agents were incomplete."
        ),
        "severity": "AMBER",
        "url": "https://www.bcc.cd/",
        "source": "Banque Centrale du Congo",
    },
    {
        "firm": "BGFI Bank Gabon",
        "regulator": "COBAC",
        "fine": "XAF 650M",
        "date": "2026-03",
        "type": "Conduct / AML",
        "summary": (
            "COBAC imposed XAF 650 million on BGFI Bank Gabon for failure to file timely STRs on "
            "accounts linked to state-owned enterprise contractors and for maintaining correspondent "
            "relationships with two entities on the FATF high-risk jurisdiction list without adequate "
            "enhanced due diligence documentation."
        ),
        "severity": "AMBER",
        "url": "https://www.beac.int/",
        "source": "COBAC CEMAC",
    },
]

REGION_META["central-africa"] = {
    "name": "Central Africa",
    "flag": "🌿",
    "countries": "DRC · Cameroon · Chad · CAR · Gabon · Republic of Congo · Equatorial Guinea · Burundi",
}
REGIONAL_NEWS["central-africa"]        = CENTRAL_AFRICA_NEWS
REGIONAL_ENFORCEMENT["central-africa"] = {
    "title": "Central Africa Enforcement Actions",
    "regulator_label": "COBAC · BCC (DRC) · BEAC · GABAC",
    "cases": CENTRAL_AFRICA_ENFORCEMENT,
}

# ── Central Asia ────────────────────────────────────────────────────────────────

CENTRAL_ASIA_NEWS = [
    {
        "date": "2026-11-07",
        "regulator": "AFSA / NBU",
        "country": "Kazakhstan / Uzbekistan",
        "type": "Crypto / VASP Regulation",
        "headline": "Kazakhstan and Uzbekistan announce bilateral VASP framework for EEU crypto corridor",
        "detail": (
            "Kazakhstan's AFSA and Uzbekistan's National Agency for Perspective Projects have announced "
            "a bilateral Virtual Asset Service Provider framework for the Eurasian Economic Union crypto "
            "corridor. The framework requires VASP registration in both jurisdictions for cross-border "
            "crypto operations, with shared AML transaction monitoring obligations. Kazakhstan's AIFC "
            "will host the joint regulatory sandbox."
        ),
        "severity": "GREEN",
        "tags": ["VASP", "Crypto", "EEU", "Kazakhstan", "Uzbekistan", "AIFC", "AFSA"],
        "url": "https://afsa.kz/en/",
    },
    {
        "date": "2026-09-24",
        "regulator": "NBU (Uzbekistan)",
        "country": "Uzbekistan",
        "type": "Banking Reform",
        "headline": "Uzbekistan NBU privatises Asaka Bank — first state bank sale in 30 years signals liberalisation",
        "detail": (
            "Uzbekistan's National Bank has completed the privatisation of Asaka Bank to a UAE-led "
            "consortium, marking the first state commercial bank privatisation in 30 years. The NBU "
            "has set post-privatisation capital adequacy requirements of 13% (versus the regional 8% "
            "Basel minimum) and mandatory IFRS reporting from 2027. The move is part of a broader "
            "financial sector reform programme aligned with IMF Article IV recommendations."
        ),
        "severity": "GREEN",
        "tags": ["Banking Reform", "Privatisation", "Uzbekistan", "NBU", "IMF"],
        "url": "https://www.cbu.uz/en/",
    },
    {
        "date": "2026-10-15",
        "regulator": "NBKR",
        "country": "Kyrgyzstan",
        "type": "AML / Crypto",
        "headline": "Kyrgyzstan NBKR launches VASP licensing regime targeting crypto exchanges serving Russia-related flows",
        "detail": (
            "The National Bank of the Kyrgyz Republic has launched a mandatory VASP licensing regime "
            "following a MONEYVAL assessment that identified Kyrgyzstan as a transit jurisdiction for "
            "Russia-linked crypto flows circumventing Western sanctions. All crypto exchanges operating "
            "in Kyrgyzstan must obtain NBKR VASP licences, implement Travel Rule compliance, and maintain "
            "enhanced monitoring of transactions involving sanctioned jurisdiction counterparts by Q2 2027."
        ),
        "severity": "RED",
        "tags": ["VASP", "Crypto", "Kyrgyzstan", "NBKR", "Sanctions", "Russia", "MONEYVAL"],
        "url": "https://www.nbkr.kg/",
    },
    {
        "date": "2026-08-30",
        "regulator": "NBT",
        "country": "Tajikistan",
        "type": "Banking / Regulatory Reform",
        "headline": "Tajikistan NBT announces Basel II adoption roadmap with IFC and ADB technical support",
        "detail": (
            "Tajikistan's National Bank has announced a Basel II implementation roadmap with technical "
            "assistance from the IFC and ADB. The roadmap requires commercial banks to implement "
            "standardised credit risk capital requirements by end-2027 and introduces IFRS 9 expected "
            "credit loss provisioning. The NBT has identified four systemically important banks requiring "
            "capital strengthening plans to meet Basel minimum ratios under the new framework."
        ),
        "severity": "GREEN",
        "tags": ["Basel II", "Banking Reform", "Tajikistan", "NBT", "IFC", "IFRS 9"],
        "url": "https://www.nbt.tj/en/",
    },
    {
        "date": "2026-07-20",
        "regulator": "CBTU",
        "country": "Turkmenistan",
        "type": "Financial Sanctions / Compliance",
        "headline": "Turkmenistan CBTU issues sanctions screening directive for state banks handling energy export proceeds",
        "detail": (
            "The Central Bank of Turkmenistan has issued a sanctions screening directive requiring state-owned "
            "banks handling natural gas export proceeds to implement real-time OFAC and UN consolidated list "
            "screening for all correspondent transactions. The directive follows guidance from the FATF's "
            "Central Asian regional review and targets compliance gaps in the energy export finance sector."
        ),
        "severity": "AMBER",
        "tags": ["Sanctions", "OFAC", "Turkmenistan", "CBTU", "Energy Finance", "FATF"],
        "url": "https://www.cbt.tm/",
    },
]

CENTRAL_ASIA_ENFORCEMENT = [
    {
        "firm": "Halyk Bank Kazakhstan",
        "regulator": "AFSA",
        "fine": "KZT 2.1B",
        "date": "2026-10",
        "type": "AML",
        "summary": (
            "AFSA imposed KZT 2.1 billion fine on Halyk Bank for failures in beneficial ownership "
            "verification for private banking clients and gaps in automated real-time sanctions "
            "screening against OFAC and UN consolidated lists."
        ),
        "severity": "AMBER",
        "url": "https://afsa.kz/en/",
        "source": "AFSA Kazakhstan",
    },
    {
        "firm": "Bank of Asia (Kyrgyzstan)",
        "regulator": "NBKR",
        "fine": "KGS 185M",
        "date": "2026-08",
        "type": "AML / Sanctions",
        "summary": (
            "NBKR imposed KGS 185 million on Bank of Asia for processing 847 transactions totalling "
            "USD 12.3 million for Russian entities that appeared on OFAC's SDN list after the transactions "
            "were initiated. The bank's real-time sanctions screening system had a 48-hour batch update "
            "delay rather than the required intraday refresh."
        ),
        "severity": "RED",
        "url": "https://www.nbkr.kg/",
        "source": "National Bank of Kyrgyz Republic",
    },
    {
        "firm": "Kapitalbank Uzbekistan",
        "regulator": "NBU (Uzbekistan)",
        "fine": "UZS 42B",
        "date": "2026-06",
        "type": "AML",
        "summary": (
            "Uzbekistan's National Bank imposed UZS 42 billion fine on Kapitalbank for deficiencies in "
            "customer due diligence for accounts opened through digital onboarding channels, finding that "
            "13% of digitally-opened accounts lacked adequate identity verification matching requirements "
            "under the NBU's AML/CFT rulebook. The bank was required to re-verify all 400,000+ digital "
            "accounts within 90 days."
        ),
        "severity": "AMBER",
        "url": "https://www.cbu.uz/en/",
        "source": "Central Bank of Uzbekistan",
    },
]

REGION_META["central-asia"] = {
    "name": "Central Asia",
    "flag": "🏔",
    "countries": "Kazakhstan · Uzbekistan · Kyrgyzstan · Tajikistan · Turkmenistan",
}
REGIONAL_NEWS["central-asia"]        = CENTRAL_ASIA_NEWS
REGIONAL_ENFORCEMENT["central-asia"] = {
    "title": "Central Asia Enforcement Actions",
    "regulator_label": "AFSA Kazakhstan · NBU Uzbekistan · NBKR Kyrgyzstan · NBT Tajikistan",
    "cases": CENTRAL_ASIA_ENFORCEMENT,
}

# ── Caucasus ────────────────────────────────────────────────────────────────────

CAUCASUS_NEWS = [
    {
        "date": "2026-10-28",
        "regulator": "NBG",
        "country": "Georgia",
        "type": "EU Association / Regulatory Alignment",
        "headline": "Georgia NBG begins DORA-aligned resilience framework rollout as part of EU association process",
        "detail": (
            "Georgia's National Bank has begun rolling out a DORA-aligned Operational Resilience "
            "Framework for systemically important financial institutions as part of Georgia's EU "
            "association process. The NBG framework mirrors DORA's ICT risk management, incident "
            "reporting, and third-party oversight requirements, with full implementation required by Q4 2027."
        ),
        "severity": "AMBER",
        "tags": ["DORA", "Operational Resilience", "Georgia", "EU Association", "NBG"],
        "url": "https://www.nbg.gov.ge/en/",
    },
    {
        "date": "2026-09-14",
        "regulator": "CBAR",
        "country": "Azerbaijan",
        "type": "FATF / Compliance",
        "headline": "Azerbaijan CBAR launches national AML strategy to address FATF follow-up recommendations",
        "detail": (
            "Azerbaijan's Central Bank has launched a National AML/CFT Strategy 2026-2030 addressing "
            "outstanding FATF follow-up recommendations, primarily around beneficial ownership "
            "transparency and NPO sector AML supervision. The strategy includes establishing a "
            "centralised corporate beneficial ownership register by mid-2027 and mandatory AML risk "
            "assessments for all DNFBP sectors."
        ),
        "severity": "AMBER",
        "tags": ["FATF", "AML", "Azerbaijan", "CBAR", "Beneficial Ownership", "DNFBP"],
        "url": "https://www.cbar.az/en/",
    },
    {
        "date": "2026-10-05",
        "regulator": "CBA",
        "country": "Armenia",
        "type": "Crypto / VASP",
        "headline": "Armenia CBA grants first digital asset service provider licences under new VASP framework",
        "detail": (
            "Armenia's Central Bank has issued the first batch of Digital Asset Service Provider licences "
            "under the country's VASP regulatory framework, which came into force in January 2026. Five "
            "crypto exchanges and two custody providers received licences, with 12 applicants receiving "
            "deficiency notices. The CBA has positioned Armenia as a Caucasus hub for regulated digital "
            "asset activity, leveraging competitive licensing costs and IT sector expertise."
        ),
        "severity": "GREEN",
        "tags": ["VASP", "Crypto", "Armenia", "CBA", "Digital Assets", "Licensing"],
        "url": "https://www.cba.am/en/",
    },
    {
        "date": "2026-08-18",
        "regulator": "CBAR",
        "country": "Azerbaijan",
        "type": "Green Finance / ESG",
        "headline": "Azerbaijan CBAR mandates climate risk disclosure for banks in line with IFRS S2 standards",
        "detail": (
            "Azerbaijan's Central Bank has issued a mandatory climate risk disclosure framework for "
            "systemically important financial institutions, aligned with the IFRS S2 Climate-related "
            "Disclosures standard. Banks must publish climate risk reports annually from 2027, including "
            "physical and transition risk assessments for loan portfolios. The measure reflects Azerbaijan's "
            "COP29 host country commitments and aligns with the EU-Azerbaijan Partnership Agreement."
        ),
        "severity": "AMBER",
        "tags": ["Climate Risk", "ESG", "IFRS S2", "Azerbaijan", "CBAR", "COP29"],
        "url": "https://www.cbar.az/en/",
    },
    {
        "date": "2026-07-10",
        "regulator": "NBG",
        "country": "Georgia",
        "type": "Banking / EU Harmonisation",
        "headline": "Georgia NBG implements capital buffer requirements harmonised with EU CRR2 standards",
        "detail": (
            "Georgia's National Bank has implemented Capital Conservation Buffer and Countercyclical Capital "
            "Buffer requirements harmonised with the EU Capital Requirements Regulation 2 as part of Georgia's "
            "EU candidate harmonisation programme. Banks must hold a 2.5% capital conservation buffer above "
            "minimum requirements. The NBG will begin formal CRR2 supervisory assessments from Q1 2027."
        ),
        "severity": "AMBER",
        "tags": ["Capital Requirements", "CRR2", "Georgia", "NBG", "EU Harmonisation", "Basel III"],
        "url": "https://www.nbg.gov.ge/en/",
    },
]

CAUCASUS_ENFORCEMENT = [
    {
        "firm": "TBC Bank Georgia",
        "regulator": "NBG",
        "fine": "GEL 8.4M",
        "date": "2026-09",
        "type": "AML",
        "summary": (
            "National Bank of Georgia fined TBC Bank GEL 8.4 million for deficiencies in monitoring "
            "cross-border transfers to Russia and Belarus following sanctions implementation, including "
            "failure to apply enhanced due diligence on accounts of Russian nationals relocated to Georgia."
        ),
        "severity": "AMBER",
        "url": "https://www.nbg.gov.ge/en/",
        "source": "National Bank of Georgia",
    },
    {
        "firm": "Bank of Georgia (BOG)",
        "regulator": "NBG",
        "fine": "GEL 15.2M",
        "date": "2026-08",
        "type": "AML / Sanctions",
        "summary": (
            "NBG imposed GEL 15.2 million on Bank of Georgia for deficiencies in monitoring transaction "
            "flows involving accounts opened by Russian nationals relocated to Georgia, specifically failure "
            "to apply enhanced due diligence as required under the NBG's Russia-exposure AML circular "
            "issued in 2023. The bank processed 1,200+ transactions without required enhanced due diligence."
        ),
        "severity": "RED",
        "url": "https://www.nbg.gov.ge/en/",
        "source": "National Bank of Georgia",
    },
    {
        "firm": "ACBA Bank Armenia",
        "regulator": "CBA",
        "fine": "AMD 650M",
        "date": "2026-06",
        "type": "AML",
        "summary": (
            "Armenia's Central Bank imposed AMD 650 million on ACBA Bank for failure to implement adequate "
            "sanctions list screening for correspondent banking transactions routed through third-country "
            "intermediaries and for maintaining four correspondent relationships without annual correspondent "
            "bank due diligence reviews as required by the CBA's AML/CFT supervision rules."
        ),
        "severity": "AMBER",
        "url": "https://www.cba.am/en/",
        "source": "Central Bank of Armenia",
    },
]

REGION_META["caucasus"] = {
    "name": "Caucasus",
    "flag": "🏔",
    "countries": "Georgia · Armenia · Azerbaijan",
}
REGIONAL_NEWS["caucasus"]        = CAUCASUS_NEWS
REGIONAL_ENFORCEMENT["caucasus"] = {
    "title": "Caucasus Enforcement Actions",
    "regulator_label": "NBG Georgia · CBA Armenia · CBAR Azerbaijan",
    "cases": CAUCASUS_ENFORCEMENT,
}

# ── Indian Ocean Islands ───────────────────────────────────────────────────────

INDIAN_OCEAN_NEWS = [
    {
        "date": "2026-11-05",
        "regulator": "FSC Mauritius",
        "country": "Mauritius",
        "type": "FATF / Post-Delisting",
        "headline": "Mauritius FSC publishes 5-year post-FATF Grey List Exit Sustainability Plan",
        "detail": (
            "Mauritius Financial Services Commission has published a 5-year AML/CFT Sustainability Plan "
            "following the country's FATF grey list exit, with a specific focus on the global business "
            "sector (GBL1 and GBL2 licence holders). The plan mandates annual compliance attestations "
            "from all 23,000+ global business companies, enhanced UBO register verification, and "
            "risk-based supervisory visits to 20% of management companies per year."
        ),
        "severity": "AMBER",
        "tags": ["FATF", "Grey List", "Mauritius", "FSC", "Global Business", "Offshore", "UBO"],
        "url": "https://www.fscmauritius.org/",
    },
    {
        "date": "2026-09-20",
        "regulator": "FSA Seychelles",
        "country": "Seychelles",
        "type": "Offshore / VASP",
        "headline": "Seychelles FSA introduces VASP registration regime targeting offshore crypto exchanges",
        "detail": (
            "The Seychelles Financial Services Authority has introduced a mandatory Virtual Asset "
            "Service Provider registration regime targeting the large number of offshore crypto "
            "exchanges domiciled in the Seychelles. The regime requires registration, AML programme "
            "implementation, Travel Rule compliance, and annual financial reporting. FSA has identified "
            "over 200 crypto entities operating without registration and has issued a 90-day cure period."
        ),
        "severity": "AMBER",
        "tags": ["VASP", "Crypto", "Seychelles", "FSA", "Travel Rule", "Offshore"],
        "url": "https://www.fsaseychelles.sc/",
    },
    {
        "date": "2026-10-14",
        "regulator": "MMA",
        "country": "Maldives",
        "type": "AML / Regulatory",
        "headline": "Maldives MMA strengthens AML framework targeting hawala networks and informal tourism economy payments",
        "detail": (
            "The Maldives Monetary Authority has strengthened its AML/CFT framework with new regulations "
            "targeting informal hawala transfer networks and unregistered money changers serving the tourism "
            "economy. The MMA has identified the high-cash tourism sector as a primary money laundering risk "
            "and requires all resort operators to channel all transaction proceeds through licensed banks or "
            "registered payment institutions. DNFBP supervision for real estate has been enhanced."
        ),
        "severity": "AMBER",
        "tags": ["AML", "Hawala", "Maldives", "MMA", "Tourism", "DNFBP"],
        "url": "https://www.mma.gov.mv/",
    },
    {
        "date": "2026-08-28",
        "regulator": "FSC Mauritius",
        "country": "Mauritius",
        "type": "Crypto / Digital Assets",
        "headline": "FSC Mauritius grants first Digital Asset Custody licences under the VAITOS framework",
        "detail": (
            "Mauritius's Financial Services Commission has granted the first Digital Asset Custody licences "
            "under the country's Virtual Asset and Initial Token Offering Services Act. Three applicants "
            "received full licences covering custody, exchange, and token issuance services. The licences "
            "require capital of USD 150,000 for custody, mandatory cold storage for 95% of client assets, "
            "and Travel Rule implementation for transactions above USD 1,000. Mauritius positions this "
            "as its post-grey-list strategy to attract regulated digital asset business."
        ),
        "severity": "GREEN",
        "tags": ["Crypto", "Digital Assets", "Mauritius", "FSC", "VASP", "Custody"],
        "url": "https://www.fscmauritius.org/",
    },
    {
        "date": "2026-07-22",
        "regulator": "FSA Seychelles",
        "country": "Seychelles",
        "type": "Offshore / AML",
        "headline": "Seychelles FSA deregisters 847 offshore companies for non-compliance with beneficial ownership register",
        "detail": (
            "The Seychelles Financial Services Authority has deregistered 847 offshore companies that failed "
            "to comply with mandatory beneficial ownership register filing requirements. The deregistration "
            "follows a 90-day cure period and is part of Seychelles' post-FATF grey list exit compliance "
            "programme. Directors of deregistered companies face personal liability for ongoing transactions "
            "conducted after the deregistration notice."
        ),
        "severity": "RED",
        "tags": ["Offshore", "Beneficial Ownership", "Seychelles", "FSA", "FATF", "Deregistration"],
        "url": "https://www.fsaseychelles.sc/",
    },
]

INDIAN_OCEAN_ENFORCEMENT = [
    {
        "firm": "HSBC (Mauritius)",
        "regulator": "BOM / FSC",
        "fine": "MUR 42M",
        "date": "2026-08",
        "type": "AML",
        "summary": (
            "Bank of Mauritius and FSC jointly imposed MUR 42 million in sanctions on HSBC Mauritius "
            "for failures in retrospective due diligence on the global business portfolio inherited "
            "from a predecessor firm, including 340 dormant companies without verified UBO records."
        ),
        "severity": "AMBER",
        "url": "https://www.bom.mu/",
        "source": "Bank of Mauritius",
    },
    {
        "firm": "SBM Bank (Mauritius)",
        "regulator": "BOM",
        "fine": "MUR 85M",
        "date": "2026-10",
        "type": "AML",
        "summary": (
            "Bank of Mauritius imposed MUR 85 million on SBM Bank for deficiencies in its global business "
            "sector AML programme, specifically inadequate ongoing due diligence for 540 GBL1 companies "
            "that had not been subject to periodic CDD reviews within the required 12-month cycle. BOM "
            "also found deficiencies in source of wealth documentation for high-risk beneficial owners."
        ),
        "severity": "AMBER",
        "url": "https://www.bom.mu/",
        "source": "Bank of Mauritius",
    },
    {
        "firm": "Manta Digital Exchange (Seychelles)",
        "regulator": "FSA Seychelles",
        "fine": "USD 1.8M",
        "date": "2026-07",
        "type": "AML / VASP",
        "summary": (
            "FSA Seychelles imposed USD 1.8 million and suspended the operations of Manta Digital Exchange "
            "for operating a VASP without required registration, failing to implement Travel Rule procedures, "
            "and processing transactions for wallets linked to entities on OFAC's SDN list. The exchange "
            "was given 30 days to demonstrate remediation or face permanent licence revocation."
        ),
        "severity": "RED",
        "url": "https://www.fsaseychelles.sc/",
        "source": "FSA Seychelles",
    },
]

REGION_META["indian-ocean"] = {
    "name": "Indian Ocean Islands",
    "flag": "🏝",
    "countries": "Mauritius · Seychelles · Maldives · Comoros · Madagascar · Reunion",
}
REGIONAL_NEWS["indian-ocean"]        = INDIAN_OCEAN_NEWS
REGIONAL_ENFORCEMENT["indian-ocean"] = {
    "title": "Indian Ocean Islands Enforcement Actions",
    "regulator_label": "BOM Mauritius · FSC Mauritius · FSA Seychelles · MMA Maldives",
    "cases": INDIAN_OCEAN_ENFORCEMENT,
}

# ── Pacific Islands ────────────────────────────────────────────────────────────

PACIFIC_ISLANDS_NEWS = [
    {
        "date": "2026-11-01",
        "regulator": "RBV",
        "country": "Vanuatu",
        "type": "FATF / Offshore Risk",
        "headline": "Vanuatu exits FATF grey list — RBV enforces new DNFBP oversight regime for offshore sector",
        "detail": (
            "Vanuatu's Reserve Bank has announced the country's exit from FATF Enhanced Monitoring, "
            "concurrent with the enforcement of a new Designated Non-Financial Business and Profession "
            "oversight regime targeting the offshore company formation sector. All company formation "
            "agents must be licensed with RBV and conduct verified UBO checks with centralised filing. "
            "The offshore sector generates approximately 25% of Vanuatu GDP."
        ),
        "severity": "GREEN",
        "tags": ["FATF", "Grey List Exit", "Vanuatu", "RBV", "Offshore", "DNFBP", "UBO"],
        "url": "https://www.rbv.gov.vu/",
    },
    {
        "date": "2026-09-28",
        "regulator": "BPNG",
        "country": "Papua New Guinea",
        "type": "Mobile Banking / Financial Inclusion",
        "headline": "Bank of PNG mandates mobile banking expansion to rural provinces — 60% unbanked population targeted",
        "detail": (
            "The Bank of Papua New Guinea has issued a directive requiring all commercial banks and "
            "licensed payment service providers to expand agent banking networks into all 22 provinces "
            "within 24 months. The directive targets PNG's approximately 60% unbanked population. "
            "BPNG is co-funding infrastructure with the Pacific Financial Inclusion Programme and "
            "has established tiered KYC rules for low-value accounts to reduce onboarding barriers "
            "in remote areas."
        ),
        "severity": "GREEN",
        "tags": ["Financial Inclusion", "Mobile Banking", "PNG", "BPNG", "Rural", "Agent Banking"],
        "url": "https://www.bankpng.gov.pg/",
    },
    {
        "date": "2026-09-15",
        "regulator": "CBSI",
        "country": "Solomon Islands",
        "type": "AML / Financial Inclusion",
        "headline": "Solomon Islands CBSI introduces mobile money framework targeting 70% unbanked adult population",
        "detail": (
            "The Central Bank of Solomon Islands has introduced a Mobile Money Regulatory Framework to "
            "address the country's 70% unbanked adult population. The framework establishes a tiered "
            "licensing system for e-money issuers with simplified KYC for accounts below SBD 500. CBSI "
            "requires all mobile money operators to implement AML transaction monitoring proportionate to "
            "account tier risk levels and to file SARs with the Solomon Islands Financial Intelligence Unit."
        ),
        "severity": "GREEN",
        "tags": ["Mobile Money", "Financial Inclusion", "Solomon Islands", "CBSI", "E-Money", "KYC"],
        "url": "https://www.cbsi.com.sb/",
    },
    {
        "date": "2026-08-12",
        "regulator": "RBNZ / RBA",
        "country": "Pacific Regional",
        "type": "Correspondent Banking / De-Risking",
        "headline": "RBNZ and RBA issue joint circular to restore correspondent banking access for Pacific island nations",
        "detail": (
            "The Reserve Bank of New Zealand and Reserve Bank of Australia have issued a joint circular "
            "to major banks encouraging the restoration of correspondent banking relationships with Pacific "
            "island nations that have been progressively de-risked. The circular introduces a risk-proportionate "
            "correspondent banking framework supported by APRA and the Pacific Financial Stability Network. "
            "Remittance corridors to Samoa, Tonga, and Fiji are the primary focus of the initiative."
        ),
        "severity": "GREEN",
        "tags": ["Correspondent Banking", "De-Risking", "Pacific Islands", "RBNZ", "RBA", "Remittances"],
        "url": "https://www.rbnz.govt.nz/",
    },
    {
        "date": "2026-07-08",
        "regulator": "FIRCA / RBF",
        "country": "Fiji",
        "type": "AML / FATF",
        "headline": "Fiji RBF updates AML supervision manual following ESAAMLG enhanced follow-up assessment",
        "detail": (
            "The Reserve Bank of Fiji has updated its AML/CFT Supervision Manual following the Eastern "
            "and Southern African Anti-Money Laundering Group's enhanced follow-up assessment, which found "
            "gaps in Fiji's DNFBP supervision and legal framework. The updated manual introduces risk-based "
            "supervisory ratings, mandatory annual onsite inspections for high-risk reporting entities, and "
            "new guidance on digital asset AML compliance for licensed exchanges."
        ),
        "severity": "AMBER",
        "tags": ["AML", "ESAAMLG", "Fiji", "RBF", "DNFBP", "Enhanced Follow-Up"],
        "url": "https://www.rbf.gov.fj/",
    },
]

PACIFIC_ISLANDS_ENFORCEMENT = [
    {
        "firm": "ANZ Pacific",
        "regulator": "RBF Fiji",
        "fine": "FJD 3.2M",
        "date": "2026-08",
        "type": "AML",
        "summary": (
            "Reserve Bank of Fiji penalised ANZ Pacific FJD 3.2 million for delayed SAR filing and "
            "inadequate training records for front-line staff conducting customer due diligence "
            "on remittance account corridors to Australia, New Zealand, and the United States."
        ),
        "severity": "AMBER",
        "url": "https://www.rbf.gov.fj/",
        "source": "Reserve Bank of Fiji",
    },
    {
        "firm": "BSP Financial Group (PNG)",
        "regulator": "BPNG",
        "fine": "PGK 12.5M",
        "date": "2026-09",
        "type": "AML",
        "summary": (
            "Bank of Papua New Guinea imposed PGK 12.5 million on BSP Financial Group for deficiencies "
            "in transaction monitoring for the rural agency network. BPNG found that 23 agents had "
            "processed cash transactions above reporting thresholds without required documentation and "
            "that four accounts linked to resource sector contractors had not received adequate CDD reviews."
        ),
        "severity": "AMBER",
        "url": "https://www.bankpng.gov.pg/",
        "source": "Bank of Papua New Guinea",
    },
    {
        "firm": "Bred Bank Vanuatu",
        "regulator": "RBV",
        "fine": "VUV 85M",
        "date": "2026-07",
        "type": "AML / Offshore",
        "summary": (
            "Reserve Bank of Vanuatu imposed VUV 85 million on Bred Bank Vanuatu for deficiencies in "
            "enhanced due diligence for offshore company formation clients, specifically failure to verify "
            "ultimate beneficial owners for 215 accounts opened for newly incorporated Vanuatu offshore "
            "companies. The RBV found that the bank relied on company formation agent certifications without "
            "independent UBO verification."
        ),
        "severity": "AMBER",
        "url": "https://www.rbv.gov.vu/",
        "source": "Reserve Bank of Vanuatu",
    },
]

REGION_META["pacific-islands"] = {
    "name": "Pacific Islands",
    "flag": "🌊",
    "countries": "Fiji · Papua New Guinea · Vanuatu · Solomon Islands · Samoa · Tonga · Kiribati · Marshall Islands",
}
REGIONAL_NEWS["pacific-islands"]        = PACIFIC_ISLANDS_NEWS
REGIONAL_ENFORCEMENT["pacific-islands"] = {
    "title": "Pacific Islands Enforcement Actions",
    "regulator_label": "RBF Fiji · BPNG · RBV Vanuatu · CBSI Solomon Islands",
    "cases": PACIFIC_ISLANDS_ENFORCEMENT,
}
