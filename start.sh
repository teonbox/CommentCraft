#!/bin/bash

# CommentCraft Startup Script
# Starts the FastAPI backend server (serves both API and frontend)

cd "$(dirname "$0")/backend"

echo "Starting CommentCraft API Server..."
echo "API Documentation: http://localhost:8000/docs"
echo "Application: http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 main.py
