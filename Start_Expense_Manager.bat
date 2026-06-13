@echo off
setlocal
cd /d %~dp0

echo ==========================================
echo    Expense Manager - Local Startup
echo ==========================================

:: 1. Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python from https://www.python.org/
    pause
    exit /b
)

:: 2. Check for Virtual Environment
if not exist .venv (
    echo [INFO] Virtual environment not found. Creating it now...
    python -m venv .venv
    echo [INFO] Activating and installing requirements...
    call .venv\Scripts\activate
    pip install -r requirements.txt
) else (
    echo [INFO] Activating environment...
    call .venv\Scripts\activate
)

:: 3. Run Migrations
echo [INFO] Ensuring database is up to date...
python manage.py migrate --noinput

:: 4. Open Browser
echo [INFO] Opening Expense Manager in your browser...
start http://127.0.0.1:8000

:: 5. Launch Server
echo [SUCCESS] Server is starting. Keep this window open while using the app.
echo To stop, close this window or press Ctrl+C.
echo ------------------------------------------

python manage.py runserver 0.0.0.0:8000
