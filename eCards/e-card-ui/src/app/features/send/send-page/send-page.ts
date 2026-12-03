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
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { Router, RouterLink } from '@angular/router';
import { AuthStore } from '@wiltech-labs/ngx-auth';
import { TranslocoDirective } from '@jsverse/transloco';

import { errorMessage } from '../../../core/api/api-error';
import { CardsApi, TemplatesApi } from '../../../core/api/ecards-api';
import { cardDesign, Currency } from '../../../core/api/models';
import { CurrencyStore } from '../../../core/currency/currency.store';
import { LanguageStore } from '../../../core/i18n/language.store';
import { TurnstileStore } from '../../../core/turnstile/turnstile';
import { CardThumb } from '../../../shared/card-thumb/card-thumb';
import { TurnstileWidget } from '../../../shared/turnstile-widget/turnstile-widget';
import {
  EMAIL_PATTERN,
  defaultSendTime,
  localToUtcIso,
  toDateInput,
  toTimeInput,
} from '../send-schedule';
import { valueOf } from '../../../core/api/resource-value';

interface RecipientRow {
  key: number;
  name: string;
  email: string;
  personalMessage: string;
}

const MAX_RECIPIENTS = 25;
const SENDER_KEY = 'ecards.sender';

@Component({
  selector: 'app-send-page',
  imports: [
    TranslocoDirective,
    RouterLink,
    MatButtonModule,
    MatButtonToggleModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    MatProgressSpinnerModule,
    CardThumb,
    TurnstileWidget,
  ],
  templateUrl: './send-page.html',
  styleUrl: './send-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class SendPage {
  protected readonly cardDesign = cardDesign;
  readonly cardId = input.required<string>();
  /** `?checkout=cancelled` when the buyer comes back from Stripe without paying. */
  readonly checkout = input<string | undefined>();

  private readonly cardsApi = inject(CardsApi);
  private readonly language = inject(LanguageStore);
  private readonly templatesApi = inject(TemplatesApi);
  private readonly router = inject(Router);
  private readonly auth = inject(AuthStore);
  protected readonly turnstile = inject(TurnstileStore);
  /** Guests confirm they're human (when a Turnstile site key is set). */
  protected readonly needsRobotCheck = computed(
    () => !!this.turnstile.siteKey && !this.auth.isSignedIn(),
  );
  /** Bumped to show a fresh robot check after a failed attempt (each token works once). */
  protected readonly robotCheckRound = signal(0);
  protected readonly currency = inject(CurrencyStore);

  protected readonly card = resource({
    params: () => ({ id: this.cardId() }),
    loader: ({ params }) => this.cardsApi.get(params.id),
  });
  protected readonly cardValue = computed(() => valueOf(this.card));
  protected readonly template = resource({
    params: () => {
      const card = this.cardValue();
      return card ? { id: card.template.id } : undefined;
    },
    loader: ({ params }) => this.templatesApi.get(params.id),
  });
  protected readonly templateValue = computed(() => valueOf(this.template));

  private readonly rememberedSender = JSON.parse(localStorage.getItem(SENDER_KEY) ?? '{}') as {
    name?: string;
    email?: string;
  };
  protected readonly senderName = linkedSignal(
    () => this.auth.user()?.fullName || this.rememberedSender.name || '',
  );
  protected readonly senderEmail = linkedSignal(
    () => this.auth.user()?.primaryEmailAddress?.emailAddress || this.rememberedSender.email || '',
  );

  private nextKey = 1;
  protected readonly recipients = signal<RecipientRow[]>([this.blankRow()]);
  protected readonly when = signal<'now' | 'later'>('now');
  // Christmas morning for Christmas cards, midnight on 1 January for New Year ones.
  private readonly defaultTime = computed(() =>
    defaultSendTime(new Date(), this.templateValue()?.occasion),
  );
  protected readonly sendDate = linkedSignal(() => toDateInput(this.defaultTime()));
  protected readonly sendTime = linkedSignal(() => toTimeInput(this.defaultTime()));
  protected readonly minDate = toDateInput(new Date());
  protected readonly timeZone = Intl.DateTimeFormat().resolvedOptions().timeZone;

  protected readonly submitting = signal(false);
  protected readonly submitted = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly maxRecipients = MAX_RECIPIENTS;

  protected readonly unitPrice = computed(() => {
    const template = this.templateValue();
    return template ? this.currency.price(template.prices) : null;
  });
  protected readonly total = computed(() => {
    const unit = this.unitPrice();
    return unit === null ? null : Math.round(unit * this.recipients().length * 100) / 100;
  });
  protected readonly problems = computed(() => this.validate());

  protected setCurrency(value: Currency): void {
    this.currency.set(value);
  }

  protected addRecipient(): void {
    if (this.recipients().length < MAX_RECIPIENTS) {
      this.recipients.update((rows) => [...rows, this.blankRow()]);
    }
  }

  protected removeRecipient(key: number): void {
    this.recipients.update((rows) =>
      rows.length > 1 ? rows.filter((row) => row.key !== key) : rows,
    );
  }

  protected updateRecipient(
    key: number,
    field: 'name' | 'email' | 'personalMessage',
    value: string,
  ): void {
    this.recipients.update((rows) =>
      rows.map((row) => (row.key === key ? { ...row, [field]: value } : row)),
    );
  }

  protected rowError(row: RecipientRow, field: 'name' | 'email'): string | null {
    if (!this.submitted()) return null;
    if (field === 'name') return row.name.trim() ? null : this.language.t('send.addTheirName');
    if (!EMAIL_PATTERN.test(row.email.trim())) return this.language.t('send.addValidEmail');
    const duplicates = this.recipients().filter(
      (other) => other.email.trim().toLowerCase() === row.email.trim().toLowerCase(),
    );
    return duplicates.length > 1 ? this.language.t('send.addedTwice') : null;
  }

  protected async pay(): Promise<void> {
    this.submitted.set(true);
    const card = this.cardValue();
    if (!card || this.problems().length || this.submitting()) return;

    const sendAt = this.when() === 'later' ? localToUtcIso(this.sendDate(), this.sendTime()) : null;
    this.submitting.set(true);
    this.error.set(null);
    localStorage.setItem(
      SENDER_KEY,
      JSON.stringify({ name: this.senderName(), email: this.senderEmail() }),
    );
    try {
      const order = await this.cardsApi.checkout(card, {
        currency: this.currency.currency(),
        senderName: this.senderName().trim(),
        senderEmail: this.senderEmail().trim(),
        sendAt,
        recipients: this.recipients().map((row) => ({
          name: row.name.trim(),
          email: row.email.trim(),
          personalMessage: row.personalMessage.trim() || null,
        })),
      });
      const payLink = order.links['pay'];
      if (order.status === 'PENDING' && payLink) {
        window.location.assign(payLink.href); // Stripe Checkout
        return;
      }
      await this.router.navigate(['/orders', order.id], { queryParams: { checkout: 'success' } });
    } catch (error) {
      this.error.set(errorMessage(error));
      if (this.needsRobotCheck()) this.robotCheckRound.update((round) => round + 1);
    } finally {
      this.submitting.set(false);
    }
  }

  private validate(): string[] {
    const problems: string[] = [];
    if (!this.senderName().trim()) problems.push(this.language.t('send.needName'));
    if (!EMAIL_PATTERN.test(this.senderEmail().trim()))
      problems.push(this.language.t('send.needEmail'));
    const rows = this.recipients();
    if (rows.some((row) => !row.name.trim() || !EMAIL_PATTERN.test(row.email.trim()))) {
      problems.push(this.language.t('send.needRecipients'));
    }
    const emails = rows.map((row) => row.email.trim().toLowerCase()).filter(Boolean);
    if (new Set(emails).size !== emails.length)
      problems.push(this.language.t('send.once'));
    if (this.when() === 'later') {
      const iso = localToUtcIso(this.sendDate(), this.sendTime());
      if (!iso) problems.push(this.language.t('send.needWhen'));
      else if (new Date(iso).getTime() < Date.now() - 60_000)
        problems.push(this.language.t('send.past'));
    }
    return problems;
  }

  private blankRow(): RecipientRow {
    return { key: this.nextKey++, name: '', email: '', personalMessage: '' };
  }
}
