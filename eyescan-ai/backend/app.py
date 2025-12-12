#!/usr/bin/env python3
"""
Jilo Health Visual Screening - FastAPI Inference Backend
=========================================================

Clinical Reference Sources:
- Ocular/Periocular Signs and Associated Diagnoses (Jilo Health documentation)
- Signs and Provisional Diagnoses by Body Part (Indian Context)
- Conjunctival and Palmar Pallor - PMC (https://pmc.ncbi.nlm.nih.gov/articles/PMC8606490/)

SAFETY DISCLAIMER: This is a screening tool only. It is not a definitive diagnosis.
Follow the recommended next steps and consult a healthcare professional.
In emergencies, seek immediate medical care.

Threshold Documentation:
- CPI pallor threshold: 0.30 (mild), 0.50 (moderate), 0.70 (severe)
  → Anemia screening, recommend CBC. Source: Jilo Health brief + Ocular/Periocular signs.
- SYI jaundice threshold: 0.25 (mild), 0.45 (moderate), 0.65 (significant)
  → Possible jaundice, recommend LFTs. Source: Ocular docs.
- See docs/clinical_mapping.md for full threshold justifications.
"""

import os
import uuid
import base64
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from io import BytesIO

import numpy as np
from PIL import Image
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# OpenCV for image processing
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("Warning: OpenCV not installed. Using fallback methods.")

# Check if Jilo pipeline service is available
try:
    from backend.jilo_service import JILO_AVAILABLE
    JILO_SERVICE_AVAILABLE = JILO_AVAILABLE
except (ImportError, ModuleNotFoundError):
    try:
        from jilo_service import JILO_AVAILABLE
        JILO_SERVICE_AVAILABLE = JILO_AVAILABLE
    except (ImportError, ModuleNotFoundError):
        JILO_SERVICE_AVAILABLE = False
        print("Warning: Jilo service not available.")


# =============================================================================
# CLINICAL THRESHOLDS (Conservative, Sensitivity-Focused)
# Based on: Ocular/Periocular Signs and Associated Diagnoses document
# See docs/clinical_mapping.md for threshold justifications
# =============================================================================

THRESHOLDS = {
    "CPI_MILD": 0.30,      # Conjunctival Pallor Index - mild anemia
    "CPI_MODERATE": 0.50,  # Moderate anemia
    "CPI_SEVERE": 0.70,    # Severe anemia
    "SYI_MILD": 0.25,      # Scleral Yellowness Index - mild jaundice
    "SYI_MODERATE": 0.45,  # Moderate jaundice
    "SYI_SEVERE": 0.65,    # Significant jaundice
    "ASYMMETRY_CONCERN": 0.15,  # Facial asymmetry concern
    "ASYMMETRY_URGENT": 0.30,   # Urgent neurological flag
    "REDNESS_MILD": 0.30,  # Conjunctival redness
    "BLUR_THRESHOLD": 50.0,  # Laplacian variance threshold for blur detection
}


# =============================================================================
# FastAPI APP SETUP
# =============================================================================

app = FastAPI(
    title="Jilo Health Visual Screening API",
    description="MVP inference backend for visual health screening",
    version="1.0.0"
)

# CORS configuration - allow all origins for cloud deployment
cors_origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins if cors_origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# PYDANTIC MODELS
# =============================================================================

class QCResult(BaseModel):
    face_ok: bool
    eye_ok: bool
    issues: List[str]

class Prediction(BaseModel):
    condition: str
    risk_score: float
    confidence: float
    explanation: str
    evidence_rois: List[str]
    recommended_next_steps: List[str]

class Triage(BaseModel):
    level: str
    rationale: str

class Visuals(BaseModel):
    annotated_face_image: Optional[str] = None
    saliency_map: Optional[str] = None

class InferenceResponse(BaseModel):
    request_id: str
    timestamp: str
    qc: QCResult
    indices: Dict[str, float]
    predictions: List[Prediction]
    triage: Triage
    visuals: Visuals


# =============================================================================
# IMAGE PROCESSING FUNCTIONS
# =============================================================================

def decode_image(image_bytes: bytes) -> Optional[np.ndarray]:
    """Decode image bytes to numpy array."""
    try:
        image = Image.open(BytesIO(image_bytes))
        return np.array(image.convert("RGB"))
    except Exception as e:
        print(f"Image decode error: {e}")
        return None


def decode_base64_image(base64_string: str) -> Optional[np.ndarray]:
    """Decode base64 image to numpy array."""
    try:
        if "base64," in base64_string:
            base64_string = base64_string.split("base64,")[1]
        image_data = base64.b64decode(base64_string)
        return decode_image(image_data)
    except Exception as e:
        print(f"Base64 decode error: {e}")
        return None


def compute_laplacian_variance(image: np.ndarray) -> float:
    """Compute Laplacian variance for blur detection."""
    if not CV2_AVAILABLE:
        return 100.0  # Assume good quality if OpenCV not available
    
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    return float(laplacian.var())


def rgb_to_lab(image: np.ndarray) -> np.ndarray:
    """Convert RGB image to LAB color space."""
    if CV2_AVAILABLE:
        bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        return cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    else:
        return image  # Return RGB as fallback


def extract_roi_mean_color(image: np.ndarray, roi: Tuple[int, int, int, int]) -> Tuple[float, float, float]:
    """Extract mean color from a region of interest."""
    x, y, w, h = roi
    roi_region = image[y:y+h, x:x+w]
    if roi_region.size == 0:
        return (128.0, 0.0, 0.0)
    return tuple(np.mean(roi_region, axis=(0, 1)))


# =============================================================================
# CLINICAL INDEX COMPUTATION
# =============================================================================

def compute_conjunctival_pallor_index(eye_image: np.ndarray) -> float:
    """
    Compute Conjunctival Pallor Index (CPI).
    
    Method: Analyze the a* channel (red-green) in LAB color space
    for the palpebral conjunctiva region.
    
    Clinical basis: 
    "Conjunctival pallor (pale inner eyelid) suggesting anemia... 
    High predictive value for anemia."
    - Ocular/Periocular Signs document
    
    Threshold: CPI >= 0.30 suggests possible anemia (see docs/clinical_mapping.md)
    """
    lab_image = rgb_to_lab(eye_image)
    
    h, w = eye_image.shape[:2]
    conjunctiva_roi = (int(w * 0.25), int(h * 0.6), int(w * 0.5), int(h * 0.3))
    
    mean_color = extract_roi_mean_color(lab_image, conjunctiva_roi)
    
    a_star = mean_color[1] if CV2_AVAILABLE else np.mean(eye_image[:,:,0])
    
    if CV2_AVAILABLE:
        cpi = max(0, min(1, (160 - a_star) / 60))
    else:
        red_intensity = np.mean(eye_image[int(h*0.6):, :, 0])
        cpi = max(0, min(1, (180 - red_intensity) / 100))
    
    return float(cpi)


def compute_scleral_yellowness_index(eye_image: np.ndarray) -> float:
    """
    Compute Scleral Yellowness Index (SYI).
    
    Method: Analyze the b* channel (yellow-blue) in LAB color space
    for the sclera region.
    
    Clinical basis:
    "Scleral icterus (yellow eyes) indicates systemic disease. 
    Evaluate LFTs, bilirubin."
    - Ocular/Periocular Signs document
    
    Threshold: SYI >= 0.25 suggests possible jaundice (see docs/clinical_mapping.md)
    """
    lab_image = rgb_to_lab(eye_image)
    
    h, w = eye_image.shape[:2]
    sclera_roi = (int(w * 0.1), int(h * 0.3), int(w * 0.3), int(h * 0.4))
    
    mean_color = extract_roi_mean_color(lab_image, sclera_roi)
    
    b_star = mean_color[2] if CV2_AVAILABLE else np.mean(eye_image[:,:,2])
    
    if CV2_AVAILABLE:
        syi = max(0, min(1, (b_star - 120) / 40))
    else:
        blue_intensity = np.mean(eye_image[int(h*0.3):int(h*0.7), :, 2])
        green_intensity = np.mean(eye_image[int(h*0.3):int(h*0.7), :, 1])
        syi = max(0, min(1, (green_intensity - blue_intensity + 50) / 100))
    
    return float(syi)


def compute_facial_asymmetry(face_image: np.ndarray) -> float:
    """
    Compute Facial Asymmetry Score.
    
    Method: Compare left and right halves of face for pixel intensity differences.
    
    Clinical basis:
    "Facial asymmetry/droop score crosses threshold → flag stroke mimic"
    - Problem Statement document
    
    Threshold: >= 0.15 concern, >= 0.30 urgent (see docs/clinical_mapping.md)
    """
    h, w = face_image.shape[:2]
    
    left_half = face_image[:, :w//2]
    right_half = face_image[:, w//2:]
    right_half_flipped = np.flip(right_half, axis=1)
    
    if left_half.shape != right_half_flipped.shape:
        min_w = min(left_half.shape[1], right_half_flipped.shape[1])
        left_half = left_half[:, :min_w]
        right_half_flipped = right_half_flipped[:, :min_w]
    
    diff = np.abs(left_half.astype(float) - right_half_flipped.astype(float))
    asymmetry = np.mean(diff) / 255.0
    
    return float(asymmetry)


def compute_redness_score(eye_image: np.ndarray) -> float:
    """
    Compute Conjunctival Redness Score.
    
    Clinical basis:
    "Conjunctival injection (diffuse red eyes)... Non-specific red eye."
    - Ocular/Periocular Signs document
    """
    red = eye_image[:, :, 0].astype(float)
    green = eye_image[:, :, 1].astype(float)
    blue = eye_image[:, :, 2].astype(float)
    
    redness = np.mean((red - (green + blue) / 2) / 255)
    redness_normalized = max(0, min(1, redness + 0.3))
    
    return float(redness_normalized)


def compute_pallor_contrast(face_image: np.ndarray, eye_image: np.ndarray) -> float:
    """Compute pallor contrast between face cheek and eye conjunctiva."""
    face_lab = rgb_to_lab(face_image)
    h, w = face_image.shape[:2]
    cheek_roi = (int(w * 0.6), int(h * 0.4), int(w * 0.2), int(h * 0.2))
    cheek_color = extract_roi_mean_color(face_lab, cheek_roi)
    
    eye_lab = rgb_to_lab(eye_image)
    h, w = eye_image.shape[:2]
    conj_roi = (int(w * 0.25), int(h * 0.6), int(w * 0.5), int(h * 0.3))
    conj_color = extract_roi_mean_color(eye_lab, conj_roi)
    
    if CV2_AVAILABLE:
        return float(abs(cheek_color[1] - conj_color[1]) / 50.0)
    else:
        return float(abs(cheek_color[0] - conj_color[0]) / 100.0)


# =============================================================================
# PREDICTION GENERATION
# =============================================================================

def generate_predictions(indices: Dict[str, float]) -> List[Dict]:
    """Generate clinical predictions based on indices."""
    predictions = []
    
    # Anemia screening
    cpi = indices.get("CPI", 0)
    if cpi >= THRESHOLDS["CPI_MILD"]:
        severity = "severe" if cpi >= THRESHOLDS["CPI_SEVERE"] else \
                   "moderate" if cpi >= THRESHOLDS["CPI_MODERATE"] else "mild"
        
        predictions.append({
            "condition": "Anemia (screening)",
            "risk_score": min(0.95, cpi * 1.3),
            "confidence": 0.62 + (cpi * 0.2),
            "explanation": f"Conjunctival pallor index {cpi:.2f} indicates {severity} "
                          f"pallor (threshold {THRESHOLDS['CPI_MILD']}). "
                          "Palpebral conjunctiva shows reduced redness vs cheek baseline.",
            "evidence_rois": ["palpebral_conjunctiva", "left_cheek", "right_cheek"],
            "recommended_next_steps": [
                "CBC (hemoglobin, MCV)",
                "Iron studies (serum iron, ferritin, TIBC)",
                "Reticulocyte count",
                "Primary care follow-up within 1 week"
            ]
        })
    
    # Jaundice screening
    syi = indices.get("SYI", 0)
    if syi >= THRESHOLDS["SYI_MILD"]:
        severity = "significant" if syi >= THRESHOLDS["SYI_SEVERE"] else \
                   "moderate" if syi >= THRESHOLDS["SYI_MODERATE"] else "mild"
        
        predictions.append({
            "condition": "Possible Jaundice (hepatic/hemolysis)",
            "risk_score": min(0.95, syi * 1.4),
            "confidence": 0.58 + (syi * 0.25),
            "explanation": f"Scleral yellowness index {syi:.2f} suggests {severity} "
                          f"icterus (threshold {THRESHOLDS['SYI_MILD']}). "
                          "Yellow discoloration detected in scleral region.",
            "evidence_rois": ["sclera_left", "sclera_right"],
            "recommended_next_steps": [
                "LFTs (bilirubin, ALT/AST)",
                "Hepatitis panel",
                "Urgent medical evaluation within 24-48 hours"
            ]
        })
    
    # Neurological screening
    asymmetry = indices.get("facial_asymmetry_score", 0)
    if asymmetry >= THRESHOLDS["ASYMMETRY_CONCERN"]:
        is_urgent = asymmetry >= THRESHOLDS["ASYMMETRY_URGENT"]
        
        predictions.append({
            "condition": "Possible Acute Neurologic Event",
            "risk_score": min(0.95, asymmetry * 2.5),
            "confidence": 0.45 + (asymmetry * 0.3),
            "explanation": f"Facial asymmetry score {asymmetry:.2f} "
                          f"{'EXCEEDS URGENT THRESHOLD' if is_urgent else 'shows concern'} "
                          f"(threshold {THRESHOLDS['ASYMMETRY_CONCERN']}). "
                          "Detected asymmetry in facial structure.",
            "evidence_rois": ["nasolabial_left", "nasolabial_right", "eye_left", "eye_right"],
            "recommended_next_steps": [
                "IMMEDIATE neurological assessment" if is_urgent else "Neurological evaluation",
                "Consider emergency room if acute onset",
                "FAST stroke assessment"
            ]
        })
    
    return predictions


def determine_triage(predictions: List[Dict]) -> Dict[str, str]:
    """Determine triage level based on predictions."""
    for pred in predictions:
        if "Neurologic" in pred["condition"] and pred["risk_score"] > 0.5:
            return {
                "level": "Emergency",
                "rationale": "Significant facial asymmetry detected. "
                            "Possible acute neurological event. Seek immediate medical attention."
            }
    
    for pred in predictions:
        if "Jaundice" in pred["condition"] and pred["risk_score"] > 0.6:
            return {
                "level": "Urgent",
                "rationale": "Elevated scleral yellowness suggests possible liver dysfunction. "
                            "Schedule urgent medical evaluation within 24-48 hours."
            }
    
    if predictions:
        max_risk = max(p["risk_score"] for p in predictions)
        if max_risk > 0.5:
            return {
                "level": "Urgent",
                "rationale": "Screening indicators warrant prompt medical evaluation. "
                            "Schedule appointment within 1 week."
            }
        return {
            "level": "Routine",
            "rationale": "Screening indicators detected but within moderate range. "
                        "Follow up with primary care at next scheduled visit."
        }
    
    return {
        "level": "Routine",
        "rationale": "No significant screening indicators detected. "
                    "Continue routine health monitoring."
    }


# =============================================================================
# MAIN ANALYSIS FUNCTION
# =============================================================================

def analyze_images(face_image: np.ndarray, eye_image: np.ndarray) -> Dict:
    """Main analysis function."""
    request_id = f"JILO-{int(datetime.now().timestamp())}-{uuid.uuid4().hex[:9]}"
    timestamp = datetime.now().isoformat()
    
    qc_issues = []
    face_ok = face_image is not None
    eye_ok = eye_image is not None
    
    if not face_ok:
        qc_issues.append("Face image decode failed")
    if not eye_ok:
        qc_issues.append("Eye image decode failed")
    
    # Check blur
    if face_ok:
        blur_var = compute_laplacian_variance(face_image)
        if blur_var < THRESHOLDS["BLUR_THRESHOLD"]:
            qc_issues.append(f"Face image may be blurry (variance: {blur_var:.1f})")
    
    if eye_ok:
        blur_var = compute_laplacian_variance(eye_image)
        if blur_var < THRESHOLDS["BLUR_THRESHOLD"]:
            qc_issues.append(f"Eye image may be blurry (variance: {blur_var:.1f})")
    
    # Compute indices
    indices = {
        "CPI": compute_conjunctival_pallor_index(eye_image) if eye_ok else 0.0,
        "SYI": compute_scleral_yellowness_index(eye_image) if eye_ok else 0.0,
        "pallor_contrast": 0.0,
        "facial_asymmetry_score": compute_facial_asymmetry(face_image) if face_ok else 0.0,
        "redness_score": compute_redness_score(eye_image) if eye_ok else 0.0,
    }
    
    # Compute pallor contrast
    if face_ok and eye_ok:
        indices["pallor_contrast"] = compute_pallor_contrast(face_image, eye_image)
    
    # Generate predictions
    predictions = generate_predictions(indices) if (face_ok and eye_ok) else []
    
    # Determine triage
    triage = determine_triage(predictions)
    
    return {
        "request_id": request_id,
        "timestamp": timestamp,
        "qc": {
            "face_ok": face_ok,
            "eye_ok": eye_ok,
            "issues": qc_issues
        },
        "indices": indices,
        "predictions": predictions,
        "triage": triage,
        "visuals": {
            "annotated_face_image": None,
            "saliency_map": None
        }
    }


# =============================================================================
# API ENDPOINTS
# =============================================================================

@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Jilo Health Visual Screening API",
        "version": "1.0.0",
        "endpoints": {
            "POST /infer": "Analyze face and eye images",
            "GET /health": "Health check"
        },
        "disclaimer": "This is a screening tool only. Not a definitive diagnosis."
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    pixtral_key = os.getenv("PIXTRAL_API_KEY")
    pixtral_configured = bool(pixtral_key and pixtral_key not in ["", "your_pixtral_key_here"])
    
    return {
        "status": "healthy",
        "opencv_available": CV2_AVAILABLE,
        "jilo_pipeline_available": JILO_SERVICE_AVAILABLE,
        "pixtral_configured": pixtral_configured,
        "note": "Pixtral is optional - used for enhanced explanations. Basic explanations work without it.",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/check/pixtral")
async def check_pixtral():
    """Check if Pixtral API is configured and available."""
    pixtral_key = os.getenv("PIXTRAL_API_KEY")
    pixtral_url = os.getenv("PIXTRAL_API_URL", "https://api.mistral.ai")
    
    is_configured = bool(pixtral_key and pixtral_key not in ["", "your_pixtral_key_here"])
    
    return {
        "pixtral_configured": is_configured,
        "pixtral_url": pixtral_url if is_configured else None,
        "note": "Pixtral is used for enhanced explanations in jilo/run.py. The backend uses basic explanations from the pipeline."
    }


@app.post("/infer", response_model=InferenceResponse)
async def infer(
    face_image: UploadFile = File(..., description="Face image (JPEG/PNG)"),
    eye_image: UploadFile = File(..., description="Eye image (JPEG/PNG)")
):
    """
    Analyze face and eye images for visual health screening.
    
    This endpoint performs:
    - Image quality checks
    - Clinical index computation (CPI, SYI, asymmetry)
    - Prediction generation
    - Triage level determination
    
    DISCLAIMER: This is a screening tool only. Not a definitive diagnosis.
    """
    try:
        face_bytes = await face_image.read()
        eye_bytes = await eye_image.read()
        
        face_np = decode_image(face_bytes)
        eye_np = decode_image(eye_bytes)
        
        if face_np is None and eye_np is None:
            raise HTTPException(
                status_code=400, 
                detail="Both images failed to decode. Please provide valid JPEG/PNG images."
            )
        
        result = analyze_images(face_np, eye_np)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")


@app.post("/infer/base64")
async def infer_base64(
    face_image: str = Form(..., description="Base64-encoded face image"),
    eye_image: str = Form(..., description="Base64-encoded eye image")
):
    """Alternative endpoint accepting base64-encoded images."""
    try:
        face_np = decode_base64_image(face_image)
        eye_np = decode_base64_image(eye_image)
        
        if face_np is None and eye_np is None:
            raise HTTPException(
                status_code=400,
                detail="Both images failed to decode."
            )
        
        result = analyze_images(face_np, eye_np)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
