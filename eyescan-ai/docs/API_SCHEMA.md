# API Schema - Jilo Health Visual Screening

## Endpoint: POST /api/analyze

### Request
```json
{
  "face_image": "<base64 encoded JPEG>",
  "eye_image": "<base64 encoded JPEG>",
  "metadata": {
    "age_estimate": 65,
    "ambient_light": "indoor",
    "camera_id": "front_selfie"
  }
}
```

### Response Schema

```json
{
  "request_id": "<uuid>",
  "timestamp": "<ISO 8601>",
  "qc": {
    "face_ok": true,
    "eye_ok": true,
    "issues": []
  },
  "indices": {
    "CPI": 0.23,
    "SYI": 0.71,
    "pallor_contrast": 0.12,
    "facial_asymmetry_score": 0.05,
    "redness_score": 0.15
  },
  "predictions": [
    {
      "condition": "Anemia (screening)",
      "risk_score": 0.78,
      "confidence": 0.62,
      "explanation": "Conjunctival pallor index 0.23 (threshold 0.2). Palpebral ROI mean a* low vs cheek.",
      "evidence_rois": ["palpebral_conjunctiva", "left_cheek"],
      "recommended_next_steps": [
        "CBC (hemoglobin)",
        "Iron studies",
        "Primary care follow-up within 1 week"
      ]
    }
  ],
  "triage": {
    "level": "Routine",
    "rationale": "Screening indicators detected but within moderate range. Follow up with primary care at next scheduled visit."
  },
  "visuals": {
    "annotated_face_image": "<url-or-base64>",
    "saliency_map": "<url-or-base64>"
  }
}
```

---

## Sample Responses

### Case 1: Positive Anemia Screening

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
      "explanation": "Conjunctival pallor index 0.52 indicates moderate pallor (threshold 0.30). Palpebral conjunctiva shows significantly reduced redness compared to cheek baseline.",
      "evidence_rois": ["palpebral_conjunctiva", "left_cheek", "right_cheek"],
      "recommended_next_steps": [
        "CBC (hemoglobin, MCV)",
        "Iron studies (serum iron, ferritin, TIBC)",
        "Reticulocyte count",
        "Primary care follow-up within 1 week"
      ]
    }
  ],
  "triage": {
    "level": "Urgent",
    "rationale": "Moderate conjunctival pallor detected suggesting possible anemia. Schedule medical evaluation within 1 week for confirmatory blood tests."
  },
  "visuals": {
    "annotated_face_image": "data:image/jpeg;base64,...",
    "saliency_map": null
  }
}
```

### Case 2: Normal Screening (No Findings)

```json
{
  "request_id": "JILO-1702382400456-xyz789ghi",
  "timestamp": "2024-12-12T10:05:00.000Z",
  "qc": {
    "face_ok": true,
    "eye_ok": true,
    "issues": []
  },
  "indices": {
    "CPI": 0.15,
    "SYI": 0.12,
    "pallor_contrast": 0.09,
    "facial_asymmetry_score": 0.04,
    "redness_score": 0.18
  },
  "predictions": [],
  "triage": {
    "level": "Routine",
    "rationale": "No significant screening indicators detected. Continue routine health monitoring."
  },
  "visuals": {
    "annotated_face_image": "data:image/jpeg;base64,...",
    "saliency_map": null
  }
}
```

### Case 3: Emergency - Neurological Signs

```json
{
  "request_id": "JILO-1702382400789-zzz999mmm",
  "timestamp": "2024-12-12T10:10:00.000Z",
  "qc": {
    "face_ok": true,
    "eye_ok": true,
    "issues": []
  },
  "indices": {
    "CPI": 0.22,
    "SYI": 0.15,
    "pallor_contrast": 0.11,
    "facial_asymmetry_score": 0.42,
    "redness_score": 0.10
  },
  "predictions": [
    {
      "condition": "Possible Acute Neurologic Event",
      "risk_score": 0.85,
      "confidence": 0.58,
      "explanation": "Facial asymmetry score 0.42 EXCEEDS URGENT THRESHOLD (threshold 0.15). Detected significant asymmetry in nasolabial fold depth and eye opening.",
      "evidence_rois": ["nasolabial_left", "nasolabial_right", "eye_left", "eye_right"],
      "recommended_next_steps": [
        "IMMEDIATE neurological assessment",
        "Consider emergency room if acute onset",
        "FAST stroke assessment"
      ]
    }
  ],
  "triage": {
    "level": "Emergency",
    "rationale": "Significant facial asymmetry detected. Possible acute neurological event. Seek immediate medical attention."
  },
  "visuals": {
    "annotated_face_image": "data:image/jpeg;base64,...",
    "saliency_map": "data:image/png;base64,..."
  }
}
```

---

## Index Definitions

| Index | Full Name | Range | Clinical Meaning |
|-------|-----------|-------|------------------|
| CPI | Conjunctival Pallor Index | 0.0 - 1.0 | Higher = more pallor = anemia indicator |
| SYI | Scleral Yellowness Index | 0.0 - 1.0 | Higher = more yellow = jaundice indicator |
| pallor_contrast | Pallor Contrast Ratio | 0.0 - 1.0 | Inner eyelid vs cheek pallor difference |
| facial_asymmetry_score | Facial Asymmetry Score | 0.0 - 1.0 | Higher = more asymmetry = neurologic concern |
| redness_score | Conjunctival Redness | 0.0 - 1.0 | Eye redness/irritation level |

---

## Quality Check Issues

Possible QC issue strings:
- `"Face image not captured"`
- `"Eye image not captured"`
- `"Image too blurry (Laplacian variance: X)"`
- `"Face not detected"`
- `"Eye region not visible"`
- `"Low lighting conditions"`
- `"Glasses detected - may affect eye analysis"`
- `"Motion blur detected"`
