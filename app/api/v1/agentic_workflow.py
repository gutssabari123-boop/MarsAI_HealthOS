from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.agentic_workflow import AgenticWorkflowRequest
from app.agents.supervisor import execute_healthos_workflow

from app.security.dependencies import (
    get_authenticated_doctor,
    require_patient_access
)

router = APIRouter(
    prefix="/agentic",
    tags=["Multi-Agent Healthcare Intelligence"]
)


@router.get("/health")
async def agentic_health():

    return {
        "status": "healthy",
        "service": "MarsAI Multi-Agent Intelligence",
        "framework": "LangGraph",
        "agents": [
            "Supervisor Agent",
            "Patient Retrieval Agent",
            "Clinical Summary Agent",
            "Medical Knowledge Agent",
            "Care Coordination Agent"
        ]
    }


@router.post("/workflow")
async def execute_workflow(
    request_data: AgenticWorkflowRequest,
    request: Request,
    db: Session = Depends(get_db),
    doctor=Depends(get_authenticated_doctor)
):

    patient_id = request_data.patient_id

    if request_data.task_type in [
        "patient_lookup",
        "clinical_summary",
        "care_coordination",
        "full_workflow"
    ]:

        if patient_id is None:
            raise HTTPException(
                status_code=400,
                detail="Patient ID is required for this workflow"
            )

        require_patient_access(
            db,
            doctor,
            patient_id,
            request
        )

    if request_data.task_type == "knowledge_qa":

        if not request_data.question:
            raise HTTPException(
                status_code=400,
                detail="Question is required for knowledge QA"
            )

    try:

        result = await execute_healthos_workflow(
            task_type=request_data.task_type,
            patient_id=patient_id,
            question=request_data.question,
            doctor_id=doctor.id
        )

        return {
            "status": "success",
            "workflow": request_data.task_type,
            "result": result,
            "disclaimer": (
                "AI-generated documentation and coordination "
                "support. Qualified clinician review is required "
                "before patient-care decisions."
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Multi-agent workflow execution failed"
        )

