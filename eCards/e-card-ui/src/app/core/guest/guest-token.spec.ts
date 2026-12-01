import { guestToken, newGuestToken } from './guest-token';

class MemoryStorage implements Storage {
  private values = new Map<string, string>();
  get length() {
    return this.values.size;
  }
  clear() {
    this.values.clear();
  }
  getItem(key: string) {
    return this.values.get(key) ?? null;
  }
  key(index: number) {
    return [...this.values.keys()][index] ?? null;
  }
  removeItem(key: string) {
    this.values.delete(key);
  }
  setItem(key: string, value: string) {
    this.values.set(key, value);
  }
}

describe('guestToken', () => {
  it('makes a 64-character hex token once and then reuses it', () => {
    const storage = new MemoryStorage();
    const first = guestToken(storage);
    expect(first).toMatch(/^[0-9a-f]{64}$/);
    expect(guestToken(storage)).toBe(first);
  });

  it('never repeats', () => {
    expect(newGuestToken()).not.toBe(newGuestToken());
  });
});
