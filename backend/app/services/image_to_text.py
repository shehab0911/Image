"""
Image-to-Text service (captioning, OCR, image understanding)
"""
import torch
from typing import Dict, Any, Optional, List
import logging
from PIL import Image
import pytesseract
from app.services.base import BaseAIService
from app.config.settings import settings
from app.utils.helpers import log_task_info, validate_image_file

logger = logging.getLogger(__name__)


class ImageToTextService(BaseAIService):
    """Service for image captioning, OCR, and understanding"""
    
    def __init__(self):
        super().__init__()
        self.device = settings.DEVICE
        self.caption_model = None
        self.caption_processor = None
        self.understanding_model = None
        self.understanding_processor = None
    
    def initialize(self, model_name: Optional[str] = None):
        """Initialize the image-to-text models"""
        try:
            from transformers import AutoProcessor, AutoModelForCausalLM
            import pytesseract
            
            logger.info("Loading Image-to-Text models...")
            
            # Load caption model (GIT - Generative Image-to-text)
            caption_model_name = settings.IMAGE_TO_TEXT_MODEL
            self.caption_processor = AutoProcessor.from_pretrained(caption_model_name)
            self.caption_model = AutoModelForCausalLM.from_pretrained(caption_model_name)
            self.caption_model = self.caption_model.to(self.device)
            
            # Tesseract is for OCR (ensure tesseract-ocr is installed on system)
            # pytesseract is already a dependency
            
            logger.info("Image-to-Text models loaded successfully")
        except Exception as e:
            logger.error(f"Error initializing Image-to-Text models: {e}")
            raise
    
    def process(self, task_id: str, **kwargs) -> Dict[str, Any]:
        """
        Extract text from image (caption, OCR, or understanding)
        
        Args:
            task_id: Task ID for logging
            image_path: Path to input image
            task_type: 'caption', 'ocr', or 'understanding'
            return_multiple_captions: Whether to return multiple captions
        """
        try:
            image_path = kwargs.get("image_path")
            task_type = kwargs.get("task_type", "caption")
            return_multiple = kwargs.get("return_multiple_captions", False)
            
            # Validate input image
            if not validate_image_file(image_path):
                raise ValueError(f"Invalid image file: {image_path}")
            
            log_task_info(task_id, f"Processing image for {task_type}")
            
            image = Image.open(image_path).convert("RGB")
            
            if task_type == "caption":
                result = self._caption_image(image, task_id, return_multiple)
            elif task_type == "ocr":
                result = self._extract_text_ocr(image, task_id)
            elif task_type == "understanding":
                result = self._understand_image(image, task_id)
            else:
                raise ValueError(f"Unknown task type: {task_type}")
            
            log_task_info(task_id, f"{task_type} processing completed")
            
            return {
                "success": True,
                "task_type": task_type,
                "result": result,
            }
        
        except Exception as e:
            logger.error(f"Error in image-to-text processing: {e}")
            raise
    
    def _caption_image(self, image: Image.Image, task_id: str, 
                       return_multiple: bool = False) -> Dict[str, Any]:
        """Generate image caption"""
        try:
            log_task_info(task_id, "Generating image caption...")
            
            pixel_values = self.caption_processor(
                images=image,
                return_tensors="pt"
            ).pixel_values
            pixel_values = pixel_values.to(self.device)
            
            with torch.no_grad():
                generated_ids = self.caption_model.generate(
                    pixel_values=pixel_values,
                    max_length=50,
                    num_beams=5,
                    num_return_sequences=3 if return_multiple else 1,
                )
            
            captions = self.caption_processor.batch_decode(
                generated_ids,
                skip_special_tokens=True
            )
            
            return {
                "captions": captions if return_multiple else captions[0],
                "confidence": 0.85,  # Placeholder
            }
        
        except Exception as e:
            logger.error(f"Error in caption generation: {e}")
            return {
                "captions": "Unable to generate caption",
                "error": str(e)
            }
    
    def _extract_text_ocr(self, image: Image.Image, task_id: str) -> Dict[str, Any]:
        """Extract text using OCR"""
        try:
            log_task_info(task_id, "Performing OCR...")
            
            # Use pytesseract for OCR
            extracted_text = pytesseract.image_to_string(image)
            
            # Also get text with confidence
            data = pytesseract.image_to_data(image, output_type='dict')
            
            return {
                "text": extracted_text.strip(),
                "confidence": float(np.mean([int(c) for c in data['confidence'] if int(c) > 0])) / 100 if data['confidence'] else 0,
                "num_words": len(extracted_text.split()),
            }
        
        except Exception as e:
            logger.error(f"Error in OCR: {e}")
            # Return error message if pytesseract/tesseract not installed
            return {
                "text": "",
                "error": f"OCR not available: {str(e)}",
                "note": "Install tesseract-ocr system package"
            }
    
    def _understand_image(self, image: Image.Image, task_id: str) -> Dict[str, Any]:
        """Perform image understanding using vision model"""
        try:
            log_task_info(task_id, "Understanding image...")
            
            # Use caption model for general understanding
            # In production, could use more sophisticated VQA or vision-language models
            pixel_values = self.caption_processor(
                images=image,
                return_tensors="pt"
            ).pixel_values
            pixel_values = pixel_values.to(self.device)
            
            with torch.no_grad():
                generated_ids = self.caption_model.generate(
                    pixel_values=pixel_values,
                    max_length=100,
                )
            
            description = self.caption_processor.decode(
                generated_ids[0],
                skip_special_tokens=True
            )
            
            return {
                "description": description,
                "understanding_type": "general",
            }
        
        except Exception as e:
            logger.error(f"Error in image understanding: {e}")
            raise
    
    def cleanup(self):
        """Clean up resources"""
        super().cleanup()
        if self.caption_model is not None:
            del self.caption_model
        if self.caption_processor is not None:
            del self.caption_processor
        self.caption_model = None
        self.caption_processor = None
        if torch.cuda.is_available():
            torch.cuda.empty_cache()


import numpy as np
