#!/bin/bash

# Python to PDF Converter - Quick Start Script
# This script helps you get the application running quickly

set -e

echo "🚀 Python to PDF Converter - Quick Start"
echo "========================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker daemon is running
if ! docker ps &> /dev/null; then
    echo "❌ Docker daemon is not running."
    echo ""
    echo "Please start Docker Desktop:"
    echo "  1. Open Docker Desktop application"
    echo "  2. Wait for it to fully start (whale icon in menu bar)"
    echo "  3. Run this script again"
    echo ""
    echo "Alternative: Run without Docker (see README.md for manual setup)"
    exit 1
fi

# Create .env file for backend if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "📝 Creating backend .env file..."
    cp backend/.env.example backend/.env
fi

echo "🔧 Starting services with Docker Compose..."
docker-compose up --build -d

echo "⏳ Waiting for services to be ready..."
sleep 15

# Check if backend is running
echo "🔍 Checking backend health..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend is running at http://localhost:8000"
    echo "📚 API docs available at http://localhost:8000/docs"
else
    echo "❌ Backend health check failed"
    echo "🔍 Checking backend logs..."
    docker-compose logs backend
    exit 1
fi

# Check if frontend is running
echo "🔍 Checking frontend..."
if curl -f http://localhost:3000/ > /dev/null 2>&1; then
    echo "✅ Frontend is running at http://localhost:3000"
else
    echo "❌ Frontend health check failed"
    echo "🔍 Checking frontend logs..."
    docker-compose logs frontend
    exit 1
fi

echo ""
echo "🎉 Application is ready!"
echo "========================"
echo ""
echo "🌐 Frontend: http://localhost:3000"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo ""
echo "📋 Commands:"
echo "  Stop:    docker-compose down"
echo "  Restart: docker-compose restart"
echo "  Logs:    docker-compose logs -f"
echo "  Status:  docker-compose ps"
echo ""
echo "🧪 To run tests:"
echo "  Backend: cd backend && python -m pytest"
echo ""
echo "Happy coding! 🐍📄"