"""FastAPI dependencies."""
from fastapi import Depends, Request
from sqlalchemy.orm import Session as DBSession
from auth import get_current_user, get_current_admin_user
from models import User

def get_db(request: Request):
    """Get database session."""
    db = request.app.state.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def current_user(credentials=Depends(lambda: None), db: DBSession = Depends(get_db)):
    """Get current user with database session."""
    from auth import security
    return get_current_user(credentials=Depends(security), db=db)

def admin_user(user: User = Depends(current_user)):
    """Get current admin user."""
    return get_current_admin_user(user)
