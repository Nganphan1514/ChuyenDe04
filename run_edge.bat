@echo off
title SleepAlert Edge Vision Unit
cd /d "%~dp0"
if exist ".venv\Scripts\activate.bat" call ".venv\Scripts\activate.bat"
python -m edge_core.main
pause
