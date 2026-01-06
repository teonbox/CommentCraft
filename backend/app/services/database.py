"""Database service using SQLite."""
import sqlite3
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
from app.core.config import config
from app.core.security import get_password_hash
from app.models import User, UserRole, PromptTemplate, LoginLog

logger = logging.getLogger(__name__)

class Database:
    """Database manager using SQLite."""
    
    def __init__(self, db_path: Optional[str] = None):
        """Initialize database."""
        if db_path is None:
            db_dir = Path(config.data_dir)
            db_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(db_dir / "commentcraft.db")
        
        self.db_path = db_path
        self._init_database()
    
    @contextmanager
    def get_connection(self):
        """Get database connection context manager."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    def _init_database(self):
        """Initialize database schema and default data."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            
            # Create prompt templates table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS prompt_templates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    platform TEXT NOT NULL,
                    type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_by TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(platform, type, created_at)
                )
            """)
            
            # Create login logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS login_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    ip_address TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    success INTEGER NOT NULL
                )
            """)
            
            # Create default users if not exist
            cursor.execute("SELECT COUNT(*) as count FROM users")
            if cursor.fetchone()['count'] == 0:
                default_users = [
                    ('test', get_password_hash('test'), 'user'),
                    ('admin', get_password_hash('admin'), 'admin')
                ]
                for username, password_hash, role in default_users:
                    cursor.execute(
                        "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
                        (username, password_hash, role, datetime.utcnow().isoformat())
                    )
                logger.info("Default users created")
            
            # Create default prompt templates if not exist
            cursor.execute("SELECT COUNT(*) as count FROM prompt_templates")
            if cursor.fetchone()['count'] == 0:
                default_prompts = [
                    ('dianping', 'title', '请基于用户提供的描述和图片，生成一个简洁的标题（10-20字），概括这次美食或生活服务体验的核心亮点。'),
                    ('dianping', 'comment', '''你是一个大众点评的资深用户，擅长撰写生活化、接地气、有温度的美食和生活服务评论。

请基于以下内容生成一条大众点评风格的评论（100-300字）：

用户描述：{text}
图片：{images}

要求：
1. 强调美食口味、环境氛围、服务体验
2. 语言风格生活化、接地气、有温度
3. 可以包含菜品推荐、人均消费、就餐场景等元素
4. 字数控制在100-300字之间
5. 语气真诚自然，像朋友间的分享

请直接输出评论内容，不要包含任何解释或标签。'''),
                    
                    ('ctrip', 'title', '请基于用户提供的描述和图片，生成一个简洁的标题（10-20字），概括这次旅行体验的核心特色。'),
                    ('ctrip', 'comment', '''你是一个携程旅游的资深用户，擅长撰写详细、实用、攻略性强的旅游评论。

请基于以下内容生成一条携程旅游风格的评论（150-400字）：

用户描述：{text}
图片：{images}

要求：
1. 突出景点特色、旅行体验、实用信息
2. 语言风格详细描述、攻略性强
3. 包含交通方式、游玩时长、最佳时间、注意事项等元素
4. 字数控制在150-400字之间
5. 提供有价值的旅行建议和参考信息

请直接输出评论内容，不要包含任何解释或标签。'''),
                    
                    ('jd', 'title', '请基于用户提供的描述和图片，生成一个简洁的标题（10-20字），概括这次购物体验的核心评价。'),
                    ('jd', 'comment', '''你是一个京东淘宝的资深买家，擅长撰写客观、细致、实用的商品评价。

请基于以下内容生成一条京东淘宝风格的评论（50-200字）：

用户描述：{text}
图片：{images}

要求：
1. 关注商品质量、物流速度、性价比
2. 语言风格客观评价、细节描述
3. 包含商品外观、使用感受、卖家服务、物流评价等元素
4. 字数控制在50-200字之间
5. 评价具体、有参考价值

请直接输出评论内容，不要包含任何解释或标签。''')
                ]
                
                for platform, ptype, content in default_prompts:
                    cursor.execute(
                        "INSERT INTO prompt_templates (platform, type, content, created_by, created_at) VALUES (?, ?, ?, ?, ?)",
                        (platform, ptype, content, 'system', datetime.utcnow().isoformat())
                    )
                logger.info("Default prompt templates created")
            
            conn.commit()
            logger.info("Database initialized successfully")
    
    # User operations
    def get_user(self, username: str) -> Optional[User]:
        """Get user by username."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            if row:
                return User(
                    username=row['username'],
                    password_hash=row['password_hash'],
                    role=UserRole(row['role']),
                    created_at=datetime.fromisoformat(row['created_at'])
                )
            return None
    
    def create_user(self, username: str, password_hash: str, role: UserRole) -> User:
        """Create a new user."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            created_at = datetime.utcnow().isoformat()
            cursor.execute(
                "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
                (username, password_hash, role.value, created_at)
            )
            logger.info(f"User created: {username}")
            return User(
                username=username,
                password_hash=password_hash,
                role=role,
                created_at=datetime.fromisoformat(created_at)
            )
    
    def update_user(self, username: str, password_hash: Optional[str] = None, role: Optional[UserRole] = None):
        """Update user."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if password_hash:
                cursor.execute("UPDATE users SET password_hash = ? WHERE username = ?", (password_hash, username))
            if role:
                cursor.execute("UPDATE users SET role = ? WHERE username = ?", (role.value, username))
            logger.info(f"User updated: {username}")
    
    def delete_user(self, username: str):
        """Delete user."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE username = ?", (username,))
            logger.info(f"User deleted: {username}")
    
    def list_users(self) -> List[User]:
        """List all users."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
            rows = cursor.fetchall()
            return [
                User(
                    username=row['username'],
                    password_hash=row['password_hash'],
                    role=UserRole(row['role']),
                    created_at=datetime.fromisoformat(row['created_at'])
                )
                for row in rows
            ]
    
    def search_users(self, query: str) -> List[User]:
        """Search users by username."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM users WHERE username LIKE ? ORDER BY created_at DESC",
                (f'%{query}%',)
            )
            rows = cursor.fetchall()
            return [
                User(
                    username=row['username'],
                    password_hash=row['password_hash'],
                    role=UserRole(row['role']),
                    created_at=datetime.fromisoformat(row['created_at'])
                )
                for row in rows
            ]
    
    # Prompt template operations
    def get_prompt_template(self, platform: str, ptype: str) -> Optional[PromptTemplate]:
        """Get the latest prompt template for a platform and type."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM prompt_templates WHERE platform = ? AND type = ? ORDER BY created_at DESC LIMIT 1",
                (platform, ptype)
            )
            row = cursor.fetchone()
            if row:
                return PromptTemplate(
                    id=row['id'],
                    platform=row['platform'],
                    type=row['type'],
                    content=row['content'],
                    created_by=row['created_by'],
                    created_at=datetime.fromisoformat(row['created_at'])
                )
            return None
    
    def create_prompt_template(self, platform: str, ptype: str, content: str, created_by: str) -> PromptTemplate:
        """Create a new prompt template (adds to history)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            created_at = datetime.utcnow().isoformat()
            cursor.execute(
                "INSERT INTO prompt_templates (platform, type, content, created_by, created_at) VALUES (?, ?, ?, ?, ?)",
                (platform, ptype, content, created_by, created_at)
            )
            template_id = cursor.lastrowid
            logger.info(f"Prompt template created: {platform}/{ptype} by {created_by}")
            return PromptTemplate(
                id=template_id,
                platform=platform,
                type=ptype,
                content=content,
                created_by=created_by,
                created_at=datetime.fromisoformat(created_at)
            )
    
    def list_prompt_template_history(self, platform: str, ptype: str) -> List[PromptTemplate]:
        """List all versions of a prompt template."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM prompt_templates WHERE platform = ? AND type = ? ORDER BY created_at DESC",
                (platform, ptype)
            )
            rows = cursor.fetchall()
            return [
                PromptTemplate(
                    id=row['id'],
                    platform=row['platform'],
                    type=row['type'],
                    content=row['content'],
                    created_by=row['created_by'],
                    created_at=datetime.fromisoformat(row['created_at'])
                )
                for row in rows
            ]
    
    def get_prompt_template_by_id(self, template_id: int) -> Optional[PromptTemplate]:
        """Get a specific prompt template by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM prompt_templates WHERE id = ?", (template_id,))
            row = cursor.fetchone()
            if row:
                return PromptTemplate(
                    id=row['id'],
                    platform=row['platform'],
                    type=row['type'],
                    content=row['content'],
                    created_by=row['created_by'],
                    created_at=datetime.fromisoformat(row['created_at'])
                )
            return None
    
    # Login log operations
    def create_login_log(self, username: str, ip_address: str, success: bool = True):
        """Create a login log entry."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            timestamp = datetime.utcnow().isoformat()
            cursor.execute(
                "INSERT INTO login_logs (username, ip_address, timestamp, success) VALUES (?, ?, ?, ?)",
                (username, ip_address, timestamp, 1 if success else 0)
            )
            logger.info(f"Login log created: {username} from {ip_address} - {'success' if success else 'failed'}")

# Global database instance
db = Database()
