@echo off
title ManuscriptTrust AI Backend
echo Starting ManuscriptTrust AI Backend...
cd /d "%~dp0manuscripttrust-ai\manuscripttrust-ai\backend"
venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8001 --reload
pause

