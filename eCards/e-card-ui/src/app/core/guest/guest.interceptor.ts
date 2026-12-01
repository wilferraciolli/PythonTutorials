import { HttpInterceptorFn } from '@angular/common/http';

import { environment } from '../../../environments/environment';
import { GUEST_TOKEN_HEADER, guestToken } from './guest-token';

/**
 * Adds the guest token to every call to e-card-api (never to anyone else).
 * It goes along even when signed in: the API then uses the Clerk token, and
 * the guest token lets `claim-guest` find what was made before signing in.
 */
export const guestInterceptor: HttpInterceptorFn = (request, next) => {
  if (!request.url.startsWith(environment.apiUrl)) {
    return next(request);
  }
  return next(request.clone({ setHeaders: { [GUEST_TOKEN_HEADER]: guestToken() } }));
};
