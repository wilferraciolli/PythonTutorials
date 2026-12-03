import { registerLocaleData } from '@angular/common';
import localeEl from '@angular/common/locales/el';
import localeEnGB from '@angular/common/locales/en-GB';
import localePt from '@angular/common/locales/pt';
import {
  EnvironmentProviders,
  Injectable,
  inject,
  isDevMode,
  provideAppInitializer,
} from '@angular/core';
import {
  Translation,
  TranslocoLoader,
  TranslocoService,
  provideTransloco,
} from '@jsverse/transloco';
import { Observable, firstValueFrom, of } from 'rxjs';

import { DEFAULT_LANGUAGE, LANGUAGES, LanguageStore } from './language.store';
import { TRANSLATIONS } from './translations';

// The dictionaries ship inside the bundle (they're small, typed and checked
// at build time), so a language switch is instant and no raw keys flash up.
@Injectable({ providedIn: 'root' })
class BundledTranslationLoader implements TranslocoLoader {
  getTranslation(lang: string): Observable<Translation> {
    return of((TRANSLATIONS[lang as keyof typeof TRANSLATIONS] ?? {}) as Translation);
  }
}

export function provideI18n(): EnvironmentProviders[] {
  registerLocaleData(localeEnGB, 'en-GB');
  registerLocaleData(localePt, 'pt-BR');
  registerLocaleData(localeEl, 'el-GR');

  return provideTransloco({
    config: {
      availableLangs: LANGUAGES.map((language) => language.value),
      defaultLang: DEFAULT_LANGUAGE,
      fallbackLang: DEFAULT_LANGUAGE,
      reRenderOnLangChange: true,
      prodMode: !isDevMode(),
      missingHandler: { useFallbackTranslation: true },
    },
    loader: BundledTranslationLoader,
  }).concat(
    // Every dictionary is in the bundle anyway; loading them all up front means
    // `translate()` from TypeScript never returns a raw key, in any language.
    provideAppInitializer(async () => {
      const transloco = inject(TranslocoService);
      inject(LanguageStore); // applies the visitor's language
      await Promise.all(LANGUAGES.map(({ value }) => firstValueFrom(transloco.load(value))));
    }),
  );
}
