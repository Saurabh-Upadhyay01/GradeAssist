from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import CORS_ORIGINS
from backend.database.db import init_db

from backend.api.health import router as health_router
from backend.api.dashboard import router as dashboard_router
from backend.api.submissions import router as submissions_router
from backend.api.evaluations import router as evaluations_router
from backend.api.review import router as review_router
from backend.api.reports import router as reports_router

app = FastAPI(
    title="GradeAssist API",
    description="Backend API for GradeAssist AI-Powered Multi-Agent Grading and Feedback Co-Pilot",
    version="1.0.0"
)

# Enable CORS for React Frontend
allowed_origins = CORS_ORIGINS or ["*"]
allow_creds = "*" not in allowed_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=allow_creds,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup Database Initialization (also invoked immediately for serverless cold starts)
init_db()

@app.on_event("startup")
def on_startup():
    init_db()

# Mount API Routers
app.include_router(health_router)
app.include_router(dashboard_router)
app.include_router(submissions_router)
app.include_router(evaluations_router)
app.include_router(review_router)
app.include_router(reports_router)

@app.get("/")
def root():
    return {
        "message": "GradeAssist Multi-Agent AI API is live.",
        "docs_url": "/docs",
        "health_url": "/api/health"
    }
