import getpass

from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import SessionLocal
from app.models import Doctor, AuditLog

def run_test():

    db = SessionLocal()
    client = TestClient(app)

    try:
        doctor = db.query(Doctor).filter(
            Doctor.id == 1
        ).first()

        if not doctor:
            print("FAIL: Doctor not found")
            return

        password = getpass.getpass("Enter doctor password: ")

        login = client.post(
            "/api/v1/auth/login",
            json={
                "email": doctor.email,
                "password": password
            }
        )

        print("\nDOCTOR LOGIN:", login.status_code)

        if login.status_code != 200:
            print("FAIL: Authentication")
            return

        token = login.json()["access_token"]

        headers = {
            "Authorization": f"Bearer {token}"
        }

        print("\nGENERATING AI CLINICAL SUMMARY...")

        response = client.post(
            "/api/v1/clinical-intelligence/patient/1/summary",
            headers=headers
        )

        print("HTTP STATUS:", response.status_code)

        if response.status_code != 200:
            print("ERROR:", response.text)
            return

        result = response.json()

        print("\n===== AI CLINICAL SUMMARY =====")
        print("PATIENT ID:", result["patient_id"])
        print("PATIENT CODE:", result["patient_code"])
        print("PATIENT NAME:", result["patient_name"])
        print("RECORDS ANALYZED:", result["records_analyzed"])
        print("MODEL:", result["model"])
        print("\nSUMMARY:")
        print(result["summary"])
        print("\nDISCLAIMER:")
        print(result["disclaimer"])
        print("\nGENERATED AT:", result["generated_at"])

        print("\n===== VALIDATION =====")

        print(
            "PATIENT ID CHECK:",
            "PASS" if result["patient_id"] == 1 else "FAIL"
        )

        print(
            "PATIENT CODE CHECK:",
            "PASS" if result["patient_code"] == "PAT-DEMO-001" else "FAIL"
        )

        print(
            "RECORD COUNT CHECK:",
            "PASS" if result["records_analyzed"] == 1 else "FAIL"
        )

        print(
            "DISCLAIMER CHECK:",
            "PASS" if "doctor must review" in result["disclaimer"].lower() else "FAIL"
        )

        audit = db.query(AuditLog).filter(
            AuditLog.patient_id == 1,
            AuditLog.action == "AI_CLINICAL_SUMMARY_GENERATED"
        ).order_by(AuditLog.id.desc()).first()

        print(
            "AUDIT LOG CHECK:",
            "PASS" if audit else "FAIL"
        )

        if audit:
            print("AUDIT STATUS:", audit.status)
            print("AUDIT RESOURCE:", audit.resource_type)

    finally:
        db.close()


if __name__ == "__main__":
    run_test()
