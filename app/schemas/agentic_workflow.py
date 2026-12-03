from typing import Literal

from pydantic import BaseModel, Field


class AgenticWorkflowRequest(BaseModel):

    task_type: Literal[
        "patient_lookup",
        "clinical_summary",
        "knowledge_qa",
        "care_coordination",
        "full_workflow"
    ]

    patient_id: int | None = Field(
        default=None,
        ge=1
    )

    question: str | None = Field(
        default=None,
        min_length=5,
        max_length=2000
    )