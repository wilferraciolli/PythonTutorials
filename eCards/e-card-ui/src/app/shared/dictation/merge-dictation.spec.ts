import { mergeDictation } from './merge-dictation';

describe('mergeDictation', () => {
  it('fills an empty field, with a capital', () => {
    expect(mergeDictation('', 'love from all of us', null, 80)).toBe('Love from all of us');
  });

  it("replaces the design's default text", () => {
    expect(mergeDictation('Merry Christmas', 'happy holidays grandma', 'Merry Christmas', 60)).toBe(
      'Happy holidays grandma',
    );
  });

  it('adds to text the sender wrote', () => {
    expect(mergeDictation('We miss you', 'so much', 'Merry Christmas', 600)).toBe(
      'We miss you so much',
    );
    expect(mergeDictation('We miss you. ', 'see you soon', null, 600)).toBe(
      'We miss you. See you soon',
    );
    expect(mergeDictation('Line one\n', 'line two', null, 600)).toBe('Line one\nline two');
  });

  it('works in Greek and Portuguese', () => {
    expect(mergeDictation('', 'καλά χριστούγεννα', null, 60)).toBe('Καλά χριστούγεννα');
    expect(mergeDictation('Feliz Natal!', 'és a melhor', null, 60)).toBe('Feliz Natal! És a melhor');
  });

  it('keeps to the limit and ignores silence', () => {
    expect(mergeDictation('', 'a'.repeat(100), null, 60)).toHaveLength(60);
    expect(mergeDictation('Hello', '   ', null, 60)).toBe('Hello');
  });
});
