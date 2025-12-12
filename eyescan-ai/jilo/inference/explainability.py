"""
Explainability module for generating visual explanations.
Implements Grad-CAM and attention visualization.
"""

import torch
import torch.nn.functional as F
import numpy as np
import cv2
from typing import Dict, List, Tuple, Optional
import sys
sys.path.append('..')

from config.model_config import MODALITY_EXPLANATIONS


class GradCAM:
    """
    Gradient-weighted Class Activation Mapping (Grad-CAM).
    Generates heatmaps showing which regions of input images are important.
    """
    
    def __init__(self, model, target_layer):
        """
        Args:
            model: PyTorch model
            target_layer: Layer to compute gradients on (last conv layer)
        """
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        # Register hooks
        self._register_hooks()
    
    def _register_hooks(self):
        """Register forward and backward hooks on target layer."""
        
        def forward_hook(module, input, output):
            self.activations = output.detach()
        
        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0].detach()
        
        # Navigate to target layer in encoder
        target = self.model.encoder.encoder.backbone
        for name, module in target.named_modules():
            if name == self.target_layer:
                module.register_forward_hook(forward_hook)
                module.register_full_backward_hook(backward_hook)
                return

        # for name, _ in target.named_modules():
        #     print(name)
        
        found_module = None
        try:
            found_module = target.get_submodule(self.target_layer)
        except Exception:
            # Fallback: search by exact name, endswith, or substring match
            for name, module in target.named_modules():
                if name == self.target_layer or name.endswith(self.target_layer) or self.target_layer in name:
                    found_module = module
                    break

        if found_module is not None:
            found_module.register_forward_hook(forward_hook)
            # Use full backward hook when available, else fall back
            try:
                found_module.register_full_backward_hook(backward_hook)
            except AttributeError:
                found_module.register_backward_hook(backward_hook)
            return

        raise ValueError(f"Target layer {self.target_layer} not found in backbone (searched for '{self.target_layer}')")

        raise ValueError(f"Target layer {self.target_layer} not found")
    
    def generate_cam(
        self, 
        image: torch.Tensor, 
        target_class: int,
        modality: str
    ) -> np.ndarray:
        """
        Generate Grad-CAM heatmap for a specific condition.
        
        Args:
            image: Input image tensor [1, 3, H, W]
            target_class: Index of target condition
            modality: Modality name ('face', 'pallor', 'eye')
        
        Returns:
            heatmap: Grad-CAM heatmap [H, W] normalized to [0, 1]
        """
        self.model.eval()

        # Ensure gradients are enabled for the forward/backward used by Grad-CAM
        # The pipeline may call predict() under `torch.no_grad()`. Run the
        # CAM forward+backward inside `torch.enable_grad()` so tensors have
        # grad_fn and backward will work.
        with torch.enable_grad():
            # Forward pass (model expects three modality inputs; pass same image
            # into the modality-specific branch as done elsewhere)
            if modality == 'face':
                output = self.model(image, image, image, return_attention=False)
            elif modality == 'pallor':
                output = self.model(image, image, image, return_attention=False)
            else:  # eye
                output = self.model(image, image, image, return_attention=False)

            # Get logits for target class
            logits = output['logits']
            target_score = logits[0, target_class]

            # Backward pass
            self.model.zero_grad()
            target_score.backward(retain_graph=True)
        
        # Get gradients and activations
        gradients = self.gradients  # [1, C, H', W']
        activations = self.activations  # [1, C, H', W']
        
        # Global average pooling of gradients
        weights = torch.mean(gradients, dim=(2, 3), keepdim=True)  # [1, C, 1, 1]
        
        # Weighted combination of activation maps
        cam = torch.sum(weights * activations, dim=1, keepdim=True)  # [1, 1, H', W']
        cam = F.relu(cam)  # ReLU to keep positive contributions
        
        # Resize to input size
        cam = F.interpolate(
            cam, 
            size=(image.shape[2], image.shape[3]), 
            mode='bilinear', 
            align_corners=False
        )
        
        # Normalize to [0, 1]
        cam = cam.squeeze().cpu().numpy()
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)
        
        return cam
    
    def generate_multi_condition_cam(
        self,
        image: torch.Tensor,
        modality: str,
        num_conditions: int
    ) -> Dict[int, np.ndarray]:
        """
        Generate Grad-CAM heatmaps for all conditions.
        
        Args:
            image: Input image tensor
            modality: Modality name
            num_conditions: Number of target conditions
        
        Returns:
            cams: Dictionary mapping condition index to heatmap
        """
        cams = {}
        for condition_idx in range(num_conditions):
            cam = self.generate_cam(image, condition_idx, modality)
            cams[condition_idx] = cam
        
        return cams


class ExplainabilityEngine:
    """
    Complete explainability engine for the multimodal model.
    Generates visual explanations and textual summaries.
    """
    
    def __init__(self, model, config):
        """
        Args:
            model: MultimodalHealthModel instance
            config: ModelConfig object
        """
        self.model = model
        self.config = config
        
        # Initialize Grad-CAM
        self.grad_cam = GradCAM(model, config.target_layer_name)
    
    def generate_explanations(
        self,
        images: Dict[str, torch.Tensor],
        predictions: Dict,
        threshold: float = 0.5
    ) -> Dict:
        """
        Generate complete explanations for model predictions.
        
        Args:
            images: Dictionary of input images {'face', 'pallor', 'eye'}
            predictions: Model output dictionary
            threshold: Threshold for considering a condition as positive
        
        Returns:
            explanations: Dictionary containing all explanation components
        """
        probabilities = predictions['probabilities'][0]  # [num_conditions]
        attention_info = predictions['attention_info']
        
        # Identify high-risk conditions
        high_risk_conditions = []
        for i, prob in enumerate(probabilities):
            if prob > threshold:
                high_risk_conditions.append({
                    'index': i,
                    'name': self.config.conditions[i],
                    'probability': prob.item()
                })
        
        # Generate Grad-CAM heatmaps for high-risk conditions
        heatmaps = {}
        for condition_info in high_risk_conditions:
            condition_idx = condition_info['index']
            condition_name = condition_info['name']
            
            heatmaps[condition_name] = {
                'face': self.grad_cam.generate_cam(
                    images['face'], condition_idx, 'face'
                ),
                'pallor': self.grad_cam.generate_cam(
                    images['pallor'], condition_idx, 'pallor'
                ),
                'eye': self.grad_cam.generate_cam(
                    images['eye'], condition_idx, 'eye'
                )
            }
        
        # Extract modality importance
        modality_weights = attention_info['modality_weights'][0]  # [3]
        modality_importance = {
            'face': modality_weights[0].item(),
            'pallor': modality_weights[1].item(),
            'eye': modality_weights[2].item()
        }
        
        # Generate textual explanations
        text_explanations = self._generate_text_explanations(
            high_risk_conditions,
            modality_importance
        )
        
        return {
            'heatmaps': heatmaps,
            'modality_importance': modality_importance,
            'text_explanations': text_explanations,
            'high_risk_conditions': high_risk_conditions
        }
    
    def _generate_text_explanations(
        self,
        high_risk_conditions: List[Dict],
        modality_importance: Dict[str, float]
    ) -> List[str]:
        """
        Generate human-readable text explanations.
        
        Args:
            high_risk_conditions: List of high-risk condition dictionaries
            modality_importance: Modality attention weights
        
        Returns:
            explanations: List of text explanations
        """
        explanations = []
        
        for condition_info in high_risk_conditions:
            condition_name = condition_info['name']
            probability = condition_info['probability']
            
            # Find most important modality for this condition
            max_modality = max(modality_importance, key=modality_importance.get)
            max_weight = modality_importance[max_modality]
            
            # Get condition-specific explanation
            if condition_name in MODALITY_EXPLANATIONS:
                modality_text = MODALITY_EXPLANATIONS[condition_name].get(
                    max_modality, 
                    "Signs detected"
                )
            else:
                modality_text = f"Signs detected in {max_modality} image"
            
            # Construct explanation
            explanation = (
                f"{condition_name.upper()} (Risk: {probability:.1%}): "
                f"{modality_text} (attention: {max_weight:.2f}). "
            )
            
            explanations.append(explanation)
        
        return explanations
    
    def overlay_heatmap(
        self,
        image: np.ndarray,
        heatmap: np.ndarray,
        alpha: float = 0.4,
        colormap: int = cv2.COLORMAP_JET
    ) -> np.ndarray:
        """
        Overlay Grad-CAM heatmap on original image.
        
        Args:
            image: Original image (H, W, 3) in RGB, values [0, 255]
            heatmap: Grad-CAM heatmap (H, W) in [0, 1]
            alpha: Transparency of heatmap overlay
            colormap: OpenCV colormap
        
        Returns:
            overlay: Image with heatmap overlay
        """
        # Resize heatmap to match image size
        if heatmap.shape != image.shape[:2]:
            heatmap = cv2.resize(heatmap, (image.shape[1], image.shape[0]))
        
        # Convert heatmap to colormap
        heatmap_colored = cv2.applyColorMap(
            (heatmap * 255).astype(np.uint8), 
            colormap
        )
        heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
        
        # Ensure image is uint8
        if image.dtype != np.uint8:
            image = (image * 255).astype(np.uint8)
        
        # Overlay
        overlay = cv2.addWeighted(image, 1 - alpha, heatmap_colored, alpha, 0)
        
        return overlay
    
    def create_attention_visualization(
        self,
        modality_importance: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Create visualization data for modality attention weights.
        
        Args:
            modality_importance: Dictionary of modality weights
        
        Returns:
            visualization_data: Formatted for frontend display
        """
        # Sort by importance
        sorted_modalities = sorted(
            modality_importance.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        return {
            'modalities': [m[0] for m in sorted_modalities],
            'weights': [m[1] for m in sorted_modalities],
            'labels': [
                f"{m[0].capitalize()}: {m[1]:.2%}" 
                for m in sorted_modalities
            ]
        }