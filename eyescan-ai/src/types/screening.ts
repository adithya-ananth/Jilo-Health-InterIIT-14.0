// Clinical screening result types based on Jilo Health requirements

export type TriageLevel = 'Routine' | 'Urgent' | 'Emergency';

export interface QualityCheck {
  face_ok: boolean;
  eye_ok: boolean;
  issues: string[];
}

export interface ClinicalIndices {
  CPI: number; // Conjunctival Pallor Index (0-1, higher = more pallor)
  SYI: number; // Scleral Yellowness Index (0-1, higher = more yellow)
  pallor_contrast: number; // Pallor contrast ratio
  facial_asymmetry_score: number; // Asymmetry score (0-1, higher = more asymmetry)
  redness_score?: number; // Conjunctival redness
}

export interface Prediction {
  condition: string;
  risk_score: number; // 0-1
  confidence: number; // 0-1
  explanation: string;
  evidence_rois: string[];
  recommended_next_steps: string[];
}

export interface TriageResult {
  level: TriageLevel;
  rationale: string;
}

export interface VisualOutput {
  annotated_face_image?: string;
  saliency_map?: string;
  heatmaps?: {
    [condition: string]: {
      [modality: string]: string; // base64 image data
    };
  };
  attention_weights?: {
    face?: number;
    pallor?: number;
    eye?: number;
  };
  regression_predictions?: {
    hemoglobin?: number;
    bilirubin?: number;
  };
}

export interface ScreeningResult {
  request_id: string;
  timestamp: string;
  qc: QualityCheck;
  indices: ClinicalIndices;
  predictions: Prediction[];
  triage: TriageResult;
  visuals: VisualOutput;
}

export interface CaptureState {
  step: 'intro' | 'face' | 'eye' | 'processing' | 'results';
  faceImage: string | null;
  eyeImage: string | null;
}

// Clinical thresholds based on the provided medical documents
export const CLINICAL_THRESHOLDS = {
  // Conjunctival Pallor Index thresholds (higher = more pallor = higher anemia risk)
  CPI_MILD_ANEMIA: 0.3,
  CPI_MODERATE_ANEMIA: 0.5,
  CPI_SEVERE_ANEMIA: 0.7,
  
  // Scleral Yellowness Index thresholds (higher = more yellow = higher jaundice risk)
  SYI_MILD_JAUNDICE: 0.25,
  SYI_MODERATE_JAUNDICE: 0.45,
  SYI_SEVERE_JAUNDICE: 0.65,
  
  // Facial asymmetry thresholds (higher = more asymmetry = stroke/neuro risk)
  ASYMMETRY_CONCERN: 0.15,
  ASYMMETRY_URGENT: 0.3,
  
  // Redness thresholds for conjunctivitis/irritation
  REDNESS_MILD: 0.3,
  REDNESS_MODERATE: 0.5,
} as const;

// Condition mappings from the clinical documents
export const CONDITION_MAPPING = {
  anemia: {
    name: 'Anemia (screening)',
    signs: ['conjunctival_pallor', 'facial_pallor'],
    tests: ['CBC (hemoglobin, MCV)', 'Iron studies', 'Reticulocyte count'],
    urgency: 'Routine' as TriageLevel,
  },
  jaundice: {
    name: 'Possible Jaundice (hepatic/hemolysis)',
    signs: ['scleral_icterus', 'skin_yellowness'],
    tests: ['LFTs (bilirubin, ALT/AST)', 'Hepatitis panel'],
    urgency: 'Urgent' as TriageLevel,
  },
  stroke: {
    name: 'Possible Acute Neurologic Event',
    signs: ['facial_asymmetry', 'ptosis', 'eye_deviation'],
    tests: ['Immediate neurological assessment'],
    urgency: 'Emergency' as TriageLevel,
  },
  conjunctivitis: {
    name: 'Conjunctival Irritation/Infection',
    signs: ['conjunctival_redness', 'eye_discharge'],
    tests: ['Ophthalmologic examination'],
    urgency: 'Routine' as TriageLevel,
  },
} as const;
