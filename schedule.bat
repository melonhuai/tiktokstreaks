@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
echo What time should it run every night? Use 24-hour time, like 17:00 or 21:30
set /p WHEN="> "
if "%WHEN%"=="" set WHEN=22:00
schtasks /Create /F /SC DAILY /TN "TikTokStreaks" /ST %WHEN% /TR "\"%~dp0.venv\Scripts\pythonw.exe\" \"%~dp0streaks.py\" --jitter 50"
if errorlevel 1 (echo Could not schedule it. Check the time format, like 17:00.) else (echo Scheduled! It runs every night around %WHEN%. Keep your PC on and awake then.)
echo To stop it, double-click unschedule.bat
pause
