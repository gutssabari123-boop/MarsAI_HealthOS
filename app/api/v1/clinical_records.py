from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.models import (
    ClinicalRecord,
    Patient,
    Doctor,
    AuditLog,
    PatientAccess
)

from app.schemas.clinical_record import (
    ClinicalRecordCreate,
    ClinicalRecordUpdate,
    ClinicalRecordResponse
)

from app.security.dependencies import (
    get_authenticated_doctor,
    require_patient_access,
    write_audit_log
)


router = APIRouter(
    prefix="/clinical-records",
    tags=["Clinical Records Management"]
)


def write_clinical_audit(
    db: Session,
    doctor_id: int,
    patient_id: int,
    record_id: int,
    action: str,
    request: Request
):
    audit = AuditLog(
        user_id=str(doctor_id),
        patient_id=patient_id,
        action=action,
        resource_type="clinical_record",
        resource_id=str(record_id),
        status="SUCCESS",
        details="Clinical record operation completed.",
        ip_address=request.client.host if request.client else None
    )

    db.add(audit)
    db.commit()


# CREATE CLINICAL RECORD
@router.post(
    "/",
    response_model=ClinicalRecordResponse,
    status_code=status.HTTP_201_CREATED
)
def create_clinical_record(
    request_data: ClinicalRecordCreate,
    request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor)
):
    if request_data.doctor_id != doctor.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot create records under another doctor's identity"
        )

    require_patient_access(
        db,
        doctor,
        request_data.patient_id,
        request
    )

    existing_record = db.query(ClinicalRecord).filter(
        ClinicalRecord.record_code == request_data.record_code
    ).first()

    if existing_record:
        raise HTTPException(
            status_code=409,
            detail="Clinical record code already exists"
        )

    record = ClinicalRecord(
        **request_data.model_dump()
    )

    try:
        db.add(record)
        db.flush()

        record_id = record.id
        patient_id = record.patient_id

        db.commit()
        db.refresh(record)

        write_clinical_audit(
            db,
            doctor.id,
            patient_id,
            record_id,
            "CLINICAL_RECORD_CREATED",
            request
        )

        return record

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create clinical record"
        )


# GET ALL RECORDS BELONGING TO AUTHORIZED PATIENTS
@router.get(
    "/",
    response_model=list[ClinicalRecordResponse]
)
def get_all_clinical_records(
    request: Request,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor)
):
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Invalid pagination parameters"
        )

    records = (
        db.query(ClinicalRecord)
        .join(
            Patient,
            Patient.id == ClinicalRecord.patient_id
        )
        .join(
            PatientAccess,
            PatientAccess.patient_id == Patient.id
        )
        .filter(
            PatientAccess.doctor_id == doctor.id,
            PatientAccess.is_active.is_(True),
            Patient.hospital_id == doctor.hospital_id
        )
        .order_by(ClinicalRecord.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    write_audit_log(
        db=db,
        doctor_id=doctor.id,
        patient_id=None,
        action="CLINICAL_RECORD_LIST_ACCESSED",
        status_value="SUCCESS",
        details="Authorized clinical record list accessed.",
        request=request
    )

    return records


# GET RECORDS BY PATIENT
@router.get(
    "/patient/{patient_id}",
    response_model=list[ClinicalRecordResponse]
)
def get_patient_clinical_records(
    patient_id: int,
    request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor)
):
    require_patient_access(
        db,
        doctor,
        patient_id,
        request
    )

    records = (
        db.query(ClinicalRecord)
        .filter(
            ClinicalRecord.patient_id == patient_id
        )
        .order_by(ClinicalRecord.id.desc())
        .all()
    )

    write_audit_log(
        db=db,
        doctor_id=doctor.id,
        patient_id=patient_id,
        action="CLINICAL_RECORDS_ACCESSED",
        status_value="SUCCESS",
        details="Patient clinical records retrieved.",
        request=request
    )

    return records


# GET INDIVIDUAL CLINICAL RECORD
@router.get(
    "/{record_id}",
    response_model=ClinicalRecordResponse
)
def get_clinical_record(
    record_id: int,
    request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor)
):
    record = db.query(ClinicalRecord).filter(
        ClinicalRecord.id == record_id
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Clinical record not found"
        )

    require_patient_access(
        db,
        doctor,
        record.patient_id,
        request
    )

    write_clinical_audit(
        db,
        doctor.id,
        record.patient_id,
        record.id,
        "CLINICAL_RECORD_ACCESSED",
        request
    )

    return record


# UPDATE CLINICAL RECORD
@router.put(
    "/{record_id}",
    response_model=ClinicalRecordResponse
)
def update_clinical_record(
    record_id: int,
    request_data: ClinicalRecordUpdate,
    request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor)
):
    record = db.query(ClinicalRecord).filter(
        ClinicalRecord.id == record_id
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Clinical record not found"
        )

    require_patient_access(
        db,
        doctor,
        record.patient_id,
        request
    )

    update_data = request_data.model_dump(
        exclude_unset=True
    )

    if "doctor_id" in update_data:
        raise HTTPException(
            status_code=400,
            detail="Original record author cannot be changed"
        )

    if not update_data:
        return record

    for field, value in update_data.items():
        setattr(record, field, value)

    try:
        db.commit()
        db.refresh(record)

        write_clinical_audit(
            db,
            doctor.id,
            record.patient_id,
            record.id,
            "CLINICAL_RECORD_UPDATED",
            request
        )

        return record

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update clinical record"
        )


# DELETE CLINICAL RECORD
# Medical history must be preserved.
@router.delete(
    "/{record_id}",
    status_code=status.HTTP_409_CONFLICT
)
def delete_clinical_record(
    record_id: int,
    request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor)
):
    record = db.query(ClinicalRecord).filter(
        ClinicalRecord.id == record_id
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Clinical record not found"
        )

    require_patient_access(
        db,
        doctor,
        record.patient_id,
        request
    )

    write_clinical_audit(
        db,
        doctor.id,
        record.patient_id,
        record.id,
        "CLINICAL_RECORD_DELETE_BLOCKED",
        request
    )

    raise HTTPException(
        status_code=409,
        detail="Physical deletion of clinical history is disabled. Use an approved amendment or cancellation workflow."
    )
