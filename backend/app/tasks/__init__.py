"""
Celery tasks for async AI processing
"""
from celery import Task, group
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.config.celery_config import celery_app
from app.config.database import SessionLocal
from app.models import Task as TaskModel, TaskStatus, TaskType
from app.services.text_to_image import TextToImageService
from app.services.image_to_image import ImageToImageService
from app.services.text_to_video import TextToVideoService
from app.services.image_to_text import ImageToTextService
from app.utils.helpers import log_task_info

logger = logging.getLogger(__name__)


class CallbackTask(Task):
    """Task class with error callbacks"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure"""
        logger.error(f"Task {task_id} failed with error: {exc}")
        
        try:
            db = SessionLocal()
            task = db.query(TaskModel).filter(TaskModel.id == kwargs.get('task_id')).first()
            if task:
                task.status = TaskStatus.FAILED
                task.error_message = str(exc)
                db.commit()
            db.close()
        except Exception as e:
            logger.error(f"Error updating task status: {e}")
    
    def on_success(self, result, task_id, args, kwargs, einfo):
        """Handle task success"""
        logger.info(f"Task {task_id} completed successfully")


# Text-to-Image Tasks
@celery_app.task(base=CallbackTask, bind=True, name='app.tasks.text_to_image')
def generate_text_to_image(self, task_id: str, **kwargs):
    """Generate image from text prompt"""
    db = SessionLocal()
    try:
        # Update task status
        task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        task.status = TaskStatus.PROCESSING
        task.started_at = datetime.utcnow()
        task.celery_task_id = self.request.id
        db.commit()
        
        log_task_info(task_id, "Initializing text-to-image service")
        
        # Initialize service
        service = TextToImageService()
        service.initialize(kwargs.get('model'))
        
        # Process
        result = service.process(task_id, **kwargs)
        
        # Update task
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.utcnow()
        task.result = result
        if result.get('file_path'):
            task.output_path = result['file_path']
        
        # Calculate processing time
        if task.started_at:
            task.processing_time = (task.completed_at - task.started_at).total_seconds()
        
        db.commit()
        
        service.cleanup()
        
        return result
    
    except Exception as e:
        logger.error(f"Error in text-to-image task: {e}")
        if task:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            if task.started_at:
                task.processing_time = (task.completed_at - task.started_at).total_seconds()
            db.commit()
        raise
    
    finally:
        db.close()


# Image-to-Image Tasks
@celery_app.task(base=CallbackTask, bind=True, name='app.tasks.image_to_image')
def generate_image_to_image(self, task_id: str, **kwargs):
    """Transform image based on prompt"""
    db = SessionLocal()
    try:
        # Update task status
        task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        task.status = TaskStatus.PROCESSING
        task.started_at = datetime.utcnow()
        task.celery_task_id = self.request.id
        db.commit()
        
        log_task_info(task_id, "Initializing image-to-image service")
        
        # Initialize service
        service = ImageToImageService()
        service.initialize(kwargs.get('model'))
        
        # Process
        result = service.process(task_id, **kwargs)
        
        # Update task
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.utcnow()
        task.result = result
        if result.get('file_path'):
            task.output_path = result['file_path']
        
        # Calculate processing time
        if task.started_at:
            task.processing_time = (task.completed_at - task.started_at).total_seconds()
        
        db.commit()
        
        service.cleanup()
        
        return result
    
    except Exception as e:
        logger.error(f"Error in image-to-image task: {e}")
        if task:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            if task.started_at:
                task.processing_time = (task.completed_at - task.started_at).total_seconds()
            db.commit()
        raise
    
    finally:
        db.close()


# Text-to-Video Tasks
@celery_app.task(base=CallbackTask, bind=True, name='app.tasks.text_to_video')
def generate_text_to_video(self, task_id: str, **kwargs):
    """Generate video from text prompt"""
    db = SessionLocal()
    try:
        # Update task status
        task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        task.status = TaskStatus.PROCESSING
        task.started_at = datetime.utcnow()
        task.celery_task_id = self.request.id
        db.commit()
        
        log_task_info(task_id, "Initializing text-to-video service")
        
        # Initialize service
        service = TextToVideoService()
        service.initialize(kwargs.get('model'))
        
        # Process
        result = service.process(task_id, **kwargs)
        
        # Update task
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.utcnow()
        task.result = result
        if result.get('file_path'):
            task.output_path = result['file_path']
        
        # Calculate processing time
        if task.started_at:
            task.processing_time = (task.completed_at - task.started_at).total_seconds()
        
        db.commit()
        
        service.cleanup()
        
        return result
    
    except Exception as e:
        logger.error(f"Error in text-to-video task: {e}")
        if task:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            if task.started_at:
                task.processing_time = (task.completed_at - task.started_at).total_seconds()
            db.commit()
        raise
    
    finally:
        db.close()


# Image-to-Text Tasks
@celery_app.task(base=CallbackTask, bind=True, name='app.tasks.image_to_text')
def process_image_to_text(self, task_id: str, **kwargs):
    """Extract text from image (caption, OCR, understanding)"""
    db = SessionLocal()
    try:
        # Update task status
        task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        task.status = TaskStatus.PROCESSING
        task.started_at = datetime.utcnow()
        task.celery_task_id = self.request.id
        db.commit()
        
        log_task_info(task_id, "Initializing image-to-text service")
        
        # Initialize service
        service = ImageToTextService()
        service.initialize(kwargs.get('model'))
        
        # Process
        result = service.process(task_id, **kwargs)
        
        # Update task
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.utcnow()
        task.result = result
        
        # Calculate processing time
        if task.started_at:
            task.processing_time = (task.completed_at - task.started_at).total_seconds()
        
        db.commit()
        
        service.cleanup()
        
        return result
    
    except Exception as e:
        logger.error(f"Error in image-to-text task: {e}")
        if task:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.completed_at = datetime.utcnow()
            if task.started_at:
                task.processing_time = (task.completed_at - task.started_at).total_seconds()
            db.commit()
        raise
    
    finally:
        db.close()


# Utility Tasks
@celery_app.task(name='app.tasks.cleanup_old_tasks')
def cleanup_old_tasks():
    """Clean up old task records and associated files (periodic task)"""
    from datetime import timedelta
    
    db = SessionLocal()
    try:
        # Delete tasks older than 30 days
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        old_tasks = db.query(TaskModel).filter(TaskModel.created_at < cutoff_date).all()
        
        for task in old_tasks:
            # Delete associated files
            if task.output_path:
                from app.utils.helpers import FileManager
                FileManager.delete_file(task.output_path)
            
            db.delete(task)
        
        db.commit()
        logger.info(f"Cleaned up {len(old_tasks)} old tasks")
    
    except Exception as e:
        logger.error(f"Error cleaning up old tasks: {e}")
    
    finally:
        db.close()


@celery_app.task(name='app.tasks.retry_failed_tasks')
def retry_failed_tasks():
    """Retry failed tasks that haven't exceeded max retries"""
    db = SessionLocal()
    try:
        failed_tasks = db.query(TaskModel).filter(
            TaskModel.status == TaskStatus.FAILED,
            TaskModel.retry_count < TaskModel.max_retries
        ).all()
        
        for task in failed_tasks[:10]:  # Retry in batches of 10
            task.retry_count += 1
            task.status = TaskStatus.PENDING
            db.commit()
            
            logger.info(f"Retrying task {task.id} (attempt {task.retry_count})")
    
    except Exception as e:
        logger.error(f"Error retrying failed tasks: {e}")
    
    finally:
        db.close()
