"""Prompt management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session as DBSession
from typing import List
from models import User, Prompt, PromptVersion
from schemas import PromptCreate, PromptUpdate, PromptResponse, PromptVersionResponse, MessageResponse
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

def get_db(request: Request):
    db = request.app.state.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", response_model=List[PromptResponse])
async def list_prompts(db: DBSession = Depends(get_db), admin: User = Depends(lambda: None)):
    prompts = db.query(Prompt).filter(Prompt.is_active == True).all()
    return [PromptResponse.from_orm(p) for p in prompts]

@router.get("/{prompt_id}", response_model=PromptResponse)
async def get_prompt(prompt_id: int, db: DBSession = Depends(get_db), admin: User = Depends(lambda: None)):
    prompt = db.query(Prompt).filter(Prompt.id == prompt_id).first()
    if not prompt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="提示词不存在")
    return PromptResponse.from_orm(prompt)

@router.put("/{prompt_id}", response_model=PromptResponse)
async def update_prompt(prompt_id: int, data: PromptUpdate, db: DBSession = Depends(get_db), admin: User = Depends(lambda: None)):
    prompt = db.query(Prompt).filter(Prompt.id == prompt_id).first()
    if not prompt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="提示词不存在")
    
    # Save version
    version = PromptVersion(prompt_id=prompt.id, content=prompt.content, created_by=admin.id)
    db.add(version)
    
    # Update prompt
    prompt.content = data.content
    db.commit()
    logger.info(f"Updated prompt {prompt_id}")
    return PromptResponse.from_orm(prompt)

@router.get("/{prompt_id}/versions", response_model=List[PromptVersionResponse])
async def get_prompt_versions(prompt_id: int, db: DBSession = Depends(get_db), admin: User = Depends(lambda: None)):
    versions = db.query(PromptVersion).filter(PromptVersion.prompt_id == prompt_id).order_by(PromptVersion.created_at.desc()).all()
    return [PromptVersionResponse.from_orm(v) for v in versions]

@router.post("/{prompt_id}/rollback/{version_id}", response_model=PromptResponse)
async def rollback_prompt(prompt_id: int, version_id: int, db: DBSession = Depends(get_db), admin: User = Depends(lambda: None)):
    prompt = db.query(Prompt).filter(Prompt.id == prompt_id).first()
    version = db.query(PromptVersion).filter(PromptVersion.id == version_id, PromptVersion.prompt_id == prompt_id).first()
    if not prompt or not version:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="提示词或版本不存在")
    
    # Save current as version
    curr_version = PromptVersion(prompt_id=prompt.id, content=prompt.content, created_by=admin.id)
    db.add(curr_version)
    
    # Rollback
    prompt.content = version.content
    db.commit()
    logger.info(f"Rolled back prompt {prompt_id} to version {version_id}")
    return PromptResponse.from_orm(prompt)
