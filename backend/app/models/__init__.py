"""
Database models for the multimodal AI system
"""
from sqlalchemy import Column, String, Text, Integer, DateTime, Float, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.config.database import Base


class TaskStatus(str, enum.Enum):
    """Task status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskType(str, enum.Enum):
    """Task type enumeration"""
    TEXT_TO_IMAGE = "text_to_image"
    IMAGE_TO_IMAGE = "image_to_image"
    TEXT_TO_VIDEO = "text_to_video"
    IMAGE_TO_TEXT = "image_to_text"
    IMAGE_UNDERSTANDING = "image_understanding"


class Task(Base):
    """Task model for tracking AI generation jobs"""
    __tablename__ = "tasks"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=True, index=True)
    task_type = Column(Enum(TaskType), nullable=False, index=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, index=True)
    
    # Input data
    prompt = Column(Text, nullable=True)
    input_image_path = Column(String, nullable=True)
    input_image_url = Column(String, nullable=True)
    metadata = Column(JSON, nullable=True)
    
    # Output data
    output_path = Column(String, nullable=True)
    result = Column(JSON, nullable=True)
    
    # Processing info
    celery_task_id = Column(String, nullable=True, unique=True)
    error_message = Column(Text, nullable=True)
    processing_time = Column(Float, nullable=True)  # in seconds
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Retry info
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    
    def __repr__(self):
        return f"<Task {self.id} - {self.task_type.value}>"


class Model(Base):
    """Model registry for different AI models"""
    __tablename__ = "models"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    model_type = Column(Enum(TaskType), nullable=False, index=True)
    model_path = Column(String, nullable=False)
    version = Column(String, default="1.0")
    
    # Model info
    description = Column(Text, nullable=True)
    parameters = Column(JSON, nullable=True)
    
    # Status
    is_active = Column(Integer, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Model {self.name}>"


class GeneratedContent(Base):
    """Store generated content metadata"""
    __tablename__ = "generated_content"
    
    id = Column(String, primary_key=True, index=True)
    task_id = Column(String, ForeignKey("tasks.id"), index=True)
    
    # Content info
    content_type = Column(String, nullable=False)  # image, video, text
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)
    
    # Metadata
    processing_params = Column(JSON, nullable=True)
    is_public = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<GeneratedContent {self.id}>"
