import logging
import logging.handlers
import os
from app.config import config


def setup_logging():
    """Setup logging configuration with rotation"""
    log_dir = os.path.dirname(config.logging.file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    logger = logging.getLogger()
    logger.setLevel(config.logging.level)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(config.logging.level)
    console_formatter = logging.Formatter(config.logging.format)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        config.logging.file,
        maxBytes=config.logging.max_bytes,
        backupCount=config.logging.backup_count
    )
    file_handler.setLevel(config.logging.level)
    file_formatter = logging.Formatter(config.logging.format)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    return logger


logger = setup_logging()
