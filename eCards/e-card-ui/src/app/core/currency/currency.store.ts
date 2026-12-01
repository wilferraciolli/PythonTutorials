import { Injectable, computed, signal } from '@angular/core';

import { Currency } from '../api/models';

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
  const region = language.split('-')[1]?.toUpperCase();
  return region && EURO_REGIONS.has(region) ? 'EUR' : 'GBP';
}

export function formatMoney(amount: number, currency: Currency, locale?: string): string {
  return new Intl.NumberFormat(locale ?? (currency === 'GBP' ? 'en-GB' : 'en-IE'), {
    style: 'currency',
    currency,
  }).format(amount);
}

/** The currency prices are shown and charged in: pounds or euros, remembered per browser. */
@Injectable({ providedIn: 'root' })
export class CurrencyStore {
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
    return formatMoney(amount, currency);
  }

  private initial(): Currency {
    const saved = localStorage.getItem(STORAGE_KEY);
    return saved === 'GBP' || saved === 'EUR'
      ? saved
      : defaultCurrency(navigator.language || 'en-GB');
  }
}
