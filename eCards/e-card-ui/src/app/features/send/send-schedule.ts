/** Helpers for "when should the cards arrive?", in the sender's own time zone. */
import { Occasion } from '../../core/api/models';

function pad(value: number): string {
  return String(value).padStart(2, '0');
}

export function toDateInput(date: Date): string {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

export function toTimeInput(date: Date): string {
  return `${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

/**
 * When a card should arrive by default, in local time: Christmas cards on
 * Christmas morning (7am), New Year cards at the stroke of midnight on
 * 1 January. Once that's less than an hour away, tomorrow at 9am.
 */
export function defaultSendTime(now: Date = new Date(), occasion: Occasion = 'CHRISTMAS'): Date {
  const target =
    occasion === 'NEW_YEAR'
      ? new Date(now.getMonth() === 0 ? now.getFullYear() : now.getFullYear() + 1, 0, 1, 0, 0, 0)
      : new Date(now.getFullYear(), 11, 25, 7, 0, 0);
  if (target.getTime() > now.getTime() + 60 * 60 * 1000) return target;
  return new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1, 9, 0, 0);
}

/** Which cards to show first: New Year ones from Boxing Day to 10 January. */
export function seasonalOccasion(now: Date = new Date()): Occasion {
  const month = now.getMonth();
  const day = now.getDate();
  return (month === 11 && day >= 26) || (month === 0 && day <= 10) ? 'NEW_YEAR' : 'CHRISTMAS';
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
