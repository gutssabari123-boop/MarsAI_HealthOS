from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ClinicalRecordCreate(BaseModel):

    record_code: str = Field(
        min_length=3,
        max_length=50
    )

    patient_id: int = Field(gt=0)

    doctor_id: int = Field(gt=0)

    record_type: str = Field(
        min_length=2,
        max_length=100
    )

    chief_complaint: str | None = None

    clinical_notes: str | None = None

    diagnosis: str | None = None

    treatment_plan: str | None = None

    record_status: str = "active"

    @field_validator("record_status")
    @classmethod
    def validate_status(cls, value):
        allowed = [
            "active",
            "completed",
            "amended",
            "cancelled"
        ]

        value = value.strip().lower()

        if value not in allowed:
            raise ValueError(
                f"Status must be one of: {allowed}"
            )

        return value


class ClinicalRecordUpdate(BaseModel):

    doctor_id: int | None = Field(
        default=None,
        gt=0
    )

    record_type: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    chief_complaint: str | None = None

    clinical_notes: str | None = None

    diagnosis: str | None = None

    treatment_plan: str | None = None

    record_status: str | None = None

    @field_validator("record_status")
    @classmethod
    def validate_status(cls, value):

        if value is None:
            return value

        allowed = [
            "active",
            "completed",
            "amended",
            "cancelled"
        ]

        value = value.strip().lower()

        if value not in allowed:
            raise ValueError(
                f"Status must be one of: {allowed}"
            )

        return value


class ClinicalRecordResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    record_code: str

    patient_id: int

    doctor_id: int

    record_type: str

    chief_complaint: str | None

    clinical_notes: str | None

    diagnosis: str | None

    treatment_plan: str | None

    record_status: str

    created_at: datetime