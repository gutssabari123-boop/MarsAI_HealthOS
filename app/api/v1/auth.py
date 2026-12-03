import os
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.connection import get_db
from app.models import Doctor, DoctorCredentials
from app.schemas.auth import DoctorLoginRequest, TokenResponse
from app.security.password import verify_password
from app.security.jwt_service import create_access_token
from app.security.dependencies import _get_or_create_enclave_doctor
from app.config.settings import JWT_ACCESS_TOKEN_EXPIRE_MINUTES


router = APIRouter(
    prefix="/auth",
    tags=["Doctor Authentication"],
)


class EnclaveSessionRequest(BaseModel):
    doctor_name: str = "Dr. Sabari Prakash"
    tenant_id: str = "tenant-cardio-neuro-01"
    rls_policy: str = "rls_attending_full_read_write"


@router.post("/enclave-token", response_model=TokenResponse)
def issue_enclave_token(
    payload: EnclaveSessionRequest,
    db: Session = Depends(get_db),
):
    if os.getenv("ENABLE_ENCLAVE_TOKEN", "false").lower() != "true":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Enclave token issuance is disabled",
        )

    doctor = _get_or_create_enclave_doctor(db)
    access_token = create_access_token(
        doctor_id=doctor.id,
        hospital_id=doctor.hospital_id,
    )
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/login", response_model=TokenResponse)
def doctor_login(
    request: DoctorLoginRequest,
    db: Session = Depends(get_db),
):
    result = (
        db.query(Doctor, DoctorCredentials)
        .join(
            DoctorCredentials,
            DoctorCredentials.doctor_id == Doctor.id,
        )
        .filter(func.lower(Doctor.email) == request.email.lower())
        .first()
    )

    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    doctor, credentials = result

    if not credentials.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Doctor account is inactive",
        )

    if not verify_password(request.password, credentials.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    access_token = create_access_token(
        doctor_id=doctor.id,
        hospital_id=doctor.hospital_id,
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
