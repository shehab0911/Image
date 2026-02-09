"""
API routes for image-to-text (captioning, OCR, understanding)
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional
import logging
from datetime import datetime

from app.config.database import get_db
from app.models import Task as TaskModel, TaskStatus, TaskType
from app.schemas import TaskResponse, TaskResultResponse
from app.tasks import process_image_to_text
from app.utils.helpers import FileManager, TaskIdGenerator, log_task_info, validate_image_file

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/image-to-text", tags=["Image-to-Text"])


@router.post("/caption", response_model=TaskResponse)
async def caption_image(
    image: UploadFile = File(...),
    return_multiple_captions: bool = Form(False),
    user_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Generate caption for image
    
    Returns task ID for polling results
    """
    try:
        # Generate unique task ID
        task_id = TaskIdGenerator.generate()
        
        log_task_info(task_id, "New image caption request")
        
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
            task_type=TaskType.IMAGE_TO_TEXT,
            status=TaskStatus.PENDING,
            input_image_path=upload_path,
            metadata={
                "task_type": "caption",
                "return_multiple_captions": return_multiple_captions,
            }
        )
        db.add(task)
        db.commit()
        
        # Prepare task parameters
        task_params = {
            "task_id": task_id,
            "image_path": upload_path,
            "task_type": "caption",
            "return_multiple_captions": return_multiple_captions,
        }
        
        # Submit to Celery queue
        celery_task = process_image_to_text.delay(**task_params)
        task.celery_task_id = celery_task.id
        db.commit()
        
        log_task_info(task_id, f"Submitted to queue with Celery task: {celery_task.id}")
        
        return TaskResponse(
            task_id=task_id,
            task_type="image_to_text",
            status="pending",
            created_at=task.created_at
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating caption task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ocr", response_model=TaskResponse)
async def extract_text_ocr(
    image: UploadFile = File(...),
    user_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Extract text from image using OCR
    
    Returns task ID for polling results
    """
    try:
        # Generate unique task ID
        task_id = TaskIdGenerator.generate()
        
        log_task_info(task_id, "New OCR request")
        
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
            task_type=TaskType.IMAGE_TO_TEXT,
            status=TaskStatus.PENDING,
            input_image_path=upload_path,
            metadata={
                "task_type": "ocr",
            }
        )
        db.add(task)
        db.commit()
        
        # Prepare task parameters
        task_params = {
            "task_id": task_id,
            "image_path": upload_path,
            "task_type": "ocr",
        }
        
        # Submit to Celery queue
        celery_task = process_image_to_text.delay(**task_params)
        task.celery_task_id = celery_task.id
        db.commit()
        
        log_task_info(task_id, f"Submitted to queue with Celery task: {celery_task.id}")
        
        return TaskResponse(
            task_id=task_id,
            task_type="image_to_text",
            status="pending",
            created_at=task.created_at
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating OCR task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/understand", response_model=TaskResponse)
async def understand_image(
    image: UploadFile = File(...),
    user_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Analyze and understand image content
    
    Returns task ID for polling results
    """
    try:
        # Generate unique task ID
        task_id = TaskIdGenerator.generate()
        
        log_task_info(task_id, "New image understanding request")
        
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
            task_type=TaskType.IMAGE_UNDERSTANDING,
            status=TaskStatus.PENDING,
            input_image_path=upload_path,
            metadata={
                "task_type": "understanding",
            }
        )
        db.add(task)
        db.commit()
        
        # Prepare task parameters
        task_params = {
            "task_id": task_id,
            "image_path": upload_path,
            "task_type": "understanding",
        }
        
        # Submit to Celery queue
        celery_task = process_image_to_text.delay(**task_params)
        task.celery_task_id = celery_task.id
        db.commit()
        
        log_task_info(task_id, f"Submitted to queue with Celery task: {celery_task.id}")
        
        return TaskResponse(
            task_id=task_id,
            task_type="image_to_text",
            status="pending",
            created_at=task.created_at
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating understanding task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{task_id}", response_model=TaskResultResponse)
async def get_result(task_id: str, db: Session = Depends(get_db)):
    """Get image-to-text result"""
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
