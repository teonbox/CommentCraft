"""Database initialization and default data."""
from sqlalchemy.orm import Session
from models import User, Prompt
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def init_default_data(db: Session):
    """Initialize default users and prompts."""
    # Check if users exist
    if db.query(User).count() == 0:
        # Create default users
        test_user = User(username="test", hashed_password=User.hash_password("test"), is_admin=False)
        admin_user = User(username="admin", hashed_password=User.hash_password("admin"), is_admin=True)
        db.add(test_user)
        db.add(admin_user)
        db.commit()
        logger.info("Created default users: test, admin")
    
    # Check if prompts exist
    if db.query(Prompt).count() == 0:
        prompts = [
            Prompt(platform="dianping", prompt_type="title", content="基于用户描述和图片生成简短标题(不超过20字)", is_active=True),
            Prompt(platform="dianping", prompt_type="comment", content="你是一个大众点评评论专家。根据描述和图片{images}生成100-300字的生活化评论，强调美食口味、环境氛围、服务体验。", is_active=True),
            Prompt(platform="ctrip", prompt_type="title", content="基于用户描述和图片生成简短标题(不超过20字)", is_active=True),
            Prompt(platform="ctrip", prompt_type="comment", content="你是携程旅游评论专家。根据描述和图片{images}生成150-400字的详细攻略性评论，突出景点特色、旅行体验、实用信息。", is_active=True),
            Prompt(platform="jd_taobao", prompt_type="title", content="基于用户描述和图片生成简短标题(不超过20字)", is_active=True),
            Prompt(platform="jd_taobao", prompt_type="comment", content="你是电商评论专家。根据描述和图片{images}生成50-200字的客观评价，关注商品质量、物流速度、性价比。", is_active=True),
        ]
        db.add_all(prompts)
        db.commit()
        logger.info("Created default prompts for all platforms")
