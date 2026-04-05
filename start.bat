@echo off
echo Starting the LOTR Soundboard Backend and Frontend...

:: Start the Python backend in a new minimized background window
start "LOTR Backend" /MIN cmd /c "cd backend && python -m uvicorn main:app --port 8000"

:: Start the Vite frontend in a new minimized background window
start "LOTR Frontend" /MIN cmd /c "cd frontend && npm run dev"

:: Give the servers a couple of seconds to boot up
timeout /t 3 /nobreak > NUL

:: Open the default web browser to the application
start http://localhost:5173

echo.
echo Soundboard launched!
echo Note: To completely shut down the servers later, you can close the two minimized console windows.
