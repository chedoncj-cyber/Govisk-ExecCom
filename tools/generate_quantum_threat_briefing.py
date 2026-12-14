"""
Quantum Computing Threat Briefing — Executive Intelligence Report
Provides board-level, non-technical intelligence on the quantum computing threat
to the firm's security posture, timeline to cryptographic relevance, and priority actions.

Regulatory basis:
  - NCSC Quantum Security Technologies (2024)
  - FCA Cyber and Technology Resilience — Questionnaire 2024
  - FCA PS21/3 — Operational Resilience horizon scanning
  - Bank of England — Financial Stability Implications of Quantum Computing (2023)
  - DORA Article 5 — ICT risk management (emerging technology risks)

Usage: python tools/generate_quantum_threat_briefing.py --client "<client_name>" [--no-scan]
"""

import argparse
from datetime import datetime, date
from dotenv import load_dotenv
from report_base import *
from regional_routing import detect_region, regional_regulatory_refs

load_dotenv()
REPORT_TYPE = "quantum_threat_briefing"
PREFIX = "qtb"


def _boolish(val) -> bool | None:
    if val is None:
        return None
    if isinstance(val, bool):
        return val
    return str(val).lower() in ("true", "yes", "1")


def score_checks(data: dict) -> list:
    findings = []

    # 1. Quantum risk on risk register
    on_register = _boolish(data.get("quantum_risk_on_risk_register"))
    findings.append({
        "area": "Board & Governance",
        "rule": "FCA PS21/3 — Horizon Scanning",
        "description": "Quantum computing risk included on firm risk register",
        "status": "GREEN" if on_register else "AMBER",
        "commentary": (
            "Quantum computing risk is on the firm risk register — governance awareness established."
            if on_register else
            "Quantum computing risk NOT on the risk register. The Bank of England (2023) identified "
            "quantum computing as a material financial stability risk. FCA PS21/3 requires firms to "
            "horizon-scan for emerging technology threats. Recommend adding to the risk register with a "
            "5–10 year horizon assessment."
        ),
    })

    # 2. Board briefed
    board_briefed = _boolish(data.get("board_briefed_on_quantum"))
    findings.append({
        "area": "Board & Governance",
        "rule": "SM&CR — Board Accountability",
        "description": "Board has received a quantum computing threat briefing",
        "status": "GREEN" if board_briefed else "AMBER",
        "commentary": (
            "Board has been briefed on the quantum threat — appropriate executive awareness maintained."
            if board_briefed else
            "Board has not been briefed on quantum computing threats. Under SM&CR, the board is responsible "
            "for understanding material operational risks including emerging technology threats. "
            "Recommend including quantum risk in next board risk review."
        ),
    })

    # 3. CISO / CTO owns the quantum workstream
    ownership = _boolish(data.get("quantum_workstream_owner_assigned"))
    findings.append({
        "area": "Board & Governance",
        "rule": "SM&CR — Accountability",
        "description": "Named CISO/CTO owner assigned for PQC migration programme",
        "status": "GREEN" if ownership else "AMBER",
        "commentary": (
            "Named owner assigned for quantum/PQC workstream — clear accountability established."
            if ownership else
            "No named owner for the quantum/PQC migration workstream. Without clear SM&CR accountability, "
            "the programme risks stalling. Assign the CISO or CTO as the Senior Manager accountable for "
            "cryptographic resilience."
        ),
    })

    # 4. Payment system quantum exposure
    payment_exposure = _boolish(data.get("payment_system_quantum_exposure_assessed"))
    findings.append({
        "area": "Financial System Exposure",
        "rule": "Bank of England QC Report 2023",
        "description": "Payment system / settlement quantum exposure assessed",
        "status": "GREEN" if payment_exposure else "RED",
        "commentary": (
            "Payment system quantum exposure assessed — settlement and clearing cryptography reviewed."
            if payment_exposure else
            "Payment system quantum exposure NOT assessed. The Bank of England's 2023 report highlighted "
            "SWIFT, CREST, and real-time gross settlement systems as systemically important cryptographic "
            "infrastructure. Assess whether TLS and signing keys protecting payment flows are quantum-vulnerable."
        ),
    })

    # 5. Regulatory data retention quantum risk
    retention_quantum = _boolish(data.get("regulatory_data_retention_quantum_risk_assessed"))
    findings.append({
        "area": "Financial System Exposure",
        "rule": "UK GDPR / FCA SYSC",
        "description": "Regulatory data retention quantum risk assessed (AML records, 7+ year retention)",
        "status": "GREEN" if retention_quantum else "AMBER",
        "commentary": (
            "Regulatory data retention quantum risk assessed — long-retention encrypted data reviewed."
            if retention_quantum else
            "Regulatory data retention quantum risk not assessed. FCA requires AML records to be held for "
            "5–7 years. Under a harvest-now-decrypt-later attack, adversaries collecting this data today "
            "could decrypt it when a CRQC becomes available. Assess whether retained regulatory data is "
            "encrypted with quantum-vulnerable algorithms."
        ),
    })

    # 6. Timeline planning — Q-Day readiness
    timeline_planned = _boolish(data.get("q_day_timeline_planned"))
    horizon = data.get("quantum_timeline_horizon", "2030")
    findings.append({
        "area": "Migration Timeline",
        "rule": "NCSC PQC Guidance 2024",
        "description": f"Q-Day readiness timeline planned (target horizon: {horizon})",
        "status": "GREEN" if timeline_planned else "AMBER",
        "commentary": (
            f"Q-Day timeline planned with {horizon} target horizon — migration programme is time-bounded."
            if timeline_planned else
            f"No Q-Day readiness timeline. NCSC guidance targets full migration by 2030–2035. "
            f"Establish milestones: cryptographic inventory (2025), migration plan approved (2026), "
            f"high-risk systems migrated (2028), full migration (2030–2035)."
        ),
    })

    # 7. NCSC guidance adopted
    ncsc_adopted = _boolish(data.get("ncsc_pqc_guidance_adopted"))
    findings.append({
        "area": "Migration Timeline",
        "rule": "NCSC PQC Guidance 2024",
        "description": "NCSC Post-Quantum Cryptography guidance formally adopted",
        "status": "GREEN" if ncsc_adopted else "AMBER",
        "commentary": (
            "NCSC PQC guidance formally adopted into the firm's cryptographic standards."
            if ncsc_adopted else
            "NCSC PQC guidance not yet formally adopted. The NCSC published comprehensive PQC migration "
            "guidance in 2024. Recommend formally adopting this as the firm's migration framework and "
            "referencing FIPS 203/204/205 as the target algorithm standards."
        ),
    })

    # 8. Quantum-safe communications
    qs_comms = _boolish(data.get("quantum_safe_communications_tested"))
    findings.append({
        "area": "Technical Controls",
        "rule": "NIST FIPS 203",
        "description": "Quantum-safe TLS / communication protocols tested in lab / staging",
        "status": "GREEN" if qs_comms else "AMBER",
        "commentary": (
            "Quantum-safe communications tested — firm has hands-on experience with PQC protocols."
            if qs_comms else
            "Quantum-safe communications not yet tested. Begin proof-of-concept testing of ML-KEM-based "
            "TLS (hybrid mode — classical + PQC) in a staging environment. Major browsers already support "
            "hybrid PQC TLS. This builds engineering capability ahead of mandatory migration."
        ),
    })

    return findings


def _build_ai_narrative(data: dict, intel: dict) -> str:
    """Use AI to generate an executive narrative section from intel scan results."""
    if not intel:
        return ""
    summary = intel.get("summary", "")
    if not summary or len(summary) < 100:
        return ""
    return summary


def build_report(data: dict, findings: list, client_name: str, intel: dict = None) -> Document:
    doc = start_document("Quantum Computing Threat Intelligence Briefing", data, client_name)
    counts = rag_counts(findings)

    doc.add_heading("2. Executive Summary", level=1)
    doc.add_paragraph(
        f"Quantum computing threat intelligence briefing for "
        f"{data.get('firm_name', client_name)} executive leadership. "
        f"{len(findings)} governance and exposure controls assessed: "
        f"{counts['GREEN']} PASS | {counts['AMBER']} ATTENTION | {counts['RED']} FAIL. "
    )
    audience = data.get("executive_audience", "Board")
    doc.add_paragraph(
        f"This briefing is prepared for {audience} audience. "
        f"Cryptographically Relevant Quantum Computers (CRQCs) capable of breaking current "
        f"public-key cryptography (RSA, ECC) are projected to emerge between 2030 and 2035. "
        f"Nation-state actors are already executing 'harvest-now-decrypt-later' operations — "
        f"collecting encrypted data today to decrypt once a CRQC is operational. "
        f"The firm should treat this as a 5–10 year migration programme starting now."
    )
    if counts["RED"]:
        doc.add_paragraph(
            f"CRITICAL: {counts['RED']} exposure area(s) identified requiring immediate board-level attention."
        ).runs[0].font.bold = True

    # AI-generated narrative if intel scan ran
    narrative = _build_ai_narrative(data, intel)
    if narrative:
        doc.add_heading("3. Live Quantum Threat Intelligence", level=1)
        doc.add_paragraph(narrative)
        section_offset = 1
    else:
        section_offset = 0

    add_firm_profile(doc, data, client_name)

    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Board & Governance"],
        f"{3 + section_offset}. Board & Governance Readiness",
        3 + section_offset,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Financial System Exposure"],
        f"{4 + section_offset}. Financial System Quantum Exposure",
        4 + section_offset,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Migration Timeline"],
        f"{5 + section_offset}. Q-Day Migration Timeline",
        5 + section_offset,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Technical Controls"],
        f"{6 + section_offset}. Technical Readiness Controls",
        6 + section_offset,
    )
    add_summary_table(doc, findings, 7 + section_offset)
    add_remediation_table(doc, findings, 8 + section_offset)
    add_intel_section(doc, intel, 9 + section_offset)

    country = data.get("country", "") or data.get("jurisdiction", "")
    regional_refs = regional_regulatory_refs(data.get("region", "") or country)
    add_regulatory_refs(doc, [
        ("NCSC Quantum Security Technologies", "https://www.ncsc.gov.uk/collection/post-quantum-cryptography"),
        ("Bank of England — Financial Stability Implications of Quantum Computing (2023)",
         "https://www.bankofengland.co.uk/financial-stability-paper/2023/financial-stability-implications-of-quantum-computing"),
        ("NIST FIPS 203 / 204 / 205", "Post-quantum cryptography standards (ML-KEM, ML-DSA, SLH-DSA)"),
        ("FCA PS21/3", "Operational Resilience — horizon scanning for emerging technology risk"),
        ("DORA Article 5", "ICT risk management framework — emerging threats including quantum computing"),
        ("SM&CR", "Senior Manager accountability for technology and cryptographic resilience"),
    ] + regional_refs, 10 + section_offset, region=data.get("region"))
    return doc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--client", required=True)
    parser.add_argument("--no-scan", action="store_true")
    args = parser.parse_args()
    client_name = args.client.replace(" ", "_")
    data = load_client_data(PREFIX, client_name)
    country = data.get("country", "") or data.get("jurisdiction", "")
    region = detect_region(data.get("region") or country) if (data.get("region") or country) else None
    intel = {} if args.no_scan else run_perplexity_scan(REPORT_TYPE, region=region, country=country)
    findings = score_checks(data)
    counts = rag_counts(findings)
    print(f"Results: {counts['GREEN']} PASS | {counts['AMBER']} ATTENTION | {counts['RED']} FAIL")
    doc = build_report(data, findings, client_name, intel)
    path = save_report(doc, PREFIX, client_name)
    print(f"Report saved: {path}")


if __name__ == "__main__":
    main()
