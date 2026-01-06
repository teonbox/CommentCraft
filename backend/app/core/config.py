"""Configuration module for loading application settings."""
import os
import yaml
from pathlib import Path
from typing import Dict, Any, List

class Config:
    """Application configuration class."""
    
    _instance = None
    _config: Dict[str, Any] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
            cls._instance._load_config()
        return cls._instance
    
    def _load_config(self):
        """Load configuration from YAML file."""
        config_path = Path(__file__).parent.parent / "config.yaml"
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key."""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        return value
    
    @property
    def app_name(self) -> str:
        return self.get('app.name', 'CommentCraft')
    
    @property
    def app_version(self) -> str:
        return self.get('app.version', '1.0.0')
    
    @property
    def host(self) -> str:
        return self.get('app.host', '0.0.0.0')
    
    @property
    def port(self) -> int:
        return self.get('app.port', 8000)
    
    @property
    def secret_key(self) -> str:
        return self.get('security.secret_key')
    
    @property
    def algorithm(self) -> str:
        return self.get('security.algorithm', 'HS256')
    
    @property
    def access_token_expire_minutes(self) -> int:
        return self.get('security.access_token_expire_minutes', 10080)
    
    @property
    def cleanup_interval_minutes(self) -> int:
        return self.get('session.cleanup_interval_minutes', 10)
    
    @property
    def max_age_days(self) -> int:
        return self.get('session.max_age_days', 7)
    
    @property
    def max_images_per_session(self) -> int:
        return self.get('session.max_images_per_session', 20)
    
    @property
    def max_image_size_mb(self) -> int:
        return self.get('session.max_image_size_mb', 5)
    
    @property
    def data_dir(self) -> str:
        return self.get('storage.data_dir', '../data')
    
    @property
    def upload_dir(self) -> str:
        return self.get('storage.upload_dir', '../data/uploads')
    
    @property
    def aws_region(self) -> str:
        return self.get('aws.region', 'us-east-1')
    
    @property
    def aws_model_id(self) -> str:
        return self.get('aws.model_id')
    
    @property
    def aws_max_tokens(self) -> int:
        return self.get('aws.max_tokens', 4096)
    
    @property
    def aws_temperature(self) -> float:
        return self.get('aws.temperature', 0.7)
    
    @property
    def platforms(self) -> List[Dict[str, str]]:
        return self.get('platforms', [])
    
    @property
    def logging_config(self) -> Dict[str, Any]:
        return self.get('logging', {})

# Global config instance
config = Config()
