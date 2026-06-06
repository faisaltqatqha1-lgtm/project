@echo off
echo Stopping Khadamak servers...
taskkill /FI "WINDOWTITLE eq Khadamak Backend*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Khadamak Frontend*" /F >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000" ^| findstr "LISTENING"') do taskkill /PID %%a /F >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173" ^| findstr "LISTENING"') do taskkill /PID %%a /F >nul 2>&1
echo Done.
pause
