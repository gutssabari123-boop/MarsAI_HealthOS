from app.services.ollama_service import generate_response


async def generate_clinical_summary(patient, clinical_records):

    if not clinical_records:
        return {
            "summary": "No clinical records are available for this patient.",
            "model": "none"
        }

    source_sections = []
    ai_context = []
    missing_documentation = []

    for record in clinical_records:

        record_date = (
            record.created_at.isoformat()
            if record.created_at
            else "Not available"
        )

        fields = {
            "Chief Complaint": record.chief_complaint,
            "Clinical Notes": record.clinical_notes,
            "Diagnosis": record.diagnosis,
            "Treatment Plan": record.treatment_plan,
        }

        section = [
            f"Record Code: {record.record_code}",
            f"Record Type: {record.record_type}",
            f"Record Date: {record_date}",
            f"Record Status: {record.record_status}",
        ]

        for field_name, value in fields.items():

            if value and value.strip():
                section.append(
                    f"{field_name}: {value.strip()}"
                )
            else:
                section.append(
                    f"{field_name}: Not documented"
                )

                missing_documentation.append(
                    f"{record.record_code} - {field_name}"
                )

        source_text = "\n".join(section)

        source_sections.append(source_text)
        ai_context.append(source_text)

    prompt = f"""
You are MarsAI HealthOS, an AI clinical documentation assistant.

Generate a short overview using ONLY the supplied information.

PATIENT:
{patient.patient_code}

SOURCE RECORDS:
{chr(10).join(ai_context)}

RULES:
1. Do not invent clinical information.
2. Do not omit populated clinical fields from the source.
3. Do not provide diagnoses or treatment recommendations.
4. Do not interpret missing information as a negative finding.
5. Identify this as an AI-generated overview requiring doctor review.
6. Keep the overview concise.
"""

    result = await generate_response(
        prompt=prompt,
        model_type="fast"
    )

    ai_overview = result["response"]

    summary = f"""
PATIENT OVERVIEW

Patient Code: {patient.patient_code}
Patient Name: {patient.full_name}
Date of Birth: {patient.date_of_birth}
Gender: {patient.gender}

AI-GENERATED OVERVIEW
(Requires clinician verification)

{ai_overview}

SOURCE-VERIFIED CLINICAL RECORD DETAILS

{chr(10).join(source_sections)}

MISSING DOCUMENTATION

"""

    if missing_documentation:
        summary += "\n".join(
            f"- {item}" for item in missing_documentation
        )
    else:
        summary += "No missing fields identified."

    summary += """

CLINICIAN REVIEW REQUIRED

All AI-generated content must be reviewed by a qualified doctor
before clinical use.

SOURCE OF TRUTH:
Authorized patient clinical records retrieved from the
MarsAI HealthOS database.

This output is documentation assistance only.
It is not a medical diagnosis or treatment order.
"""

    return {
        "summary": summary,
        "model": result["model"]
    }
