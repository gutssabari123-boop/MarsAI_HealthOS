from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    status
)

from sqlalchemy.orm import Session

import httpx

from app.database.connection import get_db

from app.models import (
    Patient,
    ClinicalRecord,
    Doctor,
    AuditLog
)

from app.schemas.clinical_intelligence import (
    ClinicalSummaryResponse
)

from app.services.clinical_intelligence_service import (
    generate_clinical_summary
)

from app.security.dependencies import (
    get_authenticated_doctor,
    require_patient_access
)


router = APIRouter(
    prefix="/clinical-intelligence",
    tags=["AI Clinical Intelligence"]
)


@router.post(
    "/patient/{patient_id}/summary",
    response_model=ClinicalSummaryResponse
)
async def generate_patient_summary(
    patient_id: int,
    request: Request,
    db: Session = Depends(get_db),
    doctor: Doctor = Depends(get_authenticated_doctor)
):
    # Verify doctor and explicit patient permission
    patient = require_patient_access(
        db,
        doctor,
        patient_id,
        request
    )

    # Retrieve only the authorized patient's records
    clinical_records = (
        db.query(ClinicalRecord)
        .filter(
            ClinicalRecord.patient_id == patient.id
        )
        .order_by(ClinicalRecord.created_at.asc())
        .all()
    )

    try:
        result = await generate_clinical_summary(
            patient,
            clinical_records
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to connect to local Ollama service"
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Clinical summary generation failed"
        )

    audit = AuditLog(
        user_id=str(doctor.id),
        patient_id=patient.id,
        action="AI_CLINICAL_SUMMARY_GENERATED",
        resource_type="clinical_intelligence",
        resource_id=str(patient.id),
        status="SUCCESS",
        details=(
            "AI clinical summary generated using authorized "
            "patient clinical records."
        ),
        ip_address=(
            request.client.host
            if request.client
            else None
        )
    )

    try:
        db.add(audit)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Summary generated, but audit logging failed. Review audit storage before relying on this operation."
        )

    return {
        "patient_id": patient.id,
        "patient_code": patient.patient_code,
        "patient_name": patient.full_name,
        "records_analyzed": len(clinical_records),
        "summary": result["summary"],
        "model": result["model"],
        "disclaimer": (
            "AI-generated documentation support only. "
            "Not a medical diagnosis or treatment recommendation. "
            "A qualified doctor must review the information."
        ),
        "generated_at": datetime.now(timezone.utc)
    }
