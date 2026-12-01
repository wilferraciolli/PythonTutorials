import { defaultCurrency, formatMoney } from './currency.store';

describe('currency', () => {
  it('defaults to euros in the eurozone and pounds elsewhere', () => {
    expect(defaultCurrency('en-GB')).toBe('GBP');
    expect(defaultCurrency('en-IE')).toBe('EUR');
    expect(defaultCurrency('pt-PT')).toBe('EUR');
    expect(defaultCurrency('en-US')).toBe('GBP');
    expect(defaultCurrency('en')).toBe('GBP');
  });

  it('formats both currencies', () => {
    expect(formatMoney(2.49, 'GBP')).toBe('£2.49');
    expect(formatMoney(2.99, 'EUR')).toBe('€2.99');
  });
});
