// Dev defaults (`ng serve`). Non-secret config only: the Clerk key is a
// *publishable* key, designed to ship in the bundle.
//
// Same Clerk instance and JWT template as showcase and the other APIs in this
// repo: e-card-api verifies tokens against one-python-4861's JWKS with
// audience `wiltech-dev-api`. apiUrl is e-card-api's local port (8001, shared
// by every Python project here, so run one API at a time).
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8001',
  clerkPublishableKey: 'pk_test_b25lLXB5dGhvbi00ODYxLmNsZXJrLmFjY291bnRzLmRldiQ',
  clerkJwtTemplate: 'wiltech-dev-api',
  // Cloudflare Turnstile site key for guest checkouts; empty = no robot check
  // (the API's TURNSTILE_SECRET_KEY must be set to match).
  turnstileSiteKey: '',
};
