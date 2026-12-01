import { HttpErrorResponse } from '@angular/common/http';

interface FastApiValidationItem {
  loc?: (string | number)[];
  msg?: string;
}

/**
 * A sentence to show the user for a failed call. e-card-api answers
 * `{"detail": "..."}` for its own errors and FastAPI's list of field
 * problems for invalid input.
 */
export function errorMessage(
  error: unknown,
  fallback = 'Something went wrong. Please try again.',
): string {
  if (!(error instanceof HttpErrorResponse)) {
    return error instanceof Error && error.message ? error.message : fallback;
  }
  if (error.status === 0) {
    return "Can't reach the eCards service. Check your connection and try again.";
  }
  const detail = error.error?.detail ?? error.error?.message;
  if (typeof detail === 'string') {
    return detail;
  }
  if (Array.isArray(detail) && detail.length) {
    return (detail as FastApiValidationItem[])
      .map((item) => {
        const field = (item.loc ?? []).filter((part) => part !== 'body').join(' › ');
        return field ? `${field}: ${item.msg}` : (item.msg ?? '');
      })
      .join('\n');
  }
  return fallback;
}
