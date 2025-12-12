import { Volume2, VolumeX } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useState, useEffect } from 'react';
import { ScreeningResult } from '@/types/screening';
import { useTranslation, Language } from '@/contexts/TranslationContext';

interface TextToSpeechProps {
  result: ScreeningResult;
}

// Language to speech language code mapping
const langToSpeechLang: Record<Language, string> = {
  'en': 'en-US',
  'hi': 'hi-IN',
  'ta': 'ta-IN',
  'te': 'te-IN',
  'bn': 'bn-IN',
};

export const TextToSpeech = ({ result }: TextToSpeechProps) => {
  const { t, language } = useTranslation();
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [synth, setSynth] = useState<SpeechSynthesis | null>(null);

  useEffect(() => {
    if ('speechSynthesis' in window) {
      setSynth(window.speechSynthesis);
    }
  }, []);

  const speak = () => {
    if (!synth) {
      alert('Text-to-speech is not supported in your browser.');
      return;
    }

    // Stop any ongoing speech
    synth.cancel();

    // Build the text to speak using translations
    let text = `${t('results.title')}. `;
    
    text += `${t('results.triage')}: ${t(`results.${result.triage.level.toLowerCase()}`)}. `;
    text += `${result.triage.rationale}. `;

    if (result.predictions.length > 0) {
      text += `${t('results.findings')}: `;
      result.predictions.forEach((pred, index) => {
        text += `${pred.condition}. `;
        text += `${pred.explanation}. `;
        if (pred.recommended_next_steps.length > 0) {
          text += `${pred.recommended_next_steps.join('. ')}. `;
        }
      });
    } else {
      text += `${t('results.continue_monitoring')} `;
    }

    // Clinical indices
    text += `${t('results.clinical_indices')}: `;
    text += `CPI: ${result.indices.CPI.toFixed(2)}. `;
    text += `SYI: ${result.indices.SYI.toFixed(2)}. `;
    text += `Asymmetry: ${result.indices.facial_asymmetry_score.toFixed(2)}. `;

    text += `${t('results.remember')} `;

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = langToSpeechLang[language] || 'en-US';
    utterance.rate = 0.9; // Slightly slower for older users
    utterance.pitch = 1;
    utterance.volume = 1;

    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);

    synth.speak(utterance);
  };

  const stop = () => {
    if (synth) {
      synth.cancel();
      setIsSpeaking(false);
    }
  };

  if (!synth) {
    return null;
  }

  return (
    <Button
      variant="outline"
      size="sm"
      onClick={isSpeaking ? stop : speak}
      className="gap-2"
    >
      {isSpeaking ? (
        <>
          <VolumeX className="h-4 w-4" />
          {t('results.stop')}
        </>
      ) : (
        <>
          <Volume2 className="h-4 w-4" />
          {t('results.speak')}
        </>
      )}
    </Button>
  );
};

