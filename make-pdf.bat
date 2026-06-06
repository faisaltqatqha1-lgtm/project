@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Khadamak - Make PDF

echo Installing PDF tools (first time only)...
python -m pip install reportlab arabic-reshaper python-bidi -q

echo.
echo Generating PDF...
python docs\generate_documentation_pdf.py

if errorlevel 1 (
    echo FAILED. Is Python installed?
    pause
    exit /b 1
)

echo.
echo Done! Open:
echo   docs\Khadamak_Documentation_AR.pdf
echo.
start "" "docs\Khadamak_Documentation_AR.pdf"
pause
