"""
Python Client for Multimodal AI System
"""
import requests
import time
from typing import Optional, Dict, Any
from pathlib import Path


class MultimodalAIClient:
    """Client for interacting with Multimodal AI API"""
    
    def __init__(self, base_url: str = "http://localhost:8000", timeout: int = 60):
        """
        Initialize client
        
        Args:
            base_url: API base URL
            timeout: Request timeout in seconds
        """
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1"
        self.timeout = timeout
        self.session = requests.Session()
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        response = self.session.get(
            f"{self.api_url}/health",
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()
    
    def text_to_image(
        self,
        prompt: str,
        negative_prompt: str = "",
        num_inference_steps: int = 50,
        guidance_scale: float = 7.5,
        height: int = 512,
        width: int = 512,
        seed: Optional[int] = None,
        wait: bool = False,
        poll_interval: int = 2,
    ) -> Dict[str, Any]:
        """
        Generate image from text
        
        Args:
            prompt: Text description
            negative_prompt: What to avoid
            num_inference_steps: Number of steps
            guidance_scale: Guidance scale
            height: Image height
            width: Image width
            seed: Random seed
            wait: Wait for completion
            poll_interval: Poll interval in seconds
        
        Returns:
            Task result or Task info if wait=False
        """
        data = {
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "num_inference_steps": num_inference_steps,
            "guidance_scale": guidance_scale,
            "height": height,
            "width": width,
        }
        
        if seed is not None:
            data["seed"] = seed
        
        response = self.session.post(
            f"{self.api_url}/text-to-image/generate",
            json=data,
            timeout=self.timeout
        )
        response.raise_for_status()
        task = response.json()
        
        if wait:
            return self.wait_for_result(task["task_id"], poll_interval)
        
        return task
    
    def image_to_image(
        self,
        image_path: str,
        prompt: str,
        negative_prompt: str = "",
        strength: float = 0.8,
        num_inference_steps: int = 50,
        guidance_scale: float = 7.5,
        seed: Optional[int] = None,
        wait: bool = False,
        poll_interval: int = 2,
    ) -> Dict[str, Any]:
        """
        Transform image
        
        Args:
            image_path: Path to input image
            prompt: Transform prompt
            negative_prompt: What to avoid
            strength: Image strength
            num_inference_steps: Number of steps
            guidance_scale: Guidance scale
            seed: Random seed
            wait: Wait for completion
            poll_interval: Poll interval in seconds
        
        Returns:
            Task result or Task info
        """
        with open(image_path, "rb") as f:
            files = {"image": f}
            data = {
                "prompt": prompt,
                "negative_prompt": negative_prompt,
                "strength": strength,
                "num_inference_steps": num_inference_steps,
                "guidance_scale": guidance_scale,
            }
            
            if seed is not None:
                data["seed"] = seed
            
            response = self.session.post(
                f"{self.api_url}/image-to-image/transform",
                files=files,
                data=data,
                timeout=self.timeout
            )
            response.raise_for_status()
            task = response.json()
        
        if wait:
            return self.wait_for_result(task["task_id"], poll_interval)
        
        return task
    
    def text_to_video(
        self,
        prompt: str,
        negative_prompt: str = "",
        num_frames: int = 24,
        fps: int = 12,
        duration: float = 2,
        height: int = 512,
        width: int = 512,
        seed: Optional[int] = None,
        wait: bool = False,
        poll_interval: int = 5,
    ) -> Dict[str, Any]:
        """
        Generate video from text
        
        Args:
            prompt: Text description
            negative_prompt: What to avoid
            num_frames: Number of frames
            fps: Frames per second
            duration: Video duration
            height: Video height
            width: Video width
            seed: Random seed
            wait: Wait for completion
            poll_interval: Poll interval in seconds
        
        Returns:
            Task result or Task info
        """
        data = {
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "num_frames": num_frames,
            "fps": fps,
            "duration": duration,
            "height": height,
            "width": width,
        }
        
        if seed is not None:
            data["seed"] = seed
        
        response = self.session.post(
            f"{self.api_url}/text-to-video/generate",
            data=data,
            timeout=self.timeout
        )
        response.raise_for_status()
        task = response.json()
        
        if wait:
            return self.wait_for_result(task["task_id"], poll_interval)
        
        return task
    
    def caption_image(
        self,
        image_path: str,
        return_multiple: bool = False,
        wait: bool = False,
        poll_interval: int = 2,
    ) -> Dict[str, Any]:
        """
        Generate image caption
        
        Args:
            image_path: Path to image
            return_multiple: Return multiple captions
            wait: Wait for completion
            poll_interval: Poll interval in seconds
        
        Returns:
            Task result or Task info
        """
        with open(image_path, "rb") as f:
            files = {"image": f}
            data = {"return_multiple_captions": return_multiple}
            
            response = self.session.post(
                f"{self.api_url}/image-to-text/caption",
                files=files,
                data=data,
                timeout=self.timeout
            )
            response.raise_for_status()
            task = response.json()
        
        if wait:
            return self.wait_for_result(task["task_id"], poll_interval)
        
        return task
    
    def extract_text_ocr(
        self,
        image_path: str,
        wait: bool = False,
        poll_interval: int = 2,
    ) -> Dict[str, Any]:
        """
        Extract text from image using OCR
        
        Args:
            image_path: Path to image
            wait: Wait for completion
            poll_interval: Poll interval in seconds
        
        Returns:
            Task result or Task info
        """
        with open(image_path, "rb") as f:
            files = {"image": f}
            
            response = self.session.post(
                f"{self.api_url}/image-to-text/ocr",
                files=files,
                timeout=self.timeout
            )
            response.raise_for_status()
            task = response.json()
        
        if wait:
            return self.wait_for_result(task["task_id"], poll_interval)
        
        return task
    
    def understand_image(
        self,
        image_path: str,
        wait: bool = False,
        poll_interval: int = 2,
    ) -> Dict[str, Any]:
        """
        Understand image content
        
        Args:
            image_path: Path to image
            wait: Wait for completion
            poll_interval: Poll interval in seconds
        
        Returns:
            Task result or Task info
        """
        with open(image_path, "rb") as f:
            files = {"image": f}
            
            response = self.session.post(
                f"{self.api_url}/image-to-text/understand",
                files=files,
                timeout=self.timeout
            )
            response.raise_for_status()
            task = response.json()
        
        if wait:
            return self.wait_for_result(task["task_id"], poll_interval)
        
        return task
    
    def get_result(self, task_id: str) -> Dict[str, Any]:
        """Get task result"""
        # Determine endpoint based on task_type if available
        response = self.session.get(
            f"{self.api_url}/text-to-image/{task_id}",
            timeout=self.timeout
        )
        if response.status_code == 404:
            # Try other endpoints
            response = self.session.get(
                f"{self.api_url}/image-to-image/{task_id}",
                timeout=self.timeout
            )
        if response.status_code == 404:
            response = self.session.get(
                f"{self.api_url}/text-to-video/{task_id}",
                timeout=self.timeout
            )
        if response.status_code == 404:
            response = self.session.get(
                f"{self.api_url}/image-to-text/{task_id}",
                timeout=self.timeout
            )
        
        response.raise_for_status()
        return response.json()
    
    def wait_for_result(
        self,
        task_id: str,
        poll_interval: int = 2,
        max_wait: int = 3600,
    ) -> Dict[str, Any]:
        """
        Wait for task result
        
        Args:
            task_id: Task ID
            poll_interval: Poll interval in seconds
            max_wait: Maximum wait time in seconds
        
        Returns:
            Task result when completed
        """
        elapsed = 0
        while elapsed < max_wait:
            result = self.get_result(task_id)
            
            if result["status"] in ["completed", "failed"]:
                return result
            
            if result["status"] == "cancelled":
                raise Exception("Task was cancelled")
            
            print(f"Task {task_id}: {result['status']}... ({elapsed}s)")
            time.sleep(poll_interval)
            elapsed += poll_interval
        
        raise TimeoutError(f"Task {task_id} did not complete within {max_wait}s")
    
    def download_result(self, result: Dict[str, Any], output_path: str) -> None:
        """Download generated content"""
        if result["status"] != "completed":
            raise ValueError(f"Task not completed: {result['status']}")
        
        if not result.get("output") or not result["output"].get("file_path"):
            raise ValueError("No output file in result")
        
        file_path = result["output"]["file_path"]
        
        # If it's a local path, copy it
        if Path(file_path).exists():
            with open(file_path, "rb") as f:
                with open(output_path, "wb") as out:
                    out.write(f.read())
        else:
            # Otherwise treat as remote URL
            response = self.session.get(file_path, timeout=self.timeout)
            response.raise_for_status()
            with open(output_path, "wb") as f:
                f.write(response.content)


# Example usage
if __name__ == "__main__":
    client = MultimodalAIClient()
    
    # Check health
    print("Health check:", client.health_check())
    
    # Generate image
    print("\nGenerating image...")
    result = client.text_to_image(
        prompt="A beautiful sunset over mountains",
        wait=True
    )
    print("Result:", result)
    
    if result["status"] == "completed":
        client.download_result(result, "generated_image.png")
        print("Image saved to generated_image.png")
