import getpass
import sys

from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import SessionLocal
from app.models import Doctor


PASS_COUNT = 0
FAIL_COUNT = 0


def check(name, condition, details=""):
    global PASS_COUNT, FAIL_COUNT

    if condition:
        PASS_COUNT += 1
        print(f"PASS: {name} {details}")
    else:
        FAIL_COUNT += 1
        print(f"FAIL: {name} {details}")


def run_bundle():

    print("\n========================================")
    print("       MARSAI HEALTHOS")
    print("       SECURITY CHECK BUNDLE")
    print("========================================")

    # 1. Doctor account
    db = SessionLocal()

    try:
        doctor = db.query(Doctor).filter(
            Doctor.id == 1
        ).first()

        if not doctor:
            check("Doctor account exists", False)
            return

        email = doctor.email

    finally:
        db.close()

    check("Doctor account exists", True, f"(Doctor ID: 1)")

    # 2. JWT login
    password = getpass.getpass(
        "\nEnter doctor password: "
    )

    client = TestClient(app)

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    check(
        "Doctor JWT login",
        login.status_code == 200,
        f"(HTTP {login.status_code})"
    )

    if login.status_code != 200:
        print("Login failed. Remaining authenticated tests skipped.")
        return

    token = login.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # 3. OpenAPI security registration
    paths = app.openapi()["paths"]

    endpoints = [
        "/api/v1/clinical-records/",
        "/api/v1/clinical-records/patient/{patient_id}",
        "/api/v1/clinical-records/{record_id}",
        "/api/v1/clinical-intelligence/patient/{patient_id}/summary"
    ]

    print("\n--- API SECURITY SCHEME ---")

    for path in endpoints:
        if path not in paths:
            check(f"Endpoint registered: {path}", False)
            continue

        for method, operation in paths[path].items():
            check(
                f"JWT protection: {method.upper()} {path}",
                bool(operation.get("security"))
            )

    # 4. Unauthenticated endpoint tests
    print("\n--- UNAUTHENTICATED ACCESS TESTS ---")

    tests = [
        ("GET", "/api/v1/clinical-records/"),
        ("GET", "/api/v1/clinical-records/patient/1"),
        ("GET", "/api/v1/clinical-records/1"),
        ("POST", "/api/v1/clinical-records/"),
        ("PUT", "/api/v1/clinical-records/1"),
        ("DELETE", "/api/v1/clinical-records/1"),
        ("POST", "/api/v1/clinical-intelligence/patient/1/summary")
    ]

    create_payload = {
        "record_code": "SECURITY-TEST-001",
        "patient_id": 1,
        "doctor_id": 1,
        "record_type": "Security Test"
    }

    update_payload = {
        "clinical_notes": "Security test"
    }

    for method, path in tests:

        kwargs = {}

        if method == "POST" and path.endswith("clinical-records/"):
            kwargs["json"] = create_payload

        elif method == "PUT":
            kwargs["json"] = update_payload

        response = client.request(
            method,
            path,
            **kwargs
        )

        check(
            f"No JWT: {method} {path}",
            response.status_code == 401,
            f"(HTTP {response.status_code})"
        )

    # 5. Authenticated patient access
    print("\n--- AUTHORIZED PATIENT ACCESS ---")

    for patient_id in [1, 2]:

        response = client.get(
            f"/api/v1/patients/{patient_id}",
            headers=headers
        )

        check(
            f"Authorized patient {patient_id}",
            response.status_code == 200,
            f"(HTTP {response.status_code})"
        )

    # 6. Authenticated clinical record access
    print("\n--- AUTHORIZED CLINICAL RECORD ACCESS ---")

    response = client.get(
        "/api/v1/clinical-records/",
        headers=headers
    )

    check(
        "Clinical record list",
        response.status_code == 200,
        f"(HTTP {response.status_code})"
    )

    for patient_id in [1, 2]:

        response = client.get(
            f"/api/v1/clinical-records/patient/{patient_id}",
            headers=headers
        )

        check(
            f"Clinical records for patient {patient_id}",
            response.status_code == 200,
            f"(HTTP {response.status_code})"
        )

    # 7. Final summary
    print("\n========================================")
    print("       SECURITY TEST SUMMARY")
    print("========================================")

    print("TOTAL PASSED:", PASS_COUNT)
    print("TOTAL FAILED:", FAIL_COUNT)

    if FAIL_COUNT == 0:
        print("\nRESULT: ALL CHECKS PASSED")
    else:
        print("\nRESULT: REVIEW FAILED CHECKS")

    print("========================================")


if __name__ == "__main__":
    run_bundle()
