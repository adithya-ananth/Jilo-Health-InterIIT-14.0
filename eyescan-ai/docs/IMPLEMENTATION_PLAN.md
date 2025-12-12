# Jilo Health Visual Screening - Implementation Plan

## 6-8 Hour Hackathon Timeline

### Hour 1-2: Core Infrastructure
**Mobile Developer Tasks:**
- [ ] Set up React Native / PWA camera capture components
- [ ] Implement face capture screen with overlay guide
- [ ] Implement eye capture screen with eyelid exposure guide
- [ ] Add camera permission handling and error states

**Backend Engineer Tasks:**
- [ ] Set up Flask/FastAPI endpoint for image upload
- [ ] Configure cloud storage for images (S3/GCS)
- [ ] Set up CORS and authentication skeleton

### Hour 2-3: Image Processing Pipeline
**ML Engineer Tasks:**
- [ ] Implement face detection using MediaPipe/MTCNN
- [ ] Extract facial ROIs (cheeks, eyes, lips)
- [ ] Implement color space conversion (RGB → Lab)
- [ ] Calculate CPI (Conjunctival Pallor Index)
- [ ] Calculate SYI (Scleral Yellowness Index)

### Hour 3-4: Clinical Logic & Models
**ML Engineer + Clinician Tasks:**
- [ ] Implement rule-based thresholds for screening
- [ ] Map indices to provisional diagnoses
- [ ] Add facial asymmetry detection
- [ ] Integrate small CNN classifier (if time permits)
- [ ] Validate thresholds against clinical guidelines

### Hour 4-5: Multimodal Fusion & Results
**ML Engineer Tasks:**
- [ ] Combine face + eye indices into risk scores
- [ ] Implement triage level determination
- [ ] Generate explainable JSON output
- [ ] Add saliency map generation

**Mobile Developer Tasks:**
- [ ] Build results display screen
- [ ] Implement triage traffic-light UI
- [ ] Add expandable prediction cards
- [ ] Show recommended next steps

### Hour 5-6: Integration & Testing
**All Team Members:**
- [ ] End-to-end integration testing
- [ ] Mobile → Cloud → Results flow
- [ ] Edge case handling (poor lighting, blur)
- [ ] Performance optimization (<15s latency)

### Hour 6-7: Validation & Documentation
**Clinician Reviewer Tasks:**
- [ ] Review prediction logic against clinical docs
- [ ] Validate recommended tests
- [ ] Review disclaimer language

**All Team Members:**
- [ ] Run validation harness
- [ ] Document sensitivity/specificity
- [ ] Prepare demo dataset

### Hour 7-8: Polish & Presentation
**All Team Members:**
- [ ] Final bug fixes
- [ ] UI polish and animations
- [ ] Prepare presentation/demo
- [ ] Document architecture

## Checkpoint Goals

| Checkpoint | Time | Goal |
|------------|------|------|
| CP1 | 2h | Camera capture working on mobile |
| CP2 | 3h | Backend accepts images, returns mock JSON |
| CP3 | 4h | CPI/SYI indices computed from real images |
| CP4 | 5h | Full predictions with clinical logic |
| CP5 | 6h | End-to-end flow complete |
| CP6 | 7h | Validation metrics documented |
| CP7 | 8h | Demo ready |

## Team Roles

### Mobile Developer
- Camera integration
- UX flows for elderly users
- Results display
- Offline capability

### Backend Engineer  
- API endpoints
- Image storage
- Inference orchestration
- Logging & monitoring

### ML Engineer
- Computer vision pipeline
- Color analysis algorithms
- Model training/inference
- Performance optimization

### Clinician Reviewer
- Threshold validation
- Clinical accuracy review
- Recommendation verification
- Safety/disclaimer review
