import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  resource,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';

import { TemplatesApi } from '../../../core/api/ecards-api';
import { CurrencyStore } from '../../../core/currency/currency.store';
import { CardStage } from '../../../shared/card-stage/card-stage';
import { CardThumb } from '../../../shared/card-thumb/card-thumb';
import { valueOf } from '../../../core/api/resource-value';

@Component({
  selector: 'app-home-page',
  imports: [RouterLink, MatButtonModule, MatIconModule, CardStage, CardThumb],
  templateUrl: './home-page.html',
  styleUrl: './home-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class HomePage {
  private readonly templatesApi = inject(TemplatesApi);
  protected readonly currency = inject(CurrencyStore);

  protected readonly templates = resource({ loader: () => this.templatesApi.list() });
  protected readonly templatesValue = computed(() => valueOf(this.templates));
  protected readonly featured = computed(() => this.templatesValue()?.slice(0, 4) ?? []);
  protected readonly hero = computed(() => this.templatesValue()?.[0] ?? null);
  protected readonly heroOpen = signal(false);
  protected readonly season = new Date().getFullYear();
  protected readonly fromPrice = computed(() => {
    const prices = (this.templatesValue() ?? []).map((template) =>
      this.currency.price(template.prices),
    );
    return prices.length ? this.currency.format(Math.min(...prices)) : null;
  });
}
