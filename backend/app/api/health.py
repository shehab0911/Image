"""
Health check and info endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from app.config.database import get_db
from app.config.settings import settings
from app.schemas import HealthResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint
    
    Checks database and cache connectivity
    """
    try:
        # Check database
        db.execute("SELECT 1")
        
        # Check cache
        from app.utils.helpers import redis_client
        redis_client.ping()
        
        return HealthResponse(
            status="healthy",
            version=settings.API_VERSION,
            timestamp=datetime.utcnow()
        )
    
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            version=settings.API_VERSION,
            timestamp=datetime.utcnow()
        )


@router.get("/status")
async def status():
    """Get system status"""
    return {
        "status": "operational",
        "version": settings.API_VERSION,
        "timestamp": datetime.utcnow(),
        "services": {
            "text_to_image": "available",
            "image_to_image": "available",
            "text_to_video": "available",
            "image_to_text": "available",
        }
    }
