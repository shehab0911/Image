"""
Configuration management for the multimodal AI system
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    API_TITLE: str = "Multimodal Generative AI System"
    API_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/multimodal_ai"
    SQLALCHEMY_ECHO: bool = False
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_EXPIRE: int = 3600  # 1 hour
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # AI Model Configuration
    TEXT_TO_IMAGE_MODEL: str = "runwayml/stable-diffusion-v1-5"
    IMAGE_TO_IMAGE_MODEL: str = "runwayml/stable-diffusion-v1-5"
    TEXT_TO_VIDEO_MODEL: str = "damo-vilab/text-to-video-ms-1.7b"
    IMAGE_TO_TEXT_MODEL: str = "microsoft/git-base"
    VISION_MODEL: str = "openai/clip-vit-base-patch32"
    
    # Storage
    UPLOAD_DIRECTORY: str = "uploads"
    OUTPUT_DIRECTORY: str = "outputs"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50 MB
    
    # API Keys (for external services)
    OPENAI_API_KEY: Optional[str] = None
    RUNWAY_API_KEY: Optional[str] = None
    
    # Task Configuration
    DEFAULT_TASK_TIMEOUT: int = 300  # 5 minutes
    MAX_RETRIES: int = 3
    
    # GPU Configuration
    USE_CUDA: bool = True
    DEVICE: str = "cuda" if USE_CUDA else "cpu"
    
    # Image Generation
    NUM_INFERENCE_STEPS: int = 50
    GUIDANCE_SCALE: float = 7.5
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()
