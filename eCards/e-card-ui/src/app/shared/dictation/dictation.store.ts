import { Injectable, signal } from '@angular/core';

// The Web Speech API isn't in TypeScript's DOM types yet; this is the part used.
interface SpeechResult {
  readonly isFinal: boolean;
  readonly 0: { readonly transcript: string };
}
interface SpeechEvent {
  readonly resultIndex: number;
  readonly results: ArrayLike<SpeechResult>;
}
interface SpeechRecognitionLike {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((event: SpeechEvent) => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start(): void;
  stop(): void;
  abort(): void;
}
type SpeechRecognitionCtor = new () => SpeechRecognitionLike;

function recognitionClass(): SpeechRecognitionCtor | null {
  const w = window as unknown as {
    SpeechRecognition?: SpeechRecognitionCtor;
    webkitSpeechRecognition?: SpeechRecognitionCtor;
  };
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null;
}

/** Why dictation stopped, as a translation key under `dictation.`. */
export type DictationProblem = 'notAllowed' | 'noSpeech' | 'failed';

/**
 * Speech to text with the browser's own recognition (Chrome, Edge, Safari).
 * One field listens at a time: starting another stops the first.
 */
@Injectable({ providedIn: 'root' })
export class DictationStore {
  readonly supported = recognitionClass() !== null;

  /** The field that is listening, or null. */
  readonly active = signal<string | null>(null);
  /** What is being heard but not settled yet, shown live under the field. */
  readonly interim = signal('');
  readonly problem = signal<{ field: string; reason: DictationProblem } | null>(null);

  private recognition: SpeechRecognitionLike | null = null;

  /**
   * Listens in `language` (en-GB, pt-BR, el-GR) and calls `onText` with each
   * settled phrase until `stop()`, another field starts, or the browser stops
   * after a silence.
   */
  start(field: string, language: string, onText: (text: string) => void): void {
    const Recognition = recognitionClass();
    if (!Recognition) return;
    this.stop();
    const recognition = new Recognition();
    recognition.lang = language;
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.onresult = (event) => {
      let interim = '';
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const result = event.results[i];
        if (result.isFinal) onText(result[0].transcript);
        else interim += result[0].transcript;
      }
      if (this.recognition === recognition) this.interim.set(interim);
    };
    recognition.onerror = (event) => {
      if (event.error === 'aborted') return;
      const reason: DictationProblem =
        event.error === 'not-allowed' || event.error === 'service-not-allowed'
          ? 'notAllowed'
          : event.error === 'no-speech'
            ? 'noSpeech'
            : 'failed';
      this.problem.set({ field, reason });
      // Show the problem straight away, not after the browser's own "end".
      if (this.recognition === recognition) {
        this.recognition = null;
        this.active.set(null);
        this.interim.set('');
      }
    };
    recognition.onend = () => {
      if (this.recognition !== recognition) return;
      this.recognition = null;
      this.active.set(null);
      this.interim.set('');
    };
    this.recognition = recognition;
    this.problem.set(null);
    this.interim.set('');
    this.active.set(field);
    try {
      recognition.start();
    } catch {
      this.recognition = null;
      this.active.set(null);
      this.problem.set({ field, reason: 'failed' });
    }
  }

  /** Stops listening; anything already heard has been delivered. */
  stop(): void {
    const recognition = this.recognition;
    this.recognition = null;
    this.active.set(null);
    this.interim.set('');
    recognition?.stop();
  }

  toggle(field: string, language: string, onText: (text: string) => void): void {
    if (this.active() === field) this.stop();
    else this.start(field, language, onText);
  }
}
