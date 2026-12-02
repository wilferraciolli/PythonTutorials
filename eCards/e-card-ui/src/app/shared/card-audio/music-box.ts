/**
 * Plays a carol as a music box with the Web Audio API: each note is a short
 * bell tone (a sine plus a quieter octave, struck and fading), through a
 * soft echo. Loops until stopped. Browsers only allow sound after the
 * viewer taps or clicks, so start it from a user action.
 */
import { MusicTrack } from '../../core/api/models';
import { CAROLS, Note, parseMelody } from './carols';

const LOOKAHEAD_SECONDS = 0.6;
const TICK_MS = 120;
const GAP_BEATS = 2; // pause before the carol repeats
const DUCKED = 0.3; // music level while a voice message plays

export class MusicBox {
  private context: AudioContext | null = null;
  private master: GainNode | null = null;
  private timer: ReturnType<typeof setInterval> | null = null;
  private notes: Note[] = [];
  private beatSeconds = 0.5;
  private index = 0;
  private nextTime = 0;
  private volume = 0.6;
  private ducked = false;

  get playing(): boolean {
    return this.timer !== null;
  }

  /** Start (or switch to) a track at a volume from 0 to 100. */
  play(track: MusicTrack, volume: number): void {
    this.stop();
    const carol = CAROLS[track];
    if (!carol) return;
    const context = this.ensureContext();
    void context.resume();
    this.notes = parseMelody(carol.melody);
    this.beatSeconds = 60 / carol.tempo;
    this.index = 0;
    this.nextTime = context.currentTime + 0.1;
    this.setVolume(volume);
    this.timer = setInterval(() => this.schedule(), TICK_MS);
    this.schedule();
  }

  stop(): void {
    if (this.timer) clearInterval(this.timer);
    this.timer = null;
    // Fade out what is already scheduled instead of cutting it off.
    if (this.context && this.master) {
      const now = this.context.currentTime;
      this.master.gain.cancelScheduledValues(now);
      this.master.gain.setTargetAtTime(0, now, 0.08);
      const old = this.master;
      setTimeout(() => old.disconnect(), 600);
      this.master = null;
    }
  }

  setVolume(volume: number): void {
    this.volume = Math.max(0, Math.min(100, volume)) / 100;
    this.applyLevel();
  }

  /** Lower the music under a voice message, and bring it back after. */
  duck(on: boolean): void {
    this.ducked = on;
    this.applyLevel();
  }

  dispose(): void {
    this.stop();
    void this.context?.close();
    this.context = null;
  }

  private ensureContext(): AudioContext {
    if (!this.context) this.context = new AudioContext();
    if (!this.master) {
      const context = this.context;
      this.master = context.createGain();
      this.master.gain.value = 0;
      const echo = context.createDelay(1);
      echo.delayTime.value = 0.28;
      const feedback = context.createGain();
      feedback.gain.value = 0.25;
      const wet = context.createGain();
      wet.gain.value = 0.22;
      this.master.connect(context.destination);
      this.master.connect(echo);
      echo.connect(feedback).connect(echo);
      echo.connect(wet).connect(context.destination);
    }
    return this.context;
  }

  private applyLevel(): void {
    if (!this.context || !this.master) return;
    const level = this.volume * 0.45 * (this.ducked ? DUCKED : 1);
    this.master.gain.setTargetAtTime(level, this.context.currentTime, 0.15);
  }

  private schedule(): void {
    const context = this.context;
    const master = this.master;
    if (!context || !master) return;
    while (this.nextTime < context.currentTime + LOOKAHEAD_SECONDS) {
      const note = this.notes[this.index];
      const seconds = note.beats * this.beatSeconds;
      if (note.frequency) this.strike(context, master, note.frequency, this.nextTime, seconds);
      this.nextTime += seconds;
      this.index += 1;
      if (this.index >= this.notes.length) {
        this.index = 0;
        this.nextTime += GAP_BEATS * this.beatSeconds;
      }
    }
  }

  private strike(
    context: AudioContext,
    out: AudioNode,
    frequency: number,
    at: number,
    length: number,
  ): void {
    const ring = Math.min(2.4, Math.max(0.5, length * 1.8));
    const envelope = context.createGain();
    envelope.gain.setValueAtTime(0.0001, at);
    envelope.gain.exponentialRampToValueAtTime(0.9, at + 0.006);
    envelope.gain.exponentialRampToValueAtTime(0.0001, at + ring);
    envelope.connect(out);

    for (const [multiple, level, type] of [
      [1, 1, 'sine'],
      [2, 0.28, 'sine'],
      [3, 0.08, 'triangle'],
    ] as const) {
      const partial = context.createOscillator();
      partial.type = type;
      partial.frequency.value = frequency * multiple;
      const gain = context.createGain();
      gain.gain.value = level;
      partial.connect(gain).connect(envelope);
      partial.start(at);
      partial.stop(at + ring + 0.05);
    }
  }
}
