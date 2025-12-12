# Jilo Pipeline Integration Guide

## Overview

The Jilo inference pipeline with Grad-CAM explainability has been integrated into the backend API and frontend. This provides advanced AI-powered analysis with visual heatmaps showing which image regions the model focuses on.

## Architecture

```
Frontend (React)
    ↓
Backend API (/infer/base64?use_advanced=true)
    ↓
Jilo Pipeline Service (jilo_service.py)
    ↓
Jilo Inference Pipeline (jilo/inference/pipeline.py)
    ↓
Multimodal Model + Grad-CAM
    ↓
Results with Heatmaps
```

## Backend Integration

### Service Layer

**File:** `backend/jilo_service.py`

- Wraps the Jilo pipeline for use in FastAPI
- Handles image decoding (base64 → numpy arrays)
- Manages pipeline initialization
- Converts heatmaps to base64 for frontend
- Provides singleton pattern for efficient resource usage

### API Endpoint

**Endpoint:** `POST /infer/base64`

**Parameters:**
- `face_image` (string): Base64-encoded face image
- `eye_image` (string): Base64-encoded eye image
- `pallor_image` (string, optional): Base64-encoded palm/pallor image
- `use_advanced` (bool): Set to `true` to use Jilo pipeline

**Response:** ScreeningResult format with additional fields:
- `heatmaps`: Dictionary of condition → modality → base64 image
- `attention_weights`: Modality importance scores
- `regression_predictions`: Estimated lab values (hemoglobin, bilirubin)

### Output Format Conversion

The `convert_jilo_to_screening_result()` function maps Jilo pipeline output to the standard ScreeningResult format:

- **Conditions:** Maps Jilo conditions (anemia, jaundice, stroke, etc.) to clinical predictions
- **Indices:** Extracts CPI, SYI from color analysis
- **Triage:** Determines urgency based on detected conditions
- **Heatmaps:** Converts file paths to base64 strings

## Frontend Integration

### Analysis Function

**File:** `src/lib/clinicalAnalysis.ts`

The `analyzeImages()` function now supports:
- `useAdvanced` parameter to enable Jilo pipeline
- Automatic fallback to basic analysis if advanced unavailable
- Proper handling of heatmaps and additional metadata

### Results Display

**File:** `src/components/screens/ResultsScreen.tsx`

New sections added:
1. **Grad-CAM Heatmaps:** Visual explanations for each condition/modality
2. **Modality Attention Weights:** Bar charts showing relative importance
3. **Estimated Lab Values:** Model predictions for hemoglobin/bilirubin

### Type Definitions

**File:** `src/types/screening.ts`

Extended `VisualOutput` interface:
```typescript
interface VisualOutput {
  annotated_face_image?: string;
  saliency_map?: string;
  heatmaps?: {
    [condition: string]: {
      [modality: string]: string; // base64 image data
    };
  };
  attention_weights?: {
    face?: number;
    pallor?: number;
    eye?: number;
  };
  regression_predictions?: {
    hemoglobin?: number;
    bilirubin?: number;
  };
}
```

## Usage

### Enable Advanced Inference

Set environment variable:
```bash
VITE_USE_ADVANCED_INFERENCE=true
```

Or modify `src/components/ScreeningWizard.tsx`:
```typescript
const useAdvanced = true; // Enable Jilo pipeline
```

### Backend Configuration

1. **Install Dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Install Jilo Dependencies:**
   ```bash
   cd jilo
   pip install torch torchvision numpy opencv-python pillow
   ```

3. **Set Backend URL (Frontend):**
   ```bash
   # .env file
   VITE_BACKEND_URL=http://localhost:8002
   ```

### Running the System

1. **Start Backend:**
   ```bash
   cd backend
   uvicorn app:app --reload --host 0.0.0.0 --port 8002
   ```

2. **Start Frontend:**
   ```bash
   npm run dev
   ```
   Frontend will be at `http://localhost:8081`

3. **Use Application:**
   - Navigate to `http://localhost:8081`
   - Capture face and eye images
   - System automatically uses advanced inference if available
   - View heatmaps and explanations in results

## Pipeline Inputs

The Jilo pipeline expects:
1. **Face Image:** Full face photo (RGB, any size, auto-resized)
2. **Pallor Image:** Palm/conjunctiva image (RGB, optional - uses face if not provided)
3. **Eye Image:** Close-up eye image (RGB, any size)

## Pipeline Outputs

### Conditions Detected
- Anemia
- Jaundice
- Stroke/Neurologic
- COPD (respiratory)
- Heart Failure
- Dehydration

### Heatmaps Generated
- One heatmap per condition per modality (face, eye, pallor)
- Shows which regions the model focused on
- Overlaid on original images

### Additional Metrics
- Attention weights (modality importance)
- Regression predictions (hemoglobin, bilirubin estimates)
- Quality checks per modality
- Confidence scores per condition

## Fallback Behavior

If Jilo pipeline is unavailable:
- Automatically falls back to basic rule-based analysis
- No errors shown to user
- Basic clinical indices still computed (CPI, SYI, asymmetry)
- Heatmaps not available

## Troubleshooting

### "Jilo pipeline not available"
**Cause:** Dependencies not installed or import path incorrect
**Solution:**
1. Check `jilo/inference/pipeline.py` exists
2. Install PyTorch and dependencies
3. Verify Python path includes jilo directory

### "Advanced inference error"
**Cause:** Pipeline initialization failed
**Solution:**
1. Check backend logs for detailed error
2. Verify model files exist (if using pretrained weights)
3. Check device availability (CPU/GPU)

### Heatmaps not showing
**Cause:** Heatmaps not generated or conversion failed
**Solution:**
1. Check if high-risk conditions detected (heatmaps only for high-risk)
2. Verify file permissions for temp directory
3. Check base64 conversion in logs

## Performance Considerations

- **Initialization:** Pipeline loads on first request (~2-5 seconds)
- **Inference:** ~3-10 seconds per request (CPU)
- **Heatmap Generation:** ~1-2 seconds per condition
- **Memory:** ~500MB-1GB RAM required

## Future Enhancements

1. **Caching:** Cache pipeline instance across requests
2. **Async Processing:** Generate heatmaps asynchronously
3. **Model Optimization:** Quantization for faster inference
4. **GPU Support:** Automatic GPU detection and usage
5. **Batch Processing:** Process multiple requests together

## References

- Jilo Pipeline: `jilo/inference/pipeline.py`
- Service Wrapper: `backend/jilo_service.py`
- API Endpoint: `backend/app.py` (infer_base64)
- Frontend Integration: `src/lib/clinicalAnalysis.ts`

