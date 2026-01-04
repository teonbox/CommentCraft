"""
API routes for the application.
"""
from fastapi import APIRouter

from app.api import auth, users, sessions, messages, generation, prompts

# Create main API router
api_router = APIRouter()

# Include all route modules
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(sessions.router)
api_router.include_router(messages.router)
api_router.include_router(generation.router)
api_router.include_router(prompts.router)

__all__ = ['api_router']
