import { useState, useRef, useCallback, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Camera, ArrowLeft, RefreshCw, Check, AlertCircle, Eye } from 'lucide-react';
import { useTranslation } from '@/contexts/TranslationContext';

interface EyeCaptureScreenProps {
  onCapture: (imageData: string) => void;
  onBack: () => void;
}

export const EyeCaptureScreen = ({ onCapture, onBack }: EyeCaptureScreenProps) => {
  const { t } = useTranslation();
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [capturedImage, setCapturedImage] = useState<string | null>(null);
  const [isCapturing, setIsCapturing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  // Effect to handle video element when stream changes
  useEffect(() => {
    if (videoRef.current && stream) {
      videoRef.current.srcObject = stream;
      videoRef.current.play().catch(err => {
        console.error('Error playing video:', err);
        setError('Failed to start camera feed.');
      });
    }
    
    // Cleanup function
    return () => {
      if (videoRef.current) {
        videoRef.current.srcObject = null;
      }
    };
  }, [stream]);

  const startCamera = useCallback(async () => {
    try {
      setError(null);
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 720 } },
        audio: false,
      });
      setStream(mediaStream);
      setIsCapturing(true);
    } catch (err) {
      setError('Camera access denied. Please enable camera permissions.');
      console.error('Camera error:', err);
      setIsCapturing(false);
    }
  }, []);

  const stopCamera = useCallback(() => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
    }
    setIsCapturing(false);
  }, [stream]);

  const capturePhoto = useCallback(() => {
    if (videoRef.current && canvasRef.current) {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      if (ctx) {
        ctx.translate(canvas.width, 0);
        ctx.scale(-1, 1);
        ctx.drawImage(video, 0, 0);
        const imageData = canvas.toDataURL('image/jpeg', 0.9);
        setCapturedImage(imageData);
        stopCamera();
      }
    }
  }, [stopCamera]);

  const retake = useCallback(() => {
    setCapturedImage(null);
    startCamera();
  }, [startCamera]);

  const confirmPhoto = useCallback(() => {
    if (capturedImage) {
      onCapture(capturedImage);
    }
  }, [capturedImage, onCapture]);

  return (
    <div className="min-h-screen bg-background flex flex-col">
      {/* Header */}
      <header className="px-4 py-3 flex items-center gap-3 border-b border-border bg-card">
        <Button variant="ghost" size="icon" onClick={onBack} className="flex-shrink-0">
          <ArrowLeft className="w-5 h-5" />
        </Button>
        <div className="flex-1">
          <h1 className="text-lg font-semibold text-foreground">Eye Close-up</h1>
          <p className="text-xs text-muted-foreground">Step 2 of 2</p>
        </div>
        <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center">
          <span className="text-sm font-bold text-primary-foreground">2</span>
        </div>
      </header>

      {/* Camera/Preview Area */}
      <div className="flex-1 flex flex-col">
        <div className="relative flex-1 bg-foreground/5">
          {!isCapturing && !capturedImage && (
            <div className="absolute inset-0 flex flex-col items-center justify-center p-6">
              <div className="w-24 h-24 rounded-full bg-primary/10 flex items-center justify-center mb-6">
                <Eye className="w-12 h-12 text-primary" />
              </div>
              <h2 className="text-xl font-semibold text-gray-900 mb-2 text-center">
                {t('capture.eye.title')}
              </h2>
              <p className="text-gray-700 text-center mb-6 max-w-xs">
                {t('capture.eye.instruction')}
              </p>
              <Button onClick={startCamera} size="lg" className="gradient-primary border-none text-white">
                <Camera className="w-5 h-5 mr-2" />
                {t('capture.open_camera')}
              </Button>
              {error && (
                <p className="mt-4 text-sm text-destructive text-center">{error}</p>
              )}
            </div>
          )}

          {isCapturing && (
            <>
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                className="absolute inset-0 w-full h-full object-cover"
                style={{ transform: 'scaleX(-1)' }}
              />
              {/* Eye Overlay Guide */}
              <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                <div className="relative">
                  <div className="w-72 h-48 rounded-3xl border-4 border-primary/70 bg-transparent" />
                  <div className="absolute -top-8 left-1/2 -translate-x-1/2 px-4 py-2 rounded-full bg-primary text-primary-foreground text-sm font-medium whitespace-nowrap">
                    Position eye area here
                  </div>
                  {/* Scanning line effect */}
                  <div className="absolute inset-0 overflow-hidden rounded-3xl">
                    <div className="h-1 bg-primary/50 animate-scan" />
                  </div>
                </div>
              </div>
            </>
          )}

          {capturedImage && (
            <img 
              src={capturedImage} 
              alt="Captured eye" 
              className="absolute inset-0 w-full h-full object-cover"
            />
          )}
        </div>

        {/* Instructions Card */}
        <Card className="mx-4 my-4 p-4 border-2 border-destructive/20 bg-destructive/5">
          <div className="flex gap-3">
            <div className="w-10 h-10 rounded-lg bg-destructive/10 flex items-center justify-center flex-shrink-0">
              <AlertCircle className="w-5 h-5 text-destructive" />
            </div>
            <div className="text-sm">
              <p className="font-semibold text-gray-900 mb-2">{t('capture.important')}</p>
              <ol className="text-gray-700 space-y-1.5 list-decimal list-inside">
                <li>{t('capture.eye.step1')}</li>
                <li>{t('capture.eye.step2')}</li>
                <li>{t('capture.eye.step3')}</li>
                <li>{t('capture.eye.step4')}</li>
              </ol>
            </div>
          </div>
        </Card>

        {/* Action Buttons */}
        <div className="px-4 pb-6 space-y-3">
          {isCapturing && (
            <Button 
              onClick={capturePhoto}
              size="lg"
              className="w-full h-14 text-lg font-semibold gradient-primary border-none shadow-glow"
            >
              <Camera className="w-5 h-5 mr-2" />
              {t('capture.capture')}
            </Button>
          )}

          {capturedImage && (
            <div className="flex gap-3">
              <Button 
                onClick={retake}
                variant="outline"
                size="lg"
                className="flex-1 h-14 text-gray-900"
              >
                <RefreshCw className="w-5 h-5 mr-2" />
                {t('capture.retake')}
              </Button>
              <Button 
                onClick={confirmPhoto}
                size="lg"
                className="flex-1 h-14 gradient-primary border-none text-white"
              >
                <Check className="w-5 h-5 mr-2" />
                {t('capture.use_photo')}
              </Button>
            </div>
          )}
        </div>
      </div>

      <canvas ref={canvasRef} className="hidden" />
    </div>
  );
};
