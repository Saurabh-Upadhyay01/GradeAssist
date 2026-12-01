import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
DEFAULT_GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()

_default_db = "sqlite:////tmp/gradeassist.db" if IS_VERCEL else f"sqlite:///{BASE_DIR / 'gradeassist.db'}"
DATABASE_URL = os.getenv("DATABASE_URL", _default_db).strip()

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,*").split(",")
    if origin.strip()
]

def get_available_models():
    """Fetch active chat models available on this Groq account."""
    if not GROQ_API_KEY:
        return [
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b",
            "openai/gpt-oss-20b",
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant"
        ]
    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        all_models = [m.id for m in client.models.list().data]
        # Filter for text chat models (exclude audio, embeddings, guard models)
        chat_models = [
            m for m in all_models 
            if not any(skip in m.lower() for skip in ["whisper", "guard", "orpheus", "safeguard"])
        ]
        return chat_models if chat_models else all_models
    except Exception:
        return [
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b",
            "openai/gpt-oss-20b"
        ]

AVAILABLE_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b"
]

MAX_FILE_SIZE = 15 * 1024 * 1024  # 15 MB
UPLOAD_DIR = Path("/tmp/uploads") if IS_VERCEL else (BASE_DIR / "uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
