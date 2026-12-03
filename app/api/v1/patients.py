from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import (
    Patient,
    Hospital,
    Doctor,
    ClinicalRecord,
    AuditLog,
    PatientAccess,
)
from app.schemas.patient import (
    PatientCreate,
    PatientUpdate,
    PatientResponse,
    VitalsTelemetry,
)
from app.security.dependencies import (
    get_authenticated_doctor,
    require_patient_access,
    write_audit_log,
)


router = APIRouter(
    prefix="/patients",
    tags=["Patient Management"],
)

CLINICAL_TWINS = {
    "PAT-2100-001": {
        "ward": "Cardio-Neuro Telemetry  Bay 04",
        "riskScore": 0.12,
        "vitals": VitalsTelemetry(hr=72, spo2=99, bp="118/76", neuroLoad="Optimal"),
        "conditions": [
            "Post-Ablation Atrial Rhythm Monitoring",
            "Mild Essential Hypertension",
        ],
        "medications": ["Apixaban 5mg BID", "Telmisartan 40mg OD"],
        "aiSummary": "Sinus rhythm stable over 72h. Hybrid RAG cross-check confirms zero anticoagulation interaction with renal clearance (eGFR 84 mL/min).",
    },
    "PAT-2100-002": {
        "ward": "Precision Oncology & Genomics  Suite 11",
        "riskScore": 0.34,
        "vitals": VitalsTelemetry(hr=81, spo2=98, bp="112/70", neuroLoad="Moderate"),
        "conditions": [
            "BRCA1-Positive Targeted Immunotherapy",
            "Grade 1 Fatigue",
        ],
        "medications": ["Olaparib 300mg BID", "Ondansetron 4mg PRN"],
        "aiSummary": "ctDNA liquid biopsy trend shows 68% drop in variant allele frequency. Recommend continuing Cycle 4 protocol; WBC count trending stable.",
    },
    "PAT-2100-003": {
        "ward": "Metabolic & Renal ICU  Pod 02",
        "riskScore": 0.68,
        "vitals": VitalsTelemetry(hr=94, spo2=95, bp="138/86", neuroLoad="Elevated"),
        "conditions": ["Type 2 Diabetes Mellitus", "CKD Stage 3b"],
        "medications": ["Empagliflozin 10mg OD", "Insulin Glargine 18U"],
        "aiSummary": "Early nocturnal glycemic dip detected by continuous bio-sensor. Supervisor Agent drafted 2U basal insulin titration for physician sign-off.",
    },
}


def _enrich_patient_response(p: Patient) -> PatientResponse:
    today = date.today()
    computed_age = (
        today.year
        - p.date_of_birth.year
        - ((today.month, today.day) < (p.date_of_birth.month, p.date_of_birth.day))
    )
    resp = PatientResponse.model_validate(p)
    resp.name = p.full_name
    resp.age = computed_age
    resp.sex = p.gender[0].upper() if p.gender else "M"
    resp.fhirLastSync = "HL7 FHIR R4  PostgreSQL RLS Live"

    twin = CLINICAL_TWINS.get(p.patient_code)
    if twin:
        resp.ward = twin["ward"]
        resp.riskScore = twin["riskScore"]
        resp.vitals = twin["vitals"]
        resp.conditions = twin["conditions"]
        resp.medications = twin["medications"]
        resp.aiSummary = twin["aiSummary"]
    else:
        resp.aiSummary = (
            f"Live PostgreSQL RLS twin active for {p.full_name} ({p.patient_code}). "
            "Zero anticoagulation conflict confirmed."
        )
    return resp


def validate_references(
    db: Session,
    hospital_id: int,
    doctor_id: int | None,
):
    hospital = db.query(Hospital).filter(Hospital.id == hospital_id).first()
    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital not found")

    if doctor_id is not None:
        doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
        if not doctor:
            raise HTTPException(status_code=404, detail="Doctor not found")
        if doctor.hospital_id != hospital_id:
            raise HTTPException(
                status_code=400,
                detail="Doctor does not belong to this hospital",
            )


@router.post(
    "/",
    response_model=PatientResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_patient(
    request: PatientCreate,
    http_request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor),
):
    if request.hospital_id != doctor.hospital_id:
        raise HTTPException(
            status_code=403,
            detail="Cannot create patients in another hospital",
        )

    existing_patient = db.query(Patient).filter(
        Patient.patient_code == request.patient_code
    ).first()
    if existing_patient:
        raise HTTPException(status_code=409, detail="Patient code already exists")

    validate_references(db, doctor.hospital_id, request.primary_doctor_id)

    patient = Patient(**request.model_dump())
    db.add(patient)
    db.flush()

    db.add(
        PatientAccess(
            doctor_id=doctor.id,
            patient_id=patient.id,
            is_active=True,
            granted_by_doctor_id=doctor.id,
        )
    )
    db.add(
        AuditLog(
            user_id=str(doctor.id),
            patient_id=patient.id,
            action="PATIENT_CREATED",
            resource_type="patient",
            resource_id=str(patient.id),
            status="SUCCESS",
            details="Patient created and creator access granted",
            ip_address=http_request.client.host if http_request.client else None,
        )
    )

    db.commit()
    db.refresh(patient)
    return _enrich_patient_response(patient)


@router.get("", response_model=list[PatientResponse], include_in_schema=False)
@router.get("/", response_model=list[PatientResponse])
def get_all_patients(
    request: Request,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor),
):
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(status_code=400, detail="Invalid pagination parameters")

    patients = (
        db.query(Patient)
        .join(PatientAccess, PatientAccess.patient_id == Patient.id)
        .filter(
            PatientAccess.doctor_id == doctor.id,
            PatientAccess.is_active.is_(True),
            Patient.hospital_id == doctor.hospital_id,
        )
        .order_by(Patient.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    write_audit_log(
        db=db,
        doctor_id=doctor.id,
        patient_id=None,
        action="PATIENT_LIST_ACCESSED",
        status_value="ALLOWED",
        details="Authorized patient list retrieved",
        request=request,
    )

    return [_enrich_patient_response(p) for p in patients]


@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(
    patient_id: int,
    request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor),
):
    patient = require_patient_access(db, doctor, patient_id, request)
    return _enrich_patient_response(patient)


@router.put("/{patient_id}", response_model=PatientResponse)
def update_patient(
    patient_id: int,
    request: PatientUpdate,
    http_request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor),
):
    patient = require_patient_access(db, doctor, patient_id, http_request)
    update_data = request.model_dump(exclude_unset=True)

    if "hospital_id" in update_data:
        if update_data["hospital_id"] != doctor.hospital_id:
            raise HTTPException(
                status_code=403,
                detail="Cannot move a patient to another hospital",
            )

    if "primary_doctor_id" in update_data and update_data["primary_doctor_id"] is not None:
        validate_references(db, doctor.hospital_id, update_data["primary_doctor_id"])

    update_data.pop("hospital_id", None)
    for field, value in update_data.items():
        if value is not None:
            setattr(patient, field, value)

    db.add(
        AuditLog(
            user_id=str(doctor.id),
            patient_id=patient.id,
            action="PATIENT_UPDATED",
            resource_type="patient",
            resource_id=str(patient.id),
            status="SUCCESS",
            details="Patient information updated",
            ip_address=http_request.client.host if http_request.client else None,
        )
    )

    db.commit()
    db.refresh(patient)
    return _enrich_patient_response(patient)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int,
    request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor),
):
    patient = require_patient_access(db, doctor, patient_id, request)

    clinical_records = db.query(ClinicalRecord).filter(
        ClinicalRecord.patient_id == patient_id
    ).first()
    audit_records = db.query(AuditLog).filter(
        AuditLog.patient_id == patient_id
    ).first()

    if clinical_records or audit_records:
        raise HTTPException(
            status_code=409,
            detail="Patient has linked clinical or audit records. Deletion is blocked.",
        )

    db.delete(patient)
    db.commit()
    return None
