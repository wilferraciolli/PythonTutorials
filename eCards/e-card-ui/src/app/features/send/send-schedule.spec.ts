import {
  EMAIL_PATTERN,
  defaultSendTime,
  localToUtcIso,
  toDateInput,
  toTimeInput,
} from './send-schedule';

describe('send schedule', () => {
  it('defaults to Christmas morning before Christmas', () => {
    const sendAt = defaultSendTime(new Date(2026, 11, 1, 12, 0));
    expect(toDateInput(sendAt)).toBe('2026-12-25');
    expect(toTimeInput(sendAt)).toBe('07:00');
  });

  it('defaults to tomorrow morning once Christmas morning is close or past', () => {
    const sendAt = defaultSendTime(new Date(2026, 11, 25, 6, 30));
    expect(toDateInput(sendAt)).toBe('2026-12-26');
    expect(toTimeInput(sendAt)).toBe('09:00');
  });

  it('turns a local date and time into UTC', () => {
    const iso = localToUtcIso('2026-12-25', '07:00');
    expect(iso).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:00Z$/);
    expect(new Date(iso!).getTime()).toBe(new Date(2026, 11, 25, 7, 0).getTime());
    expect(localToUtcIso('25/12/2026', '07:00')).toBeNull();
  });

  it('recognises email addresses', () => {
    expect(EMAIL_PATTERN.test('ana@example.com')).toBe(true);
    expect(EMAIL_PATTERN.test('ana@example')).toBe(false);
  });
});
