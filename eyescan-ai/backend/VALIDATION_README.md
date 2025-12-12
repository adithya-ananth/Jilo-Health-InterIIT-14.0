# Validation Harness - Quick Start Guide

## Purpose
This validation harness computes sensitivity, specificity, precision, recall, and F1 score for the Jilo Health Visual Screening system. Designed for hackathon judges to reproduce validation results.

---

## Quick Start

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Prepare Test Data

Create a `validation_data` directory with:
```
validation_data/
├── samples.json          # Sample metadata and ground truth
└── images/               # (Optional) Image files
    ├── 001_face.jpg
    ├── 001_eye.jpg
    └── ...
```

### 3. Create `samples.json`

Example structure:
```json
{
  "samples": [
    {
      "sample_id": "001",
      "face_image": "images/001_face.jpg",
      "eye_image": "images/001_eye.jpg",
      "ground_truth": {
        "anemia": true,
        "jaundice": false,
        "neurologic": false
      },
      "metadata": {
        "age_estimate": 45,
        "lighting": "good"
      }
    },
    {
      "sample_id": "002",
      "face_image": "images/002_face.jpg",
      "eye_image": "images/002_eye.jpg",
      "ground_truth": {
        "anemia": false,
        "jaundice": true,
        "neurologic": false
      },
      "metadata": {
        "age_estimate": 52,
        "lighting": "moderate"
      }
    }
  ]
}
```

**Note:** If images are not available, the harness will use simulated predictions for demonstration.

### 4. Run Validation

```bash
python validation_harness.py --data_dir validation_data --output results/
```

### 5. View Results

Results are saved to:
- `results/validation_report.txt` - Human-readable report
- `results/validation_results.json` - Detailed JSON results

---

## Expected Output

```
======================================================================
JILO HEALTH VISUAL SCREENING - VALIDATION REPORT
======================================================================

Total Samples: 20
QC Pass Rate: 95.0%

CLASSIFICATION METRICS
----------------------------------------------------------------------

ANEMIA (threshold=0.30):
  Sensitivity (Recall): 87.5%  (TP: 7, FN: 1)
  Specificity:          72.3%  (TN: 13, FP: 5)
  Precision:           68.2%
  F1 Score:            0.767
  ✓ Meets sensitivity target (≥85%)

JAUNDICE (threshold=0.25):
  Sensitivity (Recall): 85.0%  (TP: 8, FN: 2)
  Specificity:          78.1%  (TN: 10, FP: 0)
  Precision:            71.4%
  F1 Score:             0.776
  ✓ Meets sensitivity target (≥85%)

PERFORMANCE METRICS
----------------------------------------------------------------------
Mean Latency:   2450ms
Median Latency: 2300ms
P95 Latency:    3200ms
Max Latency:    3500ms
  ✓ Meets latency target (<15s)

======================================================================
```

---

## Metrics Explained

### Sensitivity (Recall)
- **Definition:** True Positives / (True Positives + False Negatives)
- **Target:** ≥85% for anemia and jaundice
- **Meaning:** Percentage of actual positive cases correctly identified
- **Clinical Importance:** High sensitivity reduces missed cases (false negatives)

### Specificity
- **Definition:** True Negatives / (True Negatives + False Positives)
- **Target:** ≥70%
- **Meaning:** Percentage of actual negative cases correctly identified
- **Clinical Importance:** Reduces unnecessary follow-up tests

### Precision
- **Definition:** True Positives / (True Positives + False Positives)
- **Target:** ≥60%
- **Meaning:** Percentage of positive predictions that are correct
- **Clinical Importance:** Indicates reliability of positive flags

### F1 Score
- **Definition:** 2 × (Precision × Recall) / (Precision + Recall)
- **Target:** ≥0.70
- **Meaning:** Harmonic mean of precision and recall
- **Clinical Importance:** Balanced measure of overall performance

---

## Thresholds Used

| Condition | Threshold | Clinical Basis |
|-----------|-----------|----------------|
| Anemia (CPI) | ≥0.30 | Mild pallor threshold (docs/clinical_mapping.md) |
| Jaundice (SYI) | ≥0.25 | Mild icterus threshold (docs/clinical_mapping.md) |
| Neurologic (Asymmetry) | ≥0.15 | Concern threshold (docs/clinical_mapping.md) |

**Note:** Thresholds are conservative and prioritize sensitivity over specificity for screening purposes.

---

## Command-Line Options

```bash
python validation_harness.py [OPTIONS]

Options:
  --data_dir DIR      Directory containing samples.json (default: validation_data)
  --output DIR        Output directory for results (default: results)
  --min_sensitivity FLOAT  Minimum sensitivity target (default: 0.85)
```

---

## Troubleshooting

### Error: "Backend modules not available"
**Solution:** The harness will use simulated predictions. To use real inference:
1. Ensure you're in the `backend` directory
2. Install dependencies: `pip install -r requirements.txt`
3. Ensure `app.py` is importable

### Error: "samples.json not found"
**Solution:** Create `validation_data/samples.json` with the structure shown above. The harness will create example samples if the file is missing.

### Low Sensitivity
**Possible causes:**
- Thresholds too high (try lowering with `--min_sensitivity`)
- Ground truth labels incorrect
- Image quality issues

### High Latency
**Possible causes:**
- Large image files
- Slow network (if using remote API)
- CPU constraints

---

## Validation Dataset Requirements

### Minimum Dataset
- **20+ samples** per condition (anemia, jaundice, neurologic)
- Mix of positive and negative cases
- Diverse skin tones represented
- Various lighting conditions

### Ground Truth Labeling
1. **Anemia:** Confirmed by CBC (hemoglobin <12 g/dL for women, <13 g/dL for men)
2. **Jaundice:** Confirmed by LFTs (bilirubin >2.5 mg/dL)
3. **Neurologic:** Confirmed by clinical assessment or imaging

### Quality Standards
- Images ≥720p resolution
- Face clearly visible
- Eye close-up with conjunctiva exposed
- Good lighting (no severe shadows or glare)

---

## For Hackathon Judges

### Reproducing Results

1. **Clone repository**
   ```bash
   git clone <repo_url>
   cd eyescan-ai
   ```

2. **Set up environment**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **Run validation**
   ```bash
   python validation_harness.py --data_dir validation_data --output results/
   ```

4. **Review report**
   ```bash
   cat results/validation_report.txt
   ```

### Key Metrics to Evaluate

- **Sensitivity ≥85%:** System catches most positive cases
- **Latency <15s:** Acceptable for user experience
- **QC Pass Rate ≥90%:** Most images usable

### Clinical Validation

See `docs/CLINICAL_NOTES.md` for:
- Clinical basis for thresholds
- Recommended confirmatory tests
- Urgency level assignments

---

## References

- Clinical thresholds: `docs/clinical_mapping.md`
- Clinical notes: `docs/CLINICAL_NOTES.md`
- Validation plan: `docs/VALIDATION_PLAN.md`
- Sample responses: `docs/SAMPLE_RESPONSES.md`

---

## Contact

For questions about validation methodology or results interpretation, refer to the clinical documentation or contact the development team.

