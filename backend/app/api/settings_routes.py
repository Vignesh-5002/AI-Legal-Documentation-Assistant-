from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from app.config import settings
from app.database import db_manager
from app.core.strategy import ai_strategy_context

router = APIRouter(prefix="/api/settings", tags=["Settings"])

class SettingsUpdateRequest(BaseModel):
    postgres_password: Optional[str] = None
    postgres_db: Optional[str] = None
    gemini_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    active_strategy: Optional[str] = None

@router.get("/status")
def get_system_status():
    """Returns database connection status and AI strategy readiness."""
    return {
        "database": {
            "is_postgres": db_manager.is_postgres,
            "status": db_manager.connection_status,
            "error": db_manager.error_message,
            "host": settings.POSTGRES_HOST,
            "port": settings.POSTGRES_PORT,
            "user": settings.POSTGRES_USER,
            "db_name": settings.POSTGRES_DB
        },
        "ai": {
            "active_strategy": ai_strategy_context.current_strategy.strategy_name,
            "provider": ai_strategy_context.current_strategy.provider,
            "has_gemini_key": bool(settings.GEMINI_API_KEY),
            "has_openai_key": bool(settings.OPENAI_API_KEY),
            "available_strategies": ai_strategy_context.list_strategies()
        }
    }

@router.post("/update")
def update_settings(req: SettingsUpdateRequest):
    """Updates runtime credentials and re-evaluates database connection."""
    if req.postgres_password is not None:
        settings.POSTGRES_PASSWORD = req.postgres_password.strip()
    if req.postgres_db is not None:
        settings.POSTGRES_DB = req.postgres_db.strip()

    if req.gemini_api_key is not None:
        key = req.gemini_api_key.strip()
        settings.GEMINI_API_KEY = key
        if key:
            ai_strategy_context.set_strategy("gemini")

    if req.openai_api_key is not None:
        key = req.openai_api_key.strip()
        settings.OPENAI_API_KEY = key
        if key:
            ai_strategy_context.set_strategy("openai")

    if req.active_strategy:
        ai_strategy_context.set_strategy(req.active_strategy)

    # Trigger database reconnect if password changed
    reconnect_result = db_manager.reconnect()

    return {
        "success": True,
        "message": "Configuration updated successfully.",
        "database": reconnect_result,
        "active_strategy": ai_strategy_context.current_strategy.strategy_name
    }
