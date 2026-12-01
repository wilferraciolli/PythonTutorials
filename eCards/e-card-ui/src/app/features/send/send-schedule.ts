/** Helpers for "when should the cards arrive?", in the sender's own time zone. */

function pad(value: number): string {
  return String(value).padStart(2, '0');
}

export function toDateInput(date: Date): string {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

export function toTimeInput(date: Date): string {
  return `${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

/** Christmas morning (7am local) this year, or tomorrow at 9am once that has passed. */
export function defaultSendTime(now: Date = new Date()): Date {
  const christmas = new Date(now.getFullYear(), 11, 25, 7, 0, 0);
  if (christmas.getTime() > now.getTime() + 60 * 60 * 1000) return christmas;
  return new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1, 9, 0, 0);
}

/** A local date + time from the form, as the UTC ISO string the API expects (or null if invalid). */
export function localToUtcIso(date: string, time: string): string | null {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !/^\d{2}:\d{2}$/.test(time)) return null;
  const [year, month, day] = date.split('-').map(Number);
  const [hours, minutes] = time.split(':').map(Number);
  const local = new Date(year, month - 1, day, hours, minutes, 0, 0);
  return Number.isNaN(local.getTime()) ? null : local.toISOString().replace(/\.\d{3}Z$/, 'Z');
}

export const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
