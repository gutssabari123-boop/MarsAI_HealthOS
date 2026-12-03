from pydantic import BaseModel, Field, ConfigDict


class PatientChatRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=3000
    )


class PatientChatResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    patient_id: int
    patient_code: str
    question: str
    answer: str
    source_records: list[str]
    model: str
    disclaimer: str
