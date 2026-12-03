import {
  ApplicationConfig,
  inject,
  provideAppInitializer,
  provideBrowserGlobalErrorListeners,
} from '@angular/core';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { MAT_ICON_DEFAULT_OPTIONS } from '@angular/material/icon';
import { provideRouter, withComponentInputBinding, withInMemoryScrolling } from '@angular/router';
import { API_ORIGIN } from '@wiltech-labs/ngx-api-client';
import { authInterceptor, provideAuth } from '@wiltech-labs/ngx-auth';

import { environment } from '../environments/environment';
import { routes } from './app.routes';
import { GuestClaim } from './core/guest/guest-claim';
import { guestInterceptor } from './core/guest/guest.interceptor';
import { turnstileInterceptor } from './core/turnstile/turnstile';
import { provideI18n } from './core/i18n/i18n.providers';

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    provideI18n(),
    // Routed components read route/query params as `input()`s.
    provideRouter(
      routes,
      withComponentInputBinding(),
      withInMemoryScrolling({ scrollPositionRestoration: 'top' }),
    ),
    // authInterceptor adds the Clerk token when signed in; guestInterceptor
    // always adds the guest token. Both only for e-card-api.
    provideHttpClient(withInterceptors([authInterceptor, guestInterceptor, turnstileInterceptor])),
    // Same Clerk instance and JWT template as showcase.
    provideAuth({
      clerkPublishableKey: environment.clerkPublishableKey,
      apiOrigin: environment.apiUrl,
      jwtTemplate: environment.clerkJwtTemplate,
    }),
    { provide: API_ORIGIN, useValue: environment.apiUrl },
    { provide: MAT_ICON_DEFAULT_OPTIONS, useValue: { fontSet: 'material-symbols-outlined' } },
    provideAppInitializer(() => {
      inject(GuestClaim);
    }),
  ],
};
