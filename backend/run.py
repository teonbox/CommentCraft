#!/usr/bin/env python3
"""
CommentCraft Application Entry Point.
"""
import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.main import main

if __name__ == "__main__":
    main()
