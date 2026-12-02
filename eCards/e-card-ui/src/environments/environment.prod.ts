// Swapped in for the `production` build via `fileReplacements` in angular.json.
// TODO: point apiUrl at the deployed e-card-api, and swap the Clerk key for a
// `pk_live_` key once a production Clerk instance exists.
export const environment = {
  production: true,
  apiUrl: 'https://e-card-api.example.workers.dev',
  clerkPublishableKey: 'pk_test_b25lLXB5dGhvbi00ODYxLmNsZXJrLmFjY291bnRzLmRldiQ',
  clerkJwtTemplate: 'wiltech-dev-api',
  // Cloudflare Turnstile site key for guest checkouts; empty = no robot check
  // (the API's TURNSTILE_SECRET_KEY must be set to match).
  turnstileSiteKey: '',
};
