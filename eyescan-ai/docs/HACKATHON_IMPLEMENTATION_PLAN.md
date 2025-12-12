# Jilo Health Visual Screening - Hackathon Implementation Plan

## Overview
End-to-end plan for delivering a mobile + cloud MVP for remote visual screening using face + eye images. This plan is designed for a 6-8 hour hackathon with clear checkpoints and role assignments.

---

## Team Roles & Responsibilities

### Mobile Developer
- Camera capture implementation (face + eye)
- UX flows optimized for elderly users
- Results display with triage indicators
- Error handling and retry logic

### Backend Engineer
- FastAPI/Flask inference endpoint
- Image upload and storage
- API orchestration and error handling
- Logging and monitoring

### ML Engineer
- Computer vision pipeline (ROI extraction, color analysis)
- Clinical index computation (CPI, SYI, asymmetry)
- Rule-based screening logic
- Model integration (if time permits)

### Clinician Reviewer
- Threshold validation against clinical guidelines
- Prediction logic review
- Recommendation verification
- Safety/disclaimer review

---

## 6-8 Hour Timeline

### Hour 1-2: Foundation & Setup
**Goal: Basic infrastructure working**

**Mobile Developer (90 min)**
- [ ] Set up camera capture components (30 min)
- [ ] Implement face capture screen with overlay guide (30 min)
- [ ] Implement eye capture screen with eyelid guide (30 min)

**Backend Engineer (90 min)**
- [ ] Set up FastAPI/Flask project structure (20 min)
- [ ] Create `/infer` endpoint accepting base64 images (30 min)
- [ ] Implement basic image decode and validation (20 min)
- [ ] Set up CORS and error handling (20 min)

**ML Engineer (90 min)**
- [ ] Set up image processing dependencies (OpenCV, PIL, numpy) (15 min)
- [ ] Implement basic ROI extraction heuristics (30 min)
- [ ] Create color space conversion utilities (RGB→LAB) (20 min)
- [ ] Implement blur detection (Laplacian variance) (25 min)

**Checkpoint CP1 (2h):** Mobile can capture images, backend accepts them, basic QC working

---

### Hour 2-3: Core Clinical Indices
**Goal: CPI and SYI computation working**

**ML Engineer (60 min)**
- [ ] Implement Conjunctival Pallor Index (CPI) computation (25 min)
  - Extract palpebral conjunctiva ROI
  - Compute a* channel in LAB space
  - Normalize against cheek baseline
- [ ] Implement Scleral Yellowness Index (SYI) computation (25 min)
  - Extract sclera ROI
  - Compute b* channel in LAB space
  - Normalize for lighting
- [ ] Add ROI visualization for debugging (10 min)

**Backend Engineer (30 min)**
- [ ] Integrate index computation into `/infer` endpoint (15 min)
- [ ] Add index values to JSON response (15 min)

**Mobile Developer (30 min)**
- [ ] Test image upload flow end-to-end (15 min)
- [ ] Display raw index values in results (15 min)

**Checkpoint CP2 (3h):** CPI and SYI indices computed and returned in API response

---

### Hour 3-4: Clinical Logic & Predictions
**Goal: Rule-based predictions working**

**ML Engineer + Clinician (60 min)**
- [ ] Implement facial asymmetry detection (20 min)
  - Split face into left/right halves
  - Compute normalized pixel difference
- [ ] Implement rule-based prediction generation (25 min)
  - Map CPI thresholds → anemia predictions
  - Map SYI thresholds → jaundice predictions
  - Map asymmetry → neurological flags
- [ ] Implement triage level determination (15 min)
  - Emergency: asymmetry >0.30 or severe jaundice
  - Urgent: moderate findings
  - Routine: normal or mild findings

**Backend Engineer (30 min)**
- [ ] Add prediction generation to response (15 min)
- [ ] Add triage logic (15 min)

**Mobile Developer (30 min)**
- [ ] Build results screen UI skeleton (15 min)
- [ ] Implement triage traffic-light display (15 min)

**Checkpoint CP3 (4h):** Full prediction pipeline working with clinical logic

---

### Hour 4-5: Multimodal Fusion & UX Polish
**Goal: Complete end-to-end flow**

**ML Engineer (30 min)**
- [ ] Implement pallor contrast computation (15 min)
- [ ] Add redness score computation (15 min)

**Mobile Developer (60 min)**
- [ ] Build complete results display (30 min)
  - Triage indicator (green/amber/red)
  - Prediction cards with explanations
  - Recommended next steps list
- [ ] Add "Why flagged?" expandable sections (15 min)
- [ ] Implement error states and retry (15 min)

**Backend Engineer (30 min)**
- [ ] Add request ID generation (10 min)
- [ ] Add timestamp to responses (5 min)
- [ ] Improve error messages (15 min)

**Checkpoint CP4 (5h):** End-to-end flow complete, results displayed on mobile

---

### Hour 5-6: Edge Cases & Performance
**Goal: Robust error handling, <15s latency**

**All Team Members (60 min)**
- [ ] Test edge cases (30 min)
  - Poor lighting
  - Motion blur
  - Occluded eyes
  - Missing images
- [ ] Performance optimization (30 min)
  - Profile slow operations
  - Optimize image processing
  - Add caching if needed

**ML Engineer (30 min)**
- [ ] Improve ROI detection robustness (15 min)
- [ ] Add fallback methods for edge cases (15 min)

**Backend Engineer (30 min)**
- [ ] Add comprehensive QC checks (15 min)
- [ ] Improve error messages for QC failures (15 min)

**Checkpoint CP5 (6h):** System handles edge cases, latency <15s

---

### Hour 6-7: Validation & Documentation
**Goal: Metrics computed, documentation ready**

**ML Engineer (45 min)**
- [ ] Run validation harness on test set (20 min)
- [ ] Compute sensitivity/specificity metrics (15 min)
- [ ] Document thresholds and rationale (10 min)

**Clinician Reviewer (45 min)**
- [ ] Review all prediction logic (20 min)
- [ ] Validate recommended tests (15 min)
- [ ] Review disclaimer language (10 min)

**All Team Members (30 min)**
- [ ] Create README with setup instructions (15 min)
- [ ] Document API endpoints (15 min)

**Checkpoint CP6 (7h):** Validation metrics documented, clinical review complete

---

### Hour 7-8: Final Polish & Demo Prep
**Goal: Demo-ready system**

**All Team Members (60 min)**
- [ ] Final bug fixes (20 min)
- [ ] UI polish and animations (20 min)
- [ ] Prepare demo dataset (20 min)

**Mobile Developer (30 min)**
- [ ] Add loading states and transitions (15 min)
- [ ] Test on multiple devices (15 min)

**Backend Engineer (30 min)**
- [ ] Add health check endpoint (10 min)
- [ ] Test API with sample images (20 min)

**Checkpoint CP7 (8h):** Demo-ready system

---

## Critical Path Items

1. **Hour 1-2:** Camera capture + basic API endpoint
2. **Hour 2-3:** CPI/SYI computation (core clinical logic)
3. **Hour 3-4:** Prediction generation (makes system useful)
4. **Hour 4-5:** Results display (completes user flow)
5. **Hour 5-6:** Error handling (makes it robust)

---

## Risk Mitigation

### Risk: OpenCV installation fails
**Mitigation:** Use PIL/numpy fallback methods (already implemented)

### Risk: ROI detection inaccurate
**Mitigation:** Use conservative heuristics, add manual ROI override option

### Risk: Latency >15s
**Mitigation:** Profile early, optimize image processing, consider async processing

### Risk: Clinical thresholds incorrect
**Mitigation:** Use conservative thresholds, prioritize sensitivity, clinician review

---

## Success Criteria

- [ ] Mobile app captures face + eye images
- [ ] Backend computes CPI, SYI, asymmetry scores
- [ ] Predictions generated with clinical logic
- [ ] Results displayed with triage indicators
- [ ] Validation metrics: Sensitivity ≥85% for anemia/jaundice
- [ ] Latency <15s per inference
- [ ] QC pass rate ≥90%

---

## Deliverables Checklist

- [ ] Working mobile app (PWA or React Native)
- [ ] FastAPI/Flask backend with `/infer` endpoint
- [ ] Clinical index computation (CPI, SYI, asymmetry)
- [ ] Rule-based prediction logic
- [ ] JSON response matching schema
- [ ] Validation harness with metrics
- [ ] Clinical notes document
- [ ] README with setup instructions
- [ ] Demo dataset (5-10 labeled samples)

---

## Post-Hackathon Next Steps

1. **Larger validation study** (100+ samples per condition)
2. **CNN model integration** (MobileNetV2 fine-tuning)
3. **Multi-site clinical validation**
4. **Longitudinal tracking** (baseline vs follow-up)
5. **Production deployment** (scaling, monitoring, security)

---

## References

- Clinical thresholds: `docs/clinical_mapping.md`
- Clinical notes: `docs/CLINICAL_NOTES.md`
- Validation plan: `docs/VALIDATION_PLAN.md`
- API schema: `docs/API_SCHEMA.md`

