@echo off
REM Installation script for IV Housing Platform backend dependencies (Windows)

echo Installing IV Housing Platform dependencies...
echo.

REM Check if virtual environment is activated
if "%VIRTUAL_ENV%"=="" (
    echo ⚠️  Virtual environment not detected!
    echo Please activate your virtual environment first:
    echo   venv\Scripts\activate
    echo.
    pause
    exit /b 1
)

REM Upgrade pip first
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo.
echo Installing dependencies from requirements.txt...
pip install -r requirements.txt

REM Verify installation
echo.
echo Verifying installation...
python -c "import fastapi; import uvicorn; import sqlalchemy; import pydantic; import bs4; import requests; import geopy; print('✓ All core dependencies installed successfully!')" 2>nul

if %errorlevel% equ 0 (
    echo.
    echo ✅ Installation complete!
    echo.
    echo You can now start the backend server with:
    echo   uvicorn app.main:app --reload
) else (
    echo.
    echo ⚠️  Some dependencies may not be installed correctly.
    echo Please check the error messages above.
)

pause

