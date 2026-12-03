@echo off
cd /d D:\skillfort\MarsAI_HealthOS
title MarsAI HealthOS - Full-Stack Automation

echo [1/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [2/4] Checking PostgreSQL (5432) and Ollama (11434)...
powershell -Command "if (-not (Test-NetConnection -ComputerName 127.0.0.1 -Port 5432 -InformationLevel Quiet)) { Write-Host '[WARN] PostgreSQL is not listening on 5432' -ForegroundColor Yellow } else { Write-Host '[OK] PostgreSQL is running' -ForegroundColor Green }"
curl -s http://localhost:11434/api/tags >nul
if %errorlevel% neq 0 (
    echo [WARN] Ollama is not responding on 11434
) else (
    echo [OK] Ollama is running
)

echo [3/4] Running automated PyTest suite...
python -m pytest -v
if %errorlevel% neq 0 (
    echo [ERROR] Tests failed! Fix errors before starting servers.
    pause
    exit /b 1
)

echo [4/4] Starting Frontend (port 3001) and FastAPI Backend (port 8000)...
powershell -Command "if (Test-NetConnection -ComputerName 127.0.0.1 -Port 3001 -InformationLevel Quiet) { Write-Host '[OK] Frontend is already running on http://localhost:3001' -ForegroundColor Green } else { Start-Process cmd -ArgumentList '/k cd /d D:\skillfort\MarsAI_HealthOS\frontend\marsai-healthos-2100 && npm run dev' }"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
