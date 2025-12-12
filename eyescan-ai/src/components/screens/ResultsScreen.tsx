import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { 
  RefreshCw, 
  AlertTriangle, 
  CheckCircle2, 
  AlertCircle,
  ChevronDown,
  ChevronUp,
  Stethoscope,
  FileText,
  Share2,
  Download,
  Info,
  MapPin,
  Phone,
  Navigation,
  BarChart3,
  Loader2,
  Image as ImageIcon,
  Eye,
  User
} from 'lucide-react';
import { ScreeningResult, Prediction, TriageLevel } from '@/types/screening';
import { getTriageColor } from '@/lib/clinicalAnalysis';
import { fetchValidationReport, ValidationReport } from '@/lib/validationReport';
import { findNearbyHospitals, getUserLocation, Hospital, getDirectionsUrl } from '@/lib/hospitalFinder';
import { LanguageToggle } from '@/components/ui/LanguageToggle';
import { TextToSpeech } from '@/components/ui/TextToSpeech';
import { useTranslation } from '@/contexts/TranslationContext';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';

interface ResultsScreenProps {
  result: ScreeningResult;
  onRestart: () => void;
}

export const ResultsScreen = ({ result, onRestart }: ResultsScreenProps) => {
  const { t } = useTranslation();
  const [expandedPrediction, setExpandedPrediction] = useState<number | null>(
    result.predictions.length > 0 ? 0 : null
  );
  const [validationReport, setValidationReport] = useState<ValidationReport | null>(null);
  const [hospitals, setHospitals] = useState<Hospital[]>([]);
  const [loadingHospitals, setLoadingHospitals] = useState(false);
  const [hospitalError, setHospitalError] = useState<string | null>(null);
  const [userLocation, setUserLocation] = useState<{ lat: number; lng: number } | null>(null);

  const triageColorClass = getTriageColorClass(result.triage.level);
  const triageIcon = getTriageIcon(result.triage.level);
  
  // Filter predictions to show only the 4 main conditions
  const mainConditions = ['Anemia', 'Jaundice', 'COPD', 'Heart Failure'];
  const filteredPredictions = result.predictions.filter(p => 
    mainConditions.some(cond => p.condition.toLowerCase().includes(cond.toLowerCase()))
  );

  // Load validation report
  useEffect(() => {
    fetchValidationReport().then(setValidationReport).catch(console.error);
  }, []);

  // Load hospitals when component mounts (only for Urgent/Emergency cases)
  useEffect(() => {
    if (result.triage.level === 'Urgent' || result.triage.level === 'Emergency') {
      loadHospitals();
    }
  }, [result.triage.level]);

  const loadHospitals = async () => {
    setLoadingHospitals(true);
    setHospitalError(null);
    try {
      const location = await getUserLocation();
      setUserLocation(location);
      const nearbyHospitals = await findNearbyHospitals(location);
      setHospitals(nearbyHospitals);
    } catch (error) {
      console.error('Error loading hospitals:', error);
      setHospitalError(error instanceof Error ? error.message : 'Failed to load hospitals');
    } finally {
      setLoadingHospitals(false);
    }
  };

  return (
    <div className="min-h-screen bg-background pb-24">
      {/* Header */}
      <header className="sticky top-0 z-10 px-4 py-4 border-b border-border bg-card">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{t('results.title')}</h1>
            <p className="text-sm text-gray-600">
              ID: {result.request_id}
            </p>
          </div>
          <div className="flex gap-2 items-center">
            <TextToSpeech result={result} />
            <LanguageToggle />
            <Button variant="ghost" size="icon">
              <Share2 className="w-5 h-5" />
            </Button>
            <Button variant="ghost" size="icon">
              <Download className="w-5 h-5" />
            </Button>
          </div>
        </div>
      </header>

      <main className="px-4 py-6 space-y-6">
        {/* Triage Card */}
        <Card className={`p-6 border-2 ${triageColorClass.border} ${triageColorClass.bg}`}>
          <div className="flex items-start gap-4">
            <div className={`w-14 h-14 rounded-xl flex items-center justify-center ${triageColorClass.iconBg}`}>
              {triageIcon}
            </div>
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-1">
                <span className={`text-xs font-bold uppercase tracking-wide ${triageColorClass.label}`}>
                  {t(`results.${result.triage.level.toLowerCase()}`)}
                </span>
              </div>
              <p className="text-sm text-gray-900 leading-relaxed">
                {result.triage.rationale}
              </p>
            </div>
          </div>
        </Card>

        {/* Clinical Indices Summary */}
        <Card className="p-4 border-none shadow-card">
          <div className="flex items-center gap-2 mb-4">
            <FileText className="w-5 h-5 text-primary" />
            <h2 className="font-semibold text-gray-900">{t('results.clinical_indices')}</h2>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <IndexCard 
              label="Pallor Index" 
              value={result.indices.CPI} 
              threshold={0.3}
              description="Conjunctival pallor (anemia indicator)"
            />
            <IndexCard 
              label="Yellowness Index" 
              value={result.indices.SYI} 
              threshold={0.25}
              description="Scleral icterus (jaundice indicator)"
            />
            <IndexCard 
              label="Asymmetry Score" 
              value={result.indices.facial_asymmetry_score} 
              threshold={0.15}
              description="Facial symmetry (neurologic indicator)"
            />
            <IndexCard 
              label="Pallor Contrast" 
              value={result.indices.pallor_contrast} 
              threshold={0.2}
              description="Relative pallor measurement"
            />
          </div>
        </Card>

        {/* Predictions - Show main conditions */}
        {filteredPredictions.length > 0 ? (
          <div className="space-y-4">
            <div className="flex items-center gap-3">
              <Stethoscope className="w-6 h-6 text-primary" />
              <h2 className="text-xl font-bold text-gray-900">{t('results.findings')}</h2>
            </div>
            
            {/* Show which conditions detected */}
            <div className="p-4 bg-muted/50 rounded-lg mb-4">
              <p className="text-base font-semibold text-gray-900 mb-2">
                {t('results.conditions_detected')}
              </p>
              <div className="flex flex-wrap gap-2">
                {filteredPredictions.map((pred, idx) => (
                  <span 
                    key={idx}
                    className="px-4 py-2 rounded-full bg-primary/10 text-primary font-medium text-sm"
                  >
                    {pred.condition}
                  </span>
                ))}
              </div>
            </div>
            
            {filteredPredictions.map((prediction, index) => (
              <PredictionCard
                key={index}
                prediction={prediction}
                isExpanded={expandedPrediction === index}
                onToggle={() => setExpandedPrediction(expandedPrediction === index ? null : index)}
              />
            ))}
          </div>
        ) : (
          <Card className="p-8 border-none shadow-card text-center">
            <CheckCircle2 className="w-16 h-16 text-success mx-auto mb-4" />
            <h3 className="text-xl font-bold text-gray-900 mb-2">{t('results.no_findings')}</h3>
            <p className="text-base text-gray-700 leading-relaxed">
              {t('results.continue_monitoring')}
            </p>
          </Card>
        )}

        {/* Heatmaps Section */}
        {result.visuals?.heatmaps && Object.keys(result.visuals.heatmaps).length > 0 && (
          <Card className="p-4 border-none shadow-card">
            <div className="flex items-center gap-2 mb-4">
              <ImageIcon className="w-5 h-5 text-primary" />
              <h2 className="font-semibold text-foreground">Grad-CAM Heatmaps</h2>
            </div>
            <p className="text-sm text-muted-foreground mb-4">
              Visual explanations showing which regions the model focused on for each condition.
            </p>
            <div className="space-y-4">
              {Object.entries(result.visuals.heatmaps).map(([condition, modalities]) => (
                <div key={condition} className="space-y-2">
                  <h3 className="text-sm font-medium text-foreground capitalize">
                    {condition.replace(/_/g, ' ')}
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    {Object.entries(modalities).map(([modality, heatmapData]) => (
                      <div key={modality} className="space-y-1">
                        <div className="flex items-center gap-1 text-xs text-muted-foreground">
                          {modality === 'face' && <User className="w-3 h-3" />}
                          {modality === 'eye' && <Eye className="w-3 h-3" />}
                          {modality === 'pallor' && <FileText className="w-3 h-3" />}
                          <span className="capitalize">{modality}</span>
                        </div>
                        <img
                          src={heatmapData}
                          alt={`${condition} ${modality} heatmap`}
                          className="w-full rounded-lg border border-border"
                        />
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Attention Weights */}
        {result.visuals?.attention_weights && (
          <Card className="p-4 border-none shadow-card">
            <div className="flex items-center gap-2 mb-4">
              <BarChart3 className="w-5 h-5 text-primary" />
              <h2 className="font-semibold text-foreground">Modality Attention Weights</h2>
            </div>
            <p className="text-sm text-muted-foreground mb-3">
              Relative importance of each image type in the analysis:
            </p>
            <div className="space-y-2">
              {Object.entries(result.visuals.attention_weights).map(([modality, weight]) => (
                <div key={modality} className="space-y-1">
                  <div className="flex justify-between text-sm">
                    <span className="capitalize text-foreground">{modality}</span>
                    <span className="text-muted-foreground">{(weight * 100).toFixed(1)}%</span>
                  </div>
                  <div className="h-2 bg-muted rounded-full overflow-hidden">
                    <div
                      className="h-full bg-primary rounded-full"
                      style={{ width: `${weight * 100}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Regression Predictions */}
        {result.visuals?.regression_predictions && (
          <Card className="p-4 border-none shadow-card">
            <div className="flex items-center gap-2 mb-4">
              <FileText className="w-5 h-5 text-primary" />
              <h2 className="font-semibold text-foreground">Estimated Lab Values</h2>
            </div>
            <div className="grid grid-cols-2 gap-4">
              {result.visuals.regression_predictions.hemoglobin !== undefined && (
                <div className="p-3 bg-muted/50 rounded-lg">
                  <p className="text-xs text-muted-foreground mb-1">Hemoglobin</p>
                  <p className="text-lg font-bold text-foreground">
                    {result.visuals.regression_predictions.hemoglobin.toFixed(1)} g/dL
                  </p>
                </div>
              )}
              {result.visuals.regression_predictions.bilirubin !== undefined && (
                <div className="p-3 bg-muted/50 rounded-lg">
                  <p className="text-xs text-muted-foreground mb-1">Bilirubin</p>
                  <p className="text-lg font-bold text-foreground">
                    {result.visuals.regression_predictions.bilirubin.toFixed(2)} mg/dL
                  </p>
                </div>
              )}
            </div>
            <p className="text-xs text-muted-foreground mt-3">
              * These are model estimates only. Actual lab tests are required for confirmation.
            </p>
          </Card>
        )}

        {/* QC Status */}
        {result.qc.issues.length > 0 && (
          <Card className="p-4 border-warning/30 bg-warning/5">
            <div className="flex gap-3">
              <AlertCircle className="w-5 h-5 text-warning flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium text-foreground mb-1">Image Quality Notes</p>
                <ul className="text-sm text-muted-foreground space-y-1">
                  {result.qc.issues.map((issue, i) => (
                    <li key={i}>• {issue}</li>
                  ))}
                </ul>
              </div>
            </div>
          </Card>
        )}

        {/* Validation Report Section */}
        {validationReport && (
          <Card className="p-4 border-none shadow-card">
            <div className="flex items-center gap-2 mb-4">
              <BarChart3 className="w-5 h-5 text-primary" />
              <h2 className="font-semibold text-foreground">System Validation Metrics</h2>
            </div>
            <ValidationReportDisplay report={validationReport} />
          </Card>
        )}

        {/* Nearby Hospitals Section (only for Urgent/Emergency) */}
        {(result.triage.level === 'Urgent' || result.triage.level === 'Emergency') && (
          <Card className="p-4 border-none shadow-card">
            <div className="flex items-center gap-2 mb-4">
              <MapPin className="w-5 h-5 text-primary" />
              <h2 className="font-semibold text-foreground">Nearby Hospitals</h2>
            </div>
            {loadingHospitals ? (
              <div className="flex items-center justify-center py-8">
                <Loader2 className="w-6 h-6 animate-spin text-primary" />
                <span className="ml-2 text-sm text-muted-foreground">Finding nearby hospitals...</span>
              </div>
            ) : hospitalError ? (
              <div className="p-4 bg-warning/10 border border-warning/20 rounded-lg">
                <p className="text-sm text-warning mb-2">{hospitalError}</p>
                <Button onClick={loadHospitals} variant="outline" size="sm">
                  Try Again
                </Button>
              </div>
            ) : hospitals.length > 0 ? (
              <div className="space-y-3">
                {hospitals.map((hospital, index) => (
                  <HospitalCard
                    key={index}
                    hospital={hospital}
                    userLocation={userLocation}
                    index={index + 1}
                  />
                ))}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground text-center py-4">
                No hospitals found. Please enable location access and try again.
              </p>
            )}
          </Card>
        )}

        {/* Disclaimer */}
        <Card className="p-4 bg-muted/50 border-border">
          <div className="flex gap-3">
            <Info className="w-5 h-5 text-muted-foreground flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-medium text-foreground text-sm mb-1">Screening Disclaimer</p>
              <p className="text-xs text-muted-foreground leading-relaxed">
                This is a screening tool only. It is not a definitive diagnosis. 
                Follow the recommended next steps and consult a healthcare professional. 
                In emergencies, seek immediate medical care.
              </p>
            </div>
          </div>
        </Card>
      </main>

      {/* Fixed Bottom Action */}
      <div className="fixed bottom-0 left-0 right-0 p-4 bg-background border-t border-border">
        <Button 
          onClick={onRestart}
          size="lg"
          className="w-full h-14 gradient-primary border-none"
        >
          <RefreshCw className="w-5 h-5 mr-2" />
          Start New Screening
        </Button>
      </div>
    </div>
  );
};

// Index Card Component
const IndexCard = ({ 
  label, 
  value, 
  threshold,
  description 
}: { 
  label: string; 
  value: number; 
  threshold: number;
  description: string;
}) => {
  const isElevated = value >= threshold;
  
  return (
    <Dialog>
      <DialogTrigger asChild>
        <button className={`p-3 rounded-xl text-left transition-colors ${
          isElevated ? 'bg-destructive/10 border border-destructive/20' : 'bg-muted'
        }`}>
          <p className="text-xs text-muted-foreground mb-1">{label}</p>
          <p className={`text-xl font-bold ${isElevated ? 'text-destructive' : 'text-foreground'}`}>
            {value.toFixed(2)}
          </p>
          {isElevated && (
            <span className="text-xs text-destructive">Above threshold</span>
          )}
        </button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{label}</DialogTitle>
        </DialogHeader>
        <div className="space-y-4">
          <p className="text-muted-foreground">{description}</p>
          <div className="flex justify-between items-center p-3 bg-muted rounded-lg">
            <span className="text-sm">Your value:</span>
            <span className={`font-bold ${isElevated ? 'text-destructive' : 'text-foreground'}`}>
              {value.toFixed(3)}
            </span>
          </div>
          <div className="flex justify-between items-center p-3 bg-muted rounded-lg">
            <span className="text-sm">Threshold:</span>
            <span className="font-medium">{threshold}</span>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

// Prediction Card Component
const PredictionCard = ({ 
  prediction, 
  isExpanded,
  onToggle 
}: { 
  prediction: Prediction; 
  isExpanded: boolean;
  onToggle: () => void;
}) => {
  const riskLevel = prediction.risk_score >= 0.7 ? 'high' : 
                   prediction.risk_score >= 0.4 ? 'medium' : 'low';
  
  return (
    <Card className="border-none shadow-card overflow-hidden">
      <button
        onClick={onToggle}
        className="w-full p-4 flex items-center gap-3 text-left"
      >
        <div className={`w-3 h-3 rounded-full ${
          riskLevel === 'high' ? 'bg-destructive' : 
          riskLevel === 'medium' ? 'bg-warning' : 'bg-success'
        }`} />
        <div className="flex-1">
          <h3 className="font-semibold text-foreground">{prediction.condition}</h3>
          <p className="text-sm text-muted-foreground">
            Risk: {(prediction.risk_score * 100).toFixed(0)}% • 
            Confidence: {(prediction.confidence * 100).toFixed(0)}%
          </p>
        </div>
        {isExpanded ? (
          <ChevronUp className="w-5 h-5 text-muted-foreground" />
        ) : (
          <ChevronDown className="w-5 h-5 text-muted-foreground" />
        )}
      </button>
      
      {isExpanded && (
        <div className="px-4 pb-4 space-y-4">
          {/* Risk Bar */}
          <div>
            <div className="flex justify-between text-xs text-muted-foreground mb-1">
              <span>Risk Score</span>
              <span>{(prediction.risk_score * 100).toFixed(0)}%</span>
            </div>
            <div className="h-2 bg-muted rounded-full overflow-hidden">
              <div 
                className={`h-full rounded-full ${
                  riskLevel === 'high' ? 'bg-destructive' : 
                  riskLevel === 'medium' ? 'bg-warning' : 'bg-success'
                }`}
                style={{ width: `${prediction.risk_score * 100}%` }}
              />
            </div>
          </div>

          {/* Explanation */}
          <div className="p-3 bg-muted/50 rounded-lg">
            <p className="text-sm text-foreground leading-relaxed">
              {prediction.explanation}
            </p>
          </div>

          {/* Evidence ROIs */}
          <div>
            <p className="text-xs font-medium text-muted-foreground mb-2">Evidence Regions:</p>
            <div className="flex flex-wrap gap-2">
              {prediction.evidence_rois.map((roi, i) => (
                <span key={i} className="px-2 py-1 bg-primary/10 text-primary text-xs rounded-md">
                  {roi.replace(/_/g, ' ')}
                </span>
              ))}
            </div>
          </div>

          {/* Recommended Tests */}
          <div>
            <p className="text-xs font-medium text-muted-foreground mb-2">Recommended Next Steps:</p>
            <ul className="space-y-2">
              {prediction.recommended_next_steps.map((step, i) => (
                <li key={i} className="flex gap-2 text-sm">
                  <CheckCircle2 className="w-4 h-4 text-primary flex-shrink-0 mt-0.5" />
                  <span className="text-foreground">{step}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </Card>
  );
};

// Helper functions
const getTriageColorClass = (level: TriageLevel) => {
  switch (level) {
    case 'Emergency':
      return {
        bg: 'bg-destructive/10',
        border: 'border-destructive',
        iconBg: 'bg-destructive text-destructive-foreground',
        label: 'text-destructive',
      };
    case 'Urgent':
      return {
        bg: 'bg-warning/10',
        border: 'border-warning',
        iconBg: 'bg-warning text-warning-foreground',
        label: 'text-warning',
      };
    case 'Routine':
      return {
        bg: 'bg-success/10',
        border: 'border-success',
        iconBg: 'bg-success text-success-foreground',
        label: 'text-success',
      };
    default:
      return {
        bg: 'bg-muted',
        border: 'border-border',
        iconBg: 'bg-muted-foreground text-muted',
        label: 'text-muted-foreground',
      };
  }
};

const getTriageIcon = (level: TriageLevel) => {
  switch (level) {
    case 'Emergency':
      return <AlertTriangle className="w-7 h-7" />;
    case 'Urgent':
      return <AlertCircle className="w-7 h-7" />;
    case 'Routine':
      return <CheckCircle2 className="w-7 h-7" />;
    default:
      return <Info className="w-7 h-7" />;
  }
};

// Validation Report Display Component
const ValidationReportDisplay = ({ report }: { report: ValidationReport }) => {
  const [expanded, setExpanded] = useState(false);

  return (
    <div>
      <div className="flex items-center justify-between mb-3">
        <div>
          <p className="text-sm text-muted-foreground">
            Based on {report.total_samples} validation samples
          </p>
          <p className="text-xs text-muted-foreground">
            QC Pass Rate: {(report.qc_pass_rate * 100).toFixed(0)}% • 
            Avg Latency: {report.latency.mean_latency_ms.toFixed(0)}ms
          </p>
        </div>
        <Button
          variant="ghost"
          size="sm"
          onClick={() => setExpanded(!expanded)}
        >
          {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </Button>
      </div>

      {expanded && (
        <div className="space-y-4 mt-4 pt-4 border-t border-border">
          {report.metrics.map((metric, index) => (
            <div key={index} className="p-3 bg-muted/50 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold text-sm">{metric.condition}</h4>
                <span className={`text-xs px-2 py-1 rounded ${
                  metric.sensitivity >= 0.85 ? 'bg-success/20 text-success' : 'bg-warning/20 text-warning'
                }`}>
                  {metric.sensitivity >= 0.85 ? '✓' : '✗'} {(metric.sensitivity * 100).toFixed(0)}% Sensitivity
                </span>
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <span className="text-muted-foreground">Specificity:</span>
                  <span className="ml-1 font-medium">{(metric.specificity * 100).toFixed(1)}%</span>
                </div>
                <div>
                  <span className="text-muted-foreground">Precision:</span>
                  <span className="ml-1 font-medium">{(metric.precision * 100).toFixed(1)}%</span>
                </div>
                <div>
                  <span className="text-muted-foreground">F1 Score:</span>
                  <span className="ml-1 font-medium">{metric.f1_score.toFixed(3)}</span>
                </div>
                <div>
                  <span className="text-muted-foreground">Threshold:</span>
                  <span className="ml-1 font-medium">{metric.threshold}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

// Hospital Card Component
const HospitalCard = ({ 
  hospital, 
  userLocation,
  index 
}: { 
  hospital: Hospital; 
  userLocation: { lat: number; lng: number } | null;
  index: number;
}) => {
  const directionsUrl = userLocation ? getDirectionsUrl(hospital, userLocation) : '#';

  return (
    <Card className="p-4 border-none shadow-sm">
      <div className="flex items-start gap-3">
        <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
          <span className="text-sm font-bold text-primary">{index}</span>
        </div>
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-foreground mb-1">{hospital.name}</h3>
          <div className="space-y-1 text-sm text-muted-foreground">
            <div className="flex items-center gap-1">
              <MapPin className="w-3 h-3 flex-shrink-0" />
              <span className="truncate">{hospital.address}</span>
            </div>
            {hospital.phone && (
              <div className="flex items-center gap-1">
                <Phone className="w-3 h-3 flex-shrink-0" />
                <a href={`tel:${hospital.phone}`} className="hover:text-primary">
                  {hospital.phone}
                </a>
              </div>
            )}
            <div className="flex items-center gap-1">
              <Navigation className="w-3 h-3 flex-shrink-0" />
              <span>{hospital.distance} km away</span>
            </div>
          </div>
        </div>
        <Button
          variant="outline"
          size="sm"
          asChild
        >
          <a href={directionsUrl} target="_blank" rel="noopener noreferrer">
            <Navigation className="w-4 h-4 mr-1" />
            Directions
          </a>
        </Button>
      </div>
    </Card>
  );
};
