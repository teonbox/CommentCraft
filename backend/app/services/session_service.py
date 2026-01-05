import json
import os
import shutil
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from app.config import config
from app.logger import logger


class SessionService:
    def __init__(self):
        self.sessions_path = config.data.sessions_path
        self.images_path = config.data.images_path
        self._ensure_dirs()
    
    def _ensure_dirs(self):
        """Ensure session and image directories exist"""
        os.makedirs(self.sessions_path, exist_ok=True)
        os.makedirs(self.images_path, exist_ok=True)
    
    def _get_session_path(self, session_id: int) -> str:
        """Get session directory path"""
        return os.path.join(self.sessions_path, str(session_id))
    
    def _get_session_file(self, session_id: int) -> str:
        """Get session JSON file path"""
        return os.path.join(self._get_session_path(session_id), "session.json")
    
    def _get_image_dir(self, session_id: int) -> str:
        """Get images directory for a session"""
        return os.path.join(self.images_path, str(session_id))
    
    def _get_next_session_id(self) -> int:
        """Get next available session ID"""
        if not os.path.exists(self.sessions_path):
            return 1
        
        existing_ids = []
        for item in os.listdir(self.sessions_path):
            if os.path.isdir(os.path.join(self.sessions_path, item)) and item.isdigit():
                existing_ids.append(int(item))
        
        return max(existing_ids) + 1 if existing_ids else 1
    
    def create_session(self, user_id: int, platform: str) -> int:
        """Create a new session"""
        session_id = self._get_next_session_id()
        session_dir = self._get_session_path(session_id)
        image_dir = self._get_image_dir(session_id)
        
        os.makedirs(session_dir, exist_ok=True)
        os.makedirs(image_dir, exist_ok=True)
        
        session_data = {
            "id": session_id,
            "user_id": user_id,
            "title": f"新评论 - {self._get_platform_name(platform)} - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "platform": platform,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "messages": [],
            "images": []
        }
        
        with open(self._get_session_file(session_id), "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Session created: ID {session_id} for user {user_id}")
        return session_id
    
    def _get_platform_name(self, platform: str) -> str:
        """Get display name for platform"""
        platform_names = {
            "dianping_food": "大众点评/美食",
            "dianping_hotel": "大众点评/酒店民宿",
            "ctrip": "携程旅游",
            "jd_taobao": "京东/淘宝"
        }
        return platform_names.get(platform, platform)
    
    def get_session(self, session_id: int) -> Optional[Dict]:
        """Get session data"""
        try:
            session_file = self._get_session_file(session_id)
            if not os.path.exists(session_file):
                return None
            
            with open(session_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load session {session_id}: {e}")
            return None
    
    def update_session(self, session_id: int, session_data: Dict) -> bool:
        """Update session data"""
        try:
            session_data["updated_at"] = datetime.now().isoformat()
            session_file = self._get_session_file(session_id)
            
            with open(session_file, "w", encoding="utf-8") as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Session updated: ID {session_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update session {session_id}: {e}")
            return False
    
    def delete_session(self, session_id: int) -> bool:
        """Delete session and all associated data"""
        try:
            session_dir = self._get_session_path(session_id)
            image_dir = self._get_image_dir(session_id)
            
            if os.path.exists(session_dir):
                shutil.rmtree(session_dir)
            
            if os.path.exists(image_dir):
                shutil.rmtree(image_dir)
            
            logger.info(f"Session deleted: ID {session_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {e}")
            return False
    
    def get_user_sessions(self, user_id: int) -> List[Dict]:
        """Get all sessions for a user"""
        sessions = []
        
        if not os.path.exists(self.sessions_path):
            return sessions
        
        for item in os.listdir(self.sessions_path):
            if os.path.isdir(os.path.join(self.sessions_path, item)) and item.isdigit():
                session_id = int(item)
                session = self.get_session(session_id)
                
                if session and session.get("user_id") == user_id:
                    # Only include summary info
                    sessions.append({
                        "id": session["id"],
                        "title": session["title"],
                        "platform": session["platform"],
                        "created_at": session["created_at"],
                        "updated_at": session["updated_at"]
                    })
        
        # Sort by updated_at descending
        sessions.sort(key=lambda x: x["updated_at"], reverse=True)
        return sessions
    
    def add_message(self, session_id: int, role: str, content: str) -> bool:
        """Add a message to session"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        
        session["messages"].append(message)
        return self.update_session(session_id, session)
    
    def update_title(self, session_id: int, title: str) -> bool:
        """Update session title"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        session["title"] = title
        return self.update_session(session_id, session)
    
    def save_image(self, session_id: int, image_data: bytes, filename: str) -> str:
        """Save image file and return relative path"""
        image_dir = self._get_image_dir(session_id)
        os.makedirs(image_dir, exist_ok=True)
        
        # Generate unique filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        ext = os.path.splitext(filename)[1]
        new_filename = f"{timestamp}{ext}"
        
        image_path = os.path.join(image_dir, new_filename)
        
        with open(image_path, "wb") as f:
            f.write(image_data)
        
        # Return relative path
        return f"{session_id}/{new_filename}"
    
    def add_image_to_session(self, session_id: int, image_path: str) -> bool:
        """Add image reference to session"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        if "images" not in session:
            session["images"] = []
        
        session["images"].append(image_path)
        return self.update_session(session_id, session)
    
    def get_image_path(self, relative_path: str) -> str:
        """Get full path for an image"""
        return os.path.join(self.images_path, relative_path)
    
    def cleanup_expired_sessions(self, user_id: Optional[int] = None) -> int:
        """Clean up sessions older than expiry days. If user_id is provided, only clean that user's sessions."""
        expiry_date = datetime.now() - timedelta(days=config.session.session_expiry_days)
        cleaned_count = 0
        
        if not os.path.exists(self.sessions_path):
            return cleaned_count
        
        for item in os.listdir(self.sessions_path):
            if os.path.isdir(os.path.join(self.sessions_path, item)) and item.isdigit():
                session_id = int(item)
                session = self.get_session(session_id)
                
                if not session:
                    # Corrupted session, delete it
                    self.delete_session(session_id)
                    cleaned_count += 1
                    continue
                
                # If user_id is specified, only clean that user's sessions
                if user_id is not None and session.get("user_id") != user_id:
                    continue
                
                try:
                    updated_at = datetime.fromisoformat(session["updated_at"])
                    if updated_at < expiry_date:
                        self.delete_session(session_id)
                        cleaned_count += 1
                        logger.info(f"Expired session cleaned: ID {session_id}")
                except Exception as e:
                    logger.error(f"Error checking session {session_id} expiry: {e}")
        
        if cleaned_count > 0:
            logger.info(f"Cleaned up {cleaned_count} expired sessions")
        
        return cleaned_count
    
    def delete_user_sessions(self, user_id: int) -> int:
        """Delete all sessions for a user"""
        deleted_count = 0
        
        if not os.path.exists(self.sessions_path):
            return deleted_count
        
        for item in os.listdir(self.sessions_path):
            if os.path.isdir(os.path.join(self.sessions_path, item)) and item.isdigit():
                session_id = int(item)
                session = self.get_session(session_id)
                
                if session and session.get("user_id") == user_id:
                    if self.delete_session(session_id):
                        deleted_count += 1
        
        logger.info(f"Deleted {deleted_count} sessions for user {user_id}")
        return deleted_count


session_service = SessionService()
