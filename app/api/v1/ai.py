from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Literal

from app.models import Doctor
from app.security.dependencies import get_authenticated_doctor

from app.services.ollama_service import (
    check_ollama,
    generate_response
)

router = APIRouter(
    prefix="/ai",
    tags=["AI Intelligence"]
)


class ChatRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=1,
        max_length=5000
    )
    model_type: Literal["fast", "advanced"] = "fast"


class ChatResponse(BaseModel):
    model: str
    response: str


@router.get("/health")
async def ai_health():
    try:
        result = await check_ollama()

        return {
            "application": "MarsAI HealthOS",
            "ai_status": "online",
            "ollama": result
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI service unavailable"
        )


@router.post(
    "/chat",
    response_model=ChatResponse
)
async def ai_chat(
    request: ChatRequest,
    doctor: Doctor = Depends(get_authenticated_doctor)
):
    try:
        result = await generate_response(
            prompt=request.prompt,
            model_type=request.model_type
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI generation failed"
        )

