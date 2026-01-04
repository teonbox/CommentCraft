"""
Session service for session management operations.
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from pathlib import Path
import shutil

from app.core.database import db
from app.core.config import config
from app.models.schemas import SessionCreate, SessionResponse

logger = logging.getLogger(__name__)


class SessionService:
    """Service for session management operations."""
    
    def create_session(self, user_id: int, session_data: SessionCreate) -> int:
        """
        Create a new session.
        
        Args:
            user_id: User ID
            session_data: Session creation data
            
        Returns:
            Created session ID
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            now = datetime.utcnow().isoformat()
            
            cursor.execute(
                """INSERT INTO sessions 
                (user_id, platform, status, created_at, updated_at, last_activity_at)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, session_data.platform, 'active', now, now, now)
            )
            conn.commit()
            
            session_id = cursor.lastrowid
            
            # Create session data directory
            session_dir = Path(config.images_dir) / str(session_id)
            session_dir.mkdir(parents=True, exist_ok=True)
            
            logger.info(f"Created session ID: {session_id} for user ID: {user_id}")
            return session_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error creating session: {e}")
            raise
        finally:
            conn.close()
    
    def get_session(self, session_id: int) -> Optional[Dict[str, Any]]:
        """
        Get session by ID.
        
        Args:
            session_id: Session ID
            
        Returns:
            Session data or None if not found
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "SELECT * FROM sessions WHERE id = ?",
                (session_id,)
            )
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
            
        finally:
            conn.close()
    
    def update_session_title(self, session_id: int, title: str) -> None:
        """
        Update session title.
        
        Args:
            session_id: Session ID
            title: New title
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            now = datetime.utcnow().isoformat()
            cursor.execute(
                "UPDATE sessions SET title = ?, updated_at = ?, last_activity_at = ? WHERE id = ?",
                (title, now, now, session_id)
            )
            conn.commit()
            
            logger.info(f"Updated title for session ID: {session_id}")
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error updating session title: {e}")
            raise
        finally:
            conn.close()
    
    def update_session_activity(self, session_id: int) -> None:
        """
        Update session last activity time.
        
        Args:
            session_id: Session ID
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            now = datetime.utcnow().isoformat()
            cursor.execute(
                "UPDATE sessions SET updated_at = ?, last_activity_at = ? WHERE id = ?",
                (now, now, session_id)
            )
            conn.commit()
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error updating session activity: {e}")
            raise
        finally:
            conn.close()
    
    def list_user_sessions(self, user_id: int) -> List[SessionResponse]:
        """
        List all sessions for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            List of sessions
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """SELECT id, user_id, platform, title, status, created_at, updated_at, last_activity_at
                FROM sessions WHERE user_id = ? ORDER BY updated_at DESC""",
                (user_id,)
            )
            
            rows = cursor.fetchall()
            sessions = []
            
            for row in rows:
                sessions.append(SessionResponse(
                    id=row['id'],
                    user_id=row['user_id'],
                    platform=row['platform'],
                    title=row['title'],
                    status=row['status'],
                    created_at=row['created_at'],
                    updated_at=row['updated_at'],
                    last_activity_at=row['last_activity_at']
                ))
            
            return sessions
            
        finally:
            conn.close()
    
    def delete_session(self, session_id: int) -> bool:
        """
        Delete session and all associated data.
        
        Args:
            session_id: Session ID to delete
            
        Returns:
            True if successful
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Delete session from database (cascades to messages and images)
            cursor.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            conn.commit()
            
            # Delete session directory
            session_dir = Path(config.images_dir) / str(session_id)
            if session_dir.exists():
                shutil.rmtree(session_dir)
                logger.info(f"Deleted session directory: {session_dir}")
            
            logger.info(f"Deleted session ID: {session_id}")
            return True
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error deleting session: {e}")
            raise
        finally:
            conn.close()
    
    def cleanup_expired_sessions(self, user_id: Optional[int] = None) -> int:
        """
        Clean up expired sessions.
        
        Args:
            user_id: Optional user ID to limit cleanup to specific user
            
        Returns:
            Number of sessions cleaned up
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Calculate expiry date
            expiry_date = datetime.utcnow() - timedelta(days=config.session_expiry_days)
            expiry_str = expiry_date.isoformat()
            
            # Get expired sessions
            if user_id:
                cursor.execute(
                    "SELECT id FROM sessions WHERE user_id = ? AND last_activity_at < ?",
                    (user_id, expiry_str)
                )
            else:
                cursor.execute(
                    "SELECT id FROM sessions WHERE last_activity_at < ?",
                    (expiry_str,)
                )
            
            expired_sessions = cursor.fetchall()
            
            # Delete each expired session
            count = 0
            for row in expired_sessions:
                session_id = row['id']
                self.delete_session(session_id)
                count += 1
            
            logger.info(f"Cleaned up {count} expired sessions")
            return count
            
        except Exception as e:
            logger.error(f"Error cleaning up expired sessions: {e}")
            raise
        finally:
            conn.close()


# Global session service instance
session_service = SessionService()
