"""
Complete inference pipeline for multimodal health screening.
Orchestrates preprocessing, model inference, and explainability.
"""

import torch
import numpy as np
from typing import Dict, List, Optional, Tuple
import sys
sys.path.append('..')

from config.model_config import (
    ModelConfig, 
    CONDITION_THRESHOLDS, 
    CONDITION_RECOMMENDATIONS
)
from models.multimodal_model import create_model
from utils.preprocessing import create_preprocessor, ColorAnalyzer
from inference.explainability import ExplainabilityEngine


class HealthScreeningPipeline:
    """
    End-to-end inference pipeline for health screening.
    
    Pipeline stages:
    1. Image preprocessing and quality check
    2. Feature extraction via encoders
    3. Multimodal fusion
    4. Multi-label classification
    5. Explainability generation
    """
    
    def __init__(
        self, 
        model_path: Optional[str] = None,
        config: Optional[ModelConfig] = None,
        device: str = 'cpu'
    ):
        """
        Args:
            model_path: Path to pretrained model weights (None = random init)
            config: ModelConfig object
            device: Device for inference ('cpu' or 'cuda')
        """
        self.device = torch.device(device)
        
        # Initialize config
        self.config = config if config is not None else ModelConfig()
        
        # Create model
        self.model = create_model(self.config)
        self.model.to(self.device)
        self.model.eval()
        
        # Load pretrained weights if provided
        if model_path is not None:
            self._load_weights(model_path)
        
        # Initialize preprocessor
        self.preprocessor = create_preprocessor(self.config.image_size)
        
        # Initialize explainability engine
        self.explainer = ExplainabilityEngine(self.model, self.config)
        
        # Initialize color analyzer
        self.color_analyzer = ColorAnalyzer()
    
    def _load_weights(self, model_path: str):
        """Load pretrained model weights."""
        try:
            state_dict = torch.load(model_path, map_location=self.device)
            self.model.load_state_dict(state_dict)
            print(f"Loaded model weights from {model_path}")
        except Exception as e:
            print(f"Warning: Could not load weights from {model_path}: {e}")
            print("Using randomly initialized weights.")
    
    def preprocess_inputs(
        self,
        face_image: np.ndarray,
        pallor_image: np.ndarray,
        eye_image: np.ndarray,
        check_quality: bool = True
    ) -> Tuple[Dict[str, torch.Tensor], Dict[str, Dict]]:
        """
        Preprocess all input images.
        
        Args:
            face_image: Face image (H, W, 3) in RGB
            pallor_image: Pallor image (palm/nail/lip)
            eye_image: Eye/sclera image
            check_quality: Whether to perform quality checks
        
        Returns:
            tensors: Dictionary of preprocessed tensors
            quality_info: Dictionary of quality metrics
        """
        quality_info = {}
        
        # Quality checks
        if check_quality:
            quality_info['face'] = self.preprocessor.check_image_quality(face_image)
            quality_info['pallor'] = self.preprocessor.check_image_quality(pallor_image)
            quality_info['eye'] = self.preprocessor.check_image_quality(eye_image)
            
            # Check if any image fails quality check
            failed_checks = []
            for modality, metrics in quality_info.items():
                if not metrics['is_acceptable']:
                    failed_checks.append(modality)
            
            if failed_checks:
                print(f"Warning: Quality issues detected in: {', '.join(failed_checks)}")
        
        # Preprocess images
        tensors = self.preprocessor.preprocess_batch(
            face_image, 
            pallor_image, 
            eye_image
        )
        
        # Move to device
        for key in tensors:
            tensors[key] = tensors[key].to(self.device)
        
        return tensors, quality_info
    
    @torch.no_grad()
    def predict(
        self,
        face_image: np.ndarray,
        pallor_image: np.ndarray,
        eye_image: np.ndarray,
        return_explanations: bool = True
    ) -> Dict:
        """
        Run inference on input images.
        
        Args:
            face_image: Face image (H, W, 3) in RGB
            pallor_image: Pallor image
            eye_image: Eye/sclera image
            return_explanations: Whether to generate explanations
        
        Returns:
            results: Complete inference results including scores, confidence, explanations
        """
        # Preprocess inputs
        tensors, quality_info = self.preprocess_inputs(
            face_image, 
            pallor_image, 
            eye_image
        )
        
        # Run model inference
        predictions = self.model(
            tensors['face'],
            tensors['pallor'],
            tensors['eye'],
            return_attention=True
        )
        
        # Extract probabilities and compute confidence
        probabilities = predictions['probabilities'][0]  # [num_conditions]
        confidence = self.model.predict_confidence(probabilities.unsqueeze(0))[0]
        
        # Build condition scores dictionary
        scores = {}
        confidence_dict = {}
        for i, condition in enumerate(self.config.conditions):
            scores[condition] = probabilities[i].item()
            confidence_dict[condition] = confidence[i].item()
        
        # Extract modality attention
        modality_weights = predictions['attention_info']['modality_weights'][0]
        attention = {
            'face': modality_weights[0].item(),
            'pallor': modality_weights[1].item(),
            'eye': modality_weights[2].item()
        }
        
        # Color analysis (auxiliary features)
        color_analysis = {
            'pallor_metrics': self.color_analyzer.analyze_pallor(pallor_image),
            'jaundice_metrics': self.color_analyzer.analyze_jaundice(eye_image)
        }
        
        # Generate explanations
        explanations = None
        heatmap_data = None
        if return_explanations:
            explanations = self.explainer.generate_explanations(
                tensors,
                predictions,
                threshold=0.5
            )
            
            # Store original images for heatmap overlay
            heatmap_data = {
                'original_images': {
                    'face': face_image,
                    'pallor': pallor_image,
                    'eye': eye_image
                },
                'heatmaps': explanations['heatmaps']
                # 'heatmaps': {}
            }
        
        # Compile results
        results = {
            'scores': scores,
            'confidence': confidence_dict,
            'attention': attention,
            'quality_info': quality_info,
            'color_analysis': color_analysis,
            'explanations': explanations,
            'heatmap_data': heatmap_data,
            'regression': {
                'hemoglobin': predictions['regression']['hemoglobin'][0].item(),
                'bilirubin': predictions['regression']['bilirubin'][0].item()
            }
        }
        
        return results
    
    def format_output_json(self, results: Dict) -> Dict:
        """
        Format results as JSON for API response.
        
        Args:
            results: Raw inference results
        
        Returns:
            formatted: JSON-serializable dictionary
        """
        # Identify high-risk conditions
        high_risk = []
        for condition, score in results['scores'].items():
            threshold = CONDITION_THRESHOLDS.get(condition, 0.5)
            if score > threshold:
                high_risk.append({
                    'condition': condition,
                    'risk_score': round(score, 3),
                    'confidence': round(results['confidence'][condition], 3),
                    'recommendation': CONDITION_RECOMMENDATIONS.get(
                        condition, 
                        "Consult a healthcare professional."
                    )
                })
        
        # Sort by risk score
        high_risk.sort(key=lambda x: x['risk_score'], reverse=True)
        
        # Format output
        output = {
            'status': 'success',
            'timestamp': None,  # Add timestamp in API layer
            'summary': {
                'total_conditions_screened': len(self.config.conditions),
                'high_risk_conditions': len(high_risk),
                'overall_confidence': round(
                    np.mean(list(results['confidence'].values())), 3
                )
            },
            'scores': {
                k: round(v, 3) for k, v in results['scores'].items()
            },
            'confidence': {
                k: round(v, 3) for k, v in results['confidence'].items()
            },
            'attention': {
                k: round(v, 3) for k, v in results['attention'].items()
            },
            'high_risk_conditions': high_risk,
            'quality_checks': {
                modality: {
                    'acceptable': info['is_acceptable'],
                    'issues': [
                        k for k, v in info.items() 
                        if k.startswith('is_') and k != 'is_acceptable' and v
                    ] + [
                        k for k, v in info.items()
                        if k in ['blur_detected', 'too_dark', 'too_bright', 'low_contrast'] and v
                    ]
                }
                for modality, info in results['quality_info'].items()
            },
            'regression_predictions': results['regression'],
            'explanations': {
                'text': results['explanations']['text_explanations'] if results['explanations'] else [],
                'modality_importance': results['attention']
            }
        }
        
        return output
    
    def generate_heatmap_overlays(
        self,
        results: Dict,
        output_dir: str = 'heatmaps'
    ) -> Dict[str, Dict[str, str]]:
        """
        Generate and save heatmap overlay images.
        
        Args:
            results: Inference results containing heatmap data
            output_dir: Directory to save heatmap images
        
        Returns:
            heatmap_paths: Dictionary mapping conditions and modalities to file paths
        """
        import os
        import cv2
        from datetime import datetime
        
        os.makedirs(output_dir, exist_ok=True)
        
        heatmap_paths = {}
        
        if results['heatmap_data'] is None:
            return heatmap_paths
        
        original_images = results['heatmap_data']['original_images']
        heatmaps = results['heatmap_data']['heatmaps']
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for condition, modality_heatmaps in heatmaps.items():
            heatmap_paths[condition] = {}
            
            for modality, heatmap in modality_heatmaps.items():
                # Get original image
                original = original_images[modality]
                
                # Generate overlay using the explainer
                try:
                    overlay = self.explainer.overlay_heatmap(original, heatmap)
                except Exception as e:
                    # If overlay fails, skip saving this modality
                    print(f"Warning: Failed to create overlay for {condition}/{modality}: {e}")
                    continue

                # Save image
                filename = f"{condition}_{modality}_{timestamp}.jpg"
                filepath = os.path.join(output_dir, filename)

                # Convert RGB overlay to BGR for OpenCV
                try:
                    overlay_bgr = cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR)
                except Exception:
                    # If conversion fails, assume overlay is already BGR or single channel
                    overlay_bgr = overlay

                try:
                    cv2.imwrite(filepath, overlay_bgr)
                    heatmap_paths[condition][modality] = filepath
                except Exception as e:
                    print(f"Warning: Failed to write heatmap image to {filepath}: {e}")
        
        return heatmap_paths


def create_pipeline(
    model_path: Optional[str] = None,
    device: str = 'cpu'
) -> HealthScreeningPipeline:
    """
    Factory function to create inference pipeline.
    
    Args:
        model_path: Path to pretrained weights
        device: Device for inference
    
    Returns:
        pipeline: HealthScreeningPipeline instance
    """
    return HealthScreeningPipeline(model_path=model_path, device=device)


if __name__ == "__main__":
    # Demo: Create pipeline and test with dummy images
    print("Creating inference pipeline...")
    pipeline = create_pipeline(device='cpu')
    
    # Create dummy test images
    face_img = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    pallor_img = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    eye_img = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    
    print("\nRunning inference...")
    results = pipeline.predict(face_img, pallor_img, eye_img)
    
    print("\nFormatting output...")
    output_json = pipeline.format_output_json(results)
    
    print("\n" + "="*60)
    print("INFERENCE RESULTS")
    print("="*60)
    print(f"\nOverall Confidence: {output_json['summary']['overall_confidence']:.1%}")
    print(f"High Risk Conditions: {output_json['summary']['high_risk_conditions']}")
    
    print("\nCondition Scores:")
    for condition, score in output_json['scores'].items():
        conf = output_json['confidence'][condition]
        print(f"  {condition:15s}: {score:.3f} (confidence: {conf:.3f})")
    
    print("\nModality Attention:")
    for modality, weight in output_json['attention'].items():
        print(f"  {modality:10s}: {weight:.3f}")
    
    if output_json['high_risk_conditions']:
        print("\nHigh Risk Conditions:")
        for item in output_json['high_risk_conditions']:
            print(f"  • {item['condition']}: {item['risk_score']:.1%}")
            print(f"    Recommendation: {item['recommendation']}")
    
    print("\n" + "="*60)
    print("Pipeline test successful!")