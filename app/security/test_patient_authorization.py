import getpass

from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import SessionLocal
from app.models import Doctor


def run_security_tests():
    client = TestClient(app)
    db = SessionLocal()

    try:
        doctor = db.query(Doctor).filter(
            Doctor.id == 1
        ).first()

        if not doctor:
            print("FAIL: Doctor 1 not found.")
            return

        email = doctor.email
        password = getpass.getpass("Enter doctor password: ")

        print("\n===== MarsAI HealthOS Security Tests =====")

        # Test 1: No JWT
        response = client.get("/api/v1/patients/1")

        print(
            "TEST 1 - No JWT:",
            response.status_code,
            "PASS" if response.status_code == 401 else "FAIL"
        )

        # Test 2: Doctor login
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": email,
                "password": password
            }
        )

        print(
            "TEST 2 - Doctor Login:",
            response.status_code,
            "PASS" if response.status_code == 200 else "FAIL"
        )

        if response.status_code != 200:
            print("LOGIN ERROR DETAILS:", response.text)
            return

        token = response.json()["access_token"]

        headers = {
            "Authorization": f"Bearer {token}"
        }

        # Test 3: Patient 1
        response = client.get(
            "/api/v1/patients/1",
            headers=headers
        )

        print(
            "TEST 3 - Patient 1 Access:",
            response.status_code,
            "PASS" if response.status_code == 200 else "FAIL"
        )

        # Test 4: Patient 2
        response = client.get(
            "/api/v1/patients/2",
            headers=headers
        )

        print(
            "TEST 4 - Patient 2 Access:",
            response.status_code,
            "PASS" if response.status_code == 200 else "FAIL"
        )

        print("\n===== SECURITY TEST SUMMARY =====")

    finally:
        db.close()


if __name__ == "__main__":
    run_security_tests()
