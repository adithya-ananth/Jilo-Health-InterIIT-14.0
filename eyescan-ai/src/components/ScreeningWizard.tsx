import { useState } from 'react';
import { CaptureState, ScreeningResult } from '@/types/screening';
import { analyzeImages } from '@/lib/clinicalAnalysis';
import { useToast } from '@/hooks/use-toast';
import { IntroScreen } from './screens/IntroScreen';
import { FaceCaptureScreen } from './screens/FaceCaptureScreen';
import { EyeCaptureScreen } from './screens/EyeCaptureScreen';
import { ProcessingScreen } from './screens/ProcessingScreen';
import { ResultsScreen } from './screens/ResultsScreen';

export const ScreeningWizard = () => {
  const { toast } = useToast();
  const [captureState, setCaptureState] = useState<CaptureState>({
    step: 'intro',
    faceImage: null,
    eyeImage: null,
  });
  
  const [result, setResult] = useState<ScreeningResult | null>(null);

  const handleStart = () => {
    setCaptureState(prev => ({ ...prev, step: 'face' }));
  };

  const handleTestMode = async () => {
    try {
      setCaptureState(prev => ({ ...prev, step: 'processing' }));
      
      // Load sample images - try multiple paths
      let faceResponse: Response | null = null;
      let eyeResponse: Response | null = null;
      
      // Try different paths (sample images should be in public/sample/)
      const paths = [
        '/sample/face.png',
        '/jilo/sample/face.png',
      ];
      
      for (const path of paths) {
        try {
          faceResponse = await fetch(path);
          if (faceResponse.ok) break;
        } catch (e) {
          continue;
        }
      }
      
      for (const path of paths) {
        try {
          eyeResponse = await fetch(path.replace('face.png', 'eye.png'));
          if (eyeResponse.ok) break;
        } catch (e) {
          continue;
        }
      }

      // Fallback: Use backend API to load sample images
      if (!faceResponse?.ok || !eyeResponse?.ok) {
        const API = import.meta.env.VITE_API_URL || import.meta.env.VITE_BACKEND_URL || 'http://localhost:8002';
        try {
          // Try loading via backend
          const backendFaceResponse = await fetch(`${API}/sample/face.png`);
          const backendEyeResponse = await fetch(`${API}/sample/eye.png`);
          
          if (backendFaceResponse.ok && backendEyeResponse.ok) {
            faceResponse = backendFaceResponse;
            eyeResponse = backendEyeResponse;
          } else {
            throw new Error('Sample images not found');
          }
        } catch (e) {
          // Last resort: Import images directly
          const faceModule = await import('../../jilo/sample/face.png?url');
          const eyeModule = await import('../../jilo/sample/eye.png?url');
          
          faceResponse = await fetch(faceModule.default);
          eyeResponse = await fetch(eyeModule.default);
        }
      }

      if (!faceResponse.ok || !eyeResponse.ok) {
        throw new Error('Failed to load sample images');
      }

      const faceBlob = await faceResponse.blob();
      const eyeBlob = await eyeResponse.blob();

      // Convert to base64
      const faceBase64 = await new Promise<string>((resolve, reject) => {
        const reader = new FileReader();
        reader.onloadend = () => resolve(reader.result as string);
        reader.onerror = reject;
        reader.readAsDataURL(faceBlob);
      });

      const eyeBase64 = await new Promise<string>((resolve, reject) => {
        const reader = new FileReader();
        reader.onloadend = () => resolve(reader.result as string);
        reader.onerror = reject;
        reader.readAsDataURL(eyeBlob);
      });

      // Analyze images
      const useAdvanced = import.meta.env.VITE_USE_ADVANCED_INFERENCE === 'true';
      const analysisResult = await analyzeImages(
        faceBase64,
        eyeBase64,
        useAdvanced
      );
      setResult(analysisResult);
      setCaptureState(prev => ({ ...prev, step: 'results' }));
    } catch (error) {
      console.error('Test mode failed:', error);
      toast({
        title: "Test Mode Failed",
        description: error instanceof Error ? error.message : "Unable to load sample images. Please try camera mode instead.",
        variant: "destructive",
      });
      setCaptureState(prev => ({ ...prev, step: 'intro' }));
    }
  };

  const handleFaceCapture = (imageData: string) => {
    setCaptureState(prev => ({ ...prev, faceImage: imageData, step: 'eye' }));
  };

  const handleEyeCapture = async (imageData: string) => {
    setCaptureState(prev => ({ ...prev, eyeImage: imageData, step: 'processing' }));
    
    try {
      // Use basic analysis by default (more reliable)
      // Set VITE_USE_ADVANCED_INFERENCE=true to enable Jilo pipeline
      const useAdvanced = import.meta.env.VITE_USE_ADVANCED_INFERENCE === 'true';
      const analysisResult = await analyzeImages(
        captureState.faceImage, 
        imageData,
        useAdvanced
      );
      setResult(analysisResult);
      
      // Show toast for errors detected during analysis
      if (analysisResult.qc.issues.length > 0 && !analysisResult.qc.face_ok && !analysisResult.qc.eye_ok) {
        toast({
          title: "Analysis Issue",
          description: analysisResult.qc.issues[0],
          variant: "destructive",
        });
      }
      
      setCaptureState(prev => ({ ...prev, step: 'results' }));
    } catch (error) {
      console.error('Screening failed:', error);
      toast({
        title: "Screening Failed",
        description: "Unable to complete analysis. Please try again.",
        variant: "destructive",
      });
      // Go back to intro on error
      setCaptureState(prev => ({ ...prev, step: 'intro' }));
    }
  };

  const handleRestart = () => {
    setCaptureState({
      step: 'intro',
      faceImage: null,
      eyeImage: null,
    });
    setResult(null);
  };

  const handleBack = () => {
    if (captureState.step === 'eye') {
      setCaptureState(prev => ({ ...prev, step: 'face', eyeImage: null }));
    } else if (captureState.step === 'face') {
      setCaptureState(prev => ({ ...prev, step: 'intro', faceImage: null }));
    }
  };

  return (
    <div className="min-h-screen bg-background">
      {captureState.step === 'intro' && (
        <IntroScreen onStart={handleStart} onTestMode={handleTestMode} />
      )}
      
      {captureState.step === 'face' && (
        <FaceCaptureScreen 
          onCapture={handleFaceCapture}
          onBack={handleBack}
        />
      )}
      
      {captureState.step === 'eye' && (
        <EyeCaptureScreen 
          onCapture={handleEyeCapture}
          onBack={handleBack}
        />
      )}
      
      {captureState.step === 'processing' && (
        <ProcessingScreen />
      )}
      
      {captureState.step === 'results' && result && (
        <ResultsScreen 
          result={result}
          onRestart={handleRestart}
        />
      )}
    </div>
  );
};
