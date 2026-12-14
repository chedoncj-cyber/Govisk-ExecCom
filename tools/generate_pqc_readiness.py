"""
Post-Quantum Cryptography (PQC) Readiness Assessment
Assesses whether a firm's cryptographic infrastructure is prepared for the
quantum computing threat and aligned with NCSC/NIST PQC migration guidance.

Regulatory basis:
  - NCSC PQC Migration Guidance (2024)
  - NIST FIPS 203 (ML-KEM / CRYSTALS-Kyber)
  - NIST FIPS 204 (ML-DSA / CRYSTALS-Dilithium)
  - NIST FIPS 205 (SLH-DSA / SPHINCS+)
  - FCA PS21/3 — Operational Resilience (cryptographic controls)
  - DORA Article 5 — ICT Risk Management (encryption standards)
  - UK GDPR Article 32 — Appropriate technical security measures

Usage: python tools/generate_pqc_readiness.py --client "<client_name>" [--no-scan]
"""

import argparse
from datetime import datetime, date
from dotenv import load_dotenv
from report_base import *
from regional_routing import detect_region, regional_regulatory_refs

load_dotenv()
REPORT_TYPE = "pqc_readiness"
PREFIX = "pqc"


def _boolish(val) -> bool | None:
    if val is None:
        return None
    if isinstance(val, bool):
        return val
    return str(val).lower() in ("true", "yes", "1")


def score_checks(data: dict) -> list:
    findings = []

    # 1. Cryptographic inventory
    inventory = _boolish(data.get("cryptographic_inventory_exists"))
    findings.append({
        "area": "Cryptographic Inventory",
        "rule": "NCSC PQC Guidance 2024",
        "description": "Cryptographic inventory / asset register in place",
        "status": "GREEN" if inventory else "RED",
        "commentary": (
            "Cryptographic inventory documented — baseline established for migration planning."
            if inventory else
            "No cryptographic inventory. NCSC guidance requires firms to catalogue all cryptographic algorithms, "
            "key lengths, and use cases before planning a PQC migration. Without this, migration scope is unknown."
        ),
    })

    # 2. RSA in use — vulnerable to Shor's algorithm
    rsa_in_use = _boolish(data.get("rsa_in_use"))
    if rsa_in_use:
        findings.append({
            "area": "Vulnerable Algorithms",
            "rule": "NIST FIPS 203/204",
            "description": "RSA key exchange / signatures in use",
            "status": "RED",
            "commentary": (
                "RSA detected. RSA is broken by Shor's algorithm on a cryptographically relevant quantum computer (CRQC). "
                "All RSA-based TLS, certificate signing, and key exchange must migrate to ML-KEM (FIPS 203) for "
                "key encapsulation and ML-DSA (FIPS 204) for signatures."
            ),
        })
    else:
        findings.append({
            "area": "Vulnerable Algorithms",
            "rule": "NIST FIPS 203/204",
            "description": "RSA key exchange / signatures in use",
            "status": "GREEN" if rsa_in_use is False else "AMBER",
            "commentary": "RSA not identified in use." if rsa_in_use is False else "RSA usage status not confirmed — inventory required.",
        })

    # 3. ECC in use — also vulnerable to Shor's algorithm
    ecc_in_use = _boolish(data.get("ecc_in_use"))
    if ecc_in_use:
        findings.append({
            "area": "Vulnerable Algorithms",
            "rule": "NIST FIPS 203/204",
            "description": "ECC (ECDH / ECDSA) in use",
            "status": "RED",
            "commentary": (
                "ECC detected. Elliptic-curve cryptography (ECDH key exchange, ECDSA signatures) is broken by Shor's "
                "algorithm. Must migrate to ML-KEM (key exchange) and ML-DSA or SLH-DSA (FIPS 204/205) for signatures."
            ),
        })
    else:
        findings.append({
            "area": "Vulnerable Algorithms",
            "rule": "NIST FIPS 203/204",
            "description": "ECC (ECDH / ECDSA) in use",
            "status": "GREEN" if ecc_in_use is False else "AMBER",
            "commentary": "ECC not identified in use." if ecc_in_use is False else "ECC usage status not confirmed.",
        })

    # 4. NIST PQC standards adopted
    nist_adopted = _boolish(data.get("nist_pqc_standards_adopted"))
    findings.append({
        "area": "PQC Migration",
        "rule": "NIST FIPS 203/204/205",
        "description": "NIST PQC standards (ML-KEM, ML-DSA, SLH-DSA) adopted",
        "status": "GREEN" if nist_adopted else "RED",
        "commentary": (
            "NIST PQC standards adopted — firm is on the quantum-safe migration path."
            if nist_adopted else
            "NIST PQC standards NOT yet adopted. NIST finalised FIPS 203, 204, and 205 in August 2024. "
            "These are the mandated replacements for RSA and ECC. Adoption should begin immediately for "
            "long-lived data and high-value key exchange."
        ),
    })

    # 5. PQC migration plan
    migration_plan = _boolish(data.get("pqc_migration_plan_exists"))
    findings.append({
        "area": "PQC Migration",
        "rule": "NCSC PQC Guidance 2024",
        "description": "Formal PQC migration plan approved by board / CISO",
        "status": "GREEN" if migration_plan else "AMBER",
        "commentary": (
            "PQC migration plan in place and approved."
            if migration_plan else
            "No formal PQC migration plan. NCSC recommends firms have a board-approved cryptographic "
            "migration roadmap with prioritised milestones by 2025–2026 targeting full migration by 2030."
        ),
    })

    # 6. Crypto agility
    crypto_agile = _boolish(data.get("crypto_agility_framework"))
    findings.append({
        "area": "PQC Migration",
        "rule": "NCSC PQC Guidance 2024",
        "description": "Cryptographic agility framework implemented",
        "status": "GREEN" if crypto_agile else "AMBER",
        "commentary": (
            "Cryptographic agility framework in place — algorithms can be swapped without full system rearchitecture."
            if crypto_agile else
            "No cryptographic agility framework. Without crypto agility, migrating individual algorithms requires "
            "rebuilding entire systems. Agility (abstraction layers, algorithm-independent APIs) reduces future migration cost."
        ),
    })

    # 7. Harvest-now-decrypt-later risk assessment
    hndl_assessed = _boolish(data.get("harvest_now_decrypt_later_assessed"))
    findings.append({
        "area": "Data at Risk",
        "rule": "UK GDPR Art.32 / NCSC",
        "description": "Harvest-now-decrypt-later (HNDL) data exposure assessed",
        "status": "GREEN" if hndl_assessed else "RED",
        "commentary": (
            "HNDL risk assessed — long-lived sensitive data has been prioritised for immediate PQC protection."
            if hndl_assessed else
            "HNDL risk NOT assessed. Nation-state adversaries are already harvesting encrypted data today "
            "to decrypt once a CRQC is available (~2030–2035). Data classified as sensitive for 10+ years "
            "must be re-encrypted with PQC standards NOW."
        ),
    })

    # 8. Long-lived sensitive data
    long_lived = _boolish(data.get("long_lived_sensitive_data_exists"))
    if long_lived:
        findings.append({
            "area": "Data at Risk",
            "rule": "UK GDPR Art.32 / NCSC",
            "description": "Long-lived sensitive data (10+ years confidentiality) exists",
            "status": "AMBER",
            "commentary": (
                "Long-lived sensitive data identified. This data is at highest HNDL risk and should be "
                "first-priority targets for PQC re-encryption. Include client PII, AML records, "
                "cryptographic key material, and long-term contracts."
            ),
        })

    # 9. Vendor PQC roadmap confirmed
    vendor_pqc = _boolish(data.get("vendor_pqc_roadmap_confirmed"))
    findings.append({
        "area": "Third-Party & Vendor",
        "rule": "DORA Art.5 / NCSC",
        "description": "Critical vendors have confirmed PQC migration roadmaps",
        "status": "GREEN" if vendor_pqc else "AMBER",
        "commentary": (
            "Critical vendors have confirmed PQC roadmaps — third-party supply chain on migration path."
            if vendor_pqc else
            "Vendor PQC roadmaps not confirmed. HSM providers, TLS vendors, cloud platforms, and PKI "
            "infrastructure must all support NIST PQC algorithms. Request roadmaps from critical vendors "
            "and include PQC requirements in new contracts."
        ),
    })

    # 10. HSM PQC support
    hsm_pqc = _boolish(data.get("hsm_supports_pqc"))
    findings.append({
        "area": "Third-Party & Vendor",
        "rule": "NIST FIPS 203/204",
        "description": "Hardware Security Modules (HSMs) support NIST PQC algorithms",
        "status": "GREEN" if hsm_pqc else "RED",
        "commentary": (
            "HSMs confirmed as PQC-capable — key management infrastructure is quantum-safe."
            if hsm_pqc else
            "HSMs do not support NIST PQC algorithms. Most HSMs require firmware upgrades or hardware "
            "replacement to support ML-KEM/ML-DSA. This is typically the longest-lead item in PQC migration. "
            "Raise with HSM vendor immediately."
        ),
    })

    return findings


def build_report(data: dict, findings: list, client_name: str, intel: dict = None) -> Document:
    doc = start_document("Post-Quantum Cryptography Readiness Assessment", data, client_name)
    counts = rag_counts(findings)

    doc.add_heading("2. Executive Summary", level=1)
    doc.add_paragraph(
        f"Post-Quantum Cryptography (PQC) readiness assessment for "
        f"{data.get('firm_name', client_name)}. "
        f"{len(findings)} controls assessed: "
        f"{counts['GREEN']} PASS | {counts['AMBER']} ATTENTION | {counts['RED']} FAIL. "
        f"Quantum computers running Shor's algorithm will break RSA and ECC at scale. "
        f"NIST published FIPS 203, 204, and 205 (ML-KEM, ML-DSA, SLH-DSA) in August 2024 "
        f"as the mandatory replacement standards. The UK Government (NCSC) expects financial "
        f"institutions to begin migration now, with full migration targeted by 2030–2035."
    )
    if counts["RED"]:
        doc.add_paragraph(
            f"CRITICAL: {counts['RED']} PQC control failure(s) identified. "
            f"Vulnerable cryptographic algorithms and unassessed HNDL exposure require immediate action."
        ).runs[0].font.bold = True

    add_firm_profile(doc, data, client_name)

    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Cryptographic Inventory"],
        "3. Cryptographic Inventory & Asset Register",
        3,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Vulnerable Algorithms"],
        "4. Vulnerable Algorithm Assessment (Shor's Algorithm Exposure)",
        4,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "PQC Migration"],
        "5. NIST PQC Migration Readiness",
        5,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Data at Risk"],
        "6. Harvest-Now-Decrypt-Later (HNDL) Data Exposure",
        6,
    )
    add_findings_table(
        doc,
        [f for f in findings if f["area"] == "Third-Party & Vendor"],
        "7. Vendor & HSM PQC Readiness",
        7,
    )
    add_summary_table(doc, findings, 8)
    add_remediation_table(doc, findings, 9)
    add_intel_section(doc, intel, 10)

    country = data.get("country", "") or data.get("jurisdiction", "")
    regional_refs = regional_regulatory_refs(data.get("region", "") or country)
    add_regulatory_refs(doc, [
        ("NCSC PQC Migration Guidance (2024)", "https://www.ncsc.gov.uk/collection/post-quantum-cryptography"),
        ("NIST FIPS 203 (ML-KEM)", "https://csrc.nist.gov/pubs/fips/203/final — Key encapsulation mechanism replacing ECDH"),
        ("NIST FIPS 204 (ML-DSA)", "https://csrc.nist.gov/pubs/fips/204/final — Digital signatures replacing ECDSA/RSA"),
        ("NIST FIPS 205 (SLH-DSA)", "https://csrc.nist.gov/pubs/fips/205/final — Stateless hash-based signatures"),
        ("FCA PS21/3", "Operational resilience — cryptographic controls as critical operational dependencies"),
        ("DORA Article 5", "ICT risk management framework — encryption standards and key management"),
        ("UK GDPR Article 32", "Appropriate technical measures including encryption — applies to long-lived personal data"),
    ] + regional_refs, 11, region=data.get("region"))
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
