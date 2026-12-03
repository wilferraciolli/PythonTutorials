import { Injectable, inject } from '@angular/core';
import { ApiClientService, ILink } from '@wiltech-labs/ngx-api-client';
import { AppLanguage, LanguageStore } from '../i18n/language.store';

import { apiUrl } from './api-url';
import {
  BlockScope,
  Card,
  Erased,
  MyData,
  CardTemplate,
  CardUpdate,
  CheckoutInput,
  Delivery,
  Media,
  Order,
  ReceivedCard,
  Reply,
  Occasion,
  TemplateCategory,
} from './models';

/**
 * Typed calls to e-card-api. HTTP mechanics (envelopes, the API origin) are
 * ApiClientService's; follow-up calls use the hrefs in each resource's
 * `links`, so only the first call into a collection builds its URL.
 */
@Injectable({ providedIn: 'root' })
export class TemplatesApi {
  private readonly api = inject(ApiClientService);

  /** Names, descriptions and default greetings come back in `language`. */
  list(
    category?: TemplateCategory | null,
    occasion?: Occasion | null,
    language?: AppLanguage,
  ): Promise<CardTemplate[]> {
    const query = new URLSearchParams();
    if (category) query.set('category', category);
    if (occasion) query.set('occasion', occasion);
    if (language) query.set('language', language);
    const suffix = query.size ? `?${query}` : '';
    return this.api.get('templates', apiUrl(`/api/templates${suffix}`));
  }

  get(id: string, language?: AppLanguage): Promise<CardTemplate> {
    const suffix = language ? `?language=${language}` : '';
    return this.api.get('template', apiUrl(`/api/templates/${encodeURIComponent(id)}${suffix}`));
  }
}

@Injectable({ providedIn: 'root' })
export class CardsApi {
  private readonly api = inject(ApiClientService);
  private readonly language = inject(LanguageStore);

  list(): Promise<Card[]> {
    return this.api.get('cards', apiUrl('/api/cards'));
  }

  get(id: string): Promise<Card> {
    return this.api.get('card', apiUrl(`/api/cards/${encodeURIComponent(id)}`));
  }

  /** A new draft whose greeting, message and emails are in `language`. */
  create(templateId: string, language: AppLanguage, link?: ILink): Promise<Card> {
    return this.api.post('card', link ? apiUrl(link.href) : apiUrl('/api/cards'), {
      templateId,
      language,
    });
  }

  update(card: Card, changes: CardUpdate): Promise<Card> {
    return this.api.put('card', this.require(card, 'updateCard'), changes);
  }

  duplicate(card: Card): Promise<Card> {
    return this.api.post('card', this.require(card, 'duplicateCard'), {});
  }

  delete(card: Card): Promise<void> {
    return this.api.delete(this.require(card, 'deleteCard'));
  }

  checkout(card: Card, input: CheckoutInput): Promise<Order> {
    return this.api.post('order', this.require(card, 'checkout'), input);
  }

  private require(card: Card, name: string): string {
    const link = card.links[name];
    if (!link) {
      throw new Error(this.language.t('common.cardLocked'));
    }
    return apiUrl(link.href);
  }
}

@Injectable({ providedIn: 'root' })
export class MediaApi {
  private readonly api = inject(ApiClientService);

  list(): Promise<Media[]> {
    return this.api.get('mediaList', apiUrl('/api/media'));
  }

  /** `AUDIO` for a voice message or song; pictures and animations otherwise. */
  upload(
    file: File | Blob,
    purpose: 'PICTURE' | 'AUDIO' = 'PICTURE',
    name?: string,
  ): Promise<Media> {
    const form = new FormData();
    form.append('file', file, name ?? (file instanceof File ? file.name : 'upload'));
    return this.api.post('media', apiUrl(`/api/media?purpose=${purpose}`), form);
  }

  delete(media: Media): Promise<void> {
    return this.api.delete(apiUrl(media.links['deleteMedia'].href));
  }
}

@Injectable({ providedIn: 'root' })
export class OrdersApi {
  private readonly api = inject(ApiClientService);

  list(): Promise<Order[]> {
    return this.api.get('orders', apiUrl('/api/orders'));
  }

  get(id: string): Promise<Order> {
    return this.api.get('order', apiUrl(`/api/orders/${encodeURIComponent(id)}`));
  }

  confirm(order: Order): Promise<Order> {
    const link = order.links['confirmPayment'];
    return link ? this.api.post('order', apiUrl(link.href), {}) : Promise.resolve(order);
  }
}

@Injectable({ providedIn: 'root' })
export class DeliveriesApi {
  private readonly api = inject(ApiClientService);

  list(): Promise<Delivery[]> {
    return this.api.get('deliveries', apiUrl('/api/deliveries'));
  }

  revoke(delivery: Delivery): Promise<Delivery> {
    return this.api.post('delivery', apiUrl(delivery.links['revokeDelivery'].href), {});
  }

  cancel(delivery: Delivery): Promise<Delivery> {
    return this.api.post('delivery', apiUrl(delivery.links['cancelDelivery'].href), {});
  }
}

@Injectable({ providedIn: 'root' })
export class ViewerApi {
  private readonly api = inject(ApiClientService);

  open(token: string, preview: boolean): Promise<ReceivedCard> {
    const query = preview ? '?preview=true' : '';
    return this.api.get('receivedCard', apiUrl(`/api/c/${encodeURIComponent(token)}${query}`));
  }

  /** Works from the token alone, so the email's opt-out link works even when the card can't be opened. */
  block(token: string, scope: BlockScope): Promise<{ scope: BlockScope; senderName: string }> {
    return this.api.post('block', apiUrl(`/api/c/${encodeURIComponent(token)}/block`), { scope });
  }

  reply(received: ReceivedCard, message: string): Promise<Reply> {
    return this.api.post('reply', apiUrl(received.links['reply'].href), { message });
  }
}

@Injectable({ providedIn: 'root' })
export class AdminApi {
  private readonly api = inject(ApiClientService);

  templates(): Promise<CardTemplate[]> {
    return this.api.get('templates', apiUrl('/api/admin/templates'));
  }

  updateTemplate(
    template: CardTemplate,
    changes: { isPublished?: boolean; priceGbp?: number; priceEur?: number },
  ): Promise<CardTemplate> {
    return this.api.put('template', apiUrl(template.links['updateTemplate'].href), changes);
  }

  orders(): Promise<Order[]> {
    return this.api.get('orders', apiUrl('/api/admin/orders'));
  }

  uploads(): Promise<Media[]> {
    return this.api.get('mediaList', apiUrl('/api/admin/media'));
  }

  removeUpload(media: Media): Promise<Media> {
    return this.api.post('media', apiUrl(media.links['removeMedia'].href), {});
  }

  refund(order: Order): Promise<Order> {
    return this.api.post('order', apiUrl(order.links['refund'].href), {});
  }
}

@Injectable({ providedIn: 'root' })
export class MeApi {
  private readonly api = inject(ApiClientService);

  claimGuest(): Promise<unknown> {
    return this.api.post('me', apiUrl('/api/me/claim-guest'), {});
  }
}

@Injectable({ providedIn: 'root' })
export class PrivacyApi {
  private readonly api = inject(ApiClientService);

  export(): Promise<MyData> {
    return this.api.get('myData', apiUrl('/api/my-data'));
  }

  erase(): Promise<Erased> {
    return this.api.post('erased', apiUrl('/api/my-data/erase'), {});
  }
}
