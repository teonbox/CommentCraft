"""
Message service for message management operations.
"""
import logging
from typing import List, Dict, Any
from datetime import datetime

from app.core.database import db
from app.models.schemas import MessageResponse

logger = logging.getLogger(__name__)


class MessageService:
    """Service for message management operations."""
    
    def create_message(
        self,
        session_id: int,
        role: str,
        content: str,
        message_type: str
    ) -> int:
        """
        Create a new message.
        
        Args:
            session_id: Session ID
            role: Message role (user/assistant)
            content: Message content
            message_type: Message type (description/title/comment/optimization)
            
        Returns:
            Created message ID
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            now = datetime.utcnow().isoformat()
            
            cursor.execute(
                """INSERT INTO messages 
                (session_id, role, content, message_type, created_at)
                VALUES (?, ?, ?, ?, ?)""",
                (session_id, role, content, message_type, now)
            )
            conn.commit()
            
            message_id = cursor.lastrowid
            logger.info(f"Created message ID: {message_id} for session ID: {session_id}")
            return message_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error creating message: {e}")
            raise
        finally:
            conn.close()
    
    def get_session_messages(self, session_id: int) -> List[MessageResponse]:
        """
        Get all messages for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            List of messages with images
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """SELECT id, session_id, role, content, message_type, created_at
                FROM messages WHERE session_id = ? ORDER BY created_at ASC""",
                (session_id,)
            )
            
            rows = cursor.fetchall()
            messages = []
            
            for row in rows:
                message_id = row['id']
                
                # Get images for this message
                cursor.execute(
                    "SELECT image_path FROM images WHERE message_id = ? ORDER BY upload_time ASC",
                    (message_id,)
                )
                image_rows = cursor.fetchall()
                image_paths = [img['image_path'] for img in image_rows]
                
                messages.append(MessageResponse(
                    id=row['id'],
                    session_id=row['session_id'],
                    role=row['role'],
                    content=row['content'],
                    message_type=row['message_type'],
                    created_at=row['created_at'],
                    images=image_paths
                ))
            
            return messages
            
        finally:
            conn.close()
    
    def save_image(
        self,
        session_id: int,
        message_id: int,
        image_path: str
    ) -> int:
        """
        Save image reference to database.
        
        Args:
            session_id: Session ID
            message_id: Message ID
            image_path: Path to image file
            
        Returns:
            Created image ID
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            now = datetime.utcnow().isoformat()
            
            cursor.execute(
                """INSERT INTO images 
                (session_id, message_id, image_path, upload_time)
                VALUES (?, ?, ?, ?)""",
                (session_id, message_id, image_path, now)
            )
            conn.commit()
            
            image_id = cursor.lastrowid
            logger.info(f"Saved image ID: {image_id} for session ID: {session_id}")
            return image_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving image: {e}")
            raise
        finally:
            conn.close()
    
    def get_session_images(self, session_id: int) -> List[Dict[str, Any]]:
        """
        Get all images for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            List of image data
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """SELECT id, message_id, image_path, upload_time
                FROM images WHERE session_id = ? ORDER BY upload_time ASC""",
                (session_id,)
            )
            
            rows = cursor.fetchall()
            images = [dict(row) for row in rows]
            
            return images
            
        finally:
            conn.close()


# Global message service instance
message_service = MessageService()
