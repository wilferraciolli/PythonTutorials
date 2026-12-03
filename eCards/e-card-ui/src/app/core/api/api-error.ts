import { HttpErrorResponse } from '@angular/common/http';

import { TRANSLATIONS } from '../i18n/translations';

/** The fallback sentences in the page's current language (set on <html lang> by LanguageStore). */
function texts() {
  const language = document.documentElement.lang as keyof typeof TRANSLATIONS;
  return (TRANSLATIONS[language] ?? TRANSLATIONS['en-GB']).common;
}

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
  fallback = texts().genericError,
): string {
  if (!(error instanceof HttpErrorResponse)) {
    return error instanceof Error && error.message ? error.message : fallback;
  }
  if (error.status === 0) {
    return texts().offline;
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
