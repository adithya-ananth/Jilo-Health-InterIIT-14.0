"""
Calibration utilities for improving probability estimates.
Implements temperature scaling (Platt scaling variant).
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
from typing import Tuple, Optional
from sklearn.metrics import log_loss, roc_auc_score


class TemperatureScaler:
    """
    Temperature scaling for calibrating neural network outputs.
    
    Reference: "On Calibration of Modern Neural Networks" (Guo et al., 2017)
    """
    
    def __init__(self, model):
        """
        Args:
            model: PyTorch model to calibrate
        """
        self.model = model
        self.temperature = 1.0
    
    def fit(
        self,
        val_loader: DataLoader,
        max_iter: int = 50,
        lr: float = 0.01
    ) -> float:
        """
        Learn optimal temperature using validation set.
        
        Args:
            val_loader: DataLoader with validation data
            max_iter: Maximum optimization iterations
            lr: Learning rate for temperature optimization
        
        Returns:
            optimal_temperature: Learned temperature value
        """
        self.model.eval()
        
        # Collect logits and labels from validation set
        all_logits = []
        all_labels = []
        
        with torch.no_grad():
            for batch in val_loader:
                face, pallor, eye, labels = batch
                
                output = self.model(face, pallor, eye, return_attention=False)
                logits = output['logits']
                
                all_logits.append(logits)
                all_labels.append(labels)
        
        logits = torch.cat(all_logits, dim=0)  # [N, num_conditions]
        labels = torch.cat(all_labels, dim=0)  # [N, num_conditions]
        
        # Create temperature parameter
        temperature = nn.Parameter(torch.ones(1) * 1.5)
        optimizer = optim.LBFGS([temperature], lr=lr, max_iter=max_iter)
        
        # Define closure for LBFGS
        def eval_loss():
            optimizer.zero_grad()
            
            # Apply temperature scaling
            scaled_logits = logits / temperature
            
            # Binary cross-entropy loss
            loss = nn.BCEWithLogitsLoss()(scaled_logits, labels)
            loss.backward()
            
            return loss
        
        # Optimize temperature
        optimizer.step(eval_loss)
        
        # Store optimal temperature
        self.temperature = temperature.item()
        
        # Update model's temperature
        self.model.set_temperature(self.temperature)
        
        print(f"Optimal temperature: {self.temperature:.4f}")
        
        return self.temperature
    
    def evaluate_calibration(
        self,
        logits: torch.Tensor,
        labels: torch.Tensor,
        num_bins: int = 10
    ) -> Tuple[float, float]:
        """
        Evaluate calibration using Expected Calibration Error (ECE).
        
        Args:
            logits: Model logits [N, num_conditions]
            labels: Ground truth labels [N, num_conditions]
            num_bins: Number of bins for ECE calculation
        
        Returns:
            ece: Expected Calibration Error
            accuracy: Overall accuracy
        """
        # Apply temperature scaling
        scaled_logits = logits / self.temperature
        probabilities = torch.sigmoid(scaled_logits)
        
        # Convert to numpy
        probs = probabilities.detach().cpu().numpy()
        true_labels = labels.detach().cpu().numpy()
        
        # Compute ECE for each condition
        eces = []
        for i in range(probs.shape[1]):
            ece = self._compute_ece(probs[:, i], true_labels[:, i], num_bins)
            eces.append(ece)
        
        # Average ECE across conditions
        mean_ece = np.mean(eces)
        
        # Compute accuracy
        predictions = (probs > 0.5).astype(int)
        accuracy = np.mean(predictions == true_labels)
        
        return mean_ece, accuracy
    
    def _compute_ece(
        self,
        probabilities: np.ndarray,
        labels: np.ndarray,
        num_bins: int = 10
    ) -> float:
        """
        Compute Expected Calibration Error for binary classification.
        
        Args:
            probabilities: Predicted probabilities [N]
            labels: True labels [N]
            num_bins: Number of bins
        
        Returns:
            ece: Expected Calibration Error
        """
        bin_boundaries = np.linspace(0, 1, num_bins + 1)
        bin_lowers = bin_boundaries[:-1]
        bin_uppers = bin_boundaries[1:]
        
        ece = 0.0
        
        for bin_lower, bin_upper in zip(bin_lowers, bin_uppers):
            # Find samples in this bin
            in_bin = (probabilities > bin_lower) & (probabilities <= bin_upper)
            prop_in_bin = np.mean(in_bin)
            
            if prop_in_bin > 0:
                accuracy_in_bin = np.mean(labels[in_bin])
                avg_confidence_in_bin = np.mean(probabilities[in_bin])
                
                ece += np.abs(avg_confidence_in_bin - accuracy_in_bin) * prop_in_bin
        
        return ece


class ConfidenceEstimator:
    """
    Estimate prediction confidence using multiple methods.
    """
    
    @staticmethod
    def entropy_based_confidence(probabilities: torch.Tensor) -> torch.Tensor:
        """
        Compute confidence based on predictive entropy.
        
        Args:
            probabilities: Predicted probabilities [batch_size, num_conditions]
        
        Returns:
            confidence: Confidence scores [batch_size, num_conditions]
        """
        eps = 1e-7
        p = torch.clamp(probabilities, eps, 1 - eps)
        
        # Binary entropy
        entropy = -(p * torch.log(p) + (1 - p) * torch.log(1 - p))
        
        # Normalize to [0, 1]
        max_entropy = torch.log(torch.tensor(2.0))
        normalized_entropy = entropy / max_entropy
        
        # Confidence = 1 - entropy
        confidence = 1 - normalized_entropy
        
        return confidence
    
    @staticmethod
    def distance_based_confidence(
        probabilities: torch.Tensor,
        threshold: float = 0.5
    ) -> torch.Tensor:
        """
        Compute confidence based on distance from decision boundary.
        
        Args:
            probabilities: Predicted probabilities [batch_size, num_conditions]
            threshold: Decision threshold (default: 0.5)
        
        Returns:
            confidence: Confidence scores [batch_size, num_conditions]
        """
        # Distance from threshold
        distance = torch.abs(probabilities - threshold)
        
        # Normalize to [0, 1] (max distance is 0.5)
        confidence = distance / 0.5
        
        return confidence
    
    @staticmethod
    def combined_confidence(
        probabilities: torch.Tensor,
        alpha: float = 0.5
    ) -> torch.Tensor:
        """
        Combine entropy-based and distance-based confidence.
        
        Args:
            probabilities: Predicted probabilities
            alpha: Weight for entropy-based confidence (1-alpha for distance-based)
        
        Returns:
            confidence: Combined confidence scores
        """
        entropy_conf = ConfidenceEstimator.entropy_based_confidence(probabilities)
        distance_conf = ConfidenceEstimator.distance_based_confidence(probabilities)
        
        combined = alpha * entropy_conf + (1 - alpha) * distance_conf
        
        return combined


def calibrate_model(
    model,
    val_loader: DataLoader,
    method: str = 'temperature_scaling'
) -> Tuple[float, float]:
    """
    Calibrate model on validation set.
    
    Args:
        model: PyTorch model to calibrate
        val_loader: Validation data loader
        method: Calibration method ('temperature_scaling')
    
    Returns:
        temperature: Optimal temperature (if applicable)
        ece: Expected Calibration Error after calibration
    """
    if method == 'temperature_scaling':
        scaler = TemperatureScaler(model)
        temperature = scaler.fit(val_loader)
        
        # Evaluate calibration
        all_logits = []
        all_labels = []
        
        with torch.no_grad():
            for batch in val_loader:
                face, pallor, eye, labels = batch
                output = model(face, pallor, eye, return_attention=False)
                all_logits.append(output['logits'])
                all_labels.append(labels)
        
        logits = torch.cat(all_logits, dim=0)
        labels = torch.cat(all_labels, dim=0)
        
        ece, accuracy = scaler.evaluate_calibration(logits, labels)
        
        print(f"Post-calibration ECE: {ece:.4f}")
        print(f"Accuracy: {accuracy:.4f}")
        
        return temperature, ece
    else:
        raise ValueError(f"Unknown calibration method: {method}")


if __name__ == "__main__":
    print("Calibration utilities loaded successfully!")
    print("\nAvailable methods:")
    print("  - TemperatureScaler: Calibrate probabilities via temperature scaling")
    print("  - ConfidenceEstimator: Compute prediction confidence")
    print("\nUsage example:")
    print("  scaler = TemperatureScaler(model)")
    print("  optimal_temp = scaler.fit(val_loader)")