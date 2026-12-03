import { TRANSLATIONS } from './translations';
import { languageFor } from './language.store';

function keys(value: object, prefix = ''): string[] {
  return Object.entries(value).flatMap(([key, child]) =>
    typeof child === 'string' ? [`${prefix}${key}`] : keys(child, `${prefix}${key}.`),
  );
}

function params(text: string): string[] {
  return [...text.matchAll(/{{\s*(\w+)\s*}}/g)].map((match) => match[1]).sort();
}

function lookup(dictionary: object, key: string): string {
  return key.split('.').reduce((node: any, part) => node[part], dictionary) as string;
}

describe('translations', () => {
  const english = TRANSLATIONS['en-GB'];

  it('gives every language every key, and nothing extra', () => {
    for (const [language, dictionary] of Object.entries(TRANSLATIONS)) {
      expect(keys(dictionary), language).toEqual(keys(english));
    }
  });

  it('keeps the same {{ placeholders }} as English', () => {
    for (const [language, dictionary] of Object.entries(TRANSLATIONS)) {
      for (const key of keys(english)) {
        expect(params(lookup(dictionary, key)), `${language} ${key}`).toEqual(
          params(lookup(english, key)),
        );
      }
    }
  });

  it('leaves no text empty', () => {
    for (const [language, dictionary] of Object.entries(TRANSLATIONS)) {
      for (const key of keys(english)) {
        expect(lookup(dictionary, key).trim(), `${language} ${key}`).not.toBe('');
      }
    }
  });

  it('picks the language from the browser', () => {
    expect(languageFor('pt-BR')).toBe('pt-BR');
    expect(languageFor('pt-PT')).toBe('pt-BR');
    expect(languageFor('pt')).toBe('pt-BR');
    expect(languageFor('el')).toBe('el-GR');
    expect(languageFor('el-CY')).toBe('el-GR');
    expect(languageFor('en-US')).toBe('en-GB');
    expect(languageFor('fr-FR')).toBe('en-GB');
  });
});
