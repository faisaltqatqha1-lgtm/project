@echo off
chcp 65001 >nul
title Khadamak - Run App
cd /d "%~dp0"

echo ========================================
echo   خدّامك Khadamak - Starting...
echo ========================================
echo.

REM --- إعداد الخادم (Backend) ---
if not exist "backend\venv\Scripts\python.exe" (
    echo [1/4] Creating Python virtual environment...
    python -m venv backend\venv
    if errorlevel 1 (
        echo ERROR: Python not found. Install Python 3.10+ from https://python.org
        pause
        exit /b 1
    )
)

echo [2/4] Installing backend packages...
backend\venv\Scripts\pip install -q -r backend\requirements.txt
if errorlevel 1 (
    echo WARNING: Some packages failed. Trying minimal install...
    backend\venv\Scripts\pip install -q Django djangorestframework djangorestframework-simplejwt django-cors-headers django-filter channels daphne Pillow python-decouple drf-spectacular phonenumbers django-phonenumber-field
)

if not exist "backend\.env" (
    echo Creating backend\.env from example...
    copy "backend\.env.example" "backend\.env" >nul
)

echo [3/4] Database migrate + seed...
cd backend
call venv\Scripts\activate.bat
python manage.py makemigrations accounts services orders chat notifications payments --noinput 2>nul
python manage.py migrate --noinput
if errorlevel 1 (
    echo Resetting database...
    del /f /q db.sqlite3 2>nul
    python manage.py migrate --noinput
)
python manage.py seed_data
cd ..

REM --- إعداد الواجهة (Frontend) ---
if not exist "frontend\node_modules" (
    echo [4/4] Installing frontend packages - first time only, may take 2-5 min...
    cd frontend
    if exist "package-lock.json" (
        call npm ci
    ) else (
        call npm install
    )
    cd ..
) else (
    echo [4/4] Frontend packages OK - skipping npm install.
)

echo.
echo Starting servers in new windows...
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:5173
echo   API Docs: http://localhost:8000/api/docs/
echo.

start "Khadamak Backend" cmd /k "%~dp0scripts\start-backend.bat"

timeout /t 3 /nobreak >nul

start "Khadamak Frontend" cmd /k "%~dp0scripts\start-frontend.bat"

echo Done! Open http://localhost:5173 in your browser.
echo.
echo Demo accounts:
echo   admin / admin123456
echo   customer1 / test123456
echo   provider_plumber1 / test123456
echo.
pause
