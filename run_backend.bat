@echo off
title SleepAlert Backend API
cd /d "%~dp0"
if exist ".venv\Scripts\activate.bat" call ".venv\Scripts\activate.bat"
set DISABLE_SQLALCHEMY_CEXT=1
python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
pause
