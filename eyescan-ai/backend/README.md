# Jilo Health Visual Screening - FastAPI Backend

MVP inference backend for visual health screening. Analyzes face and eye images to detect potential indicators for anemia, jaundice, and neurological conditions.

## ⚠️ Disclaimer

**This is a screening tool only. It is not a definitive diagnosis.**

Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care.

## Quick Start

### Install Dependencies

```bash
python -m venv .venv && source .venv/bin/activate  # Unix
# or: python -m venv .venv && .venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

### Run Server

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8002
```

Server runs at: http://localhost:8002

API docs at: http://localhost:8002/docs

### Run Tests

```bash
pytest -q
```

### Docker Build & Run

```bash
docker build -t mvp-backend:latest .
docker run -p 8002:8002 mvp-backend:latest
```

## API Endpoints

### POST /infer

Analyze face and eye images for visual health screening.

**Request:** Multipart form with:
- `face_image`: Face photo (JPEG/PNG)
- `eye_image`: Close-up eye photo (JPEG/PNG)

**Response:** JSON with screening results

### Smoke Test (curl)

```bash
curl -X POST "http://localhost:8002/infer" \
  -F "face_image=@samples/face_example.jpg" \
  -F "eye_image=@samples/eye_example.jpg" | jq .
```

### GET /health

Health check endpoint.

```bash
curl http://localhost:8002/health
```

### GET /docs

OpenAPI/Swagger documentation.

## Response Schema

```json
{
  "request_id": "JILO-1702382400123-abc123def",
  "timestamp": "2024-12-12T10:00:00.000Z",
  "qc": {
    "face_ok": true,
    "eye_ok": true,
    "issues": []
  },
  "indices": {
    "CPI": 0.52,
    "SYI": 0.18,
    "pallor_contrast": 0.41,
    "facial_asymmetry_score": 0.08,
    "redness_score": 0.12
  },
  "predictions": [
    {
      "condition": "Anemia (screening)",
      "risk_score": 0.68,
      "confidence": 0.72,
      "explanation": "...",
      "evidence_rois": ["palpebral_conjunctiva"],
      "recommended_next_steps": ["CBC (hemoglobin, MCV)", "..."]
    }
  ],
  "triage": {
    "level": "Urgent",
    "rationale": "..."
  },
  "visuals": {
    "annotated_face_image": null,
    "saliency_map": null
  }
}
```

## Clinical Indices

| Index | Description | Threshold |
|-------|-------------|-----------|
| CPI | Conjunctival Pallor Index | ≥0.30 mild, ≥0.50 moderate, ≥0.70 severe |
| SYI | Scleral Yellowness Index | ≥0.25 mild, ≥0.45 moderate, ≥0.65 significant |
| Asymmetry | Facial Asymmetry Score | ≥0.15 concern, ≥0.30 urgent |

See [docs/clinical_mapping.md](../docs/clinical_mapping.md) for full threshold documentation.

## Project Structure

```
backend/
├── app.py              # FastAPI application
├── requirements.txt    # Python dependencies
├── Dockerfile          # Container build
├── tests/
│   └── test_infer_basic.py  # Pytest test suite
└── README.md           # This file
```

## CI/CD

GitHub Actions workflow runs on push/PR:
1. Install dependencies
2. Run pytest
3. Build Docker image

See `.github/workflows/ci.yml` for configuration.
