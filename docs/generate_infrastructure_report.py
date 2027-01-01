"""
GovRisk ExecCom — Infrastructure Report Generator
Run: python docs/generate_infrastructure_report.py
Output: docs/GovRisk_Infrastructure_Report.docx
"""

from datetime import date
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT_DIR  = Path(__file__).parent
OUT_FILE = OUT_DIR / "GovRisk_Infrastructure_Report.docx"
TODAY    = date.today().strftime("%d %B %Y")

# ── Colour palette ────────────────────────────────────────────────────────────
NAVY    = RGBColor(0x09, 0x0E, 0x1C)   # #090E1C — brand dark
BLUE    = RGBColor(0x3E, 0xBD, 0xFA)   # #3EBDFA — brand accent
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
GREY    = RGBColor(0x64, 0x74, 0x8B)   # slate-500
GREEN   = RGBColor(0x16, 0xA3, 0x4A)
AMBER   = RGBColor(0xD9, 0x77, 0x06)
RED_C   = RGBColor(0xDC, 0x26, 0x26)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _set_cell_bg(cell, hex_color: str):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  hex_color.lstrip("#"))
    tcPr.append(shd)


def _heading(doc, text, level=1, color=None):
    p = doc.add_heading(text, level=level)
    if color:
        for run in p.runs:
            run.font.color.rgb = color
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8)
    p.paragraph_format.space_after  = Pt(4)
    return p


def _body(doc, text, bold=False, italic=False, color=None):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size  = Pt(10)
    run.font.bold  = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    p.paragraph_format.space_after = Pt(4)
    return p


def _bullet(doc, text, level=0):
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.left_indent   = Inches(0.25 * (level + 1))
    p.paragraph_format.space_after   = Pt(2)
    for run in p.runs:
        run.font.size = Pt(10)
    return p


def _table_row(table, cells, bold_first=False, bg=None):
    row = table.add_row()
    for i, (cell, text) in enumerate(zip(row.cells, cells)):
        cell.text = str(text)
        run = cell.paragraphs[0].runs
        if run:
            run[0].font.size = Pt(9)
            run[0].font.bold = bold_first and i == 0
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        if bg:
            _set_cell_bg(cell, bg)
    return row


def _add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    hdr_row = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        cell.text = h
        _set_cell_bg(cell, "090E1C")
        for run in cell.paragraphs[0].runs:
            run.font.color.rgb = WHITE
            run.font.bold      = True
            run.font.size      = Pt(9)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for row_data in rows:
        _table_row(table, row_data)
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)
    return table


def _divider(doc):
    p  = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"),   "single")
    bottom.set(qn("w:sz"),    "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "3EBDFA")
    pBdr.append(bottom)
    pPr.append(pBdr)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(8)


# ── Document build ────────────────────────────────────────────────────────────

def build():
    doc = Document()

    # ── Page margins ─────────────────────────────────────────────────────────
    for section in doc.sections:
        section.top_margin    = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin   = Inches(1.1)
        section.right_margin  = Inches(1.1)

    # ── Cover ────────────────────────────────────────────────────────────────
    doc.add_paragraph()
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("GOVISK EXECCOM INTELLIGENCE")
    r.font.size  = Pt(22)
    r.font.bold  = True
    r.font.color.rgb = NAVY

    t2 = doc.add_paragraph()
    t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = t2.add_run("Infrastructure & Migration Report")
    r2.font.size  = Pt(16)
    r2.font.color.rgb = GREY

    t3 = doc.add_paragraph()
    t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = t3.add_run(f"Prepared: {TODAY}  ·  CONFIDENTIAL")
    r3.font.size    = Pt(10)
    r3.font.italic  = True
    r3.font.color.rgb = GREY

    doc.add_paragraph()
    _divider(doc)

    # ── 1. Executive Summary ─────────────────────────────────────────────────
    _heading(doc, "1. Executive Summary", 1, NAVY)
    _body(doc,
        "GovRisk ExecCom Intelligence is a FastAPI-based regulatory intelligence portal "
        "serving FCA CASS, SM&CR, and global regulatory analysis across 23 regions and "
        "109 live-scanned topics. The platform currently runs on Render (US-East) under "
        "the govisk-execcom-portal service.")
    _body(doc,
        "This report documents the current infrastructure, two migration options with "
        "full cost and security analysis, step-by-step migration procedures from "
        "https://govisk-execcom-portal.onrender.com, and all deployment configuration "
        "files required. The recommended path is Fly.io (London) for immediate UK data "
        "residency at equivalent cost, with Azure App Service UK South as the "
        "long-term enterprise option.")
    _divider(doc)

    # ── 2. Current State ─────────────────────────────────────────────────────
    _heading(doc, "2. Current Infrastructure — Render", 1, NAVY)

    _heading(doc, "2.1  Service Details", 2)
    _add_table(doc,
        ["Property", "Value"],
        [
            ["Provider",          "Render (render.com)"],
            ["Service name",      "govisk-execcom-portal"],
            ["Live URL",          "https://govisk-execcom-portal.onrender.com"],
            ["Plan",              "Starter ($7/month)"],
            ["Persistent disk",   "1 GB mounted at /data ($1/month)"],
            ["Total monthly cost","~$8/month USD"],
            ["Region",            "US-East-1 (Virginia, USA)"],
            ["Runtime",           "Python 3.11 / uvicorn / FastAPI"],
            ["Start command",     "uvicorn api.gateway:app --host 0.0.0.0 --port $PORT --workers 1"],
            ["Health check",      "/health"],
            ["Build command",     "pip install -r requirements.txt"],
            ["DATA_DIR",          "/data  (daily_intelligence.json, corpus DBs, Qdrant)"],
            ["Deployment",        "Auto-deploy on git push to main"],
        ],
        col_widths=[1.8, 4.5])

    _heading(doc, "2.2  Architecture", 2)
    _bullet(doc, "Single-process uvicorn server (1 worker) — FastAPI with async background tasks")
    _bullet(doc, "Persistent /data disk: daily_intelligence.json, intel_corpus.db, audit_corpus.db, qdrant/")
    _bullet(doc, "Background scheduler: daily regulatory scan (109 topics × AI providers), FATF refresh, corpus auto-refresh")
    _bullet(doc, "Multi-provider AI routing: Perplexity, Groq, LLM7, Mistral, Cerebras, OpenRouter, Cohere, Gemini")
    _bullet(doc, "Static portal files served by FastAPI (index.html, app.js, style.css) via /portal route")
    _bullet(doc, "Session auth: bcrypt-hashed passwords, server-side session tokens")

    _heading(doc, "2.3  Current Security Gaps", 2)
    _bullet(doc, "US-East hosting — data leaves UK/EU jurisdiction (GDPR adequacy concern)", level=0)
    _bullet(doc, "No SOC 2 Type II for Render Free tier — Starter tier has SOC 2 but limited audit evidence", level=0)
    _bullet(doc, "API keys stored as plain Render environment variables (not secret management vault)", level=0)
    _bullet(doc, "No IP allow-listing or WAF on Render Starter plan", level=0)
    _divider(doc)

    # ── 3. Option A — Fly.io ─────────────────────────────────────────────────
    _heading(doc, "3. Migration Option A — Fly.io London (Recommended)", 1, NAVY)

    _heading(doc, "3.1  Overview", 2)
    _body(doc,
        "Fly.io is a container-based PaaS that maps almost identically to Render's model "
        "but with London (lhr) region support, Wireguard private networking, and a "
        "dedicated secrets vault. Migration effort is low: add Dockerfile + fly.toml, "
        "run fly deploy.")

    _heading(doc, "3.2  Cost Breakdown", 2)
    _add_table(doc,
        ["Resource", "Spec", "Monthly Cost (USD)"],
        [
            ["VM",             "shared-cpu-1x, 512 MB RAM",     "~$5.70"],
            ["Persistent disk","1 GB Fly Volume (lhr)",         "~$0.15"],
            ["Bandwidth",      "160 GB outbound free, then $0.02/GB", "~$0.00 (low traffic)"],
            ["Total",          "",                              "~$5.85/month"],
        ],
        col_widths=[1.8, 3.2, 1.8])
    _body(doc, "Saving vs Render: ~$2.15/month. Upgrade to 1 GB RAM = ~$10.70/month if needed.", italic=True)

    _heading(doc, "3.3  Security Improvements Over Render", 2)
    _bullet(doc, "UK data residency (lhr = London) — data never leaves UK jurisdiction")
    _bullet(doc, "Fly Secrets — API keys stored in encrypted secret store, not env vars visible in logs")
    _bullet(doc, "Wireguard private networking — services communicate over encrypted mesh")
    _bullet(doc, "SOC 2 Type II certified")
    _bullet(doc, "Automatic TLS certificate management (Let's Encrypt)")
    _bullet(doc, "Non-root container execution (govisk user in Dockerfile)")
    _bullet(doc, "Rolling deploy strategy — zero downtime updates")

    _heading(doc, "3.4  Step-by-Step Migration from Render", 2)
    _body(doc, "Prerequisites: install Fly CLI  →  winget install flyctl  or  curl -L https://fly.io/install.sh | sh", italic=True)

    steps_fly = [
        ("Step 1", "Sign up / log in to Fly",
         "fly auth signup  (or fly auth login if you have an account)"),
        ("Step 2", "Create the Fly app",
         "fly launch --name govisk-execcom-portal --region lhr --no-deploy\n"
         "   This creates the app record in Fly's London region without deploying yet."),
        ("Step 3", "Create persistent volume",
         "fly volumes create govisk_data --region lhr --size 1\n"
         "   This is the equivalent of the Render /data disk."),
        ("Step 4", "Copy all secrets from Render",
         "fly secrets set SESSION_SECRET=<value>\n"
         "fly secrets set PERPLEXITY_API_KEY=<value>\n"
         "fly secrets set GROQ_API_KEY=<value>\n"
         "fly secrets set LLM7_API_KEY=<value>\n"
         "fly secrets set MISTRAL_API_KEY=<value>\n"
         "fly secrets set CEREBRAS_API_KEY=<value>\n"
         "fly secrets set OPENROUTER_API_KEY=<value>\n"
         "fly secrets set CH_API_KEY=<value>\n"
         "fly secrets set OC_API_TOKEN=<value>\n"
         "   Get current values from: Render Dashboard → govisk-execcom-portal → Environment"),
        ("Step 5", "Deploy",
         "fly deploy\n"
         "   Fly builds the Dockerfile, pushes to London, mounts /data, starts the app."),
        ("Step 6", "Verify",
         "fly status\n"
         "fly logs\n"
         "Open: https://govisk-execcom-portal.fly.dev/health"),
        ("Step 7", "Migrate /data from Render",
         "On Render terminal (Dashboard → Shell):\n"
         "   tar czf /tmp/data_backup.tar.gz /data\n"
         "On Fly (fly ssh console):\n"
         "   Upload and extract the tarball to /data\n"
         "   This preserves corpus DBs and briefing cache."),
        ("Step 8", "Point custom domain (optional)",
         "fly certs create govisk.com\n"
         "   Add CNAME record in your DNS: govisk.com → govisk-execcom-portal.fly.dev"),
        ("Step 9", "Decommission Render",
         "Once verified on Fly: Render Dashboard → govisk-execcom-portal → Settings → Delete Service\n"
         "   Cancel the Render Starter plan to stop billing."),
    ]

    for step, title, cmd in steps_fly:
        p = doc.add_paragraph()
        r1 = p.add_run(f"{step}: {title}  —  ")
        r1.font.bold = True
        r1.font.size = Pt(10)
        r2 = p.add_run(cmd)
        r2.font.size = Pt(9)
        r2.font.name = "Courier New"
        r2.font.color.rgb = RGBColor(0x0E, 0x74, 0x90)
        p.paragraph_format.space_after = Pt(5)

    _divider(doc)

    # ── 4. Option B — Azure ───────────────────────────────────────────────────
    _heading(doc, "4. Migration Option B — Azure App Service UK South", 1, NAVY)

    _heading(doc, "4.1  Overview", 2)
    _body(doc,
        "Azure App Service with UK South (London) region, Azure Files for persistent "
        "storage, and Azure Key Vault for secrets. This is the recommended option if "
        "GovRisk is selling to FCA-regulated firms who require vendor due diligence "
        "evidence (ISO 27001, SOC 1/2/3, Cyber Essentials Plus, G-Cloud listing).")

    _heading(doc, "4.2  Cost Breakdown", 2)
    _add_table(doc,
        ["Resource", "Spec", "Monthly Cost (GBP)"],
        [
            ["App Service Plan B1", "1 vCPU, 1.75 GB RAM, Linux", "~£10.90"],
            ["Azure Files",         "1 GB LRS storage",            "~£0.05"],
            ["Key Vault",           "10,000 operations free",      "~£0.00"],
            ["Bandwidth",           "5 GB free egress",            "~£0.00"],
            ["Total (Basic B1)",    "",                            "~£11/month"],
            ["Upgrade: P1v3",       "2 vCPU, 8 GB RAM (prod)",    "~£55/month"],
        ],
        col_widths=[2.0, 3.0, 1.8])

    _heading(doc, "4.3  Security Certifications (Azure UK South)", 2)
    certs = [
        ("ISO 27001",             "Information security management"),
        ("ISO 27017",             "Cloud security controls"),
        ("ISO 27018",             "PII protection in the cloud"),
        ("SOC 1 Type II",         "Financial reporting controls"),
        ("SOC 2 Type II",         "Security, availability, confidentiality"),
        ("SOC 3",                 "Public summary report"),
        ("PCI DSS Level 1",       "Payment card industry"),
        ("Cyber Essentials Plus", "UK NCSC-backed certification"),
        ("G-Cloud 14",            "UK Government procurement framework"),
        ("UK GDPR DPA",           "Microsoft Data Protection Addendum"),
        ("FCA PS21/3 alignment",  "Operational resilience documentation available"),
    ]
    _add_table(doc,
        ["Certification", "Relevance"],
        [[c, r] for c, r in certs],
        col_widths=[2.2, 4.1])

    _heading(doc, "4.4  Step-by-Step Migration from Render", 2)
    _body(doc, "Prerequisites: Azure CLI installed  →  az login  →  subscription selected", italic=True)

    steps_az = [
        ("Step 1", "Export secrets from Render",
         "Render Dashboard → govisk-execcom-portal → Environment\n"
         "Copy all API keys to a secure note (never to a text file)"),
        ("Step 2", "Run the Azure deployment script",
         "bash .azure/deploy-azure.sh\n"
         "   Creates resource group, App Service Plan, Web App, Storage Account,\n"
         "   Azure Files share, and mounts it as /data."),
        ("Step 3", "Add secrets via Azure CLI",
         "az webapp config appsettings set --name govisk-execcom-portal \\\n"
         "  --resource-group govisk-rg \\\n"
         "  --settings SESSION_SECRET=<val> PERPLEXITY_API_KEY=<val> ..."),
        ("Step 4", "Or use Azure Key Vault (recommended for production)",
         "az keyvault create --name govisk-kv --resource-group govisk-rg --location uksouth\n"
         "az keyvault secret set --vault-name govisk-kv --name PERPLEXITY-API-KEY --value <val>\n"
         "   Then grant the Web App managed identity access to Key Vault."),
        ("Step 5", "Deploy code",
         "az webapp up --resource-group govisk-rg --name govisk-execcom-portal\n"
         "   Or connect to GitHub: az webapp deployment source config --repo-url ..."),
        ("Step 6", "Migrate /data from Render",
         "Download data_backup.tar.gz from Render shell\n"
         "Upload to Azure Files share via Azure Storage Explorer or azcopy"),
        ("Step 7", "Verify",
         "https://govisk-execcom-portal.azurewebsites.net/health"),
        ("Step 8", "Custom domain + managed certificate",
         "az webapp config hostname add --webapp-name govisk-execcom-portal \\\n"
         "  --resource-group govisk-rg --hostname portal.govisk.com\n"
         "   Azure provisions a free managed TLS certificate automatically."),
        ("Step 9", "Decommission Render",
         "Once verified: Render Dashboard → Delete Service → Cancel billing"),
    ]

    for step, title, cmd in steps_az:
        p = doc.add_paragraph()
        r1 = p.add_run(f"{step}: {title}  —  ")
        r1.font.bold = True
        r1.font.size = Pt(10)
        r2 = p.add_run(cmd)
        r2.font.size = Pt(9)
        r2.font.name = "Courier New"
        r2.font.color.rgb = RGBColor(0x0E, 0x74, 0x90)
        p.paragraph_format.space_after = Pt(5)

    _divider(doc)

    # ── 5. Comparison Table ───────────────────────────────────────────────────
    _heading(doc, "5. Full Comparison", 1, NAVY)
    _add_table(doc,
        ["Criteria", "Render (current)", "Fly.io London ✅", "Azure UK South"],
        [
            ["Monthly cost",         "$8 USD",          "$5.85 USD",        "~£11 GBP"],
            ["Region",               "US-East (Virginia)", "lhr — London UK", "UK South — London"],
            ["UK data residency",    "❌ No",            "✅ Yes",           "✅ Yes"],
            ["GDPR compliance",      "⚠️ Adequate",     "✅ Strong",        "✅ Strongest"],
            ["SOC 2 Type II",        "✅",               "✅",               "✅"],
            ["Persistent storage",   "✅ /data 1GB",    "✅ Fly Volume 1GB","✅ Azure Files"],
            ["Secret management",    "⚠️ Env vars",     "✅ Fly Secrets",   "✅ Key Vault"],
            ["Background tasks",     "✅",               "✅",               "✅"],
            ["Zero-downtime deploy", "⚠️ Manual",       "✅ Rolling",       "✅ Deployment slots"],
            ["Migration effort",     "—",               "Low (1-2 hours)", "Medium (3-5 hours)"],
            ["ISO 27001",            "❌",               "❌",               "✅"],
            ["Cyber Essentials+",    "❌",               "❌",               "✅"],
            ["G-Cloud listed",       "❌",               "❌",               "✅"],
            ["FCA due diligence",    "❌ Weak",          "⚠️ Good",         "✅ Strong"],
            ["Custom domain TLS",    "✅",               "✅",               "✅"],
            ["DDoS protection",      "Basic",           "Anycast network", "Azure DDoS Standard"],
        ],
        col_widths=[2.0, 1.6, 1.8, 1.8])
    _divider(doc)

    # ── 6. Deployment File Index ───────────────────────────────────────────────
    _heading(doc, "6. Deployment Files Created", 1, NAVY)
    _add_table(doc,
        ["File", "Purpose"],
        [
            ["Dockerfile",                            "Container image — Python 3.11-slim, non-root user, health check, uvicorn CMD"],
            ["fly.toml",                              "Fly.io app config — region lhr, persistent volume, rolling deploy, auto_stop disabled"],
            ["azure.yaml",                            "Azure Developer CLI config — azd up provisions + deploys everything in one command"],
            [".azure/deploy-azure.sh",                "Azure CLI provisioner — creates all Azure resources in one run (UK South)"],
            [".github/workflows/azure-deploy.yml",    "GitHub Actions — builds Dockerfile → pushes to ACR → deploys to App Service on git push main"],
            ["docs/generate_infrastructure_report.py","This report generator — run to regenerate this Word doc"],
        ],
        col_widths=[2.8, 3.8])

    _body(doc, "\nAll files are staged in DEPLOY_GOVISK.bat and committed on the next deploy run.", italic=True)

    _heading(doc, "6.1  GitHub Actions — One-Time Setup", 2)
    _body(doc, "Add four secrets in GitHub → repo → Settings → Secrets and variables → Actions:")
    _add_table(doc,
        ["Secret", "Where to get it"],
        [
            ["AZURE_CREDENTIALS",   "az ad sp create-for-rbac --name govisk-deploy --role contributor --scopes /subscriptions/<id>/resourceGroups/govisk-rg --sdk-auth"],
            ["ACR_LOGIN_SERVER",    "Azure Portal → Container Registry → e.g. goviskacr.azurecr.io"],
            ["ACR_USERNAME",        "az acr credential show --name goviskacr --query username"],
            ["ACR_PASSWORD",        "az acr credential show --name goviskacr --query passwords[0].value"],
        ],
        col_widths=[2.0, 4.6])

    _divider(doc)

    # ── 7. Azure + Cloudflare Setup ───────────────────────────────────────────
    _heading(doc, "7. Step-by-Step: Azure + Cloudflare Domain Setup", 1, NAVY)

    _heading(doc, "Part 1 — Azure Account & App Provisioning", 2)
    steps_az_setup = [
        ("Step 1", "Create Azure account",        "Go to portal.azure.com → Create a free account"),
        ("Step 2", "Install Azure CLI",           "winget install microsoft.azurecli"),
        ("Step 3", "Log in",                      "az login"),
        ("Step 4", "Run provisioning script",     "bash .azure/deploy-azure.sh\n   Creates resource group, App Service Plan, Web App, Azure Files, enforces HTTPS + TLS 1.2"),
        ("Step 5", "App is live",                 "https://govisk-execcom-portal.azurewebsites.net"),
    ]
    for step, title, cmd in steps_az_setup:
        p = doc.add_paragraph()
        r1 = p.add_run(f"{step}: {title}  —  ")
        r1.font.bold = True
        r1.font.size = Pt(10)
        r2 = p.add_run(cmd)
        r2.font.size = Pt(9)
        r2.font.name = "Courier New"
        r2.font.color.rgb = RGBColor(0x0E, 0x74, 0x90)
        p.paragraph_format.space_after = Pt(4)

    _heading(doc, "Part 2 — Buy Domain on Cloudflare", 2)
    steps_cf = [
        ("Step 1", "Create Cloudflare account",   "cloudflare.com → Sign up (free)"),
        ("Step 2", "Buy domain",                  "Domain Registration → Register Domains → search govisk.com → buy (~£9/year)"),
        ("Step 3", "Cloudflare is now your DNS",  "Cloudflare manages both domain registration and DNS in one dashboard"),
    ]
    for step, title, cmd in steps_cf:
        p = doc.add_paragraph()
        r1 = p.add_run(f"{step}: {title}  —  ")
        r1.font.bold = True
        r1.font.size = Pt(10)
        r2 = p.add_run(cmd)
        r2.font.size = Pt(9)
        r2.font.name = "Courier New"
        r2.font.color.rgb = RGBColor(0x0E, 0x74, 0x90)
        p.paragraph_format.space_after = Pt(4)

    _heading(doc, "Part 3 — Add DNS Records in Cloudflare", 2)
    _body(doc, "Cloudflare dashboard → click your domain → DNS → Records → Add record:")
    _add_table(doc,
        ["Type", "Name", "Target", "Proxy"],
        [
            ["CNAME", "portal", "govisk-execcom-portal.azurewebsites.net", "DNS only (grey cloud)"],
            ["TXT",   "asuid.portal", "<paste value from Azure — Step 4 below>", "—"],
            ["CNAME", "erp",    "erp-implementation-specialist.azurewebsites.net", "DNS only"],
            ["TXT",   "asuid.erp", "<paste value from Azure>", "—"],
            ["CNAME", "pan",    "pan-sorfix.azurewebsites.net", "DNS only"],
            ["TXT",   "asuid.pan", "<paste value from Azure>", "—"],
            ["CNAME", "world",  "world-sorfix.azurewebsites.net", "DNS only"],
            ["TXT",   "asuid.world", "<paste value from Azure>", "—"],
        ],
        col_widths=[0.7, 1.3, 2.9, 1.4])
    _body(doc, "IMPORTANT: Set proxy to DNS only (grey cloud, NOT orange) — Azure needs direct connection for SSL.", bold=True, color=RED_C)

    _heading(doc, "Part 4 — Add Custom Domain in Azure (per app)", 2)
    steps_custom = [
        ("Step 1", "Open App Service",         "Azure Portal → App Services → govisk-execcom-portal"),
        ("Step 2", "Add custom domain",        "Left menu → Custom domains → Add custom domain"),
        ("Step 3", "Enter domain",             "Type: portal.govisk.com → click Validate"),
        ("Step 4", "Get TXT record value",     "Azure shows a TXT verification value → copy it → paste into Cloudflare asuid.portal TXT record"),
        ("Step 5", "Complete validation",      "Back in Azure → click Add custom domain (passes in ~2 minutes)"),
        ("Step 6", "Issue SSL certificate",    "Click Add binding → Managed certificate → Azure issues free SSL automatically"),
    ]
    for step, title, cmd in steps_custom:
        p = doc.add_paragraph()
        r1 = p.add_run(f"{step}: {title}  —  ")
        r1.font.bold = True
        r1.font.size = Pt(10)
        r2 = p.add_run(cmd)
        r2.font.size = Pt(9)
        r2.font.name = "Courier New"
        r2.font.color.rgb = RGBColor(0x0E, 0x74, 0x90)
        p.paragraph_format.space_after = Pt(4)

    _heading(doc, "Part 5 — Final Domain Map", 2)
    _add_table(doc,
        ["App", "Custom Domain", "Azure URL"],
        [
            ["GovRisk ExecCom portal",    "portal.govisk.com",  "govisk-execcom-portal.azurewebsites.net"],
            ["ERP Specialist",           "erp.govisk.com",     "erp-implementation-specialist.azurewebsites.net"],
            ["Pan SORFIX",               "pan.sorfix.com",     "pan-sorfix.azurewebsites.net"],
            ["World SORFIX",             "world.sorfix.com",   "world-sorfix.azurewebsites.net"],
        ],
        col_widths=[1.8, 2.0, 2.8])
    _body(doc, "Repeat Parts 3 & 4 for each app — takes ~5 minutes per app once the domain is set up.", italic=True)

    _divider(doc)

    # ── 8. Recommended Next Steps ─────────────────────────────────────────────
    _heading(doc, "8. Recommended Next Steps", 1, NAVY)

    _bullet(doc, "Immediate: Run DEPLOY_GOVISK.bat to push BUILD v20261219a (country intel fixes + all infra files) to Render")
    _bullet(doc, "This week: Create Fly.io account → fly auth signup")
    _bullet(doc, "This week: Run fly launch + fly volumes create govisk_data --region lhr --size 1")
    _bullet(doc, "This week: Migrate secrets from Render → Fly Secrets (fly secrets set ...)")
    _bullet(doc, "This week: fly deploy → verify at https://govisk-execcom-portal.fly.dev/health")
    _bullet(doc, "This week: Decommission Render after 48h verification window")
    _bullet(doc, "Future (first FCA client): Provision Azure App Service UK South via .azure/deploy-azure.sh")
    _bullet(doc, "Future (first FCA client): Add GitHub secrets → auto-deploy activates via GitHub Actions + Docker")
    _divider(doc)

    # ── Footer note ───────────────────────────────────────────────────────────
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"GovRisk ExecCom Intelligence  ·  Infrastructure Report  ·  {TODAY}  ·  CONFIDENTIAL")
    r.font.size   = Pt(8)
    r.font.italic = True
    r.font.color.rgb = GREY

    doc.save(OUT_FILE)
    print(f"✅  Report saved to: {OUT_FILE}")


if __name__ == "__main__":
    build()
