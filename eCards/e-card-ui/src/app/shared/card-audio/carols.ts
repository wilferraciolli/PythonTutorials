/**
 * The built-in background music: traditional carols, all long out of
 * copyright, written as note:beats. Played by music-box.ts, so there are no
 * audio files to host or license.
 */
import { MusicTrack } from '../../core/api/models';

export interface Carol {
  title: string;
  /** Beats per minute. */
  tempo: number;
  /** "E4:1 G4:0.5 R:1 ..." — pitch (or R for a rest) and length in beats. */
  melody: string;
}

export const CAROLS: Record<MusicTrack, Carol> = {
  jingle_bells: {
    title: 'Jingle Bells',
    tempo: 168,
    melody:
      'E4:1 E4:1 E4:2 E4:1 E4:1 E4:2 E4:1 G4:1 C4:1.5 D4:0.5 E4:4 ' +
      'F4:1 F4:1 F4:1.5 F4:0.5 F4:1 E4:1 E4:1 E4:0.5 E4:0.5 E4:1 D4:1 D4:1 E4:1 D4:2 G4:2 ' +
      'E4:1 E4:1 E4:2 E4:1 E4:1 E4:2 E4:1 G4:1 C4:1.5 D4:0.5 E4:4 ' +
      'F4:1 F4:1 F4:1 F4:1 F4:1 E4:1 E4:1 E4:0.5 E4:0.5 G4:1 G4:1 F4:1 D4:1 C4:4',
  },
  silent_night: {
    title: 'Silent Night',
    tempo: 84,
    melody:
      'G4:1.5 A4:0.5 G4:1 E4:3 G4:1.5 A4:0.5 G4:1 E4:3 D5:2 D5:1 B4:3 C5:2 C5:1 G4:3 ' +
      'A4:2 A4:1 C5:1.5 B4:0.5 A4:1 G4:1.5 A4:0.5 G4:1 E4:3 ' +
      'A4:2 A4:1 C5:1.5 B4:0.5 A4:1 G4:1.5 A4:0.5 G4:1 E4:3 ' +
      'D5:2 D5:1 F5:1.5 D5:0.5 B4:1 C5:3 E5:3 C5:1 G4:1 E4:1 G4:1.5 F4:0.5 D4:1 C4:6',
  },
  we_wish_you: {
    title: 'We Wish You a Merry Christmas',
    tempo: 152,
    melody:
      'D4:1 G4:1 G4:0.5 A4:0.5 G4:0.5 F#4:0.5 E4:1 E4:1 E4:1 ' +
      'A4:1 A4:0.5 B4:0.5 A4:0.5 G4:0.5 F#4:1 D4:1 D4:1 ' +
      'B4:1 B4:0.5 C5:0.5 B4:0.5 A4:0.5 G4:1 E4:1 D4:0.5 D4:0.5 E4:1 A4:1 F#4:1 G4:2 R:1',
  },
  deck_the_halls: {
    title: 'Deck the Halls',
    tempo: 140,
    melody:
      'G4:1.5 F4:0.5 E4:1 D4:1 C4:1 D4:1 E4:1 C4:1 D4:0.5 E4:0.5 F4:0.5 D4:0.5 E4:1.5 D4:0.5 C4:1 B3:1 C4:2 ' +
      'G4:1.5 F4:0.5 E4:1 D4:1 C4:1 D4:1 E4:1 C4:1 D4:0.5 E4:0.5 F4:0.5 D4:0.5 E4:1.5 D4:0.5 C4:1 B3:1 C4:2 ' +
      'D4:1.5 E4:0.5 F4:1 D4:1 E4:1.5 F4:0.5 G4:1 D4:1 E4:0.5 F#4:0.5 G4:1 A4:0.5 B4:0.5 C5:1 B4:1 A4:1 G4:2 ' +
      'G4:1.5 F4:0.5 E4:1 D4:1 C4:1 D4:1 E4:1 C4:1 A4:0.5 A4:0.5 A4:0.5 A4:0.5 G4:1.5 F4:0.5 E4:1 D4:1 C4:2',
  },
  joy_to_the_world: {
    title: 'Joy to the World',
    tempo: 116,
    melody:
      'C5:2 B4:1.5 A4:0.5 G4:3 F4:1 E4:2 D4:2 C4:3 G4:1 A4:3 A4:1 B4:3 B4:1 C5:3 C5:1 ' +
      'C5:1 B4:1 A4:1 G4:1 G4:1.5 F4:0.5 E4:1 C5:1 C5:1 B4:1 A4:1 G4:1 G4:1.5 F4:0.5 E4:1 ' +
      'E4:1 E4:1 E4:1 E4:1 E4:0.5 F4:0.5 G4:3 F4:0.5 E4:0.5 D4:1 D4:1 D4:1 D4:0.5 E4:0.5 F4:3 ' +
      'E4:0.5 D4:0.5 C4:1 C5:2 A4:1 G4:1.5 F4:0.5 E4:1 F4:1 E4:2 D4:2 C4:4',
  },
  auld_lang_syne: {
    title: 'Auld Lang Syne',
    tempo: 92,
    melody:
      'G4:1 C5:1.5 C5:0.5 C5:1 E5:1 D5:1.5 C5:0.5 D5:1 E5:0.5 D5:0.5 C5:1.5 C5:0.5 E5:1 G5:1 A5:3 ' +
      'A5:1 G5:1.5 E5:0.5 E5:1 C5:1 D5:1.5 C5:0.5 D5:1 E5:0.5 D5:0.5 C5:1.5 A4:0.5 A4:1 G4:1 C5:3 ' +
      'A5:1 G5:1.5 E5:0.5 E5:1 C5:1 D5:1.5 C5:0.5 D5:1 A5:1 G5:1.5 E5:0.5 E5:1 G5:1 A5:3 ' +
      'C6:1 G5:1.5 E5:0.5 E5:1 C5:1 D5:1.5 C5:0.5 D5:1 E5:0.5 D5:0.5 C5:1.5 A4:0.5 A4:1 G4:1 C5:3',
  },
};

export const MUSIC_TRACKS = Object.keys(CAROLS) as MusicTrack[];

export interface Note {
  /** Frequency in Hz, or null for a rest. */
  frequency: number | null;
  beats: number;
}

const SEMITONES: Record<string, number> = { C: -9, D: -7, E: -5, F: -4, G: -2, A: 0, B: 2 };

/** "A4" → 440, "C#5" → 554.37; equal temperament around A4 = 440 Hz. */
export function frequencyOf(pitch: string): number {
  const match = /^([A-G])(#|b)?(\d)$/.exec(pitch);
  if (!match) throw new Error(`Not a pitch: ${pitch}`);
  const [, letter, accidental, octave] = match;
  const semitones =
    SEMITONES[letter] +
    (accidental === '#' ? 1 : accidental === 'b' ? -1 : 0) +
    (Number(octave) - 4) * 12;
  return 440 * Math.pow(2, semitones / 12);
}

export function parseMelody(melody: string): Note[] {
  return melody
    .trim()
    .split(/\s+/)
    .map((token) => {
      const [pitch, beats] = token.split(':');
      return { frequency: pitch === 'R' ? null : frequencyOf(pitch), beats: Number(beats) };
    });
}
