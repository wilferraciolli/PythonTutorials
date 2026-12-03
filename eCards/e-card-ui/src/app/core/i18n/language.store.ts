import { DOCUMENT, Injectable, computed, inject, signal } from '@angular/core';
import { TranslocoService } from '@jsverse/transloco';

const STORAGE_KEY = 'ecards.language';

/** The languages eCards speaks; the same values as the API's `Language`. */
export type AppLanguage = 'en-GB' | 'pt-BR' | 'el-GR';

export const DEFAULT_LANGUAGE: AppLanguage = 'en-GB';

/** For the language menu: each language named in itself. */
export const LANGUAGES: readonly { value: AppLanguage; label: string; short: string }[] = [
  { value: 'en-GB', label: 'English', short: 'EN' },
  { value: 'pt-BR', label: 'Português (Brasil)', short: 'PT' },
  { value: 'el-GR', label: 'Ελληνικά', short: 'ΕΛ' },
];

export function isAppLanguage(value: unknown): value is AppLanguage {
  return LANGUAGES.some((language) => language.value === value);
}

/**
 * The language for a browser setting: any Portuguese reads Brazilian
 * Portuguese, any Greek reads Greek, everything else English.
 */
export function languageFor(browserLanguage: string): AppLanguage {
  const base = browserLanguage.toLowerCase().split('-')[0];
  if (base === 'pt') return 'pt-BR';
  if (base === 'el') return 'el-GR';
  return 'en-GB';
}

/** The UI language: chosen in the header, remembered per browser, first guessed from the browser. */
@Injectable({ providedIn: 'root' })
export class LanguageStore {
  private readonly transloco = inject(TranslocoService);
  private readonly document = inject(DOCUMENT);
  private readonly state = signal<AppLanguage>(this.initial());

  readonly language = this.state.asReadonly();
  readonly current = computed(() => LANGUAGES.find((l) => l.value === this.state())!);

  constructor() {
    this.apply(this.state());
  }

  /** Switches the UI and remembers the choice. */
  set(language: AppLanguage): void {
    localStorage.setItem(STORAGE_KEY, language);
    this.use(language);
  }

  /**
   * Switches the UI without remembering it: the recipient's page shows a card
   * in the card's language, which shouldn't change the visitor's own choice.
   */
  use(language: AppLanguage): void {
    this.state.set(language);
    this.apply(language);
  }

  /** Goes back to the visitor's own language after `use()`. */
  restore(): void {
    this.use(this.initial());
  }

  /** Translates from TypeScript; reading it in a `computed` re-runs that on a switch. */
  t(key: string, params?: Record<string, unknown>): string {
    return this.transloco.translate(key, params, this.state());
  }

  /** Formats a date and time in the UI language and the visitor's time zone. */
  dateTime(value: string | null | undefined): string {
    if (!value) return '';
    return new Intl.DateTimeFormat(this.state(), { dateStyle: 'medium', timeStyle: 'short' }).format(
      new Date(value),
    );
  }

  private apply(language: AppLanguage): void {
    this.transloco.setActiveLang(language);
    this.document.documentElement.lang = language;
  }

  private initial(): AppLanguage {
    const saved = localStorage.getItem(STORAGE_KEY);
    return isAppLanguage(saved) ? saved : languageFor(navigator.language || DEFAULT_LANGUAGE);
  }
}
