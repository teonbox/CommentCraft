from pydantic_settings import BaseSettings
from typing import List
import yaml


class ServerConfig(BaseSettings):
    host: str = "0.0.0.0"
    port: int = 8000
    frontend_path: str = "../frontend/dist"


class DatabaseConfig(BaseSettings):
    db_path: str = "data/commentcraft.db"


class DataConfig(BaseSettings):
    sessions_path: str = "data/sessions"
    images_path: str = "data/images"


class SessionConfig(BaseSettings):
    cleanup_interval_minutes: int = 10
    session_expiry_days: int = 7


class AuthConfig(BaseSettings):
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080


class UploadConfig(BaseSettings):
    max_file_size_mb: int = 5
    max_images_per_session: int = 20
    allowed_extensions: List[str] = [".jpg", ".jpeg", ".png", ".gif", ".webp"]


class AWSConfig(BaseSettings):
    region: str = "us-west-2"
    bedrock_model_id: str = "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
    max_tokens: int = 4096
    temperature: float = 0.7


class LoggingConfig(BaseSettings):
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file: str = "logs/app.log"
    max_bytes: int = 10485760
    backup_count: int = 5


class Config:
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, "r") as f:
            config_dict = yaml.safe_load(f)
        
        self.server = ServerConfig(**config_dict.get("server", {}))
        self.database = DatabaseConfig(**config_dict.get("database", {}))
        self.data = DataConfig(**config_dict.get("data", {}))
        self.session = SessionConfig(**config_dict.get("session", {}))
        self.auth = AuthConfig(**config_dict.get("auth", {}))
        self.upload = UploadConfig(**config_dict.get("upload", {}))
        self.aws = AWSConfig(**config_dict.get("aws", {}))
        self.logging = LoggingConfig(**config_dict.get("logging", {}))


config = Config()
