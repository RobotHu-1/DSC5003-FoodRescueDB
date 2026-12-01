@echo off
setlocal
cd /d "%~dp0"
title FoodRescueDB Launcher
if not exist "FoodRescueDB-backend\.env" (
    echo Configure FoodRescueDB-backend\.env using .env.example first.
    pause
    exit /b 1
)
if not exist "FoodRescueDB-backend\.venv\Scripts\python.exe" (
    echo Create the backend .venv and install requirements.txt first. See README.md.
    pause
    exit /b 1
)
if not exist "FoodRescueDB-frontend\node_modules" (
    echo Run npm ci in FoodRescueDB-frontend first.
    pause
    exit /b 1
)
echo Ensure PostgreSQL is running and alembic upgrade head has completed.
start "FoodRescue Backend" /D "%~dp0FoodRescueDB-backend" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
start "FoodRescue Frontend" /D "%~dp0FoodRescueDB-frontend" cmd /k "npm run dev -- --open"
echo Backend: http://127.0.0.1:8000/docs
echo Frontend: http://localhost:5173
pause
