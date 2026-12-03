import importlib
import sys
import subprocess
from sqlalchemy import inspect, text
from app.database.connection import engine

checks = []

def check(name, fn):
    try:
        result = fn()
        checks.append((name, "PASS", str(result)))
    except Exception as e:
        checks.append((name, "FAIL", str(e)))

def backend():
    from app.main import app
    return f"{len(app.openapi()['paths'])} API paths"

def database():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    tables = inspect(engine).get_table_names()
    return f"Connected; {len(tables)} tables"

def ollama():
    import requests
    r = requests.get("http://127.0.0.1:11434/api/tags", timeout=5)
    r.raise_for_status()
    models = [m["name"] for m in r.json().get("models", [])]
    return f"{len(models)} models: {', '.join(models)}"

def modules():
    names = [
        "app.security.jwt_service",
        "app.security.dependencies",
        "app.services.patient_chat_service",
        "app.services.rag_service",
        "app.agents.supervisor",
        "app.agents.patient_agent",
        "app.agents.clinical_agent",
        "app.agents.knowledge_agent",
        "app.agents.care_agent",
    ]
    for name in names:
        importlib.import_module(name)
    return f"{len(names)} modules imported"

def compile_check():
    result = subprocess.run(
        ["python", "-m", "compileall", "-q", "app"],
        capture_output=True, text=True
    )
    if result.returncode:
        raise RuntimeError(result.stderr or result.stdout)
    return "Application Python files compile"

def tests():
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        capture_output=True, text=True
    )
    output = (result.stdout + result.stderr).strip()
    if result.returncode:
        raise RuntimeError(output[-1800:])
    return output[-500:]

check("Backend and API", backend)
check("PostgreSQL", database)
check("Ollama", ollama)
check("Security / AI / Agent imports", modules)
check("Python compilation", compile_check)
check("Automated tests", tests)

print("\n========== MARSAI HEALTHOS BUNDLE AUDIT ==========\n")
for name, status, detail in checks:
    print(f"[{status}] {name}")
    print(f"       {detail}\n")

passed = sum(1 for _, s, _ in checks if s == "PASS")
failed = len(checks) - passed
print("==================================================")
print(f"TOTAL: {passed}/{len(checks)} PASS | {failed} FAIL")

