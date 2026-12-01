"""
Shared utilities for all CASS Intelligence Report generators.
Import this in every report tool to avoid boilerplate repetition.
"""

import json
import sys
from datetime import date
from pathlib import Path
from docx import Document
from docx.shared import RGBColor, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE_DIR = Path(__file__).parent.parent
_DATA_DIR = Path("/data")
TMP_DIR = (_DATA_DIR / ".tmp") if _DATA_DIR.exists() else (BASE_DIR / ".tmp")
LOG_DIR  = (_DATA_DIR / "logs")  if _DATA_DIR.exists() else (BASE_DIR / ".tmp")
TMP_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)
sys.path.insert(0, str(Path(__file__).parent))

# ── Shared observability / PII / GDPR ─────────────────────────────────────────
# Use the project-local shared/ directory so the path resolves on any host.
_SHARED = Path(__file__).parent.parent / "shared"
if not (_SHARED / "observability.py").exists():
    # Fallback: WAT-framework shared one level above the project root
    _SHARED = Path(__file__).parent.parent.parent / "shared"
sys.path.insert(0, str(_SHARED))
from observability import get_logger, metrics, trace_op, set_request_id
from pii_guard import redact, redact_dict, PIIAuditLog, audit_pii_access
from gdpr import retention, consent, erasure

_log = get_logger("cass.report_base", log_file=LOG_DIR / "cass.log")
_pii_audit = PIIAuditLog(log_path=LOG_DIR / "pii_audit.jsonl")

WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEADER_HEX = "1F4E79"
RAG_BG = {"GREEN": "00B050", "AMBER": "FFC000", "RED": "FF0000", "BLUE": "2E75B6"}
PRIORITY_MAP = {"RED": "IMMEDIATE", "AMBER": "HIGH"}


def set_cell_bg(cell, hex_color: str):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def header_cell(cell, text: str):
    cell.text = text
    if cell.paragraphs[0].runs:
        cell.paragraphs[0].runs[0].font.bold = True
        cell.paragraphs[0].runs[0].font.color.rgb = WHITE
    set_cell_bg(cell, HEADER_HEX)


def rag_cell(cell, status: str):
    cell.text = status
    if cell.paragraphs[0].runs:
        cell.paragraphs[0].runs[0].font.bold = True
        cell.paragraphs[0].runs[0].font.color.rgb = WHITE
    set_cell_bg(cell, RAG_BG.get(status, "888888"))


def rag_counts(findings: list) -> dict:
    counts = {"RED": 0, "AMBER": 0, "GREEN": 0}
    for f in findings:
        counts[f["status"]] = counts.get(f["status"], 0) + 1
    return counts


def _coerce(v):
    """Convert string form values to proper Python types."""
    if isinstance(v, str):
        lv = v.strip().lower()
        if lv == "true":  return True
        if lv == "false": return False
        if lv == "":      return v
        try:    return int(v)
        except ValueError: pass
        try:    return float(v)
        except ValueError: pass
    if isinstance(v, dict):  return {k2: _coerce(v2) for k2, v2 in v.items()}
    if isinstance(v, list):  return [_coerce(i) for i in v]
    return v


def load_client_data(report_prefix: str, client_name: str) -> dict:
    path = TMP_DIR / f"{report_prefix}_{client_name}_input.json"
    if not path.exists():
        raise FileNotFoundError(
            f"Input file not found: {path}\n"
            "Create it with client data before running this tool."
        )
    with open(path) as f:
        raw = json.load(f)
    return {k: _coerce(v) for k, v in raw.items()}


def run_perplexity_scan(report_type: str, region: str = None, country: str = None) -> dict:
    """
    Run intelligence scan: Govisk RAG corpus first, then live Perplexity web search.
    RAG provides proprietary regulatory depth; Perplexity provides recency.
    """
    results: dict = {}

    # ── 1. Govisk proprietary corpus (RAG) ────────────────────────────────────
    try:
        from govisk_rag import govisk_rag_query, build_rag_prompt_prefix, REGION_TO_JURISDICTION
        jurisdiction = REGION_TO_JURISDICTION.get((region or "").lower())
        question = f"Key regulatory requirements for {report_type.replace('_', ' ')} in {country or region or 'UK'}"
        rag = govisk_rag_query(question, jurisdiction=jurisdiction, region=region, report_type=report_type)
        if not rag.fallback and rag.context:
            prefix = build_rag_prompt_prefix(rag, report_type)
            results["__govisk_corpus__"] = {
                "topic": "Govisk Proprietary Corpus",
                "summary": prefix,
                "citations": rag.sources,
                "rule_refs": rag.rule_refs,
                "score": rag.score,
                "chunk_count": rag.chunk_count,
                "provider": "Govisk RAG",
                "scanned_date": date.today().isoformat(),
            }
            print(f"  [RAG] {rag.chunk_count} corpus chunks retrieved (score={rag.score:.2f})")
    except Exception as e:
        print(f"  [RAG] Corpus unavailable — {e}")

    # ── 2. Perplexity live web scan ────────────────────────────────────────────
    try:
        from perplexity_scan import build_regulatory_context
        region_label = f" [{country or region}]" if (country or region) else ""
        print(f"Running Routing Intelligence Scan{region_label}...")
        live_results = build_regulatory_context(report_type, region=region, country=country)
        results.update(live_results)
    except EnvironmentError as e:
        print(f"Routing Intelligence Scan unavailable — {e}")
    except Exception as e:
        print(f"Routing Intelligence Scan encountered an error, continuing — {e}")

    return results


@trace_op("start_document")
def start_document(title: str, data: dict, client_name: str) -> Document:
    # Record PII access for audit trail
    from pii_guard import PII_FIELDS, subject_hash as _shash
    _pii_fields_present = [k for k in (data or {}) if k.lower() in PII_FIELDS]
    _identifier = str(
        data.get("firm_name") or data.get("name") or
        data.get("client_name") or data.get("email") or "unknown"
    )
    try:
        from observability import get_request_id as _get_rid
        _rid = _get_rid()
    except Exception:
        _rid = "-"
    _pii_audit.record(
        event="pii_access",
        subject_hash=_shash(_identifier),
        accessor="cass.report_base.start_document",
        fields=_pii_fields_present,
        purpose="report_generation",
        request_id=_rid,
    )
    doc = Document()
    h = doc.add_heading(title, level=0)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph(
        f"Prepared for: {data.get('firm_name', client_name)}\n"
        f"{reg_id_label(data)}: {data.get('frn', 'N/A')}\n"
        f"Report Date: {date.today().strftime('%d %B %Y')}\n"
        f"Prepared by: CASS Intelligence Reports"
    )
    p = doc.add_paragraph(
        "CONFIDENTIAL — This report is for the exclusive use of the named firm. "
        "It does not constitute legal or regulatory advice."
    )
    p.runs[0].font.italic = True

    # CC-9: Document watermark — embed requester identity and generation timestamp
    _req_by = (data or {}).get("_requested_by", "")
    _gen_at = (data or {}).get("_generated_at", "")
    if _req_by or _gen_at:
        wm_parts = []
        if _req_by:
            wm_parts.append(f"Requested by: {_req_by}")
        if _gen_at:
            wm_parts.append(f"Generated: {_gen_at}")
        wm = doc.add_paragraph("  |  ".join(wm_parts))
        wm.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for run in wm.runs:
            run.font.italic = True
            run.font.size = Pt(7)
            run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)

    return doc


def add_firm_profile(doc: Document, data: dict, client_name: str, extra_rows: list = None):
    doc.add_heading("1. Firm Profile", level=1)
    rows = [
        ("Firm Name", data.get("firm_name", client_name)),
        (reg_id_label(data), data.get("frn", "N/A")),
        ("Assessment Date", date.today().strftime("%d %B %Y")),
        ("Assessment Period", data.get("assessment_period", "Last 12 months")),
    ]
    if extra_rows:
        rows += extra_rows
    tbl = doc.add_table(rows=len(rows), cols=2)
    tbl.style = "Table Grid"
    for i, (label, value) in enumerate(rows):
        tbl.rows[i].cells[0].text = label
        tbl.rows[i].cells[1].text = str(value)
        if tbl.rows[i].cells[0].paragraphs[0].runs:
            tbl.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True


def add_findings_table(doc: Document, findings: list, heading: str, section_num: int):
    doc.add_heading(f"{section_num}. {heading}", level=1)
    tbl = doc.add_table(rows=1 + len(findings), cols=4)
    tbl.style = "Table Grid"
    for j, h in enumerate(["Rule / Ref", "Control Area", "Status", "Commentary"]):
        header_cell(tbl.rows[0].cells[j], h)
    for i, f in enumerate(findings):
        row = tbl.rows[i + 1]
        row.cells[0].text = f.get("rule", "")
        row.cells[1].text = f.get("description", "")
        rag_cell(row.cells[2], f["status"])
        row.cells[3].text = f.get("commentary", "")


def add_summary_table(doc: Document, findings: list, section_num: int):
    doc.add_heading(f"{section_num}. Findings Summary", level=1)
    counts = rag_counts(findings)
    doc.add_paragraph(
        f"Total checks: {len(findings)}   |   "
        f"{counts['GREEN']} PASS   |   "
        f"{counts['AMBER']} REQUIRES ATTENTION   |   "
        f"{counts['RED']} FAIL"
    )
    tbl = doc.add_table(rows=1 + len(findings), cols=4)
    tbl.style = "Table Grid"
    for j, h in enumerate(["Area", "Rule", "Status", "Description"]):
        header_cell(tbl.rows[0].cells[j], h)
    for i, f in enumerate(findings):
        row = tbl.rows[i + 1]
        row.cells[0].text = f.get("area", "")
        row.cells[1].text = f.get("rule", "")
        rag_cell(row.cells[2], f["status"])
        row.cells[3].text = f.get("description", "")


def add_remediation_table(doc: Document, findings: list, section_num: int):
    doc.add_heading(f"{section_num}. Remediation Action Plan", level=1)
    failed = [f for f in findings if f["status"] in ("RED", "AMBER")]
    if not failed:
        doc.add_paragraph("No remediation actions required. All controls assessed as PASS.")
        return
    tbl = doc.add_table(rows=1 + len(failed), cols=4)
    tbl.style = "Table Grid"
    for j, h in enumerate(["Priority", "Rule", "Finding", "Recommended Action"]):
        header_cell(tbl.rows[0].cells[j], h)
    for i, f in enumerate(failed):
        row = tbl.rows[i + 1]
        priority = PRIORITY_MAP.get(f["status"], "MEDIUM")
        row.cells[0].text = priority
        row.cells[1].text = f.get("rule", "")
        row.cells[2].text = f.get("description", "")
        row.cells[3].text = f.get("commentary", "")
        set_cell_bg(row.cells[0], RAG_BG.get(f["status"], "888888"))
        if row.cells[0].paragraphs[0].runs:
            row.cells[0].paragraphs[0].runs[0].font.color.rgb = WHITE
            row.cells[0].paragraphs[0].runs[0].font.bold = True


def add_enforcement_section(doc: Document, report_type: str, section_num: int):
    """Add a section showing relevant FCA enforcement cases for this report type."""
    try:
        from fca_reference import ENFORCEMENT_CASES
        cases = ENFORCEMENT_CASES.get(report_type, [])
    except ImportError:
        return
    if not cases:
        return
    doc.add_heading(f"{section_num}. FCA Enforcement Context", level=1)
    doc.add_paragraph(
        "The following enforcement actions are directly relevant to the subject matter of this report. "
        "They illustrate the FCA's enforcement priorities and the financial consequences of non-compliance."
    ).runs[0].font.italic = True
    tbl = doc.add_table(rows=1 + len(cases), cols=4)
    tbl.style = "Table Grid"
    for j, h in enumerate(["Firm", "Penalty", "Rules Breached", "Summary"]):
        header_cell(tbl.rows[0].cells[j], h)
    for i, c in enumerate(cases):
        row = tbl.rows[i + 1]
        row.cells[0].text = c.get("firm", "")
        row.cells[1].text = c.get("fine", "N/A")
        row.cells[2].text = ", ".join(c.get("rules", []))
        row.cells[3].text = c.get("summary", "")
        if row.cells[1].paragraphs[0].runs:
            row.cells[1].paragraphs[0].runs[0].font.bold = True


def add_regulatory_updates_section(doc: Document, report_type: str, section_num: int):
    """Add a section summarising key regulatory changes relevant to this report type."""
    try:
        from fca_reference import REGULATORY_UPDATES
        updates = REGULATORY_UPDATES.get(report_type, {})
    except ImportError:
        return
    if not updates:
        return
    doc.add_heading(f"{section_num}. Key Regulatory Updates", level=1)
    doc.add_paragraph(
        f"The following regulatory changes are in force and directly affect the scope of this report. "
        f"Sourced from the FCA Handbook and FCA publications as of October 2026."
    ).runs[0].font.italic = True
    for key, text in updates.items():
        title = key.replace("_", " ").title()
        doc.add_heading(title, level=2)
        doc.add_paragraph(text)


_INTEL_ERROR_MARKERS = (
    "No AI provider configured",
    "All configured AI providers failed",
    "Intelligence scan unavailable",
    "no AI provider",
    "Add at least one API key",
)


def _is_intel_error(summary: str) -> bool:
    return any(m in (summary or "") for m in _INTEL_ERROR_MARKERS)


def add_intel_section(doc: Document, intel: dict, section_num: int):
    if not intel:
        return
    # Filter out __govisk_corpus__ key and error entries before deciding whether to render
    display_items = {
        k: v for k, v in intel.items()
        if k != "__govisk_corpus__" and not _is_intel_error(v.get("summary", ""))
    }
    if not display_items:
        return
    doc.add_heading(f"{section_num}. Live Regulatory Intelligence", level=1)
    doc.add_paragraph(
        f"Retrieved {date.today().strftime('%d %B %Y')} via Govisk ExecCom Routing Intelligence Scan. "
        "Verify material findings at fca.org.uk before relying on them."
    ).runs[0].font.italic = True
    for topic, result in display_items.items():
        doc.add_heading(topic, level=2)
        summary = result.get("summary") or "No data available."
        doc.add_paragraph(summary)
        for c in result.get("citations", []):
            doc.add_paragraph(c, style="List Bullet")


_GLOBAL_FRAMEWORK = [
    (
        "UK",
        "CASS 6 & 7",
        "FCA CASS Handbook — CASS 6 (custody), CASS 7 (client money), CASS 10 (resolution pack). Baseline for all UK-authorised firms.",
    ),
    (
        "N. America",
        "SEC Rule 15c3-3 / CFTC Rule 1.20",
        "SEC Rule 15c3-3 (securities), CFTC Rule 1.20 (commodities), SIPC. Canada: CIRO (2023 merger of IIROC + MFDA), Form 1 trust account rules.",
    ),
    (
        "Latin America",
        "Country-specific acts",
        "Brazil Law 12,865; Argentina BCRA A 6859; Mexico Fintech Law (2018); Chile Law 21,521; Colombia SFC client asset rules.",
    ),
    (
        "Asia Pacific",
        "Various statutory",
        "HK Cap.571I (client money) / 571H (securities); Singapore SFA s.104 + MAS SFLCBR; Australia Corporations Act Div.2 Pt.7.8; Japan FIEA Art.43-2.",
    ),
    (
        "Europe",
        "MiFID II Art.16",
        "MiFID II Art.16 + Delegated Reg.2017/593 (safeguarding); PSD2/PSD3 (payment safeguarding); EMD2. Note: EU uses civil-law statutory segregation — no trust mechanism as in UK CASS.",
    ),
    (
        "Africa",
        "FAIS Act / VAITOS Act",
        "South Africa: FAIS Act (trust property), Financial Markets Act, COFI Bill (pending). Mauritius: VAITOS Act (digital assets). WAEMU/BCEAO; CEMAC/BEAC; COMESA.",
    ),
]


def add_global_framework_table(doc: Document):
    """Append the 6-region client assets framework overview table to the document."""
    doc.add_heading("Global Client Assets Regulatory Framework Overview", level=2)
    doc.add_paragraph(
        "The following table summarises client assets equivalent frameworks across six global regions. "
        "Where a client operates across multiple jurisdictions, the most stringent applicable framework applies."
    ).runs[0].font.italic = True
    tbl = doc.add_table(rows=1 + len(_GLOBAL_FRAMEWORK), cols=3)
    tbl.style = "Table Grid"
    for j, h in enumerate(["Region", "Client Assets Equivalent", "Key Legislation / Framework"]):
        header_cell(tbl.rows[0].cells[j], h)
    for i, (region, equiv, leg) in enumerate(_GLOBAL_FRAMEWORK):
        row = tbl.rows[i + 1]
        row.cells[0].text = region
        row.cells[1].text = equiv
        row.cells[2].text = leg
        if row.cells[0].paragraphs[0].runs:
            row.cells[0].paragraphs[0].runs[0].font.bold = True


_REGIONAL_BODY_REFS: dict[str, dict] = {
    "uk": {
        "label": "United Kingdom",
        "bodies": [
            ("FCA", "Financial Conduct Authority", "https://www.handbook.fca.org.uk"),
            ("PRA", "Prudential Regulation Authority", "https://www.bankofengland.co.uk/prudential-regulation"),
            ("Bank of England", "Financial Policy Committee / Systemic Risk", "https://www.bankofengland.co.uk"),
            ("FRC", "Financial Reporting Council — governance & audit standards", "https://www.frc.org.uk"),
            ("ICO", "Information Commissioner's Office — UK GDPR / data protection", "https://ico.org.uk"),
        ],
        "standards": [
            ("CASS 6 & 7", "FCA Client Assets Sourcebook — custody & client money"),
            ("CASS 10", "FCA Resolution Pack — CASS readiness for insolvency"),
            ("SM&CR", "Senior Managers & Certification Regime — individual accountability"),
            ("PS21/3", "FCA Operational Resilience Policy Statement — impact tolerance"),
            ("SYSC 10A", "FCA Product Governance & Conflicts of Interest"),
            ("MAR", "FCA Market Conduct Sourcebook — market abuse & manipulation"),
            ("CBEST", "Bank of England Cyber Resilience Testing Framework"),
            ("DRCF", "Digital Regulation Cooperation Forum — cross-regulator AI/digital"),
            ("UK GDPR / DPA 2018", "Data protection, lawful basis, 72hr breach notification"),
            ("MLR 2017", "Money Laundering Regulations — AML/CTF obligations"),
        ],
    },
    "europe": {
        "label": "European Union",
        "bodies": [
            ("EBA", "European Banking Authority — CRR/CRD, AML/CTF, resolution", "https://www.eba.europa.eu"),
            ("ESMA", "European Securities & Markets Authority — MiFID II, EMIR, MAR", "https://www.esma.europa.eu"),
            ("EIOPA", "European Insurance & Occupational Pensions Authority", "https://www.eiopa.europa.eu"),
            ("ECB / SSM", "European Central Bank — Supervisory Mechanism for significant institutions", "https://www.bankingsupervision.europa.eu"),
            ("ENISA", "EU Agency for Cybersecurity — NIS2 & DORA guidance", "https://www.enisa.europa.eu"),
        ],
        "standards": [
            ("DORA (Reg. 2022/2554)", "Digital Operational Resilience Act — ICT risk, incident reporting, testing"),
            ("MiFID II / MiFIR", "Markets in Financial Instruments Directive — client assets, best execution"),
            ("EMIR", "European Market Infrastructure Regulation — derivatives, reporting"),
            ("CRR3 / CRD VI", "Capital Requirements Regulation & Directive — Basel III implementation"),
            ("AML6D / AMLA", "6th Anti-Money Laundering Directive & EU AML Authority"),
            ("NIS2 Directive", "Network & Information Systems security — critical infrastructure"),
            ("GDPR (EU 2016/679)", "General Data Protection Regulation — 72hr breach notification"),
            ("MAR (EU 596/2014)", "Market Abuse Regulation — insider dealing, market manipulation"),
            ("CSRD", "Corporate Sustainability Reporting Directive — ESG/climate risk"),
            ("EU AI Act", "Risk-based AI governance — financial services AI obligations"),
        ],
    },
    "north-america": {
        "label": "North America",
        "bodies": [
            ("SEC", "Securities & Exchange Commission — public companies, broker-dealers", "https://www.sec.gov"),
            ("FINRA", "Financial Industry Regulatory Authority — broker-dealer SRO", "https://www.finra.org"),
            ("OCC", "Office of the Comptroller of the Currency — national bank supervision", "https://www.occ.treas.gov"),
            ("CFTC", "Commodity Futures Trading Commission — derivatives, swaps", "https://www.cftc.gov"),
            ("OSFI (Canada)", "Office of the Superintendent of Financial Institutions", "https://www.osfi-bsif.gc.ca"),
            ("FINTRAC (Canada)", "Financial Transactions & Reports Analysis Centre — AML/ATF", "https://www.fintrac-canafe.gc.ca"),
            ("FinCEN", "Financial Crimes Enforcement Network — BSA/AML compliance", "https://www.fincen.gov"),
            ("CFPB", "Consumer Financial Protection Bureau — consumer protection rules", "https://www.consumerfinance.gov"),
        ],
        "standards": [
            ("Reg SHO / Reg SCI", "SEC — short sale obligations & market system integrity"),
            ("Customer Protection Rule 15c3-3", "SEC — customer fund & securities segregation"),
            ("FINRA Rule 4370", "Business Continuity Planning requirements"),
            ("Dodd-Frank Act", "Systemic risk, derivatives regulation, Volcker Rule"),
            ("Bank Secrecy Act (BSA)", "AML recordkeeping, CTR/SAR reporting to FinCEN"),
            ("Sarbanes-Oxley (SOX)", "Internal controls, financial reporting, whistleblower protections"),
            ("GLBA", "Gramm-Leach-Bliley — financial data privacy & safeguards"),
            ("FFIEC CAT", "Cybersecurity Assessment Tool — inherent risk & maturity"),
            ("NIST CSF 2.0", "Cybersecurity Framework — identify, protect, detect, respond, recover"),
            ("OSFI B-10 / B-13 (Canada)", "Third-party risk management & technology/cyber risk"),
        ],
    },
    "asia-pacific": {
        "label": "Asia-Pacific",
        "bodies": [
            ("MAS (Singapore)", "Monetary Authority of Singapore — Notice MAS-TRM, PS-N02", "https://www.mas.gov.sg"),
            ("ASIC (Australia)", "Australian Securities & Investments Commission — AFSL, RG 97", "https://www.asic.gov.au"),
            ("APRA (Australia)", "Australian Prudential Regulation Authority — CPS 234, 230", "https://www.apra.gov.au"),
            ("SFC (Hong Kong)", "Securities & Futures Commission — SFO, AML/CTF guidelines", "https://www.sfc.hk"),
            ("HKMA (Hong Kong)", "Hong Kong Monetary Authority — SPM TM-E-1, BCBS compliance", "https://www.hkma.gov.hk"),
            ("FSA (Japan)", "Financial Services Agency — FIEA, PSA cyber guidelines", "https://www.fsa.go.jp"),
            ("RBI (India)", "Reserve Bank of India — IT Framework, Cybersecurity Framework", "https://www.rbi.org.in"),
            ("SEBI (India)", "Securities & Exchange Board of India — CRA, Custody Regulations", "https://www.sebi.gov.in"),
        ],
        "standards": [
            ("MAS TRM 2021", "Technology Risk Management — availability, incident response, vendor risk"),
            ("MAS Notice PSN02", "Prevention of Money Laundering & Countering Financing of Terrorism"),
            ("APRA CPS 234", "Information Security — governance, testing, notification"),
            ("APRA CPS 230", "Operational Risk Management — business continuity, service provider"),
            ("ASIC RG 97 / RG 100", "Custody obligations for Australian financial services licensees"),
            ("SFC Circular — Cybersecurity", "Controls for internet trading, WAF, penetration testing"),
            ("HKMA BCBS 239", "Principles for effective risk data aggregation and risk reporting"),
            ("FSA Cyber Hygiene", "Japan FSA — cybersecurity best practices for financial institutions"),
            ("PDPA (Singapore) / Privacy Act (Australia)", "Personal data protection — breach notification obligations"),
            ("FATF Recommendations", "AML/CTF — 40 Recommendations, risk-based approach"),
        ],
    },
    "latin-america": {
        "label": "Latin America",
        "bodies": [
            ("BCB (Brazil)", "Banco Central do Brasil — PIX, Resolution 4.658, CMN Res. 4.893", "https://www.bcb.gov.br"),
            ("CVM (Brazil)", "Comissão de Valores Mobiliários — securities regulation", "https://www.gov.br/cvm"),
            ("CNBV (Mexico)", "Comisión Nacional Bancaria y de Valores — banking & securities", "https://www.cnbv.gob.mx"),
            ("CMF (Chile)", "Comisión para el Mercado Financiero — Ley 21.000, Circular 3.620", "https://www.cmfchile.cl"),
            ("SFC (Colombia)", "Superintendencia Financiera de Colombia — Circular Básica Jurídica", "https://www.superfinanciera.gov.co"),
            ("SBS (Peru)", "Superintendencia de Banca, Seguros y AFP", "https://www.sbs.gob.pe"),
            ("BCRA (Argentina)", "Banco Central de la República Argentina — Com. A 7724", "https://www.bcra.gob.ar"),
        ],
        "standards": [
            ("BCB Res. 4.658 (Brazil)", "Cybersecurity policy, incident response, cloud computing for financial institutions"),
            ("CMN Res. 4.893 (Brazil)", "Operational risk & technology risk management for financial institutions"),
            ("CNBV Circular Única de Bancos", "Mexico — banking operations, custody, capital requirements"),
            ("CMF Circular 3.620 (Chile)", "Cyber risk management & incident reporting for supervised entities"),
            ("LPDP (Colombia) / LGPD (Brazil)", "Data protection — personal data processing & breach notification"),
            ("GAFILAT Recommendations", "FATF-style body for Latin America — AML/CTF risk-based approach"),
            ("Basilea III (Regional impl.)", "Basel III capital & liquidity requirements — regional transposition"),
            ("COBIT (adopted regionally)", "IT governance framework referenced by multiple regional regulators"),
            ("Ley Fintech (Mexico)", "Ley para Regular las Instituciones de Tecnología Financiera — FinTech regulation"),
            ("Open Finance (Brazil PIX/OFB)", "Open banking data-sharing, API security, consent management"),
        ],
    },
    "africa": {
        "label": "Africa",
        "bodies": [
            ("FSCA (South Africa)", "Financial Sector Conduct Authority — FAIS, FMA, COFI Bill", "https://www.fsca.co.za"),
            ("SARB / PA (South Africa)", "SA Reserve Bank / Prudential Authority — Banks Act, D3/2024", "https://www.resbank.co.za"),
            ("CBN (Nigeria)", "Central Bank of Nigeria — Cybersecurity Framework, FIDA 2023", "https://www.cbn.gov.ng"),
            ("SEC Nigeria", "Securities & Exchange Commission Nigeria — Investments & Securities Act", "https://sec.gov.ng"),
            ("CMA (Kenya)", "Capital Markets Authority Kenya — CMA AML/CFT Guidelines", "https://www.cma.or.ke"),
            ("CBK (Kenya)", "Central Bank of Kenya — Prudential Guidelines, Cyber Guidelines", "https://www.centralbank.go.ke"),
            ("FSRA (Rwanda / RSSB)", "Financial Sector Regulatory Authority — Rwanda FinTech regulations", "https://www.fsra.rw"),
            ("ESAAMLG / GIABA", "FATF-style bodies for Eastern/Southern & West Africa — AML/CTF", "https://www.esaamlg.org"),
        ],
        "standards": [
            ("FSCA COFI Bill (SA)", "Conduct of Financial Institutions — market conduct, client asset protection"),
            ("SARB Banks Act No. 94 of 1990", "Prudential requirements, capital adequacy, resolution"),
            ("FSCA Cybersecurity Guidance (SA)", "Information security governance for licensed financial institutions"),
            ("CBN Cybersecurity Framework 2022", "Nigeria — baseline security controls, incident classification, testing"),
            ("CBN FIDA 2023 (Nigeria)", "Financial Institutions Data Act — data protection for banking"),
            ("CMA AML/CFT Guidelines (Kenya)", "Risk-based AML/CTF framework for capital markets participants"),
            ("POPIA (South Africa)", "Protection of Personal Information Act — data processing, breach notification"),
            ("GDPR-equivalent obligations", "Cross-border data transfer rules affecting African entities with EU clients"),
            ("FATF Africa mutual evaluations", "Third-round evaluation outcomes — jurisdictional AML/CTF gaps"),
            ("AU Convention on Cyber Security", "Malabo Convention — African Union cybersecurity & data protection"),
        ],
    },
}


def add_regional_body_standards_section(doc: Document, region: str, section_num: int):
    """Add a section listing the regulatory bodies and key standards for the report's region."""
    slug = (region or "").strip().lower()
    region_data = _REGIONAL_BODY_REFS.get(slug)
    if not region_data:
        return

    doc.add_heading(f"{section_num}. Regional Regulatory Body Standards — {region_data['label']}", level=1)

    doc.add_heading("Regulatory Bodies", level=2)
    tbl = doc.add_table(rows=1 + len(region_data["bodies"]), cols=3)
    tbl.style = "Table Grid"
    for j, hdr in enumerate(("Body", "Full Name / Remit", "Reference")):
        cell = tbl.rows[0].cells[j]
        cell.text = hdr
        if cell.paragraphs[0].runs:
            cell.paragraphs[0].runs[0].font.bold = True
    for i, (short, full, url) in enumerate(region_data["bodies"], start=1):
        tbl.rows[i].cells[0].text = short
        tbl.rows[i].cells[1].text = full
        tbl.rows[i].cells[2].text = url
        if tbl.rows[i].cells[0].paragraphs[0].runs:
            tbl.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True

    doc.add_heading("Key Standards & Handbooks", level=2)
    tbl2 = doc.add_table(rows=1 + len(region_data["standards"]), cols=2)
    tbl2.style = "Table Grid"
    for j, hdr in enumerate(("Standard / Rule", "Description")):
        cell = tbl2.rows[0].cells[j]
        cell.text = hdr
        if cell.paragraphs[0].runs:
            cell.paragraphs[0].runs[0].font.bold = True
    for i, (rule, desc) in enumerate(region_data["standards"], start=1):
        tbl2.rows[i].cells[0].text = rule
        tbl2.rows[i].cells[1].text = desc
        if tbl2.rows[i].cells[0].paragraphs[0].runs:
            tbl2.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True


def add_regulatory_refs(doc: Document, refs: list, section_num: int, region: str | None = None):
    if region:
        add_regional_body_standards_section(doc, region, section_num)
        section_num += 1
    doc.add_heading(f"{section_num}. Regulatory References", level=1)
    tbl = doc.add_table(rows=len(refs), cols=2)
    tbl.style = "Table Grid"
    for i, (ref, desc) in enumerate(refs):
        tbl.rows[i].cells[0].text = ref
        tbl.rows[i].cells[1].text = desc
        if tbl.rows[i].cells[0].paragraphs[0].runs:
            tbl.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
    add_global_framework_table(doc)


_REGION_REG_LABELS = {
    "uk":            "FCA FRN",
    "north-america": "Bodie Ref:",
    "latin-america": "Bodie Ref:",
    "asia-pacific":  "Bodie Ref:",
    "europe":        "Bodie Ref:",
    "africa":        "Bodie Ref:",
}


def reg_id_label(data: dict) -> str:
    """Return the regulatory registration ID label for the firm's region."""
    slug = (data.get("region") or "").strip().lower()
    return _REGION_REG_LABELS.get(slug, "FCA FRN")


def save_report(doc: Document, prefix: str, client_name: str) -> Path:
    path = TMP_DIR / f"{prefix}_{client_name}_draft.docx"
    try:
        doc.save(path)
    except PermissionError:
        from datetime import datetime as _dt
        ts = _dt.now().strftime("%Y%m%d_%H%M%S")
        path = TMP_DIR / f"{prefix}_{client_name}_{ts}_draft.docx"
        doc.save(path)
    _log.info("report_saved", extra={"path": str(path)})
    return path
