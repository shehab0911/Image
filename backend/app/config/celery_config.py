"""
Celery configuration and initialization
"""
from celery import Celery
from celery.schedules import crontab
from app.config.settings import settings

# Initialize Celery app
celery_app = Celery(
    "multimodal_ai",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # Task configuration
    task_track_started=True,
    task_time_limit=settings.DEFAULT_TASK_TIMEOUT * 2,
    task_soft_time_limit=settings.DEFAULT_TASK_TIMEOUT,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    
    # Task routing
    task_routes={
        'app.tasks.text_to_image.*': {'queue': 'text_to_image'},
        'app.tasks.image_to_image.*': {'queue': 'image_to_image'},
        'app.tasks.text_to_video.*': {'queue': 'text_to_video'},
        'app.tasks.image_to_text.*': {'queue': 'image_to_text'},
    },
    
    # Periodic tasks (optional)
    beat_schedule={
        'cleanup-old-tasks': {
            'task': 'app.tasks.cleanup_old_tasks',
            'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
        },
    },
)

# Auto-discover tasks from task modules
celery_app.autodiscover_tasks(['app.tasks'])
