"""
Complete data preparation script.
Downloads, processes, and organizes datasets for training.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import shutil
import cv2
from tqdm import tqdm
from sklearn.model_selection import train_test_split
import argparse
import sys


class DataPreparer:
    """Prepare datasets for training."""
    
    def __init__(self, output_dir: str = 'prepared_data'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create directory structure
        for split in ['train', 'val', 'test']:
            for modality in ['face', 'pallor', 'eye']:
                (self.output_dir / split / modality).mkdir(parents=True, exist_ok=True)
    
    def generate_synthetic_data(self, num_samples: int = 1000):
        """
        Generate synthetic dataset for testing.
        
        Args:
            num_samples: Total number of samples to generate
        """
        print(f"Generating {num_samples} synthetic samples...")
        
        np.random.seed(42)
        
        # Split counts
        n_train = int(num_samples * 0.7)
        n_val = int(num_samples * 0.15)
        n_test = num_samples - n_train - n_val
        
        splits = {
            'train': n_train,
            'val': n_val,
            'test': n_test
        }
        
        all_data = []
        
        for split, count in splits.items():
            print(f"  Generating {count} {split} samples...")
            
            for i in tqdm(range(count), desc=f"  {split}"):
                patient_id = f'synth_{split}_{i:04d}'
                
                # Generate images with some variation
                # Face: skin tone variation
                skin_tone = np.random.randint(80, 200)
                face = np.ones((224, 224, 3), dtype=np.uint8) * skin_tone
                face += np.random.randint(-30, 30, (224, 224, 3))
                face = np.clip(face, 0, 255).astype(np.uint8)
                face = cv2.GaussianBlur(face, (15, 15), 0)
                
                # Pallor: correlate with anemia
                has_anemia = np.random.rand() < 0.3  # 30% anemic
                if has_anemia:
                    # Paler skin
                    pallor_tone = np.random.randint(180, 240)
                    hemoglobin = np.random.uniform(7, 11.5)
                else:
                    # Normal color
                    pallor_tone = np.random.randint(120, 180)
                    hemoglobin = np.random.uniform(12, 16)
                
                pallor = np.ones((224, 224, 3), dtype=np.uint8) * pallor_tone
                pallor += np.random.randint(-20, 20, (224, 224, 3))
                pallor = np.clip(pallor, 0, 255).astype(np.uint8)
                pallor = cv2.GaussianBlur(pallor, (11, 11), 0)
                
                # Eye: correlate with jaundice
                has_jaundice = np.random.rand() < 0.15  # 15% jaundiced
                eye = np.ones((224, 224, 3), dtype=np.uint8) * 240
                if has_jaundice:
                    # Yellowing (increase red and green, decrease blue)
                    eye[:, :, 0] = np.clip(eye[:, :, 0] + 15, 0, 255)  # Red
                    eye[:, :, 1] = np.clip(eye[:, :, 1] + 15, 0, 255)  # Green
                    eye[:, :, 2] = np.clip(eye[:, :, 2] - 30, 0, 255)  # Blue
                    bilirubin = np.random.uniform(1.5, 5.0)
                else:
                    bilirubin = np.random.uniform(0.1, 1.2)
                
                eye = cv2.GaussianBlur(eye, (7, 7), 0)
                
                # Save images
                cv2.imwrite(str(self.output_dir / split / 'face' / f'{patient_id}.jpg'), face)
                cv2.imwrite(str(self.output_dir / split / 'pallor' / f'{patient_id}.jpg'), pallor)
                cv2.imwrite(str(self.output_dir / split / 'eye' / f'{patient_id}.jpg'), eye)
                
                # Create metadata entry
                all_data.append({
                    'patient_id': patient_id,
                    'face_path': f'{split}/face/{patient_id}.jpg',
                    'pallor_path': f'{split}/pallor/{patient_id}.jpg',
                    'eye_path': f'{split}/eye/{patient_id}.jpg',
                    'anemia': int(has_anemia),
                    'jaundice': int(has_jaundice),
                    'copd': int(np.random.rand() < 0.1),
                    'heart_failure': int(np.random.rand() < 0.1),
                    'stroke': int(np.random.rand() < 0.05),
                    'hydration': int(np.random.rand() < 0.15),
                    'hemoglobin': round(hemoglobin, 2),
                    'bilirubin': round(bilirubin, 2),
                    'split': split
                })
        
        # Save metadata
        df = pd.DataFrame(all_data)
        df.to_csv(self.output_dir / 'metadata.csv', index=False)
        
        print(f"\n✅ Generated {len(df)} synthetic samples")
        print(f"   Train: {len(df[df['split']=='train'])}")
        print(f"   Val:   {len(df[df['split']=='val'])}")
        print(f"   Test:  {len(df[df['split']=='test'])}")
        print(f"\n📁 Data saved to: {self.output_dir}")
        print(f"   - metadata.csv")
        print(f"   - train/val/test/{face,pallor,eye}/*.jpg")
        
        return df
    
    def prepare_anemia_kaggle(self, csv_path: str, utkface_dir: str = None):
        """
        Prepare Anemia Detection dataset from Kaggle.
        
        Args:
            csv_path: Path to anemia.csv from Kaggle
            utkface_dir: Path to UTKFace images (optional)
        """
        print("Preparing Anemia Detection dataset...")
        
        # Load data
        df = pd.read_csv(csv_path)
        
        # Rename columns
        df = df.rename(columns={
            'Result': 'anemia',
            'Hemoglobin': 'hemoglobin',
            'Gender': 'gender'
        })
        
        # Create patient IDs
        df['patient_id'] = [f'anemia_{i:04d}' for i in range(len(df))]
        
        # Split data
        train_df, temp_df = train_test_split(df, test_size=0.3, stratify=df['anemia'], random_state=42)
        val_df, test_df = train_test_split(temp_df, test_size=0.5, stratify=temp_df['anemia'], random_state=42)
        
        train_df['split'] = 'train'
        val_df['split'] = 'val'
        test_df['split'] = 'test'
        
        full_df = pd.concat([train_df, val_df, test_df])
        
        # Add image paths
        full_df['face_path'] = full_df.apply(
            lambda row: f"{row['split']}/face/{row['patient_id']}.jpg", axis=1
        )
        full_df['pallor_path'] = full_df.apply(
            lambda row: f"{row['split']}/pallor/{row['patient_id']}.jpg", axis=1
        )
        full_df['eye_path'] = full_df.apply(
            lambda row: f"{row['split']}/eye/{row['patient_id']}.jpg", axis=1
        )
        
        # Set other conditions to 0
        full_df['jaundice'] = 0
        full_df['copd'] = 0
        full_df['heart_failure'] = 0
        full_df['stroke'] = 0
        full_df['hydration'] = 0
        full_df['bilirubin'] = 0
        
        # Generate or copy images
        if utkface_dir:
            self._pair_with_utkface(full_df, utkface_dir)
        else:
            print("⚠️  No UTKFace directory provided. Generating synthetic images...")
            self._generate_images_for_df(full_df)
        
        # Save metadata
        full_df.to_csv(self.output_dir / 'metadata.csv', index=False)
        
        print(f"\n✅ Prepared {len(full_df)} samples from Anemia dataset")
        print(f"   Train: {len(train_df)} (Anemic: {train_df['anemia'].sum()})")
        print(f"   Val:   {len(val_df)} (Anemic: {val_df['anemia'].sum()})")
        print(f"   Test:  {len(test_df)} (Anemic: {test_df['anemia'].sum()})")
        
        return full_df
    
    def _pair_with_utkface(self, df: pd.DataFrame, utkface_dir: str):
        """Pair clinical data with UTKFace images."""
        print("Pairing with UTKFace images...")
        
        utkface_path = Path(utkface_dir)
        utkface_images = list(utkface_path.glob('*.jpg'))
        
        if not utkface_images:
            print("⚠️  No images found in UTKFace directory. Generating synthetic images...")
            self._generate_images_for_df(df)
            return
        
        print(f"Found {len(utkface_images)} UTKFace images")
        
        # Parse UTKFace metadata
        utkface_data = []
        for img_path in utkface_images:
            try:
                parts = img_path.stem.split('_')
                utkface_data.append({
                    'age': int(parts[0]),
                    'gender': int(parts[1]),
                    'path': img_path
                })
            except:
                continue
        
        utkface_df = pd.DataFrame(utkface_data)
        
        # Pair images
        for idx, row in tqdm(df.iterrows(), total=len(df), desc="Pairing images"):
            patient_id = row['patient_id']
            gender = row['gender']
            split = row['split']
            
            # Find matching gender
            matching = utkface_df[utkface_df['gender'] == gender]
            
            if len(matching) == 0:
                matching = utkface_df  # Fallback to any image
            
            selected = matching.sample(1).iloc[0]
            
            # Copy and process images
            self._create_patient_images(
                selected['path'],
                patient_id,
                split,
                row['hemoglobin'],
                row.get('bilirubin', 0)
            )
    
    def _generate_images_for_df(self, df: pd.DataFrame):
        """Generate synthetic images for a dataframe."""
        print("Generating synthetic images...")
        
        for idx, row in tqdm(df.iterrows(), total=len(df), desc="Generating"):
            patient_id = row['patient_id']
            split = row['split']
            hemoglobin = row['hemoglobin']
            
            # Generate based on clinical data
            has_anemia = row['anemia'] == 1
            
            # Face
            face = self._generate_face_image(has_anemia)
            cv2.imwrite(str(self.output_dir / split / 'face' / f'{patient_id}.jpg'), face)
            
            # Pallor
            pallor = self._generate_pallor_image(hemoglobin)
            cv2.imwrite(str(self.output_dir / split / 'pallor' / f'{patient_id}.jpg'), pallor)
            
            # Eye
            eye = self._generate_eye_image()
            cv2.imwrite(str(self.output_dir / split / 'eye' / f'{patient_id}.jpg'), eye)
    
    def _create_patient_images(self, source_path: Path, patient_id: str, 
                               split: str, hemoglobin: float, bilirubin: float):
        """Create all modality images for a patient from source image."""
        # Load source
        img = cv2.imread(str(source_path))
        if img is None:
            img = np.ones((224, 224, 3), dtype=np.uint8) * 128
        
        img = cv2.resize(img, (224, 224))
        
        # Face - use as is
        face_dst = self.output_dir / split / 'face' / f'{patient_id}.jpg'
        cv2.imwrite(str(face_dst), img)
        
        # Pallor - adjust based on hemoglobin
        pallor = img.copy()
        if hemoglobin < 12:  # Anemic
            # Make paler
            pallor = cv2.convertScaleAbs(pallor, alpha=1.15, beta=20)
        
        pallor_dst = self.output_dir / split / 'pallor' / f'{patient_id}.jpg'
        cv2.imwrite(str(pallor_dst), pallor)
        
        # Eye - create from upper face region
        h, w = img.shape[:2]
        eye_region = img[h//4:h//2, w//4:3*w//4]
        eye = cv2.resize(eye_region, (224, 224))
        
        if bilirubin > 1.5:  # Jaundiced
            # Add yellow tint
            yellow_tint = np.zeros_like(eye)
            yellow_tint[:, :, 0] = 30  # B
            yellow_tint[:, :, 1] = 30  # G
            yellow_tint[:, :, 2] = 0   # R
            eye = cv2.addWeighted(eye, 0.8, yellow_tint, 0.2, 0)
        
        eye_dst = self.output_dir / split / 'eye' / f'{patient_id}.jpg'
        cv2.imwrite(str(eye_dst), eye)
    
    def _generate_face_image(self, has_anemia: bool) -> np.ndarray:
        """Generate synthetic face image."""
        tone = np.random.randint(150, 220) if has_anemia else np.random.randint(100, 180)
        img = np.ones((224, 224, 3), dtype=np.uint8) * tone
        img += np.random.randint(-30, 30, (224, 224, 3))
        img = np.clip(img, 0, 255).astype(np.uint8)
        return cv2.GaussianBlur(img, (15, 15), 0)
    
    def _generate_pallor_image(self, hemoglobin: float) -> np.ndarray:
        """Generate synthetic pallor image based on hemoglobin."""
        # Map hemoglobin to color (lower = paler)
        tone = int(120 + (hemoglobin - 8) * 15)
        tone = np.clip(tone, 100, 240)
        
        img = np.ones((224, 224, 3), dtype=np.uint8) * tone
        img += np.random.randint(-20, 20, (224, 224, 3))
        img = np.clip(img, 0, 255).astype(np.uint8)
        return cv2.GaussianBlur(img, (11, 11), 0)
    
    def _generate_eye_image(self) -> np.ndarray:
        """Generate synthetic eye image."""
        img = np.ones((224, 224, 3), dtype=np.uint8) * 240
        img += np.random.randint(-15, 15, (224, 224, 3))
        img = np.clip(img, 0, 255).astype(np.uint8)
        return cv2.GaussianBlur(img, (7, 7), 0)


def main():
    parser = argparse.ArgumentParser(description='Prepare data for training')
    parser.add_argument('--mode', type=str, required=True,
                       choices=['synthetic', 'anemia_kaggle'],
                       help='Data preparation mode')
    parser.add_argument('--output_dir', type=str, default='prepared_data',
                       help='Output directory')
    parser.add_argument('--num_samples', type=int, default=1000,
                       help='Number of synthetic samples (for synthetic mode)')
    parser.add_argument('--anemia_csv', type=str,
                       help='Path to anemia.csv from Kaggle')
    parser.add_argument('--utkface_dir', type=str,
                       help='Path to UTKFace images directory')
    
    args = parser.parse_args()
    
    preparer = DataPreparer(args.output_dir)
    
    if args.mode == 'synthetic':
        preparer.generate_synthetic_data(args.num_samples)
    
    elif args.mode == 'anemia_kaggle':
        if not args.anemia_csv:
            print("Error: --anemia_csv required for anemia_kaggle mode")
            sys.exit(1)
        
        preparer.prepare_anemia_kaggle(args.anemia_csv, args.utkface_dir)
    
    print("\n✅ Data preparation complete!")
    print(f"\n🚀 Ready to train!")
    print(f"\nRun: python training/train.py --data_root {args.output_dir}")


if __name__ == "__main__":
    main()