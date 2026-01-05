from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from app.models.schemas import LoginRequest, Token, User
from app.models.database import db
from app.utils.auth import create_access_token
from app.config import config
from app.logger import logger

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(request: Request, login_data: LoginRequest):
    """User login"""
    user = db.get_user_by_username(login_data.username)
    
    if not user or not db.verify_password(login_data.password, user["password_hash"]):
        logger.warning(f"Failed login attempt for user: {login_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    expires_delta = None
    if login_data.remember_me:
        expires_delta = timedelta(minutes=config.auth.access_token_expire_minutes)
    else:
        expires_delta = timedelta(hours=24)  # Default 24 hours if not remembered
    
    access_token = create_access_token(
        data={"sub": user["username"], "role": user["role"]},
        expires_delta=expires_delta
    )
    
    # Log login
    client_ip = request.client.host if request.client else "unknown"
    db.log_login(user["id"], client_ip)
    
    logger.info(f"User logged in: {login_data.username} from {client_ip}")
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/logout")
async def logout():
    """User logout (client should remove token)"""
    return {"message": "Logged out successfully"}
