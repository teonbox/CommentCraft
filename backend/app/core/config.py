"""
Configuration management for the application.
"""
import os
import yaml
from pathlib import Path
from typing import Any, Dict


class Config:
    """Application configuration loader and manager."""
    
    def __init__(self, config_file: str = "config.yaml"):
        """
        Initialize configuration.
        
        Args:
            config_file: Path to the configuration file
        """
        self.config_file = config_file
        self._config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from YAML file."""
        config_path = Path(self.config_file)
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_file}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'app.name')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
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
    def app_name(self) -> str:
        """Get application name."""
        return self.get('app.name', 'CommentCraft')
    
    @property
    def app_version(self) -> str:
        """Get application version."""
        return self.get('app.version', '1.0.0')
    
    @property
    def app_host(self) -> str:
        """Get application host."""
        return self.get('app.host', '0.0.0.0')
    
    @property
    def app_port(self) -> int:
        """Get application port."""
        return self.get('app.port', 8000)
    
    @property
    def app_debug(self) -> bool:
        """Get application debug mode."""
        return self.get('app.debug', False)
    
    @property
    def secret_key(self) -> str:
        """Get security secret key."""
        # Allow override from environment variable
        return os.getenv('SECRET_KEY', self.get('security.secret_key'))
    
    @property
    def algorithm(self) -> str:
        """Get JWT algorithm."""
        return self.get('security.algorithm', 'HS256')
    
    @property
    def access_token_expire_minutes(self) -> int:
        """Get access token expiration time in minutes."""
        return self.get('security.access_token_expire_minutes', 10080)
    
    @property
    def remember_me_expire_minutes(self) -> int:
        """Get remember me expiration time in minutes."""
        return self.get('security.remember_me_expire_minutes', 10080)
    
    @property
    def database_path(self) -> str:
        """Get database path."""
        return self.get('database.path', 'data/commentcraft.db')
    
    @property
    def data_dir(self) -> str:
        """Get data directory path."""
        return self.get('storage.data_dir', 'data')
    
    @property
    def images_dir(self) -> str:
        """Get images directory path."""
        return self.get('storage.images_dir', 'data/images')
    
    @property
    def max_image_size_mb(self) -> int:
        """Get maximum image size in MB."""
        return self.get('storage.max_image_size_mb', 5)
    
    @property
    def max_images_per_session(self) -> int:
        """Get maximum number of images per session."""
        return self.get('storage.max_images_per_session', 20)
    
    @property
    def allowed_image_formats(self) -> list:
        """Get allowed image formats."""
        return self.get('storage.allowed_image_formats', ['jpg', 'jpeg', 'png', 'gif', 'webp'])
    
    @property
    def auto_cleanup_interval_minutes(self) -> int:
        """Get auto cleanup interval in minutes."""
        return self.get('session.auto_cleanup_interval_minutes', 10)
    
    @property
    def session_expiry_days(self) -> int:
        """Get session expiry in days."""
        return self.get('session.session_expiry_days', 7)
    
    @property
    def aws_region(self) -> str:
        """Get AWS region."""
        return os.getenv('AWS_REGION', self.get('aws.bedrock.region', 'us-east-1'))
    
    @property
    def bedrock_model_id(self) -> str:
        """Get Bedrock model ID."""
        return self.get('aws.bedrock.model_id', 'us.anthropic.claude-3-5-sonnet-20241022-v2:0')
    
    @property
    def bedrock_max_tokens(self) -> int:
        """Get Bedrock max tokens."""
        return self.get('aws.bedrock.max_tokens', 4096)
    
    @property
    def bedrock_temperature(self) -> float:
        """Get Bedrock temperature."""
        return self.get('aws.bedrock.temperature', 0.7)
    
    @property
    def bedrock_timeout(self) -> int:
        """Get Bedrock timeout in seconds."""
        return self.get('aws.bedrock.timeout_seconds', 30)
    
    @property
    def log_level(self) -> str:
        """Get log level."""
        return self.get('logging.level', 'INFO')
    
    @property
    def log_format(self) -> str:
        """Get log format."""
        return self.get('logging.format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    @property
    def log_file(self) -> str:
        """Get log file path."""
        return self.get('logging.file', 'logs/app.log')
    
    @property
    def log_max_bytes(self) -> int:
        """Get log max bytes."""
        return self.get('logging.max_bytes', 10485760)
    
    @property
    def log_backup_count(self) -> int:
        """Get log backup count."""
        return self.get('logging.backup_count', 5)
    
    @property
    def cors_allow_origins(self) -> list:
        """Get CORS allow origins."""
        return self.get('cors.allow_origins', ['*'])
    
    @property
    def cors_allow_credentials(self) -> bool:
        """Get CORS allow credentials."""
        return self.get('cors.allow_credentials', True)
    
    @property
    def cors_allow_methods(self) -> list:
        """Get CORS allow methods."""
        return self.get('cors.allow_methods', ['*'])
    
    @property
    def cors_allow_headers(self) -> list:
        """Get CORS allow headers."""
        return self.get('cors.allow_headers', ['*'])


# Global config instance
config = Config()
