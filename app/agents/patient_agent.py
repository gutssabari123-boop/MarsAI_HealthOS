from datetime import date, datetime

from sqlalchemy import inspect as sqlalchemy_inspect

from app.database.connection import SessionLocal
from app.models import Patient, ClinicalRecord


def serialize_model(obj):

    result = {}

    for column in sqlalchemy_inspect(obj).mapper.column_attrs:

        value = getattr(obj, column.key)

        if isinstance(value, (date, datetime)):
            value = value.isoformat()

        result[column.key] = value

    return result


async def patient_retrieval_agent(state):

    db = SessionLocal()

    try:

        patient_id = state.get("patient_id")

        if not patient_id:
            raise ValueError("Patient ID is required")

        patient = (
            db.query(Patient)
            .filter(Patient.id == patient_id)
            .first()
        )

        if not patient:
            raise ValueError("Patient not found")

        records = (
            db.query(ClinicalRecord)
            .filter(ClinicalRecord.patient_id == patient_id)
            .all()
        )

        patient_data = {
            "patient": serialize_model(patient),
            "clinical_records": [
                serialize_model(record)
                for record in records
            ],
            "records_count": len(records)
        }

        return {
            "patient_data": patient_data,
            "final_status": "patient_retrieval_completed"
        }

    finally:

        db.close()