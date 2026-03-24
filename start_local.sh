#!/bin/bash
# start_local.sh - Start CAPD Advanced System Services

WORKDIR="/home/jambo/CAPD-System"
PID_FILE="$WORKDIR/.capd_pids"

# Clear existing PIDs if they exist
> "$PID_FILE"

echo "============================================="
echo "🚀 Booting CAPD Advanced System Services..."
echo "============================================="

# 1. Start Python Backend API (Includes AI Core & Database connection)
echo "[1/2] Starting Backend API (FastAPI, SQLite, AI Engine)..."
source "$WORKDIR/backend/python-engine/venv/bin/activate"
cd "$WORKDIR/backend/python-engine"
uvicorn app.main:app --host 0.0.0.0 --port 8000 > "$WORKDIR/backend.log" 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID >> "$PID_FILE"
echo "      ✅ Backend running on PID: $BACKEND_PID"

# Wait a moment for backend to initialize
sleep 2

# 2. Start React Frontend
echo "[2/2] Starting React Frontend (Vite)..."
cd "$WORKDIR/frontend"
npm run dev -- --host 0.0.0.0 > "$WORKDIR/frontend.log" 2>&1 &
FRONTEND_PID=$!
echo $FRONTEND_PID >> "$PID_FILE"
echo "      ✅ Frontend running on PID: $FRONTEND_PID"

echo ""
echo "============================================="
echo "✨ All Services Started Successfully!"
echo ""
echo "🔗 Frontend App: http://localhost:5173"
echo "🔗 Backend API:  http://localhost:8000/docs"
echo ""
echo "📝 Logs are being written to backend.log and frontend.log"
echo "🛑 To stop all services, run: ./stop_local.sh"
echo "============================================="
