# Cloud Deployment Guide

## Quick Deploy Options

### Option 1: Railway (Easiest) ⭐

**Backend:**
```bash
cd backend
# Install Railway CLI
npm i -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

**Frontend:**
```bash
# Install Railway CLI (if not already)
npm i -g @railway/cli

# Deploy frontend
railway init
railway up
```

### Option 2: Render (Free Tier)

**Backend:**
1. Go to https://render.com
2. New → Web Service
3. Connect GitHub repo
4. Settings:
   - Build Command: `cd backend && pip install -r requirements.txt`
   - Start Command: `cd backend && uvicorn app:app --host 0.0.0.0 --port $PORT`
   - Environment: Python 3

**Frontend:**
1. New → Static Site
2. Connect GitHub repo
3. Settings:
   - Build Command: `npm run build`
   - Publish Directory: `dist`

### Option 3: Fly.io (Full Stack)

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Backend
cd backend
fly launch
# Follow prompts, set PORT=8002

# Frontend  
cd ..
fly launch
# Follow prompts
```

### Option 4: Vercel (Frontend) + Railway (Backend)

**Frontend (Vercel):**
```bash
npm install -g vercel
vercel
# Follow prompts
```

**Backend (Railway):**
```bash
cd backend
railway login
railway init
railway up
```

## Environment Variables

### Backend (.env or Railway/Render dashboard):
```bash
PIXTRAL_API_KEY=your_key_here  # Optional
PIXTRAL_API_URL=https://api.mistral.ai  # Optional
PORT=8002  # Or use $PORT for cloud
```

### Frontend (.env or Vercel dashboard):
```bash
VITE_BACKEND_URL=https://your-backend-url.railway.app  # Or render.com, etc.
VITE_GOOGLE_PLACES_API_KEY=AIzaSyB88KM29u3T0mx4sfQgRYBaRJOJobZrapU
VITE_USE_ADVANCED_INFERENCE=false
```

## Post-Deployment Checklist

- [ ] Backend health check: `curl https://your-backend-url/health`
- [ ] Frontend loads correctly
- [ ] CORS configured (backend allows frontend origin)
- [ ] Environment variables set
- [ ] Test image upload works
- [ ] Test mode works

## Recommended: Railway for Both

**Why Railway:**
- ✅ Easy setup
- ✅ Free tier available
- ✅ Automatic HTTPS
- ✅ Environment variables UI
- ✅ Logs dashboard
- ✅ Git-based deploys

**Steps:**
1. Sign up at https://railway.app
2. New Project → Deploy from GitHub
3. Select repo
4. Add backend service (auto-detects Python)
5. Add frontend service (auto-detects Node)
6. Set environment variables
7. Done!

