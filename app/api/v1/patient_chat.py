import httpx

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import ClinicalRecord, AuditLog
from app.schemas.patient_chat import (
    PatientChatRequest,
    PatientChatResponse
)
from app.security.dependencies import (
    get_authenticated_doctor,
    require_patient_access
)
from app.services.patient_chat_service import (
    generate_patient_chat_response
)

router = APIRouter(
    prefix="/patient-chat",
    tags=["Patient-Specific Conversational AI"]
)


@router.post(
    "/{patient_id}/ask",
    response_model=PatientChatResponse
)
async def ask_patient_question(
    patient_id: int,
    request_data: PatientChatRequest,
    request: Request,
    db: Session = Depends(get_db),
    doctor=Depends(get_authenticated_doctor)
):

    patient = require_patient_access(
        db,
        doctor,
        patient_id,
        request
    )

    clinical_records = (
        db.query(ClinicalRecord)
        .filter(ClinicalRecord.patient_id == patient.id)
        .order_by(ClinicalRecord.created_at.asc())
        .all()
    )

    try:

        result = await generate_patient_chat_response(
            patient,
            clinical_records,
            request_data.question
        )

    except httpx.HTTPError:

        raise HTTPException(
            status_code=503,
            detail="Clinical AI service is currently unavailable."
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Unable to process the patient-specific question."
        )

    try:

        audit = AuditLog(
            user_id=str(doctor.id),
            patient_id=patient.id,
            action="PATIENT_AI_CHAT",
            resource_type="patient_chat",
            resource_id=str(patient.id),
            status="SUCCESS",
            details="Patient-specific AI question processed.",
            ip_address=(
                request.client.host
                if request.client else None
            )
        )

        db.add(audit)
        db.commit()

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to record the AI interaction audit."
        )

    return PatientChatResponse(
        patient_id=patient.id,
        patient_code=patient.patient_code,
        question=request_data.question,
        answer=result["answer"],
        source_records=result["source_records"],
        model=result["model"],
        disclaimer=(
            "AI-generated clinical information requires "
            "verification and approval by a qualified clinician."
        )
    )
