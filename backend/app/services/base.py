"""
Base service class for AI services
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class BaseAIService(ABC):
    """Base class for AI services"""
    
    def __init__(self):
        self.device = None
        self.model = None
        self.processor = None
    
    @abstractmethod
    def initialize(self, model_name: str):
        """Initialize the service with a model"""
        pass
    
    @abstractmethod
    def process(self, **kwargs) -> Dict[str, Any]:
        """Process input and return result"""
        pass
    
    def cleanup(self):
        """Clean up resources"""
        if self.model is not None:
            del self.model
        if self.processor is not None:
            del self.processor
        self.model = None
        self.processor = None
