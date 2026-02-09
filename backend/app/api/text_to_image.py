"""
API routes for text-to-image generation
"""
from fastapi import APIRouter, UploadFile, Form, HTTPException, BackgroundTasks, Depends
from sqlalchemy.orm import Session
from typing import Optional
import logging
from datetime import datetime

from app.config.database import get_db
from app.models import Task as TaskModel, TaskStatus, TaskType
from app.schemas import TextToImageRequest, TaskResponse, TaskResultResponse
from app.tasks import generate_text_to_image
from app.utils.helpers import FileManager, TaskIdGenerator, log_task_info

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/text-to-image", tags=["Text-to-Image"])


@router.post("/generate", response_model=TaskResponse)
async def generate_image(
    request: TextToImageRequest,
    user_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Generate image from text prompt
    
    Returns task ID for polling results
    """
    try:
        # Generate unique task ID
        task_id = TaskIdGenerator.generate()
        
        log_task_info(task_id, f"New text-to-image request: {request.prompt[:50]}...")
        
        # Create database record
        task = TaskModel(
            id=task_id,
            user_id=user_id,
            task_type=TaskType.TEXT_TO_IMAGE,
            status=TaskStatus.PENDING,
            prompt=request.prompt,
            metadata={
                "negative_prompt": request.negative_prompt,
                "num_inference_steps": request.num_inference_steps,
                "guidance_scale": request.guidance_scale,
                "height": request.height,
                "width": request.width,
            }
        )
        db.add(task)
        db.commit()
        
        # Prepare task parameters
        task_params = {
            "task_id": task_id,
            "prompt": request.prompt,
            "negative_prompt": request.negative_prompt or "",
            "num_inference_steps": request.num_inference_steps,
            "guidance_scale": request.guidance_scale,
            "height": request.height,
            "width": request.width,
        }
        
        if request.seed is not None:
            task_params["seed"] = request.seed
        
        if request.model:
            task_params["model"] = request.model
        
        # Submit to Celery queue
        celery_task = generate_text_to_image.delay(**task_params)
        task.celery_task_id = celery_task.id
        db.commit()
        
        log_task_info(task_id, f"Submitted to queue with Celery task: {celery_task.id}")
        
        return TaskResponse(
            task_id=task_id,
            task_type="text_to_image",
            status="pending",
            created_at=task.created_at
        )
    
    except Exception as e:
        logger.error(f"Error creating text-to-image task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{task_id}", response_model=TaskResultResponse)
async def get_result(task_id: str, db: Session = Depends(get_db)):
    """Get generation result"""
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


@router.post("/cancel/{task_id}")
async def cancel_task(task_id: str, db: Session = Depends(get_db)):
    """Cancel a pending or processing task"""
    try:
        if not TaskIdGenerator.is_valid(task_id):
            raise HTTPException(status_code=400, detail="Invalid task ID")
        
        task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
        
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        if task.status not in [TaskStatus.PENDING, TaskStatus.PROCESSING]:
            raise HTTPException(status_code=400, detail="Cannot cancel completed task")
        
        task.status = TaskStatus.CANCELLED
        db.commit()
        
        log_task_info(task_id, "Task cancelled by user")
        
        return {"status": "cancelled", "task_id": task_id}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling task: {e}")
        raise HTTPException(status_code=500, detail=str(e))
