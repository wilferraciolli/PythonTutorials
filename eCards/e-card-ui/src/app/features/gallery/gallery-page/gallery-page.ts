import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  resource,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatButtonToggleModule } from '@angular/material/button-toggle';
import { RouterLink } from '@angular/router';

import { TemplatesApi } from '../../../core/api/ecards-api';
import { TemplateCategory } from '../../../core/api/models';
import { CurrencyStore } from '../../../core/currency/currency.store';
import { CardThumb } from '../../../shared/card-thumb/card-thumb';
import { valueOf } from '../../../core/api/resource-value';

@Component({
  selector: 'app-gallery-page',
  imports: [RouterLink, MatButtonModule, MatButtonToggleModule, CardThumb],
  templateUrl: './gallery-page.html',
  styleUrl: './gallery-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class GalleryPage {
  private readonly templatesApi = inject(TemplatesApi);
  protected readonly currency = inject(CurrencyStore);

  protected readonly categories: { value: TemplateCategory | ''; label: string }[] = [
    { value: '', label: 'All' },
    { value: 'CLASSIC', label: 'Classic' },
    { value: 'ELEGANT', label: 'Elegant' },
    { value: 'FUN', label: 'Fun' },
    { value: 'KIDS', label: 'Kids' },
  ];
  protected readonly category = signal<TemplateCategory | ''>('');
  protected readonly templates = resource({
    params: () => ({ category: this.category() }),
    loader: ({ params }) => this.templatesApi.list(params.category || null),
  });
  protected readonly templatesValue = computed(() => valueOf(this.templates));
}
