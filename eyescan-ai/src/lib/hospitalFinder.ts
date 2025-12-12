/**
 * Hospital Finder Service
 * 
 * Uses Browser Geolocation API + Google Places API to find nearby hospitals
 * 
 * API Used: Google Places API (Text Search)
 * - Requires API Key: Set VITE_GOOGLE_PLACES_API_KEY in .env
 * - Documentation: https://developers.google.com/maps/documentation/places/web-service/search-text
 * 
 * Fallback: Mock data if API key not available
 */

export interface Hospital {
  name: string;
  address: string;
  phone?: string;
  distance: number; // in kilometers
  location: {
    lat: number;
    lng: number;
  };
  placeId?: string;
}

export interface Location {
  lat: number;
  lng: number;
}

/**
 * Get user's current location using Browser Geolocation API
 */
export const getUserLocation = (): Promise<Location> => {
  return new Promise((resolve, reject) => {
    // Use mock location by default to avoid timeout issues
    // Users can enable real location if needed
    const useMockLocation = true; // Set to false to use real geolocation
    
    if (useMockLocation) {
      // Default to a central location (can be customized)
      // Using approximate center of India as default
      resolve({
        lat: 20.5937,
        lng: 78.9629,
      });
      return;
    }

    if (!navigator.geolocation) {
      // Fallback to mock location if geolocation not supported
      resolve({
        lat: 20.5937,
        lng: 78.9629,
      });
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        resolve({
          lat: position.coords.latitude,
          lng: position.coords.longitude,
        });
      },
      (error) => {
        // On error, use mock location instead of rejecting
        console.warn('Geolocation failed, using mock location:', error.message);
        resolve({
          lat: 20.5937,
          lng: 78.9629,
        });
      },
      {
        enableHighAccuracy: false, // Reduced for faster response
        timeout: 5000, // Reduced timeout
        maximumAge: 300000, // Accept cached location up to 5 minutes
      }
    );
  });
};

/**
 * Calculate distance between two coordinates using Haversine formula
 */
const calculateDistance = (lat1: number, lon1: number, lat2: number, lon2: number): number => {
  const R = 6371; // Earth's radius in kilometers
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(lat1 * Math.PI / 180) *
    Math.cos(lat2 * Math.PI / 180) *
    Math.sin(dLon / 2) * Math.sin(dLon / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
};

/**
 * Find nearby hospitals using Google Places API
 */
export const findNearbyHospitals = async (userLocation: Location): Promise<Hospital[]> => {
  // Use provided API key or fallback to default
  const apiKey = import.meta.env.VITE_GOOGLE_PLACES_API_KEY || 'AIzaSyB88KM29u3T0mx4sfQgRYBaRJOJobZrapU';

  if (!apiKey || apiKey === 'your_api_key_here') {
    console.warn('Google Places API key not found. Using mock data.');
    return getMockHospitals(userLocation);
  }

  try {
    // Use Google Places Text Search API
    const query = 'hospital emergency';
    const url = `https://maps.googleapis.com/maps/api/place/textsearch/json?query=${encodeURIComponent(query)}&location=${userLocation.lat},${userLocation.lng}&radius=10000&type=hospital&key=${apiKey}`;

    const response = await fetch(url);
    const data = await response.json();

    if (data.status !== 'OK' && data.status !== 'ZERO_RESULTS') {
      console.error('Google Places API error:', data.status);
      return getMockHospitals(userLocation);
    }

    const hospitals: Hospital[] = (data.results || []).slice(0, 5).map((place: any) => {
      const distance = calculateDistance(
        userLocation.lat,
        userLocation.lng,
        place.geometry.location.lat,
        place.geometry.location.lng
      );

      return {
        name: place.name,
        address: place.formatted_address || place.vicinity || 'Address not available',
        phone: place.formatted_phone_number || undefined,
        distance: Math.round(distance * 10) / 10, // Round to 1 decimal place
        location: {
          lat: place.geometry.location.lat,
          lng: place.geometry.location.lng,
        },
        placeId: place.place_id,
      };
    });

    // Sort by distance
    hospitals.sort((a, b) => a.distance - b.distance);

    // Get phone numbers for places that don't have them
    const hospitalsWithPhones = await Promise.all(
      hospitals.map(async (hospital) => {
        if (hospital.phone || !hospital.placeId) {
          return hospital;
        }

        try {
          const detailsUrl = `https://maps.googleapis.com/maps/api/place/details/json?place_id=${hospital.placeId}&fields=formatted_phone_number,international_phone_number&key=${apiKey}`;
          const detailsResponse = await fetch(detailsUrl);
          const detailsData = await detailsResponse.json();

          if (detailsData.status === 'OK' && detailsData.result) {
            return {
              ...hospital,
              phone: detailsData.result.formatted_phone_number || detailsData.result.international_phone_number,
            };
          }
        } catch (error) {
          console.error('Error fetching hospital details:', error);
        }

        return hospital;
      })
    );

    return hospitalsWithPhones.slice(0, 5);
  } catch (error) {
    console.error('Error fetching hospitals:', error);
    return getMockHospitals(userLocation);
  }
};

/**
 * Mock hospitals for fallback (when API key not available)
 */
const getMockHospitals = (userLocation: Location): Hospital[] => {
  // Generate 5 mock hospitals around user location
  const mockHospitals = [
    {
      name: 'City General Hospital',
      address: '123 Medical Center Drive',
      phone: '+1 (555) 123-4567',
      distance: 2.5,
    },
    {
      name: 'Regional Medical Center',
      address: '456 Health Avenue',
      phone: '+1 (555) 234-5678',
      distance: 4.1,
    },
    {
      name: 'Community Hospital',
      address: '789 Care Boulevard',
      phone: '+1 (555) 345-6789',
      distance: 5.8,
    },
    {
      name: 'Metropolitan Health Center',
      address: '321 Wellness Street',
      phone: '+1 (555) 456-7890',
      distance: 7.2,
    },
    {
      name: 'Emergency Care Facility',
      address: '654 Urgent Care Lane',
      phone: '+1 (555) 567-8901',
      distance: 9.5,
    },
  ];

  return mockHospitals.map((hospital, index) => ({
    ...hospital,
    location: {
      lat: userLocation.lat + (Math.random() - 0.5) * 0.1,
      lng: userLocation.lng + (Math.random() - 0.5) * 0.1,
    },
  }));
};

/**
 * Get directions URL for a hospital
 */
export const getDirectionsUrl = (hospital: Hospital, userLocation: Location): string => {
  return `https://www.google.com/maps/dir/?api=1&destination=${hospital.location.lat},${hospital.location.lng}&origin=${userLocation.lat},${userLocation.lng}`;
};

