@echo off
REM AI Concierge Service - Development Server Launcher (Windows)

echo Starting AI Concierge Service...
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies if needed
if not exist "venv\.installed" (
    echo Installing dependencies...
    pip install -r requirements.txt
    type nul > venv\.installed
)

REM Check for .env file
if not exist ".env" (
    echo No .env file found. Creating from example...
    copy env.example .env
    echo Please edit .env with your API keys!
    echo.
)

REM Start the server
echo Starting FastAPI server...
echo API Documentation: http://localhost:8000/docs
echo Health Check: http://localhost:8000/health
echo.
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
