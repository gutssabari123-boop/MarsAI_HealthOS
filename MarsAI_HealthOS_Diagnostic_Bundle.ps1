[CmdletBinding()]
param()

$ErrorActionPreference = "Continue"
$ProjectRoot = "D:\skillfort\MarsAI_HealthOS"
if (-not (Test-Path $ProjectRoot)) {
    Write-Host "Project folder not found: $ProjectRoot" -ForegroundColor Red
    exit 1
}
Set-Location $ProjectRoot

$ReportDir = Join-Path $ProjectRoot "reports"
New-Item -ItemType Directory -Force -Path $ReportDir | Out-Null
$Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$Report = Join-Path $ReportDir "marsai_diagnostic_bundle_$Stamp.txt"

function Add-Section([string]$Title) {
    Add-Content -Path $Report -Value "`r`n`r`n============================================================"
    Add-Content -Path $Report -Value $Title
    Add-Content -Path $Report -Value "============================================================"
}
function Add-File([string]$RelativePath) {
    Add-Content -Path $Report -Value "`r`n--- FILE: $RelativePath ---"
    $FullPath = Join-Path $ProjectRoot $RelativePath
    if (Test-Path $FullPath -PathType Leaf) {
        Add-Content -Path $Report -Value (Get-Content -Path $FullPath -Raw)
    } else {
        Add-Content -Path $Report -Value "[MISSING]"
    }
}

Set-Content -Path $Report -Value "MarsAI HealthOS - READ-ONLY DIAGNOSTIC BUNDLE"
Add-Content -Path $Report -Value "Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Add-Content -Path $Report -Value "Project: $ProjectRoot"
Add-Content -Path $Report -Value "This bundle does not modify source code or database data."
Add-Content -Path $Report -Value "Secrets excluded: .env, passwords, tokens, database credentials."

Add-Section "1. MAIN APPLICATION AND BACKUPS"
Add-File "app\main.py"
Add-File "app\main.py.bundle2.backup"
Add-File "app\main.py.bundle3.backup"

Add-Section "2. API MODULE INVENTORY"
Get-ChildItem ".\app\api" -Recurse -File -ErrorAction SilentlyContinue |
    Select-Object FullName, Length, LastWriteTime |
    Format-Table -AutoSize | Out-String -Width 220 | Add-Content $Report

Add-Section "3. API ROUTER SOURCE FILES"
$ApiFiles = @(
    "app\api\auth.py",
    "app\api\patients.py",
    "app\api\clinical_records.py",
    "app\api\patient_chat.py",
    "app\api\ai.py",
    "app\api\medical_knowledge.py",
    "app\api\clinical_intelligence.py",
    "app\api\agentic_workflow.py",
    "app\api\__init__.py"
)
foreach ($f in $ApiFiles) { Add-File $f }

Add-Section "4. SECURITY FILE INVENTORY"
Get-ChildItem ".\app\security" -File -ErrorAction SilentlyContinue |
    Select-Object Name, Length, LastWriteTime |
    Format-Table -AutoSize | Out-String -Width 180 | Add-Content $Report

Add-Section "5. SECURITY MODULE NAMES AND IMPORT REFERENCES"
Get-ChildItem ".\app" -Recurse -File -Filter "*.py" |
    Where-Object { $_.FullName -notmatch "\\venv\\" } |
    Select-String -Pattern "from app\.security|import app\.security|from \.security|from app\.api|include_router|patient_chat" |
    ForEach-Object { "$($_.Path.Replace($ProjectRoot + '\','')):$($_.LineNumber): $($_.Line.Trim())" } |
    Add-Content $Report

Add-Section "6. PATIENT CHAT SERVICE AND SCHEMA"
Add-File "app\services\patient_chat_service.py"
Add-File "app\schemas\patient_chat.py"

Add-Section "7. SECURITY SUPPORT FILES (SECRET-FREE INVENTORY ONLY)"
Get-ChildItem ".\app\security" -File -ErrorAction SilentlyContinue |
    ForEach-Object {
        $rel = "app\security\" + $_.Name
        Add-Content -Path $Report -Value ("{0} | {1} bytes" -f $rel, $_.Length)
    }

Add-Section "8. ROUTE AUDIT FROM IMPORTED FASTAPI APP"
& ".\venv\Scripts\python.exe" -c "from app.main import app; print('APP_TITLE:',app.title); print('ROUTE_COUNT:',len(app.routes)); [print(','.join(sorted(list(getattr(r,'methods',[]) or []))),getattr(r,'path','')) for r in app.routes if hasattr(r,'methods')]" 2>&1 |
    Out-String | Add-Content $Report

Add-Section "9. PYTEST TEST SOURCE AND COLLECTION"
Add-File "tests\test_api.py"
& ".\venv\Scripts\python.exe" -m pytest --collect-only -q 2>&1 |
    Out-String | Add-Content $Report

Add-Section "10. LOCAL SERVICE STATUS (NO SECRETS)"
try {
    $r = Invoke-WebRequest -Uri "http://127.0.0.1:8001/health" -TimeoutSec 3 -UseBasicParsing
    Add-Content $Report "MarsAI API: HTTP $($r.StatusCode)"
} catch { Add-Content $Report "MarsAI API: not reachable ($($_.Exception.Message))" }
try {
    $r = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 3
    Add-Content $Report "Ollama: reachable; installed model count: $(@($r.models).Count)"
    Add-Content $Report ("Ollama models: " + (($r.models | ForEach-Object { $_.name }) -join ", "))
} catch { Add-Content $Report "Ollama: not reachable ($($_.Exception.Message))" }
try {
    $docker = docker info --format '{{.ServerVersion}}' 2>&1
    if ($LASTEXITCODE -eq 0) { Add-Content $Report "Docker engine: $docker" }
    else { Add-Content $Report "Docker engine: unavailable - $docker" }
} catch { Add-Content $Report "Docker engine: unavailable" }

Add-Section "11. END OF BUNDLE"
Add-Content $Report "Report saved to: $Report"

Write-Host ""
Write-Host "DIAGNOSTIC BUNDLE COMPLETED" -ForegroundColor Green
Write-Host "Report: $Report" -ForegroundColor Cyan
Write-Host "Open the report and share its contents here. Do NOT share .env or passwords."
