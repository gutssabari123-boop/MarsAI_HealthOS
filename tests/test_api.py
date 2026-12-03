import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.security.dependencies import get_authenticated_doctor
import app.api.v1.ai as ai_router_module

client = TestClient(app)


def test_all_routers_registered():
    openapi_paths = client.get("/openapi.json").json()["paths"]
    expected_paths = [
        "/health",
        "/api/v1/ai/health",
        "/api/v1/patients/",
        "/api/v1/clinical-records/",
        "/api/v1/medical-knowledge/health",
        "/api/v1/agentic/health",
        "/api/v1/auth/login",
        "/api/v1/patient-chat/{patient_id}/ask",
    ]
    for path in expected_paths:
        assert path in openapi_paths, f"Missing route: {path}"


@pytest.mark.parametrize(
    "endpoint",
    [
        "/",
        "/health",
        "/api/v1/medical-knowledge/health",
        "/api/v1/agentic/health",
    ],
)
def test_core_health_endpoints(endpoint):
    response = client.get(endpoint)
    assert response.status_code == 200


def test_ai_health_endpoint(monkeypatch):
    async def mock_check_ollama():
        return {"status": "connected", "installed_models": ["llama3.2:3b"]}

    monkeypatch.setattr(ai_router_module, "check_ollama", mock_check_ollama)
    response = client.get("/api/v1/ai/health")
    assert response.status_code == 200
    assert response.json()["ai_status"] == "online"


def test_cors_allows_frontend_origin():
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:3001",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:3001"


def test_protected_routes_reject_invalid_token():
    openapi = client.get("/openapi.json").json()
    summary_op = openapi["paths"]["/api/v1/clinical-intelligence/patient/{patient_id}/summary"]["post"]
    assert "security" in summary_op and len(summary_op["security"]) > 0

    param_schema = summary_op["parameters"][0]["schema"]
    dummy_id = "00000000-0000-0000-0000-000000000000" if param_schema.get("format") == "uuid" else "1"

    response = client.post(
        f"/api/v1/clinical-intelligence/patient/{dummy_id}/summary",
        headers={"Authorization": "Bearer invalid.token.value"},
    )
    assert response.status_code == 401


def test_validation_rejects_empty_payloads():
    login_res = client.post("/api/v1/auth/login", json={})
    assert login_res.status_code == 422

    unauth_rag_res = client.post("/api/v1/medical-knowledge/ask", json={})
    assert unauth_rag_res.status_code == 401

    app.dependency_overrides[get_authenticated_doctor] = lambda: object()
    try:
        rag_res = client.post("/api/v1/medical-knowledge/ask", json={})
        assert rag_res.status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_enclave_token_disabled_by_default():
    res = client.post("/api/v1/auth/enclave-token", json={})
    assert res.status_code == 403
