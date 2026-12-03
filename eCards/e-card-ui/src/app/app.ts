import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { MatButtonModule } from '@angular/material/button';
import { MatButtonToggleModule } from '@angular/material/button-toggle';
import { MatIconModule } from '@angular/material/icon';
import { MatMenuModule } from '@angular/material/menu';
import { TranslocoDirective } from '@jsverse/transloco';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { AuthStore } from '@wiltech-labs/ngx-auth';
import { filter, map } from 'rxjs';

import { Currency } from './core/api/models';
import { CurrencyStore } from './core/currency/currency.store';
import { LANGUAGES, LanguageStore } from './core/i18n/language.store';

@Component({
  selector: 'app-root',
  imports: [
    RouterOutlet,
    RouterLink,
    RouterLinkActive,
    MatButtonModule,
    MatButtonToggleModule,
    MatIconModule,
    MatMenuModule,
    TranslocoDirective,
  ],
  templateUrl: './app.html',
  styleUrl: './app.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class App {
  protected readonly auth = inject(AuthStore);
  protected readonly currency = inject(CurrencyStore);
  protected readonly language = inject(LanguageStore);
  protected readonly languages = LANGUAGES;
  private readonly router = inject(Router);

  private readonly url = toSignal(
    this.router.events.pipe(
      filter((event) => event instanceof NavigationEnd),
      map((event) => (event as NavigationEnd).urlAfterRedirects),
    ),
    { initialValue: this.router.url },
  );

  /** The recipient's card page is full screen, without the shop around it. */
  protected readonly bare = computed(() => this.url().startsWith('/c/'));
  protected readonly userName = computed(() => {
    const user = this.auth.user();
    return user?.firstName || user?.fullName || user?.primaryEmailAddress?.emailAddress || '';
  });
  protected readonly year = new Date().getFullYear();

  protected setCurrency(value: Currency): void {
    this.currency.set(value);
  }
}
