# 🔧 Quick Fix for "Failed to Fetch" Error

## ✅ THE FIX IS APPLIED!

I've updated the code so the frontend **always uses your local backend API** instead of trying to use Supabase edge functions.

## 🚀 Correct Startup Commands

### Terminal 1: Backend
```bash
cd /home/hades/eyescan-ai/backend
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8002
```

**Wait for:** `INFO:     Uvicorn running on http://0.0.0.0:8002`

### Terminal 2: Frontend  
```bash
cd /home/hades/eyescan-ai
npm run dev
```

**Wait for:** `Local: http://localhost:8081`

## ✅ Verify It's Working

1. **Check backend is running:**
   ```bash
   curl http://localhost:8002/health
   ```
   Should return JSON with `"status": "healthy"`

2. **Open browser:** Go to `http://localhost:8081`

3. **Test the flow:**
   - Click "Start Health Screening"
   - Capture face image
   - Capture eye image
   - Click "Analyze"
   - **Should work now!** ✅

## 🐛 If Still Not Working

### Check Browser Console (F12)
Look for error messages. The new code will tell you exactly what's wrong:
- "Cannot connect to backend" → Backend not running
- "Backend endpoint not found" → Wrong URL or endpoint
- "Missing required images" → Image capture issue

### Check Backend Terminal
Look for:
- `INFO:     Started server process`
- `INFO:     Application startup complete`
- Any error messages

### Common Issues

**Issue:** "Cannot connect to backend"
- **Fix:** Make sure backend is running on port 8002
- **Check:** `curl http://localhost:8002/health`

**Issue:** CORS errors
- **Fix:** Backend already has CORS enabled (`allow_origins=["*"]`)
- **Check:** Make sure you're using `--host 0.0.0.0`

**Issue:** Port already in use
- **Fix:** Use different port and update frontend `.env`:
  ```bash
  VITE_BACKEND_URL=http://localhost:8002
  ```

## 📝 What Changed

1. ✅ Frontend now calls `http://localhost:8002/infer/base64` by default
2. ✅ Better error messages tell you exactly what's wrong
3. ✅ Automatic fallback if backend unavailable (tries edge function)
4. ✅ More helpful debugging output

## 🎯 Expected Result

After clicking "Analyze", you should see:
- ✅ Results screen with clinical indices
- ✅ Predictions (if any conditions detected)
- ✅ Triage level
- ✅ No "Failed to fetch" errors!

If you still see errors, check the browser console (F12) for the specific error message.

