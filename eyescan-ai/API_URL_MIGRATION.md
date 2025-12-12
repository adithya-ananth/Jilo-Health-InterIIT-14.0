# API URL Migration Complete ✅

## Summary
All API calls have been updated to use `VITE_API_URL` environment variable for deployment.

## Files Updated

### 1. `src/lib/clinicalAnalysis.ts`
- **Changed:** Added `const API = import.meta.env.VITE_API_URL || import.meta.env.VITE_BACKEND_URL || 'http://localhost:8002';`
- **Updated:** All references to `backendUrl` now use `API`
- **Endpoints:** `/infer/base64`

### 2. `src/components/ScreeningWizard.tsx`
- **Changed:** Added `const API = import.meta.env.VITE_API_URL || import.meta.env.VITE_BACKEND_URL || 'http://localhost:8002';`
- **Updated:** Sample image loading from backend now uses `API`
- **Endpoints:** `/sample/face.png`, `/sample/eye.png`

### 3. `src/lib/validationReport.ts`
- **Changed:** Added `const API = import.meta.env.VITE_API_URL || import.meta.env.VITE_BACKEND_URL || 'http://localhost:8002';`
- **Updated:** Validation report fetching now uses `API`
- **Endpoints:** `/validation-report`

## Environment Variable

Set in your `.env` file:
```bash
VITE_API_URL=https://your-backend-url.railway.app
# or
VITE_API_URL=https://your-backend-url.render.com
# etc.
```

## Fallback Support

The code maintains backward compatibility:
1. First tries `VITE_API_URL` (new)
2. Falls back to `VITE_BACKEND_URL` (old)
3. Falls back to `http://localhost:8002` (development)

## Deployment Checklist

- [x] Updated `clinicalAnalysis.ts` to use `VITE_API_URL`
- [x] Updated `ScreeningWizard.tsx` to use `VITE_API_URL`
- [x] Updated `validationReport.ts` to use `VITE_API_URL`
- [ ] Set `VITE_API_URL` in deployment environment variables
- [ ] Test API calls after deployment

## Notes

- The `hospitalFinder.ts` file uses Google Places API (external service) and doesn't need changes
- All API calls now use the centralized `API` constant for easier maintenance

