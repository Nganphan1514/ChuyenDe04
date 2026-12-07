"""SleepAlert FastAPI Application Entrypoint."""
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.v1 import api_router
from backend.app.core.config import get_settings
from backend.app.core.database import check_database_connection
from backend.app.core.exceptions import register_exception_handlers
from backend.app.core.logging import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    settings.validate_production_secrets()
    configure_logging()

    app = FastAPI(
        title=settings.app_name,
        description="SleepAlert Edge-First Active Safety & Fleet Management API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    @app.get("/api/v1/health", tags=["Health"])
    async def health_check():
        db_ok = check_database_connection()
        return {
            "status": "ok" if db_ok else "degraded",
            "service": "sleepalert-api",
            "database": "connected" if db_ok else "disconnected",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    app.include_router(api_router)
    return app


app = create_app()
