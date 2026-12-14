"""
Quantum-Enhanced Portfolio Risk Stress Test
Applies AI-generated expanded stress scenarios to identify portfolio exposures
that classical stress testing frameworks typically miss, with quantum-era risk factors:
cryptographic infrastructure collapse, payment system disruption, and sovereign Q-Day events.

Regulatory basis:
  - FCA Stress Testing Programme (annual)
  - PRA Supervisory Statement SS1/19 — Internal Liquidity Adequacy Assessment Process
  - BCBS 239 — Risk data aggregation and risk reporting
  - FCA PS21/3 — Severe but plausible operational resilience scenarios
  - Bank of England — Financial Stability Implications of Quantum Computing (2023)
  - DORA Article 24 — TLPT (threat-led penetration testing) for digital operational resilience

Usage: python tools/generate_quantum_risk_stress_test.py --client "<client_name>" [--no-scan]
"""

import argparse
from datetime import datetime, date
from dotenv import load_dotenv
from report_base import *
from regional_routing import detect_region, regional_regulatory_refs

load_dotenv()
REPORT_TYPE = "quantum_risk_stress_test"
PREFIX = "qrst"


def _boolish(val) -> bool | None:
    if val is None:
        return None
    if isinstance(val, bool):
        return val
    return str(val).lower() in ("true", "yes", "1")


def score_checks(data: dict) -> list:
    findings = []

    # 1. Stress test recency
    last_test_raw = data.get("last_stress_test_date")
    if last_test_raw:
        try:
            last_test = datetime.strptime(str(last_test_raw), "%Y-%m-%d").date()
            days_ago = (date.today() - last_test).days
            if days_ago <= 365:
                s = "GREEN"
                c = f"Stress test completed {last_test_raw} ({days_ago} days ago) — within annual cycle."
            elif days_ago <= 730:
                s = "AMBER"
                c = f"Stress test completed {last_test_raw} ({days_ago} days ago) — over 12 months. Refresh recommended."
            else:
                s = "RED"
                c = f"Stress test completed {last_test_raw} ({days_ago} days ago) — critically overdue (2+ years)."
        except ValueError:
            s, c = "AMBER", "Last stress test date not in expected format (YYYY-MM-DD)."
    else:
        s, c = "RED", "No stress test date provided. FCA/PRA expects annual stress testing for regulated firms."
    findings.append({
        "area": "Stress Test Governance",
        "rule": "FCA Stress Testing Programme",
        "description": "Annual stress test completed within last 12 months",
        "status": s, "commentary": c,
    })

    # 2. Quantum scenarios included
    quantum_scenarios = _boolish(data.get("quantum_scenarios_included"))
    findings.append({
        "area": "Stress Test Coverage",
        "rule": "FCA PS21/3 — Severe but Plausible Scenarios",
        "description": "Quantum computing risk scenarios included in stress test framework",
        "status": "GREEN" if quantum_scenarios else "RED",
        "commentary": (
            "Quantum computing scenarios included — stress framework covers Q-Day risk."
            if quantum_scenarios else
            "Quantum computing scenarios NOT included. FCA PS21/3 requires severe but plausible scenarios, "
            "and Q-Day (cryptographic infrastructure failure) qualifies. Recommend adding three scenarios: "
            "(1) sudden Q-Day announcement causing market dislocation, "
            "(2) payment system cryptographic failure disrupting settlement, "
            "(3) adversary-triggered CRQC attack on a systemically important counterparty."
        ),
    })

    # 3. Correlated crypto-system failure scenario
    crypto_failure_scenario = _boolish(data.get("crypto_failure_scenario_modelled"))
    findings.append({
        "area": "Stress Test Coverage",
        "rule": "Bank of England QC Report 2023",
        "description": "Cryptographic infrastructure failure scenario modelled",
        "status": "GREEN" if crypto_failure_scenario else "AMBER",
        "commentary": (
            "Cryptographic infrastructure failure scenario modelled — BoE guidance addressed."
            if crypto_failure_scenario else
            "No cryptographic infrastructure failure scenario. Bank of England (2023) identified "
            "simultaneous failure of PKI across financial market infrastructure as a systemic risk. "
            "Model scenario: 'CRQCs break RSA in a 48-hour window — which settlement and payment "
            "flows fail and what is the firm's liquidity exposure?'"
        ),
    })

    # 4. Tail risk / extreme value theory applied
    tail_risk = _boolish(data.get("tail_risk_scenarios_included"))
    findings.append({
        "area": "Scenario Methodology",
        "rule": "BCBS 239 / PRA SS1/19",
        "description": "Tail risk / extreme value scenarios (beyond 99th percentile) included",
        "status": "GREEN" if tail_risk else "AMBER",
        "commentary": (
            "Tail risk scenarios included — model captures events beyond standard VaR window."
            if tail_risk else
            "Tail risk scenarios not included. Standard VaR (99%, 10-day) fails to capture extreme "
            "correlated events. Quantum-era scenarios are, by definition, tail events. "
            "Recommend extending to CVaR/Expected Shortfall and including stress-at-infinity scenarios."
        ),
    })

    # 5. Counterparty quantum exposure
    counterparty_quantum = _boolish(data.get("counterparty_quantum_exposure_assessed"))
    findings.append({
        "area": "Counterparty Risk",
        "rule": "FCA SYSC 7 — Counterparty Due Diligence",
        "description": "Largest counterparties' quantum/cryptographic exposure assessed",
        "status": "GREEN" if counterparty_quantum else "AMBER",
        "commentary": (
            "Counterparty quantum exposure assessed — third-party cryptographic risk understood."
            if counterparty_quantum else
            "Counterparty quantum exposure not assessed. If a major counterparty's cryptographic "
            "infrastructure fails first (or is targeted), it creates a cascade through clearing, "
            "settlement, and collateral calls. Include PQC readiness as a counterparty due diligence "
            "question in annual credit reviews."
        ),
    })

    # 6. Sovereign Q-Day risk
    sovereign_risk = _boolish(data.get("sovereign_q_day_risk_assessed"))
    findings.append({
        "area": "Geopolitical Risk",
        "rule": "FCA Country Risk / OFSI",
        "description": "Sovereign Q-Day risk assessed (nation-state CRQC advantage)",
        "status": "GREEN" if sovereign_risk else "AMBER",
        "commentary": (
            "Sovereign Q-Day risk assessed — geopolitical cryptographic threat factored into country risk."
            if sovereign_risk else
            "Sovereign Q-Day risk not assessed. Intelligence assessments (GCHQ/NSA) indicate that "
            "nation-states (China, Russia, US) are in a quantum arms race. A sovereign CRQC achieving "
            "cryptographic advantage could be used to: decrypt competitor intelligence, manipulate "
            "financial markets, or disable adversary payment infrastructure. This is a country risk factor."
        ),
    })

    # 7. Recovery time objective for cryptographic failure
    rto_crypto = _boolish(data.get("rto_set_for_cryptographic_failure"))
    findings.append({
        "area": "Operational Resilience",
        "rule": "FCA PS21/3 — Impact Tolerances",
        "description": "Recovery Time Objective (RTO) set for cryptographic infrastructure failure",
        "status": "GREEN" if rto_crypto else "RED",
        "commentary": (
            "RTO defined for cryptographic failure — impact tolerance established under PS21/3."
            if rto_crypto else
            "No RTO for cryptographic infrastructure failure. Under PS21/3, firms must set impact "
            "tolerances for Important Business Services. If the cryptographic layer protecting payment "
            "flows or custody records fails, what is the maximum tolerable downtime? Define, test, and "
            "document this impact tolerance explicitly."
        ),
    })

    # 8. AI-augmented scenario generation
    ai_scenarios = _boolish(data.get("ai_augmented_scenarios_used"))
    findings.append({
        "area": "Scenario Methodology",
        "rule": "BCBS 239",
        "description": "AI-augmented scenario generation used (beyond historical dataset)",
        "status": "GREEN" if ai_scenarios else "AMBER",
        "commentary": (
            "AI-augmented scenario generation in use — scenario coverage extends beyond historical data."
            if ai_scenarios else
            "AI-augmented scenario generation not in use. Quantum-era stress scenarios have no historical "
            "precedent — purely backward-looking models cannot capture them. AI generative modelling "
            "(e.g., using large language models + diffusion models for scenario synthesis) produces "
            "plausible correlated macro scenarios that historical data cannot surface."
        ),
    })

    return findings


def build_report(data: dict, findings: list, client_name: str, intel: dict = None) -> Document:
    doc = start_document("Quantum-Enhanced Portfolio Risk Stress Test", data, client_name)
    counts = rag_counts(findings)

    doc.add_heading("2. Executive Summary", level=1)
    doc.add_paragraph(
        f"Quantum-enhanced risk stress test for {data.get('firm_name', client_name)}. "
        f"{len(findings)} stress framework controls assessed: "
        f"{counts['GREEN']} PASS | {counts['AMBER']} ATTENTION | {counts['RED']} FAIL. "
        f"This report extends classical VaR/stress testing by adding quantum-era risk scenarios: "
        f"cryptographic infrastructure failure, payment system disruption on Q-Day, "
        f"sovereign CRQC advantage scenarios, and correlated counterparty cascade risk."
    )
    risk_model = data.get("risk_model", "VaR")
    asset_classes = data.get("asset_classes", "not specified")
    portfolio_regions = data.get("portfolio_regions", "not specified")
    doc.add_paragraph(
        f"Portfolio scope: {asset_classes} | Regions: {portfolio_regions} | "
        f"Current risk model: {risk_model}."
    )
    if counts["RED"]:
        doc.add_paragraph(
            f"CRITICAL: {counts['RED']} stress framework gap(s) identified — quantum-era scenarios "
            f"are unmodelled, leaving material tail risk undisclosed to the board and regulators."
        ).runs[0].font.bold = True

    add_firm_profile(doc, data, client_name)

    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Stress Test Governance"],
        "3. Stress Test Governance & Recency",
        3,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Stress Test Coverage"],
        "4. Quantum Scenario Coverage Assessment",
        4,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Scenario Methodology"],
        "5. Scenario Methodology (Tail Risk & AI Augmentation)",
        5,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Counterparty Risk"],
        "6. Counterparty Quantum Exposure",
        6,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Geopolitical Risk"],
        "7. Sovereign Q-Day & Geopolitical Risk",
        7,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Operational Resilience"],
        "8. Cryptographic Operational Resilience (PS21/3)",
        8,
    )
    add_summary_table(doc, findings, 9)
    add_remediation_table(doc, findings, 10)
    add_intel_section(doc, intel, 11)

    country = data.get("country", "") or data.get("jurisdiction", "")
    regional_refs = regional_regulatory_refs(data.get("region", "") or country)
    add_regulatory_refs(doc, [
        ("FCA Stress Testing Programme", "https://www.fca.org.uk/firms/stress-testing"),
        ("PRA Supervisory Statement SS1/19", "Internal Liquidity Adequacy Assessment Process (ILAAP)"),
        ("BCBS 239", "Principles for effective risk data aggregation and risk reporting"),
        ("Bank of England — QC Financial Stability (2023)",
         "https://www.bankofengland.co.uk/financial-stability-paper/2023/financial-stability-implications-of-quantum-computing"),
        ("FCA PS21/3", "Operational resilience — severe but plausible scenarios and impact tolerances"),
        ("DORA Article 24", "TLPT requirements for digital operational resilience testing"),
    ] + regional_refs, 12, region=data.get("region"))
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
