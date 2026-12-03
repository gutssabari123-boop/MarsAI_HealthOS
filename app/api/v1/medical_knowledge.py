import httpx

from fastapi import APIRouter, Depends, HTTPException

from app.schemas.medical_knowledge import (
    DocumentIngestRequest,
    DocumentIngestResponse,
    RAGQuestionRequest,
    RAGAnswerResponse
)

from app.services.rag_service import (
    ingest_document,
    generate_rag_answer,
    get_collection_stats
)

from app.security.dependencies import get_authenticated_doctor


router = APIRouter(
    prefix="/medical-knowledge",
    tags=["Medical Knowledge RAG"]
)


@router.get("/health")
async def rag_health():

    try:

        stats = get_collection_stats()

        return {
            "status": "healthy",
            "service": "MarsAI Medical Knowledge RAG",
            **stats
        }

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="RAG service initialization failed"
        )


@router.post(
    "/ingest",
    response_model=DocumentIngestResponse
)
async def ingest_medical_document(
    request: DocumentIngestRequest,
    doctor=Depends(get_authenticated_doctor)
):

    try:

        result = await ingest_document(
            document_name=request.document_name,
            document_text=request.document_text
        )

        return result

    except httpx.HTTPError:

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to Ollama embedding service"
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Medical document ingestion failed"
        )


@router.post(
    "/ask",
    response_model=RAGAnswerResponse
)
async def ask_medical_knowledge(
    request: RAGQuestionRequest,
    doctor=Depends(get_authenticated_doctor)
):

    try:

        result = await generate_rag_answer(
            question=request.question,
            top_k=request.top_k
        )

        return result

    except httpx.HTTPError:

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to Ollama"
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="RAG answer generation failed"
        )
