"""
Session management service for handling comment generation sessions.
"""
import json
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import logging
from sqlalchemy.orm import Session as DBSession
from models import Session as SessionModel, User
from config import config

logger = logging.getLogger(__name__)


class SessionService:
    """Service for managing comment generation sessions."""
    
    def __init__(self, data_dir: str = "data/sessions"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_session_dir(self, session_id: int) -> Path:
        """Get directory path for a session."""
        return self.data_dir / str(session_id)
    
    def _get_session_file(self, session_id: int) -> Path:
        """Get JSON file path for a session."""
        return self._get_session_dir(session_id) / "session.json"
    
    def _get_images_dir(self, session_id: int) -> Path:
        """Get images directory path for a session."""
        return self._get_session_dir(session_id) / "images"
    
    def create_session(
        self,
        db: DBSession,
        user_id: int,
        platform: str
    ) -> SessionModel:
        """Create a new session."""
        # Create database record
        session = SessionModel(
            user_id=user_id,
            title="新会话 - 等待生成标题",
            platform=platform,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        
        # Create session directory and files
        session_dir = self._get_session_dir(session.id)
        session_dir.mkdir(parents=True, exist_ok=True)
        
        images_dir = self._get_images_dir(session.id)
        images_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize session data file
        session_data = {
            "id": session.id,
            "user_id": user_id,
            "platform": platform,
            "title": session.title,
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat(),
            "messages": [],
            "images": []
        }
        
        self._save_session_data(session.id, session_data)
        
        logger.info(f"Created session {session.id} for user {user_id} on platform {platform}")
        return session
    
    def get_session(self, session_id: int) -> Optional[Dict[str, Any]]:
        """Get session data from JSON file."""
        try:
            session_file = self._get_session_file(session_id)
            if not session_file.exists():
                logger.warning(f"Session file not found: {session_id}")
                return None
            
            with open(session_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load session {session_id}: {e}")
            return None
    
    def _save_session_data(self, session_id: int, data: Dict[str, Any]):
        """Save session data to JSON file."""
        session_file = self._get_session_file(session_id)
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def update_session_title(
        self,
        db: DBSession,
        session_id: int,
        title: str
    ):
        """Update session title."""
        # Update database
        session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
        if session:
            session.title = title
            session.updated_at = datetime.utcnow()
            db.commit()
        
        # Update JSON file
        session_data = self.get_session(session_id)
        if session_data:
            session_data["title"] = title
            session_data["updated_at"] = datetime.utcnow().isoformat()
            self._save_session_data(session_id, session_data)
        
        logger.info(f"Updated title for session {session_id}: {title}")
    
    def add_message(
        self,
        db: DBSession,
        session_id: int,
        role: str,
        content: str
    ):
        """Add a message to session conversation history."""
        session_data = self.get_session(session_id)
        if not session_data:
            raise ValueError(f"Session {session_id} not found")
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        session_data["messages"].append(message)
        session_data["updated_at"] = datetime.utcnow().isoformat()
        self._save_session_data(session_id, session_data)
        
        # Update database timestamp
        session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
        if session:
            session.updated_at = datetime.utcnow()
            db.commit()
        
        logger.info(f"Added {role} message to session {session_id}")
    
    def save_image(self, session_id: int, file_data: bytes, filename: str) -> str:
        """Save uploaded image to session directory."""
        images_dir = self._get_images_dir(session_id)
        images_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
        ext = Path(filename).suffix
        new_filename = f"{timestamp}{ext}"
        file_path = images_dir / new_filename
        
        with open(file_path, 'wb') as f:
            f.write(file_data)
        
        # Update session data
        session_data = self.get_session(session_id)
        if session_data:
            session_data["images"].append(new_filename)
            self._save_session_data(session_id, session_data)
        
        logger.info(f"Saved image {new_filename} to session {session_id}")
        return new_filename
    
    def get_image_paths(self, session_id: int) -> List[str]:
        """Get full paths of all images in a session."""
        session_data = self.get_session(session_id)
        if not session_data:
            return []
        
        images_dir = self._get_images_dir(session_id)
        image_paths = []
        
        for filename in session_data.get("images", []):
            image_path = images_dir / filename
            if image_path.exists():
                image_paths.append(str(image_path))
        
        return image_paths
    
    def delete_session(self, db: DBSession, session_id: int):
        """Delete a session and all its data."""
        # Delete database record
        session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
        if session:
            db.delete(session)
            db.commit()
        
        # Delete session directory
        session_dir = self._get_session_dir(session_id)
        if session_dir.exists():
            shutil.rmtree(session_dir)
        
        logger.info(f"Deleted session {session_id}")
    
    def cleanup_expired_sessions(self, db: DBSession, user_id: Optional[int] = None):
        """Clean up sessions older than expiry_days."""
        expiry_date = datetime.utcnow() - timedelta(days=config.cleanup_expiry_days)
        
        query = db.query(SessionModel).filter(SessionModel.updated_at < expiry_date)
        if user_id is not None:
            query = query.filter(SessionModel.user_id == user_id)
        
        expired_sessions = query.all()
        
        count = 0
        for session in expired_sessions:
            self.delete_session(db, session.id)
            count += 1
        
        logger.info(f"Cleaned up {count} expired sessions for user {user_id if user_id else 'all users'}")
        return count
    
    def list_sessions(self, db: DBSession, user_id: int) -> List[SessionModel]:
        """List all sessions for a user, ordered by updated_at DESC."""
        sessions = db.query(SessionModel).filter(
            SessionModel.user_id == user_id
        ).order_by(SessionModel.updated_at.desc()).all()
        
        return sessions
    
    def verify_session_owner(self, db: DBSession, session_id: int, user_id: int) -> bool:
        """Verify that a session belongs to a user."""
        session = db.query(SessionModel).filter(
            SessionModel.id == session_id,
            SessionModel.user_id == user_id
        ).first()
        return session is not None


# Global service instance
session_service = SessionService()
