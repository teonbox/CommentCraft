import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict
from passlib.context import CryptContext
from app.config import config
from app.logger import logger


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class Database:
    def __init__(self):
        self.db_path = config.database.db_path
        self._ensure_db_dir()
        self._init_db()
    
    def _ensure_db_dir(self):
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
    
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_db(self):
        """Initialize database tables and default data"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Login logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS login_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                ip_address TEXT,
                login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        """)
        
        # Prompt templates table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompt_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                prompt_type TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT NOT NULL,
                UNIQUE(platform, prompt_type)
            )
        """)
        
        # Prompt template versions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompt_template_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prompt_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT NOT NULL,
                FOREIGN KEY (prompt_id) REFERENCES prompt_templates (id) ON DELETE CASCADE
            )
        """)
        
        conn.commit()
        
        # Create default users
        self._create_default_users(conn)
        
        # Create default prompt templates
        self._create_default_prompts(conn)
        
        conn.close()
        logger.info("Database initialized successfully")
    
    def _create_default_users(self, conn):
        """Create default test and admin users"""
        cursor = conn.cursor()
        
        # Check if users already exist
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] > 0:
            return
        
        users = [
            ("test", "test", "user"),
            ("admin", "admin", "admin")
        ]
        
        for username, password, role in users:
            password_hash = pwd_context.hash(password)
            cursor.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, password_hash, role)
            )
        
        conn.commit()
        logger.info("Default users created successfully")
    
    def _create_default_prompts(self, conn):
        """Create default prompt templates"""
        cursor = conn.cursor()
        
        # Check if prompts already exist
        cursor.execute("SELECT COUNT(*) FROM prompt_templates")
        if cursor.fetchone()[0] > 0:
            return
        
        prompts = [
            # Title generation prompts
            ("dianping_food", "title", """根据用户上传的图片和描述，生成一个简短的大众点评美食评论标题（10-20字）。
标题应该：
1. 突出主要菜品或餐厅特色
2. 简洁有力，吸引眼球
3. 不要使用过于夸张的词汇

图片信息: {images}
用户描述: {description}

请只返回标题文本，不要有其他解释。"""),
            
            ("dianping_hotel", "title", """根据用户上传的图片和描述，生成一个简短的大众点评酒店民宿评论标题（10-20字）。
标题应该：
1. 突出酒店/民宿的主要特点
2. 简洁有力，吸引眼球
3. 不要使用过于夸张的词汇

图片信息: {images}
用户描述: {description}

请只返回标题文本，不要有其他解释。"""),
            
            ("ctrip", "title", """根据用户上传的图片和描述，生成一个简短的携程旅游评论标题（10-20字）。
标题应该：
1. 突出景点特色或旅行体验
2. 简洁有力，吸引眼球
3. 不要使用过于夸张的词汇

图片信息: {images}
用户描述: {description}

请只返回标题文本，不要有其他解释。"""),
            
            ("jd_taobao", "title", """根据用户上传的图片和描述，生成一个简短的京东/淘宝商品评论标题（10-20字）。
标题应该：
1. 突出商品特点或使用感受
2. 简洁有力，吸引眼球
3. 不要使用过于夸张的词汇

图片信息: {images}
用户描述: {description}

请只返回标题文本，不要有其他解释。"""),
            
            # Comment generation prompts
            ("dianping_food", "comment", """你是一个大众点评美食评论写手。请根据用户提供的图片和描述，生成一条高质量的美食评论。

评论要求：
1. 字数：100-300字
2. 风格：生活化、接地气、有温度
3. 内容：强调美食口味、环境氛围、服务体验
4. 包含元素：菜品推荐、人均消费、就餐场景
5. 评价类型：{comment_type}

图片信息: {images}
用户描述: {description}

请生成评论内容，语言要自然流畅，像真实用户撰写的一样。"""),
            
            ("dianping_hotel", "comment", """你是一个大众点评酒店民宿评论写手。请根据用户提供的图片和描述，生成一条高质量的酒店民宿评论。

评论要求：
1. 字数：100-300字
2. 风格：生活化、接地气、有温度
3. 内容：强调住宿环境、设施服务、地理位置
4. 包含元素：房间设施、服务质量、周边环境、性价比
5. 评价类型：{comment_type}

图片信息: {images}
用户描述: {description}

请生成评论内容，语言要自然流畅，像真实用户撰写的一样。"""),
            
            ("ctrip", "comment", """你是一个携程旅游评论写手。请根据用户提供的图片和描述，生成一条高质量的旅游评论。

评论要求：
1. 字数：150-400字
2. 风格：详细描述、攻略性强
3. 内容：突出景点特色、旅行体验、实用信息
4. 包含元素：交通方式、游玩时长、最佳时间、注意事项
5. 评价类型：{comment_type}

图片信息: {images}
用户描述: {description}

请生成评论内容，要有攻略性，对其他游客有参考价值。"""),
            
            ("jd_taobao", "comment", """你是一个京东/淘宝商品评论写手。请根据用户提供的图片和描述，生成一条高质量的商品评论。

评论要求：
1. 字数：50-200字
2. 风格：客观评价、细节描述
3. 内容：关注商品质量、物流速度、性价比
4. 包含元素：商品外观、使用感受、卖家服务、物流评价
5. 评价类型：{comment_type}

图片信息: {images}
用户描述: {description}

请生成评论内容，要客观真实，突出商品细节。""")
        ]
        
        for platform, prompt_type, content in prompts:
            cursor.execute(
                "INSERT INTO prompt_templates (platform, prompt_type, content, created_by) VALUES (?, ?, ?, ?)",
                (platform, prompt_type, content, "system")
            )
            prompt_id = cursor.lastrowid
            # Create initial version
            cursor.execute(
                "INSERT INTO prompt_template_versions (prompt_id, content, created_by) VALUES (?, ?, ?)",
                (prompt_id, content, "system")
            )
        
        conn.commit()
        logger.info("Default prompt templates created successfully")
    
    # User operations
    def create_user(self, username: str, password: str, role: str = "user") -> Optional[int]:
        """Create a new user"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            password_hash = pwd_context.hash(password)
            cursor.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, password_hash, role)
            )
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            logger.info(f"User created: {username}")
            return user_id
        except sqlite3.IntegrityError:
            logger.warning(f"User already exists: {username}")
            return None
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None
    
    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, role, created_at FROM users ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def search_users(self, query: str) -> List[Dict]:
        """Search users by username"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, role, created_at FROM users WHERE username LIKE ? ORDER BY created_at DESC",
            (f"%{query}%",)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def update_user_password(self, user_id: int, new_password: str) -> bool:
        """Update user password"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            password_hash = pwd_context.hash(new_password)
            cursor.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (password_hash, user_id)
            )
            conn.commit()
            conn.close()
            logger.info(f"Password updated for user ID: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update password for user ID {user_id}: {e}")
            return False
    
    def update_user_role(self, user_id: int, role: str) -> bool:
        """Update user role"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE users SET role = ? WHERE id = ?",
                (role, user_id)
            )
            conn.commit()
            conn.close()
            logger.info(f"Role updated for user ID: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update role for user ID {user_id}: {e}")
            return False
    
    def delete_user(self, user_id: int) -> bool:
        """Delete user"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            conn.close()
            logger.info(f"User deleted: ID {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete user ID {user_id}: {e}")
            return False
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def log_login(self, user_id: int, ip_address: str):
        """Log user login"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO login_logs (user_id, ip_address) VALUES (?, ?)",
                (user_id, ip_address)
            )
            conn.commit()
            conn.close()
            logger.info(f"Login logged for user ID: {user_id} from IP: {ip_address}")
        except Exception as e:
            logger.error(f"Failed to log login for user ID {user_id}: {e}")
    
    # Prompt template operations
    def get_prompt_template(self, platform: str, prompt_type: str) -> Optional[Dict]:
        """Get prompt template by platform and type"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM prompt_templates WHERE platform = ? AND prompt_type = ?",
            (platform, prompt_type)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None
    
    def get_all_prompt_templates(self) -> List[Dict]:
        """Get all prompt templates"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM prompt_templates ORDER BY platform, prompt_type")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def update_prompt_template(self, platform: str, prompt_type: str, content: str, updated_by: str) -> bool:
        """Update prompt template and create version"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Update the template
            cursor.execute(
                "UPDATE prompt_templates SET content = ?, created_by = ?, created_at = CURRENT_TIMESTAMP WHERE platform = ? AND prompt_type = ?",
                (content, updated_by, platform, prompt_type)
            )
            
            # Get prompt_id
            cursor.execute(
                "SELECT id FROM prompt_templates WHERE platform = ? AND prompt_type = ?",
                (platform, prompt_type)
            )
            row = cursor.fetchone()
            if row:
                prompt_id = row[0]
                # Create version
                cursor.execute(
                    "INSERT INTO prompt_template_versions (prompt_id, content, created_by) VALUES (?, ?, ?)",
                    (prompt_id, content, updated_by)
                )
            
            conn.commit()
            conn.close()
            logger.info(f"Prompt template updated: {platform}/{prompt_type}")
            return True
        except Exception as e:
            logger.error(f"Failed to update prompt template {platform}/{prompt_type}: {e}")
            return False
    
    def get_prompt_versions(self, platform: str, prompt_type: str) -> List[Dict]:
        """Get all versions of a prompt template"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT v.* FROM prompt_template_versions v
            JOIN prompt_templates p ON v.prompt_id = p.id
            WHERE p.platform = ? AND p.prompt_type = ?
            ORDER BY v.created_at DESC
        """, (platform, prompt_type))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def rollback_prompt_version(self, version_id: int, updated_by: str) -> bool:
        """Rollback to a specific prompt version"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Get the version content
            cursor.execute("SELECT prompt_id, content FROM prompt_template_versions WHERE id = ?", (version_id,))
            row = cursor.fetchone()
            if not row:
                return False
            
            prompt_id, content = row
            
            # Update the template
            cursor.execute(
                "UPDATE prompt_templates SET content = ?, created_by = ?, created_at = CURRENT_TIMESTAMP WHERE id = ?",
                (content, updated_by, prompt_id)
            )
            
            # Create new version
            cursor.execute(
                "INSERT INTO prompt_template_versions (prompt_id, content, created_by) VALUES (?, ?, ?)",
                (prompt_id, content, updated_by)
            )
            
            conn.commit()
            conn.close()
            logger.info(f"Prompt template rolled back to version {version_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to rollback to version {version_id}: {e}")
            return False


db = Database()
