import {
  EMAIL_PATTERN,
  defaultSendTime,
  seasonalOccasion,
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

  it('defaults New Year cards to midnight on 1 January', () => {
    const sendAt = defaultSendTime(new Date(2026, 11, 3, 12, 0), 'NEW_YEAR');
    expect(toDateInput(sendAt)).toBe('2027-01-01');
    expect(toTimeInput(sendAt)).toBe('00:00');
    // Already into January: tomorrow morning.
    expect(toDateInput(defaultSendTime(new Date(2027, 0, 1, 9, 0), 'NEW_YEAR'))).toBe('2027-01-02');
  });

  it('shows New Year cards first between Boxing Day and 10 January', () => {
    expect(seasonalOccasion(new Date(2026, 11, 3))).toBe('CHRISTMAS');
    expect(seasonalOccasion(new Date(2026, 11, 25))).toBe('CHRISTMAS');
    expect(seasonalOccasion(new Date(2026, 11, 26))).toBe('NEW_YEAR');
    expect(seasonalOccasion(new Date(2027, 0, 10))).toBe('NEW_YEAR');
    expect(seasonalOccasion(new Date(2027, 0, 11))).toBe('CHRISTMAS');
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
