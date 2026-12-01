import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  input,
  resource,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { RouterLink } from '@angular/router';

import { errorMessage } from '../../../core/api/api-error';
import { ViewerApi } from '../../../core/api/ecards-api';
import { CardText } from '../../../shared/card3d/card-art';
import { CardStage } from '../../../shared/card-stage/card-stage';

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
  ],
  templateUrl: './viewer-page.html',
  styleUrl: './viewer-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ViewerPage {
  readonly token = input.required<string>();
  /** `?preview=true`: the sender looking, which doesn't count as opening it. */
  readonly preview = input<string | undefined>();

  private readonly viewerApi = inject(ViewerApi);
  private readonly reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

  protected readonly received = resource({
    params: () => ({ token: this.token(), preview: this.preview() === 'true' }),
    loader: ({ params }) => this.viewerApi.open(params.token, params.preview),
  });

  protected readonly stage = signal<Stage>('envelope');
  protected readonly cardOpen = signal(false);
  protected readonly reply = signal('');
  protected readonly sending = signal(false);
  protected readonly replyError = signal<string | null>(null);
  protected readonly sentReply = signal<string | null>(null);

  protected readonly text = computed<CardText | null>(() => {
    const received = this.received.value();
    if (!received) return null;
    return {
      frontText: received.card.frontText,
      insideMessage: received.card.insideMessage,
      signature: received.card.signature,
      font: received.card.font,
      recipientName: received.recipientName,
      personalMessage: received.personalMessage,
      senderName: received.senderName,
    };
  });
  protected readonly background = computed(() => {
    const palette = this.received.value()?.card.template.config.palette;
    return palette
      ? `radial-gradient(ellipse at 50% 20%, ${palette.cover} 0%, ${palette.sky} 65%)`
      : 'linear-gradient(#2a0509, #0b1a2e)';
  });

  protected openEnvelope(): void {
    if (this.stage() !== 'envelope') return;
    if (this.reducedMotion) {
      this.stage.set('card');
      this.cardOpen.set(true);
      return;
    }
    this.stage.set('opening');
    setTimeout(() => this.stage.set('card'), 1100);
    setTimeout(() => this.cardOpen.set(true), 2200);
  }

  protected async sendReply(): Promise<void> {
    const received = this.received.value();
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
