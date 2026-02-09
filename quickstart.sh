#!/bin/bash

# Quick Start Script for Multimodal AI System

set -e

echo "🚀 Multimodal AI System - Quick Start"
echo "======================================"
echo ""

if [ "$1" == "docker" ]; then
    echo "📦 Starting with Docker Compose..."
    
    if command -v docker-compose &> /dev/null; then
        docker-compose up -d
        echo "✅ Services started!"
        echo ""
        echo "📊 Access points:"
        echo "  - API: http://localhost:8000"
        echo "  - API Docs: http://localhost:8000/docs"
        echo "  - Flower: http://localhost:5555"
        echo ""
        echo "View logs with: docker-compose logs -f api"
    else
        echo "❌ Docker Compose not installed"
        exit 1
    fi

elif [ "$1" == "local" ]; then
    echo "🐍 Setting up local development environment..."
    
    # Check Python
    if ! command -v python3.10 &> /dev/null; then
        echo "❌ Python 3.10+ not found"
        exit 1
    fi
    
    # Create venv
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3.10 -m venv venv
    fi
    
    source venv/bin/activate
    
    # Install dependencies
    echo "Installing dependencies..."
    pip install --upgrade pip
    pip install -r backend/requirements.txt
    
    # Create .env if not exists
    if [ ! -f ".env" ]; then
        echo "Creating .env file..."
        cp backend/.env.example .env 2>/dev/null || cp .env.example .env
        echo "⚠️  Please edit .env with your configuration"
    fi
    
    # Initialize database
    echo "Initializing database..."
    cd backend && python -c "from app.config.database import init_db; init_db()" && cd ..
    
    echo ""
    echo "✅ Setup complete!"
    echo ""
    echo "Run services manually in separate terminals:"
    echo "  1. PostgreSQL: docker run --name postgres_ai -e POSTGRES_PASSWORD=password -p 5432:5432 postgres:15"
    echo "  2. Redis: docker run --name redis_ai -p 6379:6379 redis:7"
    echo "  3. API: cd backend && python -m uvicorn app.main:app --reload"
    echo "  4. Workers (from backend directory):"
    echo "     - celery -A app.tasks worker -l info -Q text_to_image"
    echo "     - celery -A app.tasks worker -l info -Q image_to_image"
    echo "     - celery -A app.tasks worker -l info -Q text_to_video"
    echo "     - celery -A app.tasks worker -l info -Q image_to_text"
    echo "  5. Scheduler: celery -A app.tasks beat -l info"

elif [ "$1" == "test" ]; then
    echo "🧪 Running tests..."
    
    if [ ! -d "venv" ]; then
        echo "❌ Virtual environment not found. Run: ./quickstart.sh local"
        exit 1
    fi
    
    source venv/bin/activate
    cd backend && pytest tests/ -v

elif [ "$1" == "clean" ]; then
    echo "🧹 Cleaning up..."
    
    # Stop containers
    if command -v docker-compose &> /dev/null; then
        docker-compose down 2>/dev/null || true
        docker volume rm $(docker volume ls -q) 2>/dev/null || true
    fi
    
    # Clean Python cache
    find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete 2>/dev/null || true
    
    # Clean test cache
    rm -rf .pytest_cache 2>/dev/null || true
    rm -rf .coverage 2>/dev/null || true
    
    # Remove uploads/outputs
    rm -rf uploads/* 2>/dev/null || true
    rm -rf outputs/* 2>/dev/null || true
    
    echo "✅ Cleaned!"

else
    echo "Usage: ./quickstart.sh [command]"
    echo ""
    echo "Commands:"
    echo "  docker    - Start with Docker Compose"
    echo "  local     - Setup local development environment"
    echo "  test      - Run tests"
    echo "  clean     - Clean up containers and files"
    echo ""
    echo "Examples:"
    echo "  ./quickstart.sh docker"
    echo "  ./quickstart.sh local"
    exit 1
fi
