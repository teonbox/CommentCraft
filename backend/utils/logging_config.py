import logging
from pathlib import Path

def setup_logging():
    """Configure logging for the application"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Set more verbose logging for our modules
    logging.getLogger('services').setLevel(logging.INFO)
    logging.getLogger('api').setLevel(logging.INFO)
    logging.getLogger('strategies').setLevel(logging.INFO)
    
    # Reduce noise from external libraries
    logging.getLogger('boto3').setLevel(logging.WARNING)
    logging.getLogger('botocore').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
