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
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatTabsModule } from '@angular/material/tabs';
import { Router, RouterLink } from '@angular/router';
import { AuthStore } from '@wiltech-labs/ngx-auth';

import { errorMessage } from '../../../core/api/api-error';
import { CardsApi, DeliveriesApi, OrdersApi, PrivacyApi } from '../../../core/api/ecards-api';
import {
  DELIVERY_STATUS_LABELS,
  ORDER_STATUS_LABELS,
  formatDateTime,
} from '../../../core/api/labels';
import { Card, cardDesign, Delivery, Order } from '../../../core/api/models';
import { formatMoney } from '../../../core/currency/currency.store';
import { GuestClaim } from '../../../core/guest/guest-claim';
import { CardThumb } from '../../../shared/card-thumb/card-thumb';
import { valueOf } from '../../../core/api/resource-value';

@Component({
  selector: 'app-my-cards-page',
  imports: [
    RouterLink,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatTabsModule,
    CardThumb,
  ],
  templateUrl: './my-cards-page.html',
  styleUrl: './my-cards-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class MyCardsPage {
  protected readonly cardDesign = cardDesign;
  private readonly cardsApi = inject(CardsApi);
  private readonly deliveriesApi = inject(DeliveriesApi);
  private readonly ordersApi = inject(OrdersApi);
  private readonly privacyApi = inject(PrivacyApi);
  private readonly router = inject(Router);
  private readonly claim = inject(GuestClaim);
  protected readonly auth = inject(AuthStore);

  protected readonly statusLabels = DELIVERY_STATUS_LABELS;
  protected readonly orderLabels = ORDER_STATUS_LABELS;
  protected readonly formatDateTime = formatDateTime;

  // Reload whenever sign-in state changes or guest cards are moved to the account.
  private readonly owner = computed(() => ({
    signedIn: this.auth.isSignedIn(),
    claim: this.claim.version(),
  }));
  protected readonly cards = resource({ params: this.owner, loader: () => this.cardsApi.list() });
  protected readonly cardsValue = computed(() => valueOf(this.cards));
  protected readonly deliveries = resource({
    params: this.owner,
    loader: () => this.deliveriesApi.list(),
  });
  protected readonly deliveriesValue = computed(() => valueOf(this.deliveries));
  protected readonly orders = resource({ params: this.owner, loader: () => this.ordersApi.list() });
  protected readonly ordersValue = computed(() => valueOf(this.orders));

  protected readonly drafts = computed(() =>
    (this.cardsValue() ?? []).filter((card) => card.status === 'DRAFT'),
  );
  protected readonly opened = computed(
    () => (this.deliveriesValue() ?? []).filter((d) => d.openedAt).length,
  );
  protected readonly error = signal<string | null>(null);
  protected readonly copied = signal<string | null>(null);

  /** "Opened" only while the card is still live; a switched-off or stopped card shows that instead. */
  protected showsOpened(delivery: Delivery): boolean {
    return !!delivery.openedAt && delivery.status === 'SENT';
  }

  protected money(order: Order): string {
    return formatMoney(order.totalAmount, order.currency);
  }

  protected viewerUrl(delivery: Delivery, preview = false): string {
    return `${location.origin}${delivery.viewPath}${preview ? '?preview=true' : ''}`;
  }

  protected async copyLink(delivery: Delivery): Promise<void> {
    await navigator.clipboard.writeText(this.viewerUrl(delivery));
    this.copied.set(delivery.id);
    setTimeout(() => this.copied.set(null), 2000);
  }

  protected readonly privacyMessage = signal<string | null>(null);

  protected async revoke(delivery: Delivery): Promise<void> {
    if (
      !confirm(
        `Switch off ${delivery.recipientName}'s link? They won't be able to open the card any more.`,
      )
    ) {
      return;
    }
    await this.run(() => this.deliveriesApi.revoke(delivery).then(() => this.deliveries.reload()));
  }

  protected async exportData(): Promise<void> {
    await this.run(async () => {
      const data = await this.privacyApi.export();
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const link = document.createElement('a');
      link.href = URL.createObjectURL(blob);
      link.download = `ecards-my-data-${data.exportedDate.slice(0, 10)}.json`;
      link.click();
      URL.revokeObjectURL(link.href);
    });
  }

  protected async eraseData(): Promise<void> {
    if (
      !confirm("Delete all your drafts and the pictures no bought card uses? This can't be undone.")
    ) {
      return;
    }
    await this.run(async () => {
      const erased = await this.privacyApi.erase();
      this.privacyMessage.set(
        `Deleted ${erased.draftsDeleted} draft(s) and ${erased.uploadsDeleted} picture(s).`,
      );
      this.cards.reload();
    });
  }

  protected async cancel(delivery: Delivery): Promise<void> {
    if (!confirm(`Stop the card to ${delivery.recipientName} from being sent?`)) return;
    await this.run(() => this.deliveriesApi.cancel(delivery).then(() => this.deliveries.reload()));
  }

  protected async remove(card: Card): Promise<void> {
    if (!confirm(`Delete the draft "${card.title}"?`)) return;
    await this.run(() => this.cardsApi.delete(card).then(() => this.cards.reload()));
  }

  protected async duplicate(card: Card): Promise<void> {
    await this.run(async () => {
      const copy = await this.cardsApi.duplicate(card);
      await this.router.navigate(['/design', copy.id]);
    });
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
