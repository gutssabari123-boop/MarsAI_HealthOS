from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ClinicalSummaryResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    patient_id: int

    patient_code: str

    patient_name: str

    records_analyzed: int

    summary: str

    model: str

    disclaimer: str

    generated_at: datetime