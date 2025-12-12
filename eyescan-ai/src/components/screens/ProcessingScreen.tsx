import { Activity, Eye, Brain, FileSearch } from 'lucide-react';
import { useTranslation } from '@/contexts/TranslationContext';

export const ProcessingScreen = () => {
  const { t } = useTranslation();
  
  return (
    <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6">
      {/* Animated Processing Indicator */}
      <div className="relative mb-8">
        <div className="w-32 h-32 rounded-full border-4 border-primary/20 flex items-center justify-center">
          <div className="w-24 h-24 rounded-full border-4 border-primary/40 flex items-center justify-center animate-pulse">
            <div className="w-16 h-16 rounded-full gradient-primary flex items-center justify-center shadow-glow">
              <Activity className="w-8 h-8 text-white animate-pulse" />
            </div>
          </div>
        </div>
        
        {/* Rotating ring */}
        <div className="absolute inset-0 rounded-full border-4 border-transparent border-t-primary animate-spin" style={{ animationDuration: '1.5s' }} />
      </div>

      <h1 className="text-2xl font-bold text-gray-900 mb-2 text-center">
        {t('processing.title')}
      </h1>
      <p className="text-gray-700 text-center mb-10 max-w-xs">
        {t('processing.subtitle')}
      </p>

      {/* Processing Steps */}
      <div className="w-full max-w-sm space-y-4">
        <ProcessingStep 
          icon={<Eye className="w-5 h-5" />}
          label={t('processing.step1')}
          isActive={true}
        />
        <ProcessingStep 
          icon={<FileSearch className="w-5 h-5" />}
          label={t('processing.step2')}
          isActive={true}
        />
        <ProcessingStep 
          icon={<Brain className="w-5 h-5" />}
          label={t('processing.step3')}
          isActive={true}
        />
      </div>

      {/* Disclaimer */}
      <div className="absolute bottom-6 left-6 right-6">
        <p className="text-xs text-gray-600 text-center">
          {t('processing.time')}
        </p>
      </div>
    </div>
  );
};

const ProcessingStep = ({ 
  icon, 
  label, 
  isActive 
}: { 
  icon: React.ReactNode; 
  label: string; 
  isActive: boolean;
}) => {
  return (
    <div className={`flex items-center gap-4 p-4 rounded-xl transition-all ${
      isActive ? 'bg-primary/10 border border-primary/20' : 'bg-muted'
    }`}>
      <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${
        isActive ? 'bg-primary text-primary-foreground' : 'bg-muted-foreground/20 text-muted-foreground'
      }`}>
        {icon}
      </div>
      <span className={`font-medium ${isActive ? 'text-gray-900' : 'text-gray-600'}`}>
        {label}
      </span>
      {isActive && (
        <div className="ml-auto flex gap-1">
          <div className="w-2 h-2 rounded-full bg-primary animate-bounce" style={{ animationDelay: '0ms' }} />
          <div className="w-2 h-2 rounded-full bg-primary animate-bounce" style={{ animationDelay: '150ms' }} />
          <div className="w-2 h-2 rounded-full bg-primary animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
      )}
    </div>
  );
};
