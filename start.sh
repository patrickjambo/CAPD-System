#!/bin/bash
# Master Startup Script for CAPD Advanced System

echo "Starting Fast Python Backend Engine..."
source /home/jambo/CAPD-System/backend/python-engine/venv/bin/activate
cd /home/jambo/CAPD-System/backend/python-engine
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

sleep 2

echo "Starting React Frontend Service..."
cd /home/jambo/CAPD-System/frontend
npm run dev &
FRONTEND_PID=$!

echo ""
echo "============================================="
echo "✅ CAPD Advanced System is RUNNING!"
echo "➡️  Frontend: http://localhost:5173"
echo "➡️  Backend API: http://localhost:8000"
echo "============================================="
echo "Press Ctrl+C to stop both services."

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
