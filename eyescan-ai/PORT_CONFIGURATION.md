# Port Configuration Summary

## ✅ All Ports Updated

All references to ports have been updated throughout the codebase:

### Backend Port: **8002**
- ✅ `backend/app.py` - Main entry point uses port 8002
- ✅ `backend/Dockerfile` - Exposes port 8002
- ✅ `src/lib/clinicalAnalysis.ts` - Default backend URL: `http://localhost:8002`
- ✅ All documentation files updated

### Frontend Port: **8081**
- ✅ `vite.config.ts` - Server port set to 8081
- ✅ All documentation files updated

## 🚀 Correct Startup Commands

### Terminal 1: Backend
```bash
cd /home/hades/eyescan-ai/backend
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8002
```

**Expected output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8002
INFO:     Application startup complete.
```

### Terminal 2: Frontend
```bash
cd /home/hades/eyescan-ai
npm run dev
```

**Expected output:**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:8081/
  ➜  Network: use --host to expose
```

## ✅ Verify Configuration

### Test Backend
```bash
curl http://localhost:8002/health
```

Should return:
```json
{
  "status": "healthy",
  "opencv_available": true,
  "jilo_pipeline_available": false,
  "timestamp": "..."
}
```

### Test Frontend
Open browser: `http://localhost:8081`

## 📝 Files Updated

### Core Configuration
- `vite.config.ts` - Frontend port 8081
- `backend/app.py` - Backend port 8002
- `src/lib/clinicalAnalysis.ts` - Default backend URL port 8002

### Documentation
- `START_HERE.md`
- `QUICK_FIX.md`
- `README_INTEGRATION.md`
- `docs/INTEGRATION_SUMMARY.md`
- `docs/JILO_INTEGRATION.md`
- `docs/REFACTORING_SUMMARY.md`
- `backend/README.md`
- `backend/samples/README.md`
- `backend/Dockerfile`

## 🔍 Environment Variables (Optional)

If you want to override defaults, create `.env` file:

```bash
# Backend URL (defaults to http://localhost:8002)
VITE_BACKEND_URL=http://localhost:8002

# Advanced inference (defaults to false)
VITE_USE_ADVANCED_INFERENCE=false
```

## ✅ Status

All port references updated:
- ✅ Backend: Port 8002
- ✅ Frontend: Port 8081
- ✅ All code files updated
- ✅ All documentation updated
- ✅ Default URLs updated

**Ready to use!** Start both servers and navigate to `http://localhost:8081`

