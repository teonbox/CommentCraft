from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class SessionMetadata(BaseModel):
    session_id: int
    title: str
    platform: str
    created_at: str
    last_modified: str


class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    images: Optional[List[str]] = None
    timestamp: str


class SessionDetail(BaseModel):
    session_id: int
    title: str
    platform: str
    created_at: str
    last_modified: str
    conversation: List[Message]


class CreateSessionRequest(BaseModel):
    platform: str


class GenerateCommentRequest(BaseModel):
    message: str


class SessionListResponse(BaseModel):
    sessions: List[SessionMetadata]


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
