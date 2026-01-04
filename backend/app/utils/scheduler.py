"""
Background scheduler for periodic tasks.
"""
import logging
from threading import Thread, Event
from datetime import datetime
import time

from app.core.config import config
from app.services.session_service import session_service

logger = logging.getLogger(__name__)


class Scheduler:
    """Background scheduler for periodic tasks."""
    
    def __init__(self):
        """Initialize scheduler."""
        self.thread = None
        self.stop_event = Event()
    
    def _cleanup_task(self):
        """Periodic cleanup task."""
        while not self.stop_event.is_set():
            try:
                logger.info("Running automatic session cleanup...")
                count = session_service.cleanup_expired_sessions()
                logger.info(f"Automatic cleanup completed: {count} sessions removed")
                
            except Exception as e:
                logger.error(f"Error during automatic cleanup: {e}")
            
            # Wait for next interval
            self.stop_event.wait(config.auto_cleanup_interval_minutes * 60)
    
    def start(self):
        """Start the scheduler."""
        if self.thread is not None and self.thread.is_alive():
            logger.warning("Scheduler is already running")
            return
        
        self.stop_event.clear()
        self.thread = Thread(target=self._cleanup_task, daemon=True)
        self.thread.start()
        logger.info(f"Scheduler started (cleanup interval: {config.auto_cleanup_interval_minutes} minutes)")
    
    def stop(self):
        """Stop the scheduler."""
        if self.thread is None or not self.thread.is_alive():
            logger.warning("Scheduler is not running")
            return
        
        logger.info("Stopping scheduler...")
        self.stop_event.set()
        self.thread.join(timeout=5)
        logger.info("Scheduler stopped")


# Global scheduler instance
scheduler = Scheduler()


def start_scheduler():
    """Start the background scheduler."""
    scheduler.start()


def stop_scheduler():
    """Stop the background scheduler."""
    scheduler.stop()
