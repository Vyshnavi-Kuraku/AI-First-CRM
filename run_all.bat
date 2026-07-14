@echo off
echo Starting AI-First CRM HCP Module...

:: Launch backend in a new window
echo Starting FastAPI Backend...
start cmd /k "cd backend && .venv\Scripts\activate && python run.py"

:: Launch frontend in a new window
echo Starting React Frontend...
start cmd /k "cd frontend && npm run dev -- --port 3000"

echo.
echo Both servers are starting up! 
echo Once loaded, open your browser to: http://localhost:3000
echo.
pause
