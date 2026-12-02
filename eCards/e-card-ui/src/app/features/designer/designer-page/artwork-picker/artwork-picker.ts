import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';

import { FrontArt, TemplateConfig } from '../../../../core/api/models';
import { CardThumb } from '../../../../shared/card-thumb/card-thumb';

const ARTWORK: { value: FrontArt; label: string }[] = [
  { value: 'tree', label: 'Christmas tree' },
  { value: 'snowman', label: 'Snowman' },
  { value: 'bauble', label: 'Bauble' },
  { value: 'reindeer', label: 'Reindeer' },
  { value: 'star', label: 'Star' },
  { value: 'wreath', label: 'Wreath' },
  { value: 'gift', label: 'Presents' },
  { value: 'cabin', label: 'Snowy cabin' },
];

/** The animated artwork on the cover: the template's own, or any of the others. */
@Component({
  selector: 'app-artwork-picker',
  imports: [CardThumb],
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

  protected readonly options = computed(() =>
    ARTWORK.map((art) => ({
      ...art,
      own: art.value === this.design().frontArt,
      design: { ...this.design(), frontArt: art.value },
    })),
  );

  protected pick(art: FrontArt): void {
    if (this.disabled()) return;
    this.choose.emit(art === this.design().frontArt ? null : art);
  }
}
