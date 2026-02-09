"""
Image-to-Image transformation service
"""
import torch
from typing import Dict, Any, Optional
import logging
from PIL import Image
from app.services.base import BaseAIService
from app.config.settings import settings
from app.utils.helpers import FileManager, log_task_info, validate_image_file

logger = logging.getLogger(__name__)


class ImageToImageService(BaseAIService):
    """Service for image-to-image transformations"""
    
    def __init__(self):
        super().__init__()
        self.device = settings.DEVICE
        self.pipeline = None
    
    def initialize(self, model_name: Optional[str] = None):
        """Initialize the image-to-image model"""
        try:
            from diffusers import StableDiffusionImg2ImgPipeline
            
            model_name = model_name or settings.IMAGE_TO_IMAGE_MODEL
            
            logger.info(f"Loading Image-to-Image model: {model_name}")
            
            self.pipeline = StableDiffusionImg2ImgPipeline.from_pretrained(
                model_name,
                torch_dtype=torch.float32,
                safety_checker=None,
            )
            self.pipeline = self.pipeline.to(self.device)
            self.pipeline.enable_attention_slicing()
            
            logger.info("Image-to-Image model loaded successfully")
        except Exception as e:
            logger.error(f"Error initializing Image-to-Image model: {e}")
            raise
    
    def process(self, task_id: str, **kwargs) -> Dict[str, Any]:
        """
        Transform image based on prompt
        
        Args:
            task_id: Task ID for logging
            image_path: Path to input image
            prompt: The text prompt for transformation
            negative_prompt: Negative prompt
            strength: Image strength (0-1)
            num_inference_steps: Number of inference steps
            guidance_scale: Guidance scale
            seed: Random seed
        """
        try:
            image_path = kwargs.get("image_path")
            prompt = kwargs.get("prompt")
            negative_prompt = kwargs.get("negative_prompt", "")
            strength = kwargs.get("strength", 0.8)
            num_inference_steps = kwargs.get("num_inference_steps", settings.NUM_INFERENCE_STEPS)
            guidance_scale = kwargs.get("guidance_scale", settings.GUIDANCE_SCALE)
            seed = kwargs.get("seed")
            
            # Validate input image
            if not validate_image_file(image_path):
                raise ValueError(f"Invalid image file: {image_path}")
            
            log_task_info(task_id, f"Transforming image with prompt: {prompt[:50]}...")
            
            # Load input image
            init_image = Image.open(image_path).convert("RGB")
            
            # Set seed for reproducibility
            if seed is not None:
                torch.manual_seed(seed)
            
            # Generate transformed image
            with torch.no_grad():
                image = self.pipeline(
                    prompt=prompt,
                    image=init_image,
                    negative_prompt=negative_prompt,
                    strength=strength,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                ).images[0]
            
            # Save output image
            filename = FileManager.generate_filename("png")
            output_path = FileManager.get_output_path(filename)
            image.save(output_path)
            
            file_size = FileManager.get_file_size(output_path)
            
            log_task_info(task_id, "Image transformation completed successfully")
            
            return {
                "success": True,
                "file_path": output_path,
                "file_size": file_size,
                "format": "png",
                "dimensions": image.size,
                "input_image": image_path,
            }
        
        except Exception as e:
            logger.error(f"Error in image-to-image processing: {e}")
            raise
    
    def cleanup(self):
        """Clean up resources"""
        super().cleanup()
        if self.pipeline is not None:
            del self.pipeline
        self.pipeline = None
        torch.cuda.empty_cache()
