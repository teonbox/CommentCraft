"""Session service for managing user sessions."""
import json
import logging
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict
from app.core.config import config
from app.models import Session, SessionResponse, Message

logger = logging.getLogger(__name__)

class SessionService:
    """Service for managing sessions stored as JSON files."""
    
    def __init__(self):
        """Initialize session service."""
        self.data_dir = Path(config.data_dir).resolve()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._ensure_next_id_file()
    
    def _ensure_next_id_file(self):
        """Ensure the next_id.txt file exists."""
        next_id_file = self.data_dir / "next_id.txt"
        if not next_id_file.exists():
            next_id_file.write_text("1")
    
    def _get_next_id(self) -> int:
        """Get the next session ID."""
        next_id_file = self.data_dir / "next_id.txt"
        try:
            current_id = int(next_id_file.read_text().strip())
            next_id_file.write_text(str(current_id + 1))
            return current_id
        except Exception as e:
            logger.error(f"Error getting next session ID: {e}")
            return 1
    
    def _get_session_dir(self, session_id: int) -> Path:
        """Get the directory path for a session."""
        return self.data_dir / str(session_id)
    
    def _get_session_file(self, session_id: int) -> Path:
        """Get the session JSON file path."""
        return self._get_session_dir(session_id) / "session.json"
    
    def _load_session(self, session_id: int) -> Optional[Session]:
        """Load a session from JSON file."""
        try:
            session_file = self._get_session_file(session_id)
            if not session_file.exists():
                return None
            
            with open(session_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # Convert timestamp strings to datetime objects
            data['created_at'] = datetime.fromisoformat(data['created_at'])
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
            for msg in data.get('messages', []):
                msg['timestamp'] = datetime.fromisoformat(msg['timestamp'])
            
            return Session(**data)
        except Exception as e:
            logger.error(f"Error loading session {session_id}: {e}")
            return None
    
    def _save_session(self, session: Session):
        """Save a session to JSON file."""
        try:
            session_dir = self._get_session_dir(session.id)
            session_dir.mkdir(parents=True, exist_ok=True)
            
            session_file = self._get_session_file(session.id)
            
            # Convert to dict with ISO format timestamps
            data = session.model_dump()
            data['created_at'] = session.created_at.isoformat()
            data['updated_at'] = session.updated_at.isoformat()
            for msg in data.get('messages', []):
                msg['timestamp'] = datetime.fromisoformat(msg['timestamp']).isoformat() if isinstance(msg['timestamp'], str) else msg['timestamp'].isoformat()
            
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Session saved: {session.id}")
        except Exception as e:
            logger.error(f"Error saving session {session.id}: {e}")
            raise
    
    def create_session(self, user_id: str, platform: str) -> Session:
        """Create a new session."""
        session_id = self._get_next_id()
        session = Session(
            id=session_id,
            user_id=user_id,
            platform=platform,
            title=f"新评论 - {self._get_platform_name(platform)} - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            title_generated=False,
            messages=[],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self._save_session(session)
        logger.info(f"Session created: {session_id} for user {user_id} on platform {platform}")
        return session
    
    def get_session(self, session_id: int, user_id: str) -> Optional[Session]:
        """Get a session by ID and verify ownership."""
        session = self._load_session(session_id)
        if session and session.user_id == user_id:
            return session
        return None
    
    def list_user_sessions(self, user_id: str) -> List[SessionResponse]:
        """List all sessions for a user."""
        sessions = []
        try:
            for session_dir in self.data_dir.iterdir():
                if session_dir.is_dir() and session_dir.name.isdigit():
                    session_id = int(session_dir.name)
                    session = self._load_session(session_id)
                    if session and session.user_id == user_id:
                        sessions.append(SessionResponse(
                            id=session.id,
                            platform=session.platform,
                            title=session.title,
                            created_at=session.created_at,
                            updated_at=session.updated_at
                        ))
        except Exception as e:
            logger.error(f"Error listing sessions for user {user_id}: {e}")
        
        # Sort by updated_at descending
        sessions.sort(key=lambda s: s.updated_at, reverse=True)
        return sessions
    
    def update_session(self, session: Session):
        """Update a session."""
        session.updated_at = datetime.utcnow()
        self._save_session(session)
    
    def delete_session(self, session_id: int, user_id: str) -> bool:
        """Delete a session and all its data."""
        session = self.get_session(session_id, user_id)
        if not session:
            return False
        
        try:
            session_dir = self._get_session_dir(session_id)
            if session_dir.exists():
                shutil.rmtree(session_dir)
            logger.info(f"Session deleted: {session_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting session {session_id}: {e}")
            return False
    
    def add_message(self, session_id: int, user_id: str, role: str, content: str, images: Optional[List[str]] = None) -> Optional[Session]:
        """Add a message to a session."""
        session = self.get_session(session_id, user_id)
        if not session:
            return None
        
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.utcnow(),
            images=images
        )
        session.messages.append(message)
        self.update_session(session)
        return session
    
    def update_title(self, session_id: int, user_id: str, title: str) -> Optional[Session]:
        """Update session title."""
        session = self.get_session(session_id, user_id)
        if not session:
            return None
        
        session.title = title
        session.title_generated = True
        self.update_session(session)
        return session
    
    def get_uploads_dir(self, session_id: int) -> Path:
        """Get the uploads directory for a session."""
        uploads_dir = self._get_session_dir(session_id) / "uploads"
        uploads_dir.mkdir(parents=True, exist_ok=True)
        return uploads_dir
    
    def cleanup_old_sessions(self, max_age_days: Optional[int] = None):
        """Delete sessions older than max_age_days."""
        if max_age_days is None:
            max_age_days = config.max_age_days
        
        cutoff_time = datetime.utcnow() - timedelta(days=max_age_days)
        deleted_count = 0
        
        try:
            for session_dir in self.data_dir.iterdir():
                if session_dir.is_dir() and session_dir.name.isdigit():
                    session_id = int(session_dir.name)
                    session = self._load_session(session_id)
                    if session and session.updated_at < cutoff_time:
                        try:
                            shutil.rmtree(session_dir)
                            deleted_count += 1
                            logger.info(f"Cleaned up old session: {session_id}")
                        except Exception as e:
                            logger.error(f"Error cleaning up session {session_id}: {e}")
        except Exception as e:
            logger.error(f"Error during session cleanup: {e}")
        
        logger.info(f"Cleanup completed: {deleted_count} sessions deleted")
        return deleted_count
    
    def cleanup_user_sessions(self, user_id: str, max_age_days: Optional[int] = None):
        """Delete old sessions for a specific user."""
        if max_age_days is None:
            max_age_days = config.max_age_days
        
        cutoff_time = datetime.utcnow() - timedelta(days=max_age_days)
        deleted_count = 0
        
        try:
            for session_dir in self.data_dir.iterdir():
                if session_dir.is_dir() and session_dir.name.isdigit():
                    session_id = int(session_dir.name)
                    session = self._load_session(session_id)
                    if session and session.user_id == user_id and session.updated_at < cutoff_time:
                        try:
                            shutil.rmtree(session_dir)
                            deleted_count += 1
                            logger.info(f"Cleaned up old session: {session_id} for user {user_id}")
                        except Exception as e:
                            logger.error(f"Error cleaning up session {session_id}: {e}")
        except Exception as e:
            logger.error(f"Error during user session cleanup: {e}")
        
        logger.info(f"User cleanup completed: {deleted_count} sessions deleted for user {user_id}")
        return deleted_count
    
    def delete_user_sessions(self, user_id: str):
        """Delete all sessions for a user."""
        try:
            for session_dir in self.data_dir.iterdir():
                if session_dir.is_dir() and session_dir.name.isdigit():
                    session_id = int(session_dir.name)
                    session = self._load_session(session_id)
                    if session and session.user_id == user_id:
                        try:
                            shutil.rmtree(session_dir)
                            logger.info(f"Deleted session {session_id} for user {user_id}")
                        except Exception as e:
                            logger.error(f"Error deleting session {session_id}: {e}")
        except Exception as e:
            logger.error(f"Error deleting user sessions: {e}")
    
    def _get_platform_name(self, platform_id: str) -> str:
        """Get platform name by ID."""
        platform_map = {
            'dianping': '大众点评',
            'ctrip': '携程旅游',
            'jd': '京东淘宝'
        }
        return platform_map.get(platform_id, platform_id)

# Global session service instance
session_service = SessionService()
