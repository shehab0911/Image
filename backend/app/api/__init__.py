"""
API router initialization
"""
from fastapi import APIRouter

from app.api import text_to_image, image_to_image, text_to_video, image_to_text, health

api_router = APIRouter()

# Include all route modules
api_router.include_router(health.router)
api_router.include_router(text_to_image.router)
api_router.include_router(image_to_image.router)
api_router.include_router(text_to_video.router)
api_router.include_router(image_to_text.router)
