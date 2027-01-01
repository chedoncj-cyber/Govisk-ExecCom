/* ===== GovRisk ExecCom -- Portal App ===== */
'use strict';

// XSS sanitisation helper — always use for server-originated strings in innerHTML
function escapeHTML(str) {
  const d = document.createElement('div');
  d.textContent = String(str ?? '');
  return d.innerHTML;
}

// -- SVG icon library (Lucide-style, 20x20, stroke 1.8) ----------------------
const ICONS = {
  activity:  `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>`,
  clipboard: `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M16 4h2a2 2 0 012 2v14a2 2 0 01-2 2H6a2 2 0 01-2-2V6a2 2 0 012-2h2"/><rect x="8" y="2" width="8" height="4" rx="1" ry="1"/></svg>`,
  lock:      `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>`,
  alert:     `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>`,
  eye:       `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>`,
  target:    `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>`,
  shield:    `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`,
  bell:      `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 01-3.46 0"/></svg>`,
  search:    `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>`,
  globe:     `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 014 10 15.3 15.3 0 01-4 10 15.3 15.3 0 01-4-10 15.3 15.3 0 014-10z"/></svg>`,
  user:      `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>`,
  building:  `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><rect x="2" y="2" width="20" height="20" rx="1"/><path d="M16 22V12H8v10"/><path d="M9 7h1"/><path d="M14 7h1"/><path d="M9 11h1"/><path d="M14 11h1"/></svg>`,
  arrow:      `<svg width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>`,
  key:        `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 11-7.778 7.778 5.5 5.5 0 017.777-7.777zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4"/></svg>`,
  users:      `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/></svg>`,
  database:   `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>`,
  trendingup: `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>`,
  barchart:   `<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>`,
};

// -- Field tooltip copy — keyed by field id ----------------------------------
const FIELD_TOOLTIPS = {
  // ── Shared fields ──
  firm_name: 'The full legal name of your FCA-authorised firm exactly as it appears on the FCA Register. Used to identify the firm across all sections of the report.',
  frn: 'Your Firm Reference Number assigned by the FCA. Verify it at register.fca.org.uk. Leave blank if the firm is not yet authorised.',
  assessment_period: 'The time window this assessment covers, e.g. "Q3 2026" or "1 Jan – 30 Jun 2026". All findings and reconciliation checks are scoped to this period.',

  // ── CASS Health Check ──
  cass_category: 'CASS firm size. Small: client money under £1m; Medium: £1m–£1bn; Large: over £1bn or custody assets over £10bn. Category determines supervision intensity and reconciliation frequency under CASS 7.13.',
  last_cm_reconciliation_date: 'Date of the most recent internal client money reconciliation. CASS 7.13.4R requires daily reconciliation for most firms. An overdue reconciliation is one of the most common FCA enforcement triggers.',
  last_custody_reconciliation_date: 'Date of the most recent custody asset reconciliation. CASS 6.6.5R requires firms to reconcile custody records promptly after each business day or after each transaction.',
  client_money_calculation_method: 'Standard Method: the firm calculates the required client money resource each business day (CASS 7.13.4R). Alternative Method: an FCA-approved shortcut typically used by retail-facing firms (CASS 7.13.8R).',
  alternative_method_fca_agreed: 'If you use the Alternative Calculation Method, the FCA must have formally agreed to this in writing before you adopt it. Using it without FCA sign-off is itself a CASS 7 breach.',
  max_single_institution_percentage: 'The highest percentage of total client money held at any single approved bank. CASS 7.13.6R requires diversification — concentrations above 20% need documented justification.',
  custody_assets_segregated: 'Whether client custody assets are held in accounts clearly designated as client accounts, entirely separate from the firm\'s own assets. Segregation is the foundation of CASS 6.',
  acknowledgement_letters_in_place: 'Banks and third-party custodians must sign acknowledgement letters confirming they hold assets or money on a client basis and will not set off the firm\'s own debts against them. Required by CASS 7.18.2R and CASS 6.4.',
  coof_individual_named: 'The CASS Operational Oversight Function (COOF) requires a specific named individual to hold responsibility for CASS oversight. Under SM&CR this maps to a Senior Manager Prescribed Responsibility.',
  coof_last_review_date: 'Date the COOF last formally reviewed CASS compliance. The FCA expects documented periodic reviews — at minimum annually, more frequently for large or complex firms.',
  cass_breaches_last_12_months: 'Whether any CASS rule breaches occurred in the last 12 months. All CASS breaches must be reported to the FCA promptly under CASS 10.2 and CASS 7.6.17R — even resolved breaches must be disclosed.',
  has_retail_clients: 'Whether the firm holds client money for retail clients as defined under MiFID II / COBS 3. Retail client status triggers additional obligations including the CASS 7.11.32R interest payment rule (effective 25 September 2026).',
  retail_interest_paid: 'New rule CASS 7.11.32R (effective 25 September 2026): firms MUST pay interest on client money held for retail clients unless the client has expressly opted out. Non-compliance is a CASS breach even without a client complaint.',
  custodian_selection_grounds_recorded: 'New rule CASS 6.3.2A R (2026): firms must maintain a written record of the specific grounds for selecting each third-party custodian, demonstrating proper due diligence was conducted at selection and on an ongoing basis.',
  is_payment_or_emoney_firm: 'Payment institutions and e-money institutions are governed by CASS 15, not CASS 6 or 7. CASS 15 introduced a new safeguarding regime effective 7 May 2026 with specific rules on safeguarding methods, reconciliation, and auditor confirmation.',
  cass_breach_details: 'Describe each CASS breach: rule breached, date discovered, cause (systems / process / human error), whether self-reported to the FCA, and remediation taken. Drives the breach severity scoring section of the report.',

  // ── CASS Resolution Pack ──
  crp_document_exists: 'A CASS Resolution Pack (CRP) must exist as a document or set of documents enabling an insolvency administrator to identify and return client assets within 48 hours. Required by CASS 10.2.2R.',
  crp_accessible_48hrs: 'CASS 10.2.2R requires the resolution pack to be retrievable within 48 hours of the firm entering insolvency. It must be stored outside any systems an administrator could freeze.',
  crp_responsible_individual: 'The named individual responsible for maintaining the resolution pack and producing it on demand. This responsibility should be mapped to an SM&CR Prescribed Responsibility.',
  crp_last_review_date: 'The CRP must be reviewed and updated after any material business change, and at minimum annually. A stale pack is an FCA finding and may fail the 48-hour retrieval test.',
  crp_tested: 'Whether the firm has evidence that it tested the CRP\'s retrieval within the 48-hour window. FCA expects documented testing with outcomes recorded — existence of the pack alone is insufficient.',
  crp_last_test_date: 'Date of the most recent CRP retrieval drill. FCA expects periodic testing to demonstrate the pack can actually be retrieved and used under insolvency conditions.',
  crp_secure_offsite_storage: 'The CRP must be stored where it remains accessible in the event of insolvency — ideally off-site, in a third-party system, or with a trusted adviser. Cloud storage secured against the firm\'s own credentials is acceptable.',
  client_asset_schedule: 'A schedule listing all client assets held by the firm in sufficient detail for an administrator to identify each asset, its owner, and its location. A core component of the CRP under CASS 10.2.2R.',
  acknowledgement_letters: 'Copies of all current CASS acknowledgement letters from banks, custodians, and third-party agents must be included in the CRP. Without these an insolvency administrator cannot freeze or transfer the assets.',
  reconciliation_records: 'Recent reconciliation records must be included so an administrator can verify holdings match client entitlements. CASS 10.2.2R specifies the minimum content required.',
  system_access_credentials: 'Documented instructions for how an insolvency administrator could access the firm\'s client asset record-keeping systems, including system names, login paths, and IT contact details.',

  // ── Client Money Segregation ──
  calculation_method: 'The method used to calculate the required client money resource daily. Standard Method (CASS 7.13.4R) and Alternative Method (CASS 7.13.8R) have different data and frequency requirements.',
  last_internal_reconciliation_date: 'Date of the most recent internal client money reconciliation (firm\'s books vs. what the firm believes it holds). Under CASS 7.13.4R this must be performed each business day.',
  internal_reconciliation_frequency: 'How often internal client money reconciliations are performed. Daily is required under CASS 7.13.4R for the Standard Method. Less frequent reconciliation is a CASS breach unless using the Alternative Method with FCA agreement.',
  last_external_reconciliation_date: 'Date of the most recent external reconciliation (firm records vs. bank or third-party statements). Must be performed promptly after statements are received — at minimum monthly.',
  max_single_institution_pct: 'The highest percentage of total client money held at any single approved bank. CASS 7.13.6R requires diversification — concentrations above 20% require documented justification.',
  acknowledgement_letters_all_accounts: 'Whether acknowledgement letters are in place for every account where client money is held. A missing letter for any account is a CASS 7.18 breach.',
  all_accounts_designated: 'Whether every account holding client money is clearly designated as a client account in its title and in the firm\'s records. CASS 7.13.2R requires accounts to be identifiable as client money accounts.',
  accounts_with_affiliated_entities: 'Whether any client money is held in accounts at group companies or affiliated entities. This requires specific FCA permission and enhanced disclosure to clients under CASS 7.13.10R.',
  third_party_agent_arrangements: 'Whether the firm passes client money to a third-party agent for holding. This requires a written agreement, acknowledgement letters, and ongoing due diligence on the agent under CASS 7.13.12R.',
  reconciliation_breaks_identified: 'Whether the most recent reconciliation identified any breaks (differences between the firm\'s books and amounts held at banks). Even small breaks require investigation and documentation.',
  break_details: 'Describe any reconciliation breaks: the amount, which account, date identified, cause (timing difference, system error, missing deposit, etc.), and whether resolved. Unresolved breaks are scored RED.',

  // ── CASS Breach Log ──
  breach_register_maintained: 'CASS 7.6.17R requires firms to maintain a written record of every CASS breach, including remediated ones. The register is a primary FCA inspection document and must be kept current.',
  breach_date: 'The date the CASS breach first occurred or was first identified. This drives the FCA notification timeline — firms must notify the FCA promptly after identifying a material breach.',
  breach_type: 'The category of breach. Segregation failures (CASS 7) and custody failures (CASS 6) are most common. Reporting failures relate to breaches of CASS 7.6.17R or CASS 10 obligations.',
  rule_breached: 'The specific FCA Handbook rule that was breached, e.g. "CASS 7.13.4 R". Use the exact reference — this determines which remediation guidance and scoring criteria apply in the report.',
  fca_notified: 'Whether the FCA has been formally notified of this breach. Material CASS breaches must be reported promptly under FCA SUP 15.3.1R. Failing to notify when required is itself a separate breach.',
  notification_required: 'Whether this breach meets the threshold for mandatory FCA notification under SUP 15.3.1R. All CASS breaches resulting in client detriment or exceeding the materiality threshold must be notified.',
  notification_date: 'The date the FCA was notified. The FCA expects prompt notification as soon as the firm becomes aware of a material breach, with a full report to follow within a reasonable period.',
  remediation_status: 'Current remediation state. Open: root cause not yet resolved. Monitoring: fix in place but firm is watching for recurrence. Closed: fully remediated with evidence.',
  root_cause_analysis: 'Why the breach occurred: process failure, system error, human error, governance gap, etc. The FCA expects a genuine root cause analysis — not just a description of symptoms. Drives the remediation quality score.',

  // ── CASS Oversight (COOF) ──
  coof_individual_name: 'Full name of the individual appointed to the CASS Operational Oversight Function. This person holds personal responsibility for the firm\'s CASS oversight programme under CASS 1A.3 and SM&CR.',
  coof_individual_qualified: 'Whether the COOF individual has relevant qualifications, experience, or training for the role. The FCA expects the individual to be competent under FIT 2.1 — no specific qualification is mandated.',
  coof_also_compliance_officer: 'Whether the COOF role is held by the same person as the Compliance Officer. This is permitted but concentrates oversight responsibilities — the report will flag this as a governance observation.',
  last_coof_review_of_cass_date: 'Date the COOF last conducted a formal CASS compliance review. CASS 1A.3 requires regular documented reviews — at minimum annually for large firms.',
  last_coof_report_to_board_date: 'Date the COOF last presented a formal report to the board or governing body. Board-level CASS reporting is an FCA expectation tested on inspections.',
  board_minutes_confirm_coof_report: 'Whether board minutes evidencing receipt and discussion of the COOF report exist. FCA inspectors expect written evidence — verbal briefings are insufficient.',
  outstanding_coof_recommendations: 'List any COOF recommendations not yet implemented. Persistent outstanding recommendations indicate a breakdown between oversight and governance — an FCA red flag.',

  // ── Threat Intelligence ──
  business_lines: 'The firm\'s main activities: Retail Banking, Wealth Management, Custody, etc. This determines which threat typologies — fraud, insider risk, CASS-specific attacks — are most relevant to include.',
  geographic_footprint: 'Countries or regions where the firm operates, holds clients, or transacts. Cross-border presence affects sanctions exposure, AML risk, and the relevance of specific threat actor profiles.',

  // ── Cyber Threat Assessment ──
  cbest_assessment_completed: 'CBEST is the Bank of England\'s intelligence-led cyber resilience testing framework. Completion signals advanced cyber maturity and is positively weighted by the FCA.',
  last_cbest_date: 'Date of the most recent CBEST or TIBER-UK assessment. In-scope firms are expected to retest periodically (typically every 3 years) as the threat landscape evolves.',
  ibs_identified: 'Whether the firm has formally documented its Important Business Services (IBS) as defined under FCA PS21/3. All FCA-regulated firms must have identified their IBS and set impact tolerances.',
  impact_tolerances_set: 'Whether the firm has set maximum tolerable disruption levels (impact tolerances) for each IBS. Tolerances must be outcome-focused — measurable and time-based. Required under FCA PS21/3.',
  scenario_testing_completed: 'Whether the firm has completed severe-but-plausible operational disruption scenario testing against its IBS impact tolerances. Annual testing is expected under FCA PS21/3.',
  mfa_on_critical_systems: 'Whether multi-factor authentication is enforced on all critical and privileged systems. MFA is the single most effective control against credential-based attacks and is a baseline FCA supervisory expectation.',
  privileged_access_management: 'Whether the firm has a formal PAM programme controlling administrative and elevated access rights. Uncontrolled privileged access is one of the most common causes of material data breaches.',
  cyber_incident_response_plan_exists: 'Whether the firm has a documented cyber incident response plan covering detection, containment, notification, and recovery. Required under SYSC 13 and tested under FCA PS21/3.',
  cyber_response_plan_tested: 'Whether the cyber incident response plan has been tested through tabletop exercise or simulation. Untested plans are scored AMBER — firms cannot demonstrate they would work under real pressure.',
  third_party_cyber_risk_assessed: 'Whether the firm has assessed cyber risk from critical third-party suppliers and outsourcers. FCA PS26/2 introduces enhanced third-party operational incident reporting requirements from March 2027.',

  // ── FCA Incident Response ──
  incident_type: 'The category of incident. Determines notification obligations: CASS breaches (CASS 7.6.17R), cyber incidents (SYSC 13), data breaches (UK GDPR Article 33), operational failures (PS26/2).',
  incident_datetime: 'Date and time the incident first occurred or was first identified. The FCA notification clock starts from identification — not from when the root cause is understood.',
  fca_notification_datetime: 'Date and time the FCA was formally notified. PS26/2 requires notification within 24 hours of identifying a material operational incident. CASS breaches under SUP 15.3.1R must be reported "promptly".',
  fca_notification_reference: 'The reference number provided by the FCA when the notification was submitted via FCA Connect or RegData. Keep for all follow-up correspondence.',
  ico_notified: 'Whether the Information Commissioner\'s Office (ICO) was notified. UK GDPR Article 33 requires notification within 72 hours of identifying a personal data breach. Failure to notify is a separate breach.',
  incident_contained: 'Whether the immediate threat has been contained — no further client data at risk, systems isolated, or breach source closed. Containment is distinct from full remediation.',
  containment_date: 'Date the incident was contained. Time-to-containment is a key metric in FCA and ICO assessments of the firm\'s incident response capability.',
  clients_affected: 'The number of clients whose data, assets, or service were affected. Drives materiality thresholds for FCA notification and Consumer Duty impact assessment obligations.',
  client_assets_affected: 'Whether client money or custody assets were affected. Any CASS shortfall must be immediately made good, and the breach separately reported under CASS rules.',
  client_assets_amount: 'Approximate value of client assets affected. Determines whether the incident meets the materiality threshold for FCA Consumer Duty remediation obligations.',
  root_cause: 'Identified or suspected root cause: technical vulnerability, process failure, human error, third-party failure. Honest root cause analysis is expected by the FCA and drives remediation quality scoring.',
  timeline: 'Chronological log of key events: when the incident started, when detected, when internal teams were alerted, when clients were affected, and when containment actions were taken.',
  lessons_learned: 'What the firm has identified as lessons. The FCA expects a genuine learning exercise — not a box-tick — that leads to documented control improvements.',
  remediation_actions: 'Specific actions being taken to fully remediate the incident: system patches, process changes, retraining, policy updates. Include owners and target completion dates.',

  // ── Due Diligence ──
  subject_name: 'Full legal name of the entity or individual subject to due diligence. For companies use the exact registered name; for individuals use full legal name including middle names.',
  subject_type: 'Category of the subject. Custodians require CASS 6 compliance checks; Senior Managers require FIT/COCON assessments; suppliers require contract and financial stability checks.',
  purpose: 'The commercial reason for conducting due diligence, e.g. "New third-party custodian appointment" or "SMF approval application". Drives the scope of checks required.',
  fca_frn_or_irn: 'The FCA Firm Reference Number (FRN) for authorised firms, or Individual Reference Number (IRN) for approved individuals. Used to verify FCA Register status and check enforcement history.',
  fca_registration_required: 'Whether FCA authorisation is required for this entity or individual to carry out the proposed activities. Engaging an unregistered firm in regulated activities is a criminal offence.',
  fca_registered: 'Whether the subject appears on the FCA Register as currently authorised. Always verify directly at register.fca.org.uk — do not rely on the subject\'s own representations.',
  supplier_fca_authorised: 'Whether the supplier holds the relevant FCA authorisation for the services being provided. Some outsourced functions (e.g. custody, client money holding) require the supplier to hold specific FCA permissions.',
  written_agreement_in_place: 'Whether a formal written agreement governs the arrangement. For CASS-related outsourcing, a written agreement is mandatory under CASS 7.13.12R (third-party agents) and CASS 6.3.3R (custodians).',
  sanctions_match: 'Whether the subject appears on any UK (OFSI), EU, or US (OFAC/SDN) sanctions list. A positive match must be reported to OFSI immediately and all dealings suspended.',
  criminal_convictions: 'Whether the individual has any criminal convictions relevant to financial services. Material under FCA FIT 2.1 (honesty and integrity) for all Senior Manager approval applications.',
  ccjs_or_bankruptcy: 'Whether the individual has unsatisfied County Court Judgements or a history of personal bankruptcy. Material under FCA FIT 2.2 (financial soundness) for Senior Manager approvals.',
  prior_regulatory_actions: 'Whether the individual or firm has been subject to regulatory actions by the FCA, PRA, or overseas regulators. Prior enforcement history must be disclosed in FCA applications.',
  active_fca_ban_or_prohibition: 'Whether the FCA has issued a current prohibition order against this individual or firm. Engaging a prohibited person in a regulated activity is a criminal offence. Check the FCA Warning List and Register.',
  professional_qualifications_verified: 'Whether claimed professional qualifications have been verified with the issuing body. False qualification claims are a fitness and propriety concern under FCA FIT 2.1.',

  // ── Country Risk ──
  country: 'The jurisdiction being assessed. Determines applicable sanctions regimes (UK/OFSI, EU, UN, US/OFAC), FATF status, AML risk rating, and FCA prior concerns about local custody arrangements.',
  sanctions_applicable: 'Whether UK (OFSI), EU, UN, or US (OFAC) sanctions regimes restrict transactions with this country or its nationals. A "Yes" triggers Enhanced Due Diligence and OFSI notification obligations.',
  fatf_grey_list: 'Whether the country is on the FATF Grey List (increased monitoring) or Black List (call for action). FATF status is incorporated into UK AML regulations (POCA 2002 / MLR 2017) and triggers Enhanced Due Diligence.',
  corruption_perceptions_index_score: 'The Transparency International Corruption Perceptions Index score from 0 (highly corrupt) to 100 (very clean). Used to calibrate the AML risk rating — scores below 40 indicate high-risk jurisdictions.',
  political_stability: 'Assessment of the country\'s political stability. Unstable or Failed State designations significantly increase the risk of asset freezes, regulatory non-recognition, and inability to repatriate client assets.',
  fca_prior_concern: 'Whether the FCA has previously expressed supervisory concerns about this jurisdiction — e.g. through Dear CEO letters, supervisory notices, or enforcement actions involving local custody arrangements.',

  // ── Executive Protection (SM&CR) ──
  subject_role: 'The subject\'s job title and role. Determines which SMF functions and Prescribed Responsibilities apply under SM&CR, and the level of public exposure relevant to protection planning.',
  smf_functions: 'Specific Senior Management Function (SMF) designations held, e.g. "SMF1 (CEO), SMF16 (Compliance Oversight)". Each SMF carries defined legal accountability under FSMA 2000 and the Senior Managers Regime.',
  public_profile_level: 'The individual\'s public visibility. High means regular media appearances or prominent social media presence. Higher profiles create greater reputational risk, targeting risk, and disinformation exposure.',
  international_travel_frequency: 'How often the individual travels internationally. Frequent travel to high-risk jurisdictions materially increases kidnap and ransom, surveillance, and device compromise risk.',
  travel_destinations: 'Countries or regions regularly visited. Destinations under FCO travel advisories, sanctions regimes, or with active hostile intelligence service activity require enhanced protective protocols.',
  home_working: 'Whether the individual regularly works from home. Home environments typically have weaker physical and cyber security than corporate offices, creating additional data exfiltration and physical access risks.',
  known_threats_or_incidents: 'Whether there are known or reported threats against this individual, including previous security incidents or stalking. Prior incidents significantly increase the current risk rating.',
  harassment_or_protest_targeting: 'Whether the individual or their firm is subject to organised protest, activist targeting, or media harassment. Increasingly relevant for ESG-exposed financial services executives.',
  digital_footprint_concerns: 'Whether the individual has a digital footprint that creates material risk — excessive personal information publicly available, location data disclosed on social media, or prior data breach exposure.',
  protective_measures_in_place: 'Describe existing measures: personal protection, secure transport, residence security, device encryption, social media monitoring, cyber hygiene training, etc.',

  // ── Physical Security ──
  premises_type: 'The type of premises being assessed. Data centres require higher access controls and environmental monitoring; vaults require standards such as BS EN 1143. Each type has different scoring criteria.',
  address: 'Full address of the premises. Used to contextualise the local threat environment: crime statistics, proximity to critical infrastructure, and natural hazard (flood, fire) exposure.',
  access_control_in_place: 'Whether an electronic or physical access control system is operational. Access control is a baseline FCA operational resilience requirement and an NPSA/CPNI standard for critical infrastructure sites.',
  access_control_type: 'The technology used: proximity fob, biometric (fingerprint, iris, facial recognition), PIN pad, or combination. Biometric systems provide stronger non-repudiation and are preferred for server rooms and vaults.',
  cctv_coverage: 'Whether CCTV surveillance is in place. CCTV is a primary deterrence and forensic evidence tool. FCA operational resilience expectations and most insurer requirements mandate coverage of all access points.',
  cctv_areas_covered: 'Areas covered by CCTV. Minimum expected coverage includes all entry/exit points, server rooms, trading floors, and cash handling areas. Gaps are recorded as findings.',
  intruder_alarm: 'Whether an electronic intruder alarm is installed. Alarms should be monitored 24/7 by a certificated Alarm Receiving Centre (ARC) under BS EN 50131 to meet insurance and FCA operational resilience standards.',
  alarm_standard: 'Technical standard to which the alarm is installed: PD 6662 (UK), BS 8243, or BS EN 50131. FCA-regulated firms and most insurers require a recognised standard for insurance cover validity.',
  security_personnel_on_site: 'Whether SIA-licensed security personnel are present on site. On-site security is expected for head offices, data centres, and trading floors handling significant client assets.',
  security_hours: 'Hours when security personnel are present. Coverage gaps (nights, weekends) represent periods of elevated risk and should be compensated by technology-based monitoring and alarm systems.',
  perimeter_security: 'Whether physical perimeter controls (fencing, barriers, vehicle hostile mitigation) are in place. NPSA/CPNI standards recommend measures proportionate to the criticality of the site.',
  visitor_management_process: 'Whether a formal visitor management process exists: pre-registration, identity verification, escort policy, visitor badges, and access logging. Inadequate visitor management is a common audit finding.',
  secure_document_disposal: 'Whether there is a documented process for disposing of sensitive documents: cross-cut shredding, certified destruction, or secure disposal bins. Required under UK GDPR and FCA data security expectations.',
  business_continuity_plan_for_premises: 'Whether a BCP exists for this premises, covering loss of access, fire, flood, or infrastructure failure. Required under FCA PS21/3 for sites supporting Important Business Services.',
  last_physical_security_review_date: 'Date of the most recent formal physical security audit of this premises. Annual reviews are the minimum FCA operational resilience expectation.',
  prior_incidents: 'Previous security incidents at these premises: break-ins, tailgating, theft, violence, or data removal. Prior incidents significantly affect the current risk score.',
  prior_incidents_remediated: 'Whether prior security incidents have been fully investigated and remediated. Unresolved prior incidents are scored RED — they indicate systemic weaknesses that remain exploitable.',

  // ── FATF Blacklist Intelligence Report ──
  counterparty_name: 'Full legal name of the counterparty, client, or entity subject to this FATF assessment. For natural persons use the full legal name; for companies use the exact registered name.',
  counterparty_type: 'The nature of the relationship being assessed. Type determines which ML/TF typology risks apply and which specific MLR 2017 provisions govern the relationship.',
  client_category: 'Risk category of the client. PEPs, charities/NPOs, and high-net-worth individuals attract enhanced obligations under MLR 2017 Regs 35–36.',
  transaction_type: 'The type of transaction or activity being assessed. Trade finance, correspondent banking, and payment processing each carry distinct FATF-identified ML/TF risks.',
  countries_involved: 'All countries connected to this transaction or relationship — counterparty domicile, beneficial owner nationality, source of funds origin, and correspondent bank locations. Separate multiple countries with commas.',
  edd_procedures_in_place: 'Whether Enhanced Due Diligence procedures have been applied for this relationship, as required by MLR 2017 Reg 33 for any connection to a high-risk third country listed by FATF.',
  sanctions_screening_tool: 'The name of the sanctions screening system used (e.g. WorldCheck, Accuity, Comply Advantage). FCA expects firms to name their screening tool in compliance documentation.',
  sanctions_screening_performed: 'Whether a current sanctions screening has been performed against UK (OFSI), EU, UN, and US (OFAC/SDN) lists. Screening must be performed at onboarding and monitored on an ongoing basis.',
  pep_screening_performed: 'Whether Politically Exposed Person screening has been performed for all principals, directors, and beneficial owners, as required by MLR 2017 Reg 35.',
  adverse_media_screening: 'Whether an adverse media / negative news search has been conducted. FCA Financial Crime Guide expects firms to check for negative news at onboarding and on an ongoing basis for higher-risk customers.',
  sar_filing_required: 'Whether the facts of this relationship or transaction give rise to an obligation to file a Suspicious Activity Report with the National Crime Agency (NCA) under POCA 2002 s330.',
  sar_filed: 'Whether a Suspicious Activity Report has been filed with the NCA. If an obligation exists, failure to file is a criminal offence under POCA 2002 s330. Filing after the suspicion arises is preferred — do not tip off the customer.',
  source_of_funds_verified: 'Whether the source of funds (and source of wealth for high-risk customers) has been verified with documentary evidence. Essential for all high-risk jurisdiction relationships under MLR 2017 Reg 28(9).',
  beneficial_owner_identified: 'Whether the ultimate beneficial owner(s) holding ≥25% ownership or control have been identified and verified. Required by MLR 2017 Reg 5 and reinforced by the Economic Crime Act 2022.',
  aml_training_completion_rate: 'The percentage of relevant staff who have completed current AML/CFT training. Benchmark is ≥90%. MLR 2017 Reg 24 requires firms to ensure all staff receive regular AML awareness training.',
  last_aml_risk_assessment_date: 'Date the firm last completed a formal firm-wide AML/CFT risk assessment under MLR 2017 Reg 18. Must be reviewed and updated annually or after material changes to the business model or risk profile.',
  correspondent_bank_relationships: 'Whether the firm maintains any correspondent banking relationships in connection with this transaction or jurisdiction. Correspondent banking relationships require enhanced due diligence under MLR 2017 Reg 34.',
  correspondent_bank_in_listed_jurisdiction: 'Whether any correspondent bank in this arrangement is domiciled in or supervised by a FATF-listed jurisdiction. If yes, enhanced due diligence with senior management approval is mandatory under MLR 2017 Reg 34.',
  shell_bank_check_performed: 'Whether the firm has verified that no correspondent bank in this arrangement is a shell bank (i.e. lacks genuine physical presence in any jurisdiction and is not subject to AML supervision). Correspondent relationships with shell banks are prohibited under MLR 2017 Reg 34(3).',

  // ── GRC Intelligence Report ──
  grc_platform_in_use: 'Whether the firm uses a dedicated GRC technology platform (e.g. ServiceNow GRC, MetricStream, LogicGate). The FCA expects technology-enabled governance for regulated firms — manual-only GRC is scored AMBER or RED depending on size.',
  governance_board_oversight: 'Whether the board exercises active oversight of the GRC programme, with regular reporting, challenge, and individual accountability. FCA expects evidence of board-level GRC ownership under SM&CR.',
  governance_policy_doc_current: 'Whether governance policies (risk, compliance, CASS, SM&CR) have been reviewed within the last 12 months and updated for 2026 regulatory changes.',
  governance_policy_comprehension_rate: 'The percentage of staff who have read, understood, and attested to relevant policies. Benchmark is ≥85%. Low comprehension rates indicate inadequate policy communication and are scored AMBER.',
  governance_decision_framework: 'Whether the firm has a documented decision-making framework — escalation pathways, delegation of authority, and accountability mapping. Required under SM&CR to demonstrate governance adequacy.',
  risk_appetite_defined: 'Whether the firm has a formally documented and board-approved risk appetite statement defining the types and levels of risk it is willing to accept. Missing risk appetite is an automatic AMBER finding.',
  risk_register_maintained: 'Whether the firm maintains an active risk register documenting identified risks, ratings, owners, and treatment plans. A fundamental GRC tool expected by the FCA.',
  risk_register_last_reviewed: 'Date the risk register was last reviewed and updated. Registers should be reviewed at minimum quarterly and immediately after material business change, incidents, or regulatory updates.',
  risk_open_items: 'Total number of risks currently open (not yet fully treated or accepted). Benchmark is ≤15. Excessive open items suggest inadequate risk governance capacity.',
  risk_critical_items: 'Number of CRITICAL or HIGH risks open beyond their resolution target date. More than one overdue critical item triggers AMBER — escalation to the Risk Committee is expected.',
  risk_identification_process: 'Whether the firm has a formal, documented process for identifying new and emerging risks — e.g. quarterly workshops, horizon scanning, control self-assessments. Ad hoc identification is scored AMBER.',
  third_party_risk_assessed: 'Whether the firm has formally assessed risk from critical third-party providers (cloud, outsourcers, custodians). FCA PS26/2 introduces enhanced third-party risk requirements from March 2027.',
  compliance_regulatory_monitoring: 'Whether an active process for monitoring FCA regulatory changes, policy statements, and consultation papers exists. Missing a material change is a compliance failure under SYSC 6.1.',
  compliance_training_completion_rate: 'Percentage of staff who have completed mandatory compliance training (CASS, SM&CR, AML, Consumer Duty). Benchmark is ≥90%. Non-completion is an individual conduct issue under COCON.',
  compliance_control_effectiveness: 'The assessed percentage of key controls operating effectively, based on testing results (not self-certification). Benchmark is ≥80%. Calculated from internal audit or control testing output.',
  compliance_audit_findings_open: 'Number of internal or external audit findings not yet implemented. Benchmark is ≤5. Persistent open findings indicate weak accountability and poor governance discipline.',
  fca_regulatory_changes_tracked: 'Whether all material FCA regulatory changes relevant to the firm\'s activities have been identified and mapped to implementation plans — including SM&CR Phase 1, CASS 7.11.32R, CASS 6.3.2A R, and PS26/2.',
};

// -- Report catalogue --------------------------------------------------------
const REPORTS = [
  // ── CASS ─────────────────────────────────────────────────────────────────────
  {
    id: 'cass_health_check',
    title: 'CASS Health Check',
    tag: 'CASS 6 & 7',
    tagClass: 'tag-cass',
    iconClass: 'cat-cass',
    icon: 'shield',
    desc: 'Full CASS compliance health check covering client money segregation, custody asset reconciliation, acknowledgement letters, COOF oversight and breach status.',
    regs: 'CASS 6 · CASS 7 · CASS 7.11.32R · CASS 6.3.2A R · SM&CR',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text', placeholder: 'e.g. 123456' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'cass_category', label: 'CASS Category', type: 'select', options: ['Small', 'Medium', 'Large'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'last_cm_reconciliation_date', label: 'Last Client Money Reconciliation', type: 'date' },
        { id: 'last_custody_reconciliation_date', label: 'Last Custody Asset Reconciliation', type: 'date' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'client_money_calculation_method', label: 'Calculation Method', type: 'select', options: ['Standard', 'Alternative'] },
        { id: 'alternative_method_fca_agreed', label: 'Alternative Method FCA Agreed?', type: 'select', options: ['Yes', 'No', 'N/A'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'max_single_institution_percentage', label: 'Max Single Institution %', type: 'number', placeholder: '20' },
        { id: 'custody_assets_segregated', label: 'Custody Assets Segregated?', type: 'select', options: ['Yes', 'No', 'Partial'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'acknowledgement_letters_in_place', label: 'Acknowledgement Letters in Place?', type: 'select', options: ['Yes', 'No', 'Partial'] },
        { id: 'coof_individual_named', label: 'COOF Individual Named?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'coof_last_review_date', label: 'COOF Last Review Date', type: 'date' },
        { id: 'cass_breaches_last_12_months', label: 'CASS Breaches in Last 12 Months?', type: 'select', options: ['None', 'Minor', 'Material'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'has_retail_clients', label: 'Retail Clients?', type: 'select', options: ['Yes', 'No'] },
        { id: 'is_payment_or_emoney_firm', label: 'Payment / E-Money Firm?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'cass_breach_details', label: 'Breach Details / Notes', type: 'textarea', placeholder: 'Rule breached, date, cause, FCA notification status, remediation...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'cass_resolution_pack',
    title: 'CASS Resolution Pack Readiness',
    tag: 'CASS 10',
    tagClass: 'tag-cass',
    iconClass: 'cat-cass',
    icon: 'clipboard',
    desc: 'CASS 10 resolution pack readiness assessment — 48-hour retrieval capability, document completeness, secure off-site storage, acknowledgement letters and system access credentials.',
    regs: 'CASS 10 · CASS 10.2.2R · SM&CR',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'crp_document_exists', label: 'CRP Document Exists?', type: 'select', options: ['Yes', 'No', 'Partial'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'crp_accessible_48hrs', label: 'Accessible Within 48 Hours?', type: 'select', options: ['Yes', 'No', 'Untested'] },
        { id: 'crp_responsible_individual', label: 'Responsible Individual Named', type: 'text', placeholder: 'Full name and role' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'crp_last_review_date', label: 'CRP Last Reviewed', type: 'date' },
        { id: 'crp_tested', label: '48-Hour Retrieval Tested?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'crp_last_test_date', label: 'Last Retrieval Test Date', type: 'date' },
        { id: 'crp_secure_offsite_storage', label: 'Secure Off-Site Storage?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'acknowledgement_letters', label: 'Acknowledgement Letters Included?', type: 'select', options: ['Yes', 'No', 'Partial'] },
        { id: 'reconciliation_records', label: 'Reconciliation Records Included?', type: 'select', options: ['Yes', 'No', 'Partial'] },
      ]},
      { row: null, fields: [
        { id: 'system_access_credentials', label: 'System Access Credentials Documented', type: 'textarea', placeholder: 'Systems, login paths, IT contact details for insolvency administrator...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'cass_client_money_segregation',
    title: 'Client Money Segregation Audit',
    tag: 'CASS 7',
    tagClass: 'tag-cass',
    iconClass: 'cat-cass',
    icon: 'lock',
    desc: 'Detailed audit of client money segregation controls: calculation method, reconciliation dates and frequency, institution concentration, account designation and reconciliation breaks.',
    regs: 'CASS 7.13.4R · CASS 7.13.6R · CASS 7.13.8R · CASS 7.18.2R',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'calculation_method', label: 'Calculation Method', type: 'select', options: ['Standard', 'Alternative'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'last_internal_reconciliation_date', label: 'Last Internal Reconciliation', type: 'date' },
        { id: 'internal_reconciliation_frequency', label: 'Reconciliation Frequency', type: 'select', options: ['Daily', 'Weekly', 'Monthly', 'Other'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'last_external_reconciliation_date', label: 'Last External Reconciliation', type: 'date' },
        { id: 'max_single_institution_pct', label: 'Max Single Institution %', type: 'number', placeholder: '20' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'acknowledgement_letters_all_accounts', label: 'Ack. Letters — All Accounts?', type: 'select', options: ['Yes', 'No', 'Partial'] },
        { id: 'all_accounts_designated', label: 'All Accounts Designated?', type: 'select', options: ['Yes', 'No', 'Partial'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'accounts_with_affiliated_entities', label: 'Accounts with Affiliates?', type: 'select', options: ['Yes', 'No'] },
        { id: 'third_party_agent_arrangements', label: 'Third-Party Agent Arrangements?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'reconciliation_breaks_identified', label: 'Reconciliation Breaks?', type: 'select', options: ['None', 'Minor', 'Material'] },
      ]},
      { row: null, fields: [
        { id: 'break_details', label: 'Break Details', type: 'textarea', placeholder: 'Amount, account, date identified, cause, resolution status...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'cass_breach_log',
    title: 'CASS Breach Log & Remediation',
    tag: 'CASS BREACH',
    tagClass: 'tag-cass',
    iconClass: 'cat-cass',
    icon: 'alert',
    desc: 'Documented CASS breach register with root cause analysis, FCA notification status, remediation tracking and lessons learned.',
    regs: 'CASS 7.6.17R · SUP 15.3.1R · CASS 10.2 · SM&CR',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'breach_register_maintained', label: 'Breach Register Maintained?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'breach_date', label: 'Breach Date / Identified Date', type: 'date' },
        { id: 'breach_type', label: 'Breach Type', type: 'select', options: ['Segregation', 'Custody', 'Reporting', 'Reconciliation', 'Other'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'rule_breached', label: 'Rule Breached', type: 'text', placeholder: 'e.g. CASS 7.13.4R' },
        { id: 'fca_notified', label: 'FCA Notified?', type: 'select', options: ['Yes', 'No', 'Not Required'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'notification_required', label: 'Notification Required?', type: 'select', options: ['Yes', 'No', 'Under Review'] },
        { id: 'notification_date', label: 'Notification Date', type: 'date' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'remediation_status', label: 'Remediation Status', type: 'select', options: ['Open', 'Monitoring', 'Closed'] },
      ]},
      { row: null, fields: [
        { id: 'root_cause_analysis', label: 'Root Cause Analysis', type: 'textarea', placeholder: 'Process failure, system error, human error, governance gap...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'cass_oversight',
    title: 'CASS Oversight (COOF)',
    tag: 'COOF',
    tagClass: 'tag-cass',
    iconClass: 'cat-cass',
    icon: 'eye',
    desc: 'CASS Operational Oversight Function assessment — COOF individual competency, review frequency, board reporting evidence and outstanding recommendations.',
    regs: 'CASS 1A.3 · SM&CR · FIT 2.1 · COCON',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'coof_individual_name', label: 'COOF Individual Name', type: 'text', placeholder: 'Full name' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'coof_individual_qualified', label: 'COOF Individual Qualified?', type: 'select', options: ['Yes', 'No', 'In Progress'] },
        { id: 'coof_also_compliance_officer', label: 'COOF = Compliance Officer?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'last_coof_review_of_cass_date', label: 'Last COOF CASS Review', type: 'date' },
        { id: 'last_coof_report_to_board_date', label: 'Last COOF Report to Board', type: 'date' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'board_minutes_confirm_coof_report', label: 'Board Minutes Confirm Report?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'outstanding_coof_recommendations', label: 'Outstanding COOF Recommendations', type: 'textarea', placeholder: 'List any unimplemented COOF recommendations with target dates...', rows: 3 },
      ]},
    ],
  },
  // ── GOVERNANCE & CONTROL Operations ──────────────────────────────────────────
  {
    id: 'gc_policy_governance',
    title: 'Policy Governance',
    tag: 'POLICY GOV',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'clipboard',
    desc: 'Policy inventory, review cycles, compliance gaps, board approval status and staff attestation rates.',
    regs: 'COSO ERM · ISO 31000 · FCA SYSC · NIST CSF',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text', placeholder: 'Regulator reference' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'policy_total', label: 'Total Active Policies (KPI)', type: 'number', placeholder: '25' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'policy_current_pct', label: 'Policies Current / Reviewed % (KPI)', type: 'number', placeholder: '90' },
        { id: 'policy_attestation_rate', label: 'Staff Attestation Rate % (KPI)', type: 'number', placeholder: '85' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'policy_gaps_count', label: 'Policy Gaps Identified (KRI)', type: 'number', placeholder: '0' },
        { id: 'policy_exceptions_open', label: 'Open Exceptions (KRI)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'policy_board_approved', label: 'Board-Approved Policies?', type: 'select', options: ['Yes', 'No', 'Partial'] },
        { id: 'kri_overdue_reviews', label: 'Overdue Policy Reviews (KRI breach)', type: 'number', placeholder: '0' },
      ]},
      { row: null, fields: [
        { id: 'policy_notes', label: 'Policy Notes', type: 'textarea', placeholder: 'Key gaps, upcoming reviews, exceptions, escalation items...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'gc_risk_operations',
    title: 'Risk Operations',
    tag: 'RISK OPS',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'activity',
    desc: 'KRI/KPI monitoring, risk register status, appetite breaches, emerging risk scanning and trend analysis.',
    regs: 'COSO ERM · ISO 31000 · NIST RMF · FCA SYSC 7',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'risk_register_total', label: 'Total Risk Register Items (KPI)', type: 'number', placeholder: '50' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'risk_open_items', label: 'Open / Unresolved Risks (KPI)', type: 'number', placeholder: '5' },
        { id: 'risk_treatment_completion_pct', label: 'Treatment Plan Completion % (KPI)', type: 'number', placeholder: '80' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'kri_total', label: 'KRIs Monitored (KPI)', type: 'number', placeholder: '15' },
        { id: 'kri_amber', label: 'KRIs at Amber (KRI)', type: 'number', placeholder: '2' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'kri_red', label: 'KRIs at Red / Breach (KRI)', type: 'number', placeholder: '0' },
        { id: 'risk_appetite_breaches', label: 'Risk Appetite Breaches (KRI)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'risk_register_last_reviewed', label: 'Register Last Reviewed', type: 'date' },
        { id: 'risk_appetite_defined', label: 'Risk Appetite Defined?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'risk_ops_notes', label: 'Risk Operations Notes', type: 'textarea', placeholder: 'KRI breaches, emerging risks, appetite exceptions, treatment plan updates...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'gc_incident_oversight',
    title: 'Incident Oversight',
    tag: 'INCIDENT',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'alert',
    desc: 'Incident log, root cause analysis, remediation tracking, regulator notification and lessons learned.',
    regs: 'FCA SYSC · ISO 22301 · DORA Art.19 · NIST CSF',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'incident_total', label: 'Total Incidents in Period (KPI)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'incident_critical', label: 'Critical / High Incidents (KRI)', type: 'number', placeholder: '0' },
        { id: 'incident_mttr_days', label: 'Mean Time to Resolve Days (KPI)', type: 'number', placeholder: '5' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'regulator_notified', label: 'Regulator Notified?', type: 'select', options: ['Yes', 'No', 'N/A'] },
        { id: 'kri_overdue_incidents', label: 'Overdue Open Incidents (KRI breach)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'rca_completed', label: 'Root Cause Analysis Done?', type: 'select', options: ['Yes', 'No', 'In Progress'] },
        { id: 'lessons_learned_documented', label: 'Lessons Learned Documented?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'incident_notes', label: 'Incident Summary', type: 'textarea', placeholder: 'Key incidents, root causes, outstanding actions, regulatory notifications...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'gc_risk_intelligence',
    title: 'Risk Intelligence',
    tag: 'RISK INTEL',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'search',
    desc: 'Threat and regulatory intelligence feeds, emerging risk identification, regulatory change tracking and trend analysis.',
    regs: 'FCA Handbook · FATF · ISO 31000 · NIST CSF',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'intel_feeds_monitored', label: 'Intelligence Feeds Monitored (KPI)', type: 'number', placeholder: '10' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'intel_reports_produced', label: 'Intelligence Reports Produced (KPI)', type: 'number', placeholder: '4' },
        { id: 'regulatory_changes_tracked', label: 'Regulatory Changes Tracked (KPI)', type: 'number', placeholder: '8' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'emerging_risks_identified', label: 'Emerging Risks Identified (KRI)', type: 'number', placeholder: '2' },
        { id: 'kri_missed_reg_updates', label: 'Missed Regulatory Updates (KRI breach)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'intel_coverage_pct', label: 'Intelligence Coverage % (KPI)', type: 'number', placeholder: '90' },
        { id: 'horizon_scanning_active', label: 'Horizon Scanning Active?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'intel_notes', label: 'Risk Intelligence Notes', type: 'textarea', placeholder: 'Key intelligence findings, emerging regulatory risks, unaddressed items...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'gc_control_monitoring',
    title: 'Control Monitoring',
    tag: 'CTRL MON',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'eye',
    desc: 'Control inventory, effectiveness testing, failed controls, testing coverage and remediation status.',
    regs: 'COSO IC-IF · ISO 27001 · NIST CSF · SOC 2',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'controls_total', label: 'Total Controls in Inventory (KPI)', type: 'number', placeholder: '100' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'controls_effective_pct', label: 'Controls Effective % (KPI)', type: 'number', placeholder: '85' },
        { id: 'controls_tested_pct', label: 'Controls Tested This Period % (KPI)', type: 'number', placeholder: '75' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'controls_failed', label: 'Failed Controls (KRI)', type: 'number', placeholder: '0' },
        { id: 'controls_critical_failed', label: 'Critical Controls Failed (KRI breach)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'controls_overdue_testing', label: 'Controls Overdue Testing (KRI)', type: 'number', placeholder: '0' },
        { id: 'remediation_actions_open', label: 'Open Remediation Actions (KRI)', type: 'number', placeholder: '0' },
      ]},
      { row: null, fields: [
        { id: 'control_monitoring_notes', label: 'Control Monitoring Notes', type: 'textarea', placeholder: 'Failed controls, overdue tests, remediation priorities, design gaps...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'gc_control_automation',
    title: 'Control Automation',
    tag: 'CTRL AUTO',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'shield',
    desc: 'Automated control coverage, manual control migration programme and automation implementation KPIs.',
    regs: 'COSO IC-IF · NIST CSF · SOC 2 · DORA Art.6',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'controls_automated_pct', label: 'Controls Automated % (KPI)', type: 'number', placeholder: '40' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'automation_implemented_ytd', label: 'Controls Automated YTD (KPI)', type: 'number', placeholder: '5' },
        { id: 'automation_planned_pipeline', label: 'Controls in Automation Pipeline (KPI)', type: 'number', placeholder: '10' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'controls_manual_high_risk', label: 'Manual High-Risk Controls (KRI)', type: 'number', placeholder: '5' },
        { id: 'kri_unautomated_critical', label: 'Critical Controls Not Automated (KRI breach)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'automation_project_on_track', label: 'Automation Programme On Track?', type: 'select', options: ['Yes', 'No', 'At Risk'] },
        { id: 'grc_tool_integrated', label: 'GRC Tool Integration Active?', type: 'select', options: ['Yes', 'No', 'Partial'] },
      ]},
      { row: null, fields: [
        { id: 'automation_notes', label: 'Automation Notes', type: 'textarea', placeholder: 'Automation milestones, blockers, priority controls for migration...', rows: 3 },
      ]},
    ],
  },
  // ── IDENTITY, DATA & Third-Party Risk ─────────────────────────────────────────
  {
    id: 'idr_access_governance',
    title: 'Access Governance',
    tag: 'ACCESS GOV',
    tagClass: 'tag-idr',
    iconClass: 'cat-idr',
    icon: 'key',
    desc: 'User access lifecycle, access reviews, SoD conflict detection and recertification compliance.',
    regs: 'ISO 27001 A.9 · NIST AC · GDPR Art.25 · FCA SYSC',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'user_accounts_total', label: 'Total User Accounts (KPI)', type: 'number', placeholder: '500' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'access_reviews_completed_pct', label: 'Access Reviews Completed % (KPI)', type: 'number', placeholder: '90' },
        { id: 'recertification_rate_pct', label: 'Recertification Rate % (KPI)', type: 'number', placeholder: '95' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'orphaned_accounts', label: 'Orphaned Accounts (KRI)', type: 'number', placeholder: '0' },
        { id: 'sod_conflicts_open', label: 'Open SoD Conflicts (KRI)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'kri_overdue_access_reviews', label: 'Overdue Access Reviews (KRI breach)', type: 'number', placeholder: '0' },
        { id: 'access_provisioning_process', label: 'Formal Provisioning Process?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'access_gov_notes', label: 'Access Governance Notes', type: 'textarea', placeholder: 'Orphaned accounts, SoD issues, overdue reviews, access exceptions...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'idr_privileged_oversight',
    title: 'Privileged Access Oversight',
    tag: 'PAM',
    tagClass: 'tag-idr',
    iconClass: 'cat-idr',
    icon: 'lock',
    desc: 'Privileged access management (PAM) coverage, MFA enforcement, session recording and unmanaged account tracking.',
    regs: 'ISO 27001 A.9.4 · NIST AC-6 · CIS Control 5 · DORA Art.9',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'privileged_accounts_total', label: 'Total Privileged Accounts (KPI)', type: 'number', placeholder: '50' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'pam_coverage_pct', label: 'PAM Coverage % (KPI)', type: 'number', placeholder: '90' },
        { id: 'mfa_privileged_pct', label: 'MFA on Privileged Accounts % (KPI)', type: 'number', placeholder: '100' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'kri_unmanaged_privileged', label: 'Unmanaged Privileged Accounts (KRI breach)', type: 'number', placeholder: '0' },
        { id: 'session_recording_pct', label: 'Session Recording Coverage % (KPI)', type: 'number', placeholder: '80' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'pam_tool_deployed', label: 'PAM Tool Deployed?', type: 'select', options: ['Yes', 'No', 'Partial'] },
        { id: 'just_in_time_access', label: 'Just-In-Time Access Enabled?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'pam_notes', label: 'Privileged Access Notes', type: 'textarea', placeholder: 'PAM gaps, MFA exceptions, unmanaged accounts, session logging issues...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'idr_third_party_risk',
    title: 'Third-Party Risk',
    tag: 'TPRM',
    tagClass: 'tag-idr',
    iconClass: 'cat-idr',
    icon: 'users',
    desc: 'Vendor risk assessments, contract compliance, 4th-party dependencies and critical supplier monitoring.',
    regs: 'ISO 27036 · FCA PS26/2 · EBA GL/2019/02 · DORA Art.28',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'critical_vendors_total', label: 'Critical Vendors / Suppliers (KPI)', type: 'number', placeholder: '20' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'vendors_assessed_pct', label: 'Vendors Assessed % (KPI)', type: 'number', placeholder: '85' },
        { id: 'contract_compliance_pct', label: 'Contract Compliance % (KPI)', type: 'number', placeholder: '90' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'high_risk_vendors', label: 'High-Risk Vendors (KRI)', type: 'number', placeholder: '2' },
        { id: 'kri_unassessed_critical', label: 'Unassessed Critical Vendors (KRI breach)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'fourth_party_risk_considered', label: 'Fourth-Party Risk Mapped?', type: 'select', options: ['Yes', 'No', 'Partial'] },
        { id: 'vendor_assessments_overdue', label: 'Overdue Vendor Assessments (KRI)', type: 'number', placeholder: '0' },
      ]},
      { row: null, fields: [
        { id: 'tprm_notes', label: 'Third-Party Risk Notes', type: 'textarea', placeholder: 'High-risk vendors, overdue assessments, 4th-party exposures, contract gaps...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'idr_operational_risk',
    title: 'Operational Risk',
    tag: 'OPS RISK',
    tagClass: 'tag-idr',
    iconClass: 'cat-idr',
    icon: 'alert',
    desc: 'Operational risk events, loss events, BCP/DR testing status and RTO/RPO compliance tracking.',
    regs: 'Basel III · FCA PS21/3 · ISO 22301 · DORA Art.11',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'operational_risk_events', label: 'Operational Risk Events in Period (KPI)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'loss_events_total', label: 'Loss Events (KRI)', type: 'number', placeholder: '0' },
        { id: 'bcp_last_tested', label: 'BCP Last Tested', type: 'date' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'dr_last_tested', label: 'DR Last Tested', type: 'date' },
        { id: 'rto_compliance', label: 'RTO Compliance?', type: 'select', options: ['Yes', 'No', 'Not Tested'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'rpo_compliance', label: 'RPO Compliance?', type: 'select', options: ['Yes', 'No', 'Not Tested'] },
        { id: 'kri_bcp_testing_overdue', label: 'BCP/DR Testing Overdue? (KRI breach)', type: 'select', options: ['No', 'Yes'] },
      ]},
      { row: null, fields: [
        { id: 'ops_risk_notes', label: 'Operational Risk Notes', type: 'textarea', placeholder: 'Risk events, BCP gaps, RTO/RPO issues, loss events, remediation...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'idr_data_governance',
    title: 'Data Governance',
    tag: 'DATA GOV',
    tagClass: 'tag-idr',
    iconClass: 'cat-idr',
    icon: 'database',
    desc: 'Data classification coverage, retention compliance, GDPR/privacy incidents, DPO appointment and data quality KPIs.',
    regs: 'GDPR Art.5/13/37 · ISO 27701 · NIST PR.DS · FCA SYSC',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'data_classified_pct', label: 'Data Classified % (KPI)', type: 'number', placeholder: '80' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'data_retention_compliance_pct', label: 'Retention Policy Compliance % (KPI)', type: 'number', placeholder: '90' },
        { id: 'gdpr_incidents', label: 'GDPR / Privacy Incidents (KRI)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'dpo_appointed', label: 'DPO / Privacy Officer Appointed?', type: 'select', options: ['Yes', 'No', 'N/A'] },
        { id: 'data_breach_response_plan', label: 'Data Breach Response Plan?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'kri_unclassified_sensitive', label: 'Unclassified Sensitive Data Sets (KRI breach)', type: 'number', placeholder: '0' },
        { id: 'data_quality_score', label: 'Data Quality Score 1-10 (KPI)', type: 'number', placeholder: '8' },
      ]},
      { row: null, fields: [
        { id: 'data_gov_notes', label: 'Data Governance Notes', type: 'textarea', placeholder: 'Classification gaps, GDPR incidents, DPO actions, retention issues...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'idr_regulatory_risk',
    title: 'Regulatory Risk',
    tag: 'REG RISK',
    tagClass: 'tag-idr',
    iconClass: 'cat-idr',
    icon: 'globe',
    desc: 'Regulatory obligation tracking, compliance gap monitoring, enforcement actions and regulatory change implementation rate.',
    regs: 'FCA Handbook · EBA · BCBS · FATF Recommendations',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'regulatory_obligations_tracked', label: 'Regulatory Obligations Tracked (KPI)', type: 'number', placeholder: '50' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'compliance_gaps_total', label: 'Open Compliance Gaps (KRI)', type: 'number', placeholder: '0' },
        { id: 'reg_change_implementation_pct', label: 'Reg Change Implementation % (KPI)', type: 'number', placeholder: '90' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'enforcement_actions_open', label: 'Open Enforcement Actions (KRI breach)', type: 'number', placeholder: '0' },
        { id: 'fines_ytd', label: 'Regulatory Fines YTD', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'kri_missed_deadlines', label: 'Missed Regulatory Deadlines (KRI breach)', type: 'number', placeholder: '0' },
        { id: 'regulatory_horizon_scanning', label: 'Horizon Scanning Active?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'reg_risk_notes', label: 'Regulatory Risk Notes', type: 'textarea', placeholder: 'Compliance gaps, missed deadlines, enforcement actions, change pipeline...', rows: 3 },
      ]},
    ],
  },
  // ── Governance Risk & Compliance ─────────────────────────────────────────────
  {
    id: 'grc_enterprise_risk',
    title: 'Enterprise Risk Management',
    tag: 'ERM',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'trendingup',
    desc: 'Enterprise risk register, strategic risk management, residual risk ratings and risk appetite compliance.',
    regs: 'COSO ERM 2017 · ISO 31000 · Basel III · FCA ICARA',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'enterprise_risks_total', label: 'Enterprise Risk Register Items (KPI)', type: 'number', placeholder: '30' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'strategic_risks_open', label: 'Strategic Risks Open (KPI)', type: 'number', placeholder: '5' },
        { id: 'risk_appetite_compliance_pct', label: 'Risk Appetite Compliance % (KPI)', type: 'number', placeholder: '90' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'kri_unowned_strategic_risks', label: 'Unowned Strategic Risks (KRI breach)', type: 'number', placeholder: '0' },
        { id: 'risk_treatment_completion_pct', label: 'Risk Treatment Completion % (KPI)', type: 'number', placeholder: '80' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'residual_risk_rating', label: 'Average Residual Risk Rating', type: 'select', options: ['Low', 'Medium', 'High', 'Critical'] },
        { id: 'board_risk_committee_active', label: 'Board Risk Committee Active?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'erm_notes', label: 'Enterprise Risk Notes', type: 'textarea', placeholder: 'Strategic risks, appetite breaches, unowned items, board escalations...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'grc_compliance_mgmt',
    title: 'Compliance Management',
    tag: 'COMPLIANCE',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'clipboard',
    desc: 'Compliance obligations, compliance gap analysis, regulatory fines, training completion and pending enforcement tracking.',
    regs: 'FCA SYSC 6 · ISO 37301 · ACFE · Sarbanes-Oxley',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'compliance_obligations_total', label: 'Compliance Obligations Tracked (KPI)', type: 'number', placeholder: '60' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'compliance_gaps_total', label: 'Open Compliance Gaps (KRI)', type: 'number', placeholder: '0' },
        { id: 'compliance_training_pct', label: 'Compliance Training Completion % (KPI)', type: 'number', placeholder: '90' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'fines_ytd', label: 'Regulatory Fines YTD', type: 'number', placeholder: '0' },
        { id: 'pending_enforcement_actions', label: 'Pending Enforcement Actions (KRI breach)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'compliance_monitoring_active', label: 'Ongoing Compliance Monitoring?', type: 'select', options: ['Yes', 'No', 'Partial'] },
        { id: 'compliance_officer_appointed', label: 'Compliance Officer Appointed?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'compliance_notes', label: 'Compliance Management Notes', type: 'textarea', placeholder: 'Compliance gaps, fine context, enforcement actions, training gaps...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'grc_policy_management',
    title: 'Policy Management',
    tag: 'POLICY MGMT',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'target',
    desc: 'Policy library governance, review schedule adherence, exception management and policy owner accountability.',
    regs: 'ISO 37301 · FCA SYSC · COSO IC-IF · NIST SP 800-53',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'policies_total', label: 'Total Policies in Library (KPI)', type: 'number', placeholder: '40' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'policies_current_pct', label: 'Policies Current % (KPI)', type: 'number', placeholder: '90' },
        { id: 'policy_review_backlog', label: 'Policy Review Backlog (KRI)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'policy_exceptions_open', label: 'Open Policy Exceptions (KRI)', type: 'number', placeholder: '0' },
        { id: 'kri_outdated_critical_policies', label: 'Outdated Critical Policies (KRI breach)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'policy_owner_assigned_pct', label: 'Policies with Named Owners % (KPI)', type: 'number', placeholder: '100' },
        { id: 'policy_library_tool', label: 'Policy Management Tool Active?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'policy_mgmt_notes', label: 'Policy Management Notes', type: 'textarea', placeholder: 'Outdated policies, missing owners, exception details, review schedule...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'grc_third_party_oversight',
    title: 'Third-Party Oversight',
    tag: 'TPO',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'user',
    desc: 'Critical supplier monitoring, 4th-party risk identification, outsourcing register and supply chain governance.',
    regs: 'FCA PS26/2 · EBA GL/2019/02 · DORA Art.28-44 · ISO 27036',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'critical_suppliers_monitored', label: 'Critical Suppliers Monitored (KPI)', type: 'number', placeholder: '15' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'supplier_risk_assessments_pct', label: 'Supplier Assessments Complete % (KPI)', type: 'number', placeholder: '90' },
        { id: 'fourth_party_risks_identified', label: 'Fourth-Party Risks Identified (KRI)', type: 'number', placeholder: '2' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'kri_unmonitored_critical', label: 'Unmonitored Critical Suppliers (KRI breach)', type: 'number', placeholder: '0' },
        { id: 'outsourcing_register_current', label: 'Outsourcing Register Current?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'exit_plans_documented', label: 'Exit Plans Documented?', type: 'select', options: ['Yes', 'Partial', 'No'] },
        { id: 'concentration_risk_assessed', label: 'Concentration Risk Assessed?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'tpo_notes', label: 'Third-Party Oversight Notes', type: 'textarea', placeholder: 'Key supplier risks, 4th-party exposures, exit plan gaps, concentration issues...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'grc_awareness_training',
    title: 'Awareness & Training',
    tag: 'TRAINING',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'bell',
    desc: 'Security & compliance training completion, phishing simulation results, awareness campaigns and mandatory training KRIs.',
    regs: 'FCA SYSC 5 · NIST AT-2 · ISO 27001 A.7.2.2 · GDPR Art.39',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'training_completion_pct', label: 'Training Completion % (KPI)', type: 'number', placeholder: '90' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'mandatory_training_overdue', label: 'Mandatory Training Overdue (KRI)', type: 'number', placeholder: '0' },
        { id: 'phishing_test_pass_rate_pct', label: 'Phishing Simulation Pass Rate % (KPI)', type: 'number', placeholder: '90' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'awareness_campaigns_ytd', label: 'Awareness Campaigns YTD (KPI)', type: 'number', placeholder: '4' },
        { id: 'kri_low_completion_critical', label: 'Critical Roles Below Threshold (KRI breach)', type: 'number', placeholder: '0' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'high_risk_role_completion_pct', label: 'High-Risk Role Completion % (KPI)', type: 'number', placeholder: '100' },
        { id: 'training_platform_active', label: 'LMS / Training Platform Active?', type: 'select', options: ['Yes', 'No'] },
      ]},
      { row: null, fields: [
        { id: 'training_notes', label: 'Awareness & Training Notes', type: 'textarea', placeholder: 'Completion gaps, phishing results, upcoming campaigns, high-risk role status...', rows: 3 },
      ]},
    ],
  },
  {
    id: 'grc_executive_reporting',
    title: 'Executive Reporting',
    tag: 'EXEC REPORT',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'barchart',
    desc: 'Board-level GRC reporting, dashboard accuracy, KPI/KRI reporting cadence and exec pack delivery compliance.',
    regs: 'FCA SYSC 4 · COSO ERM · ISO 31000 · SM&CR Senior Function',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'Body Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'board_reports_on_time_pct', label: 'Board Reports On-Time % (KPI)', type: 'number', placeholder: '100' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'dashboard_accuracy_pct', label: 'Dashboard / MI Accuracy % (KPI)', type: 'number', placeholder: '95' },
        { id: 'kri_kpi_reporting_cadence_met', label: 'KPI/KRI Reporting Cadence Met?', type: 'select', options: ['Yes', 'No', 'Partial'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'kri_late_board_reports', label: 'Late Board Reports (KRI breach)', type: 'number', placeholder: '0' },
        { id: 'exec_reporting_frequency', label: 'Reporting Frequency', type: 'select', options: ['Monthly', 'Quarterly', 'Ad Hoc'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'last_board_report_date', label: 'Last Board Report Date', type: 'date' },
        { id: 'next_board_report_date', label: 'Next Board Report Date', type: 'date' },
      ]},
      { row: null, fields: [
        { id: 'exec_reporting_notes', label: 'Executive Reporting Notes', type: 'textarea', placeholder: 'Late pack issues, dashboard gaps, board feedback, escalation items...', rows: 3 },
      ]},
    ],
  },
  // ── Threat & Security Reports (all regions) ───────────────────────────────
  {
    id: 'threat_intelligence',
    title: 'Threat Intelligence -- Banking',
    tag: 'INTEL',
    tagClass: 'tag-intel',
    iconClass: 'cat-intel',
    icon: 'target',
    desc: 'Sector threat landscape: fraud typologies, insider risk, sanctions evasion, emerging attack vectors.',
    regs: 'FCA SYSC - OFSI - SM&CR',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'business_lines', label: 'Business Lines', type: 'text', placeholder: 'Retail Banking, Wealth Management, Custody...' },
        { id: 'geographic_footprint', label: 'Geographic Footprint', type: 'text', placeholder: 'UK, EU, APAC, Middle East...' },
      ]},
      { row: null, fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q3 2026' },
      ]},
    ],
  },
  {
    id: 'cyber_threat_assessment',
    title: 'Cyber Threat Assessment',
    tag: 'CBEST',
    tagClass: 'tag-cyber',
    iconClass: 'cat-cyber',
    icon: 'shield',
    desc: 'FCA CBEST, PS21/3 operational resilience. Pen test status, MFA, endpoint protection scoring.',
    regs: 'FCA PS21/3 - CBEST - SYSC',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'cbest_assessment_completed', label: 'CBEST Assessment Completed?', type: 'select', options: ['true', 'false'] },
        { id: 'last_cbest_date', label: 'Last CBEST Date', type: 'date' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'ibs_identified', label: 'Important Business Services Identified?', type: 'select', options: ['true', 'false'] },
        { id: 'impact_tolerances_set', label: 'Impact Tolerances Set?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'scenario_testing_completed', label: 'Scenario Testing Completed?', type: 'select', options: ['true', 'false'] },
        { id: 'mfa_on_critical_systems', label: 'MFA on Critical Systems?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'privileged_access_management', label: 'Privileged Access Management?', type: 'select', options: ['true', 'false'] },
        { id: 'cyber_incident_response_plan_exists', label: 'Cyber IR Plan Exists?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'cyber_response_plan_tested', label: 'Cyber IR Plan Tested?', type: 'select', options: ['true', 'false'] },
        { id: 'third_party_cyber_risk_assessed', label: 'Third-Party Cyber Risk Assessed?', type: 'select', options: ['true', 'false'] },
      ]},
    ],
  },
  {
    id: 'fca_incident_response',
    title: 'FCA Incident Response',
    tag: 'FCA 24HR',
    tagClass: 'tag-fca',
    iconClass: 'cat-fca',
    icon: 'bell',
    desc: 'FCA 24-hour operational incident reporting (PS26/2), CASS breach procedures, remediation.',
    regs: 'PS26/2 - FCA SUP - CASS - UK GDPR',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'incident_type', label: 'Incident Type', type: 'select', options: ['CASS Breach', 'Cyber Incident', 'Data Breach', 'Operational Failure', 'Fraud', 'Other'] },
        { id: 'incident_datetime', label: 'Incident Date & Time', type: 'datetime-local', required: true },
      ]},
      { row: 'cols-2', fields: [
        { id: 'fca_notified', label: 'FCA Notified?', type: 'select', options: ['false', 'true'] },
        { id: 'fca_notification_datetime', label: 'FCA Notification Date & Time', type: 'datetime-local' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'fca_notification_reference', label: 'FCA Notification Reference', type: 'text', placeholder: 'Reference number if available' },
        { id: 'ico_notified', label: 'ICO Notified?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'incident_contained', label: 'Incident Contained?', type: 'select', options: ['false', 'true'] },
        { id: 'containment_date', label: 'Containment Date', type: 'date' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'clients_affected', label: 'Clients Affected', type: 'number', placeholder: '0' },
        { id: 'client_assets_affected', label: 'Client Assets Affected?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: null, fields: [
        { id: 'client_assets_amount', label: 'Client Assets Amount (if affected)', type: 'text', placeholder: 'e.g. GBP 2.5m' },
      ]},
      { row: null, fields: [
        { id: 'root_cause', label: 'Root Cause', type: 'textarea', placeholder: 'Identified or suspected root cause...', rows: 2 },
      ]},
      { row: null, fields: [
        { id: 'timeline', label: 'Incident Timeline', type: 'textarea', placeholder: 'Chronology of key events...', rows: 2 },
      ]},
      { row: null, fields: [
        { id: 'lessons_learned', label: 'Lessons Learned', type: 'textarea', placeholder: 'What has the firm learned from this incident?', rows: 2 },
      ]},
      { row: null, fields: [
        { id: 'remediation_actions', label: 'Remediation Actions', type: 'textarea', placeholder: 'Steps being taken to contain and remediate...', rows: 2 },
      ]},
    ],
  },
  {
    id: 'due_diligence',
    title: 'Due Diligence',
    tag: 'DD',
    tagClass: 'tag-fca',
    iconClass: 'cat-fca',
    icon: 'search',
    desc: 'FCA Fit & Proper assessment, third-party CASS 6 & 7 compliance, PEP/sanctions screening.',
    regs: 'FCA FIT - CASS 6 - CASS 7 - OFSI',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'subject_name', label: 'Subject Name', type: 'text', required: true, placeholder: 'Entity or individual' },
        { id: 'subject_type', label: 'Subject Type', type: 'select', options: ['Third-Party Custodian', 'Counterparty', 'Senior Manager', 'Supplier', 'JV Partner'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'purpose', label: 'Purpose of Review', type: 'text', placeholder: 'e.g. New supplier onboarding, SMF appointment...' },
        { id: 'fca_frn_or_irn', label: 'FCA FRN', type: 'text', placeholder: 'FRN or IRN if applicable' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'fca_registration_required', label: 'FCA Registration Required?', type: 'select', options: ['true', 'false'] },
        { id: 'fca_registered', label: 'FCA Registered?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'supplier_fca_authorised', label: 'Supplier FCA Authorised?', type: 'select', options: ['true', 'false'] },
        { id: 'written_agreement_in_place', label: 'Written Agreement in Place?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'sanctions_match', label: 'Sanctions Match Found?', type: 'select', options: ['false', 'true'] },
        { id: 'criminal_convictions', label: 'Criminal Convictions?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'ccjs_or_bankruptcy', label: 'CCJs or Bankruptcy?', type: 'select', options: ['false', 'true'] },
        { id: 'prior_regulatory_actions', label: 'Prior Regulatory Actions?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'active_fca_ban_or_prohibition', label: 'Active FCA Ban / Prohibition?', type: 'select', options: ['false', 'true'] },
        { id: 'professional_qualifications_verified', label: 'Qualifications Verified?', type: 'select', options: ['true', 'false'] },
      ]},
    ],
  },
  {
    id: 'country_risk',
    title: 'Country Risk',
    tag: 'SANCTIONS',
    tagClass: 'tag-risk',
    iconClass: 'cat-risk',
    icon: 'globe',
    desc: 'Cross-border client asset risk, sanctions regimes (OFSI/OFAC), AML risk rating, local custody.',
    regs: 'OFSI - OFAC - FATF - CASS',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'country', label: 'Country', type: 'text', required: true, placeholder: 'Russia, UAE, Cayman Islands...' },
        { id: 'purpose', label: 'Purpose of Assessment', type: 'text', placeholder: 'e.g. Client onboarding, investment, correspondent banking' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'sanctions_applicable', label: 'Sanctions Applicable?', type: 'select', options: ['false', 'true'] },
        { id: 'fatf_grey_list', label: 'FATF Grey / Black List?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'corruption_perceptions_index_score', label: 'CPI Score (0-100)', type: 'number', placeholder: '50' },
        { id: 'political_stability', label: 'Political Stability', type: 'select', options: ['Stable', 'Moderate', 'Unstable', 'Failed State'] },
      ]},
      { row: null, fields: [
        { id: 'fca_prior_concern', label: 'FCA Prior Concern about this Country?', type: 'select', options: ['false', 'true'] },
      ]},
    ],
  },
  {
    id: 'executive_protection',
    title: 'Executive Protection (SM&CR)',
    tag: 'SM&CR',
    tagClass: 'tag-exec',
    iconClass: 'cat-exec',
    icon: 'user',
    desc: 'Senior Manager risk briefings, SM&CR mapping, prescribed responsibilities, certification regime.',
    regs: 'SM&CR - FCA FIT - COCON',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'subject_name', label: 'Subject Name', type: 'text', required: true, placeholder: 'Full name of Senior Manager' },
        { id: 'subject_role', label: 'Subject Role', type: 'text', placeholder: 'CEO, CFO, CRO, SMF holder...' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text' },
        { id: 'frn', label: 'FCA FRN', type: 'text' },
      ]},
      { row: null, fields: [
        { id: 'smf_functions', label: 'SMF Functions Held', type: 'text', placeholder: 'e.g. SMF1 (CEO), SMF4 (Chief Risk), SMF16 (Compliance)...' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'public_profile_level', label: 'Public Profile Level', type: 'select', options: ['High', 'Medium', 'Low'] },
        { id: 'international_travel_frequency', label: 'International Travel Frequency', type: 'select', options: ['Frequent', 'Occasional', 'Rare', 'Never'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'travel_destinations', label: 'Travel Destinations', type: 'text', placeholder: 'Countries or regions visited...' },
        { id: 'home_working', label: 'Home Working?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'known_threats_or_incidents', label: 'Known Threats or Incidents?', type: 'select', options: ['false', 'true'] },
        { id: 'harassment_or_protest_targeting', label: 'Harassment / Protest Targeting?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'digital_footprint_concerns', label: 'Digital Footprint Concerns?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: null, fields: [
        { id: 'protective_measures_in_place', label: 'Protective Measures in Place', type: 'textarea', placeholder: 'Describe existing security arrangements...', rows: 2 },
      ]},
    ],
  },
  {
    id: 'physical_security_audit',
    title: 'Physical Security Audit',
    tag: 'PHYSICAL',
    tagClass: 'tag-phys',
    iconClass: 'cat-phys',
    icon: 'building',
    desc: 'Branch / office / data centre -- access control, CCTV, alarms, FCA operational resilience.',
    regs: 'FCA PS21/3 - NPSA - CPNI',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'premises_type', label: 'Premises Type', type: 'select', options: ['Branch', 'Head Office', 'Data Centre', 'Vault', 'Disaster Recovery Site'] },
        { id: 'address', label: 'Address', type: 'text', placeholder: 'Full premises address' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'access_control_in_place', label: 'Access Control?', type: 'select', options: ['true', 'false'] },
        { id: 'access_control_type', label: 'Access Control Type', type: 'text', placeholder: 'Fob, Biometric, PIN...' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'cctv_coverage', label: 'CCTV Coverage?', type: 'select', options: ['true', 'false'] },
        { id: 'cctv_areas_covered', label: 'CCTV Areas', type: 'text', placeholder: 'Reception, Server Room...' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'intruder_alarm', label: 'Intruder Alarm?', type: 'select', options: ['true', 'false'] },
        { id: 'alarm_standard', label: 'Alarm Standard', type: 'text', placeholder: 'PD 6662, BS 8243...' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'security_personnel_on_site', label: 'Security Personnel?', type: 'select', options: ['true', 'false'] },
        { id: 'security_hours', label: 'Security Hours', type: 'text', placeholder: '24/7, 09:00-18:00...' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'perimeter_security', label: 'Perimeter Security?', type: 'select', options: ['true', 'false'] },
        { id: 'visitor_management_process', label: 'Visitor Management?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'secure_document_disposal', label: 'Secure Doc Disposal?', type: 'select', options: ['true', 'false'] },
        { id: 'business_continuity_plan_for_premises', label: 'BCP for Premises?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'last_physical_security_review_date', label: 'Last Security Review', type: 'date' },
        { id: 'prior_incidents', label: 'Prior Incidents', type: 'text', placeholder: 'Leave blank if none' },
      ]},
      { row: null, fields: [
        { id: 'prior_incidents_remediated', label: 'Prior Incidents Remediated?', type: 'select', options: ['true', 'false'] },
      ]},
    ],
  },
  {
    id: 'grc_report',
    title: 'GRC Intelligence Report',
    tag: 'GRC',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'target',
    desc: 'Governance, Risk & Compliance maturity assessment — OCEG/COSO methodology, FCA expectations, SMCR alignment.',
    regs: 'FCA PS26/2 - SM&CR - OCEG - ISO 31000',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', placeholder: 'e.g. Meridian Capital Partners Ltd', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text', placeholder: '123456' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q3 2026' },
        { id: 'grc_platform_in_use', label: 'GRC Platform in Use?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'governance_board_oversight', label: 'Board GRC Oversight Level', type: 'select', options: ['strong', 'adequate', 'weak'] },
        { id: 'governance_policy_doc_current', label: 'Policy Documents Current?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'governance_policy_comprehension_rate', label: 'Policy Comprehension Rate (%)', type: 'number', placeholder: '85' },
        { id: 'governance_decision_framework', label: 'Governance Decision Framework', type: 'select', options: ['formal', 'informal', 'none'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'risk_appetite_defined', label: 'Risk Appetite Defined?', type: 'select', options: ['true', 'false'] },
        { id: 'risk_register_maintained', label: 'Risk Register Maintained?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'risk_register_last_reviewed', label: 'Risk Register Last Reviewed', type: 'date' },
        { id: 'risk_open_items', label: 'Open Risk Items', type: 'number', placeholder: '12' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'risk_critical_items', label: 'Critical / HIGH Risk Items', type: 'number', placeholder: '2' },
        { id: 'risk_identification_process', label: 'Risk Identification Process', type: 'select', options: ['automated', 'manual', 'none'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'third_party_risk_assessed', label: 'Third-Party Risk Assessed?', type: 'select', options: ['true', 'false'] },
        { id: 'compliance_regulatory_monitoring', label: 'Regulatory Change Monitoring', type: 'select', options: ['automated', 'manual', 'none'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'compliance_training_completion_rate', label: 'Training Completion Rate (%)', type: 'number', placeholder: '90' },
        { id: 'compliance_control_effectiveness', label: 'Control Effectiveness (%)', type: 'number', placeholder: '78' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'compliance_audit_findings_open', label: 'Open Audit Findings', type: 'number', placeholder: '3' },
        { id: 'fca_regulatory_changes_tracked', label: 'FCA Changes Tracked?', type: 'select', options: ['true', 'false'] },
      ]},
    ],
  },
  {
    id: 'world_report',
    title: 'ExecCom Region World Report',
    tag: 'GRC',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'globe',
    desc: 'Multi-region executive intelligence briefing — FATF blacklist, enforcement actions, regional MI feeds and live daily intelligence across all GovRisk regions.',
    regs: 'FATF · FCA · ESMA · OFSI · FinCEN · AMLD6',
    href: '/world-report',
  },
  {
    id: 'cyber_world_report',
    title: 'Cyber Intelligence World Report',
    tag: 'CYBER',
    tagClass: 'tag-cyber',
    iconClass: 'cat-cyber',
    icon: 'shield',
    desc: 'Global cyber threat intelligence from national cyber bodies — NCSC, CISA, ENISA, JPCERT/CC, ASD/ACSC, ngCERT and partners across all six GovRisk regions.',
    regs: 'NCSC · CISA · ENISA · JPCERT/CC · ASD/ACSC · ngCERT',
    href: '/cyber-world-report',
  },
  {
    id: 'blacklist_report',
    title: 'FATF Blacklist Intelligence Report',
    tag: 'AML/CFT',
    tagClass: 'tag-risk',
    iconClass: 'cat-risk',
    icon: 'alert',
    desc: 'FATF jurisdictional risk, EDD obligations, AML/CFT controls, SAR assessment and correspondent banking screening under UK MLR 2017.',
    regs: 'FATF 40 Recs - UK MLR 2017 - POCA 2002 - OFSI - FCA FCG',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', placeholder: 'e.g. Meridian Capital Partners Ltd', required: true },
        { id: 'frn', label: 'FCA FRN', type: 'text', placeholder: '123456' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'counterparty_name', label: 'Counterparty / Subject Name', type: 'text', placeholder: 'e.g. XYZ Bank Ltd', required: true },
        { id: 'counterparty_type', label: 'Counterparty Type', type: 'select', options: ['Direct Client', 'Correspondent Bank', 'Trade Finance', 'Investment', 'Payment Processing'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'client_category', label: 'Client Category', type: 'select', options: ['Institutional', 'Retail', 'PEP', 'Charity / NPO', 'High Net Worth', 'Shell / Holding Company'] },
        { id: 'transaction_type', label: 'Transaction Type', type: 'text', placeholder: 'e.g. Trade Finance — Letter of Credit' },
      ]},
      { row: null, fields: [
        { id: 'countries_involved', label: 'Countries Involved (comma-separated)', type: 'text', placeholder: 'e.g. Nigeria, Dubai, UK', required: true },
      ]},
      { row: 'cols-2', fields: [
        { id: 'assessment_period', label: 'Assessment Period', type: 'text', placeholder: 'e.g. Q4 2026' },
        { id: 'edd_procedures_in_place', label: 'EDD Procedures in Place?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'sanctions_screening_performed', label: 'Sanctions Screening Performed?', type: 'select', options: ['true', 'false'] },
        { id: 'sanctions_screening_tool', label: 'Screening Tool Used', type: 'text', placeholder: 'e.g. WorldCheck, ComplyAdvantage' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'pep_screening_performed', label: 'PEP Screening Performed?', type: 'select', options: ['true', 'false'] },
        { id: 'adverse_media_screening', label: 'Adverse Media Screening?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'source_of_funds_verified', label: 'Source of Funds Verified?', type: 'select', options: ['true', 'false'] },
        { id: 'beneficial_owner_identified', label: 'Beneficial Owner (UBO) Identified?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'sar_filing_required', label: 'SAR Filing Required?', type: 'select', options: ['false', 'true'] },
        { id: 'sar_filed', label: 'SAR Filed with NCA?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'aml_training_completion_rate', label: 'AML Training Completion Rate (%)', type: 'number', placeholder: '92' },
        { id: 'last_aml_risk_assessment_date', label: 'Last Firm-Wide AML Risk Assessment', type: 'date' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'correspondent_bank_relationships', label: 'Correspondent Bank Relationships?', type: 'select', options: ['false', 'true'] },
        { id: 'correspondent_bank_in_listed_jurisdiction', label: 'Corr. Bank in FATF-Listed Jurisdiction?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: null, fields: [
        { id: 'shell_bank_check_performed', label: 'Shell Bank Check Performed?', type: 'select', options: ['true', 'false'] },
      ]},
    ],
  },
  {
    id: 'grc_templates',
    title: 'GRC Templates & Platform Guide',
    tag: 'RESOURCE',
    tagClass: 'tag-grc',
    iconClass: 'cat-grc',
    icon: 'clipboard',
    desc: 'GRC toolkit',
    regs: 'ISO 27001 - DORA - GDPR - SOC 2 - NIST',
    href: '/grc-templates',
    fields: [],
  },
  // ── Quantum Computing Reports ────────────────────────────────────────────────
  {
    id: 'pqc_readiness',
    title: 'PQC Readiness Assessment',
    tag: 'QUANTUM',
    tagClass: 'tag-cyber',
    iconClass: 'cat-cyber',
    icon: 'shield',
    desc: 'Post-Quantum Cryptography gap analysis. RSA/ECC vulnerability, NIST FIPS 203/204/205 migration, HNDL data exposure, HSM readiness.',
    regs: 'NCSC PQC 2024 - NIST FIPS 203/204/205 - FCA PS21/3 - UK GDPR Art.32',
    group: 'Cyber & Operational Security',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN / Reg Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'rsa_in_use', label: 'RSA Key Exchange / Signing in Use?', type: 'select', options: ['true', 'false'] },
        { id: 'ecc_in_use', label: 'ECC (ECDH / ECDSA) in Use?', type: 'select', options: ['true', 'false'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'cryptographic_inventory_exists', label: 'Cryptographic Inventory Exists?', type: 'select', options: ['false', 'true'] },
        { id: 'nist_pqc_standards_adopted', label: 'NIST PQC Standards Adopted (FIPS 203/204/205)?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'pqc_migration_plan_exists', label: 'PQC Migration Plan Approved?', type: 'select', options: ['false', 'true'] },
        { id: 'crypto_agility_framework', label: 'Crypto Agility Framework in Place?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'harvest_now_decrypt_later_assessed', label: 'HNDL Data Exposure Assessed?', type: 'select', options: ['false', 'true'] },
        { id: 'long_lived_sensitive_data_exists', label: 'Long-Lived Sensitive Data (10+ yr)?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'vendor_pqc_roadmap_confirmed', label: 'Vendor PQC Roadmaps Confirmed?', type: 'select', options: ['false', 'true'] },
        { id: 'hsm_supports_pqc', label: 'HSMs Support NIST PQC Algorithms?', type: 'select', options: ['false', 'true'] },
      ]},
    ],
  },
  {
    id: 'quantum_threat_briefing',
    title: 'Quantum Threat Briefing',
    tag: 'EXEC INTEL',
    tagClass: 'tag-intel',
    iconClass: 'cat-intel',
    icon: 'target',
    desc: 'Board-level quantum computing threat intelligence. Q-Day timeline, cryptographic exposure, HNDL risk, payment system risk, sovereign CRQC threat.',
    regs: 'NCSC · Bank of England (2023) · FCA PS21/3 · SM&CR · DORA Art.5',
    group: 'Threat & Security Intelligence',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN / Reg Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'executive_audience', label: 'Target Audience', type: 'select', options: ['Board', 'CEO', 'CRO', 'CTO', 'CISO', 'CFO', 'General Counsel'] },
        { id: 'quantum_timeline_horizon', label: 'Q-Day Planning Horizon', type: 'select', options: ['2030', '2035', '2040'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'quantum_risk_on_risk_register', label: 'Quantum Risk on Risk Register?', type: 'select', options: ['false', 'true'] },
        { id: 'board_briefed_on_quantum', label: 'Board Briefed on Quantum Threat?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'quantum_workstream_owner_assigned', label: 'Named CISO/CTO Owner Assigned?', type: 'select', options: ['false', 'true'] },
        { id: 'payment_system_quantum_exposure_assessed', label: 'Payment System Exposure Assessed?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'regulatory_data_retention_quantum_risk_assessed', label: 'AML / Retained Data Risk Assessed?', type: 'select', options: ['false', 'true'] },
        { id: 'q_day_timeline_planned', label: 'Q-Day Timeline Planned?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'ncsc_pqc_guidance_adopted', label: 'NCSC PQC Guidance Adopted?', type: 'select', options: ['false', 'true'] },
        { id: 'quantum_safe_communications_tested', label: 'Quantum-Safe TLS Tested?', type: 'select', options: ['false', 'true'] },
      ]},
    ],
  },
  {
    id: 'quantum_risk_stress_test',
    title: 'Quantum Risk Stress Test',
    tag: 'STRESS TEST',
    tagClass: 'tag-risk',
    iconClass: 'cat-risk',
    icon: 'activity',
    desc: 'Quantum-enhanced portfolio stress testing. Q-Day scenarios, cryptographic cascade risk, sovereign CRQC exposure, AI-augmented tail risk analysis.',
    regs: 'FCA Stress Testing · PRA SS1/19 · BCBS 239 · Bank of England QC 2023 · PS21/3',
    group: 'Risk & Governance',
    fields: [
      { row: 'cols-2', fields: [
        { id: 'firm_name', label: 'Firm Name', type: 'text', required: true },
        { id: 'frn', label: 'FCA FRN / Reg Ref', type: 'text' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'asset_classes', label: 'Asset Classes', type: 'text', placeholder: 'Fixed Income, Equities, Derivatives, FX...' },
        { id: 'portfolio_regions', label: 'Portfolio Regions', type: 'text', placeholder: 'UK, EU, US, APAC...' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'risk_model', label: 'Current Risk Model', type: 'select', options: ['VaR (99%, 10-day)', 'Expected Shortfall (CVaR)', 'Scenario Analysis', 'Historical Simulation', 'Monte Carlo'] },
        { id: 'last_stress_test_date', label: 'Last Stress Test Date', type: 'date' },
      ]},
      { row: 'cols-2', fields: [
        { id: 'quantum_scenarios_included', label: 'Q-Day Scenarios in Stress Framework?', type: 'select', options: ['false', 'true'] },
        { id: 'crypto_failure_scenario_modelled', label: 'Cryptographic Failure Scenario Modelled?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'tail_risk_scenarios_included', label: 'Tail Risk / EVT Scenarios Included?', type: 'select', options: ['false', 'true'] },
        { id: 'counterparty_quantum_exposure_assessed', label: 'Counterparty Quantum Exposure Assessed?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'sovereign_q_day_risk_assessed', label: 'Sovereign Q-Day Risk Assessed?', type: 'select', options: ['false', 'true'] },
        { id: 'rto_set_for_cryptographic_failure', label: 'RTO Set for Cryptographic Failure?', type: 'select', options: ['false', 'true'] },
      ]},
      { row: 'cols-2', fields: [
        { id: 'ai_augmented_scenarios_used', label: 'AI-Augmented Scenario Generation Used?', type: 'select', options: ['false', 'true'] },
        { id: 'largest_counterparty', label: 'Largest Counterparty / CCP', type: 'text', placeholder: 'e.g. LCH, Euroclear, DTCC' },
      ]},
    ],
  },
];

// -- GRC Stakeholder Lens Templates ------------------------------------------
const GRC_LENS_TEMPLATES = {
  'head-of-compliance': {
    label: 'Head of Compliance',
    icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    description: 'Policy adherence, training evidence, breach notification, control testing, regulatory horizon scanning',
    questions: [
      'Are all regulatory obligations assigned to a named owner with an escalation path?',
      'Which controls are past their review date — and who is accountable?',
      'Is compliance training completion documented for all regulated and certification staff?',
      'Are breach / near-miss notifications being filed within the FCA-required 72-hour window?',
      'Which policies have expired or not been reviewed within the last 12 months?',
    ],
    prefill: {
      governance_board_oversight: 'adequate',
      governance_policy_doc_current: 'true',
      governance_policy_comprehension_rate: '85',
      governance_decision_framework: 'informal',
      compliance_regulatory_monitoring: 'manual',
      compliance_training_completion_rate: '90',
      compliance_control_effectiveness: '78',
      compliance_audit_findings_open: '3',
      fca_regulatory_changes_tracked: 'true',
    },
  },
  'head-of-risk': {
    label: 'Head of Risk',
    icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
    description: 'Risk appetite vs exposure, risk register currency, critical open items, third-party risk, BCP/DR gaps',
    questions: [
      "Is the firm's risk exposure within the board-approved risk appetite statement?",
      'Which of the top-10 risks have no treatment plan or accountable owner?',
      'What is the residual risk score for critical processes after all controls apply?',
      'Which high-risk third-party vendors have no documented exit plan or contingency?',
      "Where do BCP / DR controls fall short of stated RTO/RPO requirements?",
    ],
    prefill: {
      risk_appetite_defined: 'true',
      risk_register_maintained: 'true',
      risk_identification_process: 'manual',
      risk_open_items: '12',
      risk_critical_items: '2',
      third_party_risk_assessed: 'true',
      governance_board_oversight: 'adequate',
      governance_decision_framework: 'informal',
    },
  },
  'auditor': {
    label: 'Auditor',
    icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>',
    description: 'Audit trail completeness, findings remediation, SoD conflicts, management sign-off, control testing evidence',
    questions: [
      'Is there a full, timestamped audit trail of all control changes?',
      'What is the remediation status for each finding from the most recent audit cycle?',
      'Are all SoD conflicts documented and risk-accepted by the Board or SMF?',
      'Is there formal evidence of management sign-off on each policy in force?',
      'What are the most recent control testing results and where were deficiencies identified?',
    ],
    prefill: {
      governance_board_oversight: 'strong',
      governance_policy_doc_current: 'true',
      governance_policy_comprehension_rate: '88',
      governance_decision_framework: 'formal',
      risk_appetite_defined: 'true',
      risk_register_maintained: 'true',
      risk_critical_items: '1',
      risk_open_items: '8',
      risk_identification_process: 'manual',
      third_party_risk_assessed: 'true',
      compliance_regulatory_monitoring: 'manual',
      compliance_training_completion_rate: '94',
      compliance_control_effectiveness: '82',
      compliance_audit_findings_open: '2',
      fca_regulatory_changes_tracked: 'true',
      grc_platform_in_use: 'false',
    },
  },
};

// -- Region selector ---------------------------------------------------------
const REGIONS = [
  { slug: 'uk',            flag: '🇬🇧', short: '🇬🇧 UK',          label: 'United Kingdom',  regs: 'FCA · CASS · SM&CR · Bank of England · PRA',
    flagHtml: '<svg class="rg-globe-xs" viewBox="0 0 60 60" fill="none" xmlns="http://www.w3.org/2000/svg"><rect width="60" height="60" fill="#012169"/><polygon points="0,0 7,0 60,54 60,60 53,60 0,6" fill="white"/><polygon points="53,0 60,0 60,6 7,60 0,60 0,54" fill="white"/><polygon points="0,0 3,0 30,28 30,32 0,7" fill="#C8102E"/><polygon points="57,0 60,0 60,7 30,32 30,28" fill="#C8102E"/><polygon points="0,53 0,60 3,60 30,32 30,28" fill="#C8102E"/><polygon points="57,60 60,60 60,53 30,28 30,32" fill="#C8102E"/><rect x="22" y="0" width="16" height="60" fill="white"/><rect x="0" y="21" width="60" height="18" fill="white"/><rect x="25" y="0" width="10" height="60" fill="#C8102E"/><rect x="0" y="25" width="60" height="10" fill="#C8102E"/></svg>',
  },
  { slug: 'north-america', flag: '🌎',  short: '🌎 N. America',    label: 'North America',   regs: 'Fed · SEC · OCC · FinCEN · OFAC · OSFI · FINTRAC' },
  { slug: 'latin-america', flag: '🌎',  short: '🌎 L. America',    label: 'Latin America',   regs: 'BCB · CVM · BANXICO · CNBV · SFC · CMF · GAFILAT' },
  { slug: 'asia-pacific',  flag: '🌏',  short: '🌏 Asia Pacific',  label: 'Asia-Pacific',    regs: 'MAS · HKMA · FSA · RBI · SEBI · ASIC · APRA' },
  { slug: 'africa',        flag: '🌍',  short: '🌍 Africa',        label: 'Africa',          regs: 'FSCA · CBN · CBK · CMA · GIABA · ESAAMLG' },
  { slug: 'europe',          flag: '🇪🇺', short: '🇪🇺 Europe',         label: 'Europe',               regs: 'ESMA · ECB · EBA · AMLA · BaFin · AMF · DORA · CSSF · CBI · FINMA',
    flagHtml: '<svg class="rg-globe-xs" viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg"><rect width="60" height="60" fill="#003399"/><g fill="#FFCC00" text-anchor="middle" dominant-baseline="central" font-size="6" font-family="serif"><text x="30" y="15">★</text><text x="37.5" y="17">★</text><text x="43" y="22.5">★</text><text x="45" y="30">★</text><text x="43" y="37.5">★</text><text x="37.5" y="43">★</text><text x="30" y="45">★</text><text x="22.5" y="43">★</text><text x="17" y="37.5">★</text><text x="15" y="30">★</text><text x="17" y="22.5">★</text><text x="22.5" y="17">★</text></g></svg>',
  },
  { slug: 'middle-east',    flag: '🕌',  short: '🕌 Middle East',      label: 'Middle East',          regs: 'CBUAE · SCA · DFSA · SAMA · CMA Saudi · QCB · QFCRA · CBB · CBK Kuwait · Bank of Israel · CBRT · BDDK' },
  { slug: 'south-asia',     flag: '🌏',  short: '🌏 South Asia',       label: 'South Asia',           regs: 'RBI · SEBI · IFSCA · SBP · SECP · Bangladesh Bank · CBSL · NRB Nepal · MMA Maldives' },
  { slug: 'southeast-asia', flag: '🌏',  short: '🌏 SE Asia',          label: 'Southeast Asia',       regs: 'MAS · BNM · SC Malaysia · Labuan FSA · BI · OJK · BOT · BSP · SBV · NBC Cambodia' },
  { slug: 'eastern-europe', flag: '🌍',  short: '🌍 E. Europe',        label: 'Eastern Europe',       regs: 'KNF Poland · CNB Czech · BNR Romania · NBU Ukraine · Bank of Russia · NBS Serbia · CBBH · CBK Kosovo' },
  { slug: 'nordic-baltic',  flag: '🌨️', short: '🌨️ Nordic-Baltic',   label: 'Nordic & Baltic',      regs: 'Finanstilsynet (NO/DK) · Finansinspektionen (SE) · Fin-FSA (FI) · CB Iceland · Finantsinspektsioon (EE)' },
  { slug: 'caribbean',      flag: '🌊',  short: '🌊 Caribbean',        label: 'Caribbean & Offshore', regs: 'ECCB · ECSRC · CIMA · BMA · SCB Bahamas · BVIFSC · FSC Jamaica · CBTT · TTSEC · CFATF' },
  { slug: 'oceania',        flag: '🦘',  short: '🦘 Oceania',          label: 'Oceania & Pacific',    regs: 'ASIC · APRA · RBA · AUSTRAC · RBNZ · FMA NZ' },
  { slug: 'central-america',flag: '🌎',  short: '🌎 C. America',       label: 'Central America',      regs: 'CNBV · Banxico · SSF El Salvador · SBP Panama · SMV Panama · SUGEF · CNBS Honduras · SIB Guatemala' },
  { slug: 'north-africa',   flag: '🌍',  short: '🌍 N. Africa',        label: 'North Africa',         regs: 'CBE · FRA Egypt · BAM Morocco · AMMC · BCT Tunisia · Bank of Algeria · CBL Libya · BCM Mauritania' },
  { slug: 'west-africa',    flag: '🌍',  short: '🌍 W. Africa',        label: 'West Africa',          regs: 'CBN · SEC Nigeria · BoG · SEC Ghana · BCEAO · CB-UMOA · AMF-UMOA · GIABA' },
  { slug: 'east-africa',    flag: '🌍',  short: '🌍 E. Africa',        label: 'East Africa',          regs: 'CBK · CMA Kenya · BNR Rwanda · NBE Ethiopia · ECMA Ethiopia · BoU · BoT · CMSA Tanzania' },
  { slug: 'southern-africa',flag: '🌍',  short: '🌍 S. Africa',        label: 'Southern Africa',      regs: 'SARB · PA · FSCA · BNA Angola · BoB Botswana · NBFIRA · BoN · NAMFISA · BoZ · RBZ · SECZ' },
  { slug: 'central-africa', flag: '🌍',  short: '🌍 C. Africa',        label: 'Central Africa',       regs: 'BEAC · COBAC · COSUMAF · BCC (DRC) · BCSTP' },
  { slug: 'central-asia',   flag: '🏔️', short: '🏔️ Central Asia',    label: 'Central Asia',         regs: 'NBK · ARDFM · AFSA (AIFC) · CBU Uzbekistan · NBKR · NBT Tajikistan · CBT Turkmenistan' },
  { slug: 'caucasus',       flag: '🏔️', short: '🏔️ Caucasus',        label: 'Caucasus',             regs: 'NBG Georgia · CBA Armenia · CBAR Azerbaijan' },
  { slug: 'indian-ocean',   flag: '🌊',  short: '🌊 Indian Ocean',     label: 'Indian Ocean Islands', regs: 'BOM Mauritius · FSC Mauritius · CBS Seychelles · FSA Seychelles · MMA Maldives · BCC Comoros' },
  { slug: 'pacific-islands',flag: '🏝️', short: '🏝️ Pacific Islands', label: 'Pacific Islands',      regs: 'RBF Fiji · BPNG · SCPNG · RBV · VFSC · CBSI · CBS Samoa · NRBT Tonga · FSC Cook Islands' },
];

let selectedRegion = 'uk';

function _regionCfg() { return REGIONS.find(r => r.slug === selectedRegion) || REGIONS[0]; }

// Regional card-title overrides for the 5 CASS report suite reports
const _CASS_TITLES = {
  cass_health_check:    {
    uk:'CASS Health Check', 'north-america':'SEC / BSA-AML Client Assets Health Check', 'latin-america':'BCB / CVM Client Funds Health Check', 'asia-pacific':'MAS / ASIC / HKMA Client Protection Check', europe:'MiCA / DORA Client Assets Health Check', africa:'FSCA / CBN / CBK Client Funds Health Check',
    'middle-east':'CBUAE / SAMA Client Assets Health Check', 'south-asia':'RBI / SEBI Client Funds Health Check', 'southeast-asia':'MAS / BNM Client Assets Health Check', 'eastern-europe':'KNF / CNB Client Assets Health Check',
    'nordic-baltic':'Finanstilsynet / FI Client Funds Health Check', 'caribbean':'ECCB / CIMA Client Funds Health Check', 'oceania':'ASIC / RBNZ Client Funds Health Check', 'central-america':'SUGEF / SBP Client Funds Health Check',
    'north-africa':'CBE / BAM Client Funds Health Check', 'west-africa':'CBN / BoG Client Funds Health Check', 'east-africa':'CBK / BNR Client Funds Health Check', 'southern-africa':'SARB / FSCA Client Funds Health Check',
    'central-africa':'BEAC / COBAC Client Funds Health Check', 'central-asia':'NBK / AFSA Client Funds Health Check', 'caucasus':'NBG / CBA Client Funds Health Check', 'indian-ocean':'BOM / FSC Client Funds Health Check', 'pacific-islands':'RBF / BPNG Client Funds Health Check',
  },
  cass_resolution_pack: {
    uk:'CASS Resolution Pack Readiness', 'north-america':'SEC / SIPC Asset Return Readiness', 'latin-america':'BCB / CVM Resolution Readiness', 'asia-pacific':'MAS / ASIC Asset Resolution Readiness', europe:'DORA / MiFID II Recovery Plan Readiness', africa:'FSCA / CBN Recovery Plan Readiness',
    'middle-east':'CBUAE / SAMA Asset Return Readiness', 'south-asia':'RBI / SEBI Asset Resolution Readiness', 'southeast-asia':'MAS / BNM Asset Resolution Readiness', 'eastern-europe':'KNF / CNB Asset Resolution Readiness',
    'nordic-baltic':'Finanstilsynet / FI Asset Resolution Readiness', 'caribbean':'ECCB / CIMA Asset Resolution Readiness', 'oceania':'ASIC / APRA Asset Resolution Readiness', 'central-america':'SUGEF / SBP Asset Resolution Readiness',
    'north-africa':'CBE / BAM Asset Resolution Readiness', 'west-africa':'CBN / BoG Asset Resolution Readiness', 'east-africa':'CBK / BNR Asset Resolution Readiness', 'southern-africa':'SARB / FSCA Asset Resolution Readiness',
    'central-africa':'BEAC / COBAC Asset Resolution Readiness', 'central-asia':'NBK / AFSA Asset Resolution Readiness', 'caucasus':'NBG / CBA Asset Resolution Readiness', 'indian-ocean':'BOM / FSC Asset Resolution Readiness', 'pacific-islands':'RBF / BPNG Asset Resolution Readiness',
  },
  cass_breach_log: {
    uk:'CASS Breach Log & Remediation', 'north-america':'SEC / FINRA Violation Log', 'latin-america':'BCB / CVM Breach Log', 'asia-pacific':'MAS / ASIC / SEBI Breach Register', europe:'DORA / MiCA Incident Register', africa:'FSCA / CBN / CBK Violation Register',
    'middle-east':'CBUAE / DFSA Breach & Violation Register', 'south-asia':'RBI / SEBI Breach & Violation Register', 'southeast-asia':'MAS / OJK Breach & Violation Register', 'eastern-europe':'KNF / BNR Breach & Violation Register',
    'nordic-baltic':'Finanstilsynet / FI Incident Register', 'caribbean':'CIMA / BVIFSC Breach & Violation Register', 'oceania':'ASIC / RBNZ Breach & Violation Register', 'central-america':'CNBS / SUGEF Breach & Violation Register',
    'north-africa':'CBE / AMMC Breach & Violation Register', 'west-africa':'CBN / SEC Nigeria Breach Register', 'east-africa':'CBK / CMA Kenya Breach Register', 'southern-africa':'FSCA / NAMFISA Breach Register',
    'central-africa':'COBAC / BCC Breach & Violation Register', 'central-asia':'NBK / ARDFM Breach & Violation Register', 'caucasus':'NBG / CBAR Breach & Violation Register', 'indian-ocean':'BOM / CBS Breach & Violation Register', 'pacific-islands':'RBF / SCPNG Breach & Violation Register',
  },
  cass_oversight: {
    uk:'CASS Oversight (COOF)', 'north-america':'CCO / BSA Compliance Oversight Report', 'latin-america':'BCB / CVM Governance & Oversight', 'asia-pacific':'MAS / ASIC Board Compliance Oversight', europe:'ESMA / AMLA Governance Oversight', africa:'FSCA / CBN Board Compliance Report',
    'middle-east':'CBUAE / SAMA Compliance Oversight', 'south-asia':'RBI / SEBI Compliance Oversight', 'southeast-asia':'MAS / BNM Compliance Oversight', 'eastern-europe':'KNF / CNB Compliance Oversight',
    'nordic-baltic':'Finanstilsynet / FI Compliance Oversight', 'caribbean':'ECCB / CIMA Compliance Oversight', 'oceania':'ASIC / APRA Compliance Oversight', 'central-america':'SUGEF / SMV Compliance Oversight',
    'north-africa':'CBE / BAM Compliance Oversight', 'west-africa':'CBN / BoG Compliance Oversight', 'east-africa':'CBK / BNR Compliance Oversight', 'southern-africa':'SARB / FSCA Compliance Oversight',
    'central-africa':'BEAC / COSUMAF Compliance Oversight', 'central-asia':'NBK / CBU Compliance Oversight', 'caucasus':'NBG / CBA Compliance Oversight', 'indian-ocean':'BOM / FSC Compliance Oversight', 'pacific-islands':'RBF / BPNG Compliance Oversight',
  },
  cass_client_money_segregation: {
    uk:'CASS 7 Client Money Segregation Audit', 'north-america':'SEC 15c3-3 / CFTC Part 190 Customer Fund Segregation', 'latin-america':'BCB / CVM Client Fund Segregation Audit', 'asia-pacific':'MAS / ASIC / HKMA Client Money Segregation Audit', europe:'MiFID II / DORA Client Money Segregation Audit', africa:'FSCA / CBN Client Fund Segregation Audit',
    'middle-east':'CBUAE / SAMA Client Fund Segregation Audit', 'south-asia':'RBI / SEBI Client Fund Segregation Audit', 'southeast-asia':'MAS / BNM Client Fund Segregation Audit', 'eastern-europe':'KNF / CNB Client Fund Segregation Audit',
    'nordic-baltic':'Finanstilsynet / FI Client Fund Segregation Audit', 'caribbean':'ECCB / CIMA Client Fund Segregation Audit', 'oceania':'ASIC / RBNZ Client Fund Segregation Audit', 'central-america':'SUGEF / SBP Client Fund Segregation Audit',
    'north-africa':'CBE / BAM Client Fund Segregation Audit', 'west-africa':'CBN / BoG Client Fund Segregation Audit', 'east-africa':'CBK / BNR Client Fund Segregation Audit', 'southern-africa':'SARB / FSCA Client Fund Segregation Audit',
    'central-africa':'BEAC / COBAC Client Fund Segregation Audit', 'central-asia':'NBK / AFSA Client Fund Segregation Audit', 'caucasus':'NBG / CBA Client Fund Segregation Audit', 'indian-ocean':'BOM / FSC Client Fund Segregation Audit', 'pacific-islands':'RBF / BPNG Client Fund Segregation Audit',
  },
};
const _CASS_TAGS = {
  cass_health_check: {
    uk:'CASS 6 & 7', 'north-america':'SEC / CFTC', 'latin-america':'BCB / CVM', 'asia-pacific':'MAS / ASIC', europe:'MiCA / DORA', africa:'FSCA / CBN',
    'middle-east':'CBUAE / SAMA', 'south-asia':'RBI / SEBI', 'southeast-asia':'MAS / BNM', 'eastern-europe':'KNF / CNB',
    'nordic-baltic':'FINANSTIL / FI', 'caribbean':'ECCB / CIMA', 'oceania':'ASIC / RBNZ', 'central-america':'SUGEF / SBP',
    'north-africa':'CBE / BAM', 'west-africa':'CBN / BOG', 'east-africa':'CBK / BNR', 'southern-africa':'SARB / FSCA',
    'central-africa':'BEAC / COBAC', 'central-asia':'NBK / AFSA', 'caucasus':'NBG / CBA', 'indian-ocean':'BOM / FSC', 'pacific-islands':'RBF / BPNG',
  },
  cass_resolution_pack: {
    uk:'CASS 10', 'north-america':'SEC / SIPC', 'latin-america':'BCB / CVM', 'asia-pacific':'MAS / ASIC', europe:'DORA', africa:'FSCA / CBN',
    'middle-east':'CBUAE / SAMA', 'south-asia':'RBI / SEBI', 'southeast-asia':'MAS / BNM', 'eastern-europe':'KNF / CNB',
    'nordic-baltic':'FINANSTIL / FI', 'caribbean':'ECCB / CIMA', 'oceania':'ASIC / APRA', 'central-america':'SUGEF / SBP',
    'north-africa':'CBE / BAM', 'west-africa':'CBN / BOG', 'east-africa':'CBK / BNR', 'southern-africa':'SARB / FSCA',
    'central-africa':'BEAC / COBAC', 'central-asia':'NBK / AFSA', 'caucasus':'NBG / CBA', 'indian-ocean':'BOM / FSC', 'pacific-islands':'RBF / BPNG',
  },
  cass_breach_log: {
    uk:'CASS BREACH', 'north-america':'SEC / FINRA', 'latin-america':'BCB / CVM', 'asia-pacific':'MAS / ASIC', europe:'DORA / MiCA', africa:'FSCA / CBN',
    'middle-east':'CBUAE / DFSA', 'south-asia':'RBI / SEBI', 'southeast-asia':'MAS / OJK', 'eastern-europe':'KNF / BNR',
    'nordic-baltic':'FINANSTIL / FI', 'caribbean':'CIMA / BVIFSC', 'oceania':'ASIC / RBNZ', 'central-america':'CNBS / SUGEF',
    'north-africa':'CBE / AMMC', 'west-africa':'CBN / SEC', 'east-africa':'CBK / CMA', 'southern-africa':'FSCA / NAMFISA',
    'central-africa':'COBAC / BCC', 'central-asia':'NBK / ARDFM', 'caucasus':'NBG / CBAR', 'indian-ocean':'BOM / CBS', 'pacific-islands':'RBF / SCPNG',
  },
  cass_oversight: {
    uk:'COOF', 'north-america':'CCO / BSA', 'latin-america':'BCB / CVM', 'asia-pacific':'MAS / ASIC', europe:'ESMA / AMLA', africa:'FSCA / CBN',
    'middle-east':'CBUAE / SAMA', 'south-asia':'RBI / SEBI', 'southeast-asia':'MAS / BNM', 'eastern-europe':'KNF / CNB',
    'nordic-baltic':'FINANSTIL / FI', 'caribbean':'ECCB / CIMA', 'oceania':'ASIC / APRA', 'central-america':'SUGEF / SMV',
    'north-africa':'CBE / BAM', 'west-africa':'CBN / BOG', 'east-africa':'CBK / BNR', 'southern-africa':'SARB / FSCA',
    'central-africa':'BEAC / COSUMAF', 'central-asia':'NBK / CBU', 'caucasus':'NBG / CBA', 'indian-ocean':'BOM / FSC', 'pacific-islands':'RBF / BPNG',
  },
  cass_client_money_segregation: {
    uk:'CASS 7', 'north-america':'SEC 15c3-3', 'latin-america':'BCB / CVM', 'asia-pacific':'MAS / ASIC', europe:'MiFID II', africa:'FSCA / CBN',
    'middle-east':'CBUAE / SAMA', 'south-asia':'RBI / SEBI', 'southeast-asia':'MAS / BNM', 'eastern-europe':'KNF / CNB',
    'nordic-baltic':'FINANSTIL / FI', 'caribbean':'ECCB / CIMA', 'oceania':'ASIC / RBNZ', 'central-america':'SUGEF / SBP',
    'north-africa':'CBE / BAM', 'west-africa':'CBN / BOG', 'east-africa':'CBK / BNR', 'southern-africa':'SARB / FSCA',
    'central-africa':'BEAC / COBAC', 'central-asia':'NBK / AFSA', 'caucasus':'NBG / CBA', 'indian-ocean':'BOM / FSC', 'pacific-islands':'RBF / BPNG',
  },
};
const _FIELD_LABELS_NONUK = {
  cass_category:                       'Regulatory Category',
  alternative_method_fca_agreed:       'Regulator-Approved Method?',
  coof_individual_named:               'Compliance Officer Named?',
  coof_individual_name:                'Compliance Officer Name',
  coof_last_review_date:               'Compliance Review Date',
  cass_breaches_last_12_months:        'Regulatory Breaches in Last 12 Months?',
  retail_interest_paid:                'Client Interest Paid?',
  custodian_selection_grounds_recorded:'Custodian Selection Grounds Recorded?',
  is_payment_or_emoney_firm:           'Payment / E-Money Firm?',
  last_coof_review_of_cass_date:       'Last Compliance Review Date',
  last_coof_report_to_board_date:      'Last Oversight Report to Board',
  board_minutes_confirm_coof_report:   'Board Minutes Confirm Oversight Report?',
  outstanding_coof_recommendations:    'Outstanding Compliance Recommendations',
  fca_notified:                        'Regulator Notified?',
  fca_notification_datetime:           'Regulator Notification Date & Time',
  fca_notification_reference:          'Regulator Notification Reference',
};

function _injectRSStyles() {
  if (document.getElementById('rs-style')) return;
  const s = document.createElement('style'); s.id = 'rs-style';
  s.textContent = `
    .rs-bar{display:flex;align-items:center;gap:10px;padding:12px 0 10px;flex-wrap:wrap;margin-bottom:4px}
    .rs-label{font-size:.65rem;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--text-3);font-family:'IBM Plex Mono',monospace;white-space:nowrap;flex-shrink:0}
    .rs-pills{display:flex;flex-wrap:wrap;gap:6px;flex:1}
    .rs-pill{display:inline-flex;align-items:center;gap:4px;padding:5px 11px;border-radius:20px;border:1px solid var(--border-dim);background:var(--surface-1);color:var(--text-2);font-size:.70rem;font-weight:600;cursor:pointer;transition:all .14s;font-family:'IBM Plex Mono',monospace;white-space:nowrap}
    .rs-pill:hover{border-color:var(--accent);color:var(--accent)}
    .rs-pill.rs-active{background:var(--accent);border-color:var(--accent);color:#000}
    .rs-ctx{font-size:.63rem;color:var(--text-3);font-family:'IBM Plex Mono',monospace;letter-spacing:.01em;width:100%;padding:0 2px;margin-top:-2px}
    @media(max-width:620px){.rs-ctx{display:none}}
    .rg-globe-xs{width:1.15em;height:1.15em;vertical-align:-0.2em;display:inline-block;clip-path:circle(50%)}
  `;
  document.head.appendChild(s);
}

function _twemoji(el) {
  if (typeof twemoji !== 'undefined' && el) twemoji.parse(el, { folder: 'svg', ext: '.svg' });
}

function renderRegionSelector() {
  _injectRSStyles();
  const grid = document.getElementById('reports-grid');
  if (!grid) return;
  document.getElementById('rs-bar')?.remove();
  const bar = document.createElement('div'); bar.id = 'rs-bar'; bar.className = 'rs-bar';
  bar.innerHTML = `
    <span class="rs-label" id="rs-label">Report Suite <span id="rs-label-flag">${_regionCfg().flagHtml || _regionCfg().flag}</span></span>
    <div class="rs-pills">
      ${REGIONS.map(r => `<button class="rs-pill${r.slug === selectedRegion ? ' rs-active' : ''}" data-slug="${r.slug}" title="${r.label} — ${r.regs}">${r.flagHtml ? (r.flagHtml + ' ' + r.short.replace(/^\S+\s*/, '')) : r.short}</button>`).join('')}
    </div>
    <span class="rs-ctx" id="rs-ctx">${_regionCfg().regs}</span>`;
  // Insert ABOVE the section-header (before the "Report Suite" title), not just before the grid
  const sectionHeader = grid.parentNode.querySelector('.section-header');
  if (sectionHeader) {
    grid.parentNode.insertBefore(bar, sectionHeader);
  } else {
    grid.parentNode.insertBefore(bar, grid);
  }
  bar.querySelectorAll('.rs-pill').forEach(btn => btn.addEventListener('click', () => {
    selectedRegion = btn.dataset.slug;
    bar.querySelectorAll('.rs-pill').forEach(b => b.classList.remove('rs-active'));
    btn.classList.add('rs-active');
    const _rc = _regionCfg();
    document.getElementById('rs-ctx').textContent = _rc.regs;
    const rfEl = document.getElementById('rs-flag'); if (rfEl) rfEl.innerHTML = _rc.flagHtml || _rc.flag;
    const rlf = document.getElementById('rs-label-flag'); if (rlf) rlf.innerHTML = _rc.flagHtml || _rc.flag;
    history.replaceState(null, '', `?region=${selectedRegion}`);
    // Update section title and re-render cards with regional labels
    const sTitle = document.querySelector('.section-header .section-title');
    const rc = _regionCfg();
    if (sTitle) sTitle.innerHTML = rc.slug === 'uk' ? 'Report Suite' : `Report Suite — ${rc.flagHtml ? (rc.flagHtml + ' ' + rc.short.replace(/^\S+\s*/, '')) : rc.short}`;
    renderCards();
    updateFilterBadges();
    const rfTw = document.getElementById('rs-flag'); if (rfTw) _twemoji(rfTw);
  }));
  _twemoji(bar);
}

function initFromURL() {
  const p = new URLSearchParams(window.location.search);
  const r = p.get('region');
  const rep = p.get('report');
  if (r && REGIONS.find(x => x.slug === r)) selectedRegion = r;
  if (rep) requestAnimationFrame(() => openModal(rep));
}

// -- State -------------------------------------------------------------------
let activeReport = null;
let currentEventSource = null;

// -- Particles ---------------------------------------------------------------
function initParticles() {
  const canvas = document.getElementById('particle-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let W = window.innerWidth, H = window.innerHeight;
  canvas.width = W; canvas.height = H;
  window.addEventListener('resize', () => {
    W = canvas.width = window.innerWidth;
    H = canvas.height = window.innerHeight;
  });

  // 8 bright nexus nodes + 57 regular particles
  const nodes = Array.from({ length: 65 }, (_, i) => ({
    x: Math.random() * W, y: Math.random() * H,
    vx: (Math.random() - 0.5) * 0.18, vy: (Math.random() - 0.5) * 0.18,
    r: i < 8 ? Math.random() * 2.2 + 1.6 : Math.random() * 0.9 + 0.35,
    a: i < 8 ? Math.random() * 0.45 + 0.3 : Math.random() * 0.18 + 0.04,
    nexus: i < 8,
    pulse: Math.random() * Math.PI * 2,
  }));

  // Horizontal data-stream segments
  const streams = Array.from({ length: 14 }, () => ({
    x: Math.random() * W, y: Math.floor(Math.random() * H),
    spd: Math.random() * 1.6 + 0.5,
    len: Math.random() * 90 + 35,
    a: Math.random() * 0.11 + 0.03,
  }));

  // Vertical scan line
  let scanY = Math.random() * H;

  function draw() {
    ctx.clearRect(0, 0, W, H);

    // Scan line sweep
    scanY += 0.45;
    if (scanY > H + 80) scanY = -80;
    const sg = ctx.createLinearGradient(0, scanY - 70, 0, scanY + 2);
    sg.addColorStop(0, 'rgba(34,211,238,0)');
    sg.addColorStop(0.75, 'rgba(34,211,238,0.025)');
    sg.addColorStop(1, 'rgba(34,211,238,0.07)');
    ctx.fillStyle = sg;
    ctx.fillRect(0, scanY - 70, W, 72);

    // Data streams
    streams.forEach(s => {
      s.x += s.spd;
      if (s.x - s.len > W) s.x = -s.len;
      const g = ctx.createLinearGradient(s.x - s.len, 0, s.x, 0);
      g.addColorStop(0, 'rgba(14,165,233,0)');
      g.addColorStop(1, `rgba(14,165,233,${s.a})`);
      ctx.beginPath();
      ctx.moveTo(s.x - s.len, s.y);
      ctx.lineTo(s.x, s.y);
      ctx.strokeStyle = g;
      ctx.lineWidth = 0.65;
      ctx.stroke();
    });

    // Connections
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const dx = nodes[i].x - nodes[j].x, dy = nodes[i].y - nodes[j].y;
        const d = Math.sqrt(dx * dx + dy * dy);
        const lim = (nodes[i].nexus || nodes[j].nexus) ? 170 : 100;
        if (d < lim) {
          const alpha = ((nodes[i].nexus || nodes[j].nexus) ? 0.13 : 0.055) * (1 - d / lim);
          ctx.beginPath();
          ctx.moveTo(nodes[i].x, nodes[i].y);
          ctx.lineTo(nodes[j].x, nodes[j].y);
          ctx.strokeStyle = `rgba(56,189,248,${alpha})`;
          ctx.lineWidth = (nodes[i].nexus || nodes[j].nexus) ? 0.8 : 0.4;
          ctx.stroke();
        }
      }
    }

    // Nodes
    nodes.forEach(p => {
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0) p.x = W; if (p.x > W) p.x = 0;
      if (p.y < 0) p.y = H; if (p.y > H) p.y = 0;

      if (p.nexus) {
        p.pulse += 0.022;
        const glow = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 7);
        glow.addColorStop(0, `rgba(34,211,238,${0.22 + 0.09 * Math.sin(p.pulse)})`);
        glow.addColorStop(1, 'rgba(34,211,238,0)');
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r * 7, 0, Math.PI * 2);
        ctx.fillStyle = glow; ctx.fill();
      }

      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = p.nexus
        ? `rgba(34,211,238,${p.a + 0.08 * Math.sin(p.pulse)})`
        : `rgba(56,189,248,${p.a})`;
      ctx.fill();
    });

    requestAnimationFrame(draw);
  }
  draw();
}

function initHeroCanvas() {
  const canvas = document.getElementById('hero-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const wrap = canvas.parentElement;

  function resize() {
    canvas.width  = wrap.offsetWidth  || window.innerWidth;
    canvas.height = wrap.offsetHeight || 500;
  }
  resize();
  window.addEventListener('resize', resize);

  const W = () => canvas.width, H = () => canvas.height;
  let t = 0;

  /* ── Hex grid ── */
  const HEX_SIZE = 38;
  function drawHexGrid() {
    const cw = W(), ch = H();
    const cols = Math.ceil(cw / (HEX_SIZE * 1.5)) + 2;
    const rows = Math.ceil(ch / (HEX_SIZE * Math.sqrt(3))) + 2;
    ctx.save();
    for (let col = -1; col < cols; col++) {
      for (let row = -1; row < rows; row++) {
        const x = col * HEX_SIZE * 1.5;
        const y = row * HEX_SIZE * Math.sqrt(3) + (col % 2 ? HEX_SIZE * Math.sqrt(3) / 2 : 0);
        const dist = Math.hypot(x - cw * 0.5, y - ch * 0.4) / Math.max(cw, ch);
        const pulse = 0.5 + 0.5 * Math.sin(t * 0.4 - dist * 7);
        const alpha = 0.025 + 0.018 * pulse * (1 - dist * 1.1);
        if (alpha < 0.004) continue;
        ctx.beginPath();
        for (let i = 0; i < 6; i++) {
          const a = (Math.PI / 3) * i - Math.PI / 6;
          const px = x + (HEX_SIZE - 1) * Math.cos(a);
          const py = y + (HEX_SIZE - 1) * Math.sin(a);
          i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
        }
        ctx.closePath();
        ctx.strokeStyle = `rgba(34,211,238,${alpha})`;
        ctx.lineWidth = 0.6;
        ctx.stroke();
      }
    }
    ctx.restore();
  }

  /* ── Orbs ── */
  const orbs = [
    { x: 0.18, y: 0.35, r: 0.28, c1: [15,100,220], c2: [0,180,255], spd: 0.00018, off: 0 },
    { x: 0.78, y: 0.25, r: 0.22, c1: [0,180,180], c2: [20,220,160], spd: 0.00022, off: 2.1 },
    { x: 0.55, y: 0.72, r: 0.18, c1: [80,40,200], c2: [120,80,255], spd: 0.00014, off: 4.3 },
  ];

  function drawOrbs() {
    const cw = W(), ch = H();
    orbs.forEach(o => {
      const cx = cw * (o.x + 0.04 * Math.sin(t * o.spd * 1000 + o.off));
      const cy = ch * (o.y + 0.03 * Math.cos(t * o.spd * 1000 + o.off + 1));
      const r  = Math.min(cw, ch) * (o.r + 0.02 * Math.sin(t * 0.3 + o.off));
      const g  = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
      g.addColorStop(0,   `rgba(${o.c1},0.14)`);
      g.addColorStop(0.4, `rgba(${o.c2},0.07)`);
      g.addColorStop(1,   `rgba(${o.c1},0)`);
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fillStyle = g;
      ctx.fill();
    });
  }

  /* ── Light beams ── */
  const beams = Array.from({ length: 5 }, (_, i) => ({
    angle: (Math.PI / 6) * i + Math.PI * 0.1,
    spd: 0.00006 + i * 0.000015,
    a: 0.025 + i * 0.004,
  }));

  function drawBeams() {
    const cw = W(), ch = H();
    const ox = cw * 0.5, oy = -ch * 0.3;
    beams.forEach(b => {
      const a = b.angle + t * b.spd * 1000;
      const len = Math.max(cw, ch) * 2.2;
      const spread = 0.014;
      const x1 = ox + len * Math.cos(a - spread), y1 = oy + len * Math.sin(a - spread);
      const x2 = ox + len * Math.cos(a + spread), y2 = oy + len * Math.sin(a + spread);
      ctx.beginPath();
      ctx.moveTo(ox, oy); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
      ctx.closePath();
      const g = ctx.createLinearGradient(ox, oy, ox + len * Math.cos(a), oy + len * Math.sin(a));
      g.addColorStop(0,   `rgba(56,189,248,${b.a})`);
      g.addColorStop(0.6, `rgba(56,189,248,${b.a * 0.4})`);
      g.addColorStop(1,   'rgba(56,189,248,0)');
      ctx.fillStyle = g;
      ctx.fill();
    });
  }

  /* ── Floating intel nodes ── */
  const intelNodes = Array.from({ length: 18 }, (_, i) => ({
    x: Math.random(), y: Math.random(),
    vx: (Math.random() - 0.5) * 0.00004,
    vy: (Math.random() - 0.5) * 0.00003,
    r: Math.random() * 2.5 + 1,
    pulse: Math.random() * Math.PI * 2,
    pspd: 0.012 + Math.random() * 0.016,
    bright: i < 4,
  }));

  function drawIntelNodes() {
    const cw = W(), ch = H();
    intelNodes.forEach(n => {
      n.x += n.vx; n.y += n.vy;
      if (n.x < 0) n.x = 1; if (n.x > 1) n.x = 0;
      if (n.y < 0) n.y = 1; if (n.y > 1) n.y = 0;
      n.pulse += n.pspd;
      const px = n.x * cw, py = n.y * ch;
      const alpha = (n.bright ? 0.7 : 0.35) + 0.2 * Math.sin(n.pulse);
      if (n.bright) {
        const glow = ctx.createRadialGradient(px, py, 0, px, py, n.r * 8);
        glow.addColorStop(0, `rgba(34,211,238,${0.3 + 0.1 * Math.sin(n.pulse)})`);
        glow.addColorStop(1, 'rgba(34,211,238,0)');
        ctx.beginPath(); ctx.arc(px, py, n.r * 8, 0, Math.PI * 2);
        ctx.fillStyle = glow; ctx.fill();
      }
      ctx.beginPath(); ctx.arc(px, py, n.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(${n.bright ? '34,211,238' : '56,189,248'},${alpha})`;
      ctx.fill();
    });
    /* connections between close nodes */
    for (let i = 0; i < intelNodes.length; i++) {
      for (let j = i + 1; j < intelNodes.length; j++) {
        const ax = intelNodes[i].x * cw, ay = intelNodes[i].y * ch;
        const bx = intelNodes[j].x * cw, by = intelNodes[j].y * ch;
        const d = Math.hypot(ax - bx, ay - by);
        if (d < 160) {
          ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by);
          ctx.strokeStyle = `rgba(56,189,248,${0.12 * (1 - d / 160)})`;
          ctx.lineWidth = 0.5; ctx.stroke();
        }
      }
    }
  }

  /* ── Render loop ── */
  let last = 0;
  function frame(ts) {
    t = ts;
    const cw = W(), ch = H();
    ctx.clearRect(0, 0, cw, ch);

    /* deep background gradient */
    const bg = ctx.createLinearGradient(0, 0, cw * 0.3, ch);
    bg.addColorStop(0, 'rgba(4,10,24,0.98)');
    bg.addColorStop(0.5, 'rgba(6,14,30,0.98)');
    bg.addColorStop(1, 'rgba(8,12,22,0.98)');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, cw, ch);

    drawOrbs();
    drawBeams();
    drawHexGrid();
    drawIntelNodes();

    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

function initHeroVideo() {
  const vid = document.getElementById('hero-video');
  if (!vid) return;
  const heroCanvas = document.getElementById('hero-canvas');
  const onReady = () => {
    vid.classList.add('ready');
    if (heroCanvas) heroCanvas.classList.add('hidden');
  };
  vid.addEventListener('canplay', onReady, { once: true });
  vid.addEventListener('error', () => vid.style.display = 'none', { once: true });
  if (vid.readyState >= 3) onReady();
}

// -- Clock -------------------------------------------------------------------
function initClock() {
  const el = document.getElementById('time-display');
  if (!el) return;
  function tick() {
    el.textContent = new Date().toLocaleString('en-GB', {
      timeZone: 'UTC',
      day: '2-digit', month: 'short', year: 'numeric',
      hour: '2-digit', minute: '2-digit', second: '2-digit',
    }) + ' UTC';
  }
  tick();
  setInterval(tick, 1000);
}

// -- AI Status ---------------------------------------------------------------
const AI_PROVIDER_META = {
  OpenRouter:  { label: 'OpenRouter', badge: 'FREE', cls: 'badge-free', tip: '29+ free models, auto-routed' },
  Cerebras:    { label: 'Cerebras',   badge: '14K',  cls: 'badge-fast', tip: 'Fastest free inference — 14,400 RPD' },
  Groq:        { label: 'Groq',       badge: '1K',   cls: 'badge-fast', tip: 'Fast inference — 1,000 RPD free' },
  Mistral:     { label: 'Mistral',    badge: 'EU',   cls: 'badge-eu',   tip: 'EU-hosted (France) — 1B tokens/month free' },
  LLM7:        { label: 'LLM7.io',   badge: 'UK',   cls: 'badge-uk',   tip: 'UK-hosted — optimised for FCA workloads' },
  GitHub:      { label: 'GitHub',     badge: 'PAT',  cls: 'badge-free', tip: 'GitHub Models — GPT-4o, Llama 3.3 70B' },
  Cohere:      { label: 'Cohere',     badge: 'CMD',  cls: 'badge-free', tip: 'Command-A — 1,000 req/month free' },
  Gemini:      { label: 'Gemini',     badge: '1.5K', cls: 'badge-free', tip: 'Gemini Flash — 1,500 RPD' },
  Anthropic:   { label: 'Anthropic',  badge: 'HAI',  cls: 'badge-free', tip: 'Claude Haiku 4.5 — 50 RPM' },
  OpenAI:      { label: 'OpenAI',     badge: 'PAID', cls: 'badge-paid', tip: 'Paid OpenAI key configured' },
};

async function loadAIStatus() {
  try {
    const res = await fetch('/api/status', { credentials: 'same-origin' });
    const data = await res.json();
    const connectors = data.ai_connectors || {};
    const chain = data.ai_fallback_chain || [];
    const bar = document.getElementById('ai-chips');
    if (!bar) return;
    bar.innerHTML = '';

    const allNames = [...new Set([...chain, ...Object.keys(AI_PROVIDER_META)])];
    let onlineCount = 0;
    allNames.forEach(key => {
      const cKey = key.charAt(0).toUpperCase() + key.slice(1);
      const online = connectors[key] || connectors[cKey] || connectors[key.toLowerCase()];
      const meta = AI_PROVIDER_META[cKey] || AI_PROVIDER_META[key] || { label: key, badge: '', cls: '', tip: key };
      if (online) onlineCount++;
      const chip = document.createElement('div');
      chip.className = `ai-chip ${online ? 'online nk-active' : 'offline'}`;
      chip.title = meta.tip + (online ? ' — configured' : ' — add key to .env');
      chip.dataset.label = meta.label;
      chip.dataset.online = online ? '1' : '0';
      chip.innerHTML = `<span class="dot"></span>${meta.label}${meta.badge ? `<span class="ai-badge ${meta.cls}">${meta.badge}</span>` : ''}`;
      bar.appendChild(chip);
    });

    const stat = document.getElementById('stat-reports');
    if (stat) animateStat(stat, data.reports_generated ?? 0);

    const aiStat = document.getElementById('stat-ai-connectors');
    if (aiStat) animateStat(aiStat, onlineCount);

    const countEl = document.getElementById('ai-bounce-count');
    if (countEl) countEl.textContent = `${onlineCount} online`;

    initBounce();

    const aiWrap = document.getElementById('ai-bounce-wrap');
    if (aiWrap) aiWrap.classList.add('nk-active');

    if (data.uk_hosted_available) {
      showToast('UK-hosted AI (LLM7.io) active — optimised for FCA workloads', 'success');
    } else if (onlineCount > 0) {
      showToast(`${onlineCount} AI provider${onlineCount > 1 ? 's' : ''} active in fallback chain`, 'info');
    }
  } catch (e) {
    console.warn('Status fetch failed', e);
  }
}

// -- AI Air Hockey Table -----------------------------------------------------
let _bounceRunning = false;
function initBounce() {
  if (_bounceRunning) return;
  _bounceRunning = true;
  const canvas = document.getElementById('ai-table-canvas');
  const wrap   = document.getElementById('ai-bounce-wrap');
  if (!canvas || !wrap) return;

  const ctx = canvas.getContext('2d');
  const HDR_H = 34;

  function resize() {
    canvas.width  = wrap.offsetWidth;
    canvas.height = wrap.offsetHeight - HDR_H;
  }
  resize();
  window.addEventListener('resize', () => { resize(); });

  const W = () => canvas.width;
  const H = () => canvas.height;

  const HOLE_R    = 20;
  const PUCK_H    = 30;
  const PUCK_W    = 170;
  const SCALE_SPD = 0.055;

  // Single AI GENERATED puck
  let colorHue = 190; // start cyan-blue
  const pucks = [{
    x: W() / 2,
    y: H() / 2,
    vx: 2.4,
    vy: 1.7,
    label: 'AI GENERATED',
    chipW: PUCK_W,
    state: 'sliding',
    scale: 1,
    enteredHole: -1,
  }];

  // ── Corner holes ──
  function holes() {
    const pad = HOLE_R + 2;
    return [
      { x: pad,       y: pad },
      { x: W() - pad, y: pad },
      { x: pad,       y: H() - pad },
      { x: W() - pad, y: H() - pad },
    ];
  }

  let swirl = 0;
  let borderT = 0;

  function perimToXY(pos, cw, ch) {
    const p = ((pos % (2*(cw+ch))) + 2*(cw+ch)) % (2*(cw+ch));
    if (p < cw)         return { x: p,            y: 0 };
    if (p < cw+ch)      return { x: cw,            y: p - cw };
    if (p < 2*cw+ch)    return { x: cw-(p-cw-ch),  y: ch };
    return                     { x: 0,             y: ch-(p-2*cw-ch) };
  }

  function drawBorder() {
    borderT += 0.0035;
    const cw = W(), ch = H();
    const perim = 2 * (cw + ch);
    const trails = 2;
    for (let t = 0; t < trails; t++) {
      const base = (borderT + t * (1/trails)) % 1;
      for (let s = 0; s < 24; s++) {
        const frac = ((base - s * 3 / perim) + 1) % 1;
        const { x, y } = perimToXY(frac * perim, cw, ch);
        const a = (1 - s/24) * 0.85;
        const h = (colorHue + t * 140 + s * 1.5) % 360;
        const r = Math.max(0.5, 2.8 - s * 0.1);
        ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI*2);
        ctx.fillStyle = `hsla(${h},95%,68%,${a})`;
        ctx.fill();
      }
    }
  }

  function drawTable() {
    const cw = W(), ch = H();
    ctx.clearRect(0, 0, cw, ch);
    ctx.fillStyle = 'rgba(4,10,24,0.55)';
    ctx.fillRect(0, 0, cw, ch);

    // Faint centre divider
    ctx.save();
    ctx.setLineDash([5,8]);
    ctx.beginPath(); ctx.moveTo(cw/2, 0); ctx.lineTo(cw/2, ch);
    ctx.strokeStyle = 'rgba(56,189,248,0.06)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.beginPath(); ctx.arc(cw/2, ch/2, 30, 0, Math.PI*2);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();

    // Corner pocket shadow zones
    holes().forEach(h => {
      const g = ctx.createRadialGradient(h.x, h.y, HOLE_R, h.x, h.y, HOLE_R * 3.5);
      g.addColorStop(0, 'rgba(80,0,140,0.28)');
      g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.beginPath(); ctx.arc(h.x, h.y, HOLE_R * 3.5, 0, Math.PI*2);
      ctx.fillStyle = g; ctx.fill();
    });

    drawBorder();
  }

  function drawHoles() {
    swirl += 0.03;
    holes().forEach(h => {
      // Black fill
      ctx.beginPath(); ctx.arc(h.x, h.y, HOLE_R, 0, Math.PI*2);
      ctx.fillStyle = '#000'; ctx.fill();

      // Swirling arms
      for (let s = 0; s < 3; s++) {
        const a = swirl + (Math.PI * 2 / 3) * s;
        ctx.beginPath();
        ctx.arc(h.x, h.y, HOLE_R * 0.58, a, a + Math.PI * 0.85);
        ctx.strokeStyle = 'rgba(160,0,255,0.55)';
        ctx.lineWidth = 1.8; ctx.stroke();
      }

      // Rim glow
      ctx.beginPath(); ctx.arc(h.x, h.y, HOLE_R, 0, Math.PI*2);
      ctx.strokeStyle = `rgba(140,0,220,${0.5 + 0.2 * Math.sin(swirl * 2)})`;
      ctx.lineWidth = 1.5; ctx.stroke();
    });
  }

  function drawPuck(p) {
    if (p.scale <= 0) return;
    colorHue = (colorHue + 0.4) % 360;
    const cw = p.chipW, ch = PUCK_H, r = ch / 2;
    const col = `hsl(${colorHue},90%,62%)`;
    ctx.save();
    ctx.translate(p.x, p.y);
    ctx.scale(p.scale, p.scale);

    // Pill shape
    ctx.beginPath();
    ctx.moveTo(-cw/2 + r, -ch/2);
    ctx.lineTo(cw/2 - r,  -ch/2);
    ctx.arcTo(cw/2, -ch/2, cw/2, 0, r);
    ctx.arcTo(cw/2, ch/2,  cw/2 - r, ch/2, r);
    ctx.lineTo(-cw/2 + r, ch/2);
    ctx.arcTo(-cw/2, ch/2,  -cw/2, 0, r);
    ctx.arcTo(-cw/2, -ch/2, -cw/2 + r, -ch/2, r);
    ctx.closePath();

    ctx.fillStyle = 'rgba(6,14,30,0.92)';
    ctx.fill();

    // Glowing border
    ctx.shadowColor = col; ctx.shadowBlur = 14;
    ctx.strokeStyle = col; ctx.lineWidth = 1.8;
    ctx.stroke();
    ctx.shadowBlur = 0;

    // Label — bold centred
    ctx.font = '700 12px "IBM Plex Mono", monospace';
    ctx.fillStyle = col;
    ctx.shadowColor = col; ctx.shadowBlur = 8;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(p.label, 0, 0);
    ctx.shadowBlur = 0;

    ctx.restore();
  }

  function update() {
    const cw = W(), ch = H();
    const hs = holes();

    pucks.forEach(p => {
      // ── Entering (shrink) ──
      if (p.state === 'entering') {
        p.scale -= SCALE_SPD;
        if (p.scale <= 0) {
          p.scale = 0;
          p.state = 'exiting';
          // Pick a different hole
          const otherIdx = hs
            .map((_, i) => i)
            .filter(i => i !== p.enteredHole);
          const newIdx = otherIdx[Math.floor(Math.random() * otherIdx.length)];
          p.enteredHole = newIdx;
          const nh = hs[newIdx];
          p.x = nh.x; p.y = nh.y;
          // Fire toward centre with spread
          const toCenter = Math.atan2(ch/2 - nh.y, cw/2 - nh.x);
          const spread = (Math.random() - 0.5) * 1.1;
          const spd = 2.0 + Math.random() * 1.5;
          p.vx = Math.cos(toCenter + spread) * spd;
          p.vy = Math.sin(toCenter + spread) * spd;
        }
        return;
      }

      // ── Exiting (grow) ──
      if (p.state === 'exiting') {
        p.scale += SCALE_SPD;
        if (p.scale >= 1) { p.scale = 1; p.state = 'sliding'; p.enteredHole = -1; }
        return;
      }

      // ── Sliding ──
      p.x += p.vx; p.y += p.vy;
      const hw = p.chipW / 2, hh = PUCK_H / 2;

      if (p.x - hw < 0)   { p.x = hw;      p.vx =  Math.abs(p.vx); }
      if (p.x + hw > cw)  { p.x = cw - hw; p.vx = -Math.abs(p.vx); }
      if (p.y - hh < 0)   { p.y = hh;      p.vy =  Math.abs(p.vy); }
      if (p.y + hh > ch)  { p.y = ch - hh; p.vy = -Math.abs(p.vy); }

      // Hole attraction + entry
      hs.forEach((h, hi) => {
        const d = Math.hypot(p.x - h.x, p.y - h.y);
        if (d < HOLE_R * 0.85 && p.state === 'sliding') {
          p.state = 'entering'; p.enteredHole = hi; p.scale = 1;
        }
      });
    });

    // Puck-puck collisions (elastic, treat as circles r=12)
    for (let i = 0; i < pucks.length; i++) {
      if (pucks[i].state !== 'sliding') continue;
      for (let j = i + 1; j < pucks.length; j++) {
        if (pucks[j].state !== 'sliding') continue;
        const dx = pucks[j].x - pucks[i].x;
        const dy = pucks[j].y - pucks[i].y;
        const d  = Math.hypot(dx, dy);
        if (d < 20 && d > 0) {
          const nx = dx / d, ny = dy / d;
          const dv = (pucks[i].vx - pucks[j].vx) * nx + (pucks[i].vy - pucks[j].vy) * ny;
          if (dv > 0) {
            pucks[i].vx -= dv * nx; pucks[i].vy -= dv * ny;
            pucks[j].vx += dv * nx; pucks[j].vy += dv * ny;
          }
          const ov = (20 - d) / 2;
          pucks[i].x -= nx * ov; pucks[i].y -= ny * ov;
          pucks[j].x += nx * ov; pucks[j].y += ny * ov;
        }
      }
    }
  }

  function loop() {
    ctx.clearRect(0, 0, W(), H());
    drawTable();
    drawHoles();
    update();
    pucks.forEach(p => drawPuck(p));
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);
}

// -- Category filter ---------------------------------------------------------
let activeFilter = 'all';

function initFilter() {
  document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      activeFilter = btn.dataset.cat;
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      applyFilter();
    });
  });
}

function applyFilter() {
  document.querySelectorAll('.report-card').forEach(card => {
    if (activeFilter === 'all' || card.dataset.cat === activeFilter) {
      card.classList.remove('hidden');
    } else {
      card.classList.add('hidden');
    }
  });
}

// -- Filter badge counts -----------------------------------------------------
function updateFilterBadges() {
  const counts = {};
  REPORTS.forEach(r => {
    const cat = r.iconClass.replace('cat-', '');
    counts[cat] = (counts[cat] || 0) + 1;
  });
  document.querySelectorAll('.filter-btn').forEach(btn => {
    const cat = btn.dataset.cat;
    const n = cat === 'all' ? REPORTS.length : (counts[cat] || 0);
    if (!btn.querySelector('.f-badge')) {
      const b = document.createElement('span');
      b.className = 'f-badge';
      btn.appendChild(b);
    }
    btn.querySelector('.f-badge').textContent = n;
  });
}

// -- Render cards ------------------------------------------------------------
const _CAT_COL = { cass:'#7BA8FF', cyber:'#C4ADFF', fca:'#6EE4A2', intel:'#FCD34D', risk:'#A5B4FC', exec:'#F9A8D4', phys:'#94A3B8', grc:'#5EEAD4', idr:'#FBA94C' };

// ── Localize UK-specific regulatory references per region ───────────────────
// The report cards' `regs` strings are UK-centric (FCA/CASS/SM&CR/…). On a
// non-UK region they must show THAT region's bodies, never FCA/CASS. North
// America gets precise SEC/FINRA mappings; other regions fall back to their own
// lead regulator and generic labels. This guarantees FCA/CASS are never shown
// outside the UK, and is the single place to extend mappings.
const _REG_LOCAL = {
  'north-america': {
    'CASS': 'SEC 15c3-3', 'SM&CR': 'FINRA Rule 3110', 'FCA SYSC': 'SEC / FINRA rules',
    'FCA Handbook': 'SEC / FINRA rules', 'FCA PS21/3': 'Reg SCI', 'FCA PS26/2': 'OCC 2023-17',
    'FCA ICARA': 'SEC Net Capital Rule', 'FCA FIT': 'FINRA Rule 1210', 'FIT': 'FINRA Rule 1210',
    'COCON': 'FINRA Conduct Rules', 'COOF': 'FINRA supervision', 'SUP': 'SEC 17a-11',
    'CBEST': 'FFIEC CAT', 'OFSI': 'OFAC', 'FCA': 'SEC',
  },
};
function _leadRegulator() {
  return (((_regionCfg() || {}).regs || '').split('·')[0] || '').trim() || 'Local Regulator';
}
function _localizeRegs(regsStr) {
  if (!regsStr || selectedRegion === 'uk') return regsStr;
  const map  = _REG_LOCAL[selectedRegion] || {};
  const keys = Object.keys(map).sort((a, b) => b.length - a.length);
  const lead = _leadRegulator();
  const out  = [];
  regsStr.split(/\s*[·\-]\s*/).map(t => t.trim()).filter(Boolean).forEach(t => {
    let mapped;
    for (const k of keys) { if (t === k || t.startsWith(k)) { mapped = map[k]; break; } }
    if (mapped !== undefined) { if (mapped) out.push(mapped); return; }
    if (/^CASS\b/i.test(t))  { out.push(lead + ' client-asset rules');   return; }
    if (/^SM&CR\b/i.test(t)) { out.push(lead + ' senior-manager regime'); return; }
    if (/FCA/i.test(t))      { out.push(lead); return; }
    if (/^(COCON|COOF|SUP|PS21\/3|PS26\/2|CBEST|ICARA|FIT|OFSI)\b/i.test(t)) return; // UK-only procedural — drop
    out.push(t); // neutral international standard — keep
  });
  return [...new Set(out)].join(' · ');
}

// Localize a report TITLE/TAG for non-UK regions: prefer region.js overrides,
// then fall back to replacing any residual FCA/CASS with the region's lead body
// so UK-specific naming never leaks onto another region's report suite.
function _localizeTitle(text) {
  if (!text || selectedRegion === 'uk') return text;
  const lead = _leadRegulator();
  return text.replace(/\bFCA\b/g, lead).replace(/\bCASS\b/g, lead + ' Client-Asset');
}

function renderCards() {
  const grid = document.getElementById('reports-grid');
  if (!grid) return;
  grid.innerHTML = '';

  REPORTS.forEach((r, i) => {
    const cat = r.iconClass.replace('cat-', '');
    const col = _CAT_COL[cat] || '#00E676';
    const card = document.createElement('div');
    card.className = 'report-card';
    card.id = 'card-' + r.id;
    card.dataset.cat = cat;
    card.style.setProperty('--wh-col', col);
    // region.js _REGIONAL_REPORTS localizes the FCA-named reports (incident
    // response, exec protection, cyber assessment, due diligence); _CASS_TITLES
    // localizes the CASS reports. _localizeTitle is the catch-all safety net.
    const _ro = (typeof _REGIONAL_REPORTS !== 'undefined' && _REGIONAL_REPORTS[r.id]
                 && _REGIONAL_REPORTS[r.id][selectedRegion]) || null;
    const cardTitle = _localizeTitle((_ro && _ro.title) || (_CASS_TITLES[r.id] && _CASS_TITLES[r.id][selectedRegion]) || r.title);
    const cardTag   = _localizeTitle((_ro && _ro.tag)   || (_CASS_TAGS[r.id]   && _CASS_TAGS[r.id][selectedRegion])   || r.tag);
    card.innerHTML = `
      <div class="wh-rc-top">
        <span class="card-tag ${r.tagClass} wh-rc-cat">${cardTag}</span>
        <span class="wh-rc-arr">↗</span>
      </div>
      <div class="wh-rc-name">${cardTitle}</div>
      <div class="wh-rc-sub">${_localizeRegs(r.regs)}</div>
      <div class="wh-rc-bar" style="background:linear-gradient(90deg,${col},transparent)"></div>`;
    card.addEventListener('click', () => {
      document.querySelectorAll('.report-card.nk-active').forEach(c => c.classList.remove('nk-active'));
      card.classList.add('nk-active');
      if (r.href) window.location.href = r.href; else openModal(r.id);
    });
    grid.appendChild(card);

    // Staggered entrance
    requestAnimationFrame(() => {
      setTimeout(() => card.classList.add('entered'), 60 + i * 38);
    });
  });
  _twemoji(grid);
}

// -- Modal -------------------------------------------------------------------
function openModal(reportId) {
  const report = REPORTS.find(r => r.id === reportId);
  if (!report) return;
  activeReport = report;

  const iconWrap = document.getElementById('modal-icon-wrap');
  if (iconWrap) iconWrap.innerHTML = ICONS[report.icon] || '';
  const _mro = (typeof _REGIONAL_REPORTS !== 'undefined' && _REGIONAL_REPORTS[report.id]
                && _REGIONAL_REPORTS[report.id][selectedRegion]) || null;
  const _modalTitle = _localizeTitle((_mro && _mro.title) || (_CASS_TITLES[report.id] && _CASS_TITLES[report.id][selectedRegion]) || report.title);
  const _modalTag   = _localizeTitle((_mro && _mro.tag)   || (_CASS_TAGS[report.id]   && _CASS_TAGS[report.id][selectedRegion])   || report.tag);
  document.getElementById('modal-title').textContent = _modalTitle;
  document.getElementById('modal-sub').textContent = `${_modalTag} - ${_localizeRegs(report.regs)}`;

  const form = document.getElementById('report-form');
  form.innerHTML = '';
  report.fields.forEach(rowDef => {
    const row = document.createElement('div');
    row.className = `form-row${rowDef.row ? ' ' + rowDef.row : ''}`;
    rowDef.fields.forEach(f => row.appendChild(buildField(f)));
    form.appendChild(row);
  });

  // Region banner
  const rc = _regionCfg();
  let banner = document.getElementById('modal-region-banner');
  if (!banner) {
    banner = document.createElement('div'); banner.id = 'modal-region-banner';
    banner.style.cssText = 'display:flex;align-items:center;gap:8px;padding:7px 14px;margin-bottom:14px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border-dim);font-size:.70rem;font-family:"IBM Plex Mono",monospace;color:var(--text-2)';
    document.getElementById('report-form').parentNode.insertBefore(banner, document.getElementById('report-form'));
  }
  banner.innerHTML = `<span style="font-size:1rem">${rc.flag}</span><span style="font-weight:700;color:var(--text-1)">${rc.label}</span><span style="color:var(--text-3)">·</span><span>${rc.regs}</span>`;

  const scanDesc = document.getElementById('scan-desc-text');
  if (scanDesc) {
    const regionName = rc.slug === 'uk' ? 'FCA / PRA' : rc.regs.split('·')[0].trim();
    scanDesc.textContent = `Searches the web for latest ${regionName} regulatory updates and handbooks before generating`;
  }

  document.getElementById('scan-option').style.display = 'flex';
  resetProgress();
  document.getElementById('modal-backdrop').classList.add('open');
  if (report.id === 'grc_report') _injectGrcLensSelector(form);
  _prefillFromProfile(form);
  setTimeout(() => form.querySelector('input, select, textarea')?.focus(), 180);
}

async function _prefillFromProfile(form) {
  try {
    const res = await fetch('/api/profile', { credentials: 'same-origin' });
    if (!res.ok) return;
    const profile = await res.json();
    Object.entries(profile).forEach(([key, val]) => {
      const el = form.querySelector(`[name="${key}"], #${CSS.escape(key)}`);
      if (el && !el.value && val) el.value = String(val);
    });
  } catch (_) { /* silent — profile is a convenience, not required */ }
}

function buildField(f) {
  const g = document.createElement('div');
  g.className = 'form-group';
  const lbl = document.createElement('label');
  lbl.htmlFor = f.id;
  const _fieldLabel = (f.id === 'frn' || f.id === 'fca_frn_or_irn')
    ? (selectedRegion === 'uk' ? 'FCA FRN' : 'Bodie Ref:')
    : (selectedRegion !== 'uk' && _FIELD_LABELS_NONUK[f.id]) || f.label;
  lbl.textContent = _fieldLabel + (f.required ? ' *' : '');
  const tip = FIELD_TOOLTIPS[f.id];
  if (tip) {
    const icon = document.createElement('span');
    icon.className = 'field-tip';
    icon.setAttribute('aria-label', tip);
    icon.textContent = '?';
    icon.addEventListener('mouseenter', e => showFieldTip(e, tip));
    icon.addEventListener('mouseleave', hideFieldTip);
    icon.addEventListener('focus', e => showFieldTip(e, tip));
    icon.addEventListener('blur', hideFieldTip);
    lbl.appendChild(icon);
  }
  g.appendChild(lbl);
  let el;
  if (f.type === 'select') {
    el = document.createElement('select');
    el.id = f.id;
    f.options.forEach(o => {
      const opt = document.createElement('option');
      opt.value = o;
      opt.textContent = o === 'true' ? 'Yes' : o === 'false' ? 'No' : o;
      el.appendChild(opt);
    });
  } else if (f.type === 'textarea') {
    el = document.createElement('textarea');
    el.id = f.id;
    el.rows = f.rows || 3;
    el.placeholder = f.placeholder || '';
  } else {
    el = document.createElement('input');
    el.type = f.type;
    el.id = f.id;
    el.placeholder = f.placeholder || '';
  }
  if (f.required) el.required = true;
  g.appendChild(el);
  return g;
}

function closeModal() {
  document.getElementById('modal-backdrop').classList.remove('open');
  if (currentEventSource) { currentEventSource.close(); currentEventSource = null; }
  activeReport = null;
  hideFieldTip();
}

// -- GRC Stakeholder Lens ----------------------------------------------------
function _injectGrcLensSelector(form) {
  document.getElementById('grc-lens-selector')?.remove();
  const wrap = document.createElement('div');
  wrap.id = 'grc-lens-selector';
  wrap.className = 'grc-lens-selector';
  wrap.innerHTML = `
    <div class="grc-lens-label">Ad-Hoc Assessment Lens</div>
    <div class="grc-lens-pills">
      <button class="grc-lens-pill active" data-lens="">Full Assessment</button>
      ${Object.entries(GRC_LENS_TEMPLATES).map(([key, t]) =>
        `<button class="grc-lens-pill" data-lens="${key}">${t.icon}${t.label}</button>`
      ).join('')}
    </div>
    <div class="grc-lens-desc" id="grc-lens-desc"></div>
    <div class="grc-lens-questions" id="grc-lens-questions">
      <h4 id="grc-lens-q-title"></h4>
      <ol id="grc-lens-q-list"></ol>
    </div>`;
  form.parentNode.insertBefore(wrap, form);
  wrap.querySelectorAll('.grc-lens-pill').forEach(btn => {
    btn.addEventListener('click', () => {
      wrap.querySelectorAll('.grc-lens-pill').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      _applyGrcLens(btn.dataset.lens, form);
    });
  });
}

function _applyGrcLens(key, form) {
  const tpl = key ? GRC_LENS_TEMPLATES[key] : null;
  const descEl = document.getElementById('grc-lens-desc');
  const qPanel = document.getElementById('grc-lens-questions');
  const qTitle = document.getElementById('grc-lens-q-title');
  const qList  = document.getElementById('grc-lens-q-list');

  // Update hidden lens + questions fields
  let lensInput = form.querySelector('#grc_adhoc_lens');
  if (!lensInput) {
    lensInput = document.createElement('input');
    lensInput.type = 'hidden';
    lensInput.id = 'grc_adhoc_lens';
    form.appendChild(lensInput);
  }
  lensInput.value = key || '';

  let qInput = form.querySelector('#grc_adhoc_questions');
  if (!qInput) {
    qInput = document.createElement('input');
    qInput.type = 'hidden';
    qInput.id = 'grc_adhoc_questions';
    form.appendChild(qInput);
  }
  qInput.value = tpl ? JSON.stringify(tpl.questions) : '';

  if (!tpl) {
    if (descEl) descEl.textContent = '';
    if (qPanel) qPanel.classList.remove('visible');
    return;
  }

  if (descEl) descEl.textContent = tpl.description;
  if (qPanel) {
    qTitle.textContent = `${tpl.label} — Key Questions`;
    qList.innerHTML = tpl.questions.map(q => `<li>${q}</li>`).join('');
    qPanel.classList.add('visible');
  }

  // Pre-fill form fields with template defaults (only empty fields)
  Object.entries(tpl.prefill).forEach(([id, val]) => {
    const el = form.querySelector(`#${CSS.escape(id)}`);
    if (!el) return;
    if (el.tagName === 'SELECT') {
      el.value = val;
    } else if (!el.value) {
      el.value = val;
    }
  });
}

// -- Field tooltip floating panel --------------------------------------------
let _tipEl = null;
function _ensureTipEl() {
  if (!_tipEl) {
    _tipEl = document.createElement('div');
    _tipEl.id = 'field-tip-panel';
    document.body.appendChild(_tipEl);
  }
  return _tipEl;
}
function showFieldTip(e, text) {
  const el = _ensureTipEl();
  el.textContent = text;
  el.classList.add('visible');
  positionFieldTip(e, el);
}
function positionFieldTip(e, el) {
  el.style.visibility = 'hidden';
  el.style.display = 'block';
  const rect = e.currentTarget.getBoundingClientRect();
  const panelRect = el.getBoundingClientRect();
  let top = rect.bottom + window.scrollY + 8;
  let left = rect.left + window.scrollX - 8;
  if (left + panelRect.width > window.innerWidth - 16) {
    left = window.innerWidth - panelRect.width - 16;
  }
  if (left < 8) left = 8;
  if (top + panelRect.height > window.innerHeight + window.scrollY - 16) {
    top = rect.top + window.scrollY - panelRect.height - 8;
  }
  el.style.top = top + 'px';
  el.style.left = left + 'px';
  el.style.visibility = 'visible';
}
function hideFieldTip() {
  if (_tipEl) _tipEl.classList.remove('visible');
}

// -- Generate ----------------------------------------------------------------
function resetProgress() {
  document.getElementById('progress-panel').classList.remove('active');
  document.getElementById('progress-log').innerHTML = '';
  document.getElementById('result-bar').classList.remove('show');
  document.querySelectorAll('.step-dot').forEach(d => d.classList.remove('active', 'done'));
  document.getElementById('btn-generate').disabled = false;
}

function collectFormData() {
  const data = {};
  document.getElementById('report-form').querySelectorAll('input, select, textarea').forEach(el => {
    let val = el.value.trim();
    if (el.type === 'number') val = val ? Number(val) : 0;
    if (val === 'true') val = true;
    if (val === 'false') val = false;
    data[el.id] = val;
  });
  return data;
}

function setStep(n) {
  const dots = document.querySelectorAll('.step-dot');
  dots.forEach((d, i) => {
    d.classList.remove('active', 'done');
    if (i < n - 1) d.classList.add('done');
    else if (i === n - 1) d.classList.add('active');
  });
  const lbl = document.getElementById('stage-label');
  if (lbl && dots[n - 1]) lbl.textContent = dots[n - 1].dataset.label || '';
}

function addLogLine(type, message) {
  const log = document.getElementById('progress-log');
  const line = document.createElement('div');
  line.className = `log-line type-${type}`;
  const now = new Date().toLocaleTimeString('en-GB', { hour12: false });
  const timeSpan = document.createElement('span');
  timeSpan.className = 'log-time';
  timeSpan.textContent = now;
  const msgSpan = document.createElement('span');
  msgSpan.textContent = message;  // textContent — never innerHTML for AI-generated content
  line.appendChild(timeSpan);
  line.appendChild(msgSpan);
  log.appendChild(line);
  log.scrollTop = log.scrollHeight;
}

async function generate() {
  if (!activeReport) return;
  const data = collectFormData();
  const form = document.getElementById('report-form');
  for (const el of form.querySelectorAll('[required]')) {
    if (!el.value.trim()) {
      el.focus();
      el.style.borderColor = 'var(--red)';
      setTimeout(() => el.style.borderColor = '', 2000);
      showToast('Please fill in all required fields', 'error');
      return;
    }
  }
  const noScan = document.getElementById('toggle-no-scan').checked;
  data._no_scan = noScan;
  const rc = _regionCfg();
  data.region = rc.slug;
  data.region_label = rc.label;
  data.region_regulators = rc.regs;
  document.getElementById('btn-generate').disabled = true;
  document.getElementById('progress-panel').classList.add('active');
  document.getElementById('result-bar').classList.remove('show');
  document.getElementById('progress-log').innerHTML = '';
  setStep(1);
  if (currentEventSource) { currentEventSource.close(); currentEventSource = null; }
  try {
    const response = await fetch(`/api/generate/${activeReport.id}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop();
      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        try { handleSSEEvent(JSON.parse(line.slice(6))); } catch {}
      }
    }
  } catch (err) {
    addLogLine('error', `Connection error: ${err.message}`);
    document.getElementById('btn-generate').disabled = false;
    showToast('Generation failed -- see log', 'error');
  }
}

function handleSSEEvent(event) {
  switch (event.type) {
    case 'progress':
      addLogLine('progress', event.message);
      if (event.step) setStep(event.step);
      break;
    case 'log':
      addLogLine('log', event.message);
      break;
    case 'complete': {
      addLogLine('complete', event.message);
      setStep(5);
      document.getElementById('btn-generate').disabled = false;
      const bar = document.getElementById('result-bar');
      bar.classList.add('show');
      document.getElementById('result-msg').textContent = event.message;
      _lastGeneratedFile = event.filename;
      const link = document.getElementById('download-link');
      link.dataset.dl = event.filename;
      link.href = `/api/download/${encodeURIComponent(event.filename)}`;
      // Update PDF button to point at the server-side PDF endpoint
      const pdfBtn = document.getElementById('download-pdf-btn');
      if (pdfBtn) pdfBtn.dataset.dl = event.filename;
      // Auto-download the .docx immediately so it's saved to Downloads before the
      // server can lose the file on a Render restart
      triggerDocxDownload(event.filename);
      showToast(`${activeReport.title} saved to your Downloads folder`, 'success');
      loadRecentReports();
      break;
    }
    case 'error':
      addLogLine('error', event.message);
      document.getElementById('btn-generate').disabled = false;
      showToast(event.message, 'error');
      break;
  }
}

// -- FCA Regulatory Feed -----------------------------------------------------
async function loadFCAUpdates() {
  const feed = document.getElementById('reg-feed');
  const dutyStrip = document.getElementById('duty-strip');
  const dutyRules = document.getElementById('duty-rules');
  if (!feed) return;
  try {
    const res = await fetch('/api/fca-updates', { credentials: 'same-origin' });
    if (!res.ok) return;
    const data = await res.json();
    if (data.consumer_duty_obligations?.length) {
      dutyRules.innerHTML = data.consumer_duty_obligations.map(d => `
        <div class="duty-rule">
          <span class="rule-ref">${d.rule}</span>
          <span>${d.obligation}</span>
        </div>`).join('');
      dutyStrip.style.display = 'flex';
    }
    const news = data.news || [];
    if (!news.length) {
      feed.innerHTML = '<div class="reg-item"><div class="reg-dot"></div><div class="reg-body"><div class="reg-headline">No regulatory updates available.</div></div></div>';
      return;
    }
    feed.innerHTML = news.map(n => `
      <div class="reg-item sev-${escapeHTML(n.severity)}">
        <div class="reg-dot"></div>
        <div class="reg-body">
          <div class="reg-meta">
            <span class="reg-date">${escapeHTML(n.date)}</span>
            <span class="reg-type">${escapeHTML(n.type)}</span>
          </div>
          <div class="reg-headline">${escapeHTML(n.headline)}</div>
          <div class="reg-detail">${escapeHTML(n.detail)}</div>
          <div class="reg-tags">${(n.tags || []).map(t => `<span class="reg-tag">${escapeHTML(t)}</span>`).join('')}</div>
        </div>
      </div>`).join('');
    const el = document.getElementById('stat-new-rules');
    if (el && data.new_rules?.length) animateStat(el, data.new_rules.length);
  } catch (e) {
    feed.innerHTML = '<div class="reg-item"><div class="reg-dot"></div><div class="reg-body"><div class="reg-headline" style="color:var(--text-3)">FCA regulatory feed unavailable — check connection or refresh the page</div></div></div>';
  }
}

// -- Regional Regulatory Feeds -----------------------------------------------
async function loadRegionalFeed(slug, feedId) {
  const feed = document.getElementById(feedId);
  if (!feed) return;
  try {
    const res = await fetch(`/api/regional-updates/${slug}`, { credentials: 'same-origin' });
    if (!res.ok) {
      feed.innerHTML = `<div class="reg-item"><div class="reg-dot"></div><div class="reg-body"><div class="reg-headline" style="color:var(--text-3)">${slug} intelligence feed unavailable — refresh to retry</div></div></div>`;
      return;
    }
    const data = await res.json();
    const news = data.news || [];
    if (!news.length) {
      feed.innerHTML = '<div class="reg-item"><div class="reg-dot"></div><div class="reg-body"><div class="reg-headline">No updates available.</div></div></div>';
      return;
    }
    feed.innerHTML = news.map(n => `
      <div class="reg-item sev-${escapeHTML(n.severity)}">
        <div class="reg-dot"></div>
        <div class="reg-body">
          <div class="reg-meta">
            <span class="reg-date">${escapeHTML(n.date)}</span>
            ${n.regulator ? `<span class="reg-type">${escapeHTML(n.regulator)}</span>` : ''}
            ${n.country ? `<span class="reg-country">${escapeHTML(n.country)}</span>` : ''}
            <span class="reg-type">${escapeHTML(n.type)}</span>
          </div>
          <div class="reg-headline">${escapeHTML(n.headline)}</div>
          <div class="reg-detail">${escapeHTML(n.detail)}</div>
          <div class="reg-tags">${(n.tags || []).map(t => `<span class="reg-tag">${escapeHTML(t)}</span>`).join('')}</div>
        </div>
      </div>`).join('');
  } catch (e) {
    feed.innerHTML = `<div class="reg-item"><div class="reg-dot"></div><div class="reg-body"><div class="reg-headline" style="color:var(--text-3)">${slug} intelligence feed unavailable — refresh to retry</div></div></div>`;
  }
}

// -- Reliable DOCX download (fetch → Blob → programmatic click) ---------------
let _lastGeneratedFile = null;

async function triggerDocxDownload(filename) {
  if (!filename) { showToast('No report file — generate a report first', 'error'); return; }
  try {
    const res = await fetch(`/api/download/${encodeURIComponent(filename)}`, { credentials: 'same-origin' });
    if (!res.ok) throw new Error(`Server responded ${res.status}`);
    const blob = await res.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.style.display = 'none';
    a.href     = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 3000);
  } catch (err) {
    console.error('Download failed', err);
    showToast('Download failed — please try again', 'error');
  }
}

// -- Recent Reports ----------------------------------------------------------
async function loadRecentReports() {
  const tbody = document.getElementById('recent-tbody');
  if (!tbody) return;
  try {
    const res = await fetch('/api/reports', { credentials: 'same-origin' });
    const reports = await res.json();
    if (!reports.length) {
      tbody.innerHTML = '<tr><td colspan="4" class="no-reports">No reports generated yet</td></tr>';
      return;
    }
    tbody.innerHTML = reports.map(r => `
      <tr>
        <td>${r.filename.replace('_draft.docx', '').replace(/_/g, ' ')}</td>
        <td>${r.generated}</td>
        <td>${r.size_kb} KB</td>
        <td><button class="btn-dl-sm" data-dl="${r.filename}">&#8595; Download</button></td>
      </tr>`).join('');
    const stat = document.getElementById('stat-reports');
    if (stat) stat.textContent = reports.length;
    // Event delegation — one listener covers all Download buttons
    tbody.addEventListener('click', e => {
      const btn = e.target.closest('[data-dl]');
      if (btn) triggerDocxDownload(btn.dataset.dl);
    }, { once: false });
  } catch (e) {
    tbody.innerHTML = '<tr><td colspan="4" class="no-reports">Error loading reports</td></tr>';
  }
}

// ── Audit Intelligence Corpus ─────────────────────────────────────────────────

const _AC = {
  _OPINION_CLASS: {
    unqualified: 'ac-opinion-unqualified',
    qualified:   'ac-opinion-qualified',
    adverse:     'ac-opinion-adverse',
    disclaimer:  'ac-opinion-disclaimer',
    unknown:     'ac-opinion-unknown',
    enforcement: 'ac-opinion-adverse',
    registration:'ac-opinion-unknown',
  },
  _SOURCE_LABEL: {
    sec_edgar:       'SEC EDGAR',
    companies_house: 'Companies House',
    pcaob:           'PCAOB',
    fca_notices:     'FCA Notices',
    eurosai:         'EUROSAI',
  },

  async loadStats() {
    try {
      const res = await fetch('/api/audit-corpus/stats', { credentials: 'same-origin' });
      if (!res.ok) return;
      const data = await res.json();
      const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
      set('ac-total',     (data.total || 0).toLocaleString());
      set('ac-countries', (data.countries_covered || 0).toLocaleString());
      set('ac-firms',     Object.keys(data.by_firm || {}).length);
      set('ac-sources',   Object.keys(data.by_source || {}).length);
      this._renderFirmBreakdown(data.by_firm || {});
      // Show admin bar if role allows — check via presence of ingest button
    } catch (_) {}
  },

  _renderFirmBreakdown(byFirm) {
    const wrap = document.getElementById('ac-firm-breakdown');
    if (!wrap) return;
    wrap.innerHTML = Object.entries(byFirm)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 12)
      .map(([firm, cnt]) =>
        `<div class="ac-firm-pill"><span>${firm}</span><span class="ac-fp-count">${cnt.toLocaleString()}</span></div>`
      ).join('');
  },

  async search() {
    const tbody = document.getElementById('ac-tbody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="8" class="ac-empty">Searching…</td></tr>';

    const params = new URLSearchParams({
      entity:  document.getElementById('ac-q-entity')?.value  || '',
      region:  document.getElementById('ac-q-region')?.value  || '',
      firm:    document.getElementById('ac-q-firm')?.value    || '',
      opinion: document.getElementById('ac-q-opinion')?.value || '',
      year:    document.getElementById('ac-q-year')?.value    || '',
      limit: 50,
    });

    try {
      const res = await fetch(`/api/audit-corpus/search?${params}`, { credentials: 'same-origin' });
      if (!res.ok) throw new Error(res.status);
      const data = await res.json();
      const rows = data.results || [];

      if (!rows.length) {
        tbody.innerHTML = '<tr><td colspan="8" class="ac-empty">No records found — try broader filters or ingest data first.</td></tr>';
        return;
      }

      tbody.innerHTML = rows.map(r => {
        const opClass = this._OPINION_CLASS[r.opinion_type] || 'ac-opinion-unknown';
        const srcLabel = this._SOURCE_LABEL[r.source] || r.source;
        const srcClass = `ac-src-${r.source}`;
        const link = r.audit_url
          ? `<a href="${r.audit_url}" target="_blank" rel="noopener" style="color:var(--text-2)">↗</a>`
          : '—';
        const entity = (r.entity_name || '').slice(0, 40) + ((r.entity_name || '').length > 40 ? '…' : '');
        return `<tr>
          <td title="${r.entity_name}">${entity}</td>
          <td>${r.region || '—'}</td>
          <td>${r.country || '—'}</td>
          <td>${r.firm || '—'}</td>
          <td><span class="ac-opinion ${opClass}">${r.opinion_type || '—'}</span></td>
          <td>${(r.period_end || '').slice(0, 7) || '—'}</td>
          <td><span class="ac-source-chip ${srcClass}">${srcLabel}</span></td>
          <td>${link}</td>
        </tr>`;
      }).join('');
    } catch (err) {
      tbody.innerHTML = `<tr><td colspan="8" class="ac-empty">Error loading corpus — ${err.message}</td></tr>`;
    }
  },

  async ingest(source) {
    const status = document.getElementById('ac-ingest-status');
    const btn    = document.getElementById('ac-btn-ingest');
    if (!btn) return;
    btn.disabled = true;
    if (status) status.textContent = 'Ingesting… (this may take several minutes)';
    try {
      const res = await fetch('/api/audit-corpus/ingest', {
        method: 'POST',
        credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ source, limit: 2000 }),
      });
      if (!res.ok) throw new Error(res.status);
      const { job_id } = await res.json();
      let elapsed = 0;
      while (true) {
        await new Promise(r => setTimeout(r, 4000));
        elapsed += 4;
        if (status) status.textContent = `Ingesting… ${elapsed}s elapsed`;
        const poll = await fetch(`/api/ingest-job/${job_id}`, { credentials: 'same-origin' });
        if (!poll.ok) throw new Error(poll.status);
        const job = await poll.json();
        if (job.status === 'done') {
          if (status) status.textContent = `✓ ${job.total} records ingested`;
          await this.loadStats();
          await this.search();
          break;
        } else if (job.status === 'error') {
          if (status) status.textContent = `Error: ${job.error}`;
          break;
        }
      }
    } catch (err) {
      if (status) status.textContent = `Ingest failed: ${err.message}`;
    } finally {
      btn.disabled = false;
    }
  },

  init() {
    document.getElementById('ac-btn-search')?.addEventListener('click', () => this.search());
    document.getElementById('ac-q-entity')?.addEventListener('keydown', e => {
      if (e.key === 'Enter') this.search();
    });
    document.getElementById('ac-btn-ingest')?.addEventListener('click', () => {
      const src = document.getElementById('ac-ingest-source')?.value || 'all';
      this.ingest(src);
    });
    // Load stats + initial empty search on portal open
    this.loadStats().then(() => this.search());
  },
};

// -- Enforcement Fines Panel -------------------------------------------------
async function loadEnforcement() {
  try {
    const res = await fetch('/api/enforcement', { credentials: 'same-origin' });
    if (!res.ok) return;
    const items = await res.json();
    if (!items || !items.length) return;

    const title = document.getElementById('enforcement-section-title');
    const grid = document.getElementById('enforcement-grid');
    if (!title || !grid) return;

    title.style.display = 'flex';
    grid.innerHTML = items.slice(0, 12).map(e => {
      const isPending = e.fine.toLowerCase().includes('pending') || e.fine.toLowerCase().includes('n/a') || e.fine.toLowerCase().includes('ban');
      return `
      <div class="enforcement-card">
        <div class="enforcement-firm">${e.firm}</div>
        <div class="enforcement-fine ${isPending ? 'amber' : ''}">${e.fine}</div>
        <div class="enforcement-rules">${(e.rules || []).map(r => `<span class="enforcement-rule-tag">${r}</span>`).join('')}</div>
        <div class="enforcement-summary">${e.summary}</div>
        <div class="enforcement-year">${e.year}</div>
      </div>`;
    }).join('');
  } catch (e) {
    // Enforcement panel is non-critical — fail silently
  }
}

// -- Stat counter animation --------------------------------------------------
function animateStat(el, target) {
  const start = parseInt(el.textContent) || 0;
  if (start === target || isNaN(target)) return;
  const duration = 600;
  const steps = 20;
  const step = (target - start) / steps;
  let current = start;
  let count = 0;
  const id = setInterval(() => {
    count++;
    current += step;
    el.textContent = Math.round(current);
    if (count >= steps) { el.textContent = target; clearInterval(id); }
  }, duration / steps);
}

// -- Toast -------------------------------------------------------------------
function showToast(msg, type = 'info') {
  const stack = document.getElementById('toast-stack');
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  const icon = type === 'success'
    ? `<svg width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg>`
    : type === 'error'
    ? `<svg width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`
    : `<svg width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>`;
  t.innerHTML = `${icon} ${msg}`;
  stack.appendChild(t);
  setTimeout(() => t.remove(), 4000);
}

// -- Quick Search (Ctrl+K / Cmd+K) -------------------------------------------
let _qsOpen = false;
let _qsIdx  = -1;

function openQuickSearch() {
  _qsOpen = true;
  _qsIdx  = -1;
  const overlay = document.getElementById('qs-overlay');
  const input   = document.getElementById('qs-input');
  overlay.classList.add('open');
  input.value = '';
  renderQsResults('');
  requestAnimationFrame(() => input.focus());
}

function closeQuickSearch() {
  _qsOpen = false;
  document.getElementById('qs-overlay').classList.remove('open');
}

function _qsSelect(reportId) {
  closeQuickSearch();
  const card = document.getElementById('card-' + reportId);
  if (card) {
    // If card is hidden by an active filter, reset to 'all' so it becomes visible
    if (card.classList.contains('hidden')) {
      activeFilter = 'all';
      applyFilter();
      document.querySelectorAll('.filter-btn').forEach(b => {
        b.classList.toggle('active', b.dataset.cat === 'all');
      });
    }
    // Scroll card into view, then briefly highlight it
    card.scrollIntoView({ behavior: 'smooth', block: 'center' });
    card.classList.add('qs-highlight');
    setTimeout(() => card.classList.remove('qs-highlight'), 1200);
    // Open the modal after scroll animation starts
    setTimeout(() => openModal(reportId), 350);
  } else {
    openModal(reportId);
  }
}

function renderQsResults(q) {
  const container = document.getElementById('qs-results');
  const term = q.trim().toLowerCase();
  const matches = term
    ? REPORTS.filter(r =>
        r.title.toLowerCase().includes(term) ||
        r.tag.toLowerCase().includes(term) ||
        r.desc.toLowerCase().includes(term) ||
        r.regs.toLowerCase().includes(term)
      )
    : REPORTS;

  if (!matches.length) {
    container.innerHTML = `<div class="qs-empty">No reports match "<em>${q}</em>"</div>`;
    return;
  }

  container.innerHTML = matches.map((r, i) => {
    const hi = s => {
      if (!term) return s;
      const idx = s.toLowerCase().indexOf(term);
      if (idx < 0) return s;
      return s.slice(0, idx) + `<mark class="qs-hl">${s.slice(idx, idx + term.length)}</mark>` + s.slice(idx + term.length);
    };
    return `<div class="qs-item" data-id="${r.id}" data-idx="${i}" tabindex="-1">
      <div class="qs-item-icon ${r.iconClass}">${ICONS[r.icon] || ''}</div>
      <div class="qs-item-body">
        <div class="qs-item-title">${hi(r.title)}</div>
        <div class="qs-item-meta"><span class="card-tag ${r.tagClass}">${r.tag}</span> ${hi(r.desc)}</div>
      </div>
      <div class="qs-item-regs">${r.regs.split(' - ').slice(0, 2).join(' · ')}</div>
    </div>`;
  }).join('');

  container.querySelectorAll('.qs-item').forEach(el => {
    el.addEventListener('mousedown', e => {
      e.preventDefault();
      _qsSelect(el.dataset.id);
    });
  });
  _qsIdx = -1;
}

function _qsMove(dir) {
  const items = document.querySelectorAll('.qs-item');
  if (!items.length) return;
  items[_qsIdx < 0 ? 0 : _qsIdx]?.classList.remove('qs-focus');
  _qsIdx = Math.max(0, Math.min(items.length - 1, _qsIdx + dir));
  const active = items[_qsIdx];
  active?.classList.add('qs-focus');
  active?.scrollIntoView({ block: 'nearest' });
}

// -- Daily Intelligence Briefing ---------------------------------------------
let _dailyRunning = false;

const TOPIC_ICONS = {
  // UK
  fca_enforcement:      '⚖',
  cass_updates:         '📋',
  smcr_cocon:           '👤',
  op_resilience:        '🛡',
  client_money_market:  '£',
  consumer_duty:        '🏛',
  ps26_incident:        '📡',
  // North America
  sec_finra:            '🏛',
  us_banking_federal:   '🏦',
  canada_osfi:          '🍁',
  // Latin America
  brazil_cvm:           '🌎',
  mexico_cnbv:          '🌎',
  latam_andes:          '🌎',
  andes_latam:          '🌎',
  // Asia-Pacific
  singapore_mas:        '🌏',
  hong_kong_hkma:       '🌏',
  japan_fsa:            '🌏',
  china_nfra:           '🌏',
  china_csrc:           '🌏',
  india_sebi:           '🌏',
  australia_asic:       '🌏',
  // Africa
  south_africa_fsca:    '🌍',
  nigeria_cbn:          '🌍',
  kenya_east_africa:    '🌍',
};

const REGION_LABELS = {
  'UK':            'UK — FCA · CASS · SM&CR · Operational Resilience',
  'North America': 'North America — USA (Fed · SEC · OCC · FDIC · CFTC · FinCEN · OFAC) · Canada (OSFI · OSC · AMF · FINTRAC)',
  'Latin America': 'Latin America — Brazil (BCB · CVM) · Mexico (BANXICO · CNBV) · Colombia (SFC) · Chile (CMF) · Peru (SBS) · Argentina (BCRA · CNV) · GAFILAT',
  'Asia':          'Asia-Pacific — Singapore (MAS) · Hong Kong (HKMA · SFC) · China (NFRA · CSRC · PBOC) · Japan (FSA) · India (RBI · SEBI) · Australia (ASIC · APRA) · APG',
  'Africa':        'Africa — South Africa (PA/SARB · FSCA Twin Peaks) · Nigeria (CBN) · Kenya (CBK · CMA) · GIABA · ESAAMLG · GABAC',
};

// Region panel metadata — icon, accent colour, regulator short-list, anchor id
const _UK_GLOBE_SVG = '<svg class="rg-globe-xs" viewBox="0 0 60 60" fill="none" xmlns="http://www.w3.org/2000/svg"><rect width="60" height="60" fill="#012169"/><polygon points="0,0 7,0 60,54 60,60 53,60 0,6" fill="white"/><polygon points="53,0 60,0 60,6 7,60 0,60 0,54" fill="white"/><polygon points="0,0 3,0 30,28 30,32 0,7" fill="#C8102E"/><polygon points="57,0 60,0 60,7 30,32 30,28" fill="#C8102E"/><polygon points="0,53 0,60 3,60 30,32 30,28" fill="#C8102E"/><polygon points="57,60 60,60 60,53 30,28 30,32" fill="#C8102E"/><rect x="22" y="0" width="16" height="60" fill="white"/><rect x="0" y="21" width="60" height="18" fill="white"/><rect x="25" y="0" width="10" height="60" fill="#C8102E"/><rect x="0" y="25" width="60" height="10" fill="#C8102E"/></svg>';
const _EU_GLOBE_SVG  = '<svg class="rg-globe-xs" viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg"><rect width="60" height="60" fill="#003399"/><g fill="#FFCC00" text-anchor="middle" dominant-baseline="central" font-size="6" font-family="serif"><text x="30" y="15">★</text><text x="37.5" y="17">★</text><text x="43" y="22.5">★</text><text x="45" y="30">★</text><text x="43" y="37.5">★</text><text x="37.5" y="43">★</text><text x="30" y="45">★</text><text x="22.5" y="43">★</text><text x="17" y="37.5">★</text><text x="15" y="30">★</text><text x="17" y="22.5">★</text><text x="22.5" y="17">★</text></g></svg>';

const REGIONS_META = {
  'UK': {
    icon: _UK_GLOBE_SVG,
    accent: '#1d6bb5',
    regulators: 'FCA · CASS · SM&CR · Bank of England · CBEST',
    anchorId: 'region-anchor-UK',
  },
  'North America': {
    icon: '🌎',
    accent: '#1a6b3c',
    regulators: 'Fed · SEC · OCC · FDIC · CFTC · FinCEN · OFAC · OSFI · FINTRAC · OSC · AMF',
    anchorId: 'region-anchor-North_America',
  },
  'Latin America': {
    icon: '🌎',
    accent: '#8b6914',
    regulators: 'BCB · CVM · BANXICO · CNBV · SFC · CMF · SBS · BCRA · CNV · GAFILAT',
    anchorId: 'region-anchor-Latin_America',
  },
  'Asia': {
    icon: '🌏',
    accent: '#0e7490',
    regulators: 'MAS · HKMA · SFC · NFRA · CSRC · PBOC · FSA · RBI · SEBI · ASIC · APRA · APG',
    anchorId: 'region-anchor-Asia',
  },
  'Africa': {
    icon: '🌍',
    accent: '#9a3412',
    regulators: 'PA/SARB · FSCA · CBN · CBK · CMA · GIABA · ESAAMLG · GABAC',
    anchorId: 'region-anchor-Africa',
  },
  'Europe': {
    icon: _EU_GLOBE_SVG,
    accent: '#003399',
    regulators: 'ESMA · ECB · EBA · AMLA · BaFin · AMF · CBI · CSSF · FINMA · DORA',
    anchorId: 'region-anchor-Europe',
  },
};

function renderRegionsPanel(data) {
  const panel = document.getElementById('regions-panel');
  if (!panel) return;

  const topics = data.topics || [];
  const regionOrder = ['UK', 'North America', 'Latin America', 'Asia', 'Africa', 'Europe'];

  // Group topics by region
  const byRegion = {};
  topics.forEach(t => { const r = t.region || 'UK'; (byRegion[r] = byRegion[r] || []).push(t); });

  panel.innerHTML = regionOrder.map(r => {
    const meta    = REGIONS_META[r] || { icon: '🌐', accent: 'var(--accent)', regulators: r, anchorId: '' };
    const group   = byRegion[r] || [];
    const total   = group.length;
    const scanned = group.filter(t => !t.error).length;
    const failed  = group.filter(t => t.error && t.error !== 'no_scan').length;
    const providers = [...new Set(group.map(t => t.provider).filter(Boolean))];
    const latest  = group.find(t => t.scanned_at);
    const ts      = latest ? _relativeTime(latest.scanned_at) : '';

    let statusCls, statusText, errorHint = '';
    if (!total || group.every(t => t.error === 'no_scan')) {
      statusCls = 'rc-status--idle';  statusText = 'Not yet run';
    } else if (failed > 0 && scanned === 0) {
      const firstErr = group.find(t => t.error && t.error !== 'no_scan')?.error || '';
      if (firstErr === 'all_failed') {
        statusCls = 'rc-status--error'; statusText = 'Rate limited — retry in 1 min';
      } else if (firstErr === 'no_provider') {
        statusCls = 'rc-status--error'; statusText = 'No API key configured';
      } else {
        statusCls = 'rc-status--error'; statusText = 'Scan failed';
      }
    } else if (failed > 0) {
      statusCls = 'rc-status--partial'; statusText = `${scanned}/${total} scanned`;
    } else {
      statusCls = 'rc-status--live';  statusText = 'Live';
    }

    // First valid summary snippet
    const snippetTopic = group.find(t => t.summary && !t.error);
    const snippet = snippetTopic
      ? snippetTopic.summary.split('\n').find(l => l.trim()) || ''
      : '';

    return `<div class="region-card" data-region="${r}"
        style="--rc-accent:${meta.accent}">
      <div class="rc-icon">${meta.icon}</div>
      <div class="rc-body">
        <div class="rc-header">
          <span class="rc-name">${r}</span>
          <span class="rc-badge">${total} topics</span>
        </div>
        <div class="rc-regulators">${meta.regulators}</div>
        <div class="rc-meta">
          ${ts ? `<span class="rc-ts">${ts}</span>` : ''}
          ${providers.length ? `<span class="rc-providers-used">via ${providers.join(', ')}</span>` : ''}
        </div>
        <span class="rc-status ${statusCls}">${statusText}</span>
        ${snippet ? `<div class="rc-snippet">${snippet.replace(/^[•\-*]\s*/, '').slice(0, 120)}…</div>` : ''}
        <button class="rc-drill-btn" data-action="drill">Drill Down ›</button>
      </div>
    </div>`;
  }).join('');
}

function scrollToRegion(region) {
  setActiveRegionTab(region);
  const grid = document.getElementById('briefing-grid');
  if (grid) grid.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function _relativeTime(isoStr) {
  if (!isoStr) return '';
  const diff = Date.now() - new Date(isoStr).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1)  return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24)  return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

async function loadDailyBriefing() {
  try {
    const res = await fetch('/api/daily-briefing', { credentials: 'same-origin' });
    if (!res.ok) return;
    const data = await res.json();
    renderDailyBriefing(data);
    _updateAlertBadge(data);
  } catch (e) {
    // Not yet run — show empty state (already in HTML)
  }
}

function _updateAlertBadge(data) {
  // UX-2: Show HIGH/MED count badge in header after briefing loads
  const badge = document.getElementById('alert-severity-badge');
  if (!badge || !data) return;
  const topics = data.topics || [];
  let high = 0, med = 0;
  topics.forEach(t => {
    if (t.risk_level === 'HIGH')   high++;
    else if (t.risk_level === 'MEDIUM') med++;
  });
  if (high > 0 || med > 0) {
    badge.textContent = `${high} HIGH  ${med} MED`;
    badge.style.display = 'inline-flex';
    badge.style.background = high > 0 ? 'rgba(239,68,68,0.15)' : 'rgba(234,179,8,0.15)';
    badge.style.color = high > 0 ? '#EF4444' : '#EAB308';
    badge.setAttribute('aria-label', `${high} high severity, ${med} medium severity alerts`);
  }
}

const RISK_LEVEL_CLS = { HIGH: 'risk-high', MEDIUM: 'risk-medium', LOW: 'risk-low' };

function _renderTopicCard(t) {
  const icon = TOPIC_ICONS[t.id] || '●';
  const hasError = t.error && t.error !== 'no_scan';
  const region = t.region || 'UK';

  const providerBadge = t.provider
    ? `<span class="briefing-provider">${t.provider}</span>`
    : (t.error === 'no_scan' ? '<span class="briefing-provider muted">offline</span>' : '');
  const enrichBadge = t.enriched_by
    ? `<span class="briefing-provider enriched">+ ${t.enriched_by}</span>`
    : '';
  const riskBadge = t.risk_level
    ? `<span class="risk-badge ${RISK_LEVEL_CLS[t.risk_level] || ''}">${t.risk_level}</span>`
    : '';
  const deadlineBadge = t.compliance_deadline
    ? `<span class="briefing-deadline"><span class="briefing-deadline-label">Deadline</span> ${t.compliance_deadline}</span>`
    : '';
  const citationLinks = (t.citations || []).slice(0, 3).map((_, i) =>
    `<span class="briefing-citation">[${i + 1}]</span>`
  ).join('');

  // DeepSeek insight block (shown above raw summary if present)
  const insightHtml = t.insight
    ? `<div class="briefing-insight">${t.insight}</div>`
    : '';

  // Key actions checklist (from DeepSeek enrichment)
  const actionsHtml = t.key_actions?.length
    ? `<ul class="briefing-actions">${t.key_actions.map(a => `<li>${a}</li>`).join('')}</ul>`
    : '';

  // Raw summary lines
  const summary = t.summary || 'No data available.';
  const lines = summary.split('\n').filter(l => l.trim()).map(l =>
    l.startsWith('•') || l.startsWith('-') || l.startsWith('*')
      ? `<li>${l.replace(/^[•\-*]\s*/, '')}</li>`
      : `<p>${l}</p>`
  ).join('');

  return `<div class="briefing-card${hasError ? ' briefing-card--error' : ''}" data-region="${region}">
    <div class="briefing-card-head">
      <span class="briefing-icon">${icon}</span>
      <div class="briefing-title-group">
        <span class="briefing-card-title">${t.title}</span>
        ${riskBadge ? `<div class="briefing-risk-row">${riskBadge}</div>` : ''}
        ${deadlineBadge ? `<div class="briefing-deadline-row">${deadlineBadge}</div>` : ''}
        <div class="briefing-status-row"><span class="briefing-status-label">Status</span><span class="briefing-status-chip">⏱ ${t.status || 'Ongoing'}</span></div>
      </div>
      <span class="briefing-card-meta">${citationLinks}</span>
    </div>
    ${insightHtml}
    ${actionsHtml}
    <div class="briefing-card-body${t.insight ? ' briefing-card-body--secondary' : ''}">${lines || summary}</div>
  </div>`;
}

function setActiveRegionTab(region) {
  // Update tab active state
  document.querySelectorAll('.region-tab').forEach(t => {
    t.classList.toggle('active', t.dataset.region === region);
  });
  // Show/hide region labels and topic cards
  const grid = document.getElementById('briefing-grid');
  if (!grid) return;
  grid.querySelectorAll('.briefing-region-label').forEach(el => {
    el.style.display = (region === 'all' || el.dataset.region === region) ? '' : 'none';
  });
  grid.querySelectorAll('.briefing-card').forEach(el => {
    el.style.display = (region === 'all' || el.dataset.region === region) ? '' : 'none';
  });
  // Sync region overview card highlight
  document.querySelectorAll('.region-card[data-region]').forEach(c => {
    c.classList.toggle('active', c.dataset.region === region);
  });
}

function renderDailyBriefing(data) {
  renderRegionsPanel(data);

  const grid = document.getElementById('briefing-grid');
  const ts   = document.getElementById('briefing-ts');
  if (!grid) return;

  if (ts) {
    ts.textContent = data.generated_date
      ? `Updated ${data.generated_date} ${data.generated_time} · ${_relativeTime(data.generated_at)}`
      : '';
  }

  const topics = data.topics || [];

  // Keep stat counters live
  const topicsStat = document.getElementById('stat-topics');
  if (topicsStat && topics.length) animateStat(topicsStat, topics.length);
  if (!topics.length) {
    grid.innerHTML = '<div class="briefing-empty">No intelligence data yet.</div>';
    return;
  }

  // Group topics by region; fall back to UK for legacy data without region field
  const byRegion = {};
  topics.forEach(t => {
    const r = t.region || 'UK';
    (byRegion[r] = byRegion[r] || []).push(t);
  });

  const regionOrder = ['UK', 'North America', 'Latin America', 'Asia', 'Africa', 'Europe'];
  const multiRegion = Object.keys(byRegion).length > 1;
  let html = '';

  regionOrder.forEach(r => {
    const group = byRegion[r];
    if (!group || !group.length) return;
    if (multiRegion) {
      const label = REGION_LABELS[r] || r;
      const anchorId = (REGIONS_META[r] || {}).anchorId || ('region-anchor-' + r.replace(/\s+/g, '_'));
      html += `<div class="briefing-region-label" id="${anchorId}" data-region="${r}">${label}</div>`;
    }
    html += group.map(_renderTopicCard).join('');
  });

  grid.innerHTML = html;
}

async function runDailyUpdate() {
  if (_dailyRunning) return;
  _dailyRunning = true;
  const btn  = document.getElementById('briefing-run-btn');
  const logW = document.getElementById('briefing-log-wrap');
  const log  = document.getElementById('briefing-log');
  if (btn) { btn.disabled = true; btn.textContent = 'Updating…'; }
  if (logW) { logW.style.display = 'block'; }
  if (log)  { log.innerHTML = ''; }

  const _addLine = (type, msg) => {
    if (!log) return;
    const div = document.createElement('div');
    div.className = `briefing-log-line type-${type}`;
    const t = new Date().toLocaleTimeString('en-GB', { hour12: false });
    const tSpan = document.createElement('span');
    tSpan.className = 'log-time';
    tSpan.textContent = t;
    const mSpan = document.createElement('span');
    mSpan.textContent = msg;  // textContent — SSE log content is AI-generated
    div.appendChild(tSpan);
    div.appendChild(mSpan);
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
  };

  try {
    const response = await fetch('/api/daily-update', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ no_scan: false }),
    });
    const reader  = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop();
      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        try {
          const ev = JSON.parse(line.slice(6));
          _addLine(ev.type, ev.message);
          if (ev.type === 'complete') {
            showToast('Daily intelligence briefing updated', 'success');
            await loadDailyBriefing();
            setTimeout(() => { if (logW) logW.style.display = 'none'; }, 4000);
          }
          if (ev.type === 'error') showToast(ev.message, 'error');
        } catch {}
      }
    }
  } catch (err) {
    _addLine('error', `Connection error: ${err.message}`);
    showToast('Daily update failed', 'error');
  } finally {
    _dailyRunning = false;
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<svg width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg> Run Update`;
    }
  }
}

// ── Intelligence Corpus ────────────────────────────────────────────────────────
const _IC = {
  _activeTab: 'screen',

  async loadStats() {
    try {
      const res = await fetch('/api/intel-corpus/stats', { credentials: 'same-origin' });
      if (!res.ok) return;
      const d = await res.json();
      const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = Number(val).toLocaleString(); };
      set('ic-sanctions',  (d.sanctions || 0));
      set('ic-kev',        (d.cisa_kev  || 0));
      set('ic-ico',        (d.ico_actions || 0));
      set('ic-policy',     (d.fca_policies || 0));
      set('ic-firms',      (d.fca_firms || 0));
      set('ic-aml',        (d.aml_countries || 0));
      set('ic-regulators', (d.regulatory_actions || 0));
    } catch (_) {}
  },

  initTabs() {
    const tabBar = document.getElementById('ic-tabs');
    if (!tabBar) return;
    tabBar.querySelectorAll('.ic-tab').forEach(btn => {
      btn.addEventListener('click', () => {
        const tab = btn.dataset.tab;
        tabBar.querySelectorAll('.ic-tab').forEach(b => b.classList.remove('ic-tab--active'));
        btn.classList.add('ic-tab--active');
        document.querySelectorAll('.ic-panel').forEach(p => p.classList.remove('ic-panel--active'));
        const panel = document.getElementById(`ic-tab-${tab}`);
        if (panel) panel.classList.add('ic-panel--active');
        this._activeTab = tab;
      });
    });
  },

  async searchSanctions() {
    const q       = document.getElementById('ic-screen-q')?.value.trim() || '';
    const country = document.getElementById('ic-screen-country')?.value.trim() || '';
    const source  = document.getElementById('ic-screen-source')?.value || '';
    const params  = new URLSearchParams({ q, country, source, limit: '100' });
    try {
      const res = await fetch(`/api/intel-corpus/sanctions/search?${params}`, { credentials: 'same-origin' });
      const d   = await res.json();
      const tbody = document.getElementById('ic-screen-tbody');
      if (!tbody) return;
      tbody.innerHTML = (d.results || []).map(r => `
        <tr>
          <td title="${r.name}">${_IC._esc(r.name)}</td>
          <td>${_IC._esc(r.type || 'entity')}</td>
          <td><span class="ic-badge ic-badge--${r.source?.includes('BLACK') ? 'black' : 'high'}">${_IC._esc(r.source)}</span></td>
          <td>${_IC._esc(r.regime || '—')}</td>
          <td>${_IC._esc(r.country || '—')}</td>
          <td style="color:var(--text-3)">${_IC._esc(r.reference || '—')}</td>
        </tr>`).join('') || '<tr><td colspan="6" style="text-align:center;color:var(--text-3);padding:20px">No matches</td></tr>';
    } catch (e) { console.warn('[IC] Sanctions search error', e); }
  },

  async searchKEV() {
    const vendor  = document.getElementById('ic-kev-vendor')?.value.trim() || '';
    const product = document.getElementById('ic-kev-product')?.value.trim() || '';
    const date    = document.getElementById('ic-kev-date')?.value.trim() || '';
    const params  = new URLSearchParams({ vendor, product, date_from: date, limit: '100' });
    try {
      const res = await fetch(`/api/intel-corpus/kev?${params}`, { credentials: 'same-origin' });
      const d   = await res.json();
      const tbody = document.getElementById('ic-kev-tbody');
      if (!tbody) return;
      tbody.innerHTML = (d.results || []).map(r => `
        <tr>
          <td style="color:#38bdf8">${_IC._esc(r.cve_id)}</td>
          <td>${_IC._esc(r.vendor)}</td>
          <td>${_IC._esc(r.product)}</td>
          <td class="wrap" title="${r.vuln_name}">${_IC._esc(r.vuln_name)}</td>
          <td style="color:var(--text-3)">${_IC._esc(r.date_added)}</td>
          <td>${r.ransomware === 'Known' ? '<span class="ic-badge ic-badge--high">Known</span>' : '<span class="ic-badge ic-badge--low">No</span>'}</td>
        </tr>`).join('') || '<tr><td colspan="6" style="text-align:center;color:var(--text-3);padding:20px">No CVEs found</td></tr>';
    } catch (e) { console.warn('[IC] KEV search error', e); }
  },

  async searchICO() {
    const entity = document.getElementById('ic-ico-entity')?.value.trim() || '';
    const year   = document.getElementById('ic-ico-year')?.value.trim() || '';
    const params = new URLSearchParams({ entity, year, limit: '100' });
    try {
      const res = await fetch(`/api/intel-corpus/ico?${params}`, { credentials: 'same-origin' });
      const d   = await res.json();
      const tbody = document.getElementById('ic-ico-tbody');
      if (!tbody) return;
      tbody.innerHTML = (d.results || []).map(r => `
        <tr>
          <td>${_IC._esc(r.entity)}</td>
          <td>${_IC._esc(r.action_type || 'enforcement')}</td>
          <td style="color:${r.amount > 100000 ? '#ff6050' : '#00e676'}">${r.amount ? '£' + Number(r.amount).toLocaleString() : '—'}</td>
          <td style="color:var(--text-3)">${_IC._esc(r.issued_date || '—')}</td>
          <td class="wrap">${_IC._esc((r.summary || '').slice(0, 120))}</td>
        </tr>`).join('') || '<tr><td colspan="5" style="text-align:center;color:var(--text-3);padding:20px">No actions found</td></tr>';
    } catch (e) { console.warn('[IC] ICO search error', e); }
  },

  async searchPolicy() {
    const type_  = document.getElementById('ic-pol-type')?.value || '';
    const topic  = document.getElementById('ic-pol-topic')?.value.trim() || '';
    const year   = document.getElementById('ic-pol-year')?.value.trim() || '';
    const params = new URLSearchParams({ type_: type_, topic, year, limit: '100' });
    try {
      const res = await fetch(`/api/intel-corpus/fca-policy?${params}`, { credentials: 'same-origin' });
      const d   = await res.json();
      const tbody = document.getElementById('ic-pol-tbody');
      if (!tbody) return;
      tbody.innerHTML = (d.results || []).map(r => `
        <tr>
          <td style="color:#38bdf8;font-weight:600">${_IC._esc(r.ref || '—')}</td>
          <td><span class="ic-badge ic-badge--low">${_IC._esc(r.type)}</span></td>
          <td class="wrap" title="${r.title}">${r.url ? `<a href="${r.url}" target="_blank" style="color:var(--text-2);text-decoration:underline">${_IC._esc(r.title)}</a>` : _IC._esc(r.title)}</td>
          <td style="color:var(--text-3)">${_IC._esc(r.issued_date || '—')}</td>
          <td style="color:var(--text-3)">${_IC._esc(r.topics || '—')}</td>
        </tr>`).join('') || '<tr><td colspan="5" style="text-align:center;color:var(--text-3);padding:20px">No publications found</td></tr>';
    } catch (e) { console.warn('[IC] Policy search error', e); }
  },

  async searchAML() {
    const region = document.getElementById('ic-aml-region')?.value || '';
    const year   = parseInt(document.getElementById('ic-aml-year')?.value || '0') || 0;
    const params = new URLSearchParams({ region, year: year || '', limit: '150' });
    try {
      const res = await fetch(`/api/intel-corpus/aml?${params}`, { credentials: 'same-origin' });
      const d   = await res.json();
      const tbody = document.getElementById('ic-aml-tbody');
      if (!tbody) return;
      tbody.innerHTML = (d.results || []).map(r => {
        const score = parseFloat(r.score || 0);
        const cls   = score >= 6 ? 'high' : score >= 4 ? 'medium' : 'low';
        const fatf  = r.fatf_status?.toUpperCase() || 'STANDARD';
        const fatfCls = fatf === 'BLACK' ? 'black' : fatf === 'GREY' ? 'grey' : 'low';
        return `<tr>
          <td>${_IC._esc(r.country)}</td>
          <td style="color:var(--text-3)">${_IC._esc(r.iso2 || '—')}</td>
          <td style="color:var(--text-3)">${_IC._esc(r.region || '—')}</td>
          <td><span class="ic-badge ic-badge--${cls}">${score.toFixed(1)}</span></td>
          <td style="color:var(--text-3)">#${r.rank || '—'}</td>
          <td><span class="ic-badge ic-badge--${fatfCls}">${fatf}</span></td>
        </tr>`;
      }).join('') || '<tr><td colspan="6" style="text-align:center;color:var(--text-3);padding:20px">No data</td></tr>';
    } catch (e) { console.warn('[IC] AML search error', e); }
  },

  async searchFCARegister() {
    const name   = document.getElementById('ic-reg-name')?.value.trim() || '';
    const status = document.getElementById('ic-reg-status')?.value || '';
    const params = new URLSearchParams({ name, status, limit: '100' });
    try {
      const res = await fetch(`/api/intel-corpus/fca-register?${params}`, { credentials: 'same-origin' });
      const d   = await res.json();
      const tbody = document.getElementById('ic-reg-tbody');
      if (!tbody) return;
      tbody.innerHTML = (d.results || []).map(r => `
        <tr>
          <td style="color:#38bdf8">${_IC._esc(r.firm_ref)}</td>
          <td>${_IC._esc(r.firm_name)}</td>
          <td><span class="ic-badge ic-badge--${r.status === 'Authorised' ? 'low' : 'medium'}">${_IC._esc(r.status || '—')}</span></td>
          <td style="color:var(--text-3)">${_IC._esc(r.country || 'GB')}</td>
          <td style="color:var(--text-3)">${_IC._esc(r.authorised || '—')}</td>
        </tr>`).join('') || '<tr><td colspan="5" style="text-align:center;color:var(--text-3);padding:20px">No firms found</td></tr>';
    } catch (e) { console.warn('[IC] FCA Register search error', e); }
  },

  async searchRegulators() {
    const q          = document.getElementById('ic-global-q')?.value.trim() || '';
    const regulator  = document.getElementById('ic-global-regulator')?.value || '';
    const region     = document.getElementById('ic-global-region')?.value || '';
    const action_type = document.getElementById('ic-global-type')?.value || '';
    const params = new URLSearchParams({ q, regulator, region, action_type, limit: '100' });
    try {
      const res = await fetch(`/api/intel-corpus/regulatory?${params}`, { credentials: 'same-origin' });
      const d   = await res.json();
      const fmt = (amt, ccy) => amt > 0 ? `${ccy} ${Number(amt).toLocaleString(undefined, {maximumFractionDigits:0})}` : '—';
      const tbody = document.getElementById('ic-global-tbody');
      if (!tbody) return;
      tbody.innerHTML = d.results.map((r, idx) => {
        const hasProof = r.url || r.source_snippet;
        const proofId  = `ic-proof-${idx}`;
        const sourceLink = r.url
          ? `<a href="${_IC._esc(r.url)}" target="_blank" rel="noopener" class="ic-src-link" title="${_IC._esc(r.source_title||r.url)}">View Source ↗</a>`
          : '';
        const snippet = r.source_snippet
          ? `<div class="ic-src-snippet">${_IC._esc(r.source_snippet)}</div>`
          : '';
        const proofRow = hasProof
          ? `<tr id="${proofId}" class="ic-proof-row" style="display:none"><td colspan="8"><div class="ic-proof-panel">${sourceLink}${snippet}</div></td></tr>`
          : '';
        return `<tr class="ic-data-row${hasProof ? ' ic-data-row--expandable' : ''}" ${hasProof ? `onclick="document.getElementById('${proofId}').style.display=document.getElementById('${proofId}').style.display==='none'?'table-row':'none'"` : ''}>
          <td>${_IC._esc(r.entity || '—')}</td>
          <td><span class="ic-badge ic-badge--medium">${_IC._esc(r.regulator || '—')}</span></td>
          <td style="color:var(--text-3)">${_IC._esc(r.region || '—')}</td>
          <td>${_IC._esc(r.action_type || '—')}</td>
          <td style="color:#E0FF00;font-family:'IBM Plex Mono',monospace">${_IC._esc(fmt(r.amount, r.currency))}</td>
          <td style="color:var(--text-3)">${_IC._esc(r.issued_date || '—')}</td>
          <td style="color:var(--text-3);max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${_IC._esc((r.summary||'').slice(0,100))}</td>
          <td class="ic-proof-toggle">${hasProof ? '<span title="Click row to view source evidence">📄</span>' : ''}</td>
        </tr>${proofRow}`;
      }).join('') || '<tr><td colspan="8" style="text-align:center;color:var(--text-3);padding:20px">No actions found</td></tr>';
    } catch (e) { console.warn('[IC] Global regulators search error', e); }
  },

  async ingest(source) {
    const statusEl = document.getElementById('ic-ingest-status');
    const btn = document.getElementById('ic-btn-ingest');
    if (statusEl) statusEl.textContent = 'Ingesting…';
    if (btn) btn.disabled = true;
    try {
      const res = await fetch('/api/intel-corpus/ingest', {
        method: 'POST', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ source, limit: 2000 }),
      });
      if (!res.ok) throw new Error(res.status);
      const { job_id } = await res.json();
      let elapsed = 0;
      while (true) {
        await new Promise(r => setTimeout(r, 4000));
        elapsed += 4;
        if (statusEl) statusEl.textContent = `Ingesting… ${elapsed}s elapsed`;
        const poll = await fetch(`/api/ingest-job/${job_id}`, { credentials: 'same-origin' });
        if (!poll.ok) throw new Error(poll.status);
        const job = await poll.json();
        if (job.status === 'done') {
          if (statusEl) statusEl.textContent = `Done — ${job.total} records`;
          this.loadStats();
          break;
        } else if (job.status === 'error') {
          if (statusEl) statusEl.textContent = `Error: ${job.error}`;
          break;
        }
      }
    } catch (e) {
      if (statusEl) statusEl.textContent = `Failed: ${e.message}`;
    } finally {
      if (btn) btn.disabled = false;
    }
  },

  _esc(s) {
    return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  },

  init() {
    this.loadStats();
    this.initTabs();

    // Wire search buttons
    document.getElementById('ic-screen-btn')?.addEventListener('click', () => this.searchSanctions());
    document.getElementById('ic-kev-btn')?.addEventListener('click',    () => this.searchKEV());
    document.getElementById('ic-ico-btn')?.addEventListener('click',    () => this.searchICO());
    document.getElementById('ic-pol-btn')?.addEventListener('click',    () => this.searchPolicy());
    document.getElementById('ic-aml-btn')?.addEventListener('click',    () => this.searchAML());
    document.getElementById('ic-reg-btn')?.addEventListener('click',    () => this.searchFCARegister());
    document.getElementById('ic-global-btn')?.addEventListener('click', () => this.searchRegulators());

    // Enter key on inputs
    document.querySelectorAll('#ic-section input').forEach(inp => {
      inp.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); ({screen:()=>this.searchSanctions(),cyber:()=>this.searchKEV(),ico:()=>this.searchICO(),regulatory:()=>this.searchPolicy(),country:()=>this.searchAML(),firms:()=>this.searchFCARegister(),global:()=>this.searchRegulators()})[this._activeTab]?.(); } });
    });

    // Ingest button (admin only)
    const adminBar = document.getElementById('ic-admin-bar');
    if (adminBar && window._USER_ROLE === 'admin') adminBar.style.display = 'flex';
    document.getElementById('ic-btn-ingest')?.addEventListener('click', () => {
      const src = document.getElementById('ic-ingest-source')?.value || 'all';
      this.ingest(src);
    });

    // Load default view: AML table (useful immediately)
    this.searchAML();
  },
};

// ── Admin Error Box ──────────────────────────────────────────────────────────
const _AEB = {
  _unlocked: false,

  _esc(s) { return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); },

  async show() {
    const box = document.getElementById('admin-error-box');
    if (!box) return;
    box.style.display = 'block';
    this._wireButtons();
    // If already logged in as admin, probe the admin endpoint — auto-unlock on 200
    if (window._USER_ROLE === 'admin') { this._unlock(true); return; }
    try {
      const r = await fetch('/api/admin/errors?limit=1', { credentials: 'same-origin' });
      if (r.ok) { this._unlock(true); return; }
    } catch (_) { /* not logged in */ }
    // Show lock screen
    const locked = document.getElementById('aeb-locked');
    if (locked) locked.style.display = 'flex';
  },

  _wireButtons() {
    document.getElementById('aeb-unlock-btn')?.addEventListener('click', () => this._attemptUnlock());
    document.getElementById('aeb-username')?.addEventListener('keydown', e => { if (e.key === 'Enter') this._attemptUnlock(); });
    document.getElementById('aeb-password')?.addEventListener('keydown', e => { if (e.key === 'Enter') this._attemptUnlock(); });
    document.getElementById('aeb-refresh-btn')?.addEventListener('click', () => this._load());
    document.getElementById('aeb-filter-cat')?.addEventListener('change',  () => this._render(this._lastData));
    document.getElementById('aeb-filter-sev')?.addEventListener('change',  () => this._render(this._lastData));
    document.getElementById('aeb-show-resolved')?.addEventListener('change', () => this._load());
  },

  async _attemptUnlock() {
    const username = (document.getElementById('aeb-username')?.value || '').trim();
    const pw       = document.getElementById('aeb-password')?.value || '';
    const err      = document.getElementById('aeb-unlock-err');
    if (!username) { if (err) err.textContent = 'Enter username'; return; }
    if (!pw)       { if (err) err.textContent = 'Enter password'; return; }
    try {
      const r = await fetch('/api/auth/login', {
        method: 'POST', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password: pw }),
      });
      if (r.ok) {
        const d = await r.json();
        if (d.role === 'admin') {
          window._USER_ROLE = 'admin';
          this._unlock(true);
          return;
        }
        if (err) err.textContent = 'Not an admin account';
        return;
      }
      if (err) err.textContent = r.status === 429 ? 'Too many attempts — wait 15 min' : 'Incorrect username or password';
    } catch (e) {
      if (err) err.textContent = 'Login error — try again';
    }
  },

  _unlock(yes) {
    this._unlocked = yes;
    const locked  = document.getElementById('aeb-locked');
    const content = document.getElementById('aeb-content');
    if (locked)  locked.style.display  = yes ? 'none'  : 'flex';
    if (content) content.style.display = yes ? 'block' : 'none';
    if (yes) this._load();
  },

  _lastData: null,

  async _load() {
    if (!this._unlocked) return;
    const showResolved = document.getElementById('aeb-show-resolved')?.checked || false;
    try {
      const [errRes, snapRes] = await Promise.all([
        fetch(`/api/admin/errors?include_resolved=${showResolved}`, { credentials: 'same-origin' }),
        fetch('/api/admin/ingest-snapshots?limit=12', { credentials: 'same-origin' }),
      ]);
      const errData  = errRes.ok  ? await errRes.json()  : { errors: [], summary: {} };
      const snapData = snapRes.ok ? await snapRes.json() : { snapshots: [] };
      this._lastData = errData;
      this._renderSnapshots(snapData.snapshots || []);
      this._render(errData);
    } catch (e) {
      console.warn('[AEB] load error', e);
    }
  },

  _renderSnapshots(snaps) {
    const el = document.getElementById('aeb-snapshots');
    if (!el) return;
    if (!snaps.length) { el.innerHTML = '<div class="aeb-empty">No ingest history yet — run Ingest Now from either corpus section.</div>'; return; }
    el.innerHTML = snaps.slice(0, 12).map(s => {
      const proof = s.source_proof || {};
      const proofLink = s.source_url && s.source_url.startsWith('http')
        ? `<a href="${this._esc(s.source_url)}" target="_blank" rel="noopener" class="aeb-snap-src-link">View Source ↗</a>`
        : '';
      const proofTitle   = proof.title   ? `<div class="aeb-snap-proof-title">${this._esc(proof.title)}</div>` : '';
      const proofSnippet = proof.snippet ? `<div class="aeb-snap-proof-snippet">"${this._esc(proof.snippet)}"</div>` : '';
      const proofBlock   = (proofLink || proofTitle || proofSnippet)
        ? `<div class="aeb-snap-proof">${proofLink}${proofTitle}${proofSnippet}</div>` : '';
      return `
      <div class="aeb-snap-card ${s.status !== 'success' ? 'aeb-snap-err' : ''}">
        <div class="aeb-snap-src">${this._esc(s.source)}</div>
        <div class="aeb-snap-cnt">${Number(s.records||0).toLocaleString()} records</div>
        ${proofBlock}
        ${s.error ? `<div style="font-size:0.65rem;color:#FF8080;margin-top:3px">${this._esc(s.error.slice(0,120))}</div>` : ''}
        <div class="aeb-snap-ts">${this._esc(s.ts||'')}</div>
      </div>`;
    }).join('');
  },

  _render(data) {
    if (!data) return;
    const errors = data.errors || [];
    const catFilter = document.getElementById('aeb-filter-cat')?.value || '';
    const sevFilter = document.getElementById('aeb-filter-sev')?.value || '';

    const filtered = errors.filter(e => {
      if (catFilter && e.category !== catFilter) return false;
      if (sevFilter && e.severity !== sevFilter) return false;
      return true;
    });

    const errCount  = filtered.filter(e => e.severity === 'ERROR' && !e.resolved).length;
    const warnCount = filtered.filter(e => e.severity === 'WARNING' && !e.resolved).length;
    const countErr  = document.getElementById('aeb-count-error');
    const countWarn = document.getElementById('aeb-count-warn');
    if (countErr)  countErr.textContent  = `${errCount} Errors`;
    if (countWarn) countWarn.textContent = `${warnCount} Warnings`;

    const el = document.getElementById('aeb-errors');
    if (!el) return;
    if (!filtered.length) { el.innerHTML = '<div class="aeb-empty">No errors matching current filters.</div>'; return; }

    el.innerHTML = filtered.map(e => `
      <div class="aeb-error-row aeb-error-row--${e.severity?.toLowerCase()||'error'} ${e.resolved ? 'aeb-error-row--resolved' : ''}">
        <span class="aeb-err-sev aeb-err-sev--${e.severity||'ERROR'}">${this._esc(e.severity||'ERR')}</span>
        <div class="aeb-err-body">
          <div class="aeb-err-cat">${this._esc(e.category||'')} · ${this._esc(e.service||'')}${e.auto ? ' · auto' : ''}</div>
          <div class="aeb-err-msg">${this._esc(e.message||'')}</div>
        </div>
        <span class="aeb-err-ts">${this._esc((e.ts||'').slice(0,19))}</span>
        ${!e.resolved && e.type !== 'log_scan' ? `<button class="aeb-resolve-btn" data-ts="${this._esc(e.ts||'')}">Resolve</button>` : ''}
      </div>`).join('');

    el.querySelectorAll('.aeb-resolve-btn').forEach(btn => {
      btn.addEventListener('click', async () => {
        const ts = btn.dataset.ts;
        await fetch('/api/admin/errors/resolve', {
          method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ts }),
        });
        this._load();
      });
    });
  },
};

// -- Init --------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  initFromURL();
  initParticles();
  initHeroCanvas();
  initHeroVideo();
  initClock();
  renderCards();
  renderRegionSelector();
  initFilter();
  updateFilterBadges();
  loadAIStatus();
  loadRecentReports();
  _AC.init();
  _IC.init();
  loadFCAUpdates();
  loadRegionalFeed('north-america',  'reg-feed-north-america');
  loadRegionalFeed('latin-america',  'reg-feed-latin-america');
  loadRegionalFeed('asia-pacific',   'reg-feed-asia-pacific');
  loadRegionalFeed('africa',         'reg-feed-africa');
  loadRegionalFeed('europe',         'reg-feed-europe');
  loadRegionalFeed('middle-east',    'reg-feed-middle-east');
  loadRegionalFeed('south-asia',     'reg-feed-south-asia');
  loadRegionalFeed('southeast-asia', 'reg-feed-southeast-asia');
  loadRegionalFeed('eastern-europe', 'reg-feed-eastern-europe');
  loadRegionalFeed('nordic-baltic',  'reg-feed-nordic-baltic');
  loadRegionalFeed('caribbean',      'reg-feed-caribbean');
  loadRegionalFeed('oceania',        'reg-feed-oceania');
  loadRegionalFeed('central-america','reg-feed-central-america');
  loadRegionalFeed('north-africa',   'reg-feed-north-africa');
  loadRegionalFeed('west-africa',    'reg-feed-west-africa');
  loadRegionalFeed('east-africa',    'reg-feed-east-africa');
  loadRegionalFeed('southern-africa','reg-feed-southern-africa');
  loadRegionalFeed('central-africa', 'reg-feed-central-africa');
  loadRegionalFeed('central-asia',   'reg-feed-central-asia');
  loadRegionalFeed('caucasus',       'reg-feed-caucasus');
  loadRegionalFeed('indian-ocean',   'reg-feed-indian-ocean');
  loadRegionalFeed('pacific-islands','reg-feed-pacific-islands');
  loadEnforcement();
  loadDailyBriefing();
  _AEB.show();

  const briefingBtn = document.getElementById('briefing-run-btn');
  if (briefingBtn) briefingBtn.addEventListener('click', runDailyUpdate);

  // Region tab bar — delegate clicks to setActiveRegionTab
  const tabBar = document.getElementById('region-tabs-bar');
  if (tabBar) {
    tabBar.addEventListener('click', e => {
      const btn = e.target.closest('.region-tab');
      if (btn) setActiveRegionTab(btn.dataset.region);
    });
  }

  document.getElementById('modal-backdrop')?.addEventListener('click', e => {
    if (e.target === e.currentTarget) closeModal();
  });
  document.getElementById('btn-close-modal')?.addEventListener('click', closeModal);
  document.getElementById('btn-generate')?.addEventListener('click', generate);

  // Download .docx — Blob approach so Chrome/Edge always save to Downloads folder
  document.getElementById('download-link')?.addEventListener('click', e => {
    e.preventDefault();
    triggerDocxDownload(_lastGeneratedFile || e.currentTarget.dataset.dl);
  });

  // Quick search trigger button
  document.getElementById('qs-trigger')?.addEventListener('click', openQuickSearch);

  // Quick search input events
  const qsInput = document.getElementById('qs-input');
  if (qsInput) {
    qsInput.addEventListener('input', () => renderQsResults(qsInput.value));
    qsInput.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); _qsMove(1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); _qsMove(-1); }
      else if (e.key === 'Enter') {
        e.preventDefault();
        const focused = document.querySelector('.qs-item.qs-focus') || document.querySelector('.qs-item');
        if (focused) { _qsSelect(focused.dataset.id); }
      } else if (e.key === 'Escape') { closeQuickSearch(); }
    });
  }

  // Click outside panel to close quick search
  document.getElementById('qs-overlay')?.addEventListener('mousedown', e => {
    if (e.target === e.currentTarget) closeQuickSearch();
  });

  // Global keyboard shortcuts
  document.addEventListener('keydown', e => {
    // Ctrl+K or Cmd+K → quick search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
      e.preventDefault();
      if (_qsOpen) closeQuickSearch(); else openQuickSearch();
      return;
    }
    if (e.key === 'Escape') {
      if (_qsOpen) { closeQuickSearch(); return; }
      closeModal();
    }
    if (e.key === 'Enter' && document.getElementById('modal-backdrop')?.classList.contains('open')) {
      const focused = document.activeElement;
      if (focused && focused.tagName === 'TEXTAREA') return;
      const btn = document.getElementById('btn-generate');
      if (btn && !btn.disabled) { e.preventDefault(); generate(); }
    }
  });

  setInterval(loadAIStatus, 30000);
  setInterval(loadFCAUpdates, 300000);

  const tickerDate = document.getElementById('ticker-date');
  if (tickerDate) tickerDate.textContent = new Date().toLocaleDateString('en-GB',{day:'2-digit',month:'short',year:'numeric'});

  const _io = new IntersectionObserver(entries => entries.forEach(e => { if(e.isIntersecting) e.target.classList.add('visible'); }), {threshold:0.08});
  document.querySelectorAll('.fade-in').forEach(el => _io.observe(el));

  _twemoji(document.body);

  // Sign-out button — CSP blocks inline onclick
  const signOutBtn = document.querySelector('button[title="Sign out"]');
  if (signOutBtn) {
    signOutBtn.addEventListener('click', () => {
      fetch('/api/auth/logout', { method: 'POST', credentials: 'same-origin' })
        .then(() => { location.href = '/login'; });
    });
  }

  // Event delegation for region overview cards (onclick removed from template)
  const regionsPanel = document.getElementById('regions-panel');
  if (regionsPanel) {
    regionsPanel.addEventListener('click', e => {
      const drillBtn = e.target.closest('[data-action="drill"]');
      if (drillBtn) {
        const card = drillBtn.closest('.region-card[data-region]');
        if (card) { e.stopPropagation(); openCountryPanel(card.dataset.region); }
        return;
      }
      const card = e.target.closest('.region-card[data-region]');
      if (card) scrollToRegion(card.dataset.region);
    });
  }

  // PDF export — calls server-side DOCX→PDF converter, saves to Downloads folder
  const pdfBtn = document.getElementById('download-pdf-btn');
  if (pdfBtn) {
    pdfBtn.addEventListener('click', async () => {
      const filename = pdfBtn.dataset.dl || _lastGeneratedFile;
      if (!filename) { showToast('Generate a report first', 'error'); return; }
      pdfBtn.disabled = true;
      pdfBtn.textContent = 'Converting…';
      try {
        const res = await fetch(`/api/download-pdf/${encodeURIComponent(filename)}`, { credentials: 'same-origin' });
        if (!res.ok) throw new Error(`Server error ${res.status}`);
        const blob = await res.blob();
        const url  = URL.createObjectURL(blob);
        const a    = document.createElement('a');
        a.style.display = 'none';
        a.href     = url;
        a.download = filename.replace('.docx', '.pdf');
        document.body.appendChild(a);
        a.click();
        setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 3000);
        showToast('PDF saved to your Downloads folder', 'success');
      } catch (err) {
        showToast('PDF export failed — try downloading the Word file instead', 'error');
      } finally {
        pdfBtn.disabled = false;
        pdfBtn.innerHTML = `<svg width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg> Export PDF`;
      }
    });
  }

  // Live ticker feed — fetches real-time intelligence from Perplexity and scrolls across the bar
  loadLiveTicker();
});

async function loadLiveTicker() {
  const scroll = document.getElementById('ticker-scroll');
  if (!scroll) return;

  // Report types to pull for the ticker — covers DWP/NCSC/cyber/threat/regulatory
  const FEED_TYPES = [
    'cyber_threat_assessment',
    'threat_intelligence',
    'gc_risk_intelligence',
    'fca_incident_response',
    'cass_health_check',
    'idr_regulatory_risk',
  ];

  const SEV_CLASS = { RED: 't-red', AMBER: 't-amber', GREEN: 't-green' };
  const SEV_ORDER = { RED: 0, AMBER: 1, GREEN: 2 };

  // Show "updating…" label while fetching
  const label = document.querySelector('.ticker-label');
  if (label) label.innerHTML = '<span class="ticker-live-dot"></span>UPDATING…';

  const results = await Promise.allSettled(
    FEED_TYPES.map(type =>
      fetch(`/api/report-live-news/${type}`, { credentials: 'same-origin' })
        .then(r => r.ok ? r.json() : null)
        .catch(() => null)
    )
  );

  const allItems = [];
  results.forEach(r => {
    if (r.status === 'fulfilled' && r.value?.items) {
      allItems.push(...r.value.items);
    }
  });

  if (!allItems.length) {
    // Cache is cold — trigger background refresh, retry once after 20s
    if (label) label.innerHTML = '<span class="ticker-live-dot"></span>WARMING…';
    fetch('/api/feeds/refresh-now', { method: 'POST', credentials: 'same-origin' }).catch(() => {});
    setTimeout(() => loadLiveTicker(), 20000);
    return;
  }

  // Deduplicate by headline prefix, sort RED → AMBER → GREEN
  const seen = new Set();
  const unique = allItems.filter(item => {
    const key = (item.headline || '').slice(0, 60).toLowerCase();
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
  unique.sort((a, b) => (SEV_ORDER[a.severity] ?? 2) - (SEV_ORDER[b.severity] ?? 2));

  // Build ticker HTML
  const html = unique.map(item => {
    const cls = SEV_CLASS[item.severity] || '';
    const src = item.regulator || item.country || 'UK';
    const headline = (item.headline || '').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    return `<span class="ticker-item ${cls}">${src} · ${headline}</span>`;
  }).join('');

  // Swap content and restart the CSS animation
  scroll.innerHTML = html;
  scroll.style.animation = 'none';
  scroll.offsetHeight; // force reflow
  scroll.style.animation = '';

  if (label) label.innerHTML = '<span class="ticker-live-dot"></span>LIVE INTEL';
}

// ── Country Drill-Down ────────────────────────────────────────────────────

function openCountryPanel(region) {
  let panel = document.getElementById('country-panel');
  if (!panel) {
    panel = document.createElement('div');
    panel.id = 'country-panel';
    panel.className = 'country-panel';
    panel.innerHTML =
      '<div class="country-panel-header">' +
        '<div class="country-panel-title" id="cp-title">Countries</div>' +
        '<button class="country-panel-close" onclick="closeCountryPanel()">×</button>' +
      '</div>' +
      '<div class="country-panel-body" id="cp-body"></div>';
    document.body.appendChild(panel);
  }

  // Set title (use emoji icon if short, else skip)
  const meta = REGIONS_META[region] || {};
  const icon = typeof meta.icon === 'string' && meta.icon.length <= 4 ? meta.icon : '🌐';
  const titleEl = document.getElementById('cp-title');
  if (titleEl) titleEl.innerHTML = '<span>' + icon + '</span> ' + region;

  const bodyEl = document.getElementById('cp-body');
  if (bodyEl) bodyEl.innerHTML =
    '<div class="country-panel-loading"><div class="cp-spinner"></div>Loading country intelligence…</div>';

  panel.classList.add('open');

  // Remove old body click listener
  if (window._cpBodyListener && bodyEl) {
    bodyEl.removeEventListener('click', window._cpBodyListener);
    window._cpBodyListener = null;
  }

  fetch('/api/country-intel/' + encodeURIComponent(region), { credentials: 'same-origin' })
    .then(function(r) { return r.ok ? r.json() : null; })
    .then(function(data) {
      const body = document.getElementById('cp-body');
      if (!body) return;
      if (!data || !data.countries || !data.countries.length) {
        body.innerHTML = '<div class="country-panel-loading">No country data available yet. Trigger a region scan first.</div>';
        return;
      }
      body.innerHTML = _renderCountryGrid(data.countries);
      // Attach delegated click for country cards
      window._cpBodyListener = function(e) {
        const card = e.target.closest('.country-card[data-code]');
        if (card) openCountryDetail(region, card.dataset.code, card.dataset.name || card.dataset.code);
      };
      body.addEventListener('click', window._cpBodyListener);
    })
    .catch(function() {
      const body = document.getElementById('cp-body');
      if (body) body.innerHTML = '<div class="country-panel-loading">Could not load country data. Check API key configuration.</div>';
    });
}

function closeCountryPanel() {
  const panel = document.getElementById('country-panel');
  if (panel) panel.classList.remove('open');
  closeCountryDetail();
}

function _renderCountryGrid(countries) {
  const cards = countries.map(function(c) {
    const rag = (c.overall_rag || 'PENDING').toUpperCase();
    const badgeCls = 'rag-badge rag-badge--' + (rag === 'PENDING' ? 'pending' : rag.toLowerCase());
    const flag = c.flag || '🏳';
    const name = (c.name || c.code).replace(/</g, '&lt;').replace(/>/g, '&gt;');
    const nameAttr = (c.name || c.code).replace(/"/g, '&quot;');
    return '<div class="country-card" data-code="' + c.code + '" data-name="' + nameAttr + '">' +
      '<div class="country-card-top">' +
        '<span class="country-flag">' + flag + '</span>' +
        '<span class="' + badgeCls + '">' + (rag === 'PENDING' ? '—' : rag) + '</span>' +
      '</div>' +
      '<div class="country-name">' + name + '</div>' +
    '</div>';
  }).join('');
  return '<div class="country-grid">' + cards + '</div>';
}

function openCountryDetail(region, countryCode, countryName) {
  let panel = document.getElementById('country-detail-panel');
  if (!panel) {
    panel = document.createElement('div');
    panel.id = 'country-detail-panel';
    panel.className = 'country-detail-panel';
    document.body.appendChild(panel);
  }

  const safeName = (countryName || countryCode).replace(/</g, '&lt;').replace(/>/g, '&gt;');
  panel.innerHTML =
    '<div class="cdp-header">' +
      '<span class="cdp-flag" id="cdp-flag">🏳</span>' +
      '<div class="cdp-title" id="cdp-cname">' + safeName + '</div>' +
      '<div class="cdp-overall" id="cdp-overall"></div>' +
      '<button class="country-panel-close" onclick="closeCountryDetail()">×</button>' +
    '</div>' +
    '<div class="cdp-body" id="cdp-body">' +
      '<div class="cdp-loading"><div class="cp-spinner"></div>Analysing intelligence…</div>' +
    '</div>';
  panel.classList.add('open');

  fetch('/api/country-intel/' + encodeURIComponent(region) + '/' + encodeURIComponent(countryCode),
        { credentials: 'same-origin' })
    .then(function(r) { return r.ok ? r.json() : null; })
    .then(function(data) {
      if (!data) return;
      const flagEl = document.getElementById('cdp-flag');
      if (flagEl && data.flag) flagEl.textContent = data.flag;
      const nameEl = document.getElementById('cdp-cname');
      if (nameEl && data.name) nameEl.textContent = data.name;
      const overallEl = document.getElementById('cdp-overall');
      if (overallEl && data.overall_rag) {
        const rag = data.overall_rag.toUpperCase();
        const cls = 'rag-badge rag-badge--' + rag.toLowerCase();
        overallEl.innerHTML =
          '<div class="cdp-label">OVERALL</div>' +
          '<span class="' + cls + '">' + rag + '</span>';
      }
      const body = document.getElementById('cdp-body');
      if (!body) return;
      const cats = data.categories || {};
      const keys = Object.keys(cats);
      if (!keys.length) {
        body.innerHTML = '<div class="cdp-loading">No category data yet. Trigger a fresh country scan to populate.</div>';
        return;
      }
      const rows = keys.map(function(cat) {
        const info = cats[cat] || {};
        const catRag = (info.rag || 'PENDING').toUpperCase();
        const catCls = 'rag-badge rag-badge--' + (catRag === 'PENDING' ? 'pending' : catRag.toLowerCase());
        const summary = (info.summary || 'No data available').replace(/</g, '&lt;').replace(/>/g, '&gt;');
        return '<div class="category-row">' +
          '<div class="category-label">' + cat + '</div>' +
          '<div><span class="' + catCls + '">' + catRag + '</span></div>' +
          '<div class="category-summary">' + summary + '</div>' +
        '</div>';
      }).join('');
      body.innerHTML = rows;
    })
    .catch(function() {
      const body = document.getElementById('cdp-body');
      if (body) body.innerHTML = '<div class="cdp-loading">Failed to load country intelligence.</div>';
    });
}

function closeCountryDetail() {
  const panel = document.getElementById('country-detail-panel');
  if (panel) panel.classList.remove('open');
}
