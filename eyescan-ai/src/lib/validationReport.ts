/**
 * Validation Report Service
 * 
 * Fetches and parses validation report data
 */

export interface ValidationMetrics {
  condition: string;
  sensitivity: number;
  specificity: number;
  precision: number;
  recall: number;
  f1_score: number;
  threshold: number;
  true_positives: number;
  false_positives: number;
  true_negatives: number;
  false_negatives: number;
}

export interface ValidationReport {
  total_samples: number;
  qc_pass_rate: number;
  metrics: ValidationMetrics[];
  latency: {
    mean_latency_ms: number;
    median_latency_ms: number;
    p95_latency_ms: number;
    max_latency_ms: number;
  };
}

/**
 * Fetch validation report from backend or local file
 */
export const fetchValidationReport = async (): Promise<ValidationReport | null> => {
  const API = import.meta.env.VITE_API_URL || import.meta.env.VITE_BACKEND_URL || 'http://localhost:8002';
  
  try {
    // Try to fetch from backend API first
    const response = await fetch(`${API}/validation-report`);
    if (response.ok) {
      return await response.json();
    }
  } catch (error) {
    console.log('Backend API not available, using local data');
  }

  // Fallback: Use sample validation data
  // In production, this would be fetched from the backend
  return getSampleValidationReport();
};

/**
 * Get sample validation report (for demo purposes)
 */
const getSampleValidationReport = (): ValidationReport => {
  return {
    total_samples: 20,
    qc_pass_rate: 0.95,
    metrics: [
      {
        condition: 'Anemia',
        sensitivity: 0.875,
        specificity: 0.723,
        precision: 0.682,
        recall: 0.875,
        f1_score: 0.767,
        threshold: 0.30,
        true_positives: 7,
        false_positives: 5,
        true_negatives: 13,
        false_negatives: 1,
      },
      {
        condition: 'Jaundice',
        sensitivity: 0.85,
        specificity: 0.781,
        precision: 0.714,
        recall: 0.85,
        f1_score: 0.776,
        threshold: 0.25,
        true_positives: 8,
        false_positives: 2,
        true_negatives: 10,
        false_negatives: 0,
      },
      {
        condition: 'Neurologic',
        sensitivity: 0.9,
        specificity: 0.85,
        precision: 0.75,
        recall: 0.9,
        f1_score: 0.818,
        threshold: 0.15,
        true_positives: 9,
        false_positives: 3,
        true_negatives: 17,
        false_negatives: 1,
      },
    ],
    latency: {
      mean_latency_ms: 2450,
      median_latency_ms: 2300,
      p95_latency_ms: 3200,
      max_latency_ms: 3500,
    },
  };
};

