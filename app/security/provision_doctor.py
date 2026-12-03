import os
from datetime import date

from app.database.connection import SessionLocal, create_database_tables
from app.models import Doctor, DoctorCredentials, Hospital, Patient, PatientAccess
from app.security.password import hash_password


def provision_default_clinician() -> None:
    create_database_tables()
    email = os.getenv("DEFAULT_DOCTOR_EMAIL", "sabari@marsaihealth.io")
    password = os.getenv("DEFAULT_DOCTOR_PASSWORD", "MarsAI@2026!")

    db = SessionLocal()
    try:
        hospital = (
            db.query(Hospital)
            .filter_by(registration_number="HOSP-MARSAI-001")
            .first()
        )
        if not hospital:
            hospital = Hospital(
                name="MarsAI General Hospital",
                registration_number="HOSP-MARSAI-001",
                city="Bengaluru",
                state="Karnataka",
            )
            db.add(hospital)
            db.flush()

        doctor = db.query(Doctor).filter_by(email=email).first()
        if not doctor:
            doctor = Doctor(
                doctor_code="DOC-001",
                full_name="Dr. Sabari Prakash",
                specialization="Internal Medicine",
                license_number="KMC-2026-001",
                email=email,
                hospital_id=hospital.id,
            )
            db.add(doctor)
            db.flush()

        creds = db.query(DoctorCredentials).filter_by(doctor_id=doctor.id).first()
        if not creds:
            db.add(
                DoctorCredentials(
                    doctor_id=doctor.id,
                    password_hash=hash_password(password),
                    is_active=True,
                )
            )

        patient = db.query(Patient).filter_by(patient_code="PAT-001").first()
        if not patient:
            patient = Patient(
                patient_code="PAT-001",
                full_name="Aarav Nair",
                date_of_birth=date(1988, 5, 14),
                gender="Male",
                blood_group="O+",
                hospital_id=hospital.id,
                primary_doctor_id=doctor.id,
            )
            db.add(patient)
            db.flush()

        access = (
            db.query(PatientAccess)
            .filter_by(doctor_id=doctor.id, patient_id=patient.id)
            .first()
        )
        if not access:
            db.add(
                PatientAccess(
                    doctor_id=doctor.id,
                    patient_id=patient.id,
                    is_active=True,
                    granted_by_doctor_id=doctor.id,
                )
            )

        db.commit()
        print(f"Provisioned Doctor ID={doctor.id} ({doctor.email}) and Patient ID={patient.id}")
    finally:
        db.close()


if __name__ == "__main__":
    provision_default_clinician()
