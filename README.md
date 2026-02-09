# Multimodal Generative AI System

A production-ready, scalable multimodal AI system supporting:

- **Text → Image** generation
- **Image → Image** transformation
- **Text → Video** generation
- **Image → Text** (captioning, OCR, understanding)

## Architecture

```
Client (Web / Mobile / API)
        ↓
API Gateway (FastAPI)
        ↓
Task Orchestrator (Celery + Redis)
        ↓
    ┌───┴───────────────────┬──────────────────┐
    ↓                       ↓                  ↓
Text-to-Image        Image-to-Image    Text-to-Video
Image-to-Image           Service         Service
    ↓                       ↓                  ↓
   Vision Understanding Service
   (CPT & Captioning & OCR)
    ↓
PostgreSQL (Metadata)
```

## Tech Stack

### Backend

- **Framework**: FastAPI (async/await support)
- **ASGI**: Uvicorn
- **Task Queue**: Celery
- **Message Broker**: Redis
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy

### AI/ML

- **Text-to-Image**: Stable Diffusion (via Hugging Face Diffusers)
- **Image-to-Image**: Stable Diffusion Img2Img
- **Text-to-Video**: AnimateDiff / ModelScope (placeholder)
- **Image-to-Text**: Microsoft GIT (Generative Image-to-text)
- **Vision**: CLIP for embeddings
- **OCR**: Tesseract

### Deployment

- **Containerization**: Docker & Docker Compose
- **Orchestration**: Kubernetes-ready (Docker is provided)

## Project Structure

```
.
├── backend/                   # Backend API (FastAPI + Celery)
│   ├── app/
│   │   ├── config/
│   │   │   ├── database.py        # Database configuration
│   │   │   ├── settings.py        # Settings management
│   │   │   └── celery_config.py   # Celery configuration
│   │   ├── models/
│   │   │   └── __init__.py        # SQLAlchemy models
│   │   ├── services/
│   │   │   ├── base.py            # Base service class
│   │   │   ├── text_to_image.py   # Text-to-image service
│   │   │   ├── image_to_image.py  # Image-to-image service
│   │   │   ├── text_to_video.py   # Text-to-video service
│   │   │   └── image_to_text.py   # Image-to-text service
│   │   ├── tasks/
│   │   │   └── __init__.py        # Celery tasks
│   │   ├── api/
│   │   │   ├── __init__.py        # API router aggregation
│   │   │   ├── health.py          # Health check endpoints
│   │   │   ├── text_to_image.py   # Text-to-image routes
│   │   │   ├── image_to_image.py  # Image-to-image routes
│   │   │   ├── text_to_video.py   # Text-to-video routes
│   │   │   └── image_to_text.py   # Image-to-text routes
│   │   ├── utils/
│   │   │   └── helpers.py         # Utility functions
│   │   ├── schemas.py             # Pydantic schemas
│   │   └── main.py                # FastAPI application
│   ├── docker/
│   │   └── Dockerfile             # Container image
│   ├── tests/
│   │   └── test_api.py            # API tests
│   ├── requirements.txt           # Python dependencies
│   ├── client.py                  # Python client library
│   ├── README.md                  # Backend documentation
│   └── .env.example              # Environment variables
├── frontend/                  # Frontend (Next.js + React)
│   ├── app/
│   ├── components/
│   ├── lib/
│   ├── styles/
│   ├── package.json
│   ├── README.md
│   └── .env.local.example
├── docker-compose.yml         # Service orchestration
├── Makefile                   # Development commands
├── quickstart.sh              # Quick start script
├── DEPLOYMENT.md              # Deployment guides
└── README.md                  # Documentation
```

## Quick Start

### Prerequisites

- Python 3.10+
- Docker & Docker Compose
- PostgreSQL 13+
- Redis 6.0+
- GPU (optional, for faster inference)

### 1. Environment Setup

```bash
# Copy environment file
cp .env.example .env

# Edit .env with your configuration
# Change DATABASE_URL, DEVICE, etc.
```

### 2. Local Installation (Development)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Initialize database
cd backend && python -c "from app.config.database import init_db; init_db()"
```

### 3. Run Services

#### Option A: Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# Check logs
docker-compose logs -f api

# Stop services
docker-compose down
```

#### Option B: Manual Local Development

**Terminal 1 - PostgreSQL:**

```bash
# Using Docker
docker run --name postgres_ai -e POSTGRES_PASSWORD=password -p 5432:5432 postgres:15
```

**Terminal 2 - Redis:**

```bash
# Using Docker
docker run --name redis_ai -p 6379:6379 redis:7
```

**Terminal 3 - FastAPI:**

```bash
cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 4 - Celery Worker (Text-to-Image):**

```bash
cd backend && celery -A app.tasks worker -l info -Q text_to_image
```

**Terminal 5 - Celery Worker (Image-to-Image):**

```bash
cd backend && celery -A app.tasks worker -l info -Q image_to_image
```

**Terminal 6 - Celery Worker (Text-to-Video):**

```bash
cd backend && celery -A app.tasks worker -l info -Q text_to_video
```

**Terminal 7 - Celery Worker (Image-to-Text):**

```bash
cd backend && celery -A app.tasks worker -l info -Q image_to_text
```

**Terminal 8 - Celery Beat (Scheduler):**

```bash
cd backend && celery -A app.tasks beat -l info
```

## API Endpoints

### Health Check

```
GET /api/v1/health
GET /api/v1/status
```

### Text-to-Image

```
POST /api/v1/text-to-image/generate
  - prompt (required): Text description
  - negative_prompt: What to avoid
  - num_inference_steps: 10-150 (default: 50)
  - guidance_scale: 1.0-20.0 (default: 7.5)
  - height: 256-768 (default: 512)
  - width: 256-768 (default: 512)
  - seed: Optional integer

GET /api/v1/text-to-image/{task_id}
POST /api/v1/text-to-image/{task_id}/cancel
```

### Image-to-Image

```
POST /api/v1/image-to-image/transform
  - prompt (required)
  - image: Uploaded image file
  - negative_prompt
  - strength: 0.0-1.0
  - num_inference_steps: 10-150
  - guidance_scale: 1.0-20.0
  - seed: Optional integer

GET /api/v1/image-to-image/{task_id}
```

### Text-to-Video

```
POST /api/v1/text-to-video/generate
  - prompt (required)
  - negative_prompt
  - num_frames: 8-120 (default: 24)
  - height: (default: 512)
  - width: (default: 512)
  - fps: 1-30 (default: 12)
  - duration: 0.5-10 seconds

GET /api/v1/text-to-video/{task_id}
```

### Image-to-Text

```
POST /api/v1/image-to-text/caption
  - image: Uploaded image file
  - return_multiple_captions

POST /api/v1/image-to-text/ocr
  - image: Uploaded image file

POST /api/v1/image-to-text/understand
  - image: Uploaded image file

GET /api/v1/image-to-text/{task_id}
```

## Example Usage

### Using cURL

**Text-to-Image:**

```bash
curl -X POST "http://localhost:8000/api/v1/text-to-image/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A serene landscape with mountains and a lake at sunset",
    "num_inference_steps": 50,
    "guidance_scale": 7.5
  }'

# Response:
# {
#   "task_id": "550e8400-e29b-41d4-a716-446655440000",
#   "task_type": "text_to_image",
#   "status": "pending",
#   "created_at": "2024-02-10T10:30:00Z"
# }

# Check result:
curl "http://localhost:8000/api/v1/text-to-image/550e8400-e29b-41d4-a716-446655440000"
```

**Image-to-Image:**

```bash
curl -X POST "http://localhost:8000/api/v1/image-to-image/transform" \
  -F "prompt=make it a cyberpunk scene" \
  -F "image=@input.jpg" \
  -F "strength=0.8"
```

**Image Captioning:**

```bash
curl -X POST "http://localhost:8000/api/v1/image-to-text/caption" \
  -F "image=@photo.jpg"
```

### Using Python

```python
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

# Text-to-Image
response = requests.post(
    f"{BASE_URL}/text-to-image/generate",
    json={
        "prompt": "A futuristic city",
        "num_inference_steps": 50,
        "guidance_scale": 7.5
    }
)
task_data = response.json()
task_id = task_data['task_id']

# Check result
result = requests.get(f"{BASE_URL}/text-to-image/{task_id}").json()
print(result['status'])
```

## Configuration

### Environment Variables

Key configuration in `.env`:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/multimodal_ai

# Redis
REDIS_URL=redis://localhost:6379/0

# AI Models
TEXT_TO_IMAGE_MODEL=runwayml/stable-diffusion-v1-5
IMAGE_TO_IMAGE_MODEL=runwayml/stable-diffusion-v1-5
IMAGE_TO_TEXT_MODEL=microsoft/git-base

# GPU
USE_CUDA=True
DEVICE=cuda  # or 'cpu'

# Inference
NUM_INFERENCE_STEPS=50
GUIDANCE_SCALE=7.5
```

## Scaling

### Horizontal Scaling

**Add more workers:**

```bash
# Add text-to-image workers
docker-compose up -d --scale celery_text_to_image=3
```

**Load balancing:**

- Use Nginx/HAProxy for API load balancing
- Celery automatically distributes tasks

### Queue Configuration

Edit `docker-compose.yml` to:

- Adjust worker concurrency (`-c` flag)
- Modify queue names in `backend/app/config/celery_config.py`
- Add dedicated queues for priority tasks

### Database Optimization

```sql
-- Add indexes
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
```

## Monitoring & Logging

### Celery Flower (Web UI)

```bash
pip install flower
flower -A app.tasks --port=5555
```

Access: `http://localhost:5555`

### Logs

```bash
# Docker logs
docker-compose logs -f api

# Local logs (if running manually)
tail -f app_logs.log
```

### Health Monitoring

```bash
curl http://localhost:8000/api/v1/health
curl http://localhost:8000/api/v1/status
```

## Performance Tips

1. **GPU Support**: Change `DEVICE=cuda` in `.env`
2. **Model Caching**: Models are cached after first load
3. **Batch Processing**: Submit multiple tasks simultaneously
4. **Redis Optimization**: Use separate DB for caching vs queues
5. **Database**: Use connection pooling (configured in settings)

## Production Deployment

### Kubernetes

```bash
# Build and push Docker image
docker build -t your-registry/multimodal-ai:latest .
docker push your-registry/multimodal-ai:latest

# Deploy using k8s manifests (create your own or use Helm)
```

### AWS/GCP/Azure

Recommended setup:

- API on ECS/Cloud Run with auto-scaling
- Celery workers on EC2/VM instances
- RDS/Cloud SQL for PostgreSQL
- ElastiCache/Cloud Memorystore for Redis
- S3/GCS for output storage

### Security

1. Enable authentication/authorization
2. Use environment variables for secrets
3. Implement rate limiting
4. Enable HTTPS
5. Add request validation
6. Use VPC/Private networks

## Extending the System

### Adding New Model

1. Create service in `backend/app/services/`:

```python
class MyCustomService(BaseAIService):
    def initialize(self, model_name):
        # Load model
        pass

    def process(self, task_id, **kwargs):
        # Process and return result
        pass
```

2. Create API router in `backend/app/api/`

3. Create Celery task in `backend/app/tasks/`

4. Add to main router in `backend/app/api/__init__.py`

### Custom Preprocessing

Add to `backend/app/utils/helpers.py` and use in services before model execution.

## Testing

```bash
# Run tests
pytest tests/

# With coverage
pytest --cov=app tests/
```

## Troubleshooting

### "Connection refused" (Redis/Database)

```bash
# Check services
docker-compose ps

# Restart
docker-compose restart redis postgres
```

### Memory issues

- Reduce batch size
- Enable CPU-only mode
- Use smaller models
- Increase swap space

### GPU not detected

```bash
# Check NVIDIA
nvidia-smi

# Update CUDA settings in .env
DEVICE=cpu  # Fallback to CPU
```

### Task timeout

Increase timeout in `settings.py`:

```python
DEFAULT_TASK_TIMEOUT = 600  # 10 minutes
```

## Performance Benchmarks

Approximate metrics (on V100 GPU):

- **Text-to-Image**: 20-30s (50 steps)
- **Image-to-Image**: 15-20s (50 steps)
- **Text-to-Video**: 2-5 min (24 frames)
- **Image Caption**: 1-2s

## License

MIT License - See LICENSE file

## Support & Contributing

For issues and contributions, please open GitHub issues or submit PRs.

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [Hugging Face Diffusers](https://huggingface.co/docs/diffusers/)
- [SQLAlchemy](https://sqlalchemy.org/)
- [Redis](https://redis.io/docs/)
