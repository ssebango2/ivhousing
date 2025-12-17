# Installing Dependencies

## Quick Install

### Option 1: Using pip (Recommended)

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Option 2: Using Installation Script

**macOS/Linux:**
```bash
cd backend
source venv/bin/activate
./install_dependencies.sh
```

**Windows:**
```cmd
cd backend
venv\Scripts\activate
install_dependencies.bat
```

## Step-by-Step Installation

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Activate virtual environment:**
   ```bash
   # macOS/Linux
   source venv/bin/activate
   
   # Windows
   venv\Scripts\activate
   ```

3. **Upgrade pip (recommended):**
   ```bash
   pip install --upgrade pip
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Verify Installation

Test that all dependencies are installed:

```bash
python -c "import fastapi; import uvicorn; import sqlalchemy; import pydantic; import bs4; import requests; import geopy; print('All dependencies installed!')"
```

## Common Issues

### Issue: "No module named X"

**Solution:** Make sure you're in the virtual environment:
```bash
# Check if venv is activated (should show path)
which python  # macOS/Linux
where python  # Windows

# If not activated:
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
```

### Issue: pip not found

**Solution:** Install pip or use python -m pip:
```bash
python -m pip install -r requirements.txt
```

### Issue: Permission denied

**Solution:** Don't use sudo. Make sure you're in a virtual environment:
```bash
# Create venv if it doesn't exist
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Issue: lxml installation fails

**Solution:** Install system dependencies first:

**macOS:**
```bash
brew install libxml2 libxslt
```

**Ubuntu/Debian:**
```bash
sudo apt-get install libxml2-dev libxslt1-dev python3-dev
```

**Windows:**
```bash
# Usually works with pip, but if not:
# Download pre-built wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#lxml
```

### Issue: geopy installation fails

**Solution:** Usually works with pip. If not, try:
```bash
pip install --upgrade setuptools
pip install geopy
```

## Dependencies List

The `requirements.txt` includes:

- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **sqlalchemy** - Database ORM
- **pydantic** - Data validation
- **beautifulsoup4** - HTML parsing
- **lxml** - XML/HTML parser
- **requests** - HTTP library
- **geopy** - Geocoding
- **python-multipart** - File uploads
- **aiofiles** - Async file operations
- **python-dotenv** - Environment variables

## Reinstalling Everything

If you're having persistent issues:

```bash
# Remove virtual environment
rm -rf venv  # or rmdir /s venv on Windows

# Create new virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

## Need Help?

If you're still getting errors:

1. Check Python version: `python --version` (should be 3.8+)
2. Make sure virtual environment is activated
3. Try upgrading pip: `pip install --upgrade pip`
4. Install dependencies one by one to identify the problematic package
5. Check the error message for specific missing system libraries

