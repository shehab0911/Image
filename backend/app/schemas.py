"""
Pydantic schemas for API request/response validation
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


class TaskTypeEnum(str, Enum):
    TEXT_TO_IMAGE = "text_to_image"
    IMAGE_TO_IMAGE = "image_to_image"
    TEXT_TO_VIDEO = "text_to_video"
    IMAGE_TO_TEXT = "image_to_text"


class TaskStatusEnum(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# Text to Image Schemas
class TextToImageRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=500)
    negative_prompt: Optional[str] = None
    num_inference_steps: int = Field(default=50, ge=10, le=150)
    guidance_scale: float = Field(default=7.5, ge=1.0, le=20.0)
    height: int = Field(default=512, ge=256, le=768, multiple_of=64)
    width: int = Field(default=512, ge=256, le=768, multiple_of=64)
    seed: Optional[int] = None
    model: Optional[str] = None


class ImageToImageRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=500)
    negative_prompt: Optional[str] = None
    strength: float = Field(default=0.8, ge=0.0, le=1.0)
    num_inference_steps: int = Field(default=50, ge=10, le=150)
    guidance_scale: float = Field(default=7.5, ge=1.0, le=20.0)
    seed: Optional[int] = None
    model: Optional[str] = None


class TextToVideoRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=500)
    negative_prompt: Optional[str] = None
    num_frames: int = Field(default=24, ge=8, le=120)
    height: int = Field(default=512, ge=256, le=768)
    width: int = Field(default=512, ge=256, le=768)
    fps: int = Field(default=12, ge=1, le=30)
    duration: float = Field(default=2, ge=0.5, le=10)
    seed: Optional[int] = None
    model: Optional[str] = None


class ImageToTextRequest(BaseModel):
    task_type: str = Field(default="caption")  # caption, ocr, understanding
    return_multiple_captions: bool = False


class TaskResponse(BaseModel):
    task_id: str
    task_type: TaskTypeEnum
    status: TaskStatusEnum
    created_at: datetime
    updated_at: Optional[datetime] = None
    progress: float = 0.0


class GeneratedContentResponse(BaseModel):
    id: str
    task_id: str
    content_type: str  # image, video, text
    file_path: str
    file_size: Optional[int] = None
    download_url: Optional[str] = None
    created_at: datetime


class TaskResultResponse(BaseModel):
    task_id: str
    task_type: TaskTypeEnum
    status: TaskStatusEnum
    result: Optional[Dict[str, Any]] = None
    output: Optional[GeneratedContentResponse] = None
    error_message: Optional[str] = None
    processing_time: Optional[float] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class BulkTaskRequest(BaseModel):
    task_type: TaskTypeEnum
    tasks: List[Dict[str, Any]]
    priority: Optional[str] = "normal"


class BulkTaskResponse(BaseModel):
    total: int
    created: int
    failed: int
    task_ids: List[str]


# Health check
class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime
