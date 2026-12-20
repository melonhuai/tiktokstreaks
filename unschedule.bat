@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
schtasks /Delete /F /TN "TikTokStreaks"
pause
