from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from apscheduler.schedulers.background import BackgroundScheduler
from contextlib import asynccontextmanager
import os

from app.api import auth, users, sessions, prompts
from app.services.session_service import session_service
from app.config import config
from app.logger import logger


# Scheduler for cleanup tasks
scheduler = BackgroundScheduler()


def cleanup_task():
    """Scheduled task to cleanup expired sessions"""
    logger.info("Running scheduled session cleanup")
    count = session_service.cleanup_expired_sessions()
    logger.info(f"Scheduled cleanup completed: {count} sessions cleaned")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("Starting CommentCraft application")
    
    # Start scheduler
    scheduler.add_job(
        cleanup_task,
        'interval',
        minutes=config.session.cleanup_interval_minutes,
        id='cleanup_sessions'
    )
    scheduler.start()
    logger.info(f"Scheduler started: cleanup every {config.session.cleanup_interval_minutes} minutes")
    
    yield
    
    # Shutdown
    scheduler.shutdown()
    logger.info("CommentCraft application stopped")


app = FastAPI(
    title="CommentCraft API",
    description="Intelligent comment generator API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["sessions"])
app.include_router(prompts.router, prefix="/api/prompts", tags=["prompts"])


# Serve uploaded images
@app.get("/api/images/{session_id}/{filename}")
async def get_image(session_id: int, filename: str):
    """Serve uploaded images"""
    image_path = session_service.get_image_path(f"{session_id}/{filename}")
    
    if not os.path.exists(image_path):
        raise HTTPException(status_code=404, detail="Image not found")
    
    return FileResponse(image_path)


# Serve frontend static files
frontend_path = config.server.frontend_path
if os.path.exists(frontend_path):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_path, "assets")), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Serve frontend files"""
        file_path = os.path.join(frontend_path, full_path)
        
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        
        # For SPA, return index.html for all routes
        index_path = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        
        raise HTTPException(status_code=404, detail="Not found")
else:
    logger.warning(f"Frontend path not found: {frontend_path}")


@app.get("/")
async def root():
    """Root endpoint"""
    index_path = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "CommentCraft API", "status": "running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=config.server.host,
        port=config.server.port,
        reload=True
    )
