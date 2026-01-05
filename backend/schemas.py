"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional, Dict, Any


# User schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    is_admin: bool = False


class UserUpdate(BaseModel):
    password: Optional[str] = Field(None, min_length=6)
    is_admin: Optional[bool] = None


class UserChangePassword(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=6)


class UserResponse(UserBase):
    id: int
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Auth schemas
class LoginRequest(BaseModel):
    username: str
    password: str
    remember_me: bool = False


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Session schemas
class SessionCreate(BaseModel):
    platform: str = Field(..., pattern="^(dianping|ctrip|jd_taobao)$")


class MessageContent(BaseModel):
    role: str  # user or assistant
    content: str
    timestamp: datetime


class SessionDetail(BaseModel):
    id: int
    title: str
    platform: str
    created_at: datetime
    updated_at: datetime
    messages: List[MessageContent] = []
    images: List[str] = []


class SessionResponse(BaseModel):
    id: int
    title: str
    platform: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Comment generation schemas
class GenerateCommentRequest(BaseModel):
    session_id: int
    description: str = Field(..., min_length=1)
    retry: bool = False


class GenerateTitleRequest(BaseModel):
    session_id: int
    force_regenerate: bool = False


class CommentResponse(BaseModel):
    content: str
    timestamp: datetime


# Prompt schemas
class PromptCreate(BaseModel):
    platform: str = Field(..., pattern="^(dianping|ctrip|jd_taobao)$")
    prompt_type: str = Field(..., pattern="^(title|comment)$")
    content: str = Field(..., min_length=1)


class PromptUpdate(BaseModel):
    content: str = Field(..., min_length=1)


class PromptResponse(BaseModel):
    id: int
    platform: str
    prompt_type: str
    content: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class PromptVersionResponse(BaseModel):
    id: int
    prompt_id: int
    content: str
    created_at: datetime
    created_by: Optional[int]
    
    class Config:
        from_attributes = True


# Generic response schemas
class MessageResponse(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    detail: str
