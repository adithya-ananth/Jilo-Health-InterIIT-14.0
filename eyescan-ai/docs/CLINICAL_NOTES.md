# Clinical Notes - Jilo Health Visual Screening

## Purpose
This document maps each screening output to suggested confirmatory tests and urgency levels. Designed for clinical reviewer and hackathon judges.

## Executive Summary for Judges

This visual screening system analyzes face and eye images to detect three key clinical signs:
1. **Anemia** - via conjunctival pallor (pale inner eyelid)
2. **Jaundice** - via scleral icterus (yellow sclera)
3. **Neurologic concerns** - via facial asymmetry/droop

**Key Features:**
- Conservative thresholds prioritizing sensitivity (≥85% target)
- Clear triage levels: Routine, Urgent, Emergency
- Actionable recommendations with specific lab tests
- Safety-first approach with mandatory disclaimers

**Clinical Validation:**
- Thresholds based on published clinical guidelines
- Mapped to confirmatory tests (CBC, LFTs, neurological evaluation)
- Designed as screening tool, not diagnostic replacement

**See validation results:** Run `python backend/validation_harness.py` to see sensitivity/specificity metrics.

---

## 1. Anemia Screening

### Visual Signs Detected
- **Conjunctival pallor** (pale inner eyelid)
- **Facial pallor** (pale cheeks)
- **Pallor contrast ratio** (inner eyelid vs cheek)

### Clinical Basis
> "Conjunctival pallor (pale inner eyelid) suggesting anemia... High predictive value for anemia. If noted, obtain CBC and iron studies."
> — Ocular/Periocular Signs and Associated Diagnoses

### Thresholds (Conservative, Sensitivity-Focused)
| Index | Mild | Moderate | Severe |
|-------|------|----------|--------|
| CPI (Conjunctival Pallor Index) | ≥0.30 | ≥0.50 | ≥0.70 |

### Recommended Confirmatory Tests
1. **CBC (Complete Blood Count)**
   - Hemoglobin level
   - MCV (Mean Corpuscular Volume)
   - RBC count
2. **Iron Studies**
   - Serum iron
   - Ferritin
   - TIBC
3. **Reticulocyte count** (if hemolysis suspected)

### Urgency Level
- **Routine** - Schedule primary care visit within 1-2 weeks
- If Hb < 7 g/dL suspected → **Urgent** referral

---

## 2. Jaundice Screening

### Visual Signs Detected
- **Scleral icterus** (yellow sclera)
- **Skin yellowness** (facial)

### Clinical Basis
> "Scleral icterus (yellow eyes) indicates systemic disease. Evaluate LFTs, bilirubin."
> — Ocular/Periocular Signs and Associated Diagnoses

> "Yellow skin (jaundice) signifies liver or hemolytic disease."
> — Signs and Provisional Diagnoses by Body Part

### Thresholds
| Index | Mild | Moderate | Significant |
|-------|------|----------|-------------|
| SYI (Scleral Yellowness Index) | ≥0.25 | ≥0.45 | ≥0.65 |

### Recommended Confirmatory Tests
1. **Liver Function Tests (LFTs)**
   - Total bilirubin (direct/indirect)
   - ALT, AST
   - ALP, GGT
2. **Hepatitis panel** (if viral cause suspected)
3. **Abdominal ultrasound** (if obstruction suspected)

### Urgency Level
- **Urgent** - Schedule evaluation within 24-48 hours
- If accompanied by abdominal pain, dark urine, or fever → **Emergency**

---

## 3. Neurological Screening (Stroke/Facial Palsy)

### Visual Signs Detected
- **Facial asymmetry**
- **Nasolabial fold depth difference**
- **Unequal eye opening**
- **Ptosis** (drooping eyelid)

### Clinical Basis
> "Facial asymmetry/droop score crosses threshold or sudden onset video asymmetry → flag 'Possible acute neurologic event (stroke mimic)'; label as Urgent and recommend immediate ER/ambulance."
> — Problem Statement

> "Ptosis (drooping lid)... Sign of neuromuscular/neurologic disease. Urgent neuro/neuromuscular workup as appropriate."
> — Ocular/Periocular Signs and Associated Diagnoses

### Thresholds
| Index | Concern | Urgent |
|-------|---------|--------|
| Facial Asymmetry Score | ≥0.15 | ≥0.30 |

### Recommended Actions
1. **FAST Assessment**
   - Face drooping
   - Arm weakness
   - Speech difficulty
   - Time to call emergency
2. **Immediate neurological assessment**
3. **CT/MRI if acute stroke suspected**

### Urgency Level
- If acute onset (within hours) → **Emergency** (call ambulance)
- If chronic/gradual → **Urgent** (neurology referral within 24h)

---

## 4. Conjunctival Redness/Irritation

### Visual Signs Detected
- **Conjunctival injection** (red eyes)
- **Visible blood vessels in sclera**

### Clinical Basis
> "Conjunctival injection (diffuse red eyes)... Non-specific red eye. Pain/photophobia suggests cornea or uvea (refer urgently). Simple redness with discharge suggests conjunctivitis."
> — Ocular/Periocular Signs and Associated Diagnoses

### Thresholds
| Index | Mild | Moderate |
|-------|------|----------|
| Redness Score | ≥0.30 | ≥0.50 |

### Recommended Actions
1. **Ophthalmologic examination** if persistent
2. **Monitor for discharge, pain, or vision changes**
3. **Rule out uveitis/keratitis** if pain or photophobia present

### Urgency Level
- **Routine** - Primary care or optometry within 1 week
- If pain, vision changes, or photophobia → **Urgent**

---

## Triage Level Definitions

| Level | Color | Definition | Action |
|-------|-------|------------|--------|
| **Routine** | 🟢 Green | No urgent findings | Follow up at next scheduled visit |
| **Urgent** | 🟡 Amber | Significant findings requiring attention | See doctor within 24-48 hours |
| **Emergency** | 🔴 Red | Potential acute/life-threatening condition | Seek immediate medical care / ER |

---

## Safety Disclaimers

### Mandatory Screening Disclaimer
> "This is a screening tool only. It is not a definitive diagnosis. Follow the recommended next steps and consult a healthcare professional. In emergencies, seek immediate medical care."

### Limitations
1. This system screens for visual signs only; many conditions require laboratory/imaging confirmation
2. False negatives are possible; normal screening does not rule out disease
3. Accuracy may vary across different skin tones despite normalization efforts
4. Lighting conditions significantly affect results
5. This is not intended to replace professional medical evaluation

### When to Seek Immediate Help
- Sudden facial drooping or asymmetry
- Severe yellowing with abdominal pain
- Extreme pallor with shortness of breath
- Any sudden vision changes
- Confusion or altered consciousness

---

## References

1. Conjunctival and Palmar Pallor - PMC (https://pmc.ncbi.nlm.nih.gov/articles/PMC8606490/)
2. External Ocular Signs of Systemic Disease | Geeky Medics
3. Scleral Icterus: What Is It, Causes, and More | Osmosis
4. Signs and Provisional Diagnoses by Body Part (Indian Context) - Provided Document
5. Ocular/Periocular Signs and Associated Diagnoses - Provided Document
6. Problem Statement for Inter IIT Tech Meet 14 by Jilo Health - Provided Document
