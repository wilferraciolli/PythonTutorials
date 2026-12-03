import { CAROLS, MUSIC_TRACKS, frequencyOf, parseMelody } from './carols';

describe('carols', () => {
  it('tunes notes to A4 = 440 Hz', () => {
    expect(frequencyOf('A4')).toBe(440);
    expect(frequencyOf('A5')).toBe(880);
    expect(frequencyOf('C4')).toBeCloseTo(261.63, 1);
    expect(frequencyOf('F#4')).toBeCloseTo(369.99, 1);
    expect(() => frequencyOf('H2')).toThrow();
  });

  it('offers the same tracks as the API', () => {
    expect(MUSIC_TRACKS.sort()).toEqual(
      [
        'auld_lang_syne',
        'deck_the_halls',
        'jingle_bells',
        'joy_to_the_world',
        'silent_night',
        'we_wish_you',
      ].sort(),
    );
  });

  it('every melody parses into playable notes', () => {
    for (const track of MUSIC_TRACKS) {
      const notes = parseMelody(CAROLS[track].melody);
      expect(notes.length).toBeGreaterThan(20);
      for (const note of notes) {
        expect(note.beats).toBeGreaterThan(0);
        if (note.frequency !== null) expect(note.frequency).toBeGreaterThan(100);
      }
    }
  });
});
