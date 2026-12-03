async def care_coordination_agent(state):

    patient_data = state.get("patient_data", {})

    clinical_summary = state.get(
        "clinical_summary",
        ""
    )

    patient = patient_data.get("patient", {})

    patient_name = patient.get(
        "full_name",
        "Unknown"
    )

    tasks = [
        {
            "task": "Review available clinical documentation",
            "status": "pending",
            "assigned_to": "Clinical Team"
        },
        {
            "task": "Verify missing patient information",
            "status": "pending",
            "assigned_to": "Healthcare Staff"
        },
        {
            "task": "Review AI-generated clinical summary",
            "status": "pending",
            "assigned_to": "Qualified Clinician"
        }
    ]

    if state.get("knowledge_answer"):

        tasks.append({
            "task": "Review retrieved medical knowledge",
            "status": "pending",
            "assigned_to": "Qualified Clinician"
        })

    return {
        "care_coordination": {
            "patient_name": patient_name,
            "clinical_summary_available": bool(
                clinical_summary
            ),
            "tasks": tasks,
            "human_review_required": True
        },
        "final_status": "care_coordination_completed"
    }