import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Eye, Camera, Shield, ArrowRight, Heart, Activity, TestTube } from 'lucide-react';
import { LanguageToggle } from '@/components/ui/LanguageToggle';
import { useTranslation } from '@/contexts/TranslationContext';

interface IntroScreenProps {
  onStart: () => void;
  onTestMode?: () => void;
}

export const IntroScreen = ({ onStart, onTestMode }: IntroScreenProps) => {
  const { t } = useTranslation();
  
  return (
    <div className="min-h-screen gradient-hero">
      {/* Header */}
      <header className="px-6 py-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-xl gradient-primary flex items-center justify-center shadow-glow">
              <Heart className="w-6 h-6 text-primary-foreground" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{t('app.name')}</h1>
              <p className="text-sm text-gray-600">{t('app.tagline')}</p>
            </div>
          </div>
          <div className="flex gap-2">
            <LanguageToggle />
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="px-6 py-8 max-w-2xl mx-auto">
        {/* Hero Section - Larger text for older users */}
        <div className="text-center mb-6">
          <div className="inline-flex items-center gap-2 px-5 py-3 rounded-full bg-accent text-accent-foreground text-base font-medium mb-8">
            <Activity className="w-5 h-5" />
            {t('intro.badge')}
          </div>
          
          <h2 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6 leading-tight">
            {t('intro.title')}
          </h2>
          
          <p className="text-gray-700 text-xl md:text-2xl leading-relaxed mb-8">
            {t('intro.subtitle')}
          </p>
          
          {/* CTA Buttons - Moved below title */}
          <div className="space-y-4 mb-8">
            <Button 
              onClick={onStart}
              size="lg"
              className="w-full h-16 text-xl font-semibold gradient-primary border-none shadow-glow hover:opacity-90 transition-opacity text-white"
            >
              <Camera className="w-6 h-6 mr-3" />
              {t('intro.start')}
              <ArrowRight className="w-6 h-6 ml-3" />
            </Button>
            
            {onTestMode && (
              <Button 
                onClick={onTestMode}
                size="lg"
                variant="outline"
                className="w-full h-16 text-xl font-semibold border-2 hover:bg-accent transition-colors text-gray-900"
              >
                <TestTube className="w-6 h-6 mr-3" />
                {t('intro.test')}
              </Button>
            )}
          </div>
        </div>

        {/* Feature Cards - Larger for older users */}
        <div className="space-y-5 mb-12">
          <Card className="p-6 border-none shadow-card bg-card">
            <div className="flex gap-5">
              <div className="w-16 h-16 rounded-xl bg-primary/10 flex items-center justify-center flex-shrink-0">
                <Camera className="w-8 h-8 text-primary" />
              </div>
              <div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">{t('intro.face.title')}</h3>
                <p className="text-base text-gray-700 leading-relaxed">
                  {t('intro.face.description')}
                </p>
              </div>
            </div>
          </Card>

          <Card className="p-6 border-none shadow-card bg-card">
            <div className="flex gap-5">
              <div className="w-16 h-16 rounded-xl bg-primary/10 flex items-center justify-center flex-shrink-0">
                <Eye className="w-8 h-8 text-primary" />
              </div>
              <div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">{t('intro.eye.title')}</h3>
                <p className="text-base text-gray-700 leading-relaxed">
                  {t('intro.eye.description')}
                </p>
              </div>
            </div>
          </Card>

          <Card className="p-6 border-none shadow-card bg-card">
            <div className="flex gap-5">
              <div className="w-16 h-16 rounded-xl bg-primary/10 flex items-center justify-center flex-shrink-0">
                <Shield className="w-8 h-8 text-primary" />
              </div>
              <div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">{t('intro.secure.title')}</h3>
                <p className="text-base text-gray-700 leading-relaxed">
                  {t('intro.secure.description')}
                </p>
              </div>
            </div>
          </Card>
        </div>

        {/* Disclaimer - Larger text */}
        <div className="mt-8 p-5 rounded-xl bg-gray-100 border border-gray-300">
          <p className="text-sm text-gray-800 text-center leading-relaxed">
            <strong>{t('intro.disclaimer.title')}</strong> {t('intro.disclaimer.text')}
          </p>
        </div>
      </main>

      {/* Conditions We Screen For - Updated list */}
      <section className="px-6 pb-10">
        <div className="max-w-2xl mx-auto">
          <h3 className="text-lg font-semibold text-gray-700 mb-6 text-center uppercase tracking-wide">
            {t('intro.conditions')}
          </h3>
          <div className="flex flex-wrap justify-center gap-3">
            {[
              { key: 'anemia', label: t('conditions.anemia') },
              { key: 'jaundice', label: t('conditions.jaundice') },
              { key: 'copd', label: t('conditions.copd') },
              { key: 'heart_failure', label: t('conditions.heart_failure') },
            ].map((condition) => (
              <span 
                key={condition.key}
                className="px-5 py-3 rounded-full bg-white border-2 border-gray-300 text-base font-medium text-gray-900"
              >
                {condition.label}
              </span>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
};
