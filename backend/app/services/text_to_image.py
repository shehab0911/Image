"""
Text-to-Image generation service
"""
import torch
from typing import Dict, Any, Optional
import logging
from PIL import Image
import io
from app.services.base import BaseAIService
from app.config.settings import settings
from app.utils.helpers import FileManager, log_task_info

logger = logging.getLogger(__name__)


class TextToImageService(BaseAIService):
    """Service for generating images from text prompts"""
    
    def __init__(self):
        super().__init__()
        self.device = settings.DEVICE
        self.pipeline = None
    
    def initialize(self, model_name: Optional[str] = None):
        """Initialize the text-to-image model"""
        try:
            from diffusers import StableDiffusionPipeline
            
            model_name = model_name or settings.TEXT_TO_IMAGE_MODEL
            
            logger.info(f"Loading Text-to-Image model: {model_name}")
            
            self.pipeline = StableDiffusionPipeline.from_pretrained(
                model_name,
                torch_dtype=torch.float32,
                safety_checker=None,
            )
            self.pipeline = self.pipeline.to(self.device)
            self.pipeline.enable_attention_slicing()
            
            logger.info("Text-to-Image model loaded successfully")
        except Exception as e:
            logger.error(f"Error initializing Text-to-Image model: {e}")
            raise
    
    def process(self, task_id: str, **kwargs) -> Dict[str, Any]:
        """
        Generate image from text prompt
        
        Args:
            task_id: Task ID for logging
            prompt: The text prompt
            negative_prompt: Negative prompt to exclude
            num_inference_steps: Number of inference steps
            guidance_scale: Guidance scale
            height: Image height
            width: Image width
            seed: Random seed
        """
        try:
            prompt = kwargs.get("prompt")
            negative_prompt = kwargs.get("negative_prompt", "")
            num_inference_steps = kwargs.get("num_inference_steps", settings.NUM_INFERENCE_STEPS)
            guidance_scale = kwargs.get("guidance_scale", settings.GUIDANCE_SCALE)
            height = kwargs.get("height", 512)
            width = kwargs.get("width", 512)
            seed = kwargs.get("seed")
            
            log_task_info(task_id, f"Generating image from prompt: {prompt[:50]}...")
            
            # Set seed for reproducibility
            if seed is not None:
                torch.manual_seed(seed)
            
            # Generate image
            with torch.no_grad():
                image = self.pipeline(
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                    height=height,
                    width=width,
                ).images[0]
            
            # Save image
            filename = FileManager.generate_filename("png")
            output_path = FileManager.get_output_path(filename)
            image.save(output_path)
            
            file_size = FileManager.get_file_size(output_path)
            
            log_task_info(task_id, "Image generation completed successfully")
            
            return {
                "success": True,
                "file_path": output_path,
                "file_size": file_size,
                "format": "png",
                "dimensions": image.size,
            }
        
        except Exception as e:
            logger.error(f"Error in text-to-image processing: {e}")
            raise
    
    def cleanup(self):
        """Clean up resources"""
        super().cleanup()
        if self.pipeline is not None:
            del self.pipeline
        self.pipeline = None
        torch.cuda.empty_cache()
