// Clinical analysis engine for visual screening
// Based on: Ocular/Periocular Signs, Signs by Body Part (Indian Context), Problem Statement
// Now uses Lovable Cloud edge function for AI-powered analysis

import { supabase } from '@/integrations/supabase/client';
import { 
  ScreeningResult, 
  TriageLevel,
  ClinicalIndices,
} from '@/types/screening';

// Generate a unique request ID (fallback)
const generateRequestId = (): string => {
  return `JILO-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
};

// Main analysis function - calls the visual-screening edge function or backend API
export const analyzeImages = async (
  faceImage: string | null,
  eyeImage: string | null,
  useAdvanced: boolean = false,
  pallorImage?: string | null
): Promise<ScreeningResult> => {
  // Basic validation
  if (!faceImage && !eyeImage) {
    return createErrorResult('No images provided. Please capture both face and eye images.');
  }

  try {
    // Always use backend API (more reliable than edge function)
    // If advanced is requested, use Jilo pipeline; otherwise use basic analysis
    console.log('Calling backend API...');
    return await analyzeImagesBackend(faceImage, eyeImage, pallorImage, useAdvanced);

  } catch (err) {
    console.error('Analysis failed:', err);
    const message = err instanceof Error ? err.message : 'Unknown error occurred';
    
    // If backend fails, try edge function as fallback
    if (message.includes('Failed to fetch') || message.includes('Backend API error')) {
      console.log('Backend failed, trying edge function fallback...');
      try {
        return await analyzeImagesEdgeFunction(faceImage, eyeImage);
      } catch (fallbackErr) {
        console.error('Edge function also failed:', fallbackErr);
      }
    }
    
    return createErrorResult(`Analysis failed: ${message}. Please try again.`);
  }
};

// Backend API analysis (basic or advanced)
async function analyzeImagesBackend(
  faceImage: string | null,
  eyeImage: string | null,
  pallorImage: string | null | undefined,
  useAdvanced: boolean
): Promise<ScreeningResult> {
  const API = import.meta.env.VITE_API_URL || import.meta.env.VITE_BACKEND_URL || 'http://localhost:8002';
  
  // Extract base64 data (remove data:image/jpeg;base64, prefix if present)
  const faceBase64 = faceImage?.includes('base64,') 
    ? faceImage.split('base64,')[1] 
    : faceImage || '';
  
  const eyeBase64 = eyeImage?.includes('base64,')
    ? eyeImage.split('base64,')[1]
    : eyeImage || '';
  
  const pallorBase64 = pallorImage?.includes('base64,')
    ? pallorImage.split('base64,')[1]
    : pallorImage || null;
  
  // Validate we have images
  if (!faceBase64 || !eyeBase64) {
    throw new Error('Missing required images. Please capture both face and eye images.');
  }
  
  const formData = new FormData();
  formData.append('face_image', faceBase64);
  formData.append('eye_image', eyeBase64);
  formData.append('use_advanced', useAdvanced ? 'true' : 'false');
  
  if (pallorBase64) {
    formData.append('pallor_image', pallorBase64);
  }

  const apiUrl = `${API}/infer/base64`;
  console.log(`Calling backend API: ${apiUrl} (advanced: ${useAdvanced})`);

  try {
    const response = await fetch(apiUrl, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      let errorText = '';
      try {
        errorText = await response.text();
      } catch (e) {
        errorText = `HTTP ${response.status} ${response.statusText}`;
      }
      
      // More helpful error messages
      if (response.status === 404) {
        throw new Error(`Backend endpoint not found. Make sure backend is running on ${API}`);
      } else if (response.status === 0 || response.status === 503) {
        throw new Error(`Cannot connect to backend at ${API}. Is the backend running?`);
      } else {
        throw new Error(`Backend API error (${response.status}): ${errorText}`);
      }
    }

    const data = await response.json();
    console.log('Backend response received:', data.request_id || 'no request_id');
    return validateAndNormalizeResult(data);
    
  } catch (error) {
    // Re-throw with more context
    if (error instanceof TypeError && error.message.includes('Failed to fetch')) {
      throw new Error(`Cannot connect to backend at ${API}. Make sure the backend is running.`);
    }
    throw error;
  }
}

// Edge function fallback (if backend unavailable)
async function analyzeImagesEdgeFunction(
  faceImage: string | null,
  eyeImage: string | null
): Promise<ScreeningResult> {
  console.log('Calling visual-screening edge function...');
  
  const { data, error } = await supabase.functions.invoke('visual-screening', {
    body: {
      face_image: faceImage,
      eye_image: eyeImage,
    },
  });

  if (error) {
    console.error('Edge function error:', error);
    throw new Error(error.message || 'Failed to analyze images');
  }

  if (!data) {
    throw new Error('No response from screening service');
  }

  // Handle rate limit or payment errors
  if (data.error) {
    console.error('Screening error:', data.error);
    return createErrorResult(data.error);
  }

  console.log('Screening result received:', data.request_id);
  return validateAndNormalizeResult(data);
}

// Create an error result with proper structure
const createErrorResult = (errorMessage: string): ScreeningResult => {
  return {
    request_id: generateRequestId(),
    timestamp: new Date().toISOString(),
    qc: {
      face_ok: false,
      eye_ok: false,
      issues: [errorMessage],
    },
    indices: {
      CPI: 0,
      SYI: 0,
      pallor_contrast: 0,
      facial_asymmetry_score: 0,
      redness_score: 0,
    },
    predictions: [],
    triage: {
      level: 'Routine',
      rationale: errorMessage,
    },
    visuals: {},
  };
};

// Validate and normalize the API response
const validateAndNormalizeResult = (data: any): ScreeningResult => {
  // Ensure all required fields exist with defaults
  const indices: ClinicalIndices = {
    CPI: data.indices?.CPI ?? 0,
    SYI: data.indices?.SYI ?? 0,
    pallor_contrast: data.indices?.pallor_contrast ?? 0,
    facial_asymmetry_score: data.indices?.facial_asymmetry_score ?? 0,
    redness_score: data.indices?.redness_score ?? 0,
  };

  return {
    request_id: data.request_id || generateRequestId(),
    timestamp: data.timestamp || new Date().toISOString(),
    qc: {
      face_ok: data.qc?.face_ok ?? false,
      eye_ok: data.qc?.eye_ok ?? false,
      issues: Array.isArray(data.qc?.issues) ? data.qc.issues : [],
    },
    indices,
    predictions: Array.isArray(data.predictions) ? data.predictions.map((p: any) => ({
      condition: p.condition || 'Unknown',
      risk_score: p.risk_score ?? 0,
      confidence: p.confidence ?? 0,
      explanation: p.explanation || '',
      evidence_rois: Array.isArray(p.evidence_rois) ? p.evidence_rois : [],
      recommended_next_steps: Array.isArray(p.recommended_next_steps) ? p.recommended_next_steps : [],
    })) : [],
    triage: {
      level: validateTriageLevel(data.triage?.level),
      rationale: data.triage?.rationale || 'No rationale provided.',
    },
    visuals: {
      annotated_face_image: data.visuals?.annotated_face_image || undefined,
      saliency_map: data.visuals?.saliency_map || undefined,
      heatmaps: data.heatmaps || data.visuals?.heatmaps || undefined,
      attention_weights: data.attention_weights || data.visuals?.attention_weights || undefined,
      regression_predictions: data.regression_predictions || data.visuals?.regression_predictions || undefined,
    },
  };
};

// Validate triage level
const validateTriageLevel = (level: any): TriageLevel => {
  if (level === 'Routine' || level === 'Urgent' || level === 'Emergency') {
    return level;
  }
  return 'Routine';
};

// Get color class for triage level
export const getTriageColor = (level: TriageLevel): string => {
  switch (level) {
    case 'Emergency':
      return 'emergency';
    case 'Urgent':
      return 'warning';
    case 'Routine':
      return 'success';
    default:
      return 'muted';
  }
};

// Get icon for triage level
export const getTriageIcon = (level: TriageLevel): string => {
  switch (level) {
    case 'Emergency':
      return '🚨';
    case 'Urgent':
      return '⚠️';
    case 'Routine':
      return '✓';
    default:
      return '•';
  }
};
