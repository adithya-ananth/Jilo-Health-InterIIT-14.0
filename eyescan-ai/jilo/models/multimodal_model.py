"""
Complete multimodal model for health screening.
Integrates encoders, fusion, and multi-label classification heads.
"""

import torch
import torch.nn as nn
from typing import Dict, Tuple, Optional
import sys
sys.path.append('..')

from config.model_config import ModelConfig
from models.encoders import SharedEncoder
from models.fusion import FusionModule


class MultimodalHealthModel(nn.Module):
    """
    Complete multimodal model following the proposed architecture.
    
    Architecture:
    1. Shared encoder processes face, pallor, and eye images
    2. Cross-attention fusion combines embeddings
    3. Multi-label classification heads predict condition risks
    """
    
    def __init__(self, config: ModelConfig):
        """
        Args:
            config: ModelConfig object with hyperparameters
        """
        super().__init__()
        
        self.config = config
        
        # Shared encoder for all modalities (saves parameters)
        self.encoder = SharedEncoder(
            encoder_name=config.encoder_name,
            embedding_dim=config.embedding_dim,
            num_modalities=config.num_modalities
        )
        
        # Cross-modal fusion module
        self.fusion = FusionModule(
            embedding_dim=config.embedding_dim,
            fusion_dim=config.fusion_dim,
            num_heads=config.num_attention_heads,
            num_layers=2,  # 1-3 layers as per architecture
            dropout=config.dropout_rate
        )
        
        # Multi-label classification head (one per condition)
        self.classifier = nn.Sequential(
            nn.Linear(config.fusion_dim, config.fusion_dim // 2),
            nn.ReLU(),
            nn.Dropout(config.dropout_rate),
            nn.Linear(config.fusion_dim // 2, config.num_conditions)
        )
        
        # Optional: Regression heads for quantitative predictions
        # (e.g., hemoglobin level, bilirubin level)
        self.regression_heads = nn.ModuleDict({
            'hemoglobin': nn.Linear(config.fusion_dim, 1),  # For anemia
            'bilirubin': nn.Linear(config.fusion_dim, 1)   # For jaundice
        })
        
        # Temperature parameter for calibration
        self.temperature = nn.Parameter(
            torch.tensor(config.temperature), 
            requires_grad=False
        )
    
    def forward(
        self, 
        face: torch.Tensor, 
        pallor: torch.Tensor, 
        eye: torch.Tensor,
        return_attention: bool = True
    ) -> Dict:
        """
        Forward pass through the model.
        
        Args:
            face: Face image [batch_size, 3, H, W]
            pallor: Pallor image [batch_size, 3, H, W]
            eye: Eye image [batch_size, 3, H, W]
            return_attention: Whether to return attention weights
        
        Returns:
            Dictionary containing:
                - logits: Raw classification scores [batch_size, num_conditions]
                - probabilities: Calibrated probabilities [batch_size, num_conditions]
                - regression: Dict of regression predictions
                - attention_info: Attention weights and modality importance (if requested)
                - embeddings: Raw embeddings from encoders (for Grad-CAM)
        """
        # Encode each modality
        embeddings = self.encoder(face, pallor, eye)
        
        # Fuse modalities with cross-attention
        fused_features, attention_info = self.fusion(embeddings)
        
        # Multi-label classification
        logits = self.classifier(fused_features)
        
        # Apply temperature scaling for calibration
        calibrated_logits = logits / self.temperature
        probabilities = torch.sigmoid(calibrated_logits)
        
        # Regression predictions
        regression_outputs = {
            'hemoglobin': self.regression_heads['hemoglobin'](fused_features),
            'bilirubin': self.regression_heads['bilirubin'](fused_features)
        }
        
        # Prepare output
        output = {
            'logits': logits,
            'probabilities': probabilities,
            'regression': regression_outputs,
            'embeddings': embeddings,
            'fused_features': fused_features
        }
        
        if return_attention:
            output['attention_info'] = attention_info
        
        return output
    
    def get_feature_maps(
        self, 
        image: torch.Tensor, 
        modality: str
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Get feature maps from encoder for Grad-CAM visualization.
        
        Args:
            image: Input image [batch_size, 3, H, W]
            modality: Modality name ('face', 'pallor', or 'eye')
        
        Returns:
            features: Feature maps from last conv layer [batch_size, C, H', W']
            embedding: Final embedding [batch_size, embedding_dim]
        """
        return self.encoder.get_feature_maps(image, modality)
    
    def predict_confidence(self, probabilities: torch.Tensor) -> torch.Tensor:
        """
        Compute confidence scores based on predictive entropy.
        
        Args:
            probabilities: Predicted probabilities [batch_size, num_conditions]
        
        Returns:
            confidence: Confidence scores [batch_size, num_conditions]
        """
        # Entropy-based confidence: confidence = 1 - normalized_entropy
        # H = -p*log(p) - (1-p)*log(1-p)
        eps = 1e-7
        p = torch.clamp(probabilities, eps, 1 - eps)
        entropy = -(p * torch.log(p) + (1 - p) * torch.log(1 - p))
        
        # Normalize entropy (max entropy for p=0.5 is log(2))
        max_entropy = torch.log(torch.tensor(2.0))
        normalized_entropy = entropy / max_entropy
        
        # Confidence = 1 - normalized_entropy
        confidence = 1 - normalized_entropy
        
        return confidence
    
    def set_temperature(self, temperature: float):
        """
        Update temperature for calibration.
        
        Args:
            temperature: New temperature value
        """
        self.temperature.data = torch.tensor(temperature)


def create_model(config: Optional[ModelConfig] = None) -> MultimodalHealthModel:
    """
    Factory function to create the multimodal model.
    
    Args:
        config: ModelConfig object (creates default if None)
    
    Returns:
        model: Initialized MultimodalHealthModel
    """
    if config is None:
        config = ModelConfig()
    
    model = MultimodalHealthModel(config)
    
    # Print model summary
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    
    print(f"Model created successfully!")
    print(f"Total parameters: {total_params:,} ({total_params/1e6:.2f}M)")
    print(f"Trainable parameters: {trainable_params:,} ({trainable_params/1e6:.2f}M)")
    print(f"Target: ≤10M parameters ✓" if total_params <= 10e6 else "⚠ Exceeds 10M target")
    
    return model


if __name__ == "__main__":
    # Test model creation
    config = ModelConfig()
    model = create_model(config)
    
    # Test forward pass with dummy data
    batch_size = 2
    face = torch.randn(batch_size, 3, 224, 224)
    pallor = torch.randn(batch_size, 3, 224, 224)
    eye = torch.randn(batch_size, 3, 224, 224)
    
    with torch.no_grad():
        output = model(face, pallor, eye)
    
    print("\nOutput shapes:")
    print(f"  Probabilities: {output['probabilities'].shape}")
    print(f"  Modality weights: {output['attention_info']['modality_weights'].shape}")
    print(f"  Hemoglobin prediction: {output['regression']['hemoglobin'].shape}")
    print("\nModel test successful!")