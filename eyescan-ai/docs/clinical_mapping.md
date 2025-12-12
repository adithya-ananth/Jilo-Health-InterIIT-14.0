# Clinical Mapping - Jilo Health Visual Screening

## Purpose

This document maps screening thresholds to clinical conditions with source references. Used for clinical review and hackathon validation.

---

## ⚠️ Safety Disclaimer

> **"This is a screening tool only. It is not a definitive diagnosis. Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care."**

---

## Threshold Summary

| Index | Threshold | Condition | Recommended Tests |
|-------|-----------|-----------|-------------------|
| CPI ≥ 0.30 | Mild | Anemia (screening) | CBC, iron studies |
| CPI ≥ 0.50 | Moderate | Anemia (screening) | CBC, iron studies, reticulocyte |
| CPI ≥ 0.70 | Severe | Anemia (screening) | Urgent CBC, referral |
| SYI ≥ 0.25 | Mild | Possible Jaundice | LFTs |
| SYI ≥ 0.45 | Moderate | Possible Jaundice | LFTs, hepatitis panel |
| SYI ≥ 0.65 | Significant | Possible Jaundice | Urgent LFTs, imaging |
| Asymmetry ≥ 0.15 | Concern | Neurological | Neurology evaluation |
| Asymmetry ≥ 0.30 | Urgent | Acute Neurologic Event | Emergency/FAST assessment |

---

## 1. Conjunctival Pallor Index (CPI)

### Definition
Measures pallor (reduced redness) in the palpebral conjunctiva (inner eyelid) compared to normal tissue.

### Method
- Convert image to LAB color space
- Extract a* channel (red-green axis) from conjunctival ROI
- Lower a* values = less red = more pallor = higher CPI

### Thresholds

| Level | CPI Value | Action |
|-------|-----------|--------|
| Normal | < 0.30 | No action needed |
| Mild | ≥ 0.30 | CBC within 1-2 weeks |
| Moderate | ≥ 0.50 | CBC + iron studies within 1 week |
| Severe | ≥ 0.70 | Urgent CBC, consider referral |

### Clinical Basis

> "Conjunctival pallor (pale inner eyelid) suggesting anemia... High predictive value for anemia. If noted, obtain CBC and iron studies."
> — **Ocular/Periocular Signs and Associated Diagnoses** (Jilo Health)

### Recommended Confirmatory Tests
1. CBC (hemoglobin, MCV)
2. Iron studies (serum iron, ferritin, TIBC)
3. Reticulocyte count (if hemolysis suspected)

### Reference
- Jilo Health Clinical Brief
- Ocular/Periocular Signs document
- Conjunctival and Palmar Pallor - PMC (https://pmc.ncbi.nlm.nih.gov/articles/PMC8606490/)

---

## 2. Scleral Yellowness Index (SYI)

### Definition
Measures yellow discoloration in the sclera (white of eye) indicative of elevated bilirubin.

### Method
- Convert image to LAB color space
- Extract b* channel (yellow-blue axis) from scleral ROI
- Higher b* values = more yellow = higher SYI

### Thresholds

| Level | SYI Value | Action |
|-------|-----------|--------|
| Normal | < 0.25 | No action needed |
| Mild | ≥ 0.25 | LFTs within 48-72 hours |
| Moderate | ≥ 0.45 | Urgent LFTs, hepatitis panel |
| Significant | ≥ 0.65 | Urgent evaluation, consider imaging |

### Clinical Basis

> "Scleral icterus (yellow eyes) indicates systemic disease. Evaluate LFTs, bilirubin."
> — **Ocular/Periocular Signs and Associated Diagnoses** (Jilo Health)

> "Yellow skin (jaundice) signifies liver or hemolytic disease."
> — **Signs and Provisional Diagnoses by Body Part**

### Recommended Confirmatory Tests
1. LFTs (total/direct bilirubin, ALT/AST)
2. Hepatitis panel
3. Abdominal ultrasound (if obstruction suspected)

### Reference
- Jilo Health Clinical Brief
- Ocular/Periocular Signs document
- Scleral Icterus - Osmosis

---

## 3. Facial Asymmetry Score

### Definition
Measures left-right facial asymmetry that may indicate neurological conditions.

### Method
- Split face image into left and right halves
- Flip right half horizontally
- Compute normalized pixel difference

### Thresholds

| Level | Score | Action |
|-------|-------|--------|
| Normal | < 0.15 | No action needed |
| Concern | ≥ 0.15 | Neurology evaluation (non-urgent) |
| Urgent | ≥ 0.30 | Emergency assessment, FAST protocol |

### Clinical Basis

> "Facial asymmetry/droop score crosses threshold or sudden onset video asymmetry → flag 'Possible acute neurologic event (stroke mimic)'; label as Urgent and recommend immediate ER/ambulance."
> — **Problem Statement** (Jilo Health)

> "Ptosis (drooping lid)... Sign of neuromuscular/neurologic disease. Urgent neuro/neuromuscular workup as appropriate."
> — **Ocular/Periocular Signs and Associated Diagnoses**

### FAST Assessment
- **F**ace drooping
- **A**rm weakness
- **S**peech difficulty
- **T**ime to call emergency

### Reference
- Jilo Health Problem Statement
- American Stroke Association FAST Protocol

---

## Triage Levels

| Level | Color | Definition | Action |
|-------|-------|------------|--------|
| **Routine** | 🟢 Green | No urgent findings | Follow up at next scheduled visit |
| **Urgent** | 🟡 Amber | Significant findings | See doctor within 24-48 hours |
| **Emergency** | 🔴 Red | Potential acute condition | Seek immediate medical care / ER |

---

## Threshold Design Philosophy

### Sensitivity over Specificity

> "Screening thresholds must be tuned conservatively to favor sensitivity over specificity - the design philosophy is to avoid missing real cases, even if it means more false positives."
> — **Jilo Health Clinical Guidelines**

**Target:** Screening sensitivity ≥85% for anemia and jaundice detection.

### Rationale
- This is a **screening tool**, not a diagnostic
- False negatives (missed cases) are more harmful than false positives
- Confirmatory tests are readily available and low-risk
- Users should be encouraged to seek professional evaluation

---

## Limitations

1. **False negatives possible** - Normal screening does not rule out disease
2. **Skin tone variation** - Accuracy may vary; use relative comparisons
3. **Lighting conditions** - Significantly affect color measurements
4. **Not a replacement** - Professional medical evaluation required
5. **Image quality** - Blur, glare, and occlusion affect accuracy

---

## When to Seek Immediate Help

- Sudden facial drooping or asymmetry
- Severe yellowing with abdominal pain
- Extreme pallor with shortness of breath
- Any sudden vision changes
- Confusion or altered consciousness

---

## References

1. Conjunctival and Palmar Pallor - PMC (https://pmc.ncbi.nlm.nih.gov/articles/PMC8606490/)
2. Ocular/Periocular Signs and Associated Diagnoses - Jilo Health
3. Signs and Provisional Diagnoses by Body Part - Jilo Health
4. Problem Statement for Inter IIT Tech Meet 14 - Jilo Health
5. American Stroke Association FAST Protocol
6. Scleral Icterus: What Is It, Causes, and More - Osmosis
