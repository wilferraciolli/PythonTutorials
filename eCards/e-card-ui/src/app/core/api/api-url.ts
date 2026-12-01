import { environment } from '../../../environments/environment';

/** An absolute URL for an API path (`/api/...`). Hrefs in `links` are API paths too. */
export function apiUrl(path: string): string {
  return /^https?:\/\//.test(path) ? path : `${environment.apiUrl}${path}`;
}
