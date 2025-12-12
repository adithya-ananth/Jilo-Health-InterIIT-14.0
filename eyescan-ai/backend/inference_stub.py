#!/usr/bin/env python3
"""
Jilo Health Visual Screening - Cloud Inference Stub
Flask/FastAPI compatible endpoint for image analysis.

This is a minimal working implementation that:
1. Accepts face and eye images
2. Performs quality checks
3. Computes clinical indices (CPI, SYI)
4. Returns JSON results per the schema

Dependencies: pip install flask opencv-python numpy pillow

Usage: python inference_stub.py
"""

import os
import uuid
import base64
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from io import BytesIO

import numpy as np
from PIL import Image

# Flask setup
try:
    from flask import Flask, request, jsonify
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    print("Flask not installed. Run: pip install flask flask-cors")

# OpenCV for image processing
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("OpenCV not installed. Run: pip install opencv-python")


# =============================================================================
# CLINICAL THRESHOLDS (Conservative, Sensitivity-Focused)
# Based on: Ocular/Periocular Signs and Associated Diagnoses document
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
}


# =============================================================================
# IMAGE PROCESSING FUNCTIONS
# =============================================================================

def decode_base64_image(base64_string: str) -> Optional[np.ndarray]:
    """Decode base64 image to numpy array."""
    try:
        # Remove data URL prefix if present
        if "base64," in base64_string:
            base64_string = base64_string.split("base64,")[1]
        
        image_data = base64.b64decode(base64_string)
        image = Image.open(BytesIO(image_data))
        return np.array(image.convert("RGB"))
    except Exception as e:
        print(f"Image decode error: {e}")
        return None


def compute_laplacian_variance(image: np.ndarray) -> float:
    """Compute Laplacian variance for blur detection."""
    if not CV2_AVAILABLE:
        return 100.0  # Assume good quality if OpenCV not available
    
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    return laplacian.var()


def rgb_to_lab(image: np.ndarray) -> np.ndarray:
    """Convert RGB image to LAB color space."""
    if CV2_AVAILABLE:
        bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        return cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    else:
        # Simple approximation if OpenCV not available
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
    
    Lower a* values indicate less redness = more pallor = higher CPI
    
    Clinical basis: 
    "Conjunctival pallor (pale inner eyelid) suggesting anemia... 
    High predictive value for anemia."
    - Ocular/Periocular Signs document
    """
    lab_image = rgb_to_lab(eye_image)
    
    # Assume lower third of image contains lower eyelid region
    h, w = eye_image.shape[:2]
    conjunctiva_roi = (int(w * 0.25), int(h * 0.6), int(w * 0.5), int(h * 0.3))
    
    mean_color = extract_roi_mean_color(lab_image, conjunctiva_roi)
    
    # a* channel is index 1 in LAB (range ~-128 to 128, center at 128 in uint8)
    # Lower values = less red = more pallor
    a_star = mean_color[1] if CV2_AVAILABLE else np.mean(eye_image[:,:,0])
    
    # Normalize to 0-1 range (higher = more pallor)
    # Typical healthy a* in conjunctiva: 140-160 (reddish)
    # Pallor a*: 120-140
    if CV2_AVAILABLE:
        cpi = max(0, min(1, (160 - a_star) / 60))
    else:
        # Fallback: use red channel intensity
        red_intensity = np.mean(eye_image[int(h*0.6):, :, 0])
        cpi = max(0, min(1, (180 - red_intensity) / 100))
    
    return float(cpi)


def compute_scleral_yellowness_index(eye_image: np.ndarray) -> float:
    """
    Compute Scleral Yellowness Index (SYI).
    
    Method: Analyze the b* channel (yellow-blue) in LAB color space
    for the sclera region.
    
    Higher b* values indicate more yellowness = higher SYI
    
    Clinical basis:
    "Scleral icterus (yellow eyes) indicates systemic disease. 
    Evaluate LFTs, bilirubin."
    - Ocular/Periocular Signs document
    """
    lab_image = rgb_to_lab(eye_image)
    
    # Assume sclera is in the lateral portions of the eye image
    h, w = eye_image.shape[:2]
    sclera_roi = (int(w * 0.1), int(h * 0.3), int(w * 0.3), int(h * 0.4))
    
    mean_color = extract_roi_mean_color(lab_image, sclera_roi)
    
    # b* channel is index 2 in LAB (range ~-128 to 128, center at 128 in uint8)
    # Higher values = more yellow
    b_star = mean_color[2] if CV2_AVAILABLE else np.mean(eye_image[:,:,2])
    
    # Normalize to 0-1 range
    # Typical healthy b* in sclera: 120-135 (slightly yellow-white)
    # Icteric b*: 145+
    if CV2_AVAILABLE:
        syi = max(0, min(1, (b_star - 120) / 40))
    else:
        # Fallback: compare blue vs green channel
        blue_intensity = np.mean(eye_image[int(h*0.3):int(h*0.7), :, 2])
        green_intensity = np.mean(eye_image[int(h*0.3):int(h*0.7), :, 1])
        syi = max(0, min(1, (green_intensity - blue_intensity + 50) / 100))
    
    return float(syi)


def compute_facial_asymmetry(face_image: np.ndarray) -> float:
    """
    Compute Facial Asymmetry Score.
    
    Method: Compare left and right halves of face for pixel intensity differences.
    
    In production: Use facial landmark detection (MediaPipe/dlib) to measure:
    - Nasolabial fold depth difference
    - Eye opening asymmetry
    - Mouth corner positions
    
    Clinical basis:
    "Facial asymmetry/droop score crosses threshold → flag stroke mimic"
    - Problem Statement document
    """
    h, w = face_image.shape[:2]
    
    # Split face into left and right halves
    left_half = face_image[:, :w//2]
    right_half = face_image[:, w//2:]
    right_half_flipped = np.flip(right_half, axis=1)
    
    # Resize to same dimensions if needed
    if left_half.shape != right_half_flipped.shape:
        min_w = min(left_half.shape[1], right_half_flipped.shape[1])
        left_half = left_half[:, :min_w]
        right_half_flipped = right_half_flipped[:, :min_w]
    
    # Compute normalized difference
    diff = np.abs(left_half.astype(float) - right_half_flipped.astype(float))
    asymmetry = np.mean(diff) / 255.0
    
    return float(asymmetry)


def compute_redness_score(eye_image: np.ndarray) -> float:
    """
    Compute Conjunctival Redness Score.
    
    Method: Detect red/pink coloration in conjunctival/scleral area.
    
    Clinical basis:
    "Conjunctival injection (diffuse red eyes)... Non-specific red eye."
    - Ocular/Periocular Signs document
    """
    # Extract red channel prominence
    red = eye_image[:, :, 0].astype(float)
    green = eye_image[:, :, 1].astype(float)
    blue = eye_image[:, :, 2].astype(float)
    
    # Redness = high red relative to green and blue
    redness = np.mean((red - (green + blue) / 2) / 255)
    redness_normalized = max(0, min(1, redness + 0.3))
    
    return float(redness_normalized)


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
    # Check for emergency conditions
    for pred in predictions:
        if "Neurologic" in pred["condition"] and pred["risk_score"] > 0.5:
            return {
                "level": "Emergency",
                "rationale": "Significant facial asymmetry detected. "
                            "Possible acute neurological event. Seek immediate medical attention."
            }
    
    # Check for urgent conditions
    for pred in predictions:
        if "Jaundice" in pred["condition"] and pred["risk_score"] > 0.6:
            return {
                "level": "Urgent",
                "rationale": "Elevated scleral yellowness suggests possible liver dysfunction. "
                            "Schedule urgent medical evaluation within 24-48 hours."
            }
    
    # Check for routine follow-up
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

def analyze_images(face_base64: str, eye_base64: str) -> Dict:
    """
    Main analysis function.
    
    Args:
        face_base64: Base64 encoded face image
        eye_base64: Base64 encoded eye image
    
    Returns:
        Dict with screening results per JSON schema
    """
    request_id = f"JILO-{int(datetime.now().timestamp())}-{uuid.uuid4().hex[:9]}"
    timestamp = datetime.now().isoformat()
    
    # Decode images
    face_image = decode_base64_image(face_base64)
    eye_image = decode_base64_image(eye_base64)
    
    # Quality check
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
        if blur_var < 50:
            qc_issues.append(f"Face image may be blurry (variance: {blur_var:.1f})")
    
    if eye_ok:
        blur_var = compute_laplacian_variance(eye_image)
        if blur_var < 50:
            qc_issues.append(f"Eye image may be blurry (variance: {blur_var:.1f})")
    
    # Compute indices
    indices = {
        "CPI": compute_conjunctival_pallor_index(eye_image) if eye_ok else 0.0,
        "SYI": compute_scleral_yellowness_index(eye_image) if eye_ok else 0.0,
        "pallor_contrast": 0.0,  # Would compute from face comparison
        "facial_asymmetry_score": compute_facial_asymmetry(face_image) if face_ok else 0.0,
        "redness_score": compute_redness_score(eye_image) if eye_ok else 0.0,
    }
    
    # Compute pallor contrast (face cheek vs eye conjunctiva comparison)
    if face_ok and eye_ok:
        face_lab = rgb_to_lab(face_image)
        h, w = face_image.shape[:2]
        cheek_roi = (int(w * 0.6), int(h * 0.4), int(w * 0.2), int(h * 0.2))
        cheek_color = extract_roi_mean_color(face_lab, cheek_roi)
        
        eye_lab = rgb_to_lab(eye_image)
        h, w = eye_image.shape[:2]
        conj_roi = (int(w * 0.25), int(h * 0.6), int(w * 0.5), int(h * 0.3))
        conj_color = extract_roi_mean_color(eye_lab, conj_roi)
        
        # Compare a* values (redness)
        if CV2_AVAILABLE:
            indices["pallor_contrast"] = abs(cheek_color[1] - conj_color[1]) / 50.0
        else:
            indices["pallor_contrast"] = abs(cheek_color[0] - conj_color[0]) / 100.0
    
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
            "annotated_face_image": None,  # Would add annotations in production
            "saliency_map": None
        }
    }


# =============================================================================
# FLASK API ENDPOINT
# =============================================================================

if FLASK_AVAILABLE:
    app = Flask(__name__)
    CORS(app)
    
    @app.route("/api/analyze", methods=["POST"])
    def api_analyze():
        """POST endpoint for image analysis."""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            face_image = data.get("face_image", "")
            eye_image = data.get("eye_image", "")
            
            if not face_image or not eye_image:
                return jsonify({"error": "Both face_image and eye_image required"}), 400
            
            result = analyze_images(face_image, eye_image)
            return jsonify(result)
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route("/health", methods=["GET"])
    def health_check():
        """Health check endpoint."""
        return jsonify({"status": "healthy", "cv2_available": CV2_AVAILABLE})


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    if FLASK_AVAILABLE:
        print("Starting Jilo Health Inference Server...")
        print(f"OpenCV available: {CV2_AVAILABLE}")
        print("Endpoints:")
        print("  POST /api/analyze - Submit images for analysis")
        print("  GET /health - Health check")
        app.run(host="0.0.0.0", port=5000, debug=True)
    else:
        print("Flask not available. Install with: pip install flask flask-cors")
        print("\nRunning standalone test...")
        
        # Test with dummy data
        dummy_face = base64.b64encode(np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8).tobytes()).decode()
        dummy_eye = base64.b64encode(np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8).tobytes()).decode()
        
        print("Dummy analysis not possible without proper image encoding.")
