"""
Fusion module implementing cross-attention for multimodal integration.
Based on the proposed architecture's fusion strategy.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, Tuple


class CrossModalAttention(nn.Module):
    """
    Cross-modal attention mechanism for fusing multiple modalities.
    Each modality can attend to features from other modalities.
    """
    
    def __init__(self, embedding_dim: int, num_heads: int = 4, dropout: float = 0.1):
        """
        Args:
            embedding_dim: Dimension of input embeddings
            num_heads: Number of attention heads
            dropout: Dropout probability
        """
        super().__init__()
        
        self.embedding_dim = embedding_dim
        self.num_heads = num_heads
        self.head_dim = embedding_dim // num_heads
        
        assert self.head_dim * num_heads == embedding_dim, \
            "embedding_dim must be divisible by num_heads"
        
        # Query, Key, Value projections
        self.q_proj = nn.Linear(embedding_dim, embedding_dim)
        self.k_proj = nn.Linear(embedding_dim, embedding_dim)
        self.v_proj = nn.Linear(embedding_dim, embedding_dim)
        
        self.out_proj = nn.Linear(embedding_dim, embedding_dim)
        self.dropout = nn.Dropout(dropout)
        
        self.scale = self.head_dim ** -0.5
    
    def forward(self, query, key, value):
        """
        Args:
            query: [batch_size, seq_len_q, embedding_dim]
            key: [batch_size, seq_len_k, embedding_dim]
            value: [batch_size, seq_len_v, embedding_dim]
        
        Returns:
            output: [batch_size, seq_len_q, embedding_dim]
            attention_weights: [batch_size, num_heads, seq_len_q, seq_len_k]
        """
        batch_size = query.size(0)
        
        # Project and reshape for multi-head attention
        Q = self.q_proj(query).view(batch_size, -1, self.num_heads, self.head_dim).transpose(1, 2)
        K = self.k_proj(key).view(batch_size, -1, self.num_heads, self.head_dim).transpose(1, 2)
        V = self.v_proj(value).view(batch_size, -1, self.num_heads, self.head_dim).transpose(1, 2)
        
        # Scaled dot-product attention
        scores = torch.matmul(Q, K.transpose(-2, -1)) * self.scale
        attn_weights = F.softmax(scores, dim=-1)
        attn_weights = self.dropout(attn_weights)
        
        # Apply attention to values
        attn_output = torch.matmul(attn_weights, V)
        
        # Reshape and project output
        attn_output = attn_output.transpose(1, 2).contiguous().view(
            batch_size, -1, self.embedding_dim
        )
        output = self.out_proj(attn_output)
        
        return output, attn_weights


class FusionModule(nn.Module):
    """
    Multimodal fusion module using cross-attention.
    Implements the fusion strategy from the proposed architecture.
    """
    
    def __init__(
        self, 
        embedding_dim: int, 
        fusion_dim: int,
        num_heads: int = 4,
        num_layers: int = 2,
        dropout: float = 0.1
    ):
        """
        Args:
            embedding_dim: Dimension of input embeddings
            fusion_dim: Dimension of fused representation
            num_heads: Number of attention heads
            num_layers: Number of transformer layers
            dropout: Dropout probability
        """
        super().__init__()
        
        self.embedding_dim = embedding_dim
        self.fusion_dim = fusion_dim
        self.num_layers = num_layers
        
        # Stack of cross-attention layers
        self.attention_layers = nn.ModuleList([
            CrossModalAttention(embedding_dim, num_heads, dropout)
            for _ in range(num_layers)
        ])
        
        # Feed-forward networks for each layer
        self.ffn_layers = nn.ModuleList([
            nn.Sequential(
                nn.Linear(embedding_dim, embedding_dim * 4),
                nn.ReLU(),
                nn.Dropout(dropout),
                nn.Linear(embedding_dim * 4, embedding_dim)
            )
            for _ in range(num_layers)
        ])
        
        # Layer normalization
        self.norm_layers = nn.ModuleList([
            nn.LayerNorm(embedding_dim) for _ in range(num_layers * 2)
        ])
        
        # Gated weighting mechanism for modality importance
        self.modality_gate = nn.Sequential(
            nn.Linear(embedding_dim * 3, 64),
            nn.ReLU(),
            nn.Linear(64, 3),
            nn.Softmax(dim=-1)
        )
        
        # Final projection to fusion dimension
        self.fusion_proj = nn.Sequential(
            nn.Linear(embedding_dim * 3, fusion_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.LayerNorm(fusion_dim)
        )
    
    def forward(self, embeddings: Dict[str, torch.Tensor]) -> Tuple[torch.Tensor, Dict]:
        """
        Fuse embeddings from multiple modalities using cross-attention.
        
        Args:
            embeddings: Dictionary with keys 'face', 'pallor', 'eye'
                       Each value is [batch_size, embedding_dim]
        
        Returns:
            fused_features: [batch_size, fusion_dim]
            attention_info: Dictionary containing attention weights and modality importance
        """
        # Stack embeddings: [batch_size, 3, embedding_dim]
        face_emb = embeddings['face'].unsqueeze(1)
        pallor_emb = embeddings['pallor'].unsqueeze(1)
        eye_emb = embeddings['eye'].unsqueeze(1)
        
        stacked = torch.cat([face_emb, pallor_emb, eye_emb], dim=1)
        
        # Store attention weights for explainability
        all_attention_weights = []
        
        # Apply cross-attention layers
        x = stacked
        for i in range(self.num_layers):
            # Self-attention across modalities
            attn_out, attn_weights = self.attention_layers[i](x, x, x)
            all_attention_weights.append(attn_weights)
            
            # Residual connection + norm
            x = self.norm_layers[i * 2](x + attn_out)
            
            # Feed-forward
            ffn_out = self.ffn_layers[i](x)
            x = self.norm_layers[i * 2 + 1](x + ffn_out)
        
        # Extract updated embeddings
        face_updated = x[:, 0, :]
        pallor_updated = x[:, 1, :]
        eye_updated = x[:, 2, :]
        
        # Compute modality importance gates
        concat_emb = torch.cat([face_updated, pallor_updated, eye_updated], dim=-1)
        modality_weights = self.modality_gate(concat_emb)  # [batch_size, 3]
        
        # Apply gated weighting
        weighted_face = face_updated * modality_weights[:, 0:1]
        weighted_pallor = pallor_updated * modality_weights[:, 1:2]
        weighted_eye = eye_updated * modality_weights[:, 2:3]
        
        # Concatenate and project to fusion dimension
        weighted_concat = torch.cat([weighted_face, weighted_pallor, weighted_eye], dim=-1)
        fused_features = self.fusion_proj(weighted_concat)
        
        # Prepare attention info for explainability
        attention_info = {
            'modality_weights': modality_weights,  # [batch_size, 3]
            'attention_maps': all_attention_weights,  # List of attention weight tensors
            'updated_embeddings': {
                'face': face_updated,
                'pallor': pallor_updated,
                'eye': eye_updated
            }
        }
        
        return fused_features, attention_info