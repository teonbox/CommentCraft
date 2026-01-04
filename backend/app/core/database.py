"""
Database management and initialization.
"""
import logging
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

from app.core.config import config
from app.core.security import get_password_hash

logger = logging.getLogger(__name__)


class Database:
    """Database manager for SQLite."""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize database manager.
        
        Args:
            db_path: Path to database file
        """
        self.db_path = db_path or config.database_path
        self._ensure_db_directory()
    
    def _ensure_db_directory(self) -> None:
        """Ensure database directory exists."""
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
    
    def get_connection(self) -> sqlite3.Connection:
        """
        Get a database connection.
        
        Returns:
            SQLite connection
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self) -> None:
        """Initialize database with schema and default data."""
        logger.info("Initializing database...")
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'user',
                    created_at TEXT NOT NULL,
                    last_login TEXT,
                    CONSTRAINT role_check CHECK (role IN ('user', 'admin'))
                )
            """)
            
            # Create sessions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    platform TEXT NOT NULL,
                    title TEXT,
                    status TEXT NOT NULL DEFAULT 'active',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    last_activity_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    CONSTRAINT platform_check CHECK (platform IN ('dianping', 'ctrip', 'jd-taobao'))
                )
            """)
            
            # Create messages table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    message_type TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE,
                    CONSTRAINT role_check CHECK (role IN ('user', 'assistant')),
                    CONSTRAINT message_type_check CHECK (message_type IN ('description', 'title', 'comment', 'optimization'))
                )
            """)
            
            # Create images table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    message_id INTEGER,
                    image_path TEXT NOT NULL,
                    upload_time TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE,
                    FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE
                )
            """)
            
            # Create prompts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS prompts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    platform TEXT NOT NULL,
                    prompt_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    version INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL,
                    created_by INTEGER NOT NULL,
                    is_active INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (created_by) REFERENCES users(id),
                    CONSTRAINT platform_check CHECK (platform IN ('dianping', 'ctrip', 'jd-taobao')),
                    CONSTRAINT prompt_type_check CHECK (prompt_type IN ('title', 'comment'))
                )
            """)
            
            # Create login_logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS login_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    login_time TEXT NOT NULL,
                    ip_address TEXT,
                    user_agent TEXT,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            
            # Create indexes for better performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions(user_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_updated_at ON sessions(updated_at)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_session_id ON messages(session_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_images_session_id ON images(session_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_prompts_platform_type ON prompts(platform, prompt_type)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_login_logs_user_id ON login_logs(user_id)")
            
            conn.commit()
            logger.info("Database schema created successfully")
            
            # Initialize default data
            self._init_default_users(cursor)
            self._init_default_prompts(cursor)
            
            conn.commit()
            logger.info("Database initialized successfully")
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error initializing database: {e}")
            raise
        finally:
            conn.close()
    
    def _init_default_users(self, cursor: sqlite3.Cursor) -> None:
        """Initialize default users."""
        # Check if users already exist
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        
        if count > 0:
            logger.info("Users already exist, skipping default user creation")
            return
        
        now = datetime.utcnow().isoformat()
        
        # Create test user
        test_password_hash = get_password_hash("test")
        cursor.execute(
            "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
            ("test", test_password_hash, "user", now)
        )
        logger.info("Created default user: test")
        
        # Create admin user
        admin_password_hash = get_password_hash("admin")
        cursor.execute(
            "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
            ("admin", admin_password_hash, "admin", now)
        )
        logger.info("Created default admin user: admin")
    
    def _init_default_prompts(self, cursor: sqlite3.Cursor) -> None:
        """Initialize default prompts for each platform."""
        # Check if prompts already exist
        cursor.execute("SELECT COUNT(*) FROM prompts")
        count = cursor.fetchone()[0]
        
        if count > 0:
            logger.info("Prompts already exist, skipping default prompt creation")
            return
        
        now = datetime.utcnow().isoformat()
        
        # Get admin user ID
        cursor.execute("SELECT id FROM users WHERE role = 'admin' LIMIT 1")
        admin_user = cursor.fetchone()
        if not admin_user:
            logger.warning("No admin user found, cannot create default prompts")
            return
        
        admin_id = admin_user[0]
        
        # Dianping prompts
        dianping_title_prompt = """你是一个专业的美食评论专家。根据用户提供的描述和图片，生成一个简洁吸引人的标题（10-20字）。

用户描述：{description}
图片：{images}

要求：
1. 标题要简洁有力，突出核心亮点
2. 体现餐厅或菜品的特色
3. 语言生活化、接地气
4. 10-20字以内

请直接生成标题，不需要其他说明。"""
        
        dianping_comment_prompt = """你是一个专业的美食评论专家。根据用户的描述和图片，生成一篇符合大众点评风格的美食评论。

用户描述：{description}
图片：{images}

评论要求：
1. 语言风格：生活化、接地气、有温度
2. 内容要点：
   - 强调美食口味、环境氛围、服务体验
   - 包含具体的菜品推荐
   - 可以提及人均消费和就餐场景
3. 字数：100-300字
4. 结构清晰，分段描述
5. 真实自然，避免过度夸张

请直接生成评论内容，不需要其他说明。"""
        
        # Ctrip prompts
        ctrip_title_prompt = """你是一个专业的旅游体验分享专家。根据用户提供的描述和图片，生成一个简洁吸引人的标题（10-20字）。

用户描述：{description}
图片：{images}

要求：
1. 标题要突出景点特色或旅行亮点
2. 体现旅游体验的独特之处
3. 语言精炼，富有吸引力
4. 10-20字以内

请直接生成标题，不需要其他说明。"""
        
        ctrip_comment_prompt = """你是一个专业的旅游体验分享专家。根据用户的描述和图片，生成一篇符合携程旅游风格的游记评论。

用户描述：{description}
图片：{images}

评论要求：
1. 语言风格：详细描述、攻略性强
2. 内容要点：
   - 突出景点特色和旅行体验
   - 提供实用信息（交通方式、游玩时长、最佳时间）
   - 包含注意事项和旅游建议
3. 字数：150-400字
4. 结构完整，层次分明
5. 既有感性描述，又有理性分析

请直接生成评论内容，不需要其他说明。"""
        
        # JD-Taobao prompts
        jd_taobao_title_prompt = """你是一个专业的商品评价专家。根据用户提供的描述和图片，生成一个简洁明确的标题（10-20字）。

用户描述：{description}
图片：{images}

要求：
1. 标题要突出商品特点或使用体验
2. 体现商品的核心优势
3. 语言客观、具体
4. 10-20字以内

请直接生成标题，不需要其他说明。"""
        
        jd_taobao_comment_prompt = """你是一个专业的商品评价专家。根据用户的描述和图片，生成一篇符合京东淘宝风格的商品评论。

用户描述：{description}
图片：{images}

评论要求：
1. 语言风格：客观评价、细节描述
2. 内容要点：
   - 关注商品质量、物流速度、性价比
   - 描述商品外观和使用感受
   - 评价卖家服务
3. 字数：50-200字
4. 客观真实，有理有据
5. 突出实用性和购买建议

请直接生成评论内容，不需要其他说明。"""
        
        # Insert prompts
        prompts = [
            ("dianping", "title", dianping_title_prompt, 1, now, admin_id, 1),
            ("dianping", "comment", dianping_comment_prompt, 1, now, admin_id, 1),
            ("ctrip", "title", ctrip_title_prompt, 1, now, admin_id, 1),
            ("ctrip", "comment", ctrip_comment_prompt, 1, now, admin_id, 1),
            ("jd-taobao", "title", jd_taobao_title_prompt, 1, now, admin_id, 1),
            ("jd-taobao", "comment", jd_taobao_comment_prompt, 1, now, admin_id, 1),
        ]
        
        for prompt in prompts:
            cursor.execute(
                """INSERT INTO prompts 
                (platform, prompt_type, content, version, created_at, created_by, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                prompt
            )
        
        logger.info("Created default prompts for all platforms")


# Global database instance
db = Database()
