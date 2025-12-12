"""
Jilo Pipeline Service Wrapper
=============================

Wraps the jilo inference pipeline for use in FastAPI backend.
Handles image conversion, pipeline execution, and result formatting.
"""

import os
import sys
import base64
import tempfile
from pathlib import Path
from typing import Dict, Optional, Tuple
import numpy as np
import cv2
from PIL import Image
from io import BytesIO

# Add jilo directory to path
jilo_path = Path(__file__).parent.parent / 'jilo'
if str(jilo_path) not in sys.path:
    sys.path.insert(0, str(jilo_path))

# Also add jilo parent to handle relative imports
jilo_parent = Path(__file__).parent.parent
if str(jilo_parent) not in sys.path:
    sys.path.insert(0, str(jilo_parent))

try:
    from inference.pipeline import create_pipeline
    JILO_AVAILABLE = True
except ImportError as e:
    JILO_AVAILABLE = False
    print(f"Warning: Jilo pipeline not available: {e}")


class JiloPipelineService:
    """Service wrapper for Jilo inference pipeline."""
    
    def __init__(self, device: str = 'cpu'):
        """Initialize the pipeline service."""
        self.device = device
        self.pipeline = None
        self._initialized = False
        
    def initialize(self):
        """Lazy initialization of pipeline."""
        if not JILO_AVAILABLE:
            raise RuntimeError("Jilo pipeline not available. Check dependencies.")
        
        if not self._initialized:
            try:
                self.pipeline = create_pipeline(device=self.device)
                self._initialized = True
            except Exception as e:
                raise RuntimeError(f"Failed to initialize pipeline: {e}")
    
    def decode_image(self, image_data: bytes) -> np.ndarray:
        """Decode image bytes to numpy array (RGB)."""
        try:
            image = Image.open(BytesIO(image_data))
            image_rgb = image.convert('RGB')
            return np.array(image_rgb)
        except Exception as e:
            raise ValueError(f"Failed to decode image: {e}")
    
    def decode_base64_image(self, base64_string: str) -> np.ndarray:
        """Decode base64 image string to numpy array."""
        try:
            if "base64," in base64_string:
                base64_string = base64_string.split("base64,")[1]
            image_data = base64.b64decode(base64_string)
            return self.decode_image(image_data)
        except Exception as e:
            raise ValueError(f"Failed to decode base64 image: {e}")
    
    def run_inference(
        self,
        face_image: np.ndarray,
        eye_image: np.ndarray,
        pallor_image: Optional[np.ndarray] = None
    ) -> Dict:
        """
        Run inference on images.
        
        Args:
            face_image: Face image (RGB numpy array)
            eye_image: Eye image (RGB numpy array)
            pallor_image: Pallor/palm image (RGB numpy array). If None, uses face_image as fallback.
        
        Returns:
            Complete inference results including scores, confidence, explanations, heatmaps
        """
        if not self._initialized:
            self.initialize()
        
        # Use face_image as pallor fallback if not provided
        if pallor_image is None:
            pallor_image = face_image.copy()
        
        # Run inference
        results = self.pipeline.predict(
            face_image,
            pallor_image,
            eye_image,
            return_explanations=True
        )
        
        return results
    
    def generate_heatmaps(
        self,
        results: Dict,
        output_dir: Optional[str] = None
    ) -> Dict[str, Dict[str, str]]:
        """
        Generate heatmap overlays.
        
        Args:
            results: Inference results from run_inference
            output_dir: Directory to save heatmaps (None = temp directory)
        
        Returns:
            Dictionary mapping condition -> modality -> filepath
        """
        if not self._initialized:
            self.initialize()
        
        if output_dir is None:
            output_dir = tempfile.mkdtemp(prefix='jilo_heatmaps_')
        
        heatmap_paths = self.pipeline.generate_heatmap_overlays(
            results,
            output_dir=output_dir
        )
        
        return heatmap_paths
    
    def heatmap_to_base64(self, filepath: str) -> str:
        """Convert heatmap image file to base64 string."""
        try:
            with open(filepath, 'rb') as f:
                image_data = f.read()
            base64_str = base64.b64encode(image_data).decode('utf-8')
            return f"data:image/jpeg;base64,{base64_str}"
        except Exception as e:
            raise ValueError(f"Failed to convert heatmap to base64: {e}")
    
    def format_results(
        self,
        results: Dict,
        heatmap_paths: Optional[Dict[str, Dict[str, str]]] = None
    ) -> Dict:
        """
        Format pipeline results to match ScreeningResult schema.
        
        Args:
            results: Raw inference results
            heatmap_paths: Heatmap file paths (optional)
        
        Returns:
            Formatted results matching ScreeningResult format
        """
        # Format using pipeline's formatter
        formatted = self.pipeline.format_output_json(results)
        
        # Convert heatmaps to base64 if provided
        heatmaps_base64 = {}
        if heatmap_paths:
            for condition, modalities in heatmap_paths.items():
                heatmaps_base64[condition] = {}
                for modality, filepath in modalities.items():
                    try:
                        heatmaps_base64[condition][modality] = self.heatmap_to_base64(filepath)
                    except Exception as e:
                        print(f"Warning: Failed to convert heatmap {filepath}: {e}")
        
        # Add heatmaps to formatted output
        formatted['heatmaps'] = heatmaps_base64
        
        return formatted


# Global service instance (singleton pattern)
_pipeline_service: Optional[JiloPipelineService] = None


def get_pipeline_service(device: str = 'cpu') -> JiloPipelineService:
    """Get or create pipeline service instance."""
    global _pipeline_service
    if _pipeline_service is None:
        _pipeline_service = JiloPipelineService(device=device)
    return _pipeline_service


def is_jilo_available() -> bool:
    """Check if Jilo pipeline is available."""
    return JILO_AVAILABLE

