# Sample JSON Responses - Jilo Health Visual Screening

This document provides example JSON responses for different screening scenarios. These examples match the strict JSON schema expected by the mobile app.

---

## Example 1: Positive Anemia Case (Mild)

```json
{
  "request_id": "JILO-1702382400123-abc123def",
  "timestamp": "2024-01-15T10:30:00.123Z",
  "qc": {
    "face_ok": true,
    "eye_ok": true,
    "issues": []
  },
  "indices": {
    "CPI": 0.42,
    "SYI": 0.12,
    "pallor_contrast": 0.28,
    "facial_asymmetry_score": 0.08,
    "redness_score": 0.15
  },
  "predictions": [
    {
      "condition": "Anemia (screening)",
      "risk_score": 0.78,
      "confidence": 0.68,
      "explanation": "Conjunctival pallor index 0.42 indicates moderate pallor (threshold 0.30). Palpebral conjunctiva shows reduced redness vs cheek baseline.",
      "evidence_rois": [
        "palpebral_conjunctiva",
        "left_cheek",
        "right_cheek"
      ],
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
    "rationale": "Screening indicators warrant prompt medical evaluation. Schedule appointment within 1 week."
  },
  "visuals": {
    "annotated_face_image": null,
    "saliency_map": null
  },
  "disclaimer": "This is a screening tool only. It is not a definitive diagnosis. Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care."
}
```

**Clinical Interpretation:**
- CPI 0.42 exceeds mild threshold (0.30), indicating moderate pallor
- Risk score 0.78 suggests significant concern
- Triage level "Urgent" due to moderate findings
- Recommended CBC and iron studies for confirmation

---

## Example 2: Positive Jaundice Case (Moderate)

```json
{
  "request_id": "JILO-1702382456789-xyz789ghi",
  "timestamp": "2024-01-15T10:35:00.789Z",
  "qc": {
    "face_ok": true,
    "eye_ok": true,
    "issues": ["Slight motion blur detected"]
  },
  "indices": {
    "CPI": 0.18,
    "SYI": 0.58,
    "pallor_contrast": 0.12,
    "facial_asymmetry_score": 0.06,
    "redness_score": 0.22
  },
  "predictions": [
    {
      "condition": "Possible Jaundice (hepatic/hemolysis)",
      "risk_score": 0.85,
      "confidence": 0.72,
      "explanation": "Scleral yellowness index 0.58 suggests moderate icterus (threshold 0.25). Yellow discoloration detected in scleral region.",
      "evidence_rois": [
        "sclera_left",
        "sclera_right"
      ],
      "recommended_next_steps": [
        "LFTs (bilirubin, ALT/AST)",
        "Hepatitis panel",
        "Urgent medical evaluation within 24-48 hours"
      ]
    }
  ],
  "triage": {
    "level": "Urgent",
    "rationale": "Elevated scleral yellowness suggests possible liver dysfunction. Schedule urgent medical evaluation within 24-48 hours."
  },
  "visuals": {
    "annotated_face_image": null,
    "saliency_map": null
  },
  "disclaimer": "This is a screening tool only. It is not a definitive diagnosis. Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care."
}
```

**Clinical Interpretation:**
- SYI 0.58 exceeds moderate threshold (0.45), indicating significant icterus
- Risk score 0.85 suggests high concern
- Triage level "Urgent" due to moderate jaundice findings
- Recommended urgent LFTs and hepatitis panel

---

## Example 3: Normal Case (No Findings)

```json
{
  "request_id": "JILO-1702382512345-def456jkl",
  "timestamp": "2024-01-15T10:40:00.456Z",
  "qc": {
    "face_ok": true,
    "eye_ok": true,
    "issues": []
  },
  "indices": {
    "CPI": 0.15,
    "SYI": 0.08,
    "pallor_contrast": 0.05,
    "facial_asymmetry_score": 0.04,
    "redness_score": 0.18
  },
  "predictions": [],
  "triage": {
    "level": "Routine",
    "rationale": "No significant screening indicators detected. Continue routine health monitoring."
  },
  "visuals": {
    "annotated_face_image": null,
    "saliency_map": null
  },
  "disclaimer": "This is a screening tool only. It is not a definitive diagnosis. Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care."
}
```

**Clinical Interpretation:**
- All indices below thresholds (CPI < 0.30, SYI < 0.25, asymmetry < 0.15)
- No predictions generated
- Triage level "Routine" - no urgent findings
- User can continue routine monitoring

---

## Example 4: Emergency Case (Neurological)

```json
{
  "request_id": "JILO-1702382578901-mno123pqr",
  "timestamp": "2024-01-15T10:45:00.890Z",
  "qc": {
    "face_ok": true,
    "eye_ok": true,
    "issues": []
  },
  "indices": {
    "CPI": 0.22,
    "SYI": 0.14,
    "pallor_contrast": 0.10,
    "facial_asymmetry_score": 0.38,
    "redness_score": 0.20
  },
  "predictions": [
    {
      "condition": "Possible Acute Neurologic Event",
      "risk_score": 0.92,
      "confidence": 0.58,
      "explanation": "Facial asymmetry score 0.38 EXCEEDS URGENT THRESHOLD (threshold 0.15). Detected asymmetry in facial structure.",
      "evidence_rois": [
        "nasolabial_left",
        "nasolabial_right",
        "eye_left",
        "eye_right"
      ],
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
    "annotated_face_image": null,
    "saliency_map": null
  },
  "disclaimer": "This is a screening tool only. It is not a definitive diagnosis. Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care."
}
```

**Clinical Interpretation:**
- Facial asymmetry 0.38 exceeds urgent threshold (0.30)
- Risk score 0.92 indicates high concern
- Triage level "Emergency" - requires immediate evaluation
- Recommended FAST assessment and emergency evaluation

---

## Example 5: Multiple Conditions (Anemia + Redness)

```json
{
  "request_id": "JILO-1702382634567-stu456vwx",
  "timestamp": "2024-01-15T10:50:00.567Z",
  "qc": {
    "face_ok": true,
    "eye_ok": true,
    "issues": ["Low light conditions detected"]
  },
  "indices": {
    "CPI": 0.35,
    "SYI": 0.11,
    "pallor_contrast": 0.22,
    "facial_asymmetry_score": 0.09,
    "redness_score": 0.45
  },
  "predictions": [
    {
      "condition": "Anemia (screening)",
      "risk_score": 0.72,
      "confidence": 0.65,
      "explanation": "Conjunctival pallor index 0.35 indicates mild pallor (threshold 0.30). Palpebral conjunctiva shows reduced redness vs cheek baseline.",
      "evidence_rois": [
        "palpebral_conjunctiva",
        "left_cheek"
      ],
      "recommended_next_steps": [
        "CBC (hemoglobin, MCV)",
        "Iron studies (serum iron, ferritin, TIBC)",
        "Primary care follow-up within 1 week"
      ]
    },
    {
      "condition": "Conjunctival Redness/Irritation",
      "risk_score": 0.55,
      "confidence": 0.48,
      "explanation": "Redness score 0.45 suggests moderate conjunctival injection. May indicate irritation or inflammation.",
      "evidence_rois": [
        "conjunctiva_left",
        "conjunctiva_right"
      ],
      "recommended_next_steps": [
        "Monitor for discharge, pain, or vision changes",
        "Ophthalmologic examination if persistent",
        "Rule out uveitis/keratitis if pain or photophobia present"
      ]
    }
  ],
  "triage": {
    "level": "Urgent",
    "rationale": "Screening indicators warrant prompt medical evaluation. Schedule appointment within 1 week."
  },
  "visuals": {
    "annotated_face_image": null,
    "saliency_map": null
  },
  "disclaimer": "This is a screening tool only. It is not a definitive diagnosis. Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care."
}
```

**Clinical Interpretation:**
- Multiple findings: anemia (CPI 0.35) and redness (0.45)
- Both conditions flagged with separate predictions
- Triage level "Urgent" due to multiple moderate findings
- Combined recommendations for both conditions

---

## Example 6: QC Failure Case

```json
{
  "request_id": "JILO-1702382690123-yza789bcd",
  "timestamp": "2024-01-15T10:55:00.123Z",
  "qc": {
    "face_ok": true,
    "eye_ok": false,
    "issues": [
      "Eye image decode failed",
      "Eye image may be blurry (variance: 32.5)",
      "Conjunctiva not clearly visible"
    ]
  },
  "indices": {
    "CPI": 0.0,
    "SYI": 0.0,
    "pallor_contrast": 0.0,
    "facial_asymmetry_score": 0.12,
    "redness_score": 0.0
  },
  "predictions": [],
  "triage": {
    "level": "Routine",
    "rationale": "Unable to complete full analysis due to image quality issues. Please retake eye image with better lighting and ensure inner eyelid is visible."
  },
  "visuals": {
    "annotated_face_image": null,
    "saliency_map": null
  },
  "disclaimer": "This is a screening tool only. It is not a definitive diagnosis. Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care."
}
```

**Clinical Interpretation:**
- Eye image failed quality checks
- Cannot compute CPI or SYI without eye image
- Facial asymmetry computed from face image only (0.12, below threshold)
- User should retake eye image

---

## Field Descriptions

### `request_id`
- Format: `JILO-{timestamp}-{random}`
- Example: `JILO-1702382400123-abc123def`
- Purpose: Unique identifier for tracking and debugging

### `timestamp`
- Format: ISO 8601 UTC
- Example: `2024-01-15T10:30:00.123Z`
- Purpose: When the analysis was performed

### `qc.face_ok` / `qc.eye_ok`
- Type: Boolean
- Purpose: Whether each image passed quality checks

### `qc.issues`
- Type: Array of strings
- Purpose: List of quality issues detected (blur, low light, etc.)

### `indices.CPI`
- Range: 0.0 - 1.0
- Threshold: ≥0.30 (mild), ≥0.50 (moderate), ≥0.70 (severe)
- Purpose: Conjunctival Pallor Index (higher = more pallor)

### `indices.SYI`
- Range: 0.0 - 1.0
- Threshold: ≥0.25 (mild), ≥0.45 (moderate), ≥0.65 (significant)
- Purpose: Scleral Yellowness Index (higher = more jaundice)

### `indices.facial_asymmetry_score`
- Range: 0.0 - 1.0
- Threshold: ≥0.15 (concern), ≥0.30 (urgent)
- Purpose: Facial asymmetry detection (higher = more asymmetry)

### `predictions[].risk_score`
- Range: 0.0 - 1.0
- Purpose: Overall risk score for the condition

### `predictions[].confidence`
- Range: 0.0 - 1.0
- Purpose: Model confidence in the prediction

### `triage.level`
- Values: `"Routine"` | `"Urgent"` | `"Emergency"`
- Purpose: Overall urgency level

---

## Threshold Reference

| Index | Mild | Moderate | Severe/Urgent |
|-------|------|----------|---------------|
| CPI | ≥0.30 | ≥0.50 | ≥0.70 |
| SYI | ≥0.25 | ≥0.45 | ≥0.65 |
| Asymmetry | ≥0.15 | - | ≥0.30 |

See `docs/clinical_mapping.md` for detailed threshold justifications.

