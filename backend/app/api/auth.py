"""Authentication API routes."""
import logging
from datetime import timedelta
from fastapi import APIRouter, HTTPException, status, Depends, Request
from app.models import LoginRequest, LoginResponse, UserResponse
from app.core.security import verify_password, create_access_token
from app.core.config import config
from app.services.database import db
from app.api.dependencies import get_client_ip

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/login", response_model=LoginResponse)
async def login(request: Request, login_data: LoginRequest):
    """User login endpoint."""
    client_ip = get_client_ip(request)
    logger.info(f"Login attempt for user: {login_data.username} from IP: {client_ip}")
    
    # Get user from database
    user = db.get_user(login_data.username)
    if not user or not verify_password(login_data.password, user.password_hash):
        logger.warning(f"Failed login attempt for user: {login_data.username} from IP: {client_ip}")
        db.create_login_log(login_data.username, client_ip, success=False)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    # Create access token
    if login_data.remember_me:
        expires_delta = timedelta(minutes=config.access_token_expire_minutes)
    else:
        expires_delta = timedelta(minutes=60)  # 1 hour if not remembering
    
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role.value},
        expires_delta=expires_delta
    )
    
    # Log successful login
    db.create_login_log(login_data.username, client_ip, success=True)
    logger.info(f"Successful login for user: {login_data.username}")
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            username=user.username,
            role=user.role,
            created_at=user.created_at
        )
    )
