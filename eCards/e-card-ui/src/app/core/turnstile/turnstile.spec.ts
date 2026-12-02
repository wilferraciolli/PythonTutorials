import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { environment } from '../../../environments/environment';
import { TurnstileStore, turnstileInterceptor } from './turnstile';

describe('turnstileInterceptor', () => {
  let http: HttpClient;
  let backend: HttpTestingController;
  let store: TurnstileStore;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([turnstileInterceptor])),
        provideHttpClientTesting(),
      ],
    });
    http = TestBed.inject(HttpClient);
    backend = TestBed.inject(HttpTestingController);
    store = TestBed.inject(TurnstileStore);
  });

  afterEach(() => backend.verify());

  const checkoutUrl = `${environment.apiUrl}/api/cards/abc/checkout`;

  it('sends the token with our checkout call, once', () => {
    store.token.set('human-token');
    http.post(checkoutUrl, {}).subscribe();
    expect(backend.expectOne(checkoutUrl).request.headers.get('X-Turnstile-Token')).toBe(
      'human-token',
    );
    expect(store.token()).toBeNull();

    http.post(checkoutUrl, {}).subscribe();
    expect(backend.expectOne(checkoutUrl).request.headers.has('X-Turnstile-Token')).toBe(false);
  });

  it('never sends it anywhere else', () => {
    store.token.set('human-token');
    http.post(`${environment.apiUrl}/api/cards`, {}).subscribe();
    http.post('https://elsewhere.example/checkout', {}).subscribe();
    for (const request of backend.match(() => true)) {
      expect(request.request.headers.has('X-Turnstile-Token')).toBe(false);
    }
    expect(store.token()).toBe('human-token');
  });
});
