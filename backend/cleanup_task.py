"""Background task for cleaning up expired sessions."""
import threading
import time
import logging
from session_service import session_service
from config import config

logger = logging.getLogger(__name__)
cleanup_thread = None
stop_event = threading.Event()

def cleanup_worker(session_maker):
    """Worker function for cleanup task."""
    interval = config.cleanup_interval_minutes * 60
    while not stop_event.wait(interval):
        try:
            db = session_maker()
            count = session_service.cleanup_expired_sessions(db)
            db.close()
            logger.info(f"Cleanup task completed: {count} sessions removed")
        except Exception as e:
            logger.error(f"Cleanup task error: {e}")

def start_cleanup_task(session_maker):
    """Start background cleanup task."""
    global cleanup_thread
    stop_event.clear()
    cleanup_thread = threading.Thread(target=cleanup_worker, args=(session_maker,), daemon=True)
    cleanup_thread.start()
    logger.info("Started cleanup task")

def stop_cleanup_task():
    """Stop background cleanup task."""
    global cleanup_thread
    if cleanup_thread:
        stop_event.set()
        cleanup_thread.join(timeout=5)
        logger.info("Stopped cleanup task")
