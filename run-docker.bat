@echo off
chcp 65001 >nul
title Khadamak Docker
cd /d "%~dp0"
set COMPOSE_PROJECT_NAME=khadamak

echo ========================================
echo   خدّامك — Docker (full stack)
echo ========================================
echo.

docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not installed or not running.
    echo Install Docker Desktop: https://www.docker.com/products/docker-desktop/
    pause
    exit /b 1
)

echo Building and starting containers...
echo This may take several minutes on first run.
echo.

docker compose up --build -d

if errorlevel 1 (
    echo.
    echo FAILED. Check: docker compose logs -f
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Ready!
echo   App:      http://localhost:8080
echo   API:      http://localhost:8000/api/
echo   API Docs: http://localhost:8000/api/docs/
echo   Admin:    http://localhost:8000/admin/
echo.
echo   Demo accounts:
echo     admin / admin123456
echo     customer1 / test123456
echo     provider_plumber1 / test123456
echo.
echo   Logs:  docker compose logs -f
echo   Stop:  docker compose down
echo ========================================
echo.
pause
