import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  ElementRef,
  afterNextRender,
  inject,
  input,
  viewChild,
} from '@angular/core';

import { CardFont, TemplateConfig } from '../../core/api/models';
import { FACE_HEIGHT, FACE_WIDTH, loadCardFonts, paintFront } from '../card3d/card-art';

const SCALE = 0.5;
const FPS = 15;

/** A card's front cover as a small animated picture (gallery tiles, lists). */
@Component({
  selector: 'app-card-thumb',
  templateUrl: './card-thumb.html',
  styleUrl: './card-thumb.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class CardThumb {
  readonly design = input.required<TemplateConfig>();
  readonly frontText = input('');
  readonly font = input<CardFont | null>(null);
  readonly label = input('');

  protected readonly width = FACE_WIDTH * SCALE;
  protected readonly height = FACE_HEIGHT * SCALE;
  private readonly canvas = viewChild.required<ElementRef<HTMLCanvasElement>>('canvas');

  constructor() {
    const destroyRef = inject(DestroyRef);
    let frame = 0;
    let visible = true;
    let observer: IntersectionObserver | null = null;

    afterNextRender(() => {
      const canvas = this.canvas().nativeElement;
      const ctx = canvas.getContext('2d')!;
      const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
      const started = performance.now() - Math.random() * 5000;
      let last = 0;

      observer = new IntersectionObserver(([entry]) => (visible = entry.isIntersecting));
      observer.observe(canvas);

      const paint = (now: number) => {
        if (visible && now - last > 1000 / FPS) {
          last = now;
          const design = this.design();
          ctx.setTransform(SCALE, 0, 0, SCALE, 0, 0);
          paintFront(
            ctx,
            design,
            {
              frontText: this.frontText() || design.defaultFrontText || '',
              insideMessage: '',
              signature: '',
              font: this.font() ?? design.font,
            },
            reduced ? 0 : (now - started) / 1000,
            null,
          );
        }
        if (!reduced) frame = requestAnimationFrame(paint);
      };
      loadCardFonts().then(() => (last = 0));
      frame = requestAnimationFrame(paint);
    });

    destroyRef.onDestroy(() => {
      cancelAnimationFrame(frame);
      observer?.disconnect();
    });
  }
}
