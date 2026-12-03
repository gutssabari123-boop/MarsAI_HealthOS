from app.services.ollama_service import generate_response


async def clinical_summary_agent(state):

    patient_data = state.get("patient_data")

    if not patient_data:
        raise ValueError("Patient data is missing")

    prompt = f"""
You are the Clinical Documentation Assistant
for MarsAI HealthOS.

Your responsibility is to summarize supplied
patient records accurately.

PATIENT INFORMATION:
{patient_data}

TASK:

Generate a structured clinical documentation summary.

Use these sections:

1. Patient Overview
2. Available Medical History
3. Clinical Record Observations
4. Important Documented Findings
5. Missing or Incomplete Documentation
6. Items Requiring Clinician Review

STRICT CLINICAL ACCURACY RULES:

1. Use ONLY information explicitly provided.
2. Never invent patient information.
3. Never assume age, gender, symptoms, or medical history.
4. Never generate new diagnoses.
5. Never suggest possible diseases.
6. Never recommend medications or treatments.
7. Never interpret missing information as normal findings.
8. Clearly distinguish documented findings from missing information.
9. If information is unavailable, write "Not documented".
10. Do not repeat unsupported information.
11. Do not convert assumptions into clinical facts.
12. Keep the summary concise and professional.

IMPORTANT:

This is a clinical documentation support system.
It does not replace professional medical judgment.

A qualified clinician must review the summary.

Generate the summary now.
"""

    result = await generate_response(
        prompt=prompt,
        model_type="fast"
    )

    return {
        "clinical_summary": result["response"],
        "final_status": "clinical_summary_completed"
    }