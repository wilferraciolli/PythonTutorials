import { TranslocoDirective } from '@jsverse/transloco';
import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  input,
  linkedSignal,
  resource,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatButtonToggleModule } from '@angular/material/button-toggle';
import { RouterLink } from '@angular/router';

import { TemplatesApi } from '../../../core/api/ecards-api';
import { Occasion, TemplateCategory } from '../../../core/api/models';
import { LanguageStore } from '../../../core/i18n/language.store';
import { CurrencyStore } from '../../../core/currency/currency.store';
import { CardThumb } from '../../../shared/card-thumb/card-thumb';
import { valueOf } from '../../../core/api/resource-value';
import { seasonalOccasion } from '../../send/send-schedule';

@Component({
  selector: 'app-gallery-page',
  imports: [TranslocoDirective, RouterLink, MatButtonModule, MatButtonToggleModule, CardThumb],
  templateUrl: './gallery-page.html',
  styleUrl: './gallery-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class GalleryPage {
  /** `?occasion=NEW_YEAR` from a link; otherwise whichever fits the date. */
  readonly occasionParam = input<string | undefined>(undefined, { alias: 'occasion' });

  private readonly templatesApi = inject(TemplatesApi);
  protected readonly currency = inject(CurrencyStore);

  private readonly language = inject(LanguageStore);

  // Labels are translation keys: `category.ALL`, `occasion.CHRISTMAS`…
  protected readonly categories: { value: TemplateCategory | ''; key: string }[] = [
    { value: '', key: 'ALL' },
    { value: 'CLASSIC', key: 'CLASSIC' },
    { value: 'ELEGANT', key: 'ELEGANT' },
    { value: 'FUN', key: 'FUN' },
    { value: 'KIDS', key: 'KIDS' },
    { value: 'BANTER', key: 'BANTER' },
  ];
  protected readonly occasions: Occasion[] = ['CHRISTMAS', 'NEW_YEAR'];
  protected readonly occasion = linkedSignal<Occasion>(() =>
    this.occasionParam() === 'NEW_YEAR' || this.occasionParam() === 'CHRISTMAS'
      ? (this.occasionParam() as Occasion)
      : seasonalOccasion(),
  );
  protected readonly category = signal<TemplateCategory | ''>('');
  protected readonly templates = resource({
    params: () => ({
      category: this.category(),
      occasion: this.occasion(),
      language: this.language.language(),
    }),
    loader: ({ params }) =>
      this.templatesApi.list(params.category || null, params.occasion, params.language),
  });
  protected readonly templatesValue = computed(() => valueOf(this.templates));
}
