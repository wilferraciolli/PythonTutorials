import { HttpInterceptorFn } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';

import { environment } from '../../../environments/environment';

/**
 * Cloudflare Turnstile ("are you human?") for guest checkouts. The send page
 * shows the widget when `environment.turnstileSiteKey` is set; its token goes
 * to the API in `X-Turnstile-Token` on the checkout call only. Tokens work
 * once, so it is cleared after use.
 */
@Injectable({ providedIn: 'root' })
export class TurnstileStore {
  readonly siteKey = environment.turnstileSiteKey;
  readonly token = signal<string | null>(null);
}

export const turnstileInterceptor: HttpInterceptorFn = (request, next) => {
  const store = inject(TurnstileStore);
  const token = store.token();
  const ours = request.url.startsWith(environment.apiUrl) && request.url.endsWith('/checkout');
  if (!token || request.method !== 'POST' || !ours) {
    return next(request);
  }
  store.token.set(null);
  return next(request.clone({ setHeaders: { 'X-Turnstile-Token': token } }));
};

interface TurnstileApi {
  render(element: HTMLElement, options: Record<string, unknown>): string;
  reset(id: string): void;
  remove(id: string): void;
}

let loading: Promise<TurnstileApi> | null = null;

/** Load Cloudflare's widget script once. */
export function loadTurnstile(): Promise<TurnstileApi> {
  const existing = (window as { turnstile?: TurnstileApi }).turnstile;
  if (existing) return Promise.resolve(existing);
  loading ??= new Promise((resolve, reject) => {
    const script = document.createElement('script');
    script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
    script.async = true;
    script.onload = () => resolve((window as unknown as { turnstile: TurnstileApi }).turnstile);
    script.onerror = () => {
      loading = null;
      reject(new Error("Couldn't load the robot check. Check your connection."));
    };
    document.head.appendChild(script);
  });
  return loading;
}
