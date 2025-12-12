# 🚀 Deploy to Cloud - Step by Step

## Quick Deploy (Railway - Recommended)

### Step 1: Deploy Backend

1. **Go to Railway:** https://railway.app
2. **Sign up/Login** (use GitHub)
3. **New Project** → **Deploy from GitHub repo**
4. **Select your repo:** `eyescan-ai`
5. **Add Service** → **Empty Service**
6. **Settings:**
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
7. **Variables:**
   - Add `PIXTRAL_API_KEY` (optional)
   - Add `PIXTRAL_API_URL` = `https://api.mistral.ai` (optional)
8. **Deploy!**
9. **Copy the URL** (e.g., `https://eyescan-backend.railway.app`)

### Step 2: Deploy Frontend

1. **In Railway, Add Another Service**
2. **Settings:**
   - Root Directory: `/` (root)
   - Build Command: `npm install && npm run build`
   - Start Command: `npm run preview` (or use static hosting)
3. **Variables:**
   - `VITE_BACKEND_URL` = `https://your-backend-url.railway.app` (from Step 1)
   - `VITE_GOOGLE_PLACES_API_KEY` = `AIzaSyB88KM29u3T0mx4sfQgRYBaRJOJobZrapU`
   - `VITE_USE_ADVANCED_INFERENCE` = `false`
4. **Deploy!**

### Step 3: Update CORS (Backend)

1. **Go to backend service in Railway**
2. **Settings** → **Variables**
3. **Add:** `CORS_ORIGINS` = `https://your-frontend-url.railway.app`
4. **Or update backend/app.py** to allow your frontend URL

### Step 4: Test

1. Visit frontend URL
2. Test image upload
3. Check browser console for errors
4. Test health endpoint: `curl https://your-backend-url/health`

---

## Alternative: Render (Free Tier)

### Backend:
1. Go to https://render.com
2. New → Web Service
3. Connect GitHub
4. Settings:
   - Name: `eyescan-backend`
   - Environment: `Python 3`
   - Build Command: `cd backend && pip install -r requirements.txt`
   - Start Command: `cd backend && uvicorn app:app --host 0.0.0.0 --port $PORT`
5. Add environment variables
6. Deploy

### Frontend:
1. New → Static Site
2. Connect GitHub
3. Settings:
   - Build Command: `npm install && npm run build`
   - Publish Directory: `dist`
4. Add environment variables
5. Deploy

---

## Alternative: Vercel (Frontend) + Railway (Backend)

### Backend (Railway):
Follow Step 1 above

### Frontend (Vercel):
1. Go to https://vercel.com
2. Import Project → GitHub
3. Framework Preset: Vite
4. Environment Variables:
   - `VITE_BACKEND_URL` = your Railway backend URL
   - `VITE_GOOGLE_PLACES_API_KEY` = `AIzaSyB88KM29u3T0mx4sfQgRYBaRJOJobZrapU`
5. Deploy

---

## Post-Deployment Checklist

- [ ] Backend health check works
- [ ] Frontend loads
- [ ] CORS allows frontend origin
- [ ] Image upload works
- [ ] Test mode works
- [ ] Results display correctly
- [ ] Hospital finder works

---

## Troubleshooting

**CORS Errors:**
- Update `backend/app.py` line 78: `allow_origins=["*", "https://your-frontend-url"]`

**Backend 500 Error:**
- Check logs in Railway/Render dashboard
- Verify all dependencies installed
- Check environment variables

**Frontend Can't Connect:**
- Verify `VITE_BACKEND_URL` is correct
- Check backend is running
- Check CORS settings

---

## Current Status

✅ **Backend:** Fixed and ready to deploy
✅ **Frontend:** Ready to deploy
✅ **Config Files:** Created (railway.json, render.yaml, vercel.json)

**Next Step:** Choose a platform and deploy!

