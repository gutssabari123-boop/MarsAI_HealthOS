from app.services.ollama_service import generate_response


def build_verified_answer(patient, clinical_records):
    sections = [
        "PATIENT RECORD SUMMARY",
        f"Patient: {patient.full_name}",
        f"Patient Code: {patient.patient_code}",
        "",
        "DOCUMENTED INFORMATION:"
    ]

    for record in clinical_records:
        record_date = (
            record.created_at.isoformat()
            if record.created_at else "Not available"
        )

        sections.extend([
            "",
            f"Source Record: {record.record_code}",
            f"Record Type: {record.record_type or 'Not documented'}",
            f"Record Date: {record_date}",
            f"Record Status: {record.record_status or 'Not documented'}",
            f"Chief Complaint: {record.chief_complaint or 'Not documented'}",
            f"Clinical Notes: {record.clinical_notes or 'Not documented'}",
            f"Diagnosis: {record.diagnosis or 'Not documented'}",
            f"Treatment Plan: {record.treatment_plan or 'Not documented'}"
        ])

    sections.extend([
        "",
        "IMPORTANT:",
        "Fields marked Not documented are missing from the available records.",
        "Missing documentation does not mean that a condition or symptom is absent.",
        "No diagnosis or treatment recommendation has been generated.",
        "",
        "Source-verified information retrieved from MarsAI HealthOS."
    ])

    return "\n".join(sections)


async def generate_patient_chat_response(patient, clinical_records, question):

    if not clinical_records:
        return {
            "answer": "No clinical records are currently available for this patient.",
            "model": "none",
            "source_records": []
        }

    source_records = [
        record.record_code for record in clinical_records
    ]

    verified_answer = build_verified_answer(
        patient,
        clinical_records
    )

    context = []

    for record in clinical_records:
        record_date = (
            record.created_at.isoformat()
            if record.created_at else "Not available"
        )

        context.append(f"""
Source: {record.record_code}
Date: {record_date}
Record Type: {record.record_type or "Not documented"}
Record Status: {record.record_status or "Not documented"}
Chief Complaint: {record.chief_complaint or "Not documented"}
Clinical Notes: {record.clinical_notes or "Not documented"}
Diagnosis: {record.diagnosis or "Not documented"}
Treatment Plan: {record.treatment_plan or "Not documented"}
""")

    prompt = f"""
You are an electronic health record documentation assistant.
You are helping an authorized doctor review a patient's existing records.

This task is document retrieval and summarization, NOT medical advice.

PATIENT:
{patient.patient_code}

AVAILABLE RECORDS:
{chr(10).join(context)}

DOCTOR'S QUESTION:
{question}

INSTRUCTIONS:
- Answer the doctor's question directly.
- Use only the records provided in this prompt.
- State documented facts accurately.
- Identify fields that are not documented.
- Never invent patient details, diagnoses, medications or treatments.
- Do not make clinical recommendations.
- Cite source record codes.
- Do not refuse to summarize existing documentation.
- If the question cannot be answered from these records, explain what is missing.

Write a concise, factual response.
"""

    result = await generate_response(
        prompt=prompt,
        model_type="fast"
    )

    ai_answer = (result.get("response") or "").strip()

    refusal_indicators = [
        "i cannot provide medical advice",
        "i can't provide medical advice",
        "consult a qualified healthcare professional",
        "speak with a qualified healthcare professional",
        "i am not able to provide medical advice"
    ]

    is_refusal = (
        not ai_answer
        or any(
            phrase in ai_answer.lower()
            for phrase in refusal_indicators
        )
    )

    if is_refusal:
        answer = (
            "The AI model did not generate a useful record summary. "
            "The following information is extracted directly from "
            "the authorized patient records:\n\n"
            + verified_answer
        )
        model_name = result.get("model", "llama3.2:3b") + " (verified fallback)"
    else:
        answer = ai_answer + "\n\n" + verified_answer
        model_name = result.get("model", "unknown")

    return {
        "answer": answer,
        "model": model_name,
        "source_records": source_records
    }
