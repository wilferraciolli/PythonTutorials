/**
 * Guests use eCards without an account. The browser makes up a random token
 * once and keeps it; the API knows a guest only by (a hash of) this token, so
 * whoever holds it owns that guest's cards. Signing in moves them to the
 * account (`POST /api/me/claim-guest`).
 */
export const GUEST_TOKEN_HEADER = 'X-Guest-Token';
const STORAGE_KEY = 'ecards.guestToken';

export function guestToken(storage: Storage = localStorage): string {
  let token = storage.getItem(STORAGE_KEY);
  if (!token || token.length < 32) {
    token = newGuestToken();
    storage.setItem(STORAGE_KEY, token);
  }
  return token;
}

export function newGuestToken(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(32));
  return Array.from(bytes, (byte) => byte.toString(16).padStart(2, '0')).join('');
}
