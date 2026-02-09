# Backend - Multimodal Generative AI System

The backend provides a complete REST API for multimodal AI operations including text-to-image, image-to-image, text-to-video, and image-to-text tasks.

## Structure

```
backend/
├── app/                    # Main application package
│   ├── main.py            # FastAPI application entry point
│   ├── schemas.py         # Pydantic request/response models
│   ├── config/            # Configuration modules
│   │   ├── settings.py    # Environment variables & settings
│   │   ├── database.py    # Database setup & session management
│   │   └── celery_config.py # Celery worker configuration
│   ├── models/            # Database models
│   │   └── __init__.py    # SQLAlchemy ORM models
│   ├── services/          # AI service implementations
│   │   ├── base.py        # Abstract base service class
│   │   ├── text_to_image.py
│   │   ├── image_to_image.py
│   │   ├── text_to_video.py
│   │   └── image_to_text.py
│   ├── api/               # REST API route handlers
│   │   ├── health.py
│   │   ├── text_to_image.py
│   │   ├── image_to_image.py
│   │   ├── text_to_video.py
│   │   ├── image_to_text.py
│   │   └── tasks.py       # Task management endpoints
│   ├── tasks/             # Celery asynchronous tasks
│   │   └── __init__.py
│   └── utils/             # Utility functions
│       ├── helpers.py     # File management, caching
│       └── __init__.py
├── docker/                # Docker configuration
│   ├── Dockerfile         # Production container image
│   └── Dockerfile.worker  # Worker container image
├── tests/                 # Unit and integration tests
├── requirements.txt       # Python package dependencies
├── client.py              # Python client library for API
└── .env.example          # Environment variables template
```

## Setup

### Prerequisites

- Python 3.10+
- PostgreSQL 13+
- Redis 6+
- CUDA 11.x (optional, for GPU support)

### Local Development

1. **Create virtual environment**:

   ```bash
   python3.10 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**:

   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

4. **Initialize database**:
   ```bash
   python -c "from app.config.database import init_db; init_db()"
   ```

### Docker Setup

From the project root:

```bash
docker-compose up -d
```

This starts all services: PostgreSQL, Redis, API, 4 workers, and scheduler.

## Running Services

### Local Development (from backend directory)

**API Server**:

```bash
python -m uvicorn app.main:app --reload
```

**Celery Workers** (in separate terminals):

```bash
celery -A app.tasks worker --loglevel=info -Q text_to_image -c 1
celery -A app.tasks worker --loglevel=info -Q image_to_image -c 1
celery -A app.tasks worker --loglevel=info -Q text_to_video -c 1
celery -A app.tasks worker --loglevel=info -Q image_to_text -c 1
```

**Task Scheduler**:

```bash
celery -A app.tasks beat --loglevel=info
```

### Docker Commands

```bash
# View logs
docker-compose logs -f api
docker-compose logs -f celery_text_to_image

# Restart a service
docker-compose restart api
docker-compose restart celery_text_to_image

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## API Endpoints

### Text-to-Image

```
POST /api/v1/generate/text-to-image
```

### Image-to-Image

```
POST /api/v1/generate/image-to-image
```

### Text-to-Video

```
POST /api/v1/generate/text-to-video
```

### Image Analysis

```
POST /api/v1/analyze/caption  # Image captioning
POST /api/v1/analyze/ocr      # Optical character recognition
POST /api/v1/analyze/understand # Vision understanding
```

### Task Management

```
GET /api/v1/tasks           # List all tasks
GET /api/v1/tasks/{id}      # Get task status
GET /api/v1/tasks/{id}/result # Get task result
DELETE /api/v1/tasks/{id}   # Cancel task
```

### Health

```
GET /api/v1/health  # API health check
```

Full documentation available at: **http://localhost:8000/docs**

## Configuration

Edit `.env.example` or `.env`:

```env
# API
API_TITLE=Multimodal Generative AI System
DEBUG=False

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/multimodal_ai

# Redis
REDIS_URL=redis://localhost:6379/0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# AI Models
TEXT_TO_IMAGE_MODEL=runwayml/stable-diffusion-v1-5
IMAGE_TO_IMAGE_MODEL=runwayml/stable-diffusion-v1-5

# GPU
DEVICE=cpu  # Set to 'cuda' for GPU acceleration
```

## Development

### Code Style

```bash
# Format code
black app/ tests/
isort app/ tests/

# Lint
flake8 app/
pylint app/
```

### Testing

```bash
pytest tests/ -v --cov=app
```

### Database Management

**Access PostgreSQL**:

```bash
psql -U user -d multimodal_ai
```

**View tasks**:

```sql
SELECT id, task_type, status, created_at FROM tasks ORDER BY created_at DESC LIMIT 10;
```

**Reset database**:

```bash
python -c "
from app.config.database import SessionLocal, Base, engine
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)
"
```

## Debugging

### Check API Health

```bash
curl http://localhost:8000/api/v1/health
```

### View Worker Logs

```bash
docker-compose logs -f celery_text_to_image | grep -E "ERROR|WARNING"
```

### Monitor Tasks

```bash
curl http://localhost:8000/api/v1/tasks | jq '.'
```

### CPU/Memory Usage

```bash
docker stats
```

## Performance Tips

1. **GPU Support**: Set `DEVICE=cuda` in .env for ~5-10x faster inference
2. **Batch Processing**: Queue multiple tasks for efficient GPU utilization
3. **Model Caching**: Models are cached after first load
4. **Lower Steps**: Use 20-30 steps instead of 50+ for faster generation
5. **Concurrency**: Adjust `celery -c` parameter for your hardware

## Deployment

See [DEPLOYMENT.md](../DEPLOYMENT.md) for cloud deployment guides:

- AWS (ECS, Lambda)
- Google Cloud (Cloud Run, Compute Engine)
- Azure (App Service, Container Instances)
- Kubernetes
- On-premises

## Python Client

Use the included `client.py` to interact with the API:

```python
from client import MultimodalAIClient

client = MultimodalAIClient("http://localhost:8000")

# Generate image
result = client.text_to_image("A beautiful sunset", height=512, width=512)
task_id = result["task_id"]

# Poll for result
result = client.wait_for_result(task_id, timeout=300)
print(result["image_url"])
```

## Contributing

1. Follow code style with `black` and `isort`
2. Write tests for new features
3. Update docstrings
4. Test with `pytest` before commit

## License

See LICENSE file in project root.

## Support

- API Documentation: http://localhost:8000/docs
- Issues: Check logs with `docker-compose logs`
- Main README: ../README.md
