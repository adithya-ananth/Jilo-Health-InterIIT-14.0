# Deployment Status

## Current Status: ❌ NOT DEPLOYED TO CLOUD

The application is currently running **locally only**:
- **Backend:** `http://localhost:8002` (local development)
- **Frontend:** `http://localhost:8081` (local development)

## To Deploy to Cloud

### Option 1: Deploy Backend (Recommended: Railway/Render)

**Railway:**
```bash
cd backend
railway login
railway init
railway up
```

**Render:**
1. Create new Web Service
2. Connect GitHub repository
3. Build command: `cd backend && pip install -r requirements.txt`
4. Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`

### Option 2: Deploy Frontend (Recommended: Vercel/Netlify)

**Vercel:**
```bash
npm install -g vercel
vercel
```

**Netlify:**
```bash
npm run build
netlify deploy --prod
```

### Option 3: Full Stack (Recommended: Fly.io)

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Deploy backend
cd backend
fly launch

# Deploy frontend
cd ..
fly launch
```

## Environment Variables Needed

**Backend:**
- `PIXTRAL_API_KEY` (optional)
- `PIXTRAL_API_URL` (optional)

**Frontend:**
- `VITE_BACKEND_URL` (set to deployed backend URL)
- `VITE_GOOGLE_PLACES_API_KEY` (already configured)
- `VITE_USE_ADVANCED_INFERENCE` (optional)

## Current Architecture

```
Local Development:
├── Frontend (Vite) → http://localhost:8081
└── Backend (FastAPI) → http://localhost:8002
    └── Jilo Pipeline (local)
        └── Pixtral API (optional, not configured)
```

## Cloud Deployment Checklist

- [ ] Backend deployed to cloud (Railway/Render/Fly.io)
- [ ] Frontend deployed to cloud (Vercel/Netlify)
- [ ] Environment variables configured
- [ ] CORS configured for frontend URL
- [ ] Database configured (if needed)
- [ ] File storage configured (if needed)
- [ ] SSL/HTTPS enabled
- [ ] Domain configured (optional)

## Status Summary

**Current:** Local development only
**Cloud:** Not deployed
**Ready for deployment:** Yes (all code is production-ready)

