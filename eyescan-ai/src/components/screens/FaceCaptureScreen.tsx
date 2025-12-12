import { useState, useRef, useCallback, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Camera, ArrowLeft, RefreshCw, Check, Lightbulb, User } from 'lucide-react';
import { useTranslation } from '@/contexts/TranslationContext';

interface FaceCaptureScreenProps {
  onCapture: (imageData: string) => void;
  onBack: () => void;
}

export const FaceCaptureScreen = ({ onCapture, onBack }: FaceCaptureScreenProps) => {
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
        // Flip horizontally for selfie camera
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
          <h1 className="text-lg font-semibold text-foreground">Face Photo</h1>
          <p className="text-xs text-muted-foreground">Step 1 of 2</p>
        </div>
        <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
          <span className="text-sm font-bold text-primary">1</span>
        </div>
      </header>

      {/* Camera/Preview Area */}
      <div className="flex-1 flex flex-col">
        <div className="relative flex-1 bg-foreground/5">
          {!isCapturing && !capturedImage && (
            <div className="absolute inset-0 flex flex-col items-center justify-center p-6">
              <div className="w-24 h-24 rounded-full bg-primary/10 flex items-center justify-center mb-6">
                <User className="w-12 h-12 text-primary" />
              </div>
              <h2 className="text-xl font-semibold text-gray-900 mb-2 text-center">
                {t('capture.face.title')}
              </h2>
              <p className="text-gray-700 text-center mb-6 max-w-xs">
                {t('capture.face.instruction')}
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
              {/* Face Overlay Guide */}
              <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                <div className="relative">
                  <div className="w-64 h-80 rounded-[50%] border-4 border-primary/70 bg-transparent" />
                  <div className="absolute -top-8 left-1/2 -translate-x-1/2 px-4 py-2 rounded-full bg-primary text-white text-sm font-medium whitespace-nowrap">
                    {t('capture.center_face')}
                  </div>
                </div>
              </div>
            </>
          )}

          {capturedImage && (
            <img 
              src={capturedImage} 
              alt="Captured face" 
              className="absolute inset-0 w-full h-full object-cover"
            />
          )}
        </div>

        {/* Instructions */}
        <Card className="mx-4 my-4 p-4 border-none shadow-card bg-card">
          <div className="flex gap-3">
            <div className="w-10 h-10 rounded-lg bg-warning/10 flex items-center justify-center flex-shrink-0">
              <Lightbulb className="w-5 h-5 text-warning" />
            </div>
            <div className="text-sm">
              <p className="font-medium text-gray-900 mb-1">{t('capture.tips')}</p>
              <ul className="text-gray-700 space-y-1">
                <li>• {t('capture.tip1')}</li>
                <li>• {t('capture.tip2')}</li>
                <li>• {t('capture.tip3')}</li>
                <li>• {t('capture.tip4')}</li>
              </ul>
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
