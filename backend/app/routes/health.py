from fastapi import APIRouter
from backend.app.config import settings
from backend.app.db import check_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict:
    db_ok = check_db()
    return {
        "status": "ok" if db_ok else "degraded",
        "db": "ok" if db_ok else "error",
        "ai_configured": settings.ai_configured,
        "version": settings.app_version,
    }
