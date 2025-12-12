"""
Configuration file for the multimodal health screening model.
Defines model architecture, conditions, and hyperparameters.
"""

from dataclasses import dataclass
from typing import List, Dict


@dataclass
class ModelConfig:
    """Configuration for the multimodal health screening model."""
    
    # Model architecture
    encoder_name: str = "mobilenetv2_100"  # Using timm model name
    embedding_dim: int = 128  # Dimension of embeddings from each modality
    fusion_dim: int = 256  # Dimension after fusion
    num_attention_heads: int = 4  # For cross-attention
    dropout_rate: float = 0.3
    
    # Input specifications
    image_size: int = 224  # Standard input size
    num_modalities: int = 3  # face, pallor, eye
    
    # Target conditions (multi-label outputs)
    conditions: List[str] = None
    
    # Calibration
    temperature: float = 1.0  # Temperature scaling for calibration
    
    # Grad-CAM settings
    target_layer_name: str = "blocks.6.0.conv_pwl"  # Last conv layer in MobileNetV2
    
    def __post_init__(self):
        if self.conditions is None:
            # Top 6 priority conditions from the problem statement
            self.conditions = [
                "anemia",
                "jaundice",
                "copd",
                "heart_failure", 
                "stroke",
                "hydration"
            ]
    
    @property
    def num_conditions(self) -> int:
        return len(self.conditions)
    
    @property
    def modality_names(self) -> List[str]:
        return ["face", "pallor", "eye"]


# Normalization statistics (ImageNet pretrained)
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

# Condition-specific thresholds (can be calibrated)
CONDITION_THRESHOLDS = {
    "anemia": 0.5,
    "jaundice": 0.5,
    "copd": 0.5,
    "heart_failure": 0.5,
    "stroke": 0.5,
    "hydration": 0.5
}

# Modality-specific explanations
MODALITY_EXPLANATIONS = {
    "anemia": {
        "face": "Facial pallor detected",
        "pallor": "Palm/nail bed shows paleness",
        "eye": "Conjunctival pallor observed"
    },
    "jaundice": {
        "face": "Facial yellowing noted",
        "pallor": "Skin tone shows yellow tint",
        "eye": "Scleral icterus (yellowing) detected"
    },
    "copd": {
        "face": "Facial cyanosis or breathing pattern",
        "pallor": "Peripheral color changes",
        "eye": "Conjunctival signs"
    },
    "heart_failure": {
        "face": "Facial edema or color changes",
        "pallor": "Peripheral perfusion issues",
        "eye": "Conjunctival congestion"
    },
    "stroke": {
        "face": "Facial asymmetry detected",
        "pallor": "Unilateral color changes",
        "eye": "Eye movement abnormalities"
    },
    "hydration": {
        "face": "Facial dryness indicators",
        "pallor": "Skin turgor changes",
        "eye": "Dry conjunctiva or sunken eyes"
    }
}


CONDITION_RECOMMENDATIONS = {
    "anemia": "Consider complete blood count (CBC) test. Consult a physician.",
    "jaundice": "Liver function tests recommended. Seek medical evaluation.",
    "copd": "Pulmonary function test advised. Consult a pulmonologist.",
    "heart_failure": "Cardiac evaluation needed. See a cardiologist.",
    "stroke": "Urgent medical attention required. Call emergency services.",
    "hydration": "Increase fluid intake. Monitor symptoms."
}