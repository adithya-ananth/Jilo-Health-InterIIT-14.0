# 🚀 Quick Start Guide - Fix "Failed to Fetch" Error

## The Problem
The frontend was trying to use Supabase edge functions which aren't configured. **I've fixed this** - it now uses your local backend API by default.

## ✅ Correct Startup Commands

### Terminal 1: Start Backend
```bash
cd /home/hades/eyescan-ai/backend
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8002
```

**Important:** Use `--host 0.0.0.0` to allow connections from frontend!

### Terminal 2: Start Frontend
```bash
cd /home/hades/eyescan-ai
npm run dev
```

The frontend will be available at `http://localhost:8081`

## 🔍 Verify Backend is Running

Open a new terminal and test:
```bash
curl http://localhost:8002/health
```

You should see:
```json
{
  "status": "healthy",
  "opencv_available": true,
  "jilo_pipeline_available": false,
  "timestamp": "..."
}
```

## 🐛 If Still Getting Errors

### Check 1: Backend Port
Make sure backend is on port 8002. Check terminal output for:
```
INFO:     Uvicorn running on http://0.0.0.0:8002
```

### Check 2: CORS
Backend CORS is configured to allow all origins (`allow_origins=["*"]`), so this should work.

### Check 3: Browser Console
Open browser DevTools (F12) → Console tab
Look for error messages - they'll tell you exactly what's failing.

### Check 4: Network Tab
Open browser DevTools (F12) → Network tab
Click "Analyze" button
Look for the request to `/infer/base64`
- If it shows "Failed to fetch" → Backend not running or wrong URL
- If it shows 404 → Wrong endpoint
- If it shows 500 → Backend error (check backend terminal)

## 🔧 What I Fixed

1. **Changed default behavior:** Frontend now uses backend API instead of Supabase edge function
2. **Added fallback:** If backend fails, tries edge function (but backend should work)
3. **Better error messages:** More descriptive error handling

## 📝 Environment Variables (Optional)

Create `.env` file in project root if you want to customize:

```bash
# Backend URL (defaults to http://localhost:8002)
VITE_BACKEND_URL=http://localhost:8002

# Enable advanced Jilo pipeline (defaults to false)
VITE_USE_ADVANCED_INFERENCE=false
```

## ✅ Expected Behavior

1. Click "Start Health Screening"
2. Capture face image
3. Capture eye image  
4. Click "Analyze"
5. **Should work now!** ✅

If you still see errors, check the browser console and backend terminal for specific error messages.

