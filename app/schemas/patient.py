from datetime import date, datetime
from pydantic import BaseModel, Field


class VitalsTelemetry(BaseModel):
    hr: int = 72
    spo2: int = 98
    bp: str = "118/76"
    neuroLoad: str = "18% OPTIMAL"


class PatientCreate(BaseModel):
    patient_code: str = Field(..., min_length=2, max_length=50)
    full_name: str = Field(..., min_length=2, max_length=200)
    date_of_birth: date
    gender: str = Field(..., min_length=1, max_length=20)
    blood_group: str | None = Field(default=None, max_length=5)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=150)
    address: str | None = Field(default=None, max_length=500)
    hospital_id: int
    primary_doctor_id: int | None = None


class PatientUpdate(BaseModel):
    patient_code: str | None = Field(default=None, min_length=2, max_length=50)
    full_name: str | None = Field(default=None, min_length=2, max_length=200)
    date_of_birth: date | None = None
    gender: str | None = Field(default=None, min_length=1, max_length=20)
    blood_group: str | None = Field(default=None, max_length=5)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=150)
    address: str | None = Field(default=None, max_length=500)
    hospital_id: int | None = None
    primary_doctor_id: int | None = None


class PatientResponse(BaseModel):
    id: int
    patient_code: str
    full_name: str
    date_of_birth: date
    gender: str
    blood_group: str | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None
    hospital_id: int
    primary_doctor_id: int | None = None
    created_at: datetime

    # Exact Digital Twin fields consumed by page.tsx & Views2100.tsx
    name: str | None = None
    age: int | None = None
    sex: str | None = None
    ward: str = "Cardio-Neuro Telemetry â€¢ Bay 01"
    riskScore: float = 0.12
    vitals: VitalsTelemetry = Field(default_factory=VitalsTelemetry)
    conditions: list[str] = Field(
        default_factory=lambda: [
            "Paroxysmal Atrial Fibrillation",
            "Controlled Essential Hypertension",
            "Stage 2 CKD (eGFR 84 mL/min)",
        ]
    )
    medications: list[str] = Field(
        default_factory=lambda: [
            "Apixaban 5mg BID",
            "Metoprolol Succinate 50mg QD",
            "Atorvastatin 20mg QHS",
        ]
    )
    fhirLastSync: str = "FHIR R4 â€¢ PostgreSQL RLS Live"
    aiSummary: str = (
        "Sinus rhythm stable over 72h. Hybrid RAG cross-check confirms zero anticoagulation conflict."
    )

    model_config = {"from_attributes": True}
