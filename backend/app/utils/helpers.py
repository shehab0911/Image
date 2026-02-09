"""
Utility functions for file handling, caching, and common operations
"""
import os
import uuid
from pathlib import Path
import json
import redis
from typing import Optional, Dict, Any
import logging
from app.config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Redis client for caching
redis_client = redis.from_url(settings.REDIS_URL)


class FileManager:
    """Handles file operations"""
    
    @staticmethod
    def ensure_directories():
        """Ensure upload and output directories exist"""
        Path(settings.UPLOAD_DIRECTORY).mkdir(parents=True, exist_ok=True)
        Path(settings.OUTPUT_DIRECTORY).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def generate_filename(extension: str) -> str:
        """Generate unique filename"""
        return f"{uuid.uuid4()}.{extension}"
    
    @staticmethod
    def get_upload_path(filename: str) -> str:
        """Get upload path"""
        return os.path.join(settings.UPLOAD_DIRECTORY, filename)
    
    @staticmethod
    def get_output_path(filename: str) -> str:
        """Get output path"""
        return os.path.join(settings.OUTPUT_DIRECTORY, filename)
    
    @staticmethod
    def get_file_size(filepath: str) -> int:
        """Get file size in bytes"""
        return os.path.getsize(filepath)
    
    @staticmethod
    def delete_file(filepath: str) -> bool:
        """Delete file safely"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                return True
        except Exception as e:
            logger.error(f"Error deleting file {filepath}: {e}")
        return False


class CacheManager:
    """Manages Redis caching"""
    
    @staticmethod
    def get(key: str) -> Optional[Dict[str, Any]]:
        """Get value from cache"""
        try:
            value = redis_client.get(key)
            if value:
                return json.loads(value)
        except Exception as e:
            logger.warning(f"Cache get error for {key}: {e}")
        return None
    
    @staticmethod
    def set(key: str, value: Dict[str, Any], expire: Optional[int] = None):
        """Set value in cache"""
        try:
            expire = expire or settings.REDIS_CACHE_EXPIRE
            redis_client.setex(key, expire, json.dumps(value))
        except Exception as e:
            logger.warning(f"Cache set error for {key}: {e}")
    
    @staticmethod
    def delete(key: str):
        """Delete cache key"""
        try:
            redis_client.delete(key)
        except Exception as e:
            logger.warning(f"Cache delete error for {key}: {e}")
    
    @staticmethod
    def clear_pattern(pattern: str):
        """Clear cache keys matching pattern"""
        try:
            keys = redis_client.keys(pattern)
            if keys:
                redis_client.delete(*keys)
        except Exception as e:
            logger.warning(f"Cache clear error: {e}")


class TaskIdGenerator:
    """Generates unique task IDs"""
    
    @staticmethod
    def generate() -> str:
        """Generate UUID-based task ID"""
        return str(uuid.uuid4())
    
    @staticmethod
    def is_valid(task_id: str) -> bool:
        """Validate task ID format"""
        try:
            uuid.UUID(task_id)
            return True
        except ValueError:
            return False


def validate_image_file(filepath: str) -> bool:
    """Validate image file"""
    from PIL import Image
    try:
        img = Image.open(filepath)
        img.verify()
        return True
    except Exception as e:
        logger.error(f"Invalid image: {e}")
        return False


def get_image_dimensions(filepath: str) -> tuple:
    """Get image dimensions"""
    from PIL import Image
    try:
        img = Image.open(filepath)
        return img.size
    except Exception as e:
        logger.error(f"Error getting dimensions: {e}")
        return (0, 0)


def get_cache_key(prefix: str, task_id: str) -> str:
    """Generate cache key"""
    return f"{prefix}:{task_id}"


def log_task_info(task_id: str, message: str, level: str = "info"):
    """Log task information"""
    log_func = getattr(logger, level, logger.info)
    log_func(f"[Task {task_id}] {message}")
