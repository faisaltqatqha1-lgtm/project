@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Installing frontend packages...
echo This may take a few minutes on first run.
echo.
call npm install
if errorlevel 1 (
    echo.
    echo Install failed. Trying with legacy SSL fix...
    call npm install --strict-ssl=false
)
if exist "node_modules\.bin\vite.cmd" (
    echo.
    echo SUCCESS! Now run: npm run dev
) else (
    echo.
    echo FAILED. Check your internet or try from another network.
)
pause
