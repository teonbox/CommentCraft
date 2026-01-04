"""
Prompt service for prompt management operations.
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.core.database import db
from app.models.schemas import PromptResponse, PromptHistoryResponse

logger = logging.getLogger(__name__)


class PromptService:
    """Service for prompt management operations."""
    
    def get_active_prompt(self, platform: str, prompt_type: str) -> Optional[Dict[str, Any]]:
        """
        Get active prompt for a platform and type.
        
        Args:
            platform: Platform name
            prompt_type: Prompt type (title/comment)
            
        Returns:
            Prompt data or None if not found
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """SELECT * FROM prompts 
                WHERE platform = ? AND prompt_type = ? AND is_active = 1
                ORDER BY version DESC LIMIT 1""",
                (platform, prompt_type)
            )
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
            
        finally:
            conn.close()
    
    def update_prompt(
        self,
        platform: str,
        prompt_type: str,
        content: str,
        user_id: int
    ) -> int:
        """
        Update prompt (creates new version).
        
        Args:
            platform: Platform name
            prompt_type: Prompt type (title/comment)
            content: New prompt content
            user_id: User ID making the update
            
        Returns:
            New prompt ID
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Deactivate current active prompt
            cursor.execute(
                """UPDATE prompts SET is_active = 0 
                WHERE platform = ? AND prompt_type = ? AND is_active = 1""",
                (platform, prompt_type)
            )
            
            # Get next version number
            cursor.execute(
                """SELECT MAX(version) as max_version FROM prompts 
                WHERE platform = ? AND prompt_type = ?""",
                (platform, prompt_type)
            )
            row = cursor.fetchone()
            next_version = (row['max_version'] or 0) + 1
            
            # Create new prompt version
            now = datetime.utcnow().isoformat()
            cursor.execute(
                """INSERT INTO prompts 
                (platform, prompt_type, content, version, created_at, created_by, is_active)
                VALUES (?, ?, ?, ?, ?, ?, 1)""",
                (platform, prompt_type, content, next_version, now, user_id)
            )
            
            conn.commit()
            prompt_id = cursor.lastrowid
            
            logger.info(f"Updated prompt for {platform}/{prompt_type} - Version {next_version}")
            return prompt_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error updating prompt: {e}")
            raise
        finally:
            conn.close()
    
    def get_prompt_history(self, platform: str, prompt_type: str) -> List[PromptHistoryResponse]:
        """
        Get prompt version history.
        
        Args:
            platform: Platform name
            prompt_type: Prompt type (title/comment)
            
        Returns:
            List of prompt history
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """SELECT p.*, u.username as created_by_username
                FROM prompts p
                JOIN users u ON p.created_by = u.id
                WHERE p.platform = ? AND p.prompt_type = ?
                ORDER BY p.version DESC""",
                (platform, prompt_type)
            )
            
            rows = cursor.fetchall()
            history = []
            
            for row in rows:
                history.append(PromptHistoryResponse(
                    id=row['id'],
                    platform=row['platform'],
                    prompt_type=row['prompt_type'],
                    content=row['content'],
                    version=row['version'],
                    created_at=row['created_at'],
                    created_by=row['created_by'],
                    created_by_username=row['created_by_username']
                ))
            
            return history
            
        finally:
            conn.close()
    
    def rollback_prompt(self, prompt_id: int, user_id: int) -> int:
        """
        Rollback to a previous prompt version.
        
        Args:
            prompt_id: Prompt ID to rollback to
            user_id: User ID making the rollback
            
        Returns:
            New prompt ID
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Get the prompt to rollback to
            cursor.execute("SELECT * FROM prompts WHERE id = ?", (prompt_id,))
            row = cursor.fetchone()
            
            if not row:
                raise ValueError(f"Prompt ID {prompt_id} not found")
            
            prompt = dict(row)
            
            # Create new version with the old content
            return self.update_prompt(
                prompt['platform'],
                prompt['prompt_type'],
                prompt['content'],
                user_id
            )
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error rolling back prompt: {e}")
            raise
        finally:
            conn.close()
    
    def list_prompts(self) -> List[PromptResponse]:
        """
        List all active prompts.
        
        Returns:
            List of active prompts
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """SELECT * FROM prompts 
                WHERE is_active = 1
                ORDER BY platform, prompt_type"""
            )
            
            rows = cursor.fetchall()
            prompts = []
            
            for row in rows:
                prompts.append(PromptResponse(
                    id=row['id'],
                    platform=row['platform'],
                    prompt_type=row['prompt_type'],
                    content=row['content'],
                    version=row['version'],
                    created_at=row['created_at'],
                    created_by=row['created_by'],
                    is_active=bool(row['is_active'])
                ))
            
            return prompts
            
        finally:
            conn.close()


# Global prompt service instance
prompt_service = PromptService()
