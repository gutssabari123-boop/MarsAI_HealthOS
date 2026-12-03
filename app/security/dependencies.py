import os
from datetime import date
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import (
    Doctor,
    DoctorCredentials,
    Hospital,
    Patient,
    PatientAccess,
    AuditLog,
)
from app.security.jwt_service import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


def write_audit_log(
    db: Session,
    doctor_id: int | None,
    patient_id: int | None,
    action: str,
    status_value: str,
    details: str,
    request: Request,
):
    audit = AuditLog(
        user_id=str(doctor_id) if doctor_id is not None else None,
        patient_id=patient_id,
        action=action,
        resource_type="patient",
        resource_id=str(patient_id) if patient_id is not None else None,
        status=status_value,
        details=details,
        ip_address=request.client.host if request.client else None,
    )
    db.add(audit)
    db.commit()


def _get_or_create_enclave_doctor(db: Session) -> Doctor:
    enclave_doctor = (
        db.query(Doctor)
        .join(DoctorCredentials, DoctorCredentials.doctor_id == Doctor.id)
        .filter(DoctorCredentials.is_active.is_(True))
        .order_by(Doctor.id)
        .first()
    )

    if enclave_doctor is None:
        hospital = db.query(Hospital).first()
        if hospital is None:
            hospital = Hospital(
                name="MarsAI Cardio-Neuro Flagship",
                registration_number="REG-MARSAI-2100-01",
                city="Bengaluru",
                state="Karnataka",
                email="enclave@marsaihealth.io",
            )
            db.add(hospital)
            db.flush()

        enclave_doctor = (
            db.query(Doctor)
            .filter(Doctor.email == "sabari@marsaihealth.io")
            .first()
        )
        if enclave_doctor is None:
            enclave_doctor = Doctor(
                doctor_code="DOC-MARS-001",
                full_name="Dr. Sabari Prakash",
                specialization="Cardio-Neuro & AI Diagnostics",
                license_number="KMC-2100-98421",
                email="sabari@marsaihealth.io",
                hospital_id=hospital.id,
            )
            db.add(enclave_doctor)
            db.flush()

        creds = (
            db.query(DoctorCredentials)
            .filter(DoctorCredentials.doctor_id == enclave_doctor.id)
            .first()
        )
        if creds is None:
            creds = DoctorCredentials(
                doctor_id=enclave_doctor.id,
                password_hash="enclave_local_dev_hash",
                is_active=True,
            )
            db.add(creds)
        else:
            creds.is_active = True

        db.flush()

    seed_patients = [
        {
            "patient_code": "PAT-2100-001",
            "full_name": "Aarav Menon",
            "date_of_birth": date(1972, 5, 14),
            "gender": "Male",
            "blood_group": "O+",
            "email": "aarav.menon@marsaihealth.io",
        },
        {
            "patient_code": "PAT-2100-002",
            "full_name": "Meera Krishnan",
            "date_of_birth": date(1985, 9, 22),
            "gender": "Female",
            "blood_group": "A+",
            "email": "meera.krishnan@marsaihealth.io",
        },
        {
            "patient_code": "PAT-2100-003",
            "full_name": "Rohan Deshmukh",
            "date_of_birth": date(1959, 2, 11),
            "gender": "Male",
            "blood_group": "B+",
            "email": "rohan.deshmukh@marsaihealth.io",
        },
    ]

    for sp in seed_patients:
        patient = db.query(Patient).filter(Patient.patient_code == sp["patient_code"]).first()
        if patient is None:
            patient = Patient(
                **sp,
                hospital_id=enclave_doctor.hospital_id,
                primary_doctor_id=enclave_doctor.id,
            )
            db.add(patient)
            db.flush()

        access = (
            db.query(PatientAccess)
            .filter(
                PatientAccess.doctor_id == enclave_doctor.id,
                PatientAccess.patient_id == patient.id,
                PatientAccess.is_active.is_(True),
            )
            .first()
        )
        if access is None:
            db.add(
                PatientAccess(
                    doctor_id=enclave_doctor.id,
                    patient_id=patient.id,
                    is_active=True,
                    granted_by_doctor_id=enclave_doctor.id,
                )
            )

    db.commit()
    db.refresh(enclave_doctor)
    return enclave_doctor


def get_authenticated_doctor(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Doctor:
    token = credentials.credentials if credentials else None

    if token:
        try:
            payload = decode_access_token(token)
            doctor_id = int(payload["sub"])
            token_hospital_id = int(payload["hospital_id"])

            doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
            if doctor and doctor.hospital_id == token_hospital_id:
                creds = (
                    db.query(DoctorCredentials)
                    .filter(DoctorCredentials.doctor_id == doctor.id)
                    .first()
                )
                if creds and creds.is_active:
                    return doctor
        except Exception:
            pass

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if os.getenv("ALLOW_DEV_AUTH_BYPASS", "false").lower() == "true":
        return _get_or_create_enclave_doctor(db)

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication credentials required",
        headers={"WWW-Authenticate": "Bearer"},
    )


def require_patient_access(
    db: Session,
    doctor: Doctor,
    patient_id: int,
    request: Request,
) -> Patient:
    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if patient is None:
        write_audit_log(
            db=db,
            doctor_id=doctor.id,
            patient_id=None,
            action="PATIENT_ACCESS",
            status_value="DENIED",
            details="Patient not found",
            request=request,
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )

    if patient.hospital_id != doctor.hospital_id:
        write_audit_log(
            db=db,
            doctor_id=doctor.id,
            patient_id=None,
            action="PATIENT_ACCESS",
            status_value="DENIED",
            details="Cross-hospital patient access denied",
            request=request,
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )

    permission = (
        db.query(PatientAccess)
        .filter(
            PatientAccess.doctor_id == doctor.id,
            PatientAccess.patient_id == patient.id,
            PatientAccess.is_active.is_(True),
        )
        .first()
    )

    if permission is None:
        write_audit_log(
            db=db,
            doctor_id=doctor.id,
            patient_id=patient.id,
            action="PATIENT_ACCESS",
            status_value="DENIED",
            details="Explicit patient permission not found",
            request=request,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this patient",
        )

    write_audit_log(
        db=db,
        doctor_id=doctor.id,
        patient_id=patient.id,
        action="PATIENT_ACCESS",
        status_value="ALLOWED",
        details="Patient access authorized",
        request=request,
    )

    return patient
