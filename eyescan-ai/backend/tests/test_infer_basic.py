"""
Basic pytest harness for Jilo Health Visual Screening API.

Tests the /infer endpoint with synthetic images to validate:
1. Response structure matches expected JSON schema
2. All required top-level keys are present
3. Basic functionality works with generated test images
"""

import io
import numpy as np
from PIL import Image
from fastapi.testclient import TestClient
import pytest

# Import the FastAPI app
from app import app

client = TestClient(app)


def generate_synthetic_image(width: int = 200, height: int = 200, color: tuple = (128, 100, 80)) -> bytes:
    """
    Generate a synthetic RGB image for testing.
    
    Args:
        width: Image width in pixels
        height: Image height in pixels
        color: Base RGB color tuple
    
    Returns:
        JPEG bytes of the generated image
    """
    # Create a gradient image with some variation
    img_array = np.zeros((height, width, 3), dtype=np.uint8)
    
    for i in range(3):
        base_val = color[i]
        # Add some gradient and noise
        gradient = np.linspace(base_val - 20, base_val + 20, width)
        gradient = np.clip(gradient, 0, 255).astype(np.uint8)
        img_array[:, :, i] = np.tile(gradient, (height, 1))
    
    # Add some random noise
    noise = np.random.randint(-10, 10, (height, width, 3), dtype=np.int16)
    img_array = np.clip(img_array.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    # Convert to JPEG bytes
    img = Image.fromarray(img_array, mode='RGB')
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=90)
    buffer.seek(0)
    return buffer.read()


class TestHealthEndpoint:
    """Tests for the health check endpoint."""
    
    def test_health_check(self):
        """Test that health endpoint returns healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "opencv_available" in data


class TestRootEndpoint:
    """Tests for the root endpoint."""
    
    def test_root(self):
        """Test that root endpoint returns API info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "disclaimer" in data


class TestInferEndpoint:
    """Tests for the main inference endpoint."""
    
    def test_infer_with_synthetic_images(self):
        """
        Test /infer endpoint with synthetic images.
        
        Validates that the response contains all required keys:
        - request_id
        - timestamp
        - qc
        - indices
        - predictions
        - triage
        - visuals
        """
        # Generate synthetic face image (slightly pink/skin tone)
        face_image = generate_synthetic_image(300, 300, color=(180, 140, 120))
        
        # Generate synthetic eye image (whitish with slight redness)
        eye_image = generate_synthetic_image(200, 150, color=(200, 180, 170))
        
        response = client.post(
            "/infer",
            files={
                "face_image": ("face.jpg", io.BytesIO(face_image), "image/jpeg"),
                "eye_image": ("eye.jpg", io.BytesIO(eye_image), "image/jpeg")
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify all required top-level keys
        required_keys = ["request_id", "timestamp", "qc", "indices", "predictions", "triage", "visuals"]
        for key in required_keys:
            assert key in data, f"Missing required key: {key}"
        
        # Verify request_id format
        assert data["request_id"].startswith("JILO-")
        
        # Verify QC structure
        assert "face_ok" in data["qc"]
        assert "eye_ok" in data["qc"]
        assert "issues" in data["qc"]
        assert isinstance(data["qc"]["issues"], list)
        
        # Verify indices structure
        expected_indices = ["CPI", "SYI", "pallor_contrast", "facial_asymmetry_score", "redness_score"]
        for idx in expected_indices:
            assert idx in data["indices"], f"Missing index: {idx}"
            assert isinstance(data["indices"][idx], (int, float))
        
        # Verify predictions is a list
        assert isinstance(data["predictions"], list)
        
        # Verify triage structure
        assert "level" in data["triage"]
        assert "rationale" in data["triage"]
        assert data["triage"]["level"] in ["Routine", "Urgent", "Emergency"]
        
        # Verify visuals structure
        assert "annotated_face_image" in data["visuals"]
        assert "saliency_map" in data["visuals"]
    
    def test_infer_with_pallid_image(self):
        """Test with a more pallid (less red) eye image."""
        face_image = generate_synthetic_image(300, 300, color=(180, 140, 120))
        
        # Generate pale eye image (low red channel - should trigger pallor detection)
        eye_image = generate_synthetic_image(200, 150, color=(140, 140, 140))
        
        response = client.post(
            "/infer",
            files={
                "face_image": ("face.jpg", io.BytesIO(face_image), "image/jpeg"),
                "eye_image": ("eye.jpg", io.BytesIO(eye_image), "image/jpeg")
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should have valid CPI measurement
        assert "CPI" in data["indices"]
        assert 0 <= data["indices"]["CPI"] <= 1
    
    def test_infer_with_yellowish_image(self):
        """Test with a yellowish eye image."""
        face_image = generate_synthetic_image(300, 300, color=(180, 140, 120))
        
        # Generate yellowish eye image (high green, lower blue)
        eye_image = generate_synthetic_image(200, 150, color=(200, 200, 120))
        
        response = client.post(
            "/infer",
            files={
                "face_image": ("face.jpg", io.BytesIO(face_image), "image/jpeg"),
                "eye_image": ("eye.jpg", io.BytesIO(eye_image), "image/jpeg")
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should have valid SYI measurement
        assert "SYI" in data["indices"]
        assert 0 <= data["indices"]["SYI"] <= 1


class TestPredictionStructure:
    """Tests for prediction response structure."""
    
    def test_prediction_contains_required_fields(self):
        """Test that each prediction has all required fields when conditions are detected."""
        # Generate images that might trigger a prediction
        face_image = generate_synthetic_image(300, 300, color=(180, 140, 120))
        eye_image = generate_synthetic_image(200, 150, color=(120, 120, 120))  # Pale
        
        response = client.post(
            "/infer",
            files={
                "face_image": ("face.jpg", io.BytesIO(face_image), "image/jpeg"),
                "eye_image": ("eye.jpg", io.BytesIO(eye_image), "image/jpeg")
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # If there are predictions, verify their structure
        for pred in data["predictions"]:
            assert "condition" in pred
            assert "risk_score" in pred
            assert "confidence" in pred
            assert "explanation" in pred
            assert "evidence_rois" in pred
            assert "recommended_next_steps" in pred
            
            # Verify types
            assert isinstance(pred["risk_score"], (int, float))
            assert 0 <= pred["risk_score"] <= 1
            assert isinstance(pred["confidence"], (int, float))
            assert isinstance(pred["evidence_rois"], list)
            assert isinstance(pred["recommended_next_steps"], list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
