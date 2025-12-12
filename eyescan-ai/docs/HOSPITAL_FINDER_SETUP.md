# Hospital Finder Setup Guide

## Overview
The Hospital Finder feature uses geolocation and Google Places API to find the top 5 nearest hospitals to the user's location. This feature is automatically displayed for Urgent and Emergency triage levels.

## APIs Used

### 1. Browser Geolocation API
- **Purpose:** Get user's current location
- **API:** `navigator.geolocation.getCurrentPosition()`
- **No API Key Required:** Built into modern browsers
- **Permissions:** Requires user consent for location access

### 2. Google Places API (Text Search)
- **Purpose:** Search for nearby hospitals
- **API Endpoint:** `https://maps.googleapis.com/maps/api/place/textsearch/json`
- **Documentation:** https://developers.google.com/maps/documentation/places/web-service/search-text
- **API Key Required:** Yes (set in environment variable)

## Setup Instructions

### Step 1: Get Google Places API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **Places API**:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Places API"
   - Click "Enable"
4. Create credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "API Key"
   - Copy your API key

### Step 2: Configure Environment Variable

Create a `.env` file in the project root (if it doesn't exist):

```bash
VITE_GOOGLE_PLACES_API_KEY=your_api_key_here
```

**Important:** 
- Never commit your `.env` file to version control
- Add `.env` to `.gitignore`
- The `VITE_` prefix is required for Vite to expose the variable to the frontend

### Step 3: Restart Development Server

After adding the API key, restart your development server:

```bash
npm run dev
```

## Fallback Behavior

If the Google Places API key is not configured:
- The system will use **mock hospital data** for demonstration
- Mock hospitals will be generated around the user's location
- This allows the feature to work during development/testing without an API key

## Features

### Automatic Activation
- Hospital finder **only appears** for Urgent and Emergency triage levels
- Automatically requests location permission when needed
- Shows loading state while fetching hospitals

### Hospital Information Displayed
- Hospital name
- Full address
- Phone number (if available)
- Distance from user (in kilometers)
- Directions link (opens Google Maps)

### User Experience
- Top 5 nearest hospitals sorted by distance
- Clickable phone numbers for direct calling
- "Directions" button opens Google Maps navigation
- Error handling with retry option

## API Costs

**Google Places API Pricing:**
- Text Search: $32 per 1,000 requests
- Place Details: $17 per 1,000 requests
- Free tier: $200 credit per month (equivalent to ~6,000 text searches)

**Note:** For hackathon/demo purposes, the free tier should be sufficient.

## Security Best Practices

1. **Restrict API Key:**
   - In Google Cloud Console, restrict your API key to:
     - Only "Places API"
     - Specific HTTP referrers (your domain)
     - Prevent unauthorized usage

2. **Environment Variables:**
   - Never expose API keys in client-side code
   - Use environment variables (already implemented)
   - Consider using a backend proxy for production

3. **Rate Limiting:**
   - Implement rate limiting on your backend
   - Cache results when possible
   - Monitor API usage

## Troubleshooting

### "Geolocation error" message
- **Cause:** User denied location permission or browser doesn't support geolocation
- **Solution:** 
  - Check browser permissions
  - Use HTTPS (required for geolocation)
  - Test in a modern browser

### "Google Places API key not found"
- **Cause:** API key not set in environment variables
- **Solution:**
  - Check `.env` file exists
  - Verify `VITE_GOOGLE_PLACES_API_KEY` is set
  - Restart dev server after adding key

### "No hospitals found"
- **Cause:** API error or no hospitals in area
- **Solution:**
  - Check API key is valid
  - Verify Places API is enabled
  - Check API quota/billing
  - System will fallback to mock data

### Hospitals showing but no phone numbers
- **Cause:** Phone numbers not included in initial search results
- **Solution:**
  - System automatically fetches details for missing phone numbers
  - Some hospitals may not have phone numbers in Google's database
  - Mock data includes phone numbers for testing

## Code Location

- **Service:** `src/lib/hospitalFinder.ts`
- **Component:** `src/components/screens/ResultsScreen.tsx` (HospitalCard component)
- **Usage:** Automatically loaded when triage level is Urgent or Emergency

## Testing Without API Key

The system works with mock data when no API key is configured. Mock hospitals will:
- Be generated around your location
- Include realistic names and addresses
- Show distances calculated from your location
- Include phone numbers for testing

This allows full feature testing during development without API costs.

## Production Considerations

For production deployment:
1. Use a backend proxy to hide API key
2. Implement caching to reduce API calls
3. Add rate limiting per user
4. Monitor API usage and costs
5. Consider alternative APIs (OpenStreetMap, HERE, etc.) for cost savings

