"""API module initialization."""
from fastapi import APIRouter
from app.api import auth, users, platforms, sessions, generate, templates

api_router = APIRouter()

# Include all routers
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(platforms.router, prefix="/platforms", tags=["platforms"])
api_router.include_router(sessions.router, prefix="/sessions", tags=["sessions"])
api_router.include_router(generate.router, prefix="/generate", tags=["generate"])
api_router.include_router(templates.router, prefix="/templates", tags=["templates"])
