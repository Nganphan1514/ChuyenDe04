"""API v1 routers package."""
from fastapi import APIRouter

from backend.app.api.v1.auth import router as auth_router
from backend.app.api.v1.drivers import router as drivers_router
from backend.app.api.v1.incidents import router as incidents_router
from backend.app.api.v1.notifications import router as notifications_router
from backend.app.api.v1.schedules import router as schedules_router
from backend.app.api.v1.vehicles import router as vehicles_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(drivers_router)
api_router.include_router(vehicles_router)
api_router.include_router(schedules_router)
api_router.include_router(incidents_router)
api_router.include_router(notifications_router)
