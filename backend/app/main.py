"""
Main FastAPI application.
"""
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn

from app.core.config import config
from app.core.logging_config import setup_logging
from app.core.database import db
from app.api import api_router
from app.utils.scheduler import start_scheduler, stop_scheduler

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("Starting CommentCraft application...")
    
    # Initialize database
    try:
        db.init_database()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise
    
    # Ensure required directories exist
    Path(config.data_dir).mkdir(parents=True, exist_ok=True)
    Path(config.images_dir).mkdir(parents=True, exist_ok=True)
    
    # Start background scheduler
    start_scheduler()
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down CommentCraft application...")
    stop_scheduler()
    logger.info("Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=config.app_name,
    version=config.app_version,
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_allow_origins,
    allow_credentials=config.cors_allow_credentials,
    allow_methods=config.cors_allow_methods,
    allow_headers=config.cors_allow_headers,
)

# Include API routes
app.include_router(api_router)

# Serve static files for frontend
frontend_dist = Path(__file__).parent.parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")
    
    @app.get("/", response_class=FileResponse)
    async def serve_root():
        """Serve frontend index.html"""
        return FileResponse(frontend_dist / "index.html")
    
    @app.get("/{path:path}", response_class=FileResponse)
    async def serve_frontend(path: str):
        """Serve frontend files"""
        file_path = frontend_dist / path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        # For Vue router hash mode, return index.html for unknown routes
        return FileResponse(frontend_dist / "index.html")


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "version": config.app_version}


def main():
    """Run the application."""
    # Setup logging
    setup_logging()
    
    # Run server
    uvicorn.run(
        "app.main:app",
        host=config.app_host,
        port=config.app_port,
        reload=config.app_debug,
        log_level=config.log_level.lower()
    )


if __name__ == "__main__":
    main()
