/**
 * Puts dictated words into a text field. An empty field, or one still showing
 * the design's default, is replaced; otherwise the words are added at the end,
 * so the sender can dictate a message a sentence at a time and edit it after.
 * The result is cut to `limit` characters.
 */
export function mergeDictation(
  current: string,
  heard: string,
  defaultText: string | null | undefined,
  limit: number,
): string {
  const words = heard.trim().replace(/\s+/g, ' ');
  if (!words) return current;
  const replace = !current.trim() || current === (defaultText ?? '');
  if (replace) return capitalise(words).slice(0, limit);
  const joiner = /[\s]$/.test(current) ? '' : ' ';
  // A new sentence after a full stop (or ! ?) starts with a capital.
  const next = /[.!?;]\s*$/.test(current) ? capitalise(words) : words;
  return (current + joiner + next).slice(0, limit);
}

function capitalise(text: string): string {
  return text.charAt(0).toLocaleUpperCase() + text.slice(1);
}
