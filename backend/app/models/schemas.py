from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class UserBase(BaseModel):
    username: str


class UserCreate(UserBase):
    password: str
    role: str = "user"


class UserUpdate(BaseModel):
    password: Optional[str] = None
    role: Optional[str] = None


class UserPasswordChange(BaseModel):
    old_password: str
    new_password: str


class User(UserBase):
    id: int
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str
    remember_me: bool = False


class SessionCreate(BaseModel):
    platform: str


class SessionResponse(BaseModel):
    id: int
    title: str
    platform: str
    created_at: datetime
    updated_at: datetime


class MessageRole(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime


class GenerateCommentRequest(BaseModel):
    session_id: int
    description: str
    comment_type: str = "positive"  # "positive" or "negative"


class GenerateTitleRequest(BaseModel):
    session_id: int


class PromptTemplateBase(BaseModel):
    platform: str
    prompt_type: str  # "title" or "comment"
    content: str


class PromptTemplateCreate(PromptTemplateBase):
    pass


class PromptTemplateUpdate(BaseModel):
    content: str


class PromptTemplate(PromptTemplateBase):
    id: int
    created_at: datetime
    created_by: str
    
    class Config:
        from_attributes = True


class PromptTemplateVersion(BaseModel):
    id: int
    prompt_id: int
    content: str
    created_at: datetime
    created_by: str
    
    class Config:
        from_attributes = True
