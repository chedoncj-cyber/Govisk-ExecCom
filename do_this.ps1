# Govisk ExecCom — Run this in PowerShell to complete all pending tasks
# Right-click > Run with PowerShell  OR  pwsh do_this.ps1

$repo   = "C:\Users\cj_ba\OneDrive\Documents\First Agentic Workflow\CASS_INTELLIGENCE_REPORTS"
$assets = "$repo\portal\assets"
$vault  = "C:\Users\cj_ba\OneDrive\Documents\Obsidian Vault\Govisk"

Write-Host "`n=== STEP 1: Copy KITT video ===" -ForegroundColor Cyan
$kittSrc = "C:\Users\cj_ba\OneDrive\Documents\AI videos\kling_20261216_VIDEO_Extreme_ma_3010_0.mp4"
$kittDst = "$assets\kitt-bg.mp4"
if (Test-Path $kittSrc) {
    if (-not (Test-Path $kittDst)) {
        Copy-Item $kittSrc $kittDst
        Write-Host "  Copied kitt-bg.mp4" -ForegroundColor Green
    } else {
        Write-Host "  kitt-bg.mp4 already exists, skipping" -ForegroundColor Yellow
    }
} else {
    Write-Host "  WARNING: KITT source not found at $kittSrc" -ForegroundColor Red
}

Write-Host "`n=== STEP 2: Update Word document ===" -ForegroundColor Cyan
$script = "C:\Users\cj_ba\AppData\Local\Temp\claude\C--Users-cj-ba\69b846b5-2c63-4d47-a57d-9b899eacaf01\scratchpad\update_word_doc.py"
if (Test-Path $script) {
    pip install python-docx --quiet
    python $script
} else {
    Write-Host "  Script not found at expected path" -ForegroundColor Red
}

Write-Host "`n=== STEP 3: Git add, commit, push ===" -ForegroundColor Cyan
Set-Location $repo

$files = @(
    "portal/assets/style.css",
    "portal/assets/app.js",
    "portal/index.html",
    "portal/grc_dashboard.html",
    "portal/region.html",
    "portal/world_report.html",
    "portal/cyber_world_report.html",
    "portal/grc-templates.html"
)

# Add kitt-bg.mp4 if it was copied
if (Test-Path $kittDst) { $files += "portal/assets/kitt-bg.mp4" }

foreach ($f in $files) {
    git add $f
    Write-Host "  git add $f" -ForegroundColor Gray
}

git commit -m "feat: gods-eye all pages, cinematic portal, KITT cyber, country drill-down v20261216f"
git push

Write-Host "`n=== DONE ===" -ForegroundColor Green
Write-Host "Portal is live at https://govisk-execom.onrender.com" -ForegroundColor Cyan
Write-Host "Render will auto-deploy in ~2 minutes." -ForegroundColor Cyan

# Open the Word doc
Write-Host "`nOpening Word document..." -ForegroundColor Cyan
Start-Process "$vault\Govisk_ExecCom_Technical_Implementation_Documentation_CJ_v5.docx"
