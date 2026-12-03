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
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { Router, RouterLink } from '@angular/router';
import { TranslocoDirective } from '@jsverse/transloco';

import { errorMessage } from '../../../core/api/api-error';
import { CardsApi, TemplatesApi } from '../../../core/api/ecards-api';
import { CurrencyStore } from '../../../core/currency/currency.store';
import { LanguageStore } from '../../../core/i18n/language.store';
import { CardText } from '../../../shared/card3d/card-art';
import { CardStage } from '../../../shared/card-stage/card-stage';
import { valueOf } from '../../../core/api/resource-value';

@Component({
  selector: 'app-template-page',
  imports: [
    RouterLink,
    TranslocoDirective,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    CardStage,
  ],
  templateUrl: './template-page.html',
  styleUrl: './template-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class TemplatePage {
  readonly templateId = input.required<string>();

  private readonly templatesApi = inject(TemplatesApi);
  private readonly cardsApi = inject(CardsApi);
  private readonly router = inject(Router);
  protected readonly currency = inject(CurrencyStore);
  private readonly language = inject(LanguageStore);

  protected readonly template = resource({
    params: () => ({ id: this.templateId(), language: this.language.language() }),
    loader: ({ params }) => this.templatesApi.get(params.id, params.language),
  });
  protected readonly templateValue = computed(() => valueOf(this.template));
  protected readonly open = signal(false);
  protected readonly creating = signal(false);
  protected readonly error = signal<string | null>(null);

  protected readonly sample = computed<CardText | null>(() => {
    const template = this.templateValue();
    if (!template) return null;
    return {
      frontText: template.config.defaultFrontText ?? this.language.t('card.defaultGreeting'),
      insideMessage: template.config.defaultMessage ?? '',
      signature: this.language.t('card.defaultSignature'),
      font: template.config.font,
      language: this.language.language(),
    };
  });

  protected async personalise(): Promise<void> {
    const template = this.templateValue();
    if (!template || this.creating()) return;
    this.creating.set(true);
    this.error.set(null);
    try {
      const card = await this.cardsApi.create(
        template.id,
        this.language.language(),
        template.links['createCard'],
      );
      await this.router.navigate(['/design', card.id]);
    } catch (error) {
      this.error.set(errorMessage(error));
    } finally {
      this.creating.set(false);
    }
  }
}
