"""Platform management API routes."""
import logging
from typing import List
from fastapi import APIRouter, Depends
from app.models import Platform, User
from app.core.config import config
from app.api.dependencies import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/", response_model=List[Platform])
async def list_platforms(current_user: User = Depends(get_current_user)):
    """List all available platforms."""
    platforms = [
        Platform(**platform_data)
        for platform_data in config.platforms
    ]
    return platforms
