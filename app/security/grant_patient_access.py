from app.database.connection import SessionLocal
from app.models import Doctor, Patient, PatientAccess, AuditLog


def grant_patient_access():

    db = SessionLocal()

    try:
        print("\n===== MarsAI HealthOS =====")
        print("PATIENT ACCESS PROVISIONING")
        print("============================")

        doctor_id = int(input("Enter Doctor ID: "))
        patient_id = int(input("Enter Patient ID: "))

        doctor = db.query(Doctor).filter(
            Doctor.id == doctor_id
        ).first()

        patient = db.query(Patient).filter(
            Patient.id == patient_id
        ).first()

        if doctor is None:
            print("ERROR: Doctor not found.")
            return

        if patient is None:
            print("ERROR: Patient not found.")
            return

        if doctor.hospital_id != patient.hospital_id:
            print("DENIED: Cross-hospital access is prohibited.")
            return

        print("\nPermission details:")
        print("Doctor ID:", doctor.id)
        print("Doctor Code:", doctor.doctor_code)
        print("Patient ID:", patient.id)
        print("Patient Code:", patient.patient_code)
        print("Hospital ID:", doctor.hospital_id)

        permission = db.query(PatientAccess).filter(
            PatientAccess.doctor_id == doctor.id,
            PatientAccess.patient_id == patient.id
        ).first()

        if permission and permission.is_active:
            print("\nActive permission already exists.")
            return

        confirmation = input(
            "\nGrant this doctor access? Type YES to confirm: "
        )

        if confirmation != "YES":
            print("Operation cancelled.")
            return

        if permission:
            permission.is_active = True
            permission.granted_by_doctor_id = doctor.id
            action = "PATIENT_ACCESS_REACTIVATED"

        else:
            permission = PatientAccess(
                doctor_id=doctor.id,
                patient_id=patient.id,
                is_active=True,
                granted_by_doctor_id=doctor.id
            )

            db.add(permission)
            action = "PATIENT_ACCESS_GRANTED"

        db.add(
            AuditLog(
                user_id=str(doctor.id),
                patient_id=patient.id,
                action=action,
                resource_type="patient_access",
                resource_id=str(permission.id or "new"),
                status="SUCCESS",
                details=(
                    "Patient access granted through "
                    "controlled local provisioning utility."
                )
            )
        )

        db.commit()

        print("\nSUCCESS: Patient access granted.")
        print("Doctor ID:", doctor.id)
        print("Patient ID:", patient.id)

    except ValueError:
        db.rollback()
        print("ERROR: IDs must be numeric.")

    except Exception as exc:
        db.rollback()
        print("ERROR:", str(exc))

    finally:
        db.close()


if __name__ == "__main__":
    grant_patient_access()