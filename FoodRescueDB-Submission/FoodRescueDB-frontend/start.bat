@echo off
cd /d "%~dp0"
echo Starting frontend. Ensure the backend is running first.
npm run dev -- --open
pause
