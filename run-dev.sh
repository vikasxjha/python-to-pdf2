#!/bin/bash

# Python to PDF Converter - Development Runner
# This script runs both backend and frontend in development mode

echo "🚀 Starting Python to PDF Converter in Development Mode"
echo "======================================================="

# Check if backend virtual environment exists
if [ ! -d "backend/venv" ]; then
    echo "❌ Backend not set up. Please run ./setup-manual.sh first"
    exit 1
fi

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

echo "🔧 Starting backend server..."
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

echo "🌐 Starting frontend server..."
cd frontend
python3 -m http.server 3000 &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ Services starting..."
echo "⏳ Waiting for services to be ready..."

# Wait a bit for services to start
sleep 5

# Check if services are running
if kill -0 $BACKEND_PID 2>/dev/null && kill -0 $FRONTEND_PID 2>/dev/null; then
    echo ""
    echo "🎉 Application is ready!"
    echo "========================"
    echo ""
    echo "🌐 Frontend: http://localhost:3000"
    echo "🔧 Backend API: http://localhost:8000"
    echo "📚 API Documentation: http://localhost:8000/docs"
    echo ""
    echo "Press Ctrl+C to stop all services"
    echo ""
    
    # Wait for user to stop services
    wait
else
    echo "❌ Failed to start services"
    cleanup
    exit 1
fi