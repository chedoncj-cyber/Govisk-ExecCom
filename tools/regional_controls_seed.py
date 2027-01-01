"""
regional_controls_seed.py — Curated regulatory CONTROLS and compliance BLUEPRINTS
for every region's regulatory bodies, seeded into the Data Caucus.

No API cost: this is authoritative, stable reference data. Each body entry is
turned into a Caucus item (region-tagged) so the Caucus can be searched per
region/body for controls and blueprints.

Shape per body:
  { "body", "full", "domain", "frameworks": [...], "blueprint": [...], "url" }
- frameworks: the control frameworks / rulebooks the body enforces
- blueprint:  the key control domains / obligations firms must implement

seed_into_caucus() loads everything via caucus_db.save_items(region=<slug>).
"""

# Region display names (match the 23 platform region slugs).
REGION_NAMES = {
    "uk": "UK & Ireland", "north-america": "North America", "latin-america": "Latin America",
    "europe": "Europe", "asia-pacific": "Asia-Pacific", "africa": "Africa",
    "middle-east": "Middle East & MENA", "south-asia": "South Asia",
    "southeast-asia": "Southeast Asia", "eastern-europe": "Eastern Europe & CIS",
    "nordic-baltic": "Nordic & Baltic", "caribbean": "Caribbean & Offshore",
    "oceania": "Oceania & Pacific", "central-america": "Central America",
    "north-africa": "North Africa", "west-africa": "West Africa", "east-africa": "East Africa",
    "southern-africa": "Southern Africa", "central-africa": "Central Africa",
    "central-asia": "Central Asia", "caucasus": "Caucasus",
    "indian-ocean": "Indian Ocean Islands", "pacific-islands": "Pacific Islands",
}


def _b(body, full, domain, frameworks, blueprint, url=""):
    return {"body": body, "full": full, "domain": domain,
            "frameworks": frameworks, "blueprint": blueprint, "url": url}


REGIONAL_CONTROLS = {
    # ── UK & Ireland ─────────────────────────────────────────────────────────
    "uk": [
        _b("FCA", "Financial Conduct Authority", "Conduct, consumer protection, market integrity",
           ["FCA Handbook", "CASS 6 & 7 (client assets)", "SYSC", "SM&CR", "Consumer Duty (PRIN 2A)", "PS21/3 Operational Resilience"],
           ["Client-asset segregation & reconciliation (CASS)", "Senior manager accountability & SoRs",
            "Consumer Duty outcomes monitoring", "Operational resilience & important business services",
            "Financial crime systems & controls (SYSC 6)"], "https://www.fca.org.uk/"),
        _b("PRA", "Prudential Regulation Authority (Bank of England)", "Prudential safety & soundness",
           ["PRA Rulebook", "CRR/CRD (UK)", "Basel 3.1", "SS1/23 Model Risk", "ICAAP/ILAAP"],
           ["Capital adequacy & buffers", "Liquidity (LCR/NSFR)", "Model risk governance (SS1/23)",
            "Recovery & resolution planning", "Stress testing"], "https://www.bankofengland.co.uk/prudential-regulation"),
        _b("Bank of England", "Bank of England", "Monetary & financial stability, FMI oversight",
           ["CBEST", "Financial Stability framework", "FMI supervision"],
           ["Cyber resilience testing (CBEST)", "Systemic risk monitoring", "Payment-system & FMI oversight"],
           "https://www.bankofengland.co.uk/"),
        _b("PSR", "Payment Systems Regulator", "Payment systems competition & APP fraud",
           ["APP fraud reimbursement rules", "Confirmation of Payee"],
           ["Mandatory APP scam reimbursement", "Confirmation of Payee controls", "Payment-system access"],
           "https://www.psr.org.uk/"),
    ],
    # ── North America ────────────────────────────────────────────────────────
    "north-america": [
        _b("SEC", "Securities and Exchange Commission", "Securities markets & investor protection (US)",
           ["Rule 15c3-3 (Customer Protection)", "Rule 15c3-1 (Net Capital)", "Reg SCI", "Rule 17a-11", "Reg S-P"],
           ["Customer asset segregation (15c3-3)", "Net capital computation", "Systems integrity (Reg SCI)",
            "Prompt regulatory notification (17a-11)", "Customer data safeguards (Reg S-P)"], "https://www.sec.gov/"),
        _b("FINRA", "Financial Industry Regulatory Authority", "Broker-dealer conduct (US SRO)",
           ["FINRA Rule 3110 (Supervision)", "Rule 4530 (Reporting)", "Rule 4511 (Books & Records)", "Rule 1210 (Registration)"],
           ["Written supervisory procedures", "Incident/event reporting (4530)", "Books & records retention",
            "Rep qualification & CE"], "https://www.finra.org/"),
        _b("Federal Reserve", "Federal Reserve System", "Bank holding company & systemic prudential",
           ["Reg YY (Enhanced Prudential Standards)", "SR 11-7 (Model Risk)", "CCAR/DFAST", "Basel III (US)"],
           ["Capital planning & stress testing (CCAR)", "Model risk management (SR 11-7)",
            "Liquidity risk (Reg YY)", "Recovery & resolution"], "https://www.federalreserve.gov/"),
        _b("OCC", "Office of the Comptroller of the Currency", "National bank supervision",
           ["OCC Heightened Standards (12 CFR 30)", "Third-party risk (OCC 2023-17)", "Bulletin 2013-29"],
           ["Risk governance framework", "Third-party/vendor risk management", "Operational risk controls"],
           "https://www.occ.gov/"),
        _b("FinCEN", "Financial Crimes Enforcement Network", "AML/BSA (US)",
           ["Bank Secrecy Act", "CDD Rule", "SAR/CTR filing", "Beneficial Ownership (CTA)"],
           ["KYC/CDD & beneficial ownership", "SAR/CTR reporting", "AML program (4 pillars + CDD)",
            "Sanctions interplay with OFAC"], "https://www.fincen.gov/"),
        _b("OFAC", "Office of Foreign Assets Control", "US sanctions",
           ["SDN List", "Sectoral sanctions", "OFAC Framework for Compliance Commitments"],
           ["Sanctions screening (SDN/50% rule)", "Risk-based sanctions program", "Blocking & reporting",
            "Voluntary self-disclosure"], "https://ofac.treasury.gov/"),
        _b("OSFI", "Office of the Superintendent of Financial Institutions", "Prudential (Canada)",
           ["OSFI Guideline B-10 (Third-Party)", "E-21 (Operational Resilience)", "B-13 (Technology & Cyber)", "CAR (Basel)"],
           ["Operational & cyber resilience (E-21/B-13)", "Third-party risk (B-10)", "Capital adequacy (CAR)"],
           "https://www.osfi-bsif.gc.ca/"),
        _b("FINTRAC", "Financial Transactions and Reports Analysis Centre", "AML (Canada)",
           ["PCMLTFA", "STR/LCTR reporting"],
           ["KYC & record keeping", "Suspicious/large-transaction reporting", "Compliance program & effectiveness review"],
           "https://www.fintrac-canafe.gc.ca/"),
    ],
    # ── Europe ───────────────────────────────────────────────────────────────
    "europe": [
        _b("EBA", "European Banking Authority", "Banking single rulebook",
           ["CRR/CRD", "EBA Guidelines on ICT & security risk", "Outsourcing Guidelines", "Basel III"],
           ["Capital & liquidity (CRR)", "ICT & security risk management", "Outsourcing governance", "Stress testing"],
           "https://www.eba.europa.eu/"),
        _b("ESMA", "European Securities and Markets Authority", "Securities markets",
           ["MiFID II / MiFIR", "MAR (Market Abuse)", "EMIR", "CSDR"],
           ["Best execution & transaction reporting", "Market abuse surveillance", "Derivatives clearing (EMIR)",
            "Settlement discipline (CSDR)"], "https://www.esma.europa.eu/"),
        _b("ECB", "European Central Bank (SSM)", "Prudential supervision (euro area)",
           ["SSM framework", "TRIM", "SREP", "Basel III"],
           ["Supervisory review (SREP)", "Internal model approval (TRIM)", "Capital & liquidity"],
           "https://www.bankingsupervision.europa.eu/"),
        _b("DORA", "Digital Operational Resilience Act (EU)", "ICT operational resilience",
           ["DORA (Reg. 2022/2554)", "RTS on ICT risk", "TLPT"],
           ["ICT risk-management framework", "ICT third-party register & oversight", "Incident reporting",
            "Threat-led penetration testing (TLPT)"], "https://www.eiopa.europa.eu/"),
        _b("AMLA", "Anti-Money Laundering Authority (EU)", "AML/CFT single rulebook",
           ["EU AML Package", "AMLR", "6AMLD"],
           ["Harmonised CDD", "Beneficial ownership", "Group-wide AML policies", "Direct supervision of high-risk entities"],
           "https://finance.ec.europa.eu/"),
    ],
    # ── Asia-Pacific ─────────────────────────────────────────────────────────
    "asia-pacific": [
        _b("MAS", "Monetary Authority of Singapore", "Integrated financial regulator",
           ["MAS Notices (e.g. 626 AML)", "TRM Guidelines", "Outsourcing Guidelines", "Business Continuity"],
           ["Technology risk management (TRM)", "AML/CFT (Notice 626)", "Outsourcing & cloud controls",
            "Operational resilience"], "https://www.mas.gov.sg/"),
        _b("HKMA", "Hong Kong Monetary Authority", "Banking (Hong Kong)",
           ["SPM modules", "C-RAF (cyber)", "OR-2 Operational Resilience", "AML/CFT Ordinance"],
           ["Cyber resilience (C-RAF 2.0)", "Operational resilience (OR-2)", "AML systems", "Outsourcing (SA-2)"],
           "https://www.hkma.gov.hk/"),
        _b("JFSA", "Financial Services Agency (Japan)", "Integrated (Japan)",
           ["FIEA", "FSA Supervisory Guidelines", "System risk management"],
           ["System risk & cyber controls", "Customer asset segregation", "Conduct & governance"],
           "https://www.fsa.go.jp/en/"),
        _b("ASIC", "Australian Securities and Investments Commission", "Markets & conduct (Australia)",
           ["Corporations Act", "RG 104/105", "CPS 230 (with APRA)", "Design & Distribution Obligations"],
           ["Licensing & conduct obligations", "Product governance (DDO)", "Operational resilience (CPS 230)"],
           "https://asic.gov.au/"),
        _b("APRA", "Australian Prudential Regulation Authority", "Prudential (Australia)",
           ["CPS 234 (Information Security)", "CPS 230 (Operational Risk)", "APS 110 (Capital)"],
           ["Information security (CPS 234)", "Operational risk & resilience (CPS 230)", "Capital adequacy"],
           "https://www.apra.gov.au/"),
    ],
    # ── Middle East & MENA ───────────────────────────────────────────────────
    "middle-east": [
        _b("CBUAE", "Central Bank of the UAE", "Banking & AML (UAE)",
           ["CBUAE Rulebook", "AML/CFT Guidelines", "Consumer Protection Regulation"],
           ["AML/CFT program", "Consumer protection standards", "Operational & cyber risk"], "https://www.centralbank.ae/"),
        _b("DFSA", "Dubai Financial Services Authority", "DIFC financial services",
           ["DFSA Rulebook (GEN, COB, PIB)", "AML Module"],
           ["Conduct of business", "Prudential (PIB)", "AML & sanctions"], "https://www.dfsa.ae/"),
        _b("SAMA", "Saudi Central Bank", "Banking & insurance (Saudi Arabia)",
           ["SAMA Cyber Security Framework", "AML Rules", "Business Continuity Framework"],
           ["Cyber security framework controls", "AML/CFT", "Operational resilience"], "https://www.sama.gov.sa/"),
        _b("QFCRA", "Qatar Financial Centre Regulatory Authority", "QFC financial services",
           ["QFCRA Rulebook", "AML/CFTR"],
           ["Prudential & conduct", "AML/CFT controls"], "https://www.qfcra.com/"),
    ],
    # ── South Asia ───────────────────────────────────────────────────────────
    "south-asia": [
        _b("RBI", "Reserve Bank of India", "Banking & payments (India)",
           ["RBI Master Directions", "Cyber Security Framework", "IT Governance & Outsourcing Directions"],
           ["Cyber security framework", "IT/outsourcing governance", "KYC/AML Master Direction"], "https://www.rbi.org.in/"),
        _b("SEBI", "Securities and Exchange Board of India", "Securities markets (India)",
           ["SEBI LODR", "Cyber Security & Cyber Resilience framework (CSCRF)", "PIT Regulations"],
           ["Market conduct & disclosure", "Cyber resilience (CSCRF)", "Insider-trading controls"], "https://www.sebi.gov.in/"),
        _b("SBP", "State Bank of Pakistan", "Banking (Pakistan)",
           ["SBP Prudential Regulations", "Enterprise Technology Governance & Risk Mgmt"],
           ["Prudential controls", "Technology governance & cyber", "AML/CFT"], "https://www.sbp.org.pk/"),
        _b("Bangladesh Bank", "Bangladesh Bank", "Banking (Bangladesh)",
           ["Guideline on ICT Security", "BFIU AML/CFT circulars"],
           ["ICT security controls", "AML/CFT reporting"], "https://www.bb.org.bd/"),
    ],
    # ── Southeast Asia ───────────────────────────────────────────────────────
    "southeast-asia": [
        _b("BNM", "Bank Negara Malaysia", "Banking (Malaysia)",
           ["RMiT (Risk Management in Technology)", "AML/CFT Policy", "Operational Risk"],
           ["Technology risk (RMiT)", "AML/CFT program", "Operational resilience"], "https://www.bnm.gov.my/"),
        _b("OJK", "Otoritas Jasa Keuangan", "Integrated (Indonesia)",
           ["POJK on IT risk", "POJK cyber resilience", "AML/CFT"],
           ["IT & cyber risk controls", "Consumer protection", "AML/CFT"], "https://www.ojk.go.id/"),
        _b("BSP", "Bangko Sentral ng Pilipinas", "Banking (Philippines)",
           ["MORB", "Information Security Management", "AML Act rules"],
           ["Information security management", "AML/CFT", "Operational risk"], "https://www.bsp.gov.ph/"),
        _b("BOT", "Bank of Thailand", "Banking (Thailand)",
           ["IT Risk Management Notification", "AML controls"],
           ["IT risk management", "Cyber resilience", "AML/CFT"], "https://www.bot.or.th/"),
    ],
    # ── Africa (pan) ─────────────────────────────────────────────────────────
    "africa": [
        _b("FSCA", "Financial Sector Conduct Authority", "Market conduct (South Africa)",
           ["FSR Act", "Conduct Standards", "Joint Standards on IT/Cyber (with PA)"],
           ["Market conduct & TCF", "IT & cyber risk (Joint Standards)", "Complaints & fair treatment"],
           "https://www.fsca.co.za/"),
        _b("CBN", "Central Bank of Nigeria", "Banking (Nigeria)",
           ["Risk-Based Cyber-Security Framework", "AML/CFT Regulations"],
           ["Cyber security framework controls", "AML/CFT", "Operational risk"], "https://www.cbn.gov.ng/"),
        _b("CBK", "Central Bank of Kenya", "Banking (Kenya)",
           ["Guidance Note on Cybersecurity", "Prudential Guidelines"],
           ["Cyber security controls", "Prudential controls", "AML/CFT"], "https://www.centralbank.go.ke/"),
        _b("GIABA", "Inter-Governmental Action Group against Money Laundering (West Africa)", "AML/CFT (FATF-style)",
           ["FATF Recommendations", "Mutual Evaluations"],
           ["AML/CFT national framework", "Risk-based supervision", "Beneficial ownership"], "https://www.giaba.org/"),
    ],
}

# Regions that reuse a broader body set (kept concise — lead regulators + AML body).
_GENERIC = {
    "latin-america": [
        _b("BCB", "Banco Central do Brasil", "Banking (Brazil)",
           ["Resolução CMN", "Cyber Resolution 4.893", "PIX rules"],
           ["Cyber security policy (Res. 4.893)", "Operational resilience", "AML/CFT"], "https://www.bcb.gov.br/"),
        _b("CNBV", "Comisión Nacional Bancaria y de Valores", "Banking & securities (Mexico)",
           ["CUB", "Operational & technology risk provisions"],
           ["Technology & operational risk", "AML (PLD) controls"], "https://www.gob.mx/cnbv"),
        _b("GAFILAT", "Financial Action Task Force of Latin America", "AML/CFT (FATF-style)",
           ["FATF Recommendations"], ["Risk-based AML supervision", "Beneficial ownership"], "https://www.gafilat.org/"),
    ],
    "eastern-europe": [
        _b("KNF", "Polish Financial Supervision Authority", "Integrated (Poland)",
           ["KNF Recommendation D (IT)", "DORA (EU)"], ["IT & cyber risk (Rec. D)", "Operational resilience (DORA)", "AML"],
           "https://www.knf.gov.pl/"),
        _b("CNB", "Czech National Bank", "Integrated (Czechia)", ["CNB decrees", "DORA (EU)"],
           ["ICT risk (DORA)", "Prudential & conduct", "AML"], "https://www.cnb.cz/"),
        _b("MONEYVAL", "Council of Europe AML body", "AML/CFT (FATF-style)", ["FATF Recommendations"],
           ["AML/CFT framework", "Mutual evaluation remediation"], "https://www.coe.int/en/web/moneyval"),
    ],
    "nordic-baltic": [
        _b("Finansinspektionen", "Swedish FSA", "Integrated (Sweden)", ["FFFS regulations", "DORA (EU)"],
           ["ICT & operational resilience (DORA)", "Conduct & prudential", "AML"], "https://www.fi.se/"),
        _b("Finanstilsynet", "Norwegian/Danish FSA", "Integrated (Norway/Denmark)", ["ICT regulations", "DORA (EU)"],
           ["ICT risk management", "AML/CFT", "Prudential"], "https://www.finanstilsynet.no/"),
        _b("Fin-FSA", "Finnish FSA", "Integrated (Finland)", ["Standards", "DORA (EU)"],
           ["Operational resilience (DORA)", "Conduct & prudential"], "https://www.finanssivalvonta.fi/"),
    ],
    "caribbean": [
        _b("CIMA", "Cayman Islands Monetary Authority", "Offshore financial services",
           ["CIMA Rulebook", "Cybersecurity Rule & SoG", "AML Regulations"],
           ["Cybersecurity controls", "AML/CFT (risk-based)", "Outsourcing"], "https://www.cima.ky/"),
        _b("BMA", "Bermuda Monetary Authority", "Insurance & banking (Bermuda)",
           ["Insurance Code of Conduct", "Operational Cyber Risk Management Code"],
           ["Cyber risk management code", "Operational resilience", "AML/ATF"], "https://www.bma.bm/"),
        _b("CFATF", "Caribbean Financial Action Task Force", "AML/CFT (FATF-style)", ["FATF Recommendations"],
           ["AML/CFT national framework", "Mutual evaluations"], "https://www.cfatf-gafic.org/"),
    ],
    "oceania": [
        _b("RBNZ", "Reserve Bank of New Zealand", "Prudential (New Zealand)",
           ["BS11 Outsourcing", "Cyber Resilience Guidance", "BPR"],
           ["Outsourcing (BS11)", "Cyber resilience", "Capital adequacy"], "https://www.rbnz.govt.nz/"),
        _b("FMA", "Financial Markets Authority (NZ)", "Conduct (New Zealand)",
           ["FMC Act", "CoFI conduct licensing"], ["Fair-conduct programmes (CoFI)", "Market conduct"], "https://www.fma.govt.nz/"),
        _b("AUSTRAC", "Australian Transaction Reports and Analysis Centre", "AML (Australia)",
           ["AML/CTF Act", "Rules Instrument"], ["AML/CTF program (Part A/B)", "TTR/SMR reporting", "KYC"],
           "https://www.austrac.gov.au/"),
    ],
}

REGIONAL_CONTROLS.update(_GENERIC)

# Regions without a dedicated set inherit a minimal "lead regulators + FATF body"
# blueprint so every region still returns controls data.
_FALLBACK_BODIES = {
    "central-america": ["SUGEF (Costa Rica)", "CNBV (Mexico)", "SIB (Guatemala)", "GAFILAT"],
    "north-africa": ["CBE (Egypt)", "Bank Al-Maghrib (Morocco)", "BCT (Tunisia)", "MENAFATF"],
    "west-africa": ["CBN (Nigeria)", "BCEAO (WAEMU)", "BoG (Ghana)", "GIABA"],
    "east-africa": ["CBK (Kenya)", "BoU (Uganda)", "NBE (Ethiopia)", "ESAAMLG"],
    "southern-africa": ["SARB/PA (South Africa)", "RBZ (Zimbabwe)", "BoN (Namibia)", "ESAAMLG"],
    "central-africa": ["BEAC/COBAC (CEMAC)", "BCC (DRC)", "GABAC"],
    "central-asia": ["NBK (Kazakhstan)", "CBU (Uzbekistan)", "NBKR (Kyrgyzstan)", "EAG"],
    "caucasus": ["NBG (Georgia)", "CBA (Armenia)", "CBAR (Azerbaijan)", "MONEYVAL"],
    "indian-ocean": ["BoM/FSC (Mauritius)", "CBS/FSA (Seychelles)", "MMA (Maldives)", "ESAAMLG"],
    "pacific-islands": ["RBF (Fiji)", "BPNG (PNG)", "RBV/VFSC (Vanuatu)", "APG"],
}
for _slug, _bodies in _FALLBACK_BODIES.items():
    REGIONAL_CONTROLS[_slug] = [
        _b(b.split(" (")[0], b, "Prudential / conduct / AML supervision",
           ["Central-bank prudential rules", "Cyber/ICT risk guidance", "FATF-aligned AML/CFT"],
           ["Prudential controls", "Cyber & operational risk", "AML/CFT program", "Beneficial ownership"], "")
        for b in _bodies
    ]


def build_caucus_items() -> list[dict]:
    """Flatten the curated controls/blueprints into Caucus items (region-tagged)."""
    items: list[dict] = []
    for slug, bodies in REGIONAL_CONTROLS.items():
        region_name = REGION_NAMES.get(slug, slug)
        for e in bodies:
            frameworks = " · ".join(e["frameworks"])
            blueprint  = "; ".join(e["blueprint"])
            detail = (f"{e['full']} — {e['domain']}. "
                      f"Control frameworks: {frameworks}. "
                      f"Compliance blueprint: {blueprint}.")
            items.append({
                "headline": f"{e['body']} ({region_name}) — regulatory controls & compliance blueprint",
                "detail": detail,
                "summary": detail,
                "url": e.get("url", ""),
                "region": slug,
                "source": e["body"],
                "regulator": e["body"],
                "date": "",
                "tags": ["controls", "blueprint", "regulatory", slug, e["body"]],
            })
    return items


def seed_into_caucus() -> int:
    """Load all curated controls/blueprints into the Data Caucus. Returns rows added.
    Idempotent: the Caucus dedupes on content hash."""
    import sys, os
    sys.path.insert(0, os.path.dirname(__file__))
    import caucus_db
    items = build_caucus_items()
    # Group by region so each item is tagged with its region.
    added = 0
    by_region: dict[str, list] = {}
    for it in items:
        by_region.setdefault(it["region"], []).append(it)
    for region, region_items in by_region.items():
        added += caucus_db.save_items(region_items, "controls", region)
    return added


if __name__ == "__main__":
    n = seed_into_caucus()
    print(f"Seeded {len(build_caucus_items())} controls/blueprint items "
          f"across {len(REGIONAL_CONTROLS)} regions; {n} new rows added to the Caucus.")
