"""
Authentication API routes.
"""
import logging
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request

from app.core.security import create_access_token, get_current_user
from app.core.config import config
from app.models.schemas import (
    LoginRequest,
    LoginResponse,
    ChangePasswordRequest,
    MessageResponseModel
)
from app.services.user_service import user_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
async def login(request: Request, login_data: LoginRequest):
    """
    User login endpoint.
    
    Args:
        request: HTTP request
        login_data: Login credentials
        
    Returns:
        Access token and user info
    """
    # Authenticate user
    user = user_service.authenticate_user(login_data.username, login_data.password)
    
    if not user:
        logger.warning(f"Failed login attempt for username: {login_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    # Determine token expiration
    if login_data.remember_me:
        expires_delta = timedelta(minutes=config.remember_me_expire_minutes)
    else:
        expires_delta = timedelta(minutes=config.access_token_expire_minutes)
    
    # Create access token
    access_token = create_access_token(
        data={
            "sub": user['username'],
            "user_id": user['id'],
            "role": user['role']
        },
        expires_delta=expires_delta
    )
    
    # Update last login
    user_service.update_last_login(user['id'])
    
    # Log login
    client_host = request.client.host if request.client else None
    user_agent = request.headers.get('user-agent')
    user_service.log_login(user['id'], client_host, user_agent)
    
    logger.info(f"User logged in: {user['username']} (remember_me: {login_data.remember_me})")
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        username=user['username'],
        role=user['role'],
        user_id=user['id']
    )


@router.post("/logout", response_model=MessageResponseModel)
async def logout(current_user: dict = Depends(get_current_user)):
    """
    User logout endpoint.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Success message
    """
    logger.info(f"User logged out: {current_user.get('sub')}")
    
    return MessageResponseModel(message="登出成功")


@router.post("/change-password", response_model=MessageResponseModel)
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Change user password endpoint.
    
    Args:
        password_data: Password change data
        current_user: Current authenticated user
        
    Returns:
        Success message
    """
    user_id = current_user.get('user_id')
    
    success = user_service.change_password(
        user_id,
        password_data.old_password,
        password_data.new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="原密码错误"
        )
    
    logger.info(f"Password changed for user ID: {user_id}")
    
    return MessageResponseModel(message="密码修改成功")
