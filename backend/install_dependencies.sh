#!/bin/bash
# Installation script for IV Housing Platform backend dependencies

echo "Installing IV Housing Platform dependencies..."
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  Virtual environment not detected!"
    echo "Please activate your virtual environment first:"
    echo "  source venv/bin/activate  # On macOS/Linux"
    echo "  venv\\Scripts\\activate     # On Windows"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Upgrade pip first
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

# Verify installation
echo ""
echo "Verifying installation..."
python -c "import fastapi; import uvicorn; import sqlalchemy; import pydantic; import bs4; import requests; import geopy; print('✓ All core dependencies installed successfully!')" 2>/dev/null

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Installation complete!"
    echo ""
    echo "You can now start the backend server with:"
    echo "  uvicorn app.main:app --reload"
else
    echo ""
    echo "⚠️  Some dependencies may not be installed correctly."
    echo "Please check the error messages above."
fi

