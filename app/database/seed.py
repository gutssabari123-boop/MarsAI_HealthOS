from datetime import date

from app.database.connection import SessionLocal
from app.models import (
    Hospital,
    Doctor,
    Patient,
    ClinicalRecord,
    AuditLog
)


def seed_database():

    db = SessionLocal()

    try:
        hospital = db.query(Hospital).filter_by(
            registration_number="MARS-DEMO-HOSP-001"
        ).first()

        if not hospital:
            hospital = Hospital(
                name="MarsAI Demo Hospital",
                registration_number="MARS-DEMO-HOSP-001",
                address="Demo Healthcare Campus",
                city="Bengaluru",
                state="Karnataka",
                phone="9000000001",
                email="hospital@example.invalid"
            )

            db.add(hospital)
            db.flush()

        doctor = db.query(Doctor).filter_by(
            doctor_code="DOC-DEMO-001"
        ).first()

        if not doctor:
            doctor = Doctor(
                doctor_code="DOC-DEMO-001",
                full_name="Dr. Demo Kumar",
                specialization="General Medicine",
                license_number="MARS-DEMO-LIC-001",
                email="doctor@example.invalid",
                phone="9000000002",
                hospital_id=hospital.id
            )

            db.add(doctor)
            db.flush()

        patient = db.query(Patient).filter_by(
            patient_code="PAT-DEMO-001"
        ).first()

        if not patient:
            patient = Patient(
                patient_code="PAT-DEMO-001",
                full_name="Alex Demo",
                date_of_birth=date(1990, 5, 12),
                gender="Other",
                blood_group="O+",
                phone="9000000003",
                email="patient@example.invalid",
                address="Synthetic Demo Address",
                hospital_id=hospital.id,
                primary_doctor_id=doctor.id
            )

            db.add(patient)
            db.flush()

        record = db.query(ClinicalRecord).filter_by(
            record_code="REC-DEMO-001"
        ).first()

        if not record:
            record = ClinicalRecord(
                record_code="REC-DEMO-001",
                patient_id=patient.id,
                doctor_id=doctor.id,
                record_type="Initial Consultation",
                chief_complaint="Synthetic demo consultation",
                clinical_notes="Fictional data for software testing.",
                diagnosis=None,
                treatment_plan="Requires clinician review.",
                record_status="active"
            )

            db.add(record)
            db.flush()

        audit = db.query(AuditLog).filter_by(
            resource_id="REC-DEMO-001",
            action="DEMO_RECORD_CREATED"
        ).first()

        if not audit:
            audit = AuditLog(
                user_id="SYSTEM-DEMO",
                patient_id=patient.id,
                action="DEMO_RECORD_CREATED",
                resource_type="ClinicalRecord",
                resource_id="REC-DEMO-001",
                status="SUCCESS",
                details="Synthetic demo record created."
            )

            db.add(audit)

        db.commit()

        print("SUCCESS: Synthetic healthcare data created.")
        print("Hospital:", hospital.name)
        print("Doctor:", doctor.full_name)
        print("Patient:", patient.patient_code)
        print("Clinical Record:", record.record_code)
        print("Audit Log: Created or already exists.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()