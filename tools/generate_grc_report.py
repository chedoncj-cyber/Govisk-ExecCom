"""
GRC (Governance, Risk & Compliance) Intelligence Report Generator
Methodology: OCEG GRC Capability Model · COSO · NIST · ISO 31000 · FCA regulatory lens
Produces a scored Word document with RAG findings, KPI table, maturity model, and remediation plan.
Usage: python tools/generate_grc_report.py --client "<client_name>" [--no-scan]
"""

import argparse
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from report_base import (
    BASE_DIR, TMP_DIR,
    WHITE, HEADER_HEX, RAG_BG, PRIORITY_MAP,
    set_cell_bg, header_cell, rag_cell, rag_counts,
    load_client_data, save_report, start_document,
    add_findings_table, add_summary_table, add_remediation_table,
    add_intel_section, add_regulatory_refs,
    add_enforcement_section, add_regulatory_updates_section,
    run_perplexity_scan, reg_id_label,
)
from regional_routing import detect_region, regional_regulatory_refs

REPORT_TYPE = "grc_report"

# ── Maturity level definitions (5-stage model) ──────────────────────────────
MATURITY_LEVELS = {
    1: ("Initial",    "Ad-hoc, reactive, undocumented processes. High risk of control failure."),
    2: ("Defined",    "Processes documented. Inconsistently applied. Limited measurement."),
    3: ("Managed",    "Processes monitored and measured. Controls generally effective."),
    4: ("Optimised",  "Continuous improvement embedded. Proactive risk identification."),
    5: ("Leading",    "Industry-leading practice. Predictive analytics. Full integration."),
}

# ── GRC KPI benchmarks (financial services, FCA-regulated) ──────────────────
KPI_BENCHMARKS = {
    "Policy comprehension rate":          {"target": 90,  "unit": "%",   "domain": "Governance"},
    "Board GRC agenda coverage":          {"target": 85,  "unit": "%",   "domain": "Governance"},
    "Decision-making framework coverage": {"target": 100, "unit": "%",   "domain": "Governance"},
    "Risk register currency (days)":      {"target": 30,  "unit": "days","domain": "Risk",       "lower_is_better": True},
    "Risk identification response time":  {"target": 5,   "unit": "days","domain": "Risk",       "lower_is_better": True},
    "Open critical risk items":           {"target": 0,   "unit": "",    "domain": "Risk",       "lower_is_better": True},
    "Training completion rate":           {"target": 95,  "unit": "%",   "domain": "Compliance"},
    "Control effectiveness rate":         {"target": 85,  "unit": "%",   "domain": "Compliance"},
    "Open audit findings":                {"target": 0,   "unit": "",    "domain": "Compliance", "lower_is_better": True},
    "Regulatory change response time":    {"target": 14,  "unit": "days","domain": "Compliance", "lower_is_better": True},
}


def _bool(val) -> bool:
    """Safe bool coerce — handles Python True/False and 'true'/'false' strings."""
    if isinstance(val, bool):
        return val
    return str(val).lower() in ("true", "1", "yes")


def _pct_status(value, target, lower_is_better=False):
    """Return RAG status given a value vs target."""
    if lower_is_better:
        if value <= target:                return "GREEN"
        if value <= target * 1.5:          return "AMBER"
        return "RED"
    else:
        if value >= target:                return "GREEN"
        if value >= target * 0.80:         return "AMBER"
        return "RED"


def score_governance(data: dict) -> list:
    findings = []

    # Board oversight
    board = str(data.get("governance_board_oversight", "")).lower()
    if board == "strong":
        findings.append({"area": "Governance", "rule": "OCEG / FCA SYSC 4.1", "description": "Board-level GRC oversight",
                         "status": "GREEN", "commentary": "Board provides strong oversight with dedicated GRC agenda items and risk appetite statement."})
    elif board == "adequate":
        findings.append({"area": "Governance", "rule": "OCEG / FCA SYSC 4.1", "description": "Board-level GRC oversight",
                         "status": "AMBER", "commentary": "Board oversight adequate but lacks formal risk appetite statement or dedicated GRC reporting cycle."})
    else:
        findings.append({"area": "Governance", "rule": "OCEG / FCA SYSC 4.1", "description": "Board-level GRC oversight",
                         "status": "RED", "commentary": "Insufficient board-level oversight. FCA SYSC 4.1.1 R requires adequate management and control. Immediate board engagement required."})

    # Policy documentation
    policy_current = _bool(data.get("governance_policy_doc_current", False))
    findings.append({"area": "Governance", "rule": "FCA SYSC 4.1 / ISO 37301", "description": "Policy framework currency and documentation",
                     "status": "GREEN" if policy_current else "AMBER",
                     "commentary": "Policy framework is current and version-controlled." if policy_current
                     else "Policies may be out of date. Review against current FCA requirements and update version control."})

    # Policy comprehension
    comp_rate = data.get("governance_policy_comprehension_rate", 0)
    status = _pct_status(comp_rate, 90)
    findings.append({"area": "Governance", "rule": "FCA COCON / SM&CR", "description": f"Employee policy comprehension rate ({comp_rate}%)",
                     "status": status,
                     "commentary": f"Comprehension rate {comp_rate}% vs 90% benchmark. {'On target.' if status == 'GREEN' else 'Launch targeted training for non-compliant staff cohorts.'}"})

    # Decision framework
    decision_fw = str(data.get("governance_decision_framework", "")).lower()
    if decision_fw == "formal":
        findings.append({"area": "Governance", "rule": "OCEG Capability Model", "description": "Formal governance decision-making framework",
                         "status": "GREEN", "commentary": "Formal RACI/escalation framework documented and applied across business lines."})
    elif decision_fw == "informal":
        findings.append({"area": "Governance", "rule": "OCEG Capability Model", "description": "Formal governance decision-making framework",
                         "status": "AMBER", "commentary": "Informal processes create accountability gaps. Formalise RACI and escalation procedures."})
    else:
        findings.append({"area": "Governance", "rule": "OCEG Capability Model", "description": "Formal governance decision-making framework",
                         "status": "RED", "commentary": "No decision-making framework in place. Material governance gap — remediate before next FCA review."})

    return findings


def score_risk(data: dict) -> list:
    findings = []

    # Risk appetite
    risk_appetite = _bool(data.get("risk_appetite_defined", False))
    findings.append({"area": "Risk Management", "rule": "COSO ERM / FCA SYSC 7.1", "description": "Risk appetite statement defined and board-approved",
                     "status": "GREEN" if risk_appetite else "RED",
                     "commentary": "Risk appetite statement formally approved by board." if risk_appetite
                     else "No risk appetite statement. FCA expects firms to define risk appetite; absence is a material governance failure."})

    # Risk register
    register = _bool(data.get("risk_register_maintained", False))
    last_reviewed_str = data.get("risk_register_last_reviewed", "")
    if register and last_reviewed_str:
        try:
            from datetime import datetime
            last_reviewed = datetime.strptime(last_reviewed_str, "%Y-%m-%d").date()
            days_since = (date.today() - last_reviewed).days
            status = _pct_status(days_since, 30, lower_is_better=True)
            commentary = f"Risk register maintained. Last reviewed {days_since} days ago ({'current' if status == 'GREEN' else 'overdue — review required'})."
        except (ValueError, TypeError):
            status = "AMBER"
            commentary = "Risk register maintained but last review date unreadable — confirm currency."
    elif register:
        status = "AMBER"
        commentary = "Risk register maintained but no review date confirmed. Establish 30-day review cycle."
    else:
        status = "RED"
        commentary = "No risk register in place. Critical gap — implement immediately aligned with COSO ERM."
    findings.append({"area": "Risk Management", "rule": "COSO ERM / ISO 31000", "description": "Risk register maintenance and currency",
                     "status": status, "commentary": commentary})

    # Open critical risks
    critical = data.get("risk_critical_items", 0)
    total_open = data.get("risk_open_items", 0)
    status = "GREEN" if critical == 0 else ("AMBER" if critical <= 2 else "RED")
    findings.append({"area": "Risk Management", "rule": "COSO ERM", "description": f"Open risk items: {total_open} total, {critical} critical",
                     "status": status,
                     "commentary": f"{critical} critical and {total_open} total open risk items. {'All within tolerance.' if status == 'GREEN' else 'Critical items require immediate escalation to board/senior management.'}"})

    # Risk identification process
    risk_proc = str(data.get("risk_identification_process", "")).lower()
    if risk_proc == "automated":
        findings.append({"area": "Risk Management", "rule": "NIST CSF / FCA PS21/3", "description": "Risk identification process",
                         "status": "GREEN", "commentary": "Automated risk identification in place — supports continuous monitoring aligned with PS21/3 operational resilience."})
    elif risk_proc == "manual":
        findings.append({"area": "Risk Management", "rule": "NIST CSF / FCA PS21/3", "description": "Risk identification process",
                         "status": "AMBER", "commentary": "Manual risk identification creates latency. Target <5 day identification response time. Consider GRC platform automation."})
    else:
        findings.append({"area": "Risk Management", "rule": "NIST CSF", "description": "Risk identification process",
                         "status": "RED", "commentary": "No formal risk identification process. Threats may go undetected. Implement structured methodology immediately."})

    # Third-party risk
    tpr = _bool(data.get("third_party_risk_assessed", False))
    findings.append({"area": "Risk Management", "rule": "FCA PS26/2 / SYSC 8", "description": "Third-party and supply chain risk assessed",
                     "status": "GREEN" if tpr else "AMBER",
                     "commentary": "Third-party risk assessments conducted and documented." if tpr
                     else "Third-party risk not formally assessed. PS26/2 (effective 18 Mar 2027) requires annual register of material third-party arrangements."})

    return findings


def score_compliance(data: dict) -> list:
    findings = []

    # Regulatory monitoring
    reg_mon = str(data.get("compliance_regulatory_monitoring", "")).lower()
    if reg_mon == "automated":
        findings.append({"area": "Compliance", "rule": "FCA SUP / SM&CR", "description": "Regulatory change monitoring",
                         "status": "GREEN", "commentary": "Automated monitoring of FCA/regulatory updates in place — supports timely policy adaptation."})
    elif reg_mon == "manual":
        findings.append({"area": "Compliance", "rule": "FCA SUP / SM&CR", "description": "Regulatory change monitoring",
                         "status": "AMBER", "commentary": "Manual monitoring creates risk of missed updates. The FCA issues 200+ regulatory changes per day industry-wide."})
    else:
        findings.append({"area": "Compliance", "rule": "FCA SUP 15", "description": "Regulatory change monitoring",
                         "status": "RED", "commentary": "No regulatory monitoring process. Systemic non-compliance risk. Implement formal horizon scanning immediately."})

    # Training completion
    training_rate = data.get("compliance_training_completion_rate", 0)
    status = _pct_status(training_rate, 95)
    findings.append({"area": "Compliance", "rule": "FCA COCON / TC Sourcebook", "description": f"Compliance training completion rate ({training_rate}%)",
                     "status": status,
                     "commentary": f"Training completion {training_rate}% vs 95% target. {'Satisfactory.' if status == 'GREEN' else 'Chase outstanding completions — non-completion may indicate gaps in conduct awareness.'}"})

    # Control effectiveness
    ctrl_eff = data.get("compliance_control_effectiveness", 0)
    status = _pct_status(ctrl_eff, 85)
    findings.append({"area": "Compliance", "rule": "COSO / FCA SYSC 6", "description": f"Control effectiveness rate ({ctrl_eff}%)",
                     "status": status,
                     "commentary": f"Control effectiveness {ctrl_eff}% vs 85% benchmark. {'Controls operating effectively.' if status == 'GREEN' else 'Remediate failing controls — prioritise those linked to FCA-regulated activities.'}"})

    # Open audit findings
    open_findings = data.get("compliance_audit_findings_open", 0)
    status = "GREEN" if open_findings == 0 else ("AMBER" if open_findings <= 5 else "RED")
    findings.append({"area": "Compliance", "rule": "FCA SYSC / Internal Audit Standards", "description": f"Open audit findings ({open_findings})",
                     "status": status,
                     "commentary": f"{open_findings} open audit finding(s). {'All remediated.' if open_findings == 0 else 'Prioritise remediation — FCA expects timely closure of audit findings, particularly those affecting client protection.'}"})

    # FCA regulatory changes tracked
    fca_tracked = _bool(data.get("fca_regulatory_changes_tracked", False))
    findings.append({"area": "Compliance", "rule": "FCA SUP 15.3 / SM&CR", "description": "FCA regulatory change tracking",
                     "status": "GREEN" if fca_tracked else "AMBER",
                     "commentary": "FCA regulatory updates formally tracked and actioned." if fca_tracked
                     else "FCA regulatory change tracking not confirmed. New rules effective in 2026 include CASS 7.11.32R, CASS 15, PS26/2 (March 2027), COCON 1.1.7FR."})

    # GRC platform
    grc_platform = _bool(data.get("grc_platform_in_use", False))
    findings.append({"area": "Compliance", "rule": "OCEG Best Practice", "description": "GRC platform / integrated tooling",
                     "status": "GREEN" if grc_platform else "AMBER",
                     "commentary": "Integrated GRC platform in use — supports real-time monitoring, audit trails, and reporting." if grc_platform
                     else "No integrated GRC platform. Manual processes create reporting gaps. GRC tooling can reduce compliance costs by ~40% (industry data)."})

    return findings


def derive_maturity_level(gov_findings, risk_findings, comp_findings) -> int:
    """Derive an overall GRC maturity level from findings distribution."""
    all_findings = gov_findings + risk_findings + comp_findings
    counts = rag_counts(all_findings)
    total = len(all_findings)
    if total == 0:
        return 1
    red_pct   = counts["RED"]   / total
    amber_pct = counts["AMBER"] / total
    green_pct = counts["GREEN"] / total
    if red_pct >= 0.4:                                return 1
    if red_pct >= 0.2 or green_pct < 0.4:            return 2
    if amber_pct >= 0.4 or green_pct < 0.6:          return 3
    if green_pct >= 0.8 and amber_pct <= 0.1:        return 4
    return 4  # Cap at 4 unless perfect — 5 requires deep validation


_GRC_LENS_META = {
    "head-of-compliance": {
        "title": "Head of Compliance — Stakeholder Lens",
        "intro": (
            "This section is tailored for the Head of Compliance function. It addresses the five "
            "questions most critical to Compliance leadership: regulatory obligation ownership, "
            "control review currency, training evidence, breach notification readiness, and policy governance."
        ),
    },
    "head-of-risk": {
        "title": "Head of Risk — Stakeholder Lens",
        "intro": (
            "This section is tailored for the Head of Risk function. It addresses the five questions "
            "most critical to Risk leadership: risk appetite alignment, open risk treatment plans, "
            "residual risk scoring, third-party exposure, and BCP/DR gaps."
        ),
    },
    "auditor": {
        "title": "Auditor — Stakeholder Lens",
        "intro": (
            "This section is tailored for the internal and external audit function. It addresses audit "
            "trail completeness, findings remediation status, SoD conflict documentation, management "
            "policy sign-off evidence, and control testing deficiencies."
        ),
    },
}


def _derive_lens_qa(data: dict, lens: str) -> list:
    """Return (question, answer, rag) triples for the requested lens."""
    ctrl_eff   = data.get("compliance_control_effectiveness", 0)
    training   = data.get("compliance_training_completion_rate", 0)
    policy_ok  = _bool(data.get("governance_policy_doc_current", False))
    fca_ok     = _bool(data.get("fca_regulatory_changes_tracked", False))
    decision_fw = str(data.get("governance_decision_framework", "")).lower()
    open_audit = data.get("compliance_audit_findings_open", 0)
    board      = str(data.get("governance_board_oversight", "")).lower()
    risk_app   = _bool(data.get("risk_appetite_defined", False))
    critical   = data.get("risk_critical_items", 0)
    open_risk  = data.get("risk_open_items", 0)
    tpr        = _bool(data.get("third_party_risk_assessed", False))
    grc_plat   = _bool(data.get("grc_platform_in_use", False))
    risk_proc  = str(data.get("risk_identification_process", "")).lower()

    if lens == "head-of-compliance":
        fw_answer = (
            "Yes — formal accountability framework assigns ownership with defined escalation."
            if decision_fw == "formal" else
            "Partial — informal ownership exists but escalation paths not fully documented. Formalise RACI and escalation procedures."
            if decision_fw == "informal" else
            "Not confirmed — no formal accountability framework in place. Priority action required before next FCA review."
        )
        fw_rag = "GREEN" if decision_fw == "formal" else ("AMBER" if decision_fw == "informal" else "RED")

        ctrl_answer = (
            f"Controls at target effectiveness ({ctrl_eff}%). No overdue reviews indicated."
            if ctrl_eff >= 85 else
            f"Control effectiveness at {ctrl_eff}% vs 85% target. Re-test underperforming controls and document owners for each overdue control."
        )
        ctrl_rag = "GREEN" if ctrl_eff >= 85 else ("AMBER" if ctrl_eff >= 70 else "RED")

        train_answer = (
            f"Yes — {training}% completion rate on file, meeting FCA TC Sourcebook requirements."
            if training >= 95 else
            f"{training}% of regulated staff have completed mandatory training vs 95% FCA target. Chase outstanding completions — non-completion creates individual conduct risk under COCON."
        )
        train_rag = "GREEN" if training >= 95 else ("AMBER" if training >= 80 else "RED")

        breach_note = "regulatory tracking active" if fca_ok else "regulatory tracking not confirmed"
        breach_answer = (
            f"Regulatory change tracking active and open audit findings low ({open_audit}). Breach notification SOP appears operational."
            if fca_ok and open_audit <= 2 else
            f"Findings: {breach_note}; {open_audit} open audit finding(s). Review breach notification SOP against FCA SUP 15.3 and PS26/2."
        )
        breach_rag = "GREEN" if (fca_ok and open_audit == 0) else ("AMBER" if fca_ok else "RED")

        policy_answer = (
            "Policy framework is current and version-controlled per submission. No expired policies indicated."
            if policy_ok else
            "Policy review status unconfirmed — policies may be out of date. Conduct immediate review and update version control. FCA expects annual policy review under SYSC 4.1."
        )
        policy_rag = "GREEN" if policy_ok else "AMBER"

        return [
            ("Are all regulatory obligations assigned to a named owner with an escalation path?", fw_answer, fw_rag),
            ("Which controls are past their review date — and who is accountable?", ctrl_answer, ctrl_rag),
            ("Is compliance training completion documented for all regulated and certification staff?", train_answer, train_rag),
            ("Are breach / near-miss notifications being filed within the FCA-required 72-hour window?", breach_answer, breach_rag),
            ("Which policies are expired or not reviewed within the last 12 months?", policy_answer, policy_rag),
        ]

    elif lens == "head-of-risk":
        app_detail = f"{critical} critical risk item(s) open" + (" — within tolerance." if critical == 0 else " — review required against appetite thresholds.")
        app_answer = (
            f"Risk appetite statement formally approved by board. {app_detail}"
            if risk_app else
            "No formal risk appetite statement in place. FCA expects firms to define and monitor risk appetite. This is a material governance gap."
        )
        app_rag = "GREEN" if (risk_app and critical == 0) else ("AMBER" if risk_app else "RED")

        treat_detail = "All items have treatment plans per submission." if critical == 0 else f"{critical} critical item(s) require escalation to board / senior management and confirmed treatment plans."
        treat_answer = f"{open_risk} open risk items on register, {critical} classified as critical/HIGH. {treat_detail}"
        treat_rag = "GREEN" if critical == 0 else ("AMBER" if critical <= 2 else "RED")

        resid_answer = (
            f"Control effectiveness at {ctrl_eff}% — residual risk post-controls at acceptable levels."
            if ctrl_eff >= 85 else
            f"Control effectiveness at {ctrl_eff}% vs 85% target — residual risk above tolerance. Re-test and strengthen failing controls."
        )
        resid_rag = "GREEN" if ctrl_eff >= 85 else ("AMBER" if ctrl_eff >= 70 else "RED")

        tpr_answer = (
            "Third-party risk assessments conducted and documented per submission. Exit plans should be validated under PS26/2 (effective 18 Mar 2027)."
            if tpr else
            "Third-party risk not formally assessed. Under PS26/2 firms must maintain a register of material third-party arrangements with exit plans. Priority gap."
        )
        tpr_rag = "GREEN" if tpr else "AMBER"

        bcp_proc_map = {
            "automated": "Automated risk identification supports proactive BCP/DR gap detection aligned with FCA PS21/3 operational resilience.",
            "manual":    "Manual identification creates latency risk — target <5 day identification response aligned with PS21/3 operational resilience requirements.",
        }
        bcp_answer = bcp_proc_map.get(risk_proc, "No formal risk identification process. BCP/DR gaps may go undetected. Implement structured methodology aligned with FCA PS21/3.")
        bcp_rag = "GREEN" if risk_proc == "automated" else ("AMBER" if risk_proc == "manual" else "RED")

        return [
            ("Is the firm's risk exposure within the board-approved risk appetite statement?", app_answer, app_rag),
            ("Which of the top-10 risks have no treatment plan or accountable owner?", treat_answer, treat_rag),
            ("What is the residual risk score for critical processes after all controls apply?", resid_answer, resid_rag),
            ("Which high-risk third-party vendors have no documented exit plan or contingency?", tpr_answer, tpr_rag),
            ("Where do BCP / DR controls fall short of stated RTO/RPO requirements?", bcp_answer, bcp_rag),
        ]

    else:  # auditor
        trail_answer = (
            "Integrated GRC platform provides automated audit trails with timestamps and attribution."
            if grc_plat else
            "No integrated GRC platform in use. Manual audit trails may have gaps — verify completeness of change logs, approval records, and policy update histories."
        )
        trail_rag = "GREEN" if grc_plat else "AMBER"

        rem_answer = (
            "No open audit findings — all prior-cycle findings remediated."
            if open_audit == 0 else
            f"{open_audit} finding(s) remain open. Obtain remediation plans with named owners, target dates, and board-level sign-off for each outstanding item."
        )
        rem_rag = "GREEN" if open_audit == 0 else ("AMBER" if open_audit <= 5 else "RED")

        sod_answer = (
            "Formal governance decision framework in place — SoD conflicts should be documented and risk-accepted within this framework."
            if decision_fw == "formal" else
            "Informal or absent governance framework — SoD conflict documentation and risk-acceptance may be incomplete. Governance formalisation required before the next audit cycle."
        )
        sod_rag = "GREEN" if decision_fw == "formal" else ("AMBER" if decision_fw == "informal" else "RED")

        board_desc = "strong" if board == "strong" else ("adequate" if board == "adequate" else "insufficient")
        signoff_answer = (
            f"Policy framework current and version-controlled. Board oversight {board_desc} — sign-off evidence should be part of the board GRC reporting cycle."
            if policy_ok else
            f"Policy framework not confirmed as current. Board oversight {board_desc}. Obtain management sign-off evidence per policy before audit sign-off."
        )
        signoff_rag = "GREEN" if (policy_ok and board in ("strong", "adequate")) else ("AMBER" if policy_ok else "RED")

        defic_answer = (
            f"Control effectiveness at {ctrl_eff}% vs 85% benchmark. No significant deficiencies indicated in submission."
            if ctrl_eff >= 85 else
            f"Control effectiveness at {ctrl_eff}% vs 85% benchmark. Obtain detailed control testing workpapers and verify remediation timelines for underperforming controls."
        )
        defic_rag = "GREEN" if ctrl_eff >= 85 else ("AMBER" if ctrl_eff >= 70 else "RED")

        return [
            ("Is there a full, timestamped audit trail of all control changes?", trail_answer, trail_rag),
            ("What is the remediation status of findings from the most recent audit cycle?", rem_answer, rem_rag),
            ("Are all SoD conflicts documented and risk-accepted by the Board or SMF?", sod_answer, sod_rag),
            ("Is there formal evidence of management sign-off on each policy in force?", signoff_answer, signoff_rag),
            ("What are the most recent control testing results and where were deficiencies identified?", defic_answer, defic_rag),
        ]


def _add_stakeholder_section(doc, data: dict, gov_f: list, risk_f: list, comp_f: list, sec_num: int):
    lens = str(data.get("grc_adhoc_lens", "")).lower()
    if lens not in _GRC_LENS_META:
        return
    meta = _GRC_LENS_META[lens]
    qa   = _derive_lens_qa(data, lens)

    doc.add_heading(f"{sec_num}. {meta['title']}", level=1)
    doc.add_paragraph(meta["intro"])

    tbl = doc.add_table(rows=1 + len(qa), cols=3)
    tbl.style = "Table Grid"
    for j, h in enumerate(["Key Question", "Data-Driven Assessment", "RAG"]):
        header_cell(tbl.rows[0].cells[j], h)
    for i, (question, answer, rag) in enumerate(qa):
        row = tbl.rows[i + 1]
        row.cells[0].text = question
        row.cells[1].text = answer
        rag_cell(row.cells[2], rag)
        if row.cells[0].paragraphs[0].runs:
            row.cells[0].paragraphs[0].runs[0].font.bold = True


def build_report(data: dict, gov_f: list, risk_f: list, comp_f: list,
                 client_name: str, intel: dict = None):
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx import Document
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()

    # ── Title ──
    title = doc.add_heading("GRC Intelligence Report", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph(
        f"Prepared for: {data.get('firm_name', client_name)}\n"
        f"{reg_id_label(data)}: {data.get('frn', 'N/A')}\n"
        f"Assessment Period: {data.get('assessment_period', 'Annual Review')}\n"
        f"Report Date: {date.today().strftime('%d %B %Y')}\n"
        f"Framework: OCEG GRC Capability Model · COSO ERM · NIST CSF · ISO 31000 · FCA Regulatory Lens\n"
        f"Prepared by: GovRisk ExecCom"
    )
    doc.add_paragraph(
        "CONFIDENTIAL — This report is for the exclusive use of the named firm. "
        "It does not constitute legal or regulatory advice."
    ).runs[0].font.italic = True

    # ── Section 1: Executive Summary ──
    all_findings = gov_f + risk_f + comp_f
    counts = rag_counts(all_findings)
    maturity = derive_maturity_level(gov_f, risk_f, comp_f)
    mat_name, mat_desc = MATURITY_LEVELS[maturity]

    doc.add_heading("1. Executive Summary", level=1)
    gov_score  = round(100 * sum(1 for f in gov_f  if f["status"] == "GREEN") / max(len(gov_f),  1))
    risk_score = round(100 * sum(1 for f in risk_f if f["status"] == "GREEN") / max(len(risk_f), 1))
    comp_score = round(100 * sum(1 for f in comp_f if f["status"] == "GREEN") / max(len(comp_f), 1))
    overall    = round((gov_score + risk_score + comp_score) / 3)

    doc.add_paragraph(
        f"This GRC Intelligence Report assessed {len(all_findings)} control points across Governance, "
        f"Risk Management, and Compliance for {data.get('firm_name', client_name)}.\n\n"
        f"  • Overall GRC Score:      {overall}/100\n"
        f"  • Governance Score:       {gov_score}/100\n"
        f"  • Risk Management Score:  {risk_score}/100\n"
        f"  • Compliance Score:       {comp_score}/100\n\n"
        f"GRC Maturity Level: {maturity} — {mat_name}\n"
        f"{mat_desc}\n\n"
        f"Findings: {counts['GREEN']} PASS  |  {counts['AMBER']} REQUIRES ATTENTION  |  {counts['RED']} FAIL"
    )

    if counts["RED"] > 0:
        p = doc.add_paragraph(
            f"IMMEDIATE ACTION REQUIRED: {counts['RED']} critical finding(s). See Remediation Plan section."
        )
        p.runs[0].font.bold = True

    lens = str(data.get("grc_adhoc_lens", "")).lower()
    if lens in _GRC_LENS_META:
        lens_label = _GRC_LENS_META[lens]["title"].split(" — ")[0]
        p2 = doc.add_paragraph(
            f"STAKEHOLDER LENS: This report includes a targeted analysis for the {lens_label} function. "
            "See the Stakeholder Lens Analysis section for question-by-question assessment."
        )
        p2.runs[0].font.italic = True

    # ── Section 2: Firm Profile ──
    doc.add_heading("2. Firm Profile", level=1)
    profile_rows = [
        ("Firm Name",           data.get("firm_name", client_name)),
        (reg_id_label(data),    data.get("frn", "N/A")),
        ("Assessment Period",   data.get("assessment_period", "Annual Review")),
        ("Assessment Date",     date.today().strftime("%d %B %Y")),
        ("GRC Framework",       "OCEG · COSO ERM · NIST CSF · ISO 31000"),
        ("GRC Maturity Level",  f"{maturity} — {mat_name}"),
        ("Overall GRC Score",   f"{overall}/100"),
    ]
    tbl = doc.add_table(rows=len(profile_rows), cols=2)
    tbl.style = "Table Grid"
    for i, (lbl, val) in enumerate(profile_rows):
        tbl.rows[i].cells[0].text = lbl
        tbl.rows[i].cells[1].text = str(val)
        if tbl.rows[i].cells[0].paragraphs[0].runs:
            tbl.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True

    # ── Section 3: GRC Maturity Model ──
    doc.add_heading("3. GRC Maturity Assessment", level=1)
    doc.add_paragraph(
        f"The firm is assessed at Maturity Level {maturity} ({mat_name}). "
        "The five-level maturity model is based on the OCEG GRC Capability Model and industry benchmarks."
    )
    mat_tbl = doc.add_table(rows=6, cols=3)
    mat_tbl.style = "Table Grid"
    for j, h in enumerate(["Level", "Stage", "Description"]):
        header_cell(mat_tbl.rows[0].cells[j], h)
    for lvl in range(1, 6):
        name, desc = MATURITY_LEVELS[lvl]
        row = mat_tbl.rows[lvl]
        row.cells[0].text = str(lvl)
        row.cells[1].text = name
        row.cells[2].text = desc
        if lvl == maturity:
            set_cell_bg(row.cells[0], RAG_BG.get("GREEN" if maturity >= 4 else ("AMBER" if maturity >= 3 else "RED"), "888888"))
            set_cell_bg(row.cells[1], RAG_BG.get("GREEN" if maturity >= 4 else ("AMBER" if maturity >= 3 else "RED"), "888888"))
            if row.cells[0].paragraphs[0].runs:
                row.cells[0].paragraphs[0].runs[0].font.color.rgb = WHITE
                row.cells[0].paragraphs[0].runs[0].font.bold = True
            if row.cells[1].paragraphs[0].runs:
                row.cells[1].paragraphs[0].runs[0].font.color.rgb = WHITE
                row.cells[1].paragraphs[0].runs[0].font.bold = True

    # ── Section 4: KPI Dashboard ──
    doc.add_heading("4. GRC KPI Dashboard", level=1)
    doc.add_paragraph("Key Performance Indicators benchmarked against financial services industry targets (Concertium / OCEG framework).")

    kpi_data = [
        ("Policy Comprehension Rate",           f"{data.get('governance_policy_comprehension_rate', 0)}%",       "90%",   _pct_status(data.get('governance_policy_comprehension_rate', 0), 90)),
        ("Board GRC Agenda Coverage",           "Reported" if data.get("governance_board_oversight") == "Strong" else "Partial", "85%+", "GREEN" if data.get("governance_board_oversight", "").lower() == "strong" else "AMBER"),
        ("Training Completion Rate",            f"{data.get('compliance_training_completion_rate', 0)}%",        "95%",   _pct_status(data.get('compliance_training_completion_rate', 0), 95)),
        ("Control Effectiveness Rate",          f"{data.get('compliance_control_effectiveness', 0)}%",           "85%",   _pct_status(data.get('compliance_control_effectiveness', 0), 85)),
        ("Open Audit Findings",                 str(data.get("compliance_audit_findings_open", 0)),              "0",     "GREEN" if data.get("compliance_audit_findings_open", 0) == 0 else ("AMBER" if data.get("compliance_audit_findings_open", 0) <= 5 else "RED")),
        ("Open Critical Risk Items",            str(data.get("risk_critical_items", 0)),                         "0",     "GREEN" if data.get("risk_critical_items", 0) == 0 else ("AMBER" if data.get("risk_critical_items", 0) <= 2 else "RED")),
        ("Risk Register Currency",              "Current" if data.get("risk_register_maintained") else "Unknown","≤30d",  "GREEN" if data.get("risk_register_maintained") else "RED"),
        ("Third-Party Risk Assessed",           "Yes" if data.get("third_party_risk_assessed") else "No",        "Yes",   "GREEN" if data.get("third_party_risk_assessed") else "AMBER"),
        ("Regulatory Change Tracking",          "Active" if data.get("fca_regulatory_changes_tracked") else "None","Active","GREEN" if data.get("fca_regulatory_changes_tracked") else "AMBER"),
        ("GRC Platform in Use",                 "Yes" if data.get("grc_platform_in_use") else "No",              "Yes",   "GREEN" if data.get("grc_platform_in_use") else "AMBER"),
    ]

    kpi_tbl = doc.add_table(rows=1 + len(kpi_data), cols=4)
    kpi_tbl.style = "Table Grid"
    for j, h in enumerate(["KPI", "Current", "Target", "Status"]):
        header_cell(kpi_tbl.rows[0].cells[j], h)
    for i, (kpi, current, target, status) in enumerate(kpi_data):
        row = kpi_tbl.rows[i + 1]
        row.cells[0].text = kpi
        row.cells[1].text = current
        row.cells[2].text = target
        rag_cell(row.cells[3], status)

    # ── Section 5: Governance Findings ──
    add_findings_table(doc, gov_f, "Governance Findings", 5)

    # ── Section 6: Risk Management Findings ──
    add_findings_table(doc, risk_f, "Risk Management Findings", 6)

    # ── Section 7: Compliance Findings ──
    add_findings_table(doc, comp_f, "Compliance Findings", 7)

    # ── Section 8: Findings Summary ──
    add_summary_table(doc, all_findings, 8)

    # ── Section 9: Remediation Plan ──
    add_remediation_table(doc, all_findings, 9)

    # ── Section 10: FCA Enforcement Context ──
    add_enforcement_section(doc, REPORT_TYPE, 10)

    # ── Section 11: Regulatory Updates ──
    add_regulatory_updates_section(doc, REPORT_TYPE, 11)

    # ── Stakeholder Lens Analysis (conditional) ──
    sec = 12
    _add_stakeholder_section(doc, data, gov_f, risk_f, comp_f, sec)
    if str(data.get("grc_adhoc_lens", "")).lower() in _GRC_LENS_META:
        sec += 1

    # ── Live Intelligence ──
    if intel:
        add_intel_section(doc, intel, sec)
        sec += 1

    # ── Regulatory References ──
    country = data.get("country", "") or data.get("jurisdiction", "")
    regional_refs = regional_regulatory_refs(data.get("region", "") or country)
    add_regulatory_refs(doc, [
        ("OCEG GRC Capability Model", "Principal GRC framework — Learn, Align, Perform, Review cycle"),
        ("COSO ERM 2017",             "Enterprise Risk Management — Integrating with Strategy and Performance"),
        ("ISO 31000:2018",            "Risk Management — Guidelines"),
        ("NIST CSF 2.0",              "Cybersecurity risk management framework"),
        ("FCA SYSC 4.1",              "Senior management arrangements, systems and controls"),
        ("FCA SYSC 6.1",              "Compliance function requirements"),
        ("FCA SYSC 7.1",              "Risk management requirements"),
        ("FCA SYSC 8",                "Outsourcing and third-party risk"),
        ("FCA SM&CR / COCON",         "Senior Managers & Certification Regime — individual accountability"),
        ("FCA PS26/2",                "Operational Incident & Third-Party Reporting (in force 18 Mar 2027)"),
        ("COCON 1.1.7FR",             "Non-financial misconduct — in scope from 1 Sep 2026"),
        ("FCA Handbook",              "https://www.handbook.fca.org.uk"),
    ] + regional_refs, sec, region=data.get("region"))

    return doc


def main():
    parser = argparse.ArgumentParser(description="Generate a GRC Intelligence Report")
    parser.add_argument("--client", required=True, help="Client name (used to find input JSON in .tmp/)")
    parser.add_argument("--no-scan", action="store_true", help="Skip Routing Intelligence Scan")
    args = parser.parse_args()

    client_name = args.client.replace(" ", "_")
    print(f"Loading GRC data for: {client_name}")
    data = load_client_data("grc", client_name)

    intel = {}
    if not args.no_scan:
        country = data.get("country", "") or data.get("jurisdiction", "")
        region  = detect_region(data.get("region") or country) if (data.get("region") or country) else None
        intel = run_perplexity_scan(REPORT_TYPE, region=region, country=country)
    else:
        print("Routing Intelligence Scan skipped (--no-scan)")

    print("Scoring Governance...")
    gov_f  = score_governance(data)
    print("Scoring Risk Management...")
    risk_f = score_risk(data)
    print("Scoring Compliance...")
    comp_f = score_compliance(data)

    all_f = gov_f + risk_f + comp_f
    counts = rag_counts(all_f)
    maturity = derive_maturity_level(gov_f, risk_f, comp_f)
    mat_name, _ = MATURITY_LEVELS[maturity]
    print(f"GRC Maturity: Level {maturity} — {mat_name}")
    print(f"Findings: {counts['GREEN']} PASS | {counts['AMBER']} REQUIRES ATTENTION | {counts['RED']} FAIL")

    print("Building report document...")
    doc = build_report(data, gov_f, risk_f, comp_f, client_name, intel=intel)

    output_path = save_report(doc, "grc", client_name)
    print(f"Report saved to: {output_path}")


if __name__ == "__main__":
    main()
