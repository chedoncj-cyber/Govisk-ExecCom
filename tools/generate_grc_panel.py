"""
Universal GRC Panel Report Generator
Handles all 18 GRC dashboard panel report types. Reads _report_type from input JSON.
Fetches live regional regulatory body standards via Perplexity.
Usage: python tools/generate_grc_panel.py --client "<client_name>" [--no-scan]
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
    load_client_data, start_document, add_firm_profile,
    add_findings_table, add_summary_table, add_remediation_table,
    add_intel_section, add_regulatory_refs,
    run_perplexity_scan, reg_id_label,
)

REPORT_TYPE = "grc_panel"

# ── KPI/KRI definitions per panel type ───────────────────────────────────────
# kpis: {field_id: {label, target, unit, lower_better}}  — higher=GREEN unless lower_better=True
# kris: {field_id: {label, unit, threshold}}             — 0=GREEN, >0=AMBER, >threshold=RED
# flags: {field_id: {label, good_values, bad_values}}    — good→GREEN, bad→RED, else AMBER
PANEL_CONFIG = {
    "gc_policy_governance": {
        "label": "Policy Governance",
        "category": "Governance & Control Operations",
        "standards": ["COSO ERM", "ISO 31000", "ISO 37301", "FCA SYSC", "NIST CSF"],
        "kpis": {
            "policy_total":           {"label": "Total Active Policies",        "target": 25,  "unit": "", "lower_better": False},
            "policy_current_pct":     {"label": "Policies Current / Reviewed",  "target": 90,  "unit": "%", "lower_better": False},
            "policy_attestation_rate":{"label": "Staff Attestation Rate",        "target": 85,  "unit": "%", "lower_better": False},
        },
        "kris": {
            "policy_gaps_count":      {"label": "Policy Gaps Identified",        "unit": "gaps",       "threshold": 3},
            "policy_exceptions_open": {"label": "Open Policy Exceptions",         "unit": "exceptions", "threshold": 2},
            "kri_overdue_reviews":    {"label": "Overdue Policy Reviews",         "unit": "policies",   "threshold": 2},
        },
        "flags": {
            "policy_board_approved":  {"label": "Board-Approved Policies",  "good": ["Yes"],         "bad": ["No"]},
        },
        "notes_field": "policy_notes",
    },
    "gc_risk_operations": {
        "label": "Risk Operations",
        "category": "Governance & Control Operations",
        "standards": ["COSO ERM", "ISO 31000", "NIST RMF", "FCA SYSC 7"],
        "kpis": {
            "risk_register_total":           {"label": "Risk Register Items",          "target": 50, "unit": "", "lower_better": False},
            "risk_treatment_completion_pct": {"label": "Treatment Plan Completion",    "target": 80, "unit": "%", "lower_better": False},
            "kri_total":                     {"label": "KRIs Monitored",               "target": 10, "unit": "", "lower_better": False},
        },
        "kris": {
            "kri_red":               {"label": "KRIs at Red / Breach",        "unit": "KRIs",    "threshold": 0},
            "risk_appetite_breaches":{"label": "Risk Appetite Breaches",      "unit": "breaches","threshold": 0},
            "risk_open_items":       {"label": "Open / Unresolved Risks",     "unit": "items",   "threshold": 10},
            "kri_amber":             {"label": "KRIs at Amber",               "unit": "KRIs",    "threshold": 5},
        },
        "flags": {
            "risk_appetite_defined": {"label": "Risk Appetite Defined",       "good": ["Yes"], "bad": ["No"]},
        },
        "notes_field": "risk_ops_notes",
    },
    "gc_incident_oversight": {
        "label": "Incident Oversight",
        "category": "Governance & Control Operations",
        "standards": ["FCA SYSC", "ISO 22301", "DORA Art.19", "NIST CSF", "FCA SUP 15"],
        "kpis": {
            "incident_total":    {"label": "Total Incidents in Period",   "target": 0,  "unit": "", "lower_better": True},
            "incident_mttr_days":{"label": "Mean Time to Resolve (days)", "target": 5,  "unit": " days", "lower_better": True},
        },
        "kris": {
            "incident_critical":    {"label": "Critical / High Incidents",  "unit": "incidents", "threshold": 0},
            "kri_overdue_incidents":{"label": "Overdue Open Incidents",     "unit": "incidents", "threshold": 0},
        },
        "flags": {
            "regulator_notified":        {"label": "Regulator Notified",        "good": ["Yes", "N/A"], "bad": ["No"]},
            "rca_completed":             {"label": "Root Cause Analysis Done",  "good": ["Yes"],         "bad": ["No"]},
            "lessons_learned_documented":{"label": "Lessons Learned Documented","good": ["Yes"],         "bad": ["No"]},
        },
        "notes_field": "incident_notes",
    },
    "gc_risk_intelligence": {
        "label": "Risk Intelligence",
        "category": "Governance & Control Operations",
        "standards": ["FCA Handbook", "FATF", "ISO 31000", "NIST CSF"],
        "kpis": {
            "intel_feeds_monitored":     {"label": "Intelligence Feeds Monitored",  "target": 10, "unit": "", "lower_better": False},
            "intel_reports_produced":    {"label": "Intelligence Reports Produced", "target": 4,  "unit": "", "lower_better": False},
            "regulatory_changes_tracked":{"label": "Regulatory Changes Tracked",    "target": 8,  "unit": "", "lower_better": False},
            "intel_coverage_pct":        {"label": "Intelligence Coverage",         "target": 90, "unit": "%", "lower_better": False},
        },
        "kris": {
            "kri_missed_reg_updates":   {"label": "Missed Regulatory Updates",    "unit": "updates", "threshold": 0},
            "emerging_risks_identified":{"label": "Emerging Risks Identified",    "unit": "risks",   "threshold": 5},
        },
        "flags": {
            "horizon_scanning_active": {"label": "Horizon Scanning Active", "good": ["Yes"], "bad": ["No"]},
        },
        "notes_field": "intel_notes",
    },
    "gc_control_monitoring": {
        "label": "Control Monitoring",
        "category": "Governance & Control Operations",
        "standards": ["COSO IC-IF", "ISO 27001", "NIST CSF", "SOC 2"],
        "kpis": {
            "controls_total":        {"label": "Total Controls in Inventory", "target": 100, "unit": "", "lower_better": False},
            "controls_effective_pct":{"label": "Controls Effective",          "target": 85,  "unit": "%", "lower_better": False},
            "controls_tested_pct":   {"label": "Controls Tested This Period", "target": 75,  "unit": "%", "lower_better": False},
        },
        "kris": {
            "controls_failed":          {"label": "Failed Controls",             "unit": "controls", "threshold": 0},
            "controls_critical_failed": {"label": "Critical Controls Failed",    "unit": "controls", "threshold": 0},
            "controls_overdue_testing": {"label": "Controls Overdue Testing",    "unit": "controls", "threshold": 5},
            "remediation_actions_open": {"label": "Open Remediation Actions",    "unit": "actions",  "threshold": 10},
        },
        "flags": {},
        "notes_field": "control_monitoring_notes",
    },
    "gc_control_automation": {
        "label": "Control Automation",
        "category": "Governance & Control Operations",
        "standards": ["COSO IC-IF", "NIST CSF", "SOC 2", "DORA Art.6"],
        "kpis": {
            "controls_automated_pct":   {"label": "Controls Automated",             "target": 40, "unit": "%", "lower_better": False},
            "automation_implemented_ytd":{"label": "Controls Automated YTD",        "target": 5,  "unit": "", "lower_better": False},
            "automation_planned_pipeline":{"label": "Controls in Automation Pipeline","target": 10, "unit": "", "lower_better": False},
        },
        "kris": {
            "controls_manual_high_risk":{"label": "Manual High-Risk Controls",     "unit": "controls", "threshold": 5},
            "kri_unautomated_critical": {"label": "Critical Controls Not Automated","unit": "controls", "threshold": 0},
        },
        "flags": {
            "automation_project_on_track":{"label": "Automation Programme On Track","good": ["Yes"],         "bad": ["No", "At Risk"]},
            "grc_tool_integrated":        {"label": "GRC Tool Integration Active",  "good": ["Yes", "Partial"],"bad": ["No"]},
        },
        "notes_field": "automation_notes",
    },
    "idr_access_governance": {
        "label": "Access Governance",
        "category": "Identity, Data & Third-Party Risk",
        "standards": ["ISO 27001 A.9", "NIST AC", "GDPR Art.25", "FCA SYSC", "SOX"],
        "kpis": {
            "access_reviews_completed_pct":{"label": "Access Reviews Completed",   "target": 90,  "unit": "%", "lower_better": False},
            "recertification_rate_pct":    {"label": "Recertification Rate",        "target": 95,  "unit": "%", "lower_better": False},
        },
        "kris": {
            "orphaned_accounts":          {"label": "Orphaned Accounts",            "unit": "accounts", "threshold": 0},
            "sod_conflicts_open":         {"label": "Open SoD Conflicts",           "unit": "conflicts","threshold": 0},
            "kri_overdue_access_reviews": {"label": "Overdue Access Reviews",       "unit": "reviews",  "threshold": 0},
        },
        "flags": {
            "access_provisioning_process":{"label": "Formal Provisioning Process", "good": ["Yes"], "bad": ["No"]},
        },
        "notes_field": "access_gov_notes",
    },
    "idr_privileged_oversight": {
        "label": "Privileged Access Management",
        "category": "Identity, Data & Third-Party Risk",
        "standards": ["ISO 27001 A.9.4", "NIST AC-6", "CIS Control 5", "DORA Art.9", "PCI DSS 7"],
        "kpis": {
            "pam_coverage_pct":    {"label": "PAM Coverage",                   "target": 90,  "unit": "%", "lower_better": False},
            "mfa_privileged_pct":  {"label": "MFA on Privileged Accounts",     "target": 100, "unit": "%", "lower_better": False},
            "session_recording_pct":{"label": "Session Recording Coverage",    "target": 80,  "unit": "%", "lower_better": False},
        },
        "kris": {
            "kri_unmanaged_privileged":{"label": "Unmanaged Privileged Accounts","unit": "accounts", "threshold": 0},
        },
        "flags": {
            "pam_tool_deployed":    {"label": "PAM Tool Deployed",           "good": ["Yes", "Partial"], "bad": ["No"]},
            "just_in_time_access":  {"label": "Just-In-Time Access Enabled", "good": ["Yes"],            "bad": ["No"]},
        },
        "notes_field": "pam_notes",
    },
    "idr_third_party_risk": {
        "label": "Third-Party Risk Management",
        "category": "Identity, Data & Third-Party Risk",
        "standards": ["ISO 27036", "FCA PS26/2", "EBA GL/2019/02", "DORA Art.28", "NIST SR"],
        "kpis": {
            "vendors_assessed_pct":    {"label": "Vendors Assessed",          "target": 85, "unit": "%", "lower_better": False},
            "contract_compliance_pct": {"label": "Contract Compliance",       "target": 90, "unit": "%", "lower_better": False},
        },
        "kris": {
            "high_risk_vendors":        {"label": "High-Risk Vendors",        "unit": "vendors",   "threshold": 3},
            "kri_unassessed_critical":  {"label": "Unassessed Critical Vendors","unit": "vendors", "threshold": 0},
            "vendor_assessments_overdue":{"label": "Overdue Vendor Assessments","unit": "assessments","threshold": 2},
        },
        "flags": {
            "fourth_party_risk_considered":{"label": "Fourth-Party Risk Mapped","good": ["Yes", "Partial"],"bad": ["No"]},
        },
        "notes_field": "tprm_notes",
    },
    "idr_operational_risk": {
        "label": "Operational Risk",
        "category": "Identity, Data & Third-Party Risk",
        "standards": ["Basel III Pillar 2", "FCA PS21/3", "ISO 22301", "DORA Art.11", "BIS BCBS 239"],
        "kpis": {
            "operational_risk_events":{"label": "Operational Risk Events",    "target": 0, "unit": "", "lower_better": True},
            "loss_events_total":       {"label": "Loss Events",               "target": 0, "unit": "", "lower_better": True},
        },
        "kris": {},
        "flags": {
            "rto_compliance":         {"label": "RTO Compliance Met",         "good": ["Yes"],       "bad": ["No", "Not Tested"]},
            "rpo_compliance":         {"label": "RPO Compliance Met",         "good": ["Yes"],       "bad": ["No", "Not Tested"]},
            "kri_bcp_testing_overdue":{"label": "BCP/DR Testing Up To Date",  "good": ["No"],        "bad": ["Yes"]},
        },
        "notes_field": "ops_risk_notes",
    },
    "idr_data_governance": {
        "label": "Data Governance",
        "category": "Identity, Data & Third-Party Risk",
        "standards": ["GDPR Art.5/13/37", "ISO 27701", "NIST PR.DS", "FCA SYSC", "UK GDPR"],
        "kpis": {
            "data_classified_pct":          {"label": "Data Classified",             "target": 85, "unit": "%", "lower_better": False},
            "data_retention_compliance_pct":{"label": "Retention Policy Compliance", "target": 90, "unit": "%", "lower_better": False},
            "data_quality_score":           {"label": "Data Quality Score",          "target": 8,  "unit": "/10","lower_better": False},
        },
        "kris": {
            "gdpr_incidents":          {"label": "GDPR / Privacy Incidents",    "unit": "incidents", "threshold": 0},
            "kri_unclassified_sensitive":{"label": "Unclassified Sensitive Data","unit": "datasets", "threshold": 0},
        },
        "flags": {
            "dpo_appointed":            {"label": "DPO / Privacy Officer Appointed","good": ["Yes", "N/A"], "bad": ["No"]},
            "data_breach_response_plan":{"label": "Data Breach Response Plan",      "good": ["Yes"],        "bad": ["No"]},
        },
        "notes_field": "data_gov_notes",
    },
    "idr_regulatory_risk": {
        "label": "Regulatory Risk",
        "category": "Identity, Data & Third-Party Risk",
        "standards": ["FCA Handbook", "EBA CRD V", "BCBS 239", "FATF Recommendations"],
        "kpis": {
            "regulatory_obligations_tracked":{"label": "Regulatory Obligations Tracked",   "target": 50, "unit": "", "lower_better": False},
            "reg_change_implementation_pct": {"label": "Reg Change Implementation Rate",   "target": 90, "unit": "%", "lower_better": False},
        },
        "kris": {
            "compliance_gaps_total":    {"label": "Open Compliance Gaps",       "unit": "gaps",      "threshold": 2},
            "enforcement_actions_open": {"label": "Open Enforcement Actions",   "unit": "actions",   "threshold": 0},
            "kri_missed_deadlines":     {"label": "Missed Regulatory Deadlines","unit": "deadlines", "threshold": 0},
            "fines_ytd":                {"label": "Regulatory Fines YTD",       "unit": "GBP",       "threshold": 0},
        },
        "flags": {
            "regulatory_horizon_scanning":{"label": "Horizon Scanning Active", "good": ["Yes"], "bad": ["No"]},
        },
        "notes_field": "reg_risk_notes",
    },
    "grc_enterprise_risk": {
        "label": "Enterprise Risk Management",
        "category": "Governance, Risk & Compliance",
        "standards": ["COSO ERM 2017", "ISO 31000", "Basel III", "FCA ICARA", "NIST RMF"],
        "kpis": {
            "enterprise_risks_total":        {"label": "Enterprise Risk Register Items","target": 30, "unit": "", "lower_better": False},
            "risk_appetite_compliance_pct":  {"label": "Risk Appetite Compliance",      "target": 90, "unit": "%", "lower_better": False},
            "risk_treatment_completion_pct": {"label": "Risk Treatment Completion",     "target": 80, "unit": "%", "lower_better": False},
        },
        "kris": {
            "kri_unowned_strategic_risks":{"label": "Unowned Strategic Risks",   "unit": "risks",   "threshold": 0},
        },
        "flags": {
            "residual_risk_rating":        {"label": "Avg Residual Risk Rating",  "good": ["Low"],           "bad": ["Critical", "High"]},
            "board_risk_committee_active": {"label": "Board Risk Committee Active","good": ["Yes"],           "bad": ["No"]},
        },
        "notes_field": "erm_notes",
    },
    "grc_compliance_mgmt": {
        "label": "Compliance Management",
        "category": "Governance, Risk & Compliance",
        "standards": ["FCA SYSC 6", "ISO 37301", "ACFE", "Sarbanes-Oxley", "MiFID II Art.16"],
        "kpis": {
            "compliance_obligations_total":{"label": "Compliance Obligations Tracked","target": 60, "unit": "", "lower_better": False},
            "compliance_training_pct":    {"label": "Compliance Training Completion", "target": 90, "unit": "%", "lower_better": False},
        },
        "kris": {
            "compliance_gaps_total":       {"label": "Open Compliance Gaps",        "unit": "gaps",    "threshold": 2},
            "pending_enforcement_actions": {"label": "Pending Enforcement Actions", "unit": "actions", "threshold": 0},
            "fines_ytd":                   {"label": "Regulatory Fines YTD",        "unit": "GBP",     "threshold": 0},
        },
        "flags": {
            "compliance_monitoring_active": {"label": "Ongoing Compliance Monitoring","good": ["Yes", "Partial"],"bad": ["No"]},
            "compliance_officer_appointed": {"label": "Compliance Officer Appointed", "good": ["Yes"],           "bad": ["No"]},
        },
        "notes_field": "compliance_notes",
    },
    "grc_policy_management": {
        "label": "Policy Management",
        "category": "Governance, Risk & Compliance",
        "standards": ["ISO 37301", "FCA SYSC", "COSO IC-IF", "NIST SP 800-53", "ISO 9001"],
        "kpis": {
            "policies_total":            {"label": "Total Policies in Library",    "target": 40,  "unit": "", "lower_better": False},
            "policies_current_pct":      {"label": "Policies Current",             "target": 90,  "unit": "%", "lower_better": False},
            "policy_owner_assigned_pct": {"label": "Policies with Named Owners",   "target": 100, "unit": "%", "lower_better": False},
        },
        "kris": {
            "policy_review_backlog":       {"label": "Policy Review Backlog",      "unit": "policies", "threshold": 3},
            "policy_exceptions_open":      {"label": "Open Policy Exceptions",     "unit": "exceptions","threshold": 2},
            "kri_outdated_critical_policies":{"label": "Outdated Critical Policies","unit": "policies", "threshold": 0},
        },
        "flags": {
            "policy_library_tool":{"label": "Policy Management Tool Active","good": ["Yes"],"bad": ["No"]},
        },
        "notes_field": "policy_mgmt_notes",
    },
    "grc_third_party_oversight": {
        "label": "Third-Party Oversight",
        "category": "Governance, Risk & Compliance",
        "standards": ["FCA PS26/2", "EBA GL/2019/02", "DORA Art.28-44", "ISO 27036", "NIST SP 800-161"],
        "kpis": {
            "critical_suppliers_monitored":   {"label": "Critical Suppliers Monitored",   "target": 15, "unit": "", "lower_better": False},
            "supplier_risk_assessments_pct":  {"label": "Supplier Assessments Complete",  "target": 90, "unit": "%", "lower_better": False},
        },
        "kris": {
            "fourth_party_risks_identified":  {"label": "Fourth-Party Risks Identified",  "unit": "risks",     "threshold": 3},
            "kri_unmonitored_critical":       {"label": "Unmonitored Critical Suppliers",  "unit": "suppliers", "threshold": 0},
        },
        "flags": {
            "outsourcing_register_current":  {"label": "Outsourcing Register Current",    "good": ["Yes"],         "bad": ["No"]},
            "exit_plans_documented":         {"label": "Exit Plans Documented",           "good": ["Yes", "Partial"],"bad": ["No"]},
            "concentration_risk_assessed":   {"label": "Concentration Risk Assessed",     "good": ["Yes"],          "bad": ["No"]},
        },
        "notes_field": "tpo_notes",
    },
    "grc_awareness_training": {
        "label": "Security Awareness & Training",
        "category": "Governance, Risk & Compliance",
        "standards": ["FCA SYSC 5", "NIST AT-2", "ISO 27001 A.7.2.2", "GDPR Art.39", "CBEST"],
        "kpis": {
            "training_completion_pct":    {"label": "Training Completion Rate",        "target": 95,  "unit": "%", "lower_better": False},
            "phishing_test_pass_rate_pct":{"label": "Phishing Simulation Pass Rate",   "target": 90,  "unit": "%", "lower_better": False},
            "awareness_campaigns_ytd":    {"label": "Awareness Campaigns YTD",         "target": 4,   "unit": "", "lower_better": False},
            "high_risk_role_completion_pct":{"label": "High-Risk Role Completion",     "target": 100, "unit": "%", "lower_better": False},
        },
        "kris": {
            "mandatory_training_overdue":  {"label": "Mandatory Training Overdue",    "unit": "staff",   "threshold": 0},
            "kri_low_completion_critical": {"label": "Critical Roles Below Threshold","unit": "roles",   "threshold": 0},
        },
        "flags": {
            "training_platform_active":{"label": "LMS / Training Platform Active","good": ["Yes"],"bad": ["No"]},
        },
        "notes_field": "training_notes",
    },
    "grc_executive_reporting": {
        "label": "Executive Reporting",
        "category": "Governance, Risk & Compliance",
        "standards": ["FCA SYSC 4", "COSO ERM", "ISO 31000", "SM&CR Senior Function", "FCA MAR"],
        "kpis": {
            "board_reports_on_time_pct": {"label": "Board Reports On-Time",    "target": 100, "unit": "%", "lower_better": False},
            "dashboard_accuracy_pct":    {"label": "Dashboard / MI Accuracy",  "target": 95,  "unit": "%", "lower_better": False},
        },
        "kris": {
            "kri_late_board_reports":{"label": "Late Board Reports",           "unit": "reports", "threshold": 0},
        },
        "flags": {
            "kri_kpi_reporting_cadence_met":{"label": "KPI/KRI Reporting Cadence Met","good": ["Yes"],       "bad": ["No"]},
            "exec_reporting_frequency":     {"label": "Reporting Frequency",          "good": ["Monthly"],   "bad": ["Ad Hoc"]},
        },
        "notes_field": "exec_reporting_notes",
    },
}

# ── Regional regulatory bodies (for Perplexity search context) ───────────────
REGIONAL_BODIES = {
    "United Kingdom":  "FCA (handbook.fca.org.uk), PRA (bankofengland.co.uk/prudential-regulation), Bank of England",
    "Europe":          "EBA (eba.europa.eu), ESMA (esma.europa.eu), ECB SSM (bankingsupervision.europa.eu), DORA",
    "N. America":      "SEC (sec.gov), FINRA (finra.org), Federal Reserve (federalreserve.gov), OCC (occ.gov), CFTC (cftc.gov)",
    "Asia Pacific":    "MAS Singapore (mas.gov.sg), ASIC Australia (asic.gov.au), SFC Hong Kong (sfc.hk), FSA Japan (fsa.go.jp), APRA (apra.gov.au)",
    "Latin America":   "BCB Brazil (bcb.gov.br), CNBV Mexico, CMF Chile (cmfchile.cl), SFC Colombia (superfinanciera.gov.co)",
    "Africa":          "FSCA South Africa (fsca.co.za), CBN Nigeria (cbn.gov.ng), CMA Kenya (cma.or.ke), SARB (resbank.co.za), FSC Mauritius (fscmauritius.org)",
}

# ── Static regulatory references per panel type ───────────────────────────────
PANEL_REG_REFS = {
    "gc_policy_governance": [
        ("FCA SYSC 4.1.1R",   "Adequate governance policies and procedures — senior management responsibility"),
        ("ISO 37301:2021",    "Compliance management system — policy governance requirements"),
        ("COSO ERM 2017",     "Enterprise risk management integrated framework — governance component"),
        ("NIST SP 800-53",    "Policy and procedures control family (PM, PL, PS controls)"),
    ],
    "gc_risk_operations": [
        ("FCA SYSC 7.1",      "Risk management systems — risk appetite, register and treatment plans"),
        ("COSO ERM 2017",     "Component: Risk assessment — identification, analysis, response"),
        ("ISO 31000:2018",    "Risk management guidelines — principles and framework"),
        ("NIST RMF",          "NIST Risk Management Framework — categorise, select, implement, assess"),
    ],
    "gc_incident_oversight": [
        ("FCA SUP 15.3",      "Notification of incidents affecting clients — 72hr regulator notification"),
        ("DORA Art.19-23",    "ICT-related incident management and classification"),
        ("ISO 22301:2019",    "Business continuity management — incident response requirements"),
        ("NIST SP 800-61",    "Computer security incident handling guide"),
    ],
    "gc_risk_intelligence": [
        ("FCA Handbook SYSC 7", "Operational risk — risk intelligence and horizon scanning"),
        ("FATF Guidance 2023",  "Risk-based approach to financial institution risk intelligence"),
        ("ISO 31000:2018",      "Risk assessment — threat and opportunity identification"),
        ("NIST CSF ID.RA",      "Risk assessment — threat, vulnerability and business impact analysis"),
    ],
    "gc_control_monitoring": [
        ("COSO IC-IF 2013",   "Internal control integrated framework — monitoring component"),
        ("ISO 27001:2022 A.5","Information security controls — control testing and effectiveness"),
        ("NIST CSF DE.CM",    "Security continuous monitoring — anomaly and event detection"),
        ("SOC 2 CC7.1",       "Common criteria — monitoring of security events"),
    ],
    "gc_control_automation": [
        ("COSO IC-IF 2013",   "Information technology controls — automated control environment"),
        ("DORA Art.6",        "ICT risk management — automated control mechanisms"),
        ("NIST CSF PR.IP",    "Information protection processes — automated control deployment"),
        ("SOC 2 CC6.6",       "Logical and physical access controls — automated enforcement"),
    ],
    "idr_access_governance": [
        ("ISO 27001:2022 A.9","Access control — user access management, review, and revocation"),
        ("NIST SP 800-53 AC", "Access control family — account management, access enforcement"),
        ("GDPR Art.25",       "Data protection by design and default — access restrictions"),
        ("FCA SYSC 13.6",     "Access management obligations for outsourced functions"),
    ],
    "idr_privileged_oversight": [
        ("ISO 27001 A.9.4",   "Privileged access management — system and application access control"),
        ("NIST SP 800-53 AC-6","Least privilege principle — privileged account management"),
        ("CIS Control 5",     "Account management — privileged account inventory and control"),
        ("DORA Art.9",        "ICT security — privileged account and access management"),
    ],
    "idr_third_party_risk": [
        ("FCA PS26/2",        "Operational resilience — critical third-party (CTP) oversight framework"),
        ("EBA GL/2019/02",    "Outsourcing arrangements — governance and risk management requirements"),
        ("DORA Art.28-44",    "ICT third-party risk management — CTPP oversight and register"),
        ("ISO 27036:2023",    "Information security for supplier relationships"),
    ],
    "idr_operational_risk": [
        ("Basel III Pillar 2","Operational risk management — governance and capital adequacy"),
        ("FCA PS21/3",        "Operational resilience — impact tolerances, BCP/DR testing"),
        ("ISO 22301:2019",    "Business continuity management — BCP, DR and RTO/RPO standards"),
        ("DORA Art.11",       "ICT business continuity management and disaster recovery"),
    ],
    "idr_data_governance": [
        ("UK GDPR / GDPR Art.5","Principles relating to processing of personal data"),
        ("GDPR Art.37",       "Data protection officer — appointment and duties"),
        ("ISO 27701:2019",    "Privacy information management — data governance extensions to ISO 27001"),
        ("FCA SYSC 3.2.20R",  "Data governance and information barriers — record keeping"),
    ],
    "idr_regulatory_risk": [
        ("FCA Handbook DEPP", "Decision Procedure and Penalties manual — enforcement actions"),
        ("EBA/GL/2021/04",    "Internal governance arrangements — regulatory risk management"),
        ("BCBS 239",          "Principles for effective risk data aggregation and reporting"),
        ("FATF Recommendations","40 Recommendations for AML/CFT compliance"),
    ],
    "grc_enterprise_risk": [
        ("COSO ERM 2017",     "Enterprise risk management integrated framework — full model"),
        ("ISO 31000:2018",    "Risk management — principles, framework and process"),
        ("FCA ICARA",         "Internal capital and risk assessment — IFPRU/BIPRU firms"),
        ("Basel III Pillar 2","Supervisory review — ICAAP and enterprise risk management"),
    ],
    "grc_compliance_mgmt": [
        ("FCA SYSC 6",        "Compliance function — organisational requirements and independence"),
        ("ISO 37301:2021",    "Compliance management systems — requirements with guidance"),
        ("ACFE Standards",    "Anti-fraud compliance programme requirements"),
        ("Sarbanes-Oxley S.302/404","CEO/CFO certification and internal control over financial reporting"),
    ],
    "grc_policy_management": [
        ("ISO 37301:2021",    "Compliance management system — policy governance and document control"),
        ("FCA SYSC 4.1",      "General organisational requirements — policies and procedures"),
        ("COSO IC-IF 2013",   "Control environment component — policies and standards"),
        ("NIST SP 800-53 PM", "Program management — policy and procedures control family"),
    ],
    "grc_third_party_oversight": [
        ("FCA PS26/2",        "CTP framework — critical third party registers, oversight and exit plans"),
        ("EBA GL/2019/02",    "EBA outsourcing guidelines — register, risk assessment and monitoring"),
        ("DORA Art.28",       "Requirements for ICT third-party service providers"),
        ("ISO 27036:2023",    "Information security in supplier relationships — monitoring and audit"),
    ],
    "grc_awareness_training": [
        ("FCA SYSC 5.1",      "Employees, agents and others — training and competence requirements"),
        ("ISO 27001 A.7.2.2", "Information security awareness, education and training"),
        ("GDPR Art.39",       "DPO tasks — awareness raising and staff training"),
        ("NIST SP 800-50",    "Building an information technology security awareness and training programme"),
    ],
    "grc_executive_reporting": [
        ("FCA SYSC 4.3",      "Board and senior management responsibility — management information"),
        ("SM&CR Senior Function SF3", "Risk oversight — CEO/CRO/CFO reporting obligations"),
        ("COSO ERM 2017",     "Review and revision component — management information and reporting"),
        ("ISO 31000:2018",    "Communication and reporting — governance dashboard requirements"),
    ],
}


# ── RAG scoring ───────────────────────────────────────────────────────────────

def _kpi_rag(value, target, lower_better=False):
    if value is None:
        return "AMBER"
    try:
        v, t = float(value), float(target)
    except (TypeError, ValueError):
        return "AMBER"
    if lower_better:
        if v <= t:              return "GREEN"
        if v <= t * 1.5:        return "AMBER"
        return "RED"
    else:
        if v >= t:              return "GREEN"
        if v >= t * 0.80:       return "AMBER"
        return "RED"


def _kri_rag(value, threshold):
    try:
        v, thresh = float(value), float(threshold)
    except (TypeError, ValueError):
        return "AMBER"
    if v == 0:                  return "GREEN"
    if v <= thresh or thresh == 0:
        return "AMBER" if v <= max(thresh, 2) else "RED"
    return "RED"


def _flag_rag(value, good_values, bad_values):
    if str(value) in good_values:  return "GREEN"
    if str(value) in bad_values:   return "RED"
    return "AMBER"


def score_panel(data: dict, report_type: str) -> list:
    config = PANEL_CONFIG.get(report_type, {})
    findings = []

    for field_id, kdef in config.get("kpis", {}).items():
        value = data.get(field_id)
        if value is None:
            continue
        status = _kpi_rag(value, kdef["target"], kdef.get("lower_better", False))
        unit = kdef.get("unit", "")
        target = kdef["target"]
        direction = "max" if not kdef.get("lower_better") else "max"
        commentary = (
            f"Actual: {value}{unit}  |  Target: {target}{unit}  |  "
            + ("On target." if status == "GREEN" else
               "Below target — review and remediate." if status == "AMBER" else
               "Significantly off target — immediate action required.")
        )
        findings.append({
            "area":        config["label"],
            "rule":        kdef.get("standard", kdef["label"]),
            "description": kdef["label"],
            "status":      status,
            "commentary":  commentary,
        })

    for field_id, kdef in config.get("kris", {}).items():
        value = data.get(field_id)
        if value is None:
            continue
        status = _kri_rag(value, kdef.get("threshold", 0))
        unit = kdef.get("unit", "")
        commentary = (
            f"Count: {value} {unit}  |  "
            + ("KRI within tolerance." if status == "GREEN" else
               f"KRI elevated — investigate {kdef['label'].lower()}." if status == "AMBER" else
               f"KRI breach — {kdef['label'].lower()} requires immediate escalation.")
        )
        findings.append({
            "area":        config["label"],
            "rule":        "KRI Monitoring",
            "description": kdef["label"],
            "status":      status,
            "commentary":  commentary,
        })

    for field_id, fdef in config.get("flags", {}).items():
        value = data.get(field_id)
        if value is None:
            continue
        status = _flag_rag(str(value), fdef.get("good", []), fdef.get("bad", []))
        commentary = (
            f"Status: {value}  |  "
            + ("Satisfactory." if status == "GREEN" else
               "Requires attention." if status == "AMBER" else
               "Deficiency identified — remediate promptly.")
        )
        findings.append({
            "area":        config["label"],
            "rule":        "Governance Indicator",
            "description": fdef["label"],
            "status":      status,
            "commentary":  commentary,
        })

    return findings


# ── Regional body standards section ──────────────────────────────────────────

def _add_regional_standards_section(doc, panel_label: str, region: str, intel: dict, section_num: int):
    from docx.shared import Pt
    doc.add_heading(f"{section_num}. Regional Regulatory Body Standards", level=1)
    bodies = REGIONAL_BODIES.get(region, "relevant financial regulators")
    doc.add_paragraph(
        f"The following standards and handbook requirements from {bodies} apply to {panel_label} "
        f"for the {region} region. Sourced via live regulatory intelligence scan as of "
        f"{date.today().strftime('%d %B %Y')}."
    ).runs[0].font.italic = True

    # Pull Perplexity intel for regional standards topic
    added = False
    for topic, result in (intel or {}).items():
        if any(kw in topic.lower() for kw in ["regional", "standard", "handbook", "require", "bodies"]):
            summary = result.get("summary", "")
            if summary:
                doc.add_paragraph(summary)
                for c in result.get("citations", []):
                    doc.add_paragraph(c, style="List Bullet")
                added = True
                break

    if not added:
        # Fallback: static regional body references table
        from report_base import _GLOBAL_FRAMEWORK
        for reg, equiv, leg in _GLOBAL_FRAMEWORK:
            if region.lower().startswith(reg.lower()) or reg.lower() in region.lower():
                doc.add_paragraph(f"Applicable framework: {equiv} — {leg}")
                break
        doc.add_paragraph(
            f"Regulatory intelligence scan not available. Contact your GovRisk analyst for a live update. "
            f"For {region}: refer to {bodies}."
        )


# ── KPI/KRI summary table ─────────────────────────────────────────────────────

def _add_kpi_table(doc, data: dict, config: dict, section_num: int):
    kpis = config.get("kpis", {})
    if not kpis:
        return
    doc.add_heading(f"{section_num}. KPI Performance Summary", level=1)
    tbl = doc.add_table(rows=1 + len(kpis), cols=4)
    tbl.style = "Table Grid"
    for j, h in enumerate(["KPI", "Target", "Actual", "Status"]):
        header_cell(tbl.rows[0].cells[j], h)
    for i, (field_id, kdef) in enumerate(kpis.items()):
        value = data.get(field_id, "N/A")
        status = _kpi_rag(value, kdef["target"], kdef.get("lower_better", False)) if value != "N/A" else "AMBER"
        unit = kdef.get("unit", "")
        row = tbl.rows[i + 1]
        row.cells[0].text = kdef["label"]
        row.cells[1].text = f"{kdef['target']}{unit}"
        row.cells[2].text = f"{value}{unit}" if value != "N/A" else "N/A"
        rag_cell(row.cells[3], status)


def _add_kri_table(doc, data: dict, config: dict, section_num: int):
    kris = config.get("kris", {})
    if not kris:
        return
    doc.add_heading(f"{section_num}. KRI Breach Log", level=1)
    tbl = doc.add_table(rows=1 + len(kris), cols=4)
    tbl.style = "Table Grid"
    for j, h in enumerate(["KRI", "Threshold", "Actual", "Status"]):
        header_cell(tbl.rows[0].cells[j], h)
    for i, (field_id, kdef) in enumerate(kris.items()):
        value = data.get(field_id, "N/A")
        status = _kri_rag(value, kdef.get("threshold", 0)) if value != "N/A" else "AMBER"
        unit = kdef.get("unit", "")
        row = tbl.rows[i + 1]
        row.cells[0].text = kdef["label"]
        row.cells[1].text = f"≤{kdef.get('threshold', 0)} {unit}".strip()
        row.cells[2].text = f"{value} {unit}".strip() if value != "N/A" else "N/A"
        rag_cell(row.cells[3], status)


def _add_notes_section(doc, data: dict, config: dict, section_num: int):
    notes_field = config.get("notes_field")
    notes = data.get(notes_field, "") if notes_field else ""
    if not notes:
        return
    doc.add_heading(f"{section_num}. Assessment Notes", level=1)
    doc.add_paragraph(notes)


# ── Main report builder ───────────────────────────────────────────────────────

def run(client_name: str, no_scan: bool = False):
    data = load_client_data("grc_panel", client_name)
    report_type = data.get("_report_type", "gc_policy_governance")
    config = PANEL_CONFIG.get(report_type)
    if not config:
        print(f"ERROR: Unknown GRC panel report type: {report_type}")
        sys.exit(1)

    region    = data.get("region_label") or data.get("region") or "United Kingdom"
    country   = data.get("country")
    period    = data.get("assessment_period", "Current Period")
    panel_label = config["label"]

    print(f"Generating {panel_label} for {client_name} [{region}]...")

    # Intelligence scan — targets regional body websites
    intel = {}
    if not no_scan:
        from perplexity_scan import build_regulatory_context, scan_regulatory_topic
        bodies = REGIONAL_BODIES.get(region, "relevant financial regulators")
        year   = date.today().year
        extra = [
            (
                f"What are the specific requirements and handbook standards for {panel_label} "
                f"in financial services from {bodies} for {year}? "
                f"List regulation references, sections, and official handbook links."
            ),
            (
                f"{region} financial regulator enforcement actions {panel_label.lower()} "
                f"requirements {year}"
            ),
        ]
        intel = build_regulatory_context(
            report_type,
            extra_topics=extra,
            region=region,
            country=country,
        )

    # Score the panel
    findings = score_panel(data, report_type)
    counts   = rag_counts(findings)

    # Build document
    doc = start_document(f"{panel_label} Assessment Report", data, client_name)

    sec = 1

    # Firm profile
    add_firm_profile(doc, data, client_name, extra_rows=[
        ("Region",          region),
        ("Assessment Period",period),
        ("Report Type",     panel_label),
        ("Applicable Standards", " · ".join(config.get("standards", []))),
    ])
    sec += 1

    # Executive summary
    doc.add_heading(f"{sec}. Executive Summary", level=1)
    total = len(findings)
    pct = round(counts["GREEN"] / total * 100) if total else 0
    overall = "SATISFACTORY" if pct >= 75 else ("REQUIRES ATTENTION" if pct >= 50 else "UNSATISFACTORY")
    doc.add_paragraph(
        f"Assessment of {panel_label} for {data.get('firm_name', client_name)} as at "
        f"{date.today().strftime('%d %B %Y')} for the {region} region, covering assessment period {period}. "
        f"Overall status: {overall}. "
        f"Of {total} indicators assessed: {counts['GREEN']} PASS, "
        f"{counts['AMBER']} REQUIRES ATTENTION, {counts['RED']} FAIL ({pct}% compliance rate)."
    )
    if counts["RED"] > 0:
        doc.add_paragraph(
            f"IMMEDIATE ACTION REQUIRED: {counts['RED']} indicator(s) are in RED status. "
            "These must be escalated and remediated before the next board or regulatory review."
        ).runs[0].font.bold = True
    sec += 1

    # Regional regulatory standards (from Perplexity)
    _add_regional_standards_section(doc, panel_label, region, intel, sec)
    sec += 1

    # KPI table
    _add_kpi_table(doc, data, config, sec)
    sec += 1

    # KRI table
    _add_kri_table(doc, data, config, sec)
    sec += 1

    # Findings table (all indicators)
    add_findings_table(doc, findings, f"{panel_label} — Detailed Findings", sec)
    sec += 1

    # Notes
    _add_notes_section(doc, data, config, sec)
    if data.get(config.get("notes_field", "")):
        sec += 1

    # Remediation actions
    add_remediation_table(doc, findings, sec)
    sec += 1

    # Live intelligence
    if intel:
        add_intel_section(doc, intel, sec)
        sec += 1

    # Regulatory references
    refs = PANEL_REG_REFS.get(report_type, [])
    add_regulatory_refs(doc, refs, sec, region=data.get("region"))

    # Save
    report_short = report_type.replace("_", "-")
    output_path = TMP_DIR / f"grc_panel_{client_name}_{report_short}_draft.docx"
    try:
        doc.save(output_path)
    except PermissionError:
        from datetime import datetime as _dt
        ts = _dt.now().strftime("%Y%m%d_%H%M%S")
        output_path = TMP_DIR / f"grc_panel_{client_name}_{report_short}_{ts}_draft.docx"
        doc.save(output_path)

    print(f"Report saved: {output_path.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate GRC Panel report")
    parser.add_argument("--client", required=True, help="Client / firm name (safe)")
    parser.add_argument("--no-scan", action="store_true", help="Skip Perplexity scan")
    args = parser.parse_args()
    run(args.client, args.no_scan)
