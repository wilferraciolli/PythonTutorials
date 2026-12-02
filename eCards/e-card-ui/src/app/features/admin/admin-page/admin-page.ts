import { HttpErrorResponse } from '@angular/common/http';
import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  resource,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';

import { errorMessage } from '../../../core/api/api-error';
import { apiUrl } from '../../../core/api/api-url';
import { AdminApi } from '../../../core/api/ecards-api';
import { ORDER_STATUS_LABELS, formatDateTime } from '../../../core/api/labels';
import { CardTemplate, Media, Order } from '../../../core/api/models';
import { formatMoney } from '../../../core/currency/currency.store';
import { valueOf } from '../../../core/api/resource-value';

/** Admins: publish templates, set prices, refund orders. The API enforces the ADMIN role. */
@Component({
  selector: 'app-admin-page',
  imports: [MatButtonModule, MatProgressSpinnerModule, MatSlideToggleModule],
  templateUrl: './admin-page.html',
  styleUrl: './admin-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AdminPage {
  private readonly adminApi = inject(AdminApi);
  protected readonly orderLabels = ORDER_STATUS_LABELS;
  protected readonly formatDateTime = formatDateTime;

  protected readonly templates = resource({ loader: () => this.adminApi.templates() });
  protected readonly templatesValue = computed(() => valueOf(this.templates));
  protected readonly orders = resource({ loader: () => this.adminApi.orders() });
  protected readonly ordersValue = computed(() => valueOf(this.orders));
  protected readonly uploads = resource({ loader: () => this.adminApi.uploads() });
  protected readonly uploadsValue = computed(() => valueOf(this.uploads));
  protected readonly forbidden = computed(() => {
    const error = this.templates.error();
    return error instanceof HttpErrorResponse && error.status === 403;
  });
  protected readonly revenue = computed(() => {
    const totals = { GBP: 0, EUR: 0 };
    for (const order of this.ordersValue() ?? []) {
      if (order.status === 'PAID') totals[order.currency] += order.totalAmount;
    }
    return `${formatMoney(totals.GBP, 'GBP')} · ${formatMoney(totals.EUR, 'EUR')}`;
  });
  protected readonly error = signal<string | null>(null);

  protected money(order: Order): string {
    return formatMoney(order.totalAmount, order.currency);
  }

  protected async togglePublished(template: CardTemplate, isPublished: boolean): Promise<void> {
    await this.run(() =>
      this.adminApi.updateTemplate(template, { isPublished }).then(() => this.templates.reload()),
    );
  }

  protected async savePrice(
    template: CardTemplate,
    currency: 'priceGbp' | 'priceEur',
    value: string,
  ): Promise<void> {
    const amount = Number(value);
    if (!Number.isFinite(amount) || amount < 0) return;
    await this.run(() =>
      this.adminApi
        .updateTemplate(template, { [currency]: amount })
        .then(() => this.templates.reload()),
    );
  }

  protected src(href: string): string {
    return apiUrl(href);
  }

  protected async takeDown(media: Media): Promise<void> {
    if (
      !confirm(
        'Take this picture down? It disappears from every card, including ones already sent.',
      )
    ) {
      return;
    }
    await this.run(() => this.adminApi.removeUpload(media).then(() => this.uploads.reload()));
  }

  protected async refund(order: Order): Promise<void> {
    if (!confirm(`Refund ${this.money(order)} to ${order.senderEmail} and stop unsent cards?`))
      return;
    await this.run(() => this.adminApi.refund(order).then(() => this.orders.reload()));
  }

  private async run(action: () => Promise<unknown>): Promise<void> {
    this.error.set(null);
    try {
      await action();
    } catch (error) {
      this.error.set(errorMessage(error));
    }
  }
}
