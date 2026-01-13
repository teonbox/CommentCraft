import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class SessionManager:
    """Manages file-based session storage"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        logger.info(f"SessionManager initialized with data directory: {self.data_dir}")
    
    def _get_session_dir(self, session_id: int) -> Path:
        """Get the directory path for a session"""
        return self.data_dir / str(session_id)
    
    def _get_session_file(self, session_id: int) -> Path:
        """Get the session.json file path"""
        return self._get_session_dir(session_id) / "session.json"
    
    def _get_images_dir(self, session_id: int) -> Path:
        """Get the images directory for a session"""
        return self._get_session_dir(session_id) / "images"
    
    def _get_next_session_id(self) -> int:
        """Get the next available session ID"""
        existing_ids = []
        for item in self.data_dir.iterdir():
            if item.is_dir() and item.name.isdigit():
                existing_ids.append(int(item.name))
        
        return max(existing_ids, default=0) + 1
    
    def create_session(self, platform: str) -> Dict[str, Any]:
        """Create a new session"""
        session_id = self._get_next_session_id()
        session_dir = self._get_session_dir(session_id)
        session_dir.mkdir(exist_ok=True)
        
        images_dir = self._get_images_dir(session_id)
        images_dir.mkdir(exist_ok=True)
        
        now = datetime.utcnow().isoformat() + "Z"
        
        session_data = {
            "session_id": session_id,
            "title": f"新评论 - {platform} - {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",
            "platform": platform,
            "created_at": now,
            "last_modified": now,
            "conversation": []
        }
        
        session_file = self._get_session_file(session_id)
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Created new session {session_id} for platform {platform}")
        return session_data
    
    def get_session(self, session_id: int) -> Optional[Dict[str, Any]]:
        """Get session details"""
        session_file = self._get_session_file(session_id)
        
        if not session_file.exists():
            logger.warning(f"Session {session_id} not found")
            return None
        
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            logger.info(f"Retrieved session {session_id}")
            return session_data
        except Exception as e:
            logger.error(f"Error reading session {session_id}: {str(e)}")
            return None
    
    def update_session(self, session_id: int, session_data: Dict[str, Any]) -> bool:
        """Update session data"""
        session_file = self._get_session_file(session_id)
        
        if not session_file.exists():
            logger.warning(f"Session {session_id} not found for update")
            return False
        
        try:
            session_data["last_modified"] = datetime.utcnow().isoformat() + "Z"
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)
            logger.info(f"Updated session {session_id}")
            return True
        except Exception as e:
            logger.error(f"Error updating session {session_id}: {str(e)}")
            return False
    
    def delete_session(self, session_id: int) -> bool:
        """Delete a session and all its data"""
        session_dir = self._get_session_dir(session_id)
        
        if not session_dir.exists():
            logger.warning(f"Session {session_id} not found for deletion")
            return False
        
        try:
            import shutil
            shutil.rmtree(session_dir)
            logger.info(f"Deleted session {session_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting session {session_id}: {str(e)}")
            return False
    
    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all sessions ordered by last_modified descending"""
        sessions = []
        
        for item in self.data_dir.iterdir():
            if item.is_dir() and item.name.isdigit():
                session_id = int(item.name)
                session_data = self.get_session(session_id)
                if session_data:
                    sessions.append({
                        "session_id": session_data["session_id"],
                        "title": session_data["title"],
                        "platform": session_data["platform"],
                        "created_at": session_data["created_at"],
                        "last_modified": session_data["last_modified"]
                    })
        
        sessions.sort(key=lambda x: x["last_modified"], reverse=True)
        logger.info(f"Listed {len(sessions)} sessions")
        return sessions
    
    def save_image(self, session_id: int, filename: str, content: bytes) -> str:
        """Save an image file and return the relative path"""
        images_dir = self._get_images_dir(session_id)
        images_dir.mkdir(parents=True, exist_ok=True)
        
        image_path = images_dir / filename
        with open(image_path, 'wb') as f:
            f.write(content)
        
        relative_path = f"images/{filename}"
        logger.info(f"Saved image {filename} for session {session_id}")
        return relative_path
    
    def get_image_path(self, session_id: int, relative_path: str) -> Path:
        """Get the full path to an image file"""
        return self._get_session_dir(session_id) / relative_path
    
    def add_message(self, session_id: int, role: str, content: str, images: Optional[List[str]] = None) -> bool:
        """Add a message to the conversation history"""
        session_data = self.get_session(session_id)
        if not session_data:
            return False
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        
        if images:
            message["images"] = images
        
        session_data["conversation"].append(message)
        return self.update_session(session_id, session_data)
    
    def update_title(self, session_id: int, title: str) -> bool:
        """Update session title"""
        session_data = self.get_session(session_id)
        if not session_data:
            return False
        
        session_data["title"] = title
        return self.update_session(session_id, session_data)
