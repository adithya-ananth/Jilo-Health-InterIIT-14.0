# Cloud Backend APIs Documentation

## Overview

This application uses a **hybrid architecture** combining local backend with cloud services for scalability and reliability.

## Current Architecture

```
Frontend (React/Vite)
    ↓
    ├─→ Local Backend API (FastAPI on port 8002) [PRIMARY]
    │   └─→ Jilo Inference Pipeline
    │       └─→ Pixtral API (for explanations) [OPTIONAL]
    │
    └─→ Supabase Edge Functions [FALLBACK]
        └─→ visual-screening function
```

## 1. Stable Endpoints

### Local Backend API (Primary)
**Base URL:** `http://localhost:8002` (development) or your deployed URL

**Endpoints:**
- `GET /health` - Health check
- `POST /infer` - Image analysis (multipart form data)
- `POST /infer/base64` - Image analysis (base64 encoded)
- `GET /docs` - API documentation (Swagger UI)

**Status:** ✅ **CONNECTED** - This is the primary backend

**Configuration:**
- Set `VITE_BACKEND_URL` in `.env` file
- Default: `http://localhost:8002`

### Supabase Edge Functions (Fallback)
**Base URL:** Your Supabase project URL

**Endpoints:**
- `POST /functions/v1/visual-screening` - Edge function for analysis

**Status:** ⚠️ **OPTIONAL** - Used as fallback if local backend unavailable

**Configuration:**
- Set `VITE_SUPABASE_URL` and `VITE_SUPABASE_PUBLISHABLE_KEY` in `.env`
- Currently: Not required (local backend is primary)

## 2. File Storage

### Current Implementation
- **Local Processing:** Images are processed in-memory, not stored
- **Temporary Files:** Heatmaps saved to temp directory during processing
- **No Persistent Storage:** Images are not saved to any cloud storage

### Cloud Storage Options (Not Currently Implemented)

**If you want to add cloud storage:**

1. **Supabase Storage** (Recommended)
   - Already integrated via Supabase client
   - Can store images, results, heatmaps
   - Automatic CDN distribution
   - Example:
     ```typescript
     const { data, error } = await supabase.storage
       .from('screening-images')
       .upload(`${userId}/${timestamp}.jpg`, imageBlob);
     ```

2. **AWS S3** (Alternative)
   - Requires AWS SDK setup
   - More complex but more control

3. **Google Cloud Storage** (Alternative)
   - Requires GCP setup

**Recommendation:** For MVP, current in-memory processing is sufficient. Add cloud storage only if you need:
- Historical results
- Sharing between devices
- Compliance/audit requirements

## 3. AI Inference Pipeline

### Current Setup

**Local Backend (Primary):**
```
POST /infer/base64
    ↓
FastAPI Backend (app.py)
    ↓
Jilo Pipeline Service (jilo_service.py)
    ↓
HealthScreeningPipeline (jilo/inference/pipeline.py)
    ↓
Multimodal Model + Grad-CAM
    ↓
Results + Heatmaps
```

**Status:** ✅ **FULLY CONNECTED**

### Cloud AI Services (Optional)

**Pixtral API** (For Enhanced Explanations)
- **Status:** ⚠️ **OPTIONAL** - Only used if API key provided
- **Purpose:** Generates user-friendly explanations from medical predictions
- **Configuration:** Set `PIXTRAL_API_KEY` and `PIXTRAL_API_URL` in backend environment
- **Fallback:** Uses basic explanations if API unavailable

**Current Integration:**
- Located in: `jilo/run.py` → `request_explanation_via_sdk()`
- Called when: Advanced inference enabled + Pixtral API key available
- Output: Plain-language explanations for non-medical users

**Other Cloud AI Options (Not Currently Used):**
- **Google Cloud Vision API** - Could enhance image quality checks
- **AWS Rekognition** - Alternative image analysis
- **Azure Computer Vision** - Alternative image analysis

## Connection Status Summary

| Service | Status | Required | Purpose |
|---------|--------|----------|---------|
| Local Backend API | ✅ Connected | Yes | Primary inference |
| Supabase Edge Functions | ⚠️ Optional | No | Fallback inference |
| Google Places API | ✅ Connected | Yes | Hospital finder |
| Pixtral API | ⚠️ Optional | No | Enhanced explanations |
| Cloud Storage | ❌ Not Used | No | Image persistence |

## How to Connect Cloud Services

### 1. Supabase (For Edge Functions)

**If you want to use Supabase edge functions:**

1. Create Supabase project: https://supabase.com
2. Deploy edge function:
   ```bash
   cd supabase/functions/visual-screening
   supabase functions deploy visual-screening
   ```
3. Add to `.env`:
   ```bash
   VITE_SUPABASE_URL=https://your-project.supabase.co
   VITE_SUPABASE_PUBLISHABLE_KEY=your-key-here
   ```

**Current Status:** Not required - local backend handles everything

### 2. Pixtral API (For Better Explanations)

**To enable Pixtral explanations:**

1. Get API key from: https://mistral.ai
2. Add to backend `.env` or environment:
   ```bash
   PIXTRAL_API_KEY=your-key-here
   PIXTRAL_API_URL=https://api.mistral.ai
   ```
3. Restart backend

**Current Status:** Optional - basic explanations work without it

### 3. Cloud Storage (If Needed)

**To add Supabase Storage:**

1. Enable Storage in Supabase dashboard
2. Create bucket: `screening-images`
3. Update code to upload images:
   ```typescript
   const { data } = await supabase.storage
     .from('screening-images')
     .upload(`user-${userId}/${timestamp}.jpg`, imageBlob);
   ```

**Current Status:** Not needed for MVP

## Deployment Recommendations

### Development (Current)
- ✅ Local backend on port 8002
- ✅ Frontend on port 8081
- ✅ No cloud dependencies required

### Production (Recommended)
1. **Deploy Backend:**
   - Option A: Deploy FastAPI to Railway/Render/Fly.io
   - Option B: Deploy to AWS Lambda + API Gateway
   - Option C: Deploy to Google Cloud Run

2. **Deploy Frontend:**
   - Option A: Deploy to Vercel/Netlify
   - Option B: Deploy to Cloudflare Pages
   - Option C: Deploy to AWS S3 + CloudFront

3. **Update Environment:**
   ```bash
   VITE_BACKEND_URL=https://your-backend-url.com
   ```

## Current Status: ✅ FULLY FUNCTIONAL

**You don't need cloud services for the app to work!**

- ✅ Local backend handles all inference
- ✅ Google Places API already configured
- ✅ Optional cloud services can be added later

The app works completely offline (except for hospital finder which needs Google Places API).

