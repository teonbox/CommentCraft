"""
User service for user management operations.
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.core.database import db
from app.core.security import get_password_hash, verify_password
from app.models.schemas import UserCreate, UserUpdate, UserResponse

logger = logging.getLogger(__name__)


class UserService:
    """Service for user management operations."""
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Get user by username.
        
        Args:
            username: Username to search for
            
        Returns:
            User data or None if not found
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "SELECT * FROM users WHERE username = ?",
                (username,)
            )
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
            
        finally:
            conn.close()
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Get user by ID.
        
        Args:
            user_id: User ID to search for
            
        Returns:
            User data or None if not found
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "SELECT * FROM users WHERE id = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
            
        finally:
            conn.close()
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """
        Authenticate user with username and password.
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            User data if authentication successful, None otherwise
        """
        user = self.get_user_by_username(username)
        
        if not user:
            logger.warning(f"Authentication failed: User not found - {username}")
            return None
        
        if not verify_password(password, user['password_hash']):
            logger.warning(f"Authentication failed: Invalid password - {username}")
            return None
        
        logger.info(f"User authenticated successfully - {username}")
        return user
    
    def update_last_login(self, user_id: int) -> None:
        """
        Update user's last login time.
        
        Args:
            user_id: User ID
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            now = datetime.utcnow().isoformat()
            cursor.execute(
                "UPDATE users SET last_login = ? WHERE id = ?",
                (now, user_id)
            )
            conn.commit()
            logger.info(f"Updated last login for user ID: {user_id}")
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error updating last login: {e}")
            raise
        finally:
            conn.close()
    
    def log_login(self, user_id: int, ip_address: Optional[str] = None, user_agent: Optional[str] = None) -> None:
        """
        Log user login.
        
        Args:
            user_id: User ID
            ip_address: IP address of login
            user_agent: User agent string
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            now = datetime.utcnow().isoformat()
            cursor.execute(
                "INSERT INTO login_logs (user_id, login_time, ip_address, user_agent) VALUES (?, ?, ?, ?)",
                (user_id, now, ip_address, user_agent)
            )
            conn.commit()
            logger.info(f"Logged login for user ID: {user_id}")
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error logging login: {e}")
        finally:
            conn.close()
    
    def create_user(self, user_data: UserCreate) -> int:
        """
        Create a new user.
        
        Args:
            user_data: User creation data
            
        Returns:
            Created user ID
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            now = datetime.utcnow().isoformat()
            password_hash = get_password_hash(user_data.password)
            
            cursor.execute(
                "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
                (user_data.username, password_hash, user_data.role, now)
            )
            conn.commit()
            
            user_id = cursor.lastrowid
            logger.info(f"Created user: {user_data.username} (ID: {user_id})")
            return user_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error creating user: {e}")
            raise
        finally:
            conn.close()
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> bool:
        """
        Update user.
        
        Args:
            user_id: User ID to update
            user_data: User update data
            
        Returns:
            True if successful
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            updates = []
            params = []
            
            if user_data.password is not None:
                updates.append("password_hash = ?")
                params.append(get_password_hash(user_data.password))
            
            if user_data.role is not None:
                updates.append("role = ?")
                params.append(user_data.role)
            
            if not updates:
                return True
            
            params.append(user_id)
            query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
            
            cursor.execute(query, params)
            conn.commit()
            
            logger.info(f"Updated user ID: {user_id}")
            return True
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error updating user: {e}")
            raise
        finally:
            conn.close()
    
    def delete_user(self, user_id: int) -> bool:
        """
        Delete user and all associated data.
        
        Args:
            user_id: User ID to delete
            
        Returns:
            True if successful
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Delete user (cascades to sessions, messages, images, etc.)
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            
            logger.info(f"Deleted user ID: {user_id}")
            return True
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error deleting user: {e}")
            raise
        finally:
            conn.close()
    
    def list_users(self, search: Optional[str] = None) -> List[UserResponse]:
        """
        List all users with optional search.
        
        Args:
            search: Search term for username
            
        Returns:
            List of users
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            if search:
                cursor.execute(
                    "SELECT id, username, role, created_at, last_login FROM users WHERE username LIKE ? ORDER BY created_at DESC",
                    (f"%{search}%",)
                )
            else:
                cursor.execute(
                    "SELECT id, username, role, created_at, last_login FROM users ORDER BY created_at DESC"
                )
            
            rows = cursor.fetchall()
            users = []
            
            for row in rows:
                users.append(UserResponse(
                    id=row['id'],
                    username=row['username'],
                    role=row['role'],
                    created_at=row['created_at'],
                    last_login=row['last_login']
                ))
            
            return users
            
        finally:
            conn.close()
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> bool:
        """
        Change user password.
        
        Args:
            user_id: User ID
            old_password: Current password
            new_password: New password
            
        Returns:
            True if successful
        """
        user = self.get_user_by_id(user_id)
        if not user:
            logger.warning(f"User not found for password change: {user_id}")
            return False
        
        if not verify_password(old_password, user['password_hash']):
            logger.warning(f"Invalid old password for user ID: {user_id}")
            return False
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            new_password_hash = get_password_hash(new_password)
            cursor.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (new_password_hash, user_id)
            )
            conn.commit()
            
            logger.info(f"Password changed for user ID: {user_id}")
            return True
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error changing password: {e}")
            raise
        finally:
            conn.close()


# Global user service instance
user_service = UserService()
