"""
API routes for image-to-image transformation
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional
import logging
from datetime import datetime

from app.config.database import get_db
from app.models import Task as TaskModel, TaskStatus, TaskType
from app.schemas import ImageToImageRequest, TaskResponse, TaskResultResponse
from app.tasks import generate_image_to_image
from app.utils.helpers import FileManager, TaskIdGenerator, log_task_info, validate_image_file

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/image-to-image", tags=["Image-to-Image"])


@router.post("/transform", response_model=TaskResponse)
async def transform_image(
    prompt: str = Form(...),
    image: UploadFile = File(...),
    negative_prompt: Optional[str] = Form(None),
    strength: float = Form(default=0.8),
    num_inference_steps: int = Form(default=50),
    guidance_scale: float = Form(default=7.5),
    seed: Optional[int] = Form(None),
    model: Optional[str] = Form(None),
    user_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Transform image based on text prompt
    
    Returns task ID for polling results
    """
    try:
        # Generate unique task ID
        task_id = TaskIdGenerator.generate()
        
        log_task_info(task_id, f"New image-to-image request: {prompt[:50]}...")
        
        # Save uploaded image
        filename = FileManager.generate_filename(image.filename.split('.')[-1])
        upload_path = FileManager.get_upload_path(filename)
        
        with open(upload_path, "wb") as f:
            f.write(await image.read())
        
        # Validate image
        if not validate_image_file(upload_path):
            FileManager.delete_file(upload_path)
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Create database record
        task = TaskModel(
            id=task_id,
            user_id=user_id,
            task_type=TaskType.IMAGE_TO_IMAGE,
            status=TaskStatus.PENDING,
            prompt=prompt,
            input_image_path=upload_path,
            metadata={
                "negative_prompt": negative_prompt,
                "strength": strength,
                "num_inference_steps": num_inference_steps,
                "guidance_scale": guidance_scale,
            }
        )
        db.add(task)
        db.commit()
        
        # Prepare task parameters
        task_params = {
            "task_id": task_id,
            "image_path": upload_path,
            "prompt": prompt,
            "negative_prompt": negative_prompt or "",
            "strength": strength,
            "num_inference_steps": num_inference_steps,
            "guidance_scale": guidance_scale,
        }
        
        if seed is not None:
            task_params["seed"] = seed
        
        if model:
            task_params["model"] = model
        
        # Submit to Celery queue
        celery_task = generate_image_to_image.delay(**task_params)
        task.celery_task_id = celery_task.id
        db.commit()
        
        log_task_info(task_id, f"Submitted to queue with Celery task: {celery_task.id}")
        
        return TaskResponse(
            task_id=task_id,
            task_type="image_to_image",
            status="pending",
            created_at=task.created_at
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating image-to-image task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{task_id}", response_model=TaskResultResponse)
async def get_result(task_id: str, db: Session = Depends(get_db)):
    """Get transformation result"""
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
