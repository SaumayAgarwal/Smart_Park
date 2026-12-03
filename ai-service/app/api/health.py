from fastapi import APIRouter, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from app.config import settings

router = APIRouter()

@router.get("/health")
async def health_check():
    return {
        "status": "UP",
        "service": "smartpark-ai-service",
        "model": settings.LLM_MODEL,
        "modelVersion": settings.MODEL_VERSION,
        "systemPromptVersion": settings.SYSTEM_PROMPT_VERSION,
        "toolSchemaVersion": settings.TOOL_SCHEMA_VERSION,
        "retrieverVersion": settings.RETRIEVER_VERSION,
    }

@router.get("/metrics")
async def metrics_endpoint():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
