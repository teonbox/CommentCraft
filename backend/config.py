"""
Configuration module for loading and managing application settings.
"""
import yaml
from pathlib import Path
from typing import Dict, Any


class Config:
    """Application configuration loaded from YAML file."""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self.load()
    
    def load(self):
        """Load configuration from YAML file."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML configuration: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key (supports dot notation)."""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value
    
    @property
    def server_host(self) -> str:
        return self.get('server.host', '0.0.0.0')
    
    @property
    def server_port(self) -> int:
        return self.get('server.port', 8000)
    
    @property
    def database_path(self) -> str:
        return self.get('database.path', 'data/commentcraft.db')
    
    @property
    def session_secret_key(self) -> str:
        return self.get('session.secret_key')
    
    @property
    def session_algorithm(self) -> str:
        return self.get('session.algorithm', 'HS256')
    
    @property
    def access_token_expire_minutes(self) -> int:
        return self.get('session.access_token_expire_minutes', 10080)
    
    @property
    def max_images_per_session(self) -> int:
        return self.get('upload.max_images_per_session', 20)
    
    @property
    def max_image_size_mb(self) -> int:
        return self.get('upload.max_image_size_mb', 5)
    
    @property
    def allowed_extensions(self) -> list:
        return self.get('upload.allowed_extensions', ['.jpg', '.jpeg', '.png', '.gif', '.webp'])
    
    @property
    def upload_storage_path(self) -> str:
        return self.get('upload.storage_path', 'data/uploads')
    
    @property
    def cleanup_interval_minutes(self) -> int:
        return self.get('cleanup.interval_minutes', 10)
    
    @property
    def cleanup_expiry_days(self) -> int:
        return self.get('cleanup.expiry_days', 7)
    
    @property
    def aws_model_id(self) -> str:
        return self.get('aws.model_id', 'us.anthropic.claude-sonnet-4-5-v2:0')
    
    @property
    def aws_region(self) -> str:
        return self.get('aws.region', 'us-east-1')
    
    @property
    def aws_max_tokens(self) -> int:
        return self.get('aws.max_tokens', 4096)
    
    @property
    def aws_temperature(self) -> float:
        return self.get('aws.temperature', 0.7)


# Global configuration instance
config = Config()
