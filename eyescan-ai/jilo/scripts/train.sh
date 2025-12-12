#!/bin/bash
# Wrapper to run training with conda environment activated
# This ensures all dependencies from the jilo conda environment are available

# Use conda run to execute the training script with the jilo environment
conda run -n jilo bash "$(dirname "$0")/run_training.sh" "$@"
