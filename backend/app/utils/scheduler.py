"""Scheduler for background tasks."""
import logging
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.core.config import config
from app.services.session_service import session_service

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()

def cleanup_old_sessions():
    """Scheduled task to cleanup old sessions."""
    logger.info("Running scheduled session cleanup")
    try:
        deleted_count = session_service.cleanup_old_sessions()
        logger.info(f"Scheduled cleanup completed: {deleted_count} sessions deleted")
    except Exception as e:
        logger.error(f"Error during scheduled cleanup: {e}")

def start_scheduler():
    """Start the scheduler."""
    # Add cleanup job
    scheduler.add_job(
        cleanup_old_sessions,
        'interval',
        minutes=config.cleanup_interval_minutes,
        id='cleanup_sessions',
        name='Cleanup old sessions'
    )
    
    scheduler.start()
    logger.info(f"Scheduler started. Cleanup will run every {config.cleanup_interval_minutes} minutes")

def stop_scheduler():
    """Stop the scheduler."""
    scheduler.shutdown()
    logger.info("Scheduler stopped")
