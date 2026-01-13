#!/bin/bash

# CommentCraft Setup Script
# This script sets up both backend and frontend for the CommentCraft application

set -e

echo "================================"
echo "CommentCraft Setup Script"
echo "================================"
echo ""

# Check Python
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo "✓ Found: $PYTHON_VERSION"
echo ""

# Check pip
echo "Checking pip installation..."
if ! command -v pip3 &> /dev/null && ! python3 -m pip --version &> /dev/null; then
    echo "Error: pip is not installed"
    echo "Please install pip first:"
    echo "  curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py"
    echo "  python3 get-pip.py"
    exit 1
fi
echo "✓ pip is installed"
echo ""

# Check Node.js
echo "Checking Node.js installation..."
if ! command -v node &> /dev/null; then
    echo "Error: Node.js is not installed"
    echo "Please install Node.js 16+ from https://nodejs.org/"
    exit 1
fi
NODE_VERSION=$(node --version)
echo "✓ Found: Node.js $NODE_VERSION"
echo ""

# Check npm
echo "Checking npm installation..."
if ! command -v npm &> /dev/null; then
    echo "Error: npm is not installed"
    exit 1
fi
NPM_VERSION=$(npm --version)
echo "✓ Found: npm $NPM_VERSION"
echo ""

# Install backend dependencies
echo "================================"
echo "Installing Backend Dependencies"
echo "================================"
cd backend
pip3 install -r requirements.txt
echo "✓ Backend dependencies installed"
echo ""

# Install frontend dependencies
echo "================================"
echo "Installing Frontend Dependencies"
echo "================================"
cd ../frontend
npm install
echo "✓ Frontend dependencies installed"
echo ""

# Build frontend
echo "================================"
echo "Building Frontend"
echo "================================"
npm run build
echo "✓ Frontend built successfully"
echo ""

# Create data directory
echo "================================"
echo "Creating Data Directory"
echo "================================"
cd ..
mkdir -p data
echo "✓ Data directory created"
echo ""

echo "================================"
echo "Setup Complete!"
echo "================================"
echo ""
echo "To start the application:"
echo ""
echo "  cd backend"
echo "  python3 main.py"
echo ""
echo "Then open http://localhost:8000 in your browser"
echo ""
echo "For development with hot reload:"
echo ""
echo "  Terminal 1 - Backend:"
echo "    cd backend"
echo "    python3 main.py"
echo ""
echo "  Terminal 2 - Frontend:"
echo "    cd frontend"
echo "    npm run dev"
echo ""
echo "  Then open http://localhost:5173"
echo ""
