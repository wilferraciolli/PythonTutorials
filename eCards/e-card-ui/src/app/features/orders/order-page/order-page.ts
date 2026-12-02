import {
  ChangeDetectionStrategy,
  Component,
  computed,
  DestroyRef,
  inject,
  input,
  resource,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { RouterLink } from '@angular/router';

import { OrdersApi } from '../../../core/api/ecards-api';
import {
  DELIVERY_STATUS_LABELS,
  ORDER_STATUS_LABELS,
  formatDateTime,
} from '../../../core/api/labels';
import { Order } from '../../../core/api/models';
import { formatMoney } from '../../../core/currency/currency.store';
import { valueOf } from '../../../core/api/resource-value';

const CONFIRM_ATTEMPTS = 6;
const CONFIRM_INTERVAL_MS = 2000;

@Component({
  selector: 'app-order-page',
  imports: [RouterLink, MatButtonModule, MatIconModule, MatProgressSpinnerModule],
  templateUrl: './order-page.html',
  styleUrl: './order-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class OrderPage {
  readonly orderId = input.required<string>();
  /** `?checkout=success` when coming back from payment. */
  readonly checkout = input<string | undefined>();

  private readonly ordersApi = inject(OrdersApi);
  protected readonly statusLabels = DELIVERY_STATUS_LABELS;
  protected readonly orderLabels = ORDER_STATUS_LABELS;
  protected readonly formatDateTime = formatDateTime;
  protected readonly confirming = signal(false);

  protected readonly order = resource({
    params: () => ({ id: this.orderId(), checkout: this.checkout() }),
    loader: async ({ params }) => {
      const order = await this.ordersApi.get(params.id);
      if (order.status === 'PENDING' && params.checkout === 'success') {
        // Back from Stripe: the webhook may not have arrived yet, so ask.
        void this.confirm(order);
      }
      return order;
    },
  });
  protected readonly orderValue = computed(() => valueOf(this.order));

  private timer: ReturnType<typeof setTimeout> | null = null;

  constructor() {
    inject(DestroyRef).onDestroy(() => this.timer && clearTimeout(this.timer));
  }

  protected money(order: Order, amount: number): string {
    return formatMoney(amount, order.currency);
  }

  private async confirm(order: Order, attempt = 1): Promise<void> {
    this.confirming.set(true);
    try {
      const confirmed = await this.ordersApi.confirm(order);
      this.order.set(confirmed);
      if (confirmed.status === 'PENDING' && attempt < CONFIRM_ATTEMPTS) {
        this.timer = setTimeout(
          () => void this.confirm(confirmed, attempt + 1),
          CONFIRM_INTERVAL_MS,
        );
        return;
      }
    } catch {
      // the page still shows the order; reloading tries again
    }
    this.confirming.set(false);
  }
}
