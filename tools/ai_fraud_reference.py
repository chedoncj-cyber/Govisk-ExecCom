"""
ai_fraud_reference.py — Curated knowledge base of AI-enabled banking fraud
typologies for the GovRisk ExecCom Cyber Intelligence Report.

Each entry describes HOW a method is used to defraud banks, AI's specific role,
a real-world anchor, the attack stage, defensive controls, and the UK regulatory
hooks (FCA / NCSC / CBEST / PS21-3 / APP reimbursement rules). Framed for
awareness and defence — not operational instruction.

Served via /api/ai-fraud-methods and rendered at the end of the cyber report.
"""

# severity: RED = active high-impact money/data loss | AMBER = enabling/scaling |
#           GREEN = emerging / lower immediate impact
AI_FRAUD_METHODS = [
    # ── 1. Identity & social engineering ─────────────────────────────────────
    {
        "id": "deepfake-voice-vishing",
        "method": "Deepfake Voice / AI Vishing",
        "category": "Identity & Social Engineering",
        "severity": "RED",
        "how_it_works": "Fraudsters clone the voice of a CEO, CFO, relationship "
            "manager or the customer themselves from short audio samples, then "
            "call staff or victims to authorise urgent wire transfers or push "
            "payments.",
        "ai_role": "Real-time voice cloning turns a 10-second clip into a live, "
            "interactive impersonation that defeats 'I recognise their voice' trust.",
        "real_case": "A finance worker in Hong Kong paid out ~US$25m after a "
            "deepfake video call impersonating the company CFO and colleagues (2024).",
        "attack_stage": "Initial Access / Authorisation Abuse",
        "controls": ["Call-back on a pre-verified number", "Dual authorisation for payments",
                     "Out-of-band confirmation", "Code-word / challenge phrases"],
        "regulations": ["FCA PS21/3 Operational Resilience", "NCSC guidance", "APP reimbursement rules"],
        "tags": ["deepfake", "vishing", "CEO fraud", "voice clone"],
    },
    {
        "id": "deepfake-video-kyc",
        "method": "Deepfake Video — KYC / Liveness Bypass",
        "category": "Identity & Social Engineering",
        "severity": "RED",
        "how_it_works": "Synthetic faces and real-time face-swap video defeat "
            "video onboarding and 'liveness' checks to open mule accounts or take "
            "over existing ones.",
        "ai_role": "Generative face models + video injection present a convincing "
            "'live' person to the camera or inject frames directly into the video stream.",
        "real_case": "Multiple banks have reported deepfake-driven attempts against "
            "remote video-KYC; vendors report sharp rises in injection attacks (2025-26).",
        "attack_stage": "Account Opening / Identity Proofing",
        "controls": ["Presentation-attack detection (PAD)", "Injection-attack detection",
                     "Device attestation", "Randomised challenge-response liveness"],
        "regulations": ["JMLSG / KYC", "FCA SYSC", "NCSC"],
        "tags": ["deepfake", "KYC", "liveness", "onboarding"],
    },
    {
        "id": "ai-spearphishing-bec",
        "method": "AI-Generated Spear-Phishing & BEC",
        "category": "Identity & Social Engineering",
        "severity": "RED",
        "how_it_works": "Highly personalised, grammatically perfect phishing and "
            "Business Email Compromise messages trick staff into changing payment "
            "details or releasing funds.",
        "ai_role": "LLMs remove the spelling/grammar tells, auto-personalise from "
            "scraped data, and generate at scale in any language.",
        "real_case": "BEC remains one of the costliest fraud categories; generative "
            "AI has measurably increased phishing volume and click-through.",
        "attack_stage": "Initial Access / Social Engineering",
        "controls": ["DMARC/DKIM/SPF anti-spoofing", "Payment-change verification procedure",
                     "Phishing-resistant MFA", "Staff awareness"],
        "regulations": ["FCA Consumer Duty", "NCSC Mail Check", "PS21/3"],
        "tags": ["phishing", "BEC", "social engineering"],
    },
    {
        "id": "synthetic-identity",
        "method": "Synthetic Identity Fraud",
        "category": "Identity & Social Engineering",
        "severity": "AMBER",
        "how_it_works": "AI fabricates internally-consistent fake personas "
            "(name, history, documents, 'selfies') to open accounts, obtain credit "
            "and build mule networks.",
        "ai_role": "Generative models produce coherent identities + supporting "
            "documents and images that pass basic checks.",
        "real_case": "Synthetic identity fraud is among the fastest-growing fraud "
            "types for lenders and new-account pipelines.",
        "attack_stage": "Account Opening / Credit Abuse",
        "controls": ["Cross-bureau identity graphing", "Velocity & device checks",
                     "Document provenance validation"],
        "regulations": ["JMLSG", "FCA SYSC", "MLR 2017"],
        "tags": ["synthetic identity", "mule", "credit fraud"],
    },

    # ── 2. Authentication & biometric bypass ─────────────────────────────────
    {
        "id": "biometric-spoofing",
        "method": "Biometric / Liveness Spoofing",
        "category": "Authentication Bypass",
        "severity": "RED",
        "how_it_works": "Deepfake faces and cloned voices defeat face-ID and "
            "voice-ID authentication on apps and call centres.",
        "ai_role": "Generative media + presentation/injection attacks beat single-"
            "modal biometrics.",
        "real_case": "Voice-ID in banking call centres has been shown bypassable "
            "with synthetic speech in security research.",
        "attack_stage": "Authentication / Account Takeover",
        "controls": ["Multi-modal liveness", "Phishing-resistant FIDO2/passkeys",
                     "Transaction signing", "Behavioural biometrics"],
        "regulations": ["PSD2 SCA equivalents", "FCA SYSC", "NCSC"],
        "tags": ["biometrics", "liveness", "voice ID", "face ID"],
    },
    {
        "id": "ai-document-forgery",
        "method": "AI Document Forgery",
        "category": "Authentication Bypass",
        "severity": "AMBER",
        "how_it_works": "Generated passports, driving licences and bank statements "
            "pass document-upload checks during onboarding or dispute handling.",
        "ai_role": "Image generation + templating produces realistic IDs and "
            "financial documents on demand.",
        "real_case": "Dark-web services now advertise AI-generated ID documents "
            "specifically to defeat verification.",
        "attack_stage": "Identity Proofing",
        "controls": ["Chip/MRZ validation", "Document-provenance & tamper checks",
                     "Source-of-funds corroboration"],
        "regulations": ["JMLSG", "MLR 2017", "FCA SYSC"],
        "tags": ["forgery", "documents", "KYC"],
    },
    {
        "id": "otp-mfa-social-engineering",
        "method": "AI-Scripted OTP / MFA Social Engineering",
        "category": "Authentication Bypass",
        "severity": "RED",
        "how_it_works": "AI-assisted 'bank fraud team' scripts walk victims in "
            "real time into reading out OTPs or approving push notifications.",
        "ai_role": "LLM-driven call scripts adapt live to the victim, and voice "
            "clones add authority.",
        "real_case": "Real-time OTP social engineering underpins a large share of "
            "UK authorised push payment (APP) losses.",
        "attack_stage": "MFA Defeat / Account Takeover",
        "controls": ["Phishing-resistant passkeys (FIDO2)", "Transaction-signing",
                     "'We'll never ask for your code' friction", "Confirmation of Payee"],
        "regulations": ["APP reimbursement rules", "FCA Consumer Duty", "PSR"],
        "tags": ["OTP", "MFA", "APP fraud", "social engineering"],
    },

    # ── 3. Account takeover & credential attacks ─────────────────────────────
    {
        "id": "ai-credential-stuffing",
        "method": "AI-Accelerated Credential Stuffing",
        "category": "Account Takeover",
        "severity": "AMBER",
        "how_it_works": "Automated login attempts using breached credentials, "
            "tuned by AI to mimic human timing and defeat rate controls.",
        "ai_role": "ML optimises attempt patterns and solves friction (incl. some "
            "CAPTCHAs) to evade detection.",
        "real_case": "Credential stuffing remains a top cause of account takeover "
            "across financial services.",
        "attack_stage": "Credential Access / Account Takeover",
        "controls": ["Passkeys", "Impossible-travel & velocity detection",
                     "Bot management", "Breached-credential screening"],
        "regulations": ["FCA SYSC", "NCSC", "PS21/3"],
        "tags": ["credential stuffing", "ATO", "bots"],
    },
    {
        "id": "aitm-phishing",
        "method": "Adversary-in-the-Middle Phishing Kits",
        "category": "Account Takeover",
        "severity": "RED",
        "how_it_works": "Reverse-proxy phishing kits capture live sessions and "
            "session tokens, defeating many forms of MFA.",
        "ai_role": "AI builds convincing lookalike sites and auto-tailors lures; "
            "kits are sold as-a-service.",
        "real_case": "AiTM kits (e.g. the Evilproxy/W3LL class) have been widely "
            "used against financial and enterprise accounts.",
        "attack_stage": "Credential/Session Theft",
        "controls": ["Phishing-resistant FIDO2 passkeys", "Token binding",
                     "Conditional access", "Continuous authentication"],
        "regulations": ["NCSC", "FCA SYSC", "PS21/3"],
        "tags": ["AiTM", "session hijack", "phishing"],
    },

    # ── 4. Malware, ransomware & extortion ───────────────────────────────────
    {
        "id": "ai-polymorphic-malware",
        "method": "AI-Assisted / Polymorphic Malware",
        "category": "Malware & Ransomware",
        "severity": "RED",
        "how_it_works": "Malware that mutates its code and behaviour to evade "
            "signature-based defences, targeting banking endpoints and back-office.",
        "ai_role": "AI assists in generating variants, obfuscation, and tailoring "
            "payloads to the target environment.",
        "real_case": "Security vendors report AI-assisted malware development "
            "lowering the skill barrier for attackers (2025-26).",
        "attack_stage": "Execution / Persistence",
        "controls": ["Behavioural EDR/XDR", "Application allow-listing",
                     "Network segmentation", "Threat hunting"],
        "regulations": ["PS21/3", "CBEST", "NCSC"],
        "tags": ["malware", "polymorphic", "evasion"],
    },
    {
        "id": "ransomware-double-extortion",
        "method": "Ransomware + Double/Triple Extortion",
        "category": "Malware & Ransomware",
        "severity": "RED",
        "how_it_works": "Attackers encrypt systems AND exfiltrate data, then "
            "threaten to leak it to customers and regulators unless paid — the "
            "'information for ransom' model.",
        "ai_role": "AI speeds reconnaissance, phishing entry, data triage for the "
            "most damaging leaks, and ransom-note/negotiation automation.",
        "real_case": "Financial-sector ransomware with data theft and regulator-"
            "disclosure threats has risen sharply.",
        "attack_stage": "Impact / Extortion",
        "controls": ["Immutable, tested backups", "Segmentation & least privilege",
                     "Incident-response & comms playbooks", "DLP on egress"],
        "regulations": ["FCA 72-hour incident notification", "PS21/3", "CBEST", "NCSC"],
        "tags": ["ransomware", "extortion", "data theft"],
    },
    {
        "id": "ai-vuln-discovery",
        "method": "AI-Driven Vulnerability Discovery & Exploitation",
        "category": "Malware & Ransomware",
        "severity": "AMBER",
        "how_it_works": "AI accelerates finding and exploiting weaknesses in "
            "banking apps, APIs and third-party software.",
        "ai_role": "LLMs assist code analysis, fuzzing guidance and exploit "
            "drafting, shortening attacker timelines.",
        "real_case": "Research shows LLMs can materially speed up exploit "
            "development for known vulnerability classes.",
        "attack_stage": "Reconnaissance / Weaponisation",
        "controls": ["CBEST-style red-teaming", "SBOM & rapid patching",
                     "API security testing", "Secure SDLC"],
        "regulations": ["CBEST", "PS21/3", "NCSC"],
        "tags": ["vulnerability", "exploit", "API"],
    },

    # ── 5. Automation & scale ────────────────────────────────────────────────
    {
        "id": "agentic-fraud-bots",
        "method": "Agentic Fraud Bots",
        "category": "Automation & Scale",
        "severity": "AMBER",
        "how_it_works": "Autonomous AI agents automate application fraud, chargeback "
            "fraud and mule-network orchestration end to end.",
        "ai_role": "Agentic workflows plan, fill forms, solve friction and adapt — "
            "industrialising fraud with minimal human effort.",
        "real_case": "Fraud-as-a-service increasingly bundles AI automation for "
            "account opening and payout cash-out.",
        "attack_stage": "Fraud Automation",
        "controls": ["Bot detection & device fingerprinting", "Behavioural analytics",
                     "Step-up verification on anomalies"],
        "regulations": ["FCA SYSC", "PSR", "NCSC"],
        "tags": ["bots", "agentic", "automation", "mule"],
    },
    {
        "id": "app-fraud-deepfake",
        "method": "Authorised Push Payment (APP) Fraud at Scale",
        "category": "Automation & Scale",
        "severity": "RED",
        "how_it_works": "Romance, investment and impersonation scams persuade "
            "victims to send payments themselves — now supercharged by deepfakes "
            "and AI chat.",
        "ai_role": "AI chatbots run thousands of persuasive conversations at once; "
            "deepfakes add fake 'proof' (video calls, celebrity endorsements).",
        "real_case": "APP fraud is the dominant UK scam-loss category, driving the "
            "mandatory reimbursement regime.",
        "attack_stage": "Victim-Authorised Payment",
        "controls": ["Confirmation of Payee", "Payment warnings & friction",
                     "APP reimbursement model", "Scam-pattern analytics"],
        "regulations": ["APP reimbursement rules", "FCA Consumer Duty", "PSR"],
        "tags": ["APP fraud", "scam", "deepfake", "investment fraud"],
    },

    # ── 6. Attacks on the bank's own AI ──────────────────────────────────────
    {
        "id": "adversarial-ml-evasion",
        "method": "Adversarial ML — Fraud-Model Evasion",
        "category": "Attacks on Bank AI",
        "severity": "AMBER",
        "how_it_works": "Transactions are crafted to slip past the bank's own ML "
            "fraud-detection and AML models.",
        "ai_role": "Attackers probe model behaviour and generate adversarial inputs "
            "that score as 'legitimate'.",
        "real_case": "Adversarial evasion of financial ML classifiers is well "
            "demonstrated in research.",
        "attack_stage": "Defence Evasion",
        "controls": ["Adversarial training & robustness testing", "Model monitoring/drift",
                     "Ensemble & rules fallback", "Human-in-the-loop review"],
        "regulations": ["PRA/BoE model risk (SS1/23)", "FCA SYSC", "NCSC"],
        "tags": ["adversarial ML", "model evasion", "AML"],
    },
    {
        "id": "data-poisoning",
        "method": "Training-Data Poisoning",
        "category": "Attacks on Bank AI",
        "severity": "GREEN",
        "how_it_works": "Corrupting the data a bank uses to train fraud/credit "
            "models so they learn exploitable blind spots.",
        "ai_role": "Attackers inject crafted samples into feedback loops or data "
            "supply chains.",
        "real_case": "Data-poisoning risk is a recognised emerging threat to "
            "production ML pipelines.",
        "attack_stage": "ML Supply-Chain Compromise",
        "controls": ["Data provenance & validation", "Anomaly detection in training data",
                     "Access control on pipelines"],
        "regulations": ["PRA SS1/23 model risk", "NCSC", "FCA SYSC"],
        "tags": ["data poisoning", "ML pipeline"],
    },
    {
        "id": "prompt-injection-bank-ai",
        "method": "Prompt Injection on Bank AI Assistants",
        "category": "Attacks on Bank AI",
        "severity": "RED",
        "how_it_works": "Malicious instructions hidden in user input or documents "
            "trick a bank's customer-facing or agentic LLM into leaking data or "
            "taking unauthorised actions.",
        "ai_role": "The attack vector IS the AI: injected text overrides the "
            "assistant's intended behaviour.",
        "real_case": "Prompt injection is the top-ranked LLM application risk "
            "(OWASP LLM Top 10) and directly affects banking chatbots/agents.",
        "attack_stage": "AI Abuse / Data Exfiltration",
        "controls": ["Input/output guardrails", "Least-privilege tool access",
                     "Content isolation", "LLM red-teaming"],
        "regulations": ["FCA SYSC", "PRA SS1/23", "NCSC AI guidance"],
        "tags": ["prompt injection", "LLM", "agentic AI", "chatbot"],
    },
    {
        "id": "model-inversion",
        "method": "Model Inversion / Membership Inference",
        "category": "Attacks on Bank AI",
        "severity": "GREEN",
        "how_it_works": "Querying a deployed model to reconstruct or infer the "
            "sensitive customer data it was trained on.",
        "ai_role": "Systematic probing extracts private attributes from model "
            "outputs.",
        "real_case": "Membership-inference and inversion attacks are established in "
            "privacy research against ML services.",
        "attack_stage": "Data Exfiltration via ML",
        "controls": ["Differential privacy", "Query rate limiting & monitoring",
                     "Output minimisation"],
        "regulations": ["UK GDPR", "ICO guidance", "PRA SS1/23"],
        "tags": ["model inversion", "privacy", "data leakage"],
    },

    # ── 7. Data theft for ransom / resale ────────────────────────────────────
    {
        "id": "ai-assisted-exfiltration",
        "method": "AI-Assisted Data Exfiltration & Extortion",
        "category": "Data Theft & Extortion",
        "severity": "RED",
        "how_it_works": "Stealing customer/financial data and demanding payment to "
            "avoid leak or regulatory disclosure — the core 'information for "
            "ransom' play.",
        "ai_role": "AI triages stolen data for the most damaging material and "
            "automates extortion communications.",
        "real_case": "Data-theft-plus-extortion (without encryption) is now a "
            "common financial-sector incident pattern.",
        "attack_stage": "Exfiltration / Extortion",
        "controls": ["DLP & egress monitoring", "Privileged-access management",
                     "Encryption at rest/in transit", "Honeytokens"],
        "regulations": ["FCA incident notification", "UK GDPR / ICO 72h breach", "PS21/3"],
        "tags": ["exfiltration", "extortion", "data breach"],
    },
    {
        "id": "insider-ai-assisted",
        "method": "AI-Augmented Insider Threat",
        "category": "Data Theft & Extortion",
        "severity": "AMBER",
        "how_it_works": "Insiders use AI tools to locate, summarise and exfiltrate "
            "valuable data faster, or are socially engineered/coerced into it.",
        "ai_role": "AI accelerates discovery and summarisation of sensitive data "
            "stores; deepfakes aid coercion.",
        "real_case": "Insider-driven data loss remains a leading cause of financial "
            "breaches.",
        "attack_stage": "Insider Exfiltration",
        "controls": ["UEBA / insider-risk analytics", "Least privilege & segregation of duties",
                     "DLP", "Joiners-movers-leavers controls"],
        "regulations": ["FCA SM&CR", "PS21/3", "UK GDPR"],
        "tags": ["insider", "data theft"],
    },
]

# Stable category order for grouped rendering.
AI_FRAUD_CATEGORIES = [
    "Identity & Social Engineering",
    "Authentication Bypass",
    "Account Takeover",
    "Malware & Ransomware",
    "Automation & Scale",
    "Attacks on Bank AI",
    "Data Theft & Extortion",
]

SOURCED_NOTE = (
    "Curated typologies aligned to FCA, PRA, NCSC, CBEST, PS21/3 and the UK APP "
    "reimbursement regime. For awareness and defensive control design; not "
    "operational instruction. Verify current rule references at source."
)


def get_ai_fraud_methods() -> dict:
    """Return the curated AI fraud knowledge base, grouped and counted."""
    by_cat = {c: [] for c in AI_FRAUD_CATEGORIES}
    for m in AI_FRAUD_METHODS:
        by_cat.setdefault(m["category"], []).append(m)
    return {
        "methods": AI_FRAUD_METHODS,
        "categories": AI_FRAUD_CATEGORIES,
        "grouped": by_cat,
        "total": len(AI_FRAUD_METHODS),
        "critical": sum(1 for m in AI_FRAUD_METHODS if m["severity"] == "RED"),
        "sourced_note": SOURCED_NOTE,
    }
