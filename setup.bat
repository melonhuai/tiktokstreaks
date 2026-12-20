@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set PY=python
where py >nul 2>nul && set PY=py -3
%PY% --version >nul 2>nul || (echo Python is not installed. Get it from python.org and check "Add Python to PATH". & pause & exit /b 1)
echo Setting up (this takes a few minutes)...
%PY% -m venv .venv
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
".venv\Scripts\python.exe" -m playwright install chromium
echo.
echo Done! Next: double-click login.bat
pause
