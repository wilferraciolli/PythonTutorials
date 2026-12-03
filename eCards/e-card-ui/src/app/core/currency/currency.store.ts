import { Injectable, computed, inject, signal } from '@angular/core';

import { Currency } from '../api/models';
import { AppLanguage, LanguageStore } from '../i18n/language.store';

const STORAGE_KEY = 'ecards.currency';

// Regions whose shoppers expect euro prices by default.
const EURO_REGIONS = new Set([
  'AT',
  'BE',
  'CY',
  'DE',
  'EE',
  'ES',
  'FI',
  'FR',
  'GR',
  'HR',
  'IE',
  'IT',
  'LT',
  'LU',
  'LV',
  'MT',
  'NL',
  'PT',
  'SI',
  'SK',
]);

export function defaultCurrency(language: string): Currency {
  if (language.toLowerCase() === 'el') return 'EUR'; // Greek with no region
  const region = language.split('-')[1]?.toUpperCase();
  return region && EURO_REGIONS.has(region) ? 'EUR' : 'GBP';
}

/** Prices in the UI language's style: £2.49 / €2.29 in English, € 2,29 in Portuguese, 2,29 € in Greek. */
export function formatMoney(amount: number, currency: Currency, language: AppLanguage = 'en-GB'): string {
  const locale = language === 'en-GB' ? (currency === 'GBP' ? 'en-GB' : 'en-IE') : language;
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency,
  }).format(amount);
}

/** The currency prices are shown and charged in: pounds or euros, remembered per browser. */
@Injectable({ providedIn: 'root' })
export class CurrencyStore {
  private readonly language = inject(LanguageStore);
  private readonly state = signal<Currency>(this.initial());

  readonly currency = this.state.asReadonly();
  readonly symbol = computed(() => (this.state() === 'GBP' ? '£' : '€'));

  set(currency: Currency): void {
    this.state.set(currency);
    localStorage.setItem(STORAGE_KEY, currency);
  }

  price(prices: { gbp: number; eur: number }): number {
    return this.state() === 'GBP' ? prices.gbp : prices.eur;
  }

  format(amount: number, currency: Currency = this.state()): string {
    return formatMoney(amount, currency, this.language.language());
  }

  private initial(): Currency {
    const saved = localStorage.getItem(STORAGE_KEY);
    return saved === 'GBP' || saved === 'EUR'
      ? saved
      : defaultCurrency(navigator.language || 'en-GB');
  }
}
