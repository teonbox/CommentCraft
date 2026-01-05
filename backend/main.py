"""
Main FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from config import config
from models import init_database, get_session_maker
from database import init_default_data
from cleanup_task import start_cleanup_task, stop_cleanup_task
import routers

# Setup logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)
handler = RotatingFileHandler(
    config.get('logging.file', 'logs/app.log'),
    maxBytes=config.get('logging.max_bytes', 10485760),
    backupCount=config.get('logging.backup_count', 5)
)
handler.setFormatter(logging.Formatter(config.get('logging.format')))
logging.basicConfig(level=config.get('logging.level', 'INFO'), handlers=[handler])
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    logger.info("Starting CommentCraft application")
    engine = init_database(f"sqlite:///{config.database_path}")
    app.state.engine = engine
    app.state.SessionLocal = get_session_maker(engine)
    init_default_data(app.state.SessionLocal())
    start_cleanup_task(app.state.SessionLocal)
    yield
    stop_cleanup_task()
    logger.info("Shutting down CommentCraft application")

app = FastAPI(title="CommentCraft", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routers.auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(routers.user_router, prefix="/api/users", tags=["users"])
app.include_router(routers.session_router, prefix="/api/sessions", tags=["sessions"])
app.include_router(routers.comment_router, prefix="/api/comments", tags=["comments"])
app.include_router(routers.prompt_router, prefix="/api/prompts", tags=["prompts"])

frontend_dist = Path("../frontend/dist")
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.server_host, port=config.server_port)
