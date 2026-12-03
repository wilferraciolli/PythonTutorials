import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  ElementRef,
  afterNextRender,
  inject,
  signal,
  viewChild,
} from '@angular/core';

import { LanguageStore } from '../../core/i18n/language.store';
import { TurnstileStore, loadTurnstile } from '../../core/turnstile/turnstile';

/** Cloudflare's "are you human?" box; fills TurnstileStore.token when passed. */
@Component({
  selector: 'app-turnstile-widget',
  templateUrl: './turnstile-widget.html',
  styleUrl: './turnstile-widget.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class TurnstileWidget {
  private readonly store = inject(TurnstileStore);
  private readonly language = inject(LanguageStore);
  private readonly host = viewChild.required<ElementRef<HTMLElement>>('host');
  protected readonly error = signal<string | null>(null);
  private widgetId: string | null = null;

  constructor() {
    const destroyRef = inject(DestroyRef);
    afterNextRender(() => {
      loadTurnstile()
        .then((turnstile) => {
          this.widgetId = turnstile.render(this.host().nativeElement, {
            sitekey: this.store.siteKey,
            action: 'checkout',
            callback: (token: string) => this.store.token.set(token),
            'expired-callback': () => this.store.token.set(null),
            'error-callback': () => this.store.token.set(null),
          });
          destroyRef.onDestroy(() => this.widgetId && turnstile.remove(this.widgetId));
        })
        .catch(() => this.error.set(this.language.t('common.robotCheck')));
    });
    destroyRef.onDestroy(() => this.store.token.set(null));
  }
}
