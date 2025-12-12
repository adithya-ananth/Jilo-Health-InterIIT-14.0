"""
Feature encoders for each imaging modality.
Implements lightweight CNN encoders based on MobileNetV2.
"""

import torch
import torch.nn as nn
import timm


class ModalityEncoder(nn.Module):
    """
    Encoder for a single modality (face, pallor, or eye).
    Uses pretrained MobileNetV2 as backbone with custom projection head.
    """
    
    def __init__(self, encoder_name: str, embedding_dim: int, pretrained: bool = True):
        """
        Args:
            encoder_name: Name of the timm model (e.g., 'mobilenetv2_100')
            embedding_dim: Output embedding dimension
            pretrained: Whether to load ImageNet pretrained weights
        """
        super().__init__()
        
        # Load pretrained encoder (remove classification head)
        self.backbone = timm.create_model(
            encoder_name,
            pretrained=pretrained,
            num_classes=0,  # Remove classifier
            global_pool='avg'  # Add global average pooling
        )
        
        # Get the output dimension of the backbone
        backbone_out_dim = self.backbone.num_features
        
        # Projection head to reduce to embedding_dim
        self.projection = nn.Sequential(
            nn.Linear(backbone_out_dim, embedding_dim * 2),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(embedding_dim * 2, embedding_dim),
            nn.LayerNorm(embedding_dim)
        )
        
        self.embedding_dim = embedding_dim
    
    def forward(self, x):
        """
        Args:
            x: Input image tensor [batch_size, 3, H, W]
        
        Returns:
            embedding: Feature embedding [batch_size, embedding_dim]
        """
        features = self.backbone(x)  # [batch_size, backbone_out_dim]
        embedding = self.projection(features)  # [batch_size, embedding_dim]
        return embedding
    
    def get_feature_maps(self, x):
        """
        Extract feature maps from last conv layer for Grad-CAM.
        
        Args:
            x: Input image tensor [batch_size, 3, H, W]
        
        Returns:
            features: Feature maps from last conv layer
            embedding: Final embedding
        """
        # Get features from the backbone (before global pooling)
        features = self.backbone.forward_features(x)  # [batch_size, C, H', W']
        
        # Apply global pooling and projection
        pooled = self.backbone.global_pool(features)
        if pooled.dim() > 2:
            pooled = pooled.flatten(1)
        embedding = self.projection(pooled)
        
        return features, embedding


class SharedEncoder(nn.Module):
    """
    Shared encoder for all modalities to save parameters.
    Can be used instead of separate encoders for efficiency.
    """
    
    def __init__(self, encoder_name: str, embedding_dim: int, num_modalities: int = 3):
        """
        Args:
            encoder_name: Name of the timm model
            embedding_dim: Output embedding dimension per modality
            num_modalities: Number of modalities (3: face, pallor, eye)
        """
        super().__init__()
        
        # Single shared backbone
        self.encoder = ModalityEncoder(encoder_name, embedding_dim, pretrained=True)
        self.num_modalities = num_modalities
    
    def forward(self, face, pallor, eye):
        """
        Process all three modalities through shared encoder.
        
        Args:
            face: Face image [batch_size, 3, H, W]
            pallor: Pallor image [batch_size, 3, H, W]
            eye: Eye image [batch_size, 3, H, W]
        
        Returns:
            embeddings: Dictionary of embeddings for each modality
        """
        face_emb = self.encoder(face)
        pallor_emb = self.encoder(pallor)
        eye_emb = self.encoder(eye)
        
        return {
            'face': face_emb,
            'pallor': pallor_emb,
            'eye': eye_emb
        }
    
    def get_feature_maps(self, x, modality_name):
        """
        Get feature maps for a specific modality for Grad-CAM.
        
        Args:
            x: Input image
            modality_name: Name of modality (for tracking)
        
        Returns:
            features: Feature maps
            embedding: Final embedding
        """
        return self.encoder.get_feature_maps(x)


class MultiModalEncoder(nn.Module):
    """
    Separate encoders for each modality (alternative to shared encoder).
    Uses more parameters but allows modality-specific learning.
    """
    
    def __init__(self, encoder_name: str, embedding_dim: int):
        super().__init__()
        
        self.face_encoder = ModalityEncoder(encoder_name, embedding_dim)
        self.pallor_encoder = ModalityEncoder(encoder_name, embedding_dim)
        self.eye_encoder = ModalityEncoder(encoder_name, embedding_dim)
    
    def forward(self, face, pallor, eye):
        """Process all modalities through separate encoders."""
        return {
            'face': self.face_encoder(face),
            'pallor': self.pallor_encoder(pallor),
            'eye': self.eye_encoder(eye)
        }
    
    def get_feature_maps(self, x, modality_name):
        """Get feature maps for specific modality."""
        encoder = getattr(self, f"{modality_name}_encoder")
        return encoder.get_feature_maps(x)