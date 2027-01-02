"""
Shared utilities for all GovRisk ExecCom Report generators.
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
LOG_DIR  = (_DATA_DIR / "logs")  if _DATA_DIR.exists() else (BASE_DIR / "logs")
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
    Run intelligence scan: GovRisk RAG corpus first, then live Perplexity web search.
    RAG provides proprietary regulatory depth; Perplexity provides recency.
    """
    results: dict = {}

    # ── 1. GovRisk proprietary corpus (RAG) ────────────────────────────────────
    try:
        from govisk_rag import govisk_rag_query, build_rag_prompt_prefix, REGION_TO_JURISDICTION
        jurisdiction = REGION_TO_JURISDICTION.get((region or "").lower())
        question = f"Key regulatory requirements for {report_type.replace('_', ' ')} in {country or region or 'UK'}"
        rag = govisk_rag_query(question, jurisdiction=jurisdiction, region=region, report_type=report_type)
        if not rag.fallback and rag.context:
            prefix = build_rag_prompt_prefix(rag, report_type)
            results["__govisk_corpus__"] = {
                "topic": "GovRisk Proprietary Corpus",
                "summary": prefix,
                "citations": rag.sources,
                "rule_refs": rag.rule_refs,
                "score": rag.score,
                "chunk_count": rag.chunk_count,
                "provider": "GovRisk RAG",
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

    # ── 3. Cite-or-omit verification ───────────────────────────────────────────
    # Grounding/verification pass: mark live claims that carry no cited source and
    # are not corroborated by the GovRisk corpus, so unverified facts are never
    # presented as settled in a compliance report. Additive — never blocks a scan.
    try:
        from report_verification import verify_scan_results
        results = verify_scan_results(results)
    except Exception as e:
        print(f"Verification pass skipped — {e}")

    # ── 4. Passive correctness scoring ─────────────────────────────────────────
    # Score the intelligence feeding this report (region + report_type aware) and
    # log it for a continuous measured baseline. Zero extra LLM cost; never blocks.
    try:
        from report_eval import score_report
        from correctness_monitor import record
        _text = "\n".join(str(v.get("summary", "")) for v in results.values()
                          if isinstance(v, dict) and v.get("summary"))
        _cits = []
        for v in results.values():
            if isinstance(v, dict):
                _cits += list(v.get("citations") or [])
        sc = score_report(_text, region=region or "", report_type=report_type, citations=_cits)
        results["__correctness__"] = {"overall": sc["overall"], "subscores": sc["subscores"]}
        record({"platform": "govrisk", "report_type": report_type, "region": region or "",
                "overall": sc["overall"], "subscores": sc["subscores"],
                "verified_ratio": (results.get("__verification_summary__") or {}).get("verified_ratio")})
    except Exception as e:
        print(f"Correctness scoring skipped — {e}")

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
        f"Prepared by: GovRisk ExecCom"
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
    """Add live FCA enforcement actions from corpus DB, filtered by report type."""
    from datetime import datetime as _dt

    # Determine topic filter from report type
    _CASS_TYPES = {"cass_health_check", "cass_resolution_pack", "client_money_segregation",
                   "cass_breach_log", "cass_oversight", "cass_report"}
    _SMCR_TYPES = {"executive_protection", "smcr_report"}
    _CYBER_TYPES = {"cyber_threat_assessment", "physical_security_audit"}

    cass_only   = report_type in _CASS_TYPES
    topic_filter = ""
    if report_type in _SMCR_TYPES:
        topic_filter = "smcr"
    elif report_type in _CYBER_TYPES:
        topic_filter = "cyber"

    cases: list[dict] = []

    # ── 1. Query live fca_enforcement corpus ─────────────────────────────────
    try:
        from intel_corpus_db import get_intel_db
        db = get_intel_db()
        sql = "SELECT * FROM fca_enforcement WHERE 1=1"
        params: list = []
        if cass_only:
            sql += " AND cass_related = 1"
        elif topic_filter:
            sql += " AND topics LIKE ?"
            params.append(f"%{topic_filter}%")
        sql += " ORDER BY issued_date DESC LIMIT 15"
        import sqlite3 as _sq
        with db._conn() as cx:
            rows = [dict(r) for r in cx.execute(sql, params).fetchall()]
        for r in rows:
            amount_str = ""
            if r.get("amount") and r["amount"] > 0:
                amount_str = f"£{r['amount']:,.0f}"
            cases.append({
                "firm":    r.get("entity", ""),
                "fine":    amount_str or "N/A",
                "rules":   r.get("rules_breached", ""),
                "summary": (r.get("summary") or "")[:200],
                "date":    r.get("issued_date", ""),
                "url":     r.get("url", ""),
                "source":  "live",
            })
    except Exception:
        pass

    # ── 2. Fall back to regulatory_actions (all regions) if no FCA data yet ──
    if not cases:
        try:
            from intel_corpus_db import get_intel_db
            db = get_intel_db()
            sql = ("SELECT * FROM regulatory_actions WHERE regulator='FCA' "
                   "ORDER BY issued_date DESC LIMIT 10")
            with db._conn() as cx:
                rows = [dict(r) for r in cx.execute(sql).fetchall()]
            for r in rows:
                cases.append({
                    "firm":    r.get("entity", ""),
                    "fine":    f"£{r['amount']:,.0f}" if r.get("amount") else "N/A",
                    "rules":   "",
                    "summary": (r.get("summary") or "")[:200],
                    "date":    r.get("issued_date", ""),
                    "url":     r.get("url", ""),
                    "source":  "live",
                })
        except Exception:
            pass

    # ── 3. Fall back to static reference data ─────────────────────────────────
    if not cases:
        try:
            from fca_reference import ENFORCEMENT_CASES
            for c in ENFORCEMENT_CASES.get(report_type, []):
                cases.append({
                    "firm":    c.get("firm", ""),
                    "fine":    c.get("fine", "N/A"),
                    "rules":   ", ".join(c.get("rules", [])),
                    "summary": c.get("summary", ""),
                    "date":    "",
                    "url":     "",
                    "source":  "static",
                })
        except ImportError:
            pass

    if not cases:
        # No data at all — prompt user to run the scraper
        doc.add_heading(f"{section_num}. FCA Enforcement Actions", level=1)
        p = doc.add_paragraph(
            "No live enforcement data in corpus. Run the FCA enforcement scraper to populate: "
            "python tools/corpus/intel_scraper_runner.py --source fca_enforcement"
        )
        p.runs[0].font.italic = True
        return

    is_live = any(c.get("source") == "live" for c in cases)
    fetched = _dt.utcnow().strftime("%d %B %Y")

    doc.add_heading(f"{section_num}. FCA Enforcement Actions", level=1)
    source_note = (
        f"Live data from FCA enforcement corpus — fetched {fetched}."
        if is_live else
        "Source: FCA Enforcement Notices (static reference — run fca_enforcement scraper for live data)."
    )
    doc.add_paragraph(source_note).runs[0].font.italic = True

    tbl = doc.add_table(rows=1 + len(cases), cols=5)
    tbl.style = "Table Grid"
    for j, h in enumerate(["Firm / Entity", "Date", "Penalty", "Rules Breached", "Summary"]):
        header_cell(tbl.rows[0].cells[j], h)
    for i, c in enumerate(cases):
        row = tbl.rows[i + 1]
        row.cells[0].text = c.get("firm", "")
        row.cells[1].text = c.get("date", "")
        row.cells[2].text = c.get("fine", "N/A")
        row.cells[3].text = c.get("rules", "") or "—"
        row.cells[4].text = c.get("summary", "")
        if row.cells[2].paragraphs[0].runs:
            row.cells[2].paragraphs[0].runs[0].font.bold = True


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
    # Filter out meta keys (__govisk_corpus__, __verification_summary__,
    # __correctness__) and error entries before deciding whether to render.
    display_items = {
        k: v for k, v in intel.items()
        if not k.startswith("__") and isinstance(v, dict)
        and not _is_intel_error(v.get("summary", ""))
    }
    if not display_items:
        return
    doc.add_heading(f"{section_num}. Live Regulatory Intelligence", level=1)
    doc.add_paragraph(
        f"Retrieved {date.today().strftime('%d %B %Y')} via GovRisk ExecCom Routing Intelligence Scan. "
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
    "middle-east": {
        "label": "Middle East",
        "bodies": [
            ("CBUAE", "Central Bank of the UAE — CBUAE CSCA, Consumer Protection Regulation", "https://www.centralbank.ae"),
            ("DFSA (Dubai)", "Dubai Financial Services Authority — DFSA Rulebook, Client Assets Module", "https://www.dfsa.ae"),
            ("FSRA (Abu Dhabi)", "Financial Services Regulatory Authority (ADGM) — FSRA Rulebook", "https://www.fsra.ae"),
            ("SAMA (Saudi Arabia)", "Saudi Central Bank — SAMA Cybersecurity Framework, AML Rules", "https://www.sama.gov.sa"),
            ("CMA (Saudi Arabia)", "Capital Market Authority Saudi Arabia — CMA Rules", "https://cma.org.sa"),
            ("QFCRA (Qatar)", "Qatar Financial Centre Regulatory Authority — QFC Rulebook", "https://www.qfcra.com"),
            ("CBB (Bahrain)", "Central Bank of Bahrain — CBB Rulebook, AML/CFT Module", "https://www.cbb.gov.bh"),
            ("MENAFATF", "MENAFATF — FATF-style regional body for Middle East & North Africa AML/CFT", "https://www.menafatf.org"),
        ],
        "standards": [
            ("CBUAE CSCA Framework", "UAE — Cybersecurity Compliance and Assurance framework for financial institutions"),
            ("DFSA Client Assets Module (CASS)", "DFSA — DIFC custody, client money segregation, resolution requirements"),
            ("FSRA Client Money Module", "ADGM/FSRA — client asset protection, custody, reconciliation requirements"),
            ("SAMA Cybersecurity Framework 2017", "Saudi Arabia — baseline controls, incident response, risk management"),
            ("SAMA AML/CFT Rules 2023", "Saudi Arabia — customer due diligence, beneficial ownership, STR reporting"),
            ("UAE AML Law No.20/2018", "UAE Federal AML & Counter-Terrorism Financing Law — CDD, reporting"),
            ("QFC AML/CFT Module", "Qatar Financial Centre — AML/CTF framework for QFC-authorised firms"),
            ("CBB AML Module", "Bahrain — Anti-Money Laundering/Combating Terrorism Financing requirements"),
            ("FATF Recommendations (MENA)", "MENAFATF 40 Recommendations implementation — risk-based AML/CTF approach"),
            ("IFRS 9 / IASB (Regional)", "International financial reporting adopted across GCC for credit risk"),
        ],
    },
    "south-asia": {
        "label": "South Asia",
        "bodies": [
            ("RBI", "Reserve Bank of India — IT Framework, Cybersecurity Framework, KYC Master Direction", "https://www.rbi.org.in"),
            ("SEBI", "Securities & Exchange Board of India — SEBI (Custodian) Regulations", "https://www.sebi.gov.in"),
            ("IFSCA", "International Financial Services Centres Authority (GIFT City)", "https://ifsca.gov.in"),
            ("SBP", "State Bank of Pakistan — Cybersecurity Framework, AML/CFT Regulations", "https://www.sbp.org.pk"),
            ("SECP", "Securities & Exchange Commission Pakistan — SRO capital market rules", "https://www.secp.gov.pk"),
            ("Bangladesh Bank", "Bangladesh Bank — AMLD guidelines, Payment System Department", "https://www.bb.org.bd"),
            ("CBSL", "Central Bank of Sri Lanka — Banking Act, Anti-Money Laundering Act", "https://www.cbsl.gov.lk"),
        ],
        "standards": [
            ("RBI Cybersecurity Framework 2016", "India — baseline cyber controls, incident classification, CSITE VAPT requirements"),
            ("RBI Master Direction KYC 2016 (amended)", "India — Know Your Customer, AML/CFT due diligence for banks"),
            ("SEBI Custodian Regulations 1996 (amended)", "India — segregation, reporting, reconciliation for securities custodians"),
            ("IFSCA Framework for Reg. Sandbox", "GIFT City — FinTech regulatory sandbox and custody framework"),
            ("SBP Cybersecurity Framework", "Pakistan — baseline security controls, incident reporting, risk management"),
            ("SECP AML/CFT Regulations 2020", "Pakistan — customer due diligence, risk assessment for capital markets"),
            ("Bangladesh Bank AML Circular", "Bangladesh — CDD, beneficial ownership, suspicious transaction reporting"),
            ("Sri Lanka AML Act No. 6/2006", "CBSL — anti-money laundering, financial institution obligations"),
        ],
    },
    "southeast-asia": {
        "label": "Southeast Asia",
        "bodies": [
            ("MAS (Singapore)", "Monetary Authority of Singapore — Notice MAS TRM, PSN02, SFA 04-N18", "https://www.mas.gov.sg"),
            ("BNM (Malaysia)", "Bank Negara Malaysia — RMiT, AML/CFT Master Directions", "https://www.bnm.gov.my"),
            ("OJK (Indonesia)", "Otoritas Jasa Keuangan — POJK AML/CFT, Securities Law", "https://www.ojk.go.id"),
            ("BOT (Thailand)", "Bank of Thailand — IT Supervision Guidelines, AML Act", "https://www.bot.or.th"),
            ("BSP (Philippines)", "Bangko Sentral ng Pilipinas — Manual of Regulations, AML Act", "https://www.bsp.gov.ph"),
            ("SBV (Vietnam)", "State Bank of Vietnam — AML Law, Cybersecurity Guidelines", "https://www.sbv.gov.vn"),
            ("AMF-UMOA", "UMOA Regional Financial Markets Authority — West African Economic Community", "https://www.amf-umoa.org"),
        ],
        "standards": [
            ("MAS TRM 2021", "Singapore — Technology Risk Management, availability, incident response"),
            ("MAS Notice PSN02 / SFA 04-N18", "Singapore — AML/CTF, digital token custody safeguarding"),
            ("BNM RMiT 2020", "Malaysia — Risk Management in Technology, cloud, outsourcing resilience"),
            ("BNM AMLATFPUAA 2001 (amended)", "Malaysia — Anti-Money Laundering, Terrorism Financing & Proceeds of Unlawful Activities"),
            ("OJK POJK 11/2022", "Indonesia — AML/CFT prevention for financial service institutions"),
            ("BOT Cyber Framework", "Thailand — ICT risk management, incident reporting for FIs"),
            ("BSP Circular No. 1140 (AML 2023)", "Philippines — revised AML/CFT obligations for BSP-supervised entities"),
            ("Vietnam AML Law 2022", "Vietnam — customer due diligence, beneficial ownership, STR reporting"),
            ("FATF APG Mutual Evaluations", "APGML — Asia/Pacific Group AML/CTF assessment outcomes"),
        ],
    },
    "eastern-europe": {
        "label": "Eastern Europe",
        "bodies": [
            ("KNF (Poland)", "Polish Financial Supervision Authority — KNF AML/CFT supervision", "https://www.knf.gov.pl"),
            ("CNB (Czech Republic)", "Czech National Bank — prudential supervision, AML/CFT", "https://www.cnb.cz"),
            ("BNR (Romania)", "National Bank of Romania — banking supervision, AML/CFT", "https://www.bnr.ro"),
            ("NBU (Ukraine)", "National Bank of Ukraine — ICT/cyber regulation, AML", "https://bank.gov.ua"),
            ("EBA / ESMA / EIOPA", "EU supervisory authorities — DORA, MiFID II, AML6D applicable", "https://www.eba.europa.eu"),
            ("MONEYVAL", "Council of Europe AML/CFT Monitoring Body — mutual evaluations", "https://www.coe.int/moneyval"),
        ],
        "standards": [
            ("DORA (Reg. 2022/2554)", "EU — Digital Operational Resilience Act — ICT risk, incident reporting, testing"),
            ("MiCA (Reg. 2023/1114)", "EU — Markets in Crypto-Assets Regulation — CASP licensing, AML"),
            ("AMLD6 / AMLA", "EU — 6th Anti-Money Laundering Directive & EU AML Authority"),
            ("KNF Recommendation D (Poland)", "IT management and ICT risk — Polish banks and payment institutions"),
            ("CNB Decree 163/2014 (Czech)", "Capital adequacy, liquidity, information system requirements"),
            ("BNR Regulation 5/2013 (Romania)", "Governance, internal controls, risk management for banks"),
            ("NBU Regulation 65/2021 (Ukraine)", "Information security, cyber risk, incident response for banks"),
            ("MONEYVAL 5th-round evaluations", "AML/CFT compliance — legislative and operational effectiveness gaps"),
        ],
    },
    "nordic-baltic": {
        "label": "Nordic & Baltic",
        "bodies": [
            ("Finanstilsynet (Norway)", "Norwegian Financial Supervisory Authority — governance, AML, ICT", "https://www.finanstilsynet.no"),
            ("Finanstilsynet (Denmark)", "Danish Financial Supervisory Authority — DORA, AML, MiFID II", "https://www.finanstilsynet.dk"),
            ("Finansinspektionen (Sweden)", "Swedish Financial Supervisory Authority — AML, MiFID II, DORA", "https://www.fi.se"),
            ("Fin-FSA (Finland)", "Finnish Financial Supervisory Authority — custody, AML Act", "https://www.finanssivalvonta.fi"),
            ("Finantsinspektsioon (Estonia)", "Estonian Financial Supervision Authority — AML, DORA", "https://www.fi.ee"),
            ("FKTK (Latvia)", "Financial and Capital Market Commission — AML/CFT, banking supervision", "https://www.fktk.lv"),
            ("LB (Lithuania)", "Bank of Lithuania — payment institutions, AML/CTF supervision", "https://www.lb.lt"),
        ],
        "standards": [
            ("DORA (Reg. 2022/2554)", "EU — Digital Operational Resilience Act — applies to Nordic/Baltic FIs in EEA"),
            ("MiFID II / MiFIR", "EU — Markets in Financial Instruments — client asset segregation obligations"),
            ("AMLD6 / AMLA", "EU — Anti-Money Laundering — 6th Directive implementation across region"),
            ("Finanstilsynet ICT Circular (NO)", "Norway — ICT outsourcing, operational resilience guidance for FIs"),
            ("Fin-FSA LAIF Act (Finland)", "Finland — Act on Managing Alternative Investment Funds — custody"),
            ("Finantsinspektsioon AML Guidance (EE)", "Estonia — AML/CFT supervision framework for credit institutions"),
            ("FKTK Regulation 149 (Latvia)", "Latvia — Internal control system of credit institutions"),
            ("LB Resolution No. 03-144 (Lithuania)", "Lithuania — AML/CFT obligations for payment & e-money institutions"),
        ],
    },
    "caribbean": {
        "label": "Caribbean & Offshore",
        "bodies": [
            ("CIMA (Cayman Islands)", "Cayman Islands Monetary Authority — Regulatory Legislation, AML", "https://www.cima.ky"),
            ("BMA (Bermuda)", "Bermuda Monetary Authority — Insurance, Banking, Investment Business Acts", "https://www.bma.bm"),
            ("BVIFSC", "BVI Financial Services Commission — Financial Services Commission Act", "https://www.bvifsc.vg"),
            ("FSC Jamaica", "Financial Services Commission Jamaica — Securities Act, AML", "https://www.fscjamaica.org"),
            ("ECCB", "Eastern Caribbean Central Bank — ECCU banking supervision", "https://www.eccb-centralbank.org"),
            ("CBTT (Trinidad & Tobago)", "Central Bank of Trinidad & Tobago — Financial Institutions Act", "https://www.central-bank.org.tt"),
            ("CFATF", "Caribbean Financial Action Task Force — AML/CFT mutual evaluations", "https://www.cfatf-gafic.org"),
        ],
        "standards": [
            ("CIMA AML/CFT Regulations 2023", "Cayman Islands — customer due diligence, beneficial ownership, reporting"),
            ("CIMA Securities Investment Business Act", "Cayman Islands — custody and segregation for investment businesses"),
            ("BMA Digital Asset Business Act 2018", "Bermuda — digital assets licensing, AML/CFT for DABAs"),
            ("BMA Insurance Act / Investment Business Act", "Bermuda — solvency, fit & proper, operational risk"),
            ("BVIFSC AML/CFT Code 2023", "BVI — customer due diligence, enhanced procedures, reporting requirements"),
            ("CFATF 40 Recommendations", "Caribbean — FATF-equivalent AML/CFT mutual evaluation framework"),
            ("ECCU Banking Act (ECCB)", "Eastern Caribbean — banking supervision, liquidity, capital adequacy"),
            ("FSC Jamaica Securities Act", "Jamaica — market conduct, custody, investor protection obligations"),
        ],
    },
    "oceania": {
        "label": "Oceania & Pacific",
        "bodies": [
            ("ASIC (Australia)", "Australian Securities & Investments Commission — Corporations Act, AFSL", "https://www.asic.gov.au"),
            ("APRA (Australia)", "Australian Prudential Regulation Authority — CPS 234, 230, 220", "https://www.apra.gov.au"),
            ("AUSTRAC (Australia)", "Australian Transaction Reports & Analysis Centre — AML/CTF Act", "https://www.austrac.gov.au"),
            ("RBNZ (New Zealand)", "Reserve Bank of New Zealand — Banking Prudential Requirements 2024", "https://www.rbnz.govt.nz"),
            ("FMA (New Zealand)", "Financial Markets Authority New Zealand — AML Act, FMCA", "https://www.fma.govt.nz"),
        ],
        "standards": [
            ("APRA CPS 234 (Information Security)", "Australia — information security governance, testing, notification"),
            ("APRA CPS 230 (Operational Risk)", "Australia — operational risk, business continuity, service provider 2025"),
            ("APRA CPS 220 (Risk Management)", "Australia — enterprise risk management framework for ADIs"),
            ("AUSTRAC AML/CTF Act 2006 (amended 2024)", "Australia — anti-money laundering, reporting entity obligations"),
            ("ASIC RG 212 (Client Money Reporting)", "Australia — client money reconciliation, breach reporting, record-keeping"),
            ("ASIC Corporations (Client Accounts) Instrument", "Australia — client account segregation for financial services licensees"),
            ("RBNZ Banking Prudential Requirements 2024", "New Zealand — capital adequacy, liquidity, risk management"),
            ("FMA AML/CFT Act 2009 (NZ)", "New Zealand — customer due diligence, STR reporting, AML programme"),
        ],
    },
    "central-america": {
        "label": "Central America",
        "bodies": [
            ("SUGEF (Costa Rica)", "Superintendencia General Entidades Financieras — prudential supervision", "https://www.sugef.fi.cr"),
            ("SBP (Panama)", "Superintendencia de Bancos de Panamá — banking supervision, AML", "https://www.superbancos.gob.pa"),
            ("SSF (El Salvador)", "Superintendencia del Sistema Financiero — financial supervision, Bitcoin", "https://www.ssf.gob.sv"),
            ("CNBS (Honduras)", "Comisión Nacional de Bancos y Seguros — banking & insurance supervision", "https://www.cnbs.gob.hn"),
            ("SIB (Guatemala)", "Superintendencia de Bancos — banking supervision, AML", "https://www.sib.gob.gt"),
            ("GAFILAT", "FATF-style body for Latin America — AML/CFT mutual evaluations", "https://www.gafilat.org"),
        ],
        "standards": [
            ("Reglamento CONASSIF 15-16 (Costa Rica)", "Risk management, internal controls, AML/CFT for supervised entities"),
            ("Panama Law 23/2015 (AML)", "Panama — anti-money laundering, beneficial ownership, STR obligations"),
            ("El Salvador Bitcoin Law 2021", "El Salvador — Bitcoin legal tender, custody, exchange regulation"),
            ("CNBS AML/CFT Regulations (Honduras)", "Honduras — CDD, risk assessment, reporting for financial institutions"),
            ("SIB AML Circular (Guatemala)", "Guatemala — anti-money laundering, suspicious transaction reporting"),
            ("GAFILAT 40 Recommendations", "Central America — FATF AML/CFT mutual evaluation framework"),
            ("Basilea III (Regional impl.)", "Basel III capital & liquidity — regional transposition across CAPDR"),
        ],
    },
    "north-africa": {
        "label": "North Africa",
        "bodies": [
            ("CBE (Egypt)", "Central Bank of Egypt — payment system oversight, AML/CFT circular", "https://www.cbe.org.eg"),
            ("FRA (Egypt)", "Financial Regulatory Authority Egypt — securities, capital markets", "https://fra.gov.eg"),
            ("BAM (Morocco)", "Bank Al-Maghrib — banking supervision, AML/CFT", "https://www.bkam.ma"),
            ("AMMC (Morocco)", "Autorité Marocaine du Marché des Capitaux — securities regulation", "https://www.ammc.ma"),
            ("BCT (Tunisia)", "Banque Centrale de Tunisie — banking supervision, AML", "https://www.bct.gov.tn"),
            ("Bank of Algeria", "Banque d'Algérie — banking supervision, exchange control", "https://www.bank-of-algeria.dz"),
            ("MENAFATF", "Middle East & North Africa FATF-style body — mutual evaluations", "https://www.menafatf.org"),
        ],
        "standards": [
            ("CBE AML/CFT Law 80/2002 (amended 2023)", "Egypt — customer due diligence, STR reporting for banks"),
            ("CBE Cybersecurity Framework 2022", "Egypt — baseline security controls for banks and payment systems"),
            ("BAM Directive 1/W/2017 (Morocco)", "Morocco — AML/CFT CDD, risk-based approach for credit institutions"),
            ("AMMC Circular AML (Morocco)", "Morocco — AML obligations for capital market intermediaries"),
            ("BCT Circular 2021-07 (Tunisia)", "Tunisia — digital payments, AML/CFT obligations for financial institutions"),
            ("MENAFATF 40 Recommendations", "North Africa — FATF mutual evaluation framework, legislative & operational gaps"),
            ("Algerian AML Law 05-01 (amended)", "Algeria — anti-money laundering, suspicious transaction reporting"),
        ],
    },
    "west-africa": {
        "label": "West Africa",
        "bodies": [
            ("CBN (Nigeria)", "Central Bank of Nigeria — AML/CFT Regulations, Cybersecurity Framework", "https://www.cbn.gov.ng"),
            ("SEC Nigeria", "Securities & Exchange Commission Nigeria — Digital Assets Rules 2022", "https://sec.gov.ng"),
            ("BoG (Ghana)", "Bank of Ghana — Payment Systems Act, AML Guidelines", "https://www.bog.gov.gh"),
            ("BCEAO", "Banque Centrale des États de l'Afrique de l'Ouest — UEMOA monetary authority", "https://www.bceao.int"),
            ("GIABA", "Inter-Governmental Action Group Against Money Laundering in West Africa", "https://www.giaba.org"),
        ],
        "standards": [
            ("CBN AML/CFT Regulations 2022", "Nigeria — customer due diligence, beneficial ownership, STR reporting"),
            ("CBN Cybersecurity Framework 2022", "Nigeria — baseline security controls, incident classification for banks"),
            ("SEC Nigeria Digital Assets Rules 2022", "Nigeria — virtual asset service provider regulation, AML compliance"),
            ("BoG Payment Systems Act 2019 (Ghana)", "Ghana — payment systems, e-money, AML/CFT obligations"),
            ("BCEAO Instruction 008-05-2015", "UEMOA — AML/CFT instruction for financial institutions in BCEAO zone"),
            ("GIABA Mutual Evaluation Reports", "West Africa — FATF-style AML/CFT evaluation framework and recommendations"),
            ("ECOWAS Convention on Cyber Security", "Economic Community of West African States — cybersecurity framework"),
        ],
    },
    "east-africa": {
        "label": "East Africa",
        "bodies": [
            ("CBK (Kenya)", "Central Bank of Kenya — Prudential Guidelines, AML Guidance Notes", "https://www.centralbank.go.ke"),
            ("CMA (Kenya)", "Capital Markets Authority Kenya — CMA AML/CFT Guidelines", "https://www.cma.or.ke"),
            ("BNR (Rwanda)", "National Bank of Rwanda — Regulation R2 AML/CFT, Fintech framework", "https://www.bnr.rw"),
            ("NBE (Ethiopia)", "National Bank of Ethiopia — Directive SBB/62/2021 digital payments", "https://nbe.gov.et"),
            ("BoU (Uganda)", "Bank of Uganda — AML/CFT Regulations, Financial Institutions Act", "https://www.bou.or.ug"),
            ("BoT (Tanzania)", "Bank of Tanzania — AML/CFT Regulations, Payment Systems Act", "https://www.bot.go.tz"),
            ("ESAAMLG", "Eastern & Southern Africa AML Group — FATF-style regional body", "https://www.esaamlg.org"),
        ],
        "standards": [
            ("CBK AML/CFT Guidance Notes 2023", "Kenya — customer due diligence, STR reporting for banks and SACCOs"),
            ("CBK Cybersecurity Guidance 2023", "Kenya — ICT risk management, operational resilience for digital banking"),
            ("BNR Regulation R2/2021 (Rwanda)", "Rwanda — AML/CFT, mobile money, beneficial ownership requirements"),
            ("NBE Digital Financial Services Directive 2021", "Ethiopia — mobile banking, payment systems, fintech regulation"),
            ("BoU AML/CFT Regulations 2015 (Uganda)", "Uganda — customer due diligence, STR reporting, risk-based approach"),
            ("BoT AML/CFT Regulations (Tanzania)", "Tanzania — AML/CFT obligations for banks and financial institutions"),
            ("ESAAMLG Mutual Evaluation Reports", "East Africa — FATF-style AML/CFT evaluation framework and gaps"),
        ],
    },
    "southern-africa": {
        "label": "Southern Africa",
        "bodies": [
            ("SARB / PA (South Africa)", "SA Reserve Bank / Prudential Authority — Banks Act, D3/2024", "https://www.resbank.co.za"),
            ("FSCA (South Africa)", "Financial Sector Conduct Authority — FAIS, FMA, COFI Bill", "https://www.fsca.co.za"),
            ("BNA (Angola)", "Banco Nacional de Angola — banking supervision, AML/CFT", "https://www.bna.ao"),
            ("BoB (Botswana)", "Bank of Botswana — banking supervision, payment systems", "https://www.bankofbotswana.bw"),
            ("NAMFISA (Namibia)", "Namibia Financial Institutions Supervisory Authority", "https://www.namfisa.com.na"),
            ("BoZ (Zambia)", "Bank of Zambia — Banking & Financial Services Act, AML", "https://www.boz.zm"),
            ("ESAAMLG", "Eastern & Southern Africa AML Group — FATF-style regional body", "https://www.esaamlg.org"),
        ],
        "standards": [
            ("FSCA COFI Bill (South Africa)", "Conduct of Financial Institutions — market conduct, client asset protection"),
            ("SARB Banks Act No. 94/1990 (SA)", "South Africa — prudential requirements, capital adequacy, resolution"),
            ("SARB FATF Remediation Plan 2023", "South Africa — grey list exit action plan, AML/CFT legislative gaps"),
            ("BNA AML Law 34/2011 (Angola)", "Angola — anti-money laundering, financial institution CDD obligations"),
            ("NAMFISA NAMCIS Act (Namibia)", "Namibia — financial institutions supervision, capital markets, AML"),
            ("BoZ Banking & Financial Services Act (Zambia)", "Zambia — banking supervision, AML/CFT, fintech sandbox"),
            ("ESAAMLG Mutual Evaluation Reports", "Southern Africa — FATF-style AML/CFT evaluation framework"),
        ],
    },
    "central-africa": {
        "label": "Central Africa",
        "bodies": [
            ("BEAC", "Banque des États de l'Afrique Centrale — CEMAC monetary authority", "https://www.beac.int"),
            ("COBAC", "Commission Bancaire de l'Afrique Centrale — banking supervision for CEMAC", "https://www.beac.int/cobac"),
            ("COSUMAF", "Commission de Surveillance du Marché Financier de l'Afrique Centrale", "https://www.cosumaf.org"),
            ("BCC (DRC)", "Banque Centrale du Congo — banking supervision, AML/CFT", "https://www.bcc.cd"),
            ("GABAC", "Action Group Against Money Laundering in Central Africa", "https://www.gabac.org"),
        ],
        "standards": [
            ("COBAC Regulation R-2016/01", "CEMAC — credit risk, capital adequacy for banks in Central Africa"),
            ("COBAC AML/CFT Regulation 01/16", "CEMAC — anti-money laundering, counter-terrorism financing regulation"),
            ("BCC Instruction 24 (DRC)", "DRC — virtual assets, crypto regulation for financial institutions"),
            ("BEAC Regulation 02/18/CEMAC", "CEMAC — foreign exchange rules and cross-border payment obligations"),
            ("GABAC Mutual Evaluation Reports", "Central Africa — FATF-style AML/CFT evaluation framework"),
            ("Acte Uniforme OHADA", "OHADA — business law framework covering commercial entities in CEMAC"),
        ],
    },
    "central-asia": {
        "label": "Central Asia",
        "bodies": [
            ("NBK (Kazakhstan)", "National Bank of Kazakhstan — banking supervision, AML/CFT", "https://www.nationalbank.kz"),
            ("AFSA (Kazakhstan)", "Astana International Financial Centre Authority — AIFC Rulebook", "https://afsa.kz"),
            ("CBU (Uzbekistan)", "Central Bank of Uzbekistan — banking supervision, digital payments", "https://cbu.uz"),
            ("NBKR (Kyrgyzstan)", "National Bank of Kyrgyz Republic — banking supervision, AML", "https://www.nbkr.kg"),
            ("EAG", "Eurasian Group on Combating Money Laundering — FATF-style body", "https://www.eurasiangroup.org"),
        ],
        "standards": [
            ("NBK AML/CFT Law & Regulation 2022", "Kazakhstan — customer due diligence, beneficial ownership, STR reporting"),
            ("AFSA Client Assets Rulebook (AIFC)", "Astana IFC — client money segregation, custody, reconciliation"),
            ("AFSA AML/CFT Rules (AIFC)", "Astana IFC — AML/CFT framework for AIFC-authorised firms"),
            ("CBU AML/CFT Regulation 2022", "Uzbekistan — digital financial services, beneficial ownership requirements"),
            ("NBKR Instruction 25/2019 (Kyrgyzstan)", "Kyrgyzstan — AML/CFT obligations for banks and financial institutions"),
            ("EAG 40 Recommendations", "Eurasian Group — FATF mutual evaluation framework for Central Asian states"),
        ],
    },
    "caucasus": {
        "label": "Caucasus",
        "bodies": [
            ("NBG (Georgia)", "National Bank of Georgia — prudential supervision, AML/CFT", "https://www.nbg.gov.ge"),
            ("ISS (Georgia)", "Insurance State Supervision Service of Georgia", "https://www.insurance.gov.ge"),
            ("CBA (Armenia)", "Central Bank of Armenia — Financial Stability Report, AML", "https://www.cba.am"),
            ("CBAR (Azerbaijan)", "Central Bank of Azerbaijan — banking supervision, AML/CFT", "https://www.cbar.az"),
            ("FIMSA (Azerbaijan)", "Financial Market Supervisory Authority — capital markets, insurance", "https://www.fimsa.gov.az"),
            ("MONEYVAL", "Council of Europe AML/CFT monitoring — evaluations for Caucasus states", "https://www.coe.int/moneyval"),
        ],
        "standards": [
            ("NBG Order 165/2022 (Georgia)", "Georgia — AML/CFT obligations for banks, beneficial ownership, STR"),
            ("NBG Virtual Asset Regulation 2023", "Georgia — virtual asset service provider registration and AML"),
            ("CBA AML/CFT Guidelines 2023 (Armenia)", "Armenia — customer due diligence, risk-based approach for FIs"),
            ("CBAR AML/CFT Law 2023 (Azerbaijan)", "Azerbaijan — anti-money laundering, financial institution obligations"),
            ("FIMSA Capital Market Rules (Azerbaijan)", "Azerbaijan — securities market conduct, investor protection"),
            ("MONEYVAL 5th-round Evaluations", "Caucasus — AML/CFT legislative and operational effectiveness gaps"),
        ],
    },
    "indian-ocean": {
        "label": "Indian Ocean Islands",
        "bodies": [
            ("BOM (Mauritius)", "Bank of Mauritius — Banking Act 2004, AML/CFT Guidance Notes", "https://www.bom.mu"),
            ("FSC (Mauritius)", "Financial Services Commission Mauritius — VAITOS, Securities Act", "https://www.fscmauritius.org"),
            ("CBS (Seychelles)", "Central Bank of Seychelles — banking supervision, AML/CFT", "https://www.cbs.sc"),
            ("FSA (Seychelles)", "Financial Services Authority Seychelles — digital assets, securities", "https://www.fsaseychelles.sc"),
            ("MMA (Maldives)", "Maldives Monetary Authority — banking supervision, AML/CFT", "https://www.mma.gov.mv"),
            ("ESAAMLG", "Eastern & Southern Africa AML Group — includes Mauritius, Seychelles", "https://www.esaamlg.org"),
        ],
        "standards": [
            ("Mauritius AML/CFT Act 2024 (post-FATF)", "Mauritius — FATF grey-list exit remediation, enhanced due diligence"),
            ("FSC VAITOS Act 2021 (Mauritius)", "Mauritius — virtual asset and initial token offering services licensing"),
            ("FSC Securities Act (Mauritius)", "Mauritius — client money, custody, collective investment scheme regulation"),
            ("Seychelles Digital Assets Framework 2024", "Seychelles — virtual asset service provider registration, AML"),
            ("CBS AML/CFT Regulations (Seychelles)", "Seychelles — customer due diligence, STR reporting for banks"),
            ("MMA AML/CFT Regulations 2023 (Maldives)", "Maldives — customer due diligence, beneficial ownership, STR"),
            ("ESAAMLG Mutual Evaluation Reports", "Indian Ocean — FATF-style AML/CFT evaluation framework"),
        ],
    },
    "pacific-islands": {
        "label": "Pacific Islands",
        "bodies": [
            ("RBF (Fiji)", "Reserve Bank of Fiji — Financial Transactions Reporting Act, supervision", "https://www.rbf.gov.fj"),
            ("BPNG (PNG)", "Bank of Papua New Guinea — Banks & Financial Institutions Act", "https://www.bankpng.gov.pg"),
            ("SCPNG (PNG)", "Securities Commission Papua New Guinea — capital markets supervision", "https://www.sc.gov.pg"),
            ("VFSC (Vanuatu)", "Vanuatu Financial Services Commission — AML/CFT Guidelines 2023", "https://vfsc.vu"),
            ("CBSI (Solomon Islands)", "Central Bank of Solomon Islands — banking supervision", "https://www.cbsi.com.sb"),
            ("APG", "Asia/Pacific Group on Money Laundering — FATF-style body for Pacific", "https://www.apgml.org"),
        ],
        "standards": [
            ("Fiji FTR Act 2004 (amended 2021)", "Fiji — AML/CFT obligations, customer due diligence, STR reporting"),
            ("PNG AML Act 2015", "Papua New Guinea — anti-money laundering for banks and financial institutions"),
            ("VFSC AML/CFT Guidelines 2023", "Vanuatu — CDD, beneficial ownership, risk-based approach"),
            ("Vanuatu Financial Dealers Licensing Act", "Vanuatu — forex, securities, digital assets licensing and conduct"),
            ("CBSI Banking Act (Solomon Islands)", "Solomon Islands — banking supervision, capital adequacy, AML"),
            ("APG Mutual Evaluation Reports", "Pacific Islands — FATF-style AML/CFT evaluation framework and gaps"),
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
    "uk":              "FCA FRN",
    "north-america":   "Bodie Ref:",
    "latin-america":   "Bodie Ref:",
    "asia-pacific":    "Bodie Ref:",
    "europe":          "Bodie Ref:",
    "africa":          "Bodie Ref:",
    "middle-east":     "Bodie Ref:",
    "south-asia":      "Bodie Ref:",
    "southeast-asia":  "Bodie Ref:",
    "eastern-europe":  "Bodie Ref:",
    "nordic-baltic":   "Bodie Ref:",
    "caribbean":       "Bodie Ref:",
    "oceania":         "Bodie Ref:",
    "central-america": "Bodie Ref:",
    "north-africa":    "Bodie Ref:",
    "west-africa":     "Bodie Ref:",
    "east-africa":     "Bodie Ref:",
    "southern-africa": "Bodie Ref:",
    "central-africa":  "Bodie Ref:",
    "central-asia":    "Bodie Ref:",
    "caucasus":        "Bodie Ref:",
    "indian-ocean":    "Bodie Ref:",
    "pacific-islands": "Bodie Ref:",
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
