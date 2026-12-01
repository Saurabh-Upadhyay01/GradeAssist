from fastapi import APIRouter
from backend.config import GROQ_API_KEY, DEFAULT_GROQ_MODEL, get_available_models

router = APIRouter(prefix="/api/health", tags=["Health"])

@router.get("")
def health_check():
    models = get_available_models()
    return {
        "status": "healthy",
        "app_name": "GradeAssist API",
        "version": "1.0.0",
        "groq_configured": bool(GROQ_API_KEY),
        "default_model": DEFAULT_GROQ_MODEL,
        "available_models": models,
        "demo_mode_available": True
    }
