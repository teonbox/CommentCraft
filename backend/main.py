import logging
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import sys

# Add backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from api.routes import router
from utils.logging_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="CommentCraft API",
    description="AI-powered comment generator for multiple platforms",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api")

# Serve static files (frontend)
dist_dir = Path(__file__).parent.parent / "dist"
if dist_dir.exists():
    app.mount("/assets", StaticFiles(directory=str(dist_dir / "assets")), name="assets")
    logger.info(f"Serving static assets from {dist_dir / 'assets'}")
    
    @app.get("/", response_class=FileResponse)
    async def serve_root():
        """Serve the main index.html"""
        return FileResponse(str(dist_dir / "index.html"))
    
    @app.get("/{full_path:path}", response_class=FileResponse)
    async def serve_spa(full_path: str):
        """Serve SPA - return index.html for all non-API routes"""
        file_path = dist_dir / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        return FileResponse(str(dist_dir / "index.html"))
else:
    logger.warning(f"Frontend dist directory not found at {dist_dir}")
    
    @app.get("/")
    async def root():
        return {
            "message": "CommentCraft API is running",
            "note": "Frontend not built yet. Build frontend and it will be served automatically."
        }


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


@app.on_event("startup")
async def startup_event():
    """Application startup"""
    logger.info("CommentCraft API starting up")
    
    # Create data directory if it doesn't exist
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)
    logger.info(f"Data directory: {data_dir}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown"""
    logger.info("CommentCraft API shutting down")


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting CommentCraft API server")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
