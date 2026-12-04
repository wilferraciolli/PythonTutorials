import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';

import { FrontArt, Occasion, TemplateConfig } from '../../../../core/api/models';
import { CardThumb } from '../../../../shared/card-thumb/card-thumb';
import { TranslocoDirective } from '@jsverse/transloco';

const ARTWORK: { value: FrontArt; label: string; occasion: Occasion }[] = [
  { value: 'tree', label: 'Christmas tree', occasion: 'CHRISTMAS' },
  { value: 'snowman', label: 'Snowman', occasion: 'CHRISTMAS' },
  { value: 'bauble', label: 'Bauble', occasion: 'CHRISTMAS' },
  { value: 'reindeer', label: 'Reindeer', occasion: 'CHRISTMAS' },
  { value: 'star', label: 'Star', occasion: 'CHRISTMAS' },
  { value: 'wreath', label: 'Wreath', occasion: 'CHRISTMAS' },
  { value: 'gift', label: 'Presents', occasion: 'CHRISTMAS' },
  { value: 'cabin', label: 'Snowy cabin', occasion: 'CHRISTMAS' },
  { value: 'fireworks', label: 'Fireworks', occasion: 'NEW_YEAR' },
  { value: 'champagne', label: 'Champagne', occasion: 'NEW_YEAR' },
  { value: 'clock', label: 'Midnight clock', occasion: 'NEW_YEAR' },
  { value: 'balloons', label: 'Balloons', occasion: 'NEW_YEAR' },
  { value: 'grumpy_cloud', label: 'Grumpy cloud', occasion: 'CHRISTMAS' },
  { value: 'raccoon', label: 'Cheeky raccoon', occasion: 'CHRISTMAS' },
  { value: 'naughty_list', label: 'Naughty list', occasion: 'CHRISTMAS' },
  { value: 'socks', label: 'Socks', occasion: 'CHRISTMAS' },
  { value: 'resolutions', label: 'Resolutions', occasion: 'NEW_YEAR' },
  { value: 'sleepy_moon', label: 'Sleepy moon', occasion: 'NEW_YEAR' },
];

/** The animated artwork on the cover: the template's own, or any of the others. */
@Component({
  selector: 'app-artwork-picker',
  imports: [CardThumb, TranslocoDirective],
  templateUrl: './artwork-picker.html',
  styleUrl: './artwork-picker.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ArtworkPicker {
  /** The template's design, with its own artwork. */
  readonly design = input.required<TemplateConfig>();
  readonly selected = input.required<FrontArt>();
  readonly disabled = input(false);
  /** The artwork picked, or null for the template's own. */
  readonly choose = output<FrontArt | null>();

  /** The card's own occasion's artworks first (a New Year card shows fireworks before snowmen). */
  protected readonly options = computed(() => {
    const own =
      ARTWORK.find((art) => art.value === this.design().frontArt)?.occasion ?? 'CHRISTMAS';
    return [...ARTWORK]
      .sort((a, b) => Number(b.occasion === own) - Number(a.occasion === own))
      .map((art) => ({
        ...art,
        own: art.value === this.design().frontArt,
        design: { ...this.design(), frontArt: art.value },
      }));
  });

  protected pick(art: FrontArt): void {
    if (this.disabled()) return;
    this.choose.emit(art === this.design().frontArt ? null : art);
  }
}
