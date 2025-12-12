#!/bin/bash
# Complete training pipeline script
# Usage: ./run_training.sh [mode] [options]

set -e  # Exit on error
# Activate conda environment if available
if [ -z "$CONDA_DEFAULT_ENV" ]; then
    # Try to activate conda environment
    if command -v conda &> /dev/null; then
        eval "$(conda shell.bash hook)"
        conda activate jilo 2>/dev/null || true
    fi
fi

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Print colored message
print_msg() {
    echo -e "${GREEN}[$(date +%T)]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Default values
MODE="synthetic"
NUM_SAMPLES=1000
EPOCHS=30
BATCH_SIZE=32
DEVICE="cuda"
DATA_DIR="prepared_data"
OUTPUT_DIR="checkpoints"

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --mode)
            MODE="$2"
            shift 2
            ;;
        --samples)
            NUM_SAMPLES="$2"
            shift 2
            ;;
        --epochs)
            EPOCHS="$2"
            shift 2
            ;;
        --batch-size)
            BATCH_SIZE="$2"
            shift 2
            ;;
        --device)
            DEVICE="$2"
            shift 2
            ;;
        --help)
            echo "Usage: ./run_training.sh [options]"
            echo ""
            echo "Options:"
            echo "  --mode MODE           Training mode: synthetic, anemia_kaggle (default: synthetic)"
            echo "  --samples NUM         Number of samples for synthetic mode (default: 1000)"
            echo "  --epochs NUM          Number of training epochs (default: 30)"
            echo "  --batch-size NUM      Batch size (default: 32)"
            echo "  --device DEVICE       Device: cuda or cpu (default: cuda)"
            echo "  --help                Show this help message"
            echo ""
            echo "Examples:"
            echo "  ./run_training.sh --mode synthetic --samples 2000 --epochs 50"
            echo "  ./run_training.sh --mode anemia_kaggle --epochs 100"
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

echo "=========================================="
echo "  MULTIMODAL HEALTH SCREENING TRAINING"
echo "=========================================="
echo ""
print_msg "Configuration:"
echo "  Mode:       $MODE"
echo "  Epochs:     $EPOCHS"
echo "  Batch Size: $BATCH_SIZE"
echo "  Device:     $DEVICE"
echo ""

# Check Python dependencies
print_msg "Checking dependencies..."
# Use python from active conda environment
PYTHON_BIN="python"
$PYTHON_BIN -c "import torch; import torchvision; import timm" 2>/dev/null || {
    print_error "Missing dependencies! Install with:"
    echo "  conda install pytorch torchvision time numpy opencv pillow scikit-learn scipy matplotlib"
    exit 1
}
print_msg "✓ Dependencies OK"

# Check CUDA if requested
if [ "$DEVICE" = "cuda" ]; then
    $PYTHON_BIN -c "import torch; assert torch.cuda.is_available()" 2>/dev/null || {
        print_warning "CUDA not available! Falling back to CPU"
        DEVICE="cpu"
    }
    if [ "$DEVICE" = "cuda" ]; then
        GPU_NAME=$($PYTHON_BIN -c "import torch; print(torch.cuda.get_device_name(0))" 2>/dev/null)
        print_msg "✓ Using GPU: $GPU_NAME"
    fi
fi

# Step 1: Prepare data
print_msg "Step 1/3: Preparing dataset..."
echo ""

if [ "$MODE" = "synthetic" ]; then
    print_msg "Generating $NUM_SAMPLES synthetic samples..."
    $PYTHON_BIN scripts/prepare_data.py \
        --mode synthetic \
        --num_samples $NUM_SAMPLES \
        --output_dir $DATA_DIR
    
elif [ "$MODE" = "anemia_kaggle" ]; then
    # Check if anemia.csv exists
    if [ ! -f "raw_datasets/anemia/anemia.csv" ]; then
        print_error "Anemia dataset not found!"
        echo ""
        echo "Please download first:"
        echo "  1. Install Kaggle CLI: pip install kaggle"
        echo "  2. Configure API: Copy kaggle.json to ~/.kaggle/"
        echo "  3. Download: kaggle datasets download -d tumbalpenumbal/anemia-detection-dataset"
        echo "  4. Unzip to: raw_datasets/anemia/"
        echo ""
        exit 1
    fi
    
    print_msg "Preparing Anemia dataset..."
    
    # Check for UTKFace
    if [ -d "raw_datasets/UTKFace" ]; then
        print_msg "Found UTKFace directory - using real face images"
        $PYTHON_BIN scripts/prepare_data.py \
            --mode anemia_kaggle \
            --anemia_csv raw_datasets/anemia/anemia.csv \
            --utkface_dir raw_datasets/UTKFace \
            --output_dir $DATA_DIR
    else
        print_warning "UTKFace not found - generating synthetic face images"
        $PYTHON_BIN scripts/prepare_data.py \
            --mode anemia_kaggle \
            --anemia_csv raw_datasets/anemia/anemia.csv \
            --output_dir $DATA_DIR
    fi
else
    print_error "Unknown mode: $MODE"
    exit 1
fi

echo ""
print_msg "✓ Data preparation complete!"
print_msg "Dataset saved to: $DATA_DIR"
echo ""

# Step 2: Train model
print_msg "Step 2/3: Training model..."
echo ""
print_msg "Training configuration:"
echo "  Data:       $DATA_DIR"
echo "  Epochs:     $EPOCHS"
echo "  Batch Size: $BATCH_SIZE"
echo "  Device:     $DEVICE"
echo "  Output:     $OUTPUT_DIR"
echo ""

# Adjust dataset type based on mode
DATASET_TYPE="multimodal"
if [ "$MODE" = "anemia_kaggle" ]; then
    DATASET_TYPE="anemia"
fi

START_TIME=$(date +%s)

$PYTHON_BIN training/train.py \
    # --data_root $DATA_DIR \
    # --dataset_type $DATASET_TYPE \
    --mode $MODE \
    --output_dir $OUTPUT_DIR \
    --anemia_csv raw_datasets/anemia/anemia.csv \
    --utkface_dir raw_datasets/UTKFace \
    # --epochs $EPOCHS \
    # --batch_size $BATCH_SIZE \
    # --device $DEVICE

END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
HOURS=$((DURATION / 3600))
MINUTES=$(((DURATION % 3600) / 60))

echo ""
print_msg "✓ Training complete!"
print_msg "Training time: ${HOURS}h ${MINUTES}m"
echo ""

# Step 3: Validate model
print_msg "Step 3/3: Validating trained model..."
echo ""

# Test model loading
$PYTHON_BIN -c "
from inference.pipeline import create_pipeline
import numpy as np

print('Testing model loading...')
pipeline = create_pipeline(
    model_path='$OUTPUT_DIR/calibrated_model.pth',
    device='$DEVICE'
)

print('Testing inference...')
face = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
pallor = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
eye = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)

results = pipeline.predict(face, pallor, eye, return_explanations=False)

print('✓ Model validation successful!')
print(f'  Conditions screened: {len(results[\"scores\"])}')
print(f'  Sample risk scores: {list(results[\"scores\"].values())[:3]}')
" || {
    print_error "Model validation failed!"
    exit 1
}

echo ""
echo "=========================================="
echo "  TRAINING PIPELINE COMPLETE!"
echo "=========================================="
echo ""
print_msg "Summary:"
echo "  ✓ Dataset prepared: $DATA_DIR"
echo "  ✓ Model trained: $EPOCHS epochs"
echo "  ✓ Checkpoints saved: $OUTPUT_DIR"
echo ""
print_msg "Model files:"
echo "  • best_model.pth        - Best model checkpoint"
echo "  • calibrated_model.pth  - Calibrated model (recommended)"
echo "  • training_history.json - Training metrics"
echo ""
print_msg "Next steps:"
echo "  1. Test your model:"
echo "     python demo.py --model_path $OUTPUT_DIR/calibrated_model.pth"
echo ""
echo "  2. Deploy API server:"
echo "     MODEL_PATH=$OUTPUT_DIR/calibrated_model.pth python api_server.py"
echo ""
echo "  3. Evaluate on test set:"
echo "     python scripts/evaluate_model.py --model_path $OUTPUT_DIR/calibrated_model.pth"
echo ""
print_msg "Training complete! 🎉"
echo ""