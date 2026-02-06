#!/bin/bash

# SwarmCoordinator Shutdown Script
# This script stops both the backend and frontend services

echo "🛑 Stopping SwarmCoordinator..."
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

STOPPED=0

# Stop Backend
if [ -f logs/backend.pid ]; then
    BACKEND_PID=$(cat logs/backend.pid)
    if ps -p $BACKEND_PID > /dev/null 2>&1; then
        echo "Stopping Backend (PID: $BACKEND_PID)..."
        kill $BACKEND_PID 2>/dev/null || true
        sleep 1
        # Force kill if still running
        if ps -p $BACKEND_PID > /dev/null 2>&1; then
            kill -9 $BACKEND_PID 2>/dev/null || true
        fi
        echo -e "${GREEN}✓${NC} Backend stopped"
        STOPPED=1
    fi
    rm -f logs/backend.pid
else
    echo "No backend PID file found"
fi

# Stop Frontend
if [ -f logs/frontend.pid ]; then
    FRONTEND_PID=$(cat logs/frontend.pid)
    if ps -p $FRONTEND_PID > /dev/null 2>&1; then
        echo "Stopping Frontend (PID: $FRONTEND_PID)..."
        kill $FRONTEND_PID 2>/dev/null || true
        sleep 1
        # Force kill if still running
        if ps -p $FRONTEND_PID > /dev/null 2>&1; then
            kill -9 $FRONTEND_PID 2>/dev/null || true
        fi
        echo -e "${GREEN}✓${NC} Frontend stopped"
        STOPPED=1
    fi
    rm -f logs/frontend.pid
else
    echo "No frontend PID file found"
fi

# Also kill any lingering processes
echo ""
echo "Cleaning up any remaining processes..."
pkill -f "python -m app.main" 2>/dev/null || true
pkill -f "next dev" 2>/dev/null || true

if [ $STOPPED -eq 1 ]; then
    echo ""
    echo -e "${GREEN}✅ SwarmCoordinator stopped successfully${NC}"
else
    echo ""
    echo "No running services found"
fi

echo ""
