#!/bin/bash
# stop_local.sh - Stop CAPD Advanced System Services

WORKDIR="/home/jambo/CAPD-System"
PID_FILE="$WORKDIR/.capd_pids"

echo "============================================="
echo "🛑 Stopping CAPD Advanced System Services..."
echo "============================================="

if [ -f "$PID_FILE" ]; then
    while read -r pid; do
        if ps -p $pid > /dev/null; then
            echo "Killing process $pid..."
            kill -15 $pid 2>/dev/null
        else
            echo "Process $pid is already stopped."
        fi
    done < "$PID_FILE"
    
    # Optionally, also kill lingering Vite/Python processes if they escaped the tree
    echo "Cleaning up lingering node/python background processes..."
    pkill -f "uvicorn app.main:app"
    pkill -f "vite"
    
    rm "$PID_FILE"
    echo "✅ All registered services have been shut down."
else
    echo "⚠️ No PID file found (.capd_pids). Ensuring rogue processes are killed manually..."
    pkill -f "uvicorn app.main:app"
    pkill -f "vite"
    echo "✅ Cleanup complete."
fi

echo "============================================="
