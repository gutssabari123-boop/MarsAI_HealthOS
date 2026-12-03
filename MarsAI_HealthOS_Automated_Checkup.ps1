# MarsAI HealthOS - Automated Read-Only Health Check
# Run from any PowerShell location. This script does not modify project files or database data.

$ErrorActionPreference = "Continue"
$Project = "D:\skillfort\MarsAI_HealthOS"
$Python = Join-Path $Project "venv\Scripts\python.exe"
$ReportDir = Join-Path $Project "reports"
$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$Report = Join-Path $ReportDir "marsai_healthos_audit_$Timestamp.txt"

if (-not (Test-Path $Project)) {
    Write-Host "FAIL: Project folder not found: $Project" -ForegroundColor Red
    exit 1
}
New-Item -ItemType Directory -Force -Path $ReportDir | Out-Null

Start-Transcript -Path $Report -Force | Out-Null

Write-Host "`n==================================================" -ForegroundColor Cyan
Write-Host "       MarsAI HealthOS AUTOMATED HEALTH CHECK" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "Project: $Project"
Write-Host "Date: $(Get-Date)"
Write-Host "Mode: READ-ONLY (no code/database changes)"
Write-Host ""

function Check-Path($RelativePath, $Label) {
    if (Test-Path (Join-Path $Project $RelativePath)) {
        Write-Host "[PASS] $Label" -ForegroundColor Green
    } else {
        Write-Host "[WARN] $Label - missing: $RelativePath" -ForegroundColor Yellow
    }
}

Write-Host "`n--- 1. PROJECT FILES ---" -ForegroundColor Cyan
@(
    @("app\main.py", "FastAPI entry point"),
    @("app\api", "API modules"),
    @("app\agents", "Agent modules"),
    @("app\services", "Service modules"),
    @("app\models", "Database models"),
    @("app\schemas", "Pydantic schemas"),
    @("app\security", "Security modules"),
    @("app\database", "Database modules"),
    @("app\rag", "RAG folder"),
    @("frontend", "Frontend folder"),
    @("tests", "Test folder"),
    @(".env", "Environment file (contents not displayed)"),
    @(".gitignore", "Git ignore file"),
    @("requirements.txt", "Dependency manifest"),
    @("README.md", "Project README")
) | ForEach-Object { Check-Path $_[0] $_[1] }

Write-Host "`n--- 2. PYTHON ENVIRONMENT ---" -ForegroundColor Cyan
if (Test-Path $Python) {
    & $Python --version
    & $Python -m pip --version
    $PackageCheck = @'
import importlib
from importlib.metadata import version, PackageNotFoundError

checks = {
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "sqlalchemy": "sqlalchemy",
    "psycopg": "psycopg",
    "pydantic": "pydantic",
    "langchain": "langchain",
    "langgraph": "langgraph",
    "chromadb": "chromadb",
    "ollama": "ollama",
    "pytest": "pytest",
    "bcrypt": "bcrypt",
    "PyJWT": "jwt",
}
for label, module in checks.items():
    try:
        importlib.import_module(module)
        try:
            v = version("pyjwt" if label == "PyJWT" else label.lower())
        except PackageNotFoundError:
            v = "version metadata unavailable"
        print(f"[PASS] {label}: import OK ({v})")
    except Exception as e:
        print(f"[FAIL] {label}: {type(e).__name__}: {e}")
'@
    $PackageCheck | & $Python -
} else {
    Write-Host "[FAIL] Virtual environment Python not found: $Python" -ForegroundColor Red
}

Write-Host "`n--- 3. PYTHON SYNTAX CHECK ---" -ForegroundColor Cyan
if (Test-Path $Python) {
    Push-Location $Project
    & $Python -m compileall -q app
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[PASS] Python compileall completed" -ForegroundColor Green
    } else {
        Write-Host "[FAIL] Python compileall reported errors" -ForegroundColor Red
    }
    Pop-Location
}

Write-Host "`n--- 4. FASTAPI IMPORT AND ROUTE AUDIT ---" -ForegroundColor Cyan
$RouteCheck = @'
try:
    from app.main import app
    print("APP_TITLE:", app.title)
    print("ROUTE_COUNT:", len(app.routes))
    for route in app.routes:
        path = getattr(route, "path", None)
        methods = sorted(getattr(route, "methods", []) or [])
        if path:
            print("ROUTE:", ",".join(methods), path)
    expected = [
        "/api/v1/auth/login",
        "/api/v1/patients",
        "/api/v1/clinical-records",
        "/api/v1/patient-chat/{patient_id}/ask",
    ]
    paths = {getattr(r, "path", None) for r in app.routes}
    for item in expected:
        print(("PASS" if item in paths else "WARN") + "_EXPECTED_ROUTE:", item)
except Exception as e:
    print("APP_IMPORT_FAIL:", type(e).__name__, str(e))
    raise
'@
if (Test-Path $Python) {
    Push-Location $Project
    $RouteCheck | & $Python -
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[FAIL] FastAPI app import/route audit failed" -ForegroundColor Red
    }
    Pop-Location
}

Write-Host "`n--- 5. LOCAL SERVICE CONNECTIVITY ---" -ForegroundColor Cyan
foreach ($Target in @(
    @{Name="MarsAI API"; Url="http://127.0.0.1:8001/health"},
    @{Name="Ollama"; Url="http://127.0.0.1:11434/api/tags"}
)) {
    try {
        $Response = Invoke-WebRequest -Uri $Target.Url -TimeoutSec 4 -UseBasicParsing
        Write-Host "[PASS] $($Target.Name): HTTP $($Response.StatusCode)" -ForegroundColor Green
    } catch {
        Write-Host "[WARN] $($Target.Name): not reachable ($($Target.Url))" -ForegroundColor Yellow
    }
}

Write-Host "`n--- 6. DATABASE CONTAINER ---" -ForegroundColor Cyan
$DockerCmd = Get-Command docker -ErrorAction SilentlyContinue
if ($DockerCmd) {
    docker ps --filter "name=marsai-postgres" --format "table {{.Names}}\t{{.Status}}"
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[INFO] Docker status command completed. Confirm container status above." -ForegroundColor Gray
    }
} else {
    Write-Host "[WARN] Docker command not found" -ForegroundColor Yellow
}

Write-Host "`n--- 7. SECURITY / CONFIG FILE PRESENCE ---" -ForegroundColor Cyan
@(
    @("app\security\auth.py", "Authentication module"),
    @("app\security\dependencies.py", "Authorization dependencies"),
    @("app\security\jwt_service.py", "JWT service"),
    @("app\security\password.py", "Password hashing module"),
    @("app\security\provision_doctor.py", "Doctor provisioning script"),
    @("app\security\run_security_check_bundle.py", "Security test bundle"),
    @("app\api\patient_chat.py", "Patient chat API"),
    @("app\services\patient_chat_service.py", "Patient chat service"),
    @("app\services\rag_service.py", "RAG service"),
    @("app\agents\supervisor.py", "Supervisor agent")
) | ForEach-Object {
    $Full = Join-Path $Project $_[0]
    if (Test-Path $Full) {
        $Size = (Get-Item $Full).Length
        if ($Size -eq 0) {
            Write-Host "[WARN] $($_[1]) exists but is EMPTY" -ForegroundColor Yellow
        } else {
            Write-Host "[PASS] $($_[1]) exists ($Size bytes)" -ForegroundColor Green
        }
    } else {
        Write-Host "[FAIL] $($_[1]) missing" -ForegroundColor Red
    }
}

Write-Host "`n--- 8. TEST DISCOVERY ---" -ForegroundColor Cyan
if (Test-Path $Python) {
    Push-Location $Project
    & $Python -m pytest --collect-only -q
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[INFO] Pytest collection completed" -ForegroundColor Gray
    } else {
        Write-Host "[WARN] Pytest collection returned a non-zero status (tests may be absent)" -ForegroundColor Yellow
    }
    Pop-Location
}

Write-Host "`n==================================================" -ForegroundColor Cyan
Write-Host "AUDIT FINISHED" -ForegroundColor Cyan
Write-Host "Report saved to: $Report" -ForegroundColor Green
Write-Host "Review WARN/FAIL items. This script does not change application data." -ForegroundColor Gray
Write-Host "==================================================" -ForegroundColor Cyan

Stop-Transcript | Out-Null
