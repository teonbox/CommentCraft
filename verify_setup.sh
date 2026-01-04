#!/bin/bash

echo "==================================="
echo "CommentCraft Setup Verification"
echo "==================================="
echo ""

# Check Python version
echo "1. Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "   ✓ $PYTHON_VERSION"
else
    echo "   ✗ Python 3 not found"
fi
echo ""

# Check Node.js version
echo "2. Checking Node.js version..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo "   ✓ Node.js $NODE_VERSION"
else
    echo "   ✗ Node.js not found"
fi
echo ""

# Check project structure
echo "3. Checking project structure..."
REQUIRED_DIRS=(
    "backend"
    "backend/app"
    "backend/app/api"
    "backend/app/core"
    "backend/app/models"
    "backend/app/services"
    "backend/app/utils"
    "frontend"
    "frontend/src"
    "frontend/src/api"
    "frontend/src/router"
    "frontend/src/store"
    "frontend/src/views"
    "doc"
    "data"
    "logs"
)

for dir in "${REQUIRED_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "   ✓ $dir/"
    else
        echo "   ✗ $dir/ missing"
    fi
done
echo ""

# Check key files
echo "4. Checking key files..."
REQUIRED_FILES=(
    "README.md"
    "backend/config.yaml"
    "backend/requirements.txt"
    "backend/run.py"
    "backend/app/main.py"
    "frontend/package.json"
    "frontend/vite.config.js"
    "frontend/src/main.js"
    "doc/product.md"
    "doc/api.md"
    "doc/database.md"
    "doc/deployment.md"
)

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "   ✓ $file"
    else
        echo "   ✗ $file missing"
    fi
done
echo ""

# Check backend dependencies
echo "5. Checking backend dependencies..."
if [ -f "backend/requirements.txt" ]; then
    echo "   Backend dependencies listed:"
    grep -E "^[a-zA-Z]" backend/requirements.txt | head -5 | sed 's/^/     - /'
    echo "     ... (see requirements.txt for full list)"
else
    echo "   ✗ requirements.txt not found"
fi
echo ""

# Check frontend dependencies
echo "6. Checking frontend dependencies..."
if [ -f "frontend/package.json" ]; then
    echo "   Frontend dependencies:"
    if command -v jq &> /dev/null; then
        jq -r '.dependencies | keys[]' frontend/package.json | head -5 | sed 's/^/     - /'
    else
        echo "     (Install jq to view dependencies)"
    fi
else
    echo "   ✗ package.json not found"
fi
echo ""

# Summary
echo "==================================="
echo "Verification Complete!"
echo "==================================="
echo ""
echo "Next steps:"
echo "1. Install backend dependencies: cd backend && pip3 install -r requirements.txt"
echo "2. Install frontend dependencies: cd frontend && npm install"
echo "3. Configure AWS credentials for Bedrock"
echo "4. Start backend: cd backend && python3 run.py"
echo "5. Start frontend (dev): cd frontend && npm run dev"
echo "   OR build frontend: cd frontend && npm run build"
echo ""
echo "See README.md for detailed instructions."
echo ""
