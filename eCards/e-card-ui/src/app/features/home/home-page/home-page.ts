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
import { TranslocoDirective } from '@jsverse/transloco';

import { TemplatesApi } from '../../../core/api/ecards-api';
import { CurrencyStore } from '../../../core/currency/currency.store';
import { LanguageStore } from '../../../core/i18n/language.store';
import { CardStage } from '../../../shared/card-stage/card-stage';
import { CardThumb } from '../../../shared/card-thumb/card-thumb';
import { valueOf } from '../../../core/api/resource-value';

@Component({
  selector: 'app-home-page',
  imports: [RouterLink, MatButtonModule, MatIconModule, CardStage, CardThumb, TranslocoDirective],
  templateUrl: './home-page.html',
  styleUrl: './home-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class HomePage {
  private readonly templatesApi = inject(TemplatesApi);
  protected readonly currency = inject(CurrencyStore);

  protected readonly language = inject(LanguageStore);

  protected readonly templates = resource({
    params: () => this.language.language(),
    loader: ({ params }) => this.templatesApi.list(null, null, params),
  });
  protected readonly templatesValue = computed(() => valueOf(this.templates));
  protected readonly featured = computed(
    () =>
      this.templatesValue()
        ?.filter((template) => template.occasion === 'CHRISTMAS')
        .slice(0, 4) ?? [],
  );
  protected readonly newYear = computed(
    () => this.templatesValue()?.filter((template) => template.occasion === 'NEW_YEAR') ?? [],
  );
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
