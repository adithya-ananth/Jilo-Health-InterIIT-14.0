"""
Image preprocessing utilities for multimodal health screening.
Implements preprocessing pipeline from the proposed architecture.
"""

import cv2
import numpy as np
import torch
from PIL import Image
from torchvision import transforms
from typing import Tuple, Optional, Dict
import sys
sys.path.append('..')

from config.model_config import IMAGENET_MEAN, IMAGENET_STD


class ImagePreprocessor:
    """
    Preprocessor for health screening images.
    Handles color calibration, normalization, and quality checks.
    """
    
    def __init__(self, image_size: int = 224):
        """
        Args:
            image_size: Target image size for model input
        """
        self.image_size = image_size
        
        # Standard preprocessing transforms
        self.transform = transforms.Compose([
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)
        ])
        
        # Color calibration transforms (without normalization for color analysis)
        self.color_transform = transforms.Compose([
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor()
        ])
    
    def preprocess_image(
        self, 
        image: np.ndarray, 
        apply_color_correction: bool = True
    ) -> torch.Tensor:
        """
        Preprocess a single image for model input.
        
        Args:
            image: Input image as numpy array (H, W, 3) in BGR or RGB
            apply_color_correction: Whether to apply white balance correction
        
        Returns:
            tensor: Preprocessed image tensor [1, 3, H, W]
        """
        # Convert to RGB if needed
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_BGRA2RGB)
        
        # Apply color correction if requested
        if apply_color_correction:
            image = self.apply_white_balance(image)
        
        # Convert to PIL Image
        pil_image = Image.fromarray(image)
        
        # Apply transforms
        tensor = self.transform(pil_image)
        
        # Add batch dimension
        return tensor.unsqueeze(0)
    
    def apply_white_balance(self, image: np.ndarray) -> np.ndarray:
        """
        Apply white balance correction using Gray World algorithm.
        Important for consistent color analysis (e.g., jaundice detection).
        
        Args:
            image: Input image (H, W, 3) in RGB
        
        Returns:
            corrected: White-balanced image
        """
        # Gray World algorithm: adjust each channel to have same mean
        result = image.astype(np.float32)
        
        # Calculate mean of each channel
        avg_r = np.mean(result[:, :, 0])
        avg_g = np.mean(result[:, :, 1])
        avg_b = np.mean(result[:, :, 2])
        
        # Calculate gray value (average of all channels)
        gray = (avg_r + avg_g + avg_b) / 3
        
        # Scale each channel
        if avg_r > 0:
            result[:, :, 0] = np.clip(result[:, :, 0] * gray / avg_r, 0, 255)
        if avg_g > 0:
            result[:, :, 1] = np.clip(result[:, :, 1] * gray / avg_g, 0, 255)
        if avg_b > 0:
            result[:, :, 2] = np.clip(result[:, :, 2] * gray / avg_b, 0, 255)
        
        return result.astype(np.uint8)
    
    def check_image_quality(self, image: np.ndarray) -> Dict[str, float]:
        """
        Check image quality using variance-of-Laplacian for blur detection.
        
        Args:
            image: Input image (H, W, 3)
        
        Returns:
            quality_metrics: Dictionary with quality scores
        """
        # Convert to grayscale for blur detection
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image
        
        # Variance of Laplacian (higher = sharper)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Brightness (mean pixel value)
        brightness = np.mean(gray)
        
        # Contrast (standard deviation)
        contrast = np.std(gray)
        
        # Quality thresholds
        is_sharp = laplacian_var > 100  # Typical threshold
        is_bright_enough = brightness > 50 and brightness < 200
        has_contrast = contrast > 30
        
        return {
            'sharpness': laplacian_var,
            'brightness': brightness,
            'contrast': contrast,
            'is_acceptable': is_sharp and is_bright_enough and has_contrast,
            'blur_detected': laplacian_var < 100,
            'too_dark': brightness < 50,
            'too_bright': brightness > 200,
            'low_contrast': contrast < 30
        }
    
    def extract_roi(
        self, 
        image: np.ndarray, 
        bbox: Tuple[int, int, int, int]
    ) -> np.ndarray:
        """
        Extract region of interest from image.
        
        Args:
            image: Input image (H, W, 3)
            bbox: Bounding box (x, y, w, h)
        
        Returns:
            roi: Extracted region
        """
        x, y, w, h = bbox
        return image[y:y+h, x:x+w]
    
    def preprocess_batch(
        self, 
        face: np.ndarray, 
        pallor: np.ndarray, 
        eye: np.ndarray
    ) -> Dict[str, torch.Tensor]:
        """
        Preprocess all three modalities for a single patient.
        
        Args:
            face: Face image
            pallor: Pallor image (palm/nail/lip)
            eye: Eye/sclera image
        
        Returns:
            tensors: Dictionary of preprocessed tensors
        """
        return {
            'face': self.preprocess_image(face, apply_color_correction=False),
            'pallor': self.preprocess_image(pallor, apply_color_correction=True),
            'eye': self.preprocess_image(eye, apply_color_correction=True)
        }


class ColorAnalyzer:
    """
    Analyze color characteristics for specific conditions.
    Used for pallor detection (anemia) and jaundice detection.
    """
    
    @staticmethod
    def analyze_pallor(image: np.ndarray) -> Dict[str, float]:
        """
        Analyze pallor (paleness) in skin/conjunctiva images.
        
        Args:
            image: RGB image of skin or conjunctiva
        
        Returns:
            metrics: Dictionary of color metrics
        """
        # Convert to different color spaces
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        
        # Extract color channels
        r_mean = np.mean(image[:, :, 0])
        g_mean = np.mean(image[:, :, 1])
        b_mean = np.mean(image[:, :, 2])
        
        # Lightness from LAB (L channel)
        lightness = np.mean(lab[:, :, 0])
        
        # Saturation from HSV
        saturation = np.mean(hsv[:, :, 1])
        
        # Color ratios
        redness = r_mean / (g_mean + b_mean + 1e-6)
        
        return {
            'lightness': lightness,  # Higher = paler
            'saturation': saturation,  # Lower = paler
            'redness': redness,  # Lower = paler
            'r_mean': r_mean,
            'g_mean': g_mean,
            'b_mean': b_mean
        }
    
    @staticmethod
    def analyze_jaundice(sclera_image: np.ndarray) -> Dict[str, float]:
        """
        Analyze scleral color for jaundice (yellowing).
        
        Args:
            sclera_image: RGB image of sclera
        
        Returns:
            metrics: Dictionary of jaundice indicators
        """
        # Convert to LAB color space (better for color analysis)
        lab = cv2.cvtColor(sclera_image, cv2.COLOR_RGB2LAB)
        
        # L: lightness, a: green-red, b: blue-yellow
        l_mean = np.mean(lab[:, :, 0])
        a_mean = np.mean(lab[:, :, 1])
        b_mean = np.mean(lab[:, :, 2])  # Positive = yellow
        
        # Yellowness index (b channel in LAB)
        yellowness = b_mean
        
        # RGB ratios
        r_mean = np.mean(sclera_image[:, :, 0])
        g_mean = np.mean(sclera_image[:, :, 1])
        b_mean_rgb = np.mean(sclera_image[:, :, 2])
        
        yellow_ratio = (r_mean + g_mean) / (2 * b_mean_rgb + 1e-6)
        
        return {
            'yellowness': yellowness,  # Higher = more jaundiced
            'yellow_ratio': yellow_ratio,
            'l_mean': l_mean,
            'a_mean': a_mean,
            'b_mean': b_mean,
            'r_mean': r_mean,
            'g_mean': g_mean
        }


def create_preprocessor(image_size: int = 224) -> ImagePreprocessor:
    """
    Factory function to create image preprocessor.
    
    Args:
        image_size: Target image size
    
    Returns:
        preprocessor: ImagePreprocessor instance
    """
    return ImagePreprocessor(image_size)