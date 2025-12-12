"""
Evaluate trained model on test set.
Generates comprehensive performance report.
"""

import torch
import numpy as np
import pandas as pd
from pathlib import Path
import json
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    roc_auc_score, 
    roc_curve, 
    precision_recall_curve,
    confusion_matrix,
    classification_report,
    f1_score,
    accuracy_score
)
from tqdm import tqdm
import argparse
import sys
sys.path.append('..')

from inference.pipeline import create_pipeline
from training.dataset_loader import create_dataloaders
from config.model_config import ModelConfig


class ModelEvaluator:
    """Comprehensive model evaluation."""
    
    def __init__(self, model_path: str, data_root: str, device: str = 'cuda'):
        """
        Args:
            model_path: Path to trained model checkpoint
            data_root: Root directory of test data
            device: Device to use
        """
        self.model_path = model_path
        self.data_root = data_root
        self.device = device
        
        # Load pipeline
        print("Loading model...")
        self.pipeline = create_pipeline(model_path=model_path, device=device)
        self.config = self.pipeline.config
        
        # Load test data
        print("Loading test data...")
        _, _, self.test_loader = create_dataloaders(
            data_root,
            batch_size=32,
            num_workers=4,
            dataset_type='multimodal'
        )
        
        print(f"Test samples: {len(self.test_loader.dataset)}")
    
    def evaluate(self, output_dir: str = 'evaluation_results'):
        """Run complete evaluation."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        print("\n" + "="*70)
        print("  MODEL EVALUATION")
        print("="*70)
        
        # Collect predictions
        print("\n1. Collecting predictions...")
        all_predictions, all_labels, all_patient_ids = self._collect_predictions()
        
        # Compute metrics
        print("\n2. Computing metrics...")
        metrics = self._compute_metrics(all_predictions, all_labels)
        
        # Save metrics
        self._save_metrics(metrics, output_dir)
        
        # Generate visualizations
        print("\n3. Generating visualizations...")
        self._create_visualizations(
            all_predictions, 
            all_labels, 
            metrics,
            output_dir
        )
        
        # Print summary
        self._print_summary(metrics)
        
        print(f"\n Evaluation complete! Results saved to {output_dir}")
        
        return metrics
    
    def _collect_predictions(self):
        """Collect model predictions on test set."""
        all_predictions = []
        all_labels = []
        all_patient_ids = []
        
        self.pipeline.model.eval()
        
        with torch.no_grad():
            for batch in tqdm(self.test_loader, desc="Predicting"):
                face = batch['face'].to(self.device)
                pallor = batch['pallor'].to(self.device)
                eye = batch['eye'].to(self.device)
                labels = batch['labels'].cpu().numpy()
                
                # Get predictions
                outputs = self.pipeline.model(face, pallor, eye, return_attention=False)
                probs = outputs['probabilities'].cpu().numpy()
                
                all_predictions.append(probs)
                all_labels.append(labels)
                all_patient_ids.extend(batch['patient_id'])
        
        all_predictions = np.vstack(all_predictions)
        all_labels = np.vstack(all_labels)
        
        return all_predictions, all_labels, all_patient_ids
    
    def _compute_metrics(self, predictions, labels):
        """Compute all evaluation metrics."""
        metrics = {
            'overall': {},
            'per_condition': {}
        }
        
        # Overall metrics
        predictions_binary = (predictions > 0.5).astype(int)
        
        metrics['overall']['accuracy'] = accuracy_score(
            labels.flatten(), 
            predictions_binary.flatten()
        )
        
        # Per-condition metrics
        for i, condition in enumerate(self.config.conditions):
            y_true = labels[:, i]
            y_pred = predictions[:, i]
            y_pred_binary = predictions_binary[:, i]
            
            # Skip if no positive examples
            if y_true.sum() == 0:
                continue
            
            # AUC
            if len(np.unique(y_true)) > 1:
                auc = roc_auc_score(y_true, y_pred)
            else:
                auc = 0.0
            
            # F1 Score
            f1 = f1_score(y_true, y_pred_binary, zero_division=0)
            
            # Accuracy
            acc = accuracy_score(y_true, y_pred_binary)
            
            # Sensitivity (Recall)
            tn, fp, fn, tp = confusion_matrix(y_true, y_pred_binary).ravel()
            sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0
            specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
            
            # Precision
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            
            metrics['per_condition'][condition] = {
                'auc': auc,
                'f1': f1,
                'accuracy': acc,
                'sensitivity': sensitivity,
                'specificity': specificity,
                'precision': precision,
                'num_positive': int(y_true.sum()),
                'num_negative': int((1 - y_true).sum())
            }
        
        # Average metrics across conditions
        avg_auc = np.mean([m['auc'] for m in metrics['per_condition'].values()])
        avg_f1 = np.mean([m['f1'] for m in metrics['per_condition'].values()])
        
        metrics['overall']['average_auc'] = avg_auc
        metrics['overall']['average_f1'] = avg_f1
        
        return metrics
    
    def _save_metrics(self, metrics, output_dir):
        """Save metrics to JSON."""
        output_file = output_dir / 'metrics.json'
        with open(output_file, 'w') as f:
            json.dump(metrics, f, indent=2)
        
        # Also save as CSV for easy viewing
        df_data = []
        for condition, cond_metrics in metrics['per_condition'].items():
            df_data.append({
                'condition': condition,
                **cond_metrics
            })
        
        df = pd.DataFrame(df_data)
        df.to_csv(output_dir / 'metrics.csv', index=False)
    
    def _create_visualizations(self, predictions, labels, metrics, output_dir):
        """Create evaluation visualizations."""
        
        # 1. Performance comparison bar chart
        fig, ax = plt.subplots(figsize=(12, 6))
        
        conditions = list(metrics['per_condition'].keys())
        aucs = [metrics['per_condition'][c]['auc'] for c in conditions]
        f1s = [metrics['per_condition'][c]['f1'] for c in conditions]
        
        x = np.arange(len(conditions))
        width = 0.35
        
        ax.bar(x - width/2, aucs, width, label='AUC', alpha=0.8, color='#3498db')
        ax.bar(x + width/2, f1s, width, label='F1 Score', alpha=0.8, color='#e74c3c')
        
        ax.set_xlabel('Condition', fontsize=12, fontweight='bold')
        ax.set_ylabel('Score', fontsize=12, fontweight='bold')
        ax.set_title('Model Performance by Condition', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels([c.upper() for c in conditions], rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        ax.set_ylim([0, 1])
        
        plt.tight_layout()
        plt.savefig(output_dir / 'performance_comparison.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        # 2. ROC curves
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        axes = axes.flatten()
        
        for i, condition in enumerate(self.config.conditions):
            if i >= len(axes):
                break
            
            y_true = labels[:, i]
            y_pred = predictions[:, i]
            
            if len(np.unique(y_true)) > 1:
                fpr, tpr, _ = roc_curve(y_true, y_pred)
                auc = metrics['per_condition'][condition]['auc']
                
                axes[i].plot(fpr, tpr, linewidth=2, label=f'AUC = {auc:.3f}')
                axes[i].plot([0, 1], [0, 1], 'k--', linewidth=1, alpha=0.5)
                axes[i].set_xlabel('False Positive Rate')
                axes[i].set_ylabel('True Positive Rate')
                axes[i].set_title(condition.upper())
                axes[i].legend()
                axes[i].grid(alpha=0.3)
        
        plt.suptitle('ROC Curves by Condition', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_dir / 'roc_curves.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        # 3. Confusion matrices
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        axes = axes.flatten()
        
        predictions_binary = (predictions > 0.5).astype(int)
        
        for i, condition in enumerate(self.config.conditions):
            if i >= len(axes):
                break
            
            y_true = labels[:, i]
            y_pred = predictions_binary[:, i]
            
            cm = confusion_matrix(y_true, y_pred)
            
            sns.heatmap(
                cm, 
                annot=True, 
                fmt='d', 
                cmap='Blues',
                ax=axes[i],
                xticklabels=['Negative', 'Positive'],
                yticklabels=['Negative', 'Positive']
            )
            axes[i].set_xlabel('Predicted')
            axes[i].set_ylabel('True')
            axes[i].set_title(condition.upper())
        
        plt.suptitle('Confusion Matrices', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_dir / 'confusion_matrices.png', dpi=150, bbox_inches='tight')
        plt.close()
    
    def _print_summary(self, metrics):
        """Print evaluation summary."""
        print("\n" + "="*70)
        print("  EVALUATION SUMMARY")
        print("="*70)
        
        print(f"\nOverall Performance:")
        print(f"  Average AUC: {metrics['overall']['average_auc']:.4f}")
        print(f"  Average F1:  {metrics['overall']['average_f1']:.4f}")
        print(f"  Accuracy:    {metrics['overall']['accuracy']:.4f}")
        
        print(f"\nPer-Condition Performance:")
        print(f"{'Condition':<15} {'AUC':<8} {'F1':<8} {'Sens':<8} {'Spec':<8} {'N+':<6} {'N-':<6}")
        print("-" * 70)
        
        for condition, cond_metrics in metrics['per_condition'].items():
            print(
                f"{condition.upper():<15} "
                f"{cond_metrics['auc']:<8.3f} "
                f"{cond_metrics['f1']:<8.3f} "
                f"{cond_metrics['sensitivity']:<8.3f} "
                f"{cond_metrics['specificity']:<8.3f} "
                f"{cond_metrics['num_positive']:<6} "
                f"{cond_metrics['num_negative']:<6}"
            )
        
        print("\n" + "="*70)


def main():
    parser = argparse.ArgumentParser(description='Evaluate trained model')
    parser.add_argument('--model_path', type=str, required=True,
                       help='Path to trained model checkpoint')
    parser.add_argument('--data_root', type=str, required=True,
                       help='Root directory of test data')
    parser.add_argument('--output_dir', type=str, default='evaluation_results',
                       help='Directory to save evaluation results')
    parser.add_argument('--device', type=str, default='cuda',
                       choices=['cuda', 'cpu'],
                       help='Device to use')
    
    args = parser.parse_args()
    
    # Run evaluation
    evaluator = ModelEvaluator(
        model_path=args.model_path,
        data_root=args.data_root,
        device=args.device
    )
    
    metrics = evaluator.evaluate(output_dir=args.output_dir)
    
    print("\n Evaluation complete!")


if __name__ == "__main__":
    main()