import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  ElementRef,
  afterNextRender,
  computed,
  effect,
  inject,
  input,
  model,
  signal,
  viewChild,
} from '@angular/core';

import { TranslocoDirective } from '@jsverse/transloco';

import { apiUrl } from '../../core/api/api-url';
import { LanguageStore } from '../../core/i18n/language.store';
import { CardEffects, MediaRef, TemplateConfig } from '../../core/api/models';
import {
  CardText,
  loadCardFonts,
  paintFront,
  paintInsideLeft,
  paintInsideRight,
} from '../card3d/card-art';
import { CardScene } from '../card3d/card-scene';
import { FrameSource, loadFrameSource } from '../card3d/media-source';

/**
 * A card on stage: the 3D card when WebGL is available, else the same faces
 * as flat pictures with a simple open/close. Tap the card (or the button) to
 * open it.
 */
@Component({
  imports: [TranslocoDirective],
  selector: 'app-card-stage',
  templateUrl: './card-stage.html',
  styleUrl: './card-stage.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class CardStage {
  private readonly language = inject(LanguageStore);
  readonly design = input.required<TemplateConfig>();
  readonly text = input.required<CardText>();
  readonly effects = input<CardEffects>({ snow: true, sparkles: false });
  readonly frontMedia = input<MediaRef | null>(null);
  readonly insideMedia = input<MediaRef | null>(null);
  readonly open = model(false);
  readonly interactive = input(true);
  readonly showControls = input(true);

  protected readonly supports3d = CardScene.isSupported();
  protected readonly skyStyle = computed(() => {
    const palette = this.design().palette;
    return `radial-gradient(ellipse at 50% 30%, ${palette.cover}55 0%, ${palette.sky} 70%)`;
  });
  protected readonly isAurora = computed(() => this.design().scene === 'aurora');
  protected readonly isStarry = computed(
    () => this.design().scene === 'starry' || this.design().scene === 'aurora',
  );
  protected readonly label = computed(() =>
    this.language.t('card.label', { text: this.text().frontText }),
  );

  private readonly host = viewChild<ElementRef<HTMLElement>>('host');
  private readonly front2d = viewChild<ElementRef<HTMLCanvasElement>>('front2d');
  private readonly left2d = viewChild<ElementRef<HTMLCanvasElement>>('left2d');
  private readonly right2d = viewChild<ElementRef<HTMLCanvasElement>>('right2d');

  private readonly frontSource = signal<FrameSource | null>(null);
  private readonly insideSource = signal<FrameSource | null>(null);
  private readonly fontsReady = signal(false);
  private scene: CardScene | null = null;
  private frame2d = 0;

  constructor() {
    const destroyRef = inject(DestroyRef);
    loadCardFonts().then(() => this.fontsReady.set(true));

    this.trackMedia(this.frontMedia, this.frontSource);
    this.trackMedia(this.insideMedia, this.insideSource);

    afterNextRender(() => {
      const host = this.host()?.nativeElement;
      if (this.supports3d && host) {
        this.scene = new CardScene(host, this.interactive());
        this.scene.onToggle = (open) => this.open.set(open);
        this.syncScene();
        this.scene.setOpen(this.open(), false);
      } else {
        this.start2d();
      }
    });

    // Push inputs into the WebGL scene: a DOM/render side effect.
    effect(() => {
      this.fontsReady();
      this.syncScene();
    });
    effect(() => {
      const open = this.open();
      if (this.scene && this.scene.isOpen !== open) this.scene.setOpen(open);
    });

    destroyRef.onDestroy(() => {
      cancelAnimationFrame(this.frame2d);
      this.scene?.dispose();
      this.frontSource()?.dispose();
      this.insideSource()?.dispose();
    });
  }

  protected toggle(): void {
    this.open.update((open) => !open);
  }

  private syncScene(): void {
    const state = {
      design: this.design(),
      text: this.text(),
      effects: this.effects(),
      frontMedia: this.frontSource(),
      insideMedia: this.insideSource(),
    };
    this.scene?.update(state);
  }

  /** Load (and replace) the drawable behind a media input whenever its href changes. */
  private trackMedia(
    media: () => MediaRef | null,
    target: ReturnType<typeof signal<FrameSource | null>>,
  ): void {
    let current: string | null = null;
    effect((onCleanup) => {
      const ref = media();
      const href = ref ? apiUrl(ref.href) : null;
      if (href === current) return;
      current = href;
      let cancelled = false;
      onCleanup(() => (cancelled = true));
      const previous = target();
      if (!ref || !href) {
        target.set(null);
        previous?.dispose();
        return;
      }
      loadFrameSource(href, ref.contentType)
        .then((source) => {
          if (cancelled) return source.dispose();
          target.set(source);
          previous?.dispose();
        })
        .catch(() => target.set(null));
    });
  }

  private start2d(): void {
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const started = performance.now();
    const paint = () => {
      const t = reduced ? 0 : (performance.now() - started) / 1000;
      const design = { ...this.design() };
      const text = this.text();
      const front = this.front2d()?.nativeElement.getContext('2d');
      const left = this.left2d()?.nativeElement.getContext('2d');
      const right = this.right2d()?.nativeElement.getContext('2d');
      if (front) paintFront(front, design, text, t, this.frontSource());
      if (left) paintInsideLeft(left, design, text, t, this.insideSource());
      if (right) paintInsideRight(right, design, text);
      if (!reduced) this.frame2d = requestAnimationFrame(paint);
    };
    paint();
  }
}
