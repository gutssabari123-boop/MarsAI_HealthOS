import pytest
from fastapi.testclient import TestClient
from app.main import app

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
        "/api/v1/ai/health",
        "/api/v1/medical-knowledge/health",
        "/api/v1/agentic/health",
    ],
)
def test_health_endpoints(endpoint):
    response = client.get(endpoint)
    assert response.status_code == 200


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


def test_protected_routes_have_auth_schema():
    openapi = client.get("/openapi.json").json()
    protected_endpoints = [
        ("/api/v1/patients/", "post"),
        ("/api/v1/clinical-intelligence/patient/{patient_id}/summary", "post"),
        ("/api/v1/patient-chat/{patient_id}/ask", "post"),
    ]
    for path, method in protected_endpoints:
        operation = openapi["paths"][path][method]
        assert "security" in operation and len(operation["security"]) > 0, (
            f"Missing auth lock on {method.upper()} {path}"
        )


def test_validation_rejects_empty_payloads():
    login_res = client.post("/api/v1/auth/login", json={})
    assert login_res.status_code == 422

    rag_res = client.post("/api/v1/medical-knowledge/ask", json={})
    assert rag_res.status_code == 422
