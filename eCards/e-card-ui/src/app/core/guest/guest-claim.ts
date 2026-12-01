import { Injectable, effect, inject, untracked } from '@angular/core';
import { AuthStore } from '@wiltech-labs/ngx-auth';

import { MeApi } from '../api/ecards-api';

/**
 * When someone signs in, move whatever they made as a guest in this browser
 * (cards, uploads, orders) to their account. Created once at startup.
 */
@Injectable({ providedIn: 'root' })
export class GuestClaim {
  private readonly auth = inject(AuthStore);
  private readonly me = inject(MeApi);
  private claimed = false;

  constructor() {
    // A genuine side effect of a state change (sign-in), not derived state.
    effect(() => {
      if (this.auth.isSignedIn() && !this.claimed) {
        this.claimed = true;
        untracked(() => this.me.claimGuest().catch(() => (this.claimed = false)));
      }
    });
  }
}
