import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  computed,
  effect,
  inject,
  input,
  resource,
  signal,
  untracked,
} from '@angular/core';
import { TranslocoDirective } from '@jsverse/transloco';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { RouterLink } from '@angular/router';

import { BlockScope, cardDesign } from '../../../core/api/models';
import { errorMessage } from '../../../core/api/api-error';
import { LanguageStore } from '../../../core/i18n/language.store';
import { ViewerApi } from '../../../core/api/ecards-api';
import { CardText } from '../../../shared/card3d/card-art';
import { apiUrl } from '../../../core/api/api-url';
import { MusicBox } from '../../../shared/card-audio/music-box';
import { CardStage } from '../../../shared/card-stage/card-stage';
import { valueOf } from '../../../core/api/resource-value';

type Stage = 'envelope' | 'opening' | 'card';

/** What a recipient sees from the link in their email. No account needed. */
@Component({
  selector: 'app-viewer-page',
  imports: [
    RouterLink,
    MatButtonModule,
    MatFormFieldModule,
    MatInputModule,
    MatProgressSpinnerModule,
    CardStage,
    TranslocoDirective,
  ],
  templateUrl: './viewer-page.html',
  styleUrl: './viewer-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ViewerPage {
  protected readonly cardDesign = cardDesign;
  readonly token = input.required<string>();
  /** `?preview=true`: the sender looking, which doesn't count as opening it. */
  readonly preview = input<string | undefined>();
  /** `?unsubscribe=1`: arrived from the email's opt-out link. */
  readonly unsubscribe = input<string | undefined>();

  private readonly viewerApi = inject(ViewerApi);
  private readonly language = inject(LanguageStore);
  private readonly reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  private readonly music = new MusicBox();
  private voice: HTMLAudioElement | null = null;

  /** True when the card has music or a voice message, so the sound button shows. */
  protected readonly hasSound = computed(() => {
    const card = this.receivedValue()?.card;
    return !!card && (!!card.music || !!card.voiceMedia);
  });
  protected readonly muted = signal(false);
  protected readonly voicePlaying = signal(false);

  constructor() {
    inject(DestroyRef).onDestroy(() => {
      this.music.dispose();
      this.voice?.pause();
      this.language.restore();
    });
    // The page speaks the card's language (a Greek card opens in Greek),
    // without changing the visitor's own choice for the rest of the site.
    effect(() => {
      const language = this.receivedValue()?.card.language;
      if (language) untracked(() => this.language.use(language));
    });
  }

  protected readonly received = resource({
    // The sender previewing, or someone arriving only to opt out, doesn't count as opening the card.
    params: () => ({
      token: this.token(),
      preview: this.preview() === 'true' || this.unsubscribe() === '1',
    }),
    loader: ({ params }) => this.viewerApi.open(params.token, params.preview),
  });
  protected readonly receivedValue = computed(() => valueOf(this.received));

  protected readonly stage = signal<Stage>('envelope');
  protected readonly cardOpen = signal(false);
  protected readonly reply = signal('');
  protected readonly sending = signal(false);
  protected readonly replyError = signal<string | null>(null);
  protected readonly sentReply = signal<string | null>(null);

  protected readonly optOutOpen = signal(false);
  protected readonly showOptOut = computed(() => this.optOutOpen() || this.unsubscribe() === '1');
  protected readonly blocking = signal(false);
  protected readonly blocked = signal<{ scope: BlockScope; senderName: string } | null>(null);
  protected readonly blockError = signal<string | null>(null);

  protected readonly text = computed<CardText | null>(() => {
    const received = this.receivedValue();
    if (!received) return null;
    return {
      frontText: received.card.frontText,
      insideMessage: received.card.insideMessage,
      signature: received.card.signature,
      font: received.card.font,
      recipientName: received.recipientName,
      personalMessage: received.personalMessage,
      senderName: received.senderName,
      language: received.card.language,
    };
  });
  protected readonly background = computed(() => {
    const palette = this.receivedValue()?.card.template.config.palette;
    return palette
      ? `radial-gradient(ellipse at 50% 20%, ${palette.cover} 0%, ${palette.sky} 65%)`
      : 'linear-gradient(#2a0509, #0b1a2e)';
  });

  protected openEnvelope(): void {
    if (this.stage() !== 'envelope') return;
    // The tap is what lets the browser play sound, so the music starts here.
    this.startMusic();
    if (this.reducedMotion) {
      this.stage.set('card');
      this.cardOpen.set(true);
      this.playVoice();
      return;
    }
    this.stage.set('opening');
    setTimeout(() => this.stage.set('card'), 1100);
    setTimeout(() => {
      this.cardOpen.set(true);
      this.playVoice();
    }, 2200);
  }

  protected toggleMute(): void {
    const muted = !this.muted();
    this.muted.set(muted);
    if (muted) {
      this.music.stop();
      this.voice?.pause();
    } else {
      this.startMusic();
    }
  }

  /** Play the sender's voice message (again), softening the music under it. */
  protected playVoice(): void {
    const sound = this.receivedValue()?.card.voiceMedia;
    if (!sound || this.muted()) return;
    if (!this.voice) {
      this.voice = new Audio(apiUrl(sound.href));
      this.voice.crossOrigin = 'anonymous';
      this.voice.onplay = () => {
        this.voicePlaying.set(true);
        this.music.duck(true);
      };
      const finished = () => {
        this.voicePlaying.set(false);
        this.music.duck(false);
      };
      this.voice.onended = finished;
      this.voice.onpause = finished;
    }
    this.voice.currentTime = 0;
    this.voice.play().catch(() => this.voicePlaying.set(false));
  }

  private startMusic(): void {
    const card = this.receivedValue()?.card;
    if (card?.music && !this.muted()) this.music.play(card.music, card.musicVolume);
  }

  protected async block(scope: BlockScope): Promise<void> {
    this.blocking.set(true);
    this.blockError.set(null);
    try {
      this.blocked.set(await this.viewerApi.block(this.token(), scope));
    } catch (error) {
      this.blockError.set(errorMessage(error));
    } finally {
      this.blocking.set(false);
    }
  }

  protected async sendReply(): Promise<void> {
    const received = this.receivedValue();
    const message = this.reply().trim();
    if (!received || !message || this.sending()) return;
    this.sending.set(true);
    this.replyError.set(null);
    try {
      await this.viewerApi.reply(received, message);
      this.sentReply.set(message);
      this.reply.set('');
    } catch (error) {
      this.replyError.set(errorMessage(error));
    } finally {
      this.sending.set(false);
    }
  }
}
