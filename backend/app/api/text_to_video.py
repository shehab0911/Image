"""
API routes for text-to-video generation
"""
from fastapi import APIRouter, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional
import logging
from datetime import datetime

from app.config.database import get_db
from app.models import Task as TaskModel, TaskStatus, TaskType
from app.schemas import TextToVideoRequest, TaskResponse, TaskResultResponse
from app.tasks import generate_text_to_video
from app.utils.helpers import FileManager, TaskIdGenerator, log_task_info

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/text-to-video", tags=["Text-to-Video"])


@router.post("/generate", response_model=TaskResponse)
async def generate_video(
    prompt: str = Form(...),
    negative_prompt: Optional[str] = Form(None),
    num_frames: int = Form(default=24),
    height: int = Form(default=512),
    width: int = Form(default=512),
    fps: int = Form(default=12),
    duration: float = Form(default=2),
    seed: Optional[int] = Form(None),
    model: Optional[str] = Form(None),
    user_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Generate video from text prompt
    
    Returns task ID for polling results
    """
    try:
        # Validate parameters
        if num_frames < 8 or num_frames > 120:
            raise HTTPException(status_code=400, detail="num_frames must be between 8 and 120")
        if fps < 1 or fps > 30:
            raise HTTPException(status_code=400, detail="fps must be between 1 and 30")
        if duration < 0.5 or duration > 10:
            raise HTTPException(status_code=400, detail="duration must be between 0.5 and 10")
        
        # Generate unique task ID
        task_id = TaskIdGenerator.generate()
        
        log_task_info(task_id, f"New text-to-video request: {prompt[:50]}...")
        
        # Create database record
        task = TaskModel(
            id=task_id,
            user_id=user_id,
            task_type=TaskType.TEXT_TO_VIDEO,
            status=TaskStatus.PENDING,
            prompt=prompt,
            metadata={
                "negative_prompt": negative_prompt,
                "num_frames": num_frames,
                "height": height,
                "width": width,
                "fps": fps,
                "duration": duration,
            }
        )
        db.add(task)
        db.commit()
        
        # Prepare task parameters
        task_params = {
            "task_id": task_id,
            "prompt": prompt,
            "negative_prompt": negative_prompt or "",
            "num_frames": num_frames,
            "height": height,
            "width": width,
            "fps": fps,
            "duration": duration,
        }
        
        if seed is not None:
            task_params["seed"] = seed
        
        if model:
            task_params["model"] = model
        
        # Submit to Celery queue (with higher timeout for video generation)
        celery_task = generate_text_to_video.apply_async(
            kwargs=task_params,
            queue='text_to_video',
            time_limit=1800,  # 30 minutes
        )
        task.celery_task_id = celery_task.id
        db.commit()
        
        log_task_info(task_id, f"Submitted to video queue with Celery task: {celery_task.id}")
        
        return TaskResponse(
            task_id=task_id,
            task_type="text_to_video",
            status="pending",
            created_at=task.created_at
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating text-to-video task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{task_id}", response_model=TaskResultResponse)
async def get_result(task_id: str, db: Session = Depends(get_db)):
    """Get video generation result"""
    try:
        if not TaskIdGenerator.is_valid(task_id):
            raise HTTPException(status_code=400, detail="Invalid task ID")
        
        task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
        
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        return TaskResultResponse(
            task_id=task.id,
            task_type=task.task_type.value,
            status=task.status.value,
            result=task.result,
            error_message=task.error_message,
            processing_time=task.processing_time,
            created_at=task.created_at,
            completed_at=task.completed_at,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching result: {e}")
        raise HTTPException(status_code=500, detail=str(e))
