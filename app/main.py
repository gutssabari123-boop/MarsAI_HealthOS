from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.rls_middleware import ZeroTrustRlsMiddleware
from app.api.v1.agentic_workflow import router as agentic_workflow_router
from app.api.v1.ai import router as ai_router
from app.api.v1.auth import router as auth_router
from app.api.v1.patients import router as patients_router
from app.api.v1.patient_chat import router as patient_chat_router
from app.api.v1.clinical_records import router as clinical_records_router
from app.api.v1.clinical_intelligence import router as clinical_intelligence_router
from app.api.v1.medical_knowledge import router as medical_knowledge_router

app = FastAPI(
    title="MarsAI HealthOS",
    description="AI-Powered Healthcare Intelligence Platform",
    version="1.0.0",
)

app.add_middleware(ZeroTrustRlsMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "application": "MarsAI HealthOS",
        "message": "Welcome to MarsAI HealthOS",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "application": "MarsAI HealthOS",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


app.include_router(auth_router, prefix="/api/v1")
app.include_router(ai_router, prefix="/api/v1")
app.include_router(patients_router, prefix="/api/v1")
app.include_router(patient_chat_router, prefix="/api/v1")
app.include_router(clinical_records_router, prefix="/api/v1")
app.include_router(clinical_intelligence_router, prefix="/api/v1")
app.include_router(medical_knowledge_router, prefix="/api/v1")
app.include_router(agentic_workflow_router, prefix="/api/v1")
