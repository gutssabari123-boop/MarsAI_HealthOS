from typing import TypedDict, Any


class AgentState(TypedDict, total=False):

    task_type: str

    patient_id: int
    doctor_id: int

    question: str

    patient_data: dict[str, Any]

    clinical_summary: str

    knowledge_answer: dict[str, Any]

    care_coordination: dict[str, Any]

    final_status: str

    error: str
