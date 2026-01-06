"""Data models for the application."""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum

class UserRole(str, Enum):
    """User role enumeration."""
    ADMIN = "admin"
    USER = "user"

class User(BaseModel):
    """User model."""
    username: str
    password_hash: str
    role: UserRole = UserRole.USER
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
class UserCreate(BaseModel):
    """User creation model."""
    username: str
    password: str
    role: UserRole = UserRole.USER

class UserUpdate(BaseModel):
    """User update model."""
    password: Optional[str] = None
    role: Optional[UserRole] = None

class UserResponse(BaseModel):
    """User response model."""
    username: str
    role: UserRole
    created_at: datetime

class LoginRequest(BaseModel):
    """Login request model."""
    username: str
    password: str
    remember_me: bool = False

class LoginResponse(BaseModel):
    """Login response model."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class ChangePasswordRequest(BaseModel):
    """Change password request model."""
    old_password: str
    new_password: str

class Message(BaseModel):
    """Chat message model."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    images: Optional[List[str]] = None

class Session(BaseModel):
    """Session model."""
    id: int
    user_id: str
    platform: str
    title: str = "新评论"
    title_generated: bool = False
    messages: List[Message] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class SessionCreate(BaseModel):
    """Session creation model."""
    platform: str

class SessionResponse(BaseModel):
    """Session response model."""
    id: int
    platform: str
    title: str
    created_at: datetime
    updated_at: datetime

class GenerateRequest(BaseModel):
    """Comment generation request model."""
    session_id: int
    text: str
    images: Optional[List[str]] = None

class GenerateResponse(BaseModel):
    """Comment generation response model."""
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Platform(BaseModel):
    """Platform model."""
    id: str
    name: str
    description: str

class PromptTemplate(BaseModel):
    """Prompt template model."""
    id: int
    platform: str
    type: str  # "title" or "comment"
    content: str
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
class PromptTemplateCreate(BaseModel):
    """Prompt template creation model."""
    platform: str
    type: str
    content: str

class PromptTemplateUpdate(BaseModel):
    """Prompt template update model."""
    content: str

class PromptTemplateResponse(BaseModel):
    """Prompt template response model."""
    id: int
    platform: str
    type: str
    content: str
    created_by: str
    created_at: datetime

class LoginLog(BaseModel):
    """Login log model."""
    username: str
    ip_address: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    success: bool = True
