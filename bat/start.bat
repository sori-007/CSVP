@echo off
REM ==========================================
REM CSVP Project Startup Script (Windows)
REM Launches backend and frontend together
REM ==========================================

REM --- Launch backend ---
cd /d "C:\Users\khand\OneDrive\Desktop\CSVP\backend"

REM Activate Python virtual environment
call env\Scripts\activate

REM Start backend in a new terminal window
start cmd /k "uvicorn main:app --reload"

REM --- Launch frontend ---
cd /d "C:\Users\khand\OneDrive\Desktop\CSVP\frontend"

REM Optional: install dependencies first time only
REM npm install

REM Start frontend in a new terminal window (Create React App)
start cmd /k "npm start"

echo.
echo Backend and Frontend launched!
echo Backend: http://127.0.0.1:8000
echo Frontend: http://localhost:3000
pause
