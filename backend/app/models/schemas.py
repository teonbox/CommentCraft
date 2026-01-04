"""
Pydantic models for request/response data validation.
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


# Authentication Models
class LoginRequest(BaseModel):
    """Login request model."""
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1)
    remember_me: bool = False


class LoginResponse(BaseModel):
    """Login response model."""
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str
    user_id: int


class ChangePasswordRequest(BaseModel):
    """Change password request model."""
    old_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=1)


# User Models
class UserCreate(BaseModel):
    """User creation model."""
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1)
    role: str = Field(default="user", pattern="^(user|admin)$")


class UserUpdate(BaseModel):
    """User update model."""
    password: Optional[str] = None
    role: Optional[str] = Field(None, pattern="^(user|admin)$")


class UserResponse(BaseModel):
    """User response model."""
    id: int
    username: str
    role: str
    created_at: str
    last_login: Optional[str] = None


# Session Models
class SessionCreate(BaseModel):
    """Session creation model."""
    platform: str = Field(..., pattern="^(dianping|ctrip|jd-taobao)$")


class SessionResponse(BaseModel):
    """Session response model."""
    id: int
    user_id: int
    platform: str
    title: Optional[str] = None
    status: str
    created_at: str
    updated_at: str
    last_activity_at: str


class SessionListResponse(BaseModel):
    """Session list response model."""
    sessions: List[SessionResponse]


# Message Models
class MessageCreate(BaseModel):
    """Message creation model."""
    content: str
    message_type: str = Field(..., pattern="^(description|title|comment|optimization)$")


class MessageResponse(BaseModel):
    """Message response model."""
    id: int
    session_id: int
    role: str
    content: str
    message_type: str
    created_at: str
    images: List[str] = []


class MessageListResponse(BaseModel):
    """Message list response model."""
    messages: List[MessageResponse]


# Generation Models
class GenerateTitleRequest(BaseModel):
    """Generate title request model."""
    session_id: int
    description: str = Field(..., min_length=1)


class GenerateTitleResponse(BaseModel):
    """Generate title response model."""
    title: str
    message_id: int


class GenerateCommentRequest(BaseModel):
    """Generate comment request model."""
    session_id: int
    description: str = Field(..., min_length=1)


class GenerateCommentResponse(BaseModel):
    """Generate comment response model."""
    comment: str
    message_id: int


class OptimizeCommentRequest(BaseModel):
    """Optimize comment request model."""
    session_id: int
    feedback: str = Field(..., min_length=1)


class OptimizeCommentResponse(BaseModel):
    """Optimize comment response model."""
    comment: str
    message_id: int


# Prompt Models
class PromptResponse(BaseModel):
    """Prompt response model."""
    id: int
    platform: str
    prompt_type: str
    content: str
    version: int
    created_at: str
    created_by: int
    is_active: bool


class PromptUpdate(BaseModel):
    """Prompt update model."""
    content: str = Field(..., min_length=1)


class PromptHistoryResponse(BaseModel):
    """Prompt history response model."""
    id: int
    platform: str
    prompt_type: str
    content: str
    version: int
    created_at: str
    created_by: int
    created_by_username: str


class PromptHistoryListResponse(BaseModel):
    """Prompt history list response model."""
    history: List[PromptHistoryResponse]


# Common Response Models
class MessageResponseModel(BaseModel):
    """Generic message response."""
    message: str


class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str
