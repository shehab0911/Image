# Complete Setup Guide - Frontend + Backend

This guide walks you through setting up and running the complete Multimodal AI system with both backend API and Next.js frontend.

## Prerequisites

- **Backend**: Docker & Docker Compose
- **Frontend**: Node.js 18+, npm or yarn
- **Hardware**: 8GB+ RAM, GPU recommended

## Quick Start (Docker)

### 1. Start Backend Services

```bash
cd /path/to/Image
docker-compose up -d
```

This starts:

- PostgreSQL database
- Redis cache
- FastAPI API server (port 8000)
- 4 Celery workers
- Celery Beat scheduler

Wait for all services to be healthy:

```bash
docker-compose ps
```

### 2. Start Frontend Development Server

In a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on: **http://localhost:3000**

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **Backend Health**: http://localhost:8000/api/v1/health

## Detailed Setup

### Backend Setup

#### Option 1: Docker (Recommended)

```bash
# Navigate to project root
cd Image

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Check status
docker-compose ps

# Stop services
docker-compose down
```

#### Option 2: Local Development

```bash
cd Image

# Create virtual environment
python3.10 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Docker dependencies
docker run -d --name postgres_ai -e POSTGRES_PASSWORD=password -p 5432:5432 postgres:15
docker run -d --name redis_ai -p 6379:6379 redis:7

# Initialize database
python -c "from app.config.database import init_db; init_db()"

# In separate terminals, run:
# Terminal 1: API
python -m uvicorn app.main:app --reload

# Terminal 2: Worker 1
celery -A app.tasks worker -l info -Q text_to_image

# Terminal 3: Worker 2
celery -A app.tasks worker -l info -Q image_to_image

# Terminal 4: Worker 3
celery -A app.tasks worker -l info -Q text_to_video

# Terminal 5: Worker 4
celery -A app.tasks worker -l info -Q image_to_text

# Terminal 6: Scheduler
celery -A app.tasks beat -l info
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.local.example .env.local

# Edit if needed (default is usually fine)
# NEXT_PUBLIC_API_URL=http://localhost:8000

# Run development server
npm run dev
```

Open http://localhost:3000 in your browser.

## How to Use

### Generate Image from Text

1. Open [Text-to-Image](http://localhost:3000/text-to-image)
2. Enter prompt: "A beautiful sunset over mountains"
3. Click "Generate Image"
4. Wait for generation
5. View result in sidebar

### Transform Image

1. Open [Image-to-Image](http://localhost:3000/image-to-image)
2. Upload an image
3. Enter transformation: "make it a painting"
4. Click "Transform Image"
5. View result

### Generate Video

1. Open [Text-to-Video](http://localhost:3000/text-to-video)
2. Enter prompt: "A bird flying over a forest"
3. Click "Generate Video"
4. Wait 2-5 minutes (runs in background)
5. View result

### Analyze Image

1. Open [Image-to-Text](http://localhost:3000/image-to-text)
2. Upload an image
3. Select mode: Caption / OCR / Understand
4. Click "Analyze"
5. View results

## Architecture

```
┌─────────────────────────────────────┐
│     Web Browser                     │
│  http://localhost:3000              │
│  (Next.js Frontend)                │
└────────────┬────────────────────────┘
             │
             │ HTTP/REST
             ▼
┌─────────────────────────────────────┐
│    FastAPI Backend                  │
│  http://localhost:8000              │
│   /api/v1/* endpoints               │
└────────┬─────────────────────┬──────┘
         │                     │
    ┌────▼──────┐         ┌───▼──────┐
    │ Celery    │         │ Database │
    │ Workers   │         │ Services │
    │ (4×)      │         │          │
    └────┬──────┘         │ Redis    │
         │                │ Postgres │
    ┌────▼──────────────────┴──┐
    │  Task Queue & Cache      │
    │  Redis (Port 6379)       │
    └──────────────────────────┘
```

## File Structure

```
Image/
├── app/                    # Backend API
│   ├── config/            # Configuration
│   ├── models/            # Database models
│   ├── services/          # AI services
│   ├── api/               # REST endpoints
│   ├── tasks/             # Celery tasks
│   └── main.py            # FastAPI app
│
├── frontend/              # Next.js frontend
│   ├── app/              # Pages
│   ├── components/       # React components
│   ├── lib/              # Utilities & API
│   ├── styles/           # CSS
│   └── public/           # Static files
│
├── docker-compose.yml    # Service orchestration
├── requirements.txt      # Python dependencies
└── docker/              # Docker configs
```

## Common Tasks

### View API Docs

```
http://localhost:8000/docs
```

Interactive Swagger UI for testing endpoints.

### Monitor Tasks

```bash
# With Docker
docker-compose logs -f api

# Watch specific worker
docker-compose logs -f celery_text_to_image
```

### Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart api

# Rebuild containers
docker-compose down
docker-compose up -d
```

### Clear All Tasks

```bash
# From backend
python -c "
from app.config.database import SessionLocal
from app.models import Task
db = SessionLocal()
db.query(Task).delete()
db.commit()
"

# Or from Redis CLI
redis-cli FLUSHDB
```

### Scale Workers

Increase/decrease workers for specific task types:

```bash
# Edit docker-compose.yml and adjust:
# - celery_text_to_image (services)
# - command: celery -A app.tasks worker ... -c 2  # concurrency

docker-compose up -d --scale celery_text_to_image=3
```

## Troubleshooting

### API Connection Error

```
Frontend shows: "Cannot reach the API server"
```

**Solutions**:

1. Check backend is running: `docker-compose ps`
2. Verify port 8000 is accessible
3. Check firewall settings
4. Verify API health: `curl http://localhost:8000/api/v1/health`

### Task Stuck in "Processing"

```
Task never completes
```

**Solutions**:

1. Check worker logs: `docker-compose logs celery_text_to_image`
2. Restart workers: `docker-compose restart celery_text_to_image`
3. Check database: `docker-compose exec postgres psql -U user -d multimodal_ai`

### Out of Memory

```
Docker/workers crash with OOM
```

**Solutions**:

1. Reduce batch size
2. Reduce image dimensions
3. Reduce inference steps
4. Add swap space
5. Implement model quantization

### GPU Not Being Used

```
Processing is slow, GPU not detected
```

**Solutions**:

1. Check `DEVICE` in `.env` (should be `cuda`)
2. Install CUDA drivers
3. Install PyTorch with CUDA support: `pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118`
4. Verify: `docker-compose exec api python -c "import torch; print(torch.cuda.is_available())"`

## Performance Tuning

### For Faster Generation

```env
# In .env
NUM_INFERENCE_STEPS=30  # Lower = faster
GUIDANCE_SCALE=5.0      # Lower = faster
# In docker-compose.yml
DEVICE=cuda             # Use GPU
```

### For Better Quality

```env
NUM_INFERENCE_STEPS=100  # Higher = better
GUIDANCE_SCALE=15.0      # Higher = strictly follow prompt
```

### For Production

```bash
# Build production frontend
cd frontend
npm run build
npm run start  # On port 3000

# Use production-grade deployment
# See DEPLOYMENT.md for cloud setup
```

## Database

### Access PostgreSQL

```bash
docker-compose exec postgres psql -U user -d multimodal_ai
```

Useful queries:

```sql
-- View all tasks
SELECT id, task_type, status, created_at FROM tasks ORDER BY created_at DESC;

-- Count tasks by status
SELECT status, COUNT(*) FROM tasks GROUP BY status;

-- Delete old tasks
DELETE FROM tasks WHERE created_at < NOW() - INTERVAL '7 days';
```

### Redis

```bash
# Access Redis CLI
docker-compose exec redis redis-cli

# View keys
KEYS *

# Clear cache
FLUSHDB

# Monitor real-time
MONITOR
```

## Deployment

For production deployment, see [DEPLOYMENT.md](../DEPLOYMENT.md):

- AWS ECS + RDS + ElastiCache
- Google Cloud Run + Cloud SQL
- Azure App Service
- Kubernetes
- On-premises

## Environment Variables

### Backend

```env
# Database
DATABASE_URL=postgresql://user:password@postgres:5432/multimodal_ai

# Redis
REDIS_URL=redis://redis:6379/0

# AI Models
TEXT_TO_IMAGE_MODEL=runwayml/stable-diffusion-v1-5
IMAGE_TO_IMAGE_MODEL=runwayml/stable-diffusion-v1-5

# GPU
DEVICE=cuda

# Image Generation
NUM_INFERENCE_STEPS=50
GUIDANCE_SCALE=7.5
```

### Frontend

```env
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Next Steps

1. ✅ Setup complete
2. 🎨 Try generating images
3. 📚 Read [API Documentation](http://localhost:8000/docs)
4. 🚀 Deploy to production (see [DEPLOYMENT.md](../DEPLOYMENT.md))
5. ⚙️ Customize & extend

## Support

- API docs: http://localhost:8000/docs
- Frontend README: `frontend/README.md`
- Backend API: See `app/main.py` for endpoints
- Issues: Check logs and troubleshooting above

## Quick Reference

```bash
# Start everything
docker-compose up -d && cd frontend && npm run dev

# Stop everything
docker-compose down

# View logs
docker-compose logs -f api

# Database CLI
docker-compose exec postgres psql -U user -d multimodal_ai

# Redis CLI
docker-compose exec redis redis-cli

# API docs
open http://localhost:8000/docs

# Frontend
open http://localhost:3000
```
