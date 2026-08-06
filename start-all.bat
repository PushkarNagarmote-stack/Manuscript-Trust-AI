@echo off
title Launch ManuscriptTrust AI
echo Starting ManuscriptTrust AI Backend and Frontend...
start "ManuscriptTrust Backend" cmd /k "%~dp0start-backend.bat"
start "ManuscriptTrust Frontend" cmd /k "%~dp0start-frontend.bat"
echo.
echo ===================================================
echo   ManuscriptTrust AI launched successfully!
echo   - Frontend: http://localhost:3000
echo   - Backend API Docs: http://localhost:8000/docs
echo ===================================================
echo.
pause
