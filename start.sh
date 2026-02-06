#!/bin/bash

# SwarmCoordinator Startup Script
# This script starts both the backend and frontend services

set -e

echo "🚀 Starting SwarmCoordinator..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Create log directory
mkdir -p logs

# Start Backend
echo -e "${BLUE}[1/2]${NC} Starting Backend API..."
cd backend
python -m app.main > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > ../logs/backend.pid
cd ..
echo -e "${GREEN}✓${NC} Backend started (PID: $BACKEND_PID)"
echo "      Backend logs: logs/backend.log"
echo "      API: http://localhost:8000"
echo "      Docs: http://localhost:8000/docs"
echo ""

# Wait for backend to be ready
echo "Waiting for backend to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:8000/ > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} Backend is ready!"
        break
    fi
    sleep 1
    if [ $i -eq 30 ]; then
        echo "❌ Backend failed to start within 30 seconds"
        echo "Check logs/backend.log for details"
        exit 1
    fi
done
echo ""

# Start Frontend
echo -e "${BLUE}[2/2]${NC} Starting Frontend..."
cd frontend
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo $FRONTEND_PID > ../logs/frontend.pid
cd ..
echo -e "${GREEN}✓${NC} Frontend started (PID: $FRONTEND_PID)"
echo "      Frontend logs: logs/frontend.log"
echo "      URL: http://localhost:3000"
echo ""

echo -e "${GREEN}✅ SwarmCoordinator is running!${NC}"
echo ""
echo "📊 Access Points:"
echo "   • Frontend:  http://localhost:3000"
echo "   • API:       http://localhost:8000"
echo "   • API Docs:  http://localhost:8000/docs"
echo ""
echo "💡 Tips:"
echo "   • View backend logs:  tail -f logs/backend.log"
echo "   • View frontend logs: tail -f logs/frontend.log"
echo "   • Stop services:      ./stop.sh"
echo ""
echo "Press Ctrl+C to stop services, or run ./stop.sh"
echo ""

# Keep script running and handle Ctrl+C
trap 'echo ""; echo "Stopping services..."; ./stop.sh; exit 0' INT TERM

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
