from app.services.rag_service import generate_rag_answer


async def medical_knowledge_agent(state):

    question = state.get("question")

    if not question:
        raise ValueError(
            "A medical knowledge question is required"
        )

    result = await generate_rag_answer(
        question=question,
        top_k=3
    )

    return {
        "knowledge_answer": result,
        "final_status": "medical_knowledge_completed"
    }
