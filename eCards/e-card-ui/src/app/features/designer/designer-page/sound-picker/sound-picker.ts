import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  inject,
  input,
  output,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { TranslocoDirective } from '@jsverse/transloco';

import { errorMessage } from '../../../../core/api/api-error';
import { LanguageStore } from '../../../../core/i18n/language.store';
import { apiUrl } from '../../../../core/api/api-url';
import { MediaApi } from '../../../../core/api/ecards-api';
import { Media, MediaRef, MusicTrack } from '../../../../core/api/models';
import { MUSIC_TRACKS } from '../../../../shared/card-audio/carols';
import { MusicBox } from '../../../../shared/card-audio/music-box';

const MAX_RECORD_SECONDS = 60;
const MAX_BYTES = 8 * 1024 * 1024;
// What the browser can record: WebM/Opus in Chrome and Firefox, MP4/AAC in Safari.
const RECORD_TYPES = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg;codecs=opus'];

/** Background music and the sender's own voice message for a card. */
@Component({
  selector: 'app-sound-picker',
  imports: [MatButtonModule, MatIconModule, MatProgressSpinnerModule, TranslocoDirective],
  templateUrl: './sound-picker.html',
  styleUrl: './sound-picker.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class SoundPicker {
  private readonly language = inject(LanguageStore);
  readonly music = input<MusicTrack | null>(null);
  readonly volume = input(60);
  readonly voice = input<MediaRef | null>(null);
  readonly disabled = input(false);
  readonly musicChange = output<MusicTrack | null>();
  readonly volumeChange = output<number>();
  readonly voiceChange = output<MediaRef | null>();

  private readonly mediaApi = inject(MediaApi);
  private readonly box = new MusicBox();
  private recorder: MediaRecorder | null = null;
  private stream: MediaStream | null = null;
  private ticker: ReturnType<typeof setInterval> | null = null;

  protected readonly tracks = MUSIC_TRACKS;
  protected readonly previewing = signal(false);
  protected readonly recording = signal(false);
  protected readonly seconds = signal(0);
  protected readonly uploading = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly canRecord =
    typeof MediaRecorder !== 'undefined' && !!navigator.mediaDevices?.getUserMedia;
  protected readonly maxSeconds = MAX_RECORD_SECONDS;

  constructor() {
    inject(DestroyRef).onDestroy(() => {
      this.box.dispose();
      this.stopRecording(false);
    });
  }

  protected src(href: string): string {
    return apiUrl(href);
  }

  // --- music -----------------------------------------------------------------

  protected chooseMusic(value: string): void {
    const track = (value || null) as MusicTrack | null;
    this.musicChange.emit(track);
    if (track && this.previewing()) this.box.play(track, this.volume());
    if (!track) this.stopPreview();
  }

  protected setVolume(value: string): void {
    const volume = Number(value);
    this.box.setVolume(volume);
    this.volumeChange.emit(volume);
  }

  protected togglePreview(): void {
    const track = this.music();
    if (this.previewing() || !track) {
      this.stopPreview();
      return;
    }
    this.box.play(track, this.volume());
    this.previewing.set(true);
  }

  private stopPreview(): void {
    this.box.stop();
    this.previewing.set(false);
  }

  // --- voice -----------------------------------------------------------------

  protected async startRecording(): Promise<void> {
    this.error.set(null);
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch {
      this.error.set(this.language.t('sound.microphone'));
      return;
    }
    const mimeType = RECORD_TYPES.find((type) => MediaRecorder.isTypeSupported(type));
    const recorder = new MediaRecorder(this.stream, mimeType ? { mimeType } : undefined);
    const chunks: Blob[] = [];
    recorder.ondataavailable = (event) => event.data.size && chunks.push(event.data);
    recorder.onstop = () => {
      if (!recorder.mimeType && !chunks.length) return;
      const blob = new Blob(chunks, { type: recorder.mimeType || 'audio/webm' });
      if (blob.size)
        void this.uploadAudio(blob, blob.type.includes('mp4') ? 'voice.m4a' : 'voice.webm');
    };
    this.recorder = recorder;
    this.stopPreview();
    recorder.start();
    this.recording.set(true);
    this.seconds.set(0);
    this.ticker = setInterval(() => {
      this.seconds.update((seconds) => seconds + 1);
      if (this.seconds() >= MAX_RECORD_SECONDS) this.stopRecording(true);
    }, 1000);
  }

  protected stopRecording(keep = true): void {
    if (this.ticker) clearInterval(this.ticker);
    this.ticker = null;
    if (this.recorder && this.recorder.state !== 'inactive') {
      if (!keep) this.recorder.onstop = null;
      this.recorder.stop();
    }
    this.stream?.getTracks().forEach((track) => track.stop());
    this.recorder = null;
    this.stream = null;
    this.recording.set(false);
  }

  protected async uploadFile(event: Event): Promise<void> {
    const element = event.target as HTMLInputElement;
    const file = element.files?.[0];
    element.value = '';
    if (!file) return;
    if (file.size > MAX_BYTES) {
      this.error.set(this.language.t('sound.tooBig'));
      return;
    }
    if (!(await this.shortEnough(file))) {
      this.error.set(this.language.t('sound.tooLong', { seconds: MAX_RECORD_SECONDS }));
      return;
    }
    await this.uploadAudio(file, file.name);
  }

  private async uploadAudio(blob: Blob, name: string): Promise<void> {
    this.uploading.set(true);
    this.error.set(null);
    try {
      const media: Media = await this.mediaApi.upload(blob, 'AUDIO', name);
      this.voiceChange.emit({
        id: media.id,
        kind: media.kind,
        contentType: media.contentType,
        href: media.links['content'].href,
      });
    } catch (error) {
      this.error.set(errorMessage(error));
    } finally {
      this.uploading.set(false);
    }
  }

  /** Read the file's length in the browser; unknown lengths are allowed through. */
  private shortEnough(file: Blob): Promise<boolean> {
    return new Promise((resolve) => {
      const audio = new Audio();
      const url = URL.createObjectURL(file);
      const done = (ok: boolean) => {
        URL.revokeObjectURL(url);
        resolve(ok);
      };
      audio.preload = 'metadata';
      audio.onloadedmetadata = () =>
        done(!Number.isFinite(audio.duration) || audio.duration <= MAX_RECORD_SECONDS + 1);
      audio.onerror = () => done(true);
      audio.src = url;
    });
  }
}
