"""Logging configuration for the application."""
import logging
import os
from pathlib import Path
from logging.handlers import RotatingFileHandler
from app.core.config import config

def setup_logging():
    """Set up logging configuration."""
    # Create logs directory
    log_file = config.logging_config.get('file', 'logs/app.log')
    log_dir = Path(log_file).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Get logging configuration
    log_level = config.logging_config.get('level', 'INFO')
    log_format = config.logging_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    max_bytes = config.logging_config.get('max_bytes', 10485760)  # 10MB
    backup_count = config.logging_config.get('backup_count', 5)
    
    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level))
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create formatters
    formatter = logging.Formatter(log_format)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(getattr(logging, log_level))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    logger.info("Logging configured successfully")
    return logger
