import type { AppLanguage } from '../i18n/language.store';

// Shapes of e-card-api's `_data` payloads (camelCase on the wire).
import { ILink } from '@wiltech-labs/ngx-api-client';

export type Links = Record<string, ILink & { method?: string }>;

export type Currency = 'GBP' | 'EUR';
export type CardFont = 'classic' | 'script' | 'modern' | 'playful';
export type CardStatus = 'DRAFT' | 'ORDERED' | 'EXPIRED';
export type Occasion = 'CHRISTMAS' | 'NEW_YEAR';
export type FrontArt =
  | 'tree'
  | 'snowman'
  | 'bauble'
  | 'reindeer'
  | 'star'
  | 'wreath'
  | 'gift'
  | 'cabin'
  | 'fireworks'
  | 'champagne'
  | 'clock'
  | 'balloons'
  | 'grumpy_cloud'
  | 'raccoon'
  | 'naughty_list'
  | 'socks'
  | 'resolutions'
  | 'sleepy_moon';
export type TemplateCategory = 'CLASSIC' | 'FUN' | 'ELEGANT' | 'KIDS' | 'BANTER';
export type MediaKind = 'IMAGE' | 'ANIMATION' | 'AUDIO';
export type MusicTrack =
  | 'jingle_bells'
  | 'silent_night'
  | 'we_wish_you'
  | 'deck_the_halls'
  | 'joy_to_the_world'
  | 'auld_lang_syne';
export type OrderStatus = 'PENDING' | 'PAID' | 'CANCELLED' | 'REFUNDED';
export type DeliveryStatus =
  | 'PENDING_PAYMENT'
  | 'SCHEDULED'
  | 'SENDING'
  | 'SENT'
  | 'FAILED'
  | 'CANCELLED'
  | 'REVOKED'
  | 'BLOCKED'
  | 'EXPIRED';

export interface CardPalette {
  cover: string;
  coverText: string;
  inside: string;
  insideText: string;
  accent: string;
  sky: string;
}

/** A template's `config`: everything the 3D renderer needs to know about the design. */
export interface TemplateConfig {
  palette: CardPalette;
  frontArt: FrontArt;
  scene: string;
  font: CardFont;
  defaultFrontText?: string;
  defaultMessage?: string;
}

export interface CardTemplate {
  id: string;
  slug: string;
  name: string;
  description: string;
  occasion: Occasion;
  category: TemplateCategory;
  isPremium: boolean;
  isPublished?: boolean;
  prices: { gbp: number; eur: number };
  config: TemplateConfig;
  links: Links;
}

export interface MediaRef {
  id: string;
  kind: MediaKind;
  contentType: string;
  href: string;
}

export interface Media {
  id: string;
  kind: MediaKind;
  contentType: string;
  size: number;
  originalName: string | null;
  status: 'ACTIVE' | 'REMOVED';
  createdDate: string;
  links: Links;
}

export interface CardEffects {
  snow: boolean;
  sparkles: boolean;
}

export interface Card {
  id: string;
  /** The card's language: its painted words, its email and the recipient's page. */
  language: AppLanguage;
  title: string;
  frontText: string;
  insideMessage: string;
  signature: string;
  font: CardFont;
  frontArt: FrontArt;
  /** True when the sender picked artwork other than the template's. */
  customFrontArt: boolean;
  effects: CardEffects;
  frontMedia: MediaRef | null;
  insideMedia: MediaRef | null;
  /** Background music (null = none) and its volume, 0–100. */
  music: MusicTrack | null;
  musicVolume: number;
  /** The sender's own recorded or uploaded audio. */
  voiceMedia: MediaRef | null;
  status: CardStatus;
  template: { id: string; slug: string; name: string; config: TemplateConfig };
  createdDate: string;
  updatedDate: string;
  links: Links;
}

export interface CardUpdate {
  language?: AppLanguage;
  title?: string;
  frontText?: string;
  insideMessage?: string;
  signature?: string;
  font?: CardFont;
  /** null goes back to the template's own artwork. */
  frontArt?: FrontArt | null;
  effects?: CardEffects;
  frontMediaId?: string | null;
  insideMediaId?: string | null;
  music?: MusicTrack | null;
  musicVolume?: number;
  voiceMediaId?: string | null;
}

export interface RecipientInput {
  name: string;
  email: string;
  personalMessage?: string | null;
}

export interface CheckoutInput {
  currency: Currency;
  senderName: string;
  senderEmail: string;
  recipients: RecipientInput[];
  /** UTC ISO date-time; omit to send straight after payment. */
  sendAt?: string | null;
}

export interface OrderRecipient {
  id: string;
  name: string;
  email: string;
  status: DeliveryStatus;
  scheduledAt: string;
  sentAt: string | null;
  openedAt: string | null;
}

export interface Order {
  id: string;
  cardId: string;
  cardTitle: string;
  currency: Currency;
  unitAmount: number;
  quantity: number;
  totalAmount: number;
  status: OrderStatus;
  senderName: string;
  senderEmail: string;
  paymentProvider: string;
  checkoutUrl: string | null;
  createdDate: string;
  paidDate: string | null;
  recipients: OrderRecipient[];
  links: Links;
}

export interface Reply {
  id: string;
  message: string;
  createdDate: string;
}

export interface Delivery {
  id: string;
  orderId: string;
  cardId: string;
  cardTitle: string;
  recipientName: string;
  recipientEmail: string;
  personalMessage: string | null;
  status: DeliveryStatus;
  scheduledAt: string;
  sentAt: string | null;
  openedAt: string | null;
  viewPath: string;
  replies: Reply[];
  links: Links;
}

export interface ReceivedCard {
  recipientName: string;
  senderName: string;
  personalMessage: string | null;
  sentAt: string | null;
  repliesLeft: number;
  card: Card;
  links: Links;
}

export type BlockScope = 'SENDER' | 'ALL';

export interface MyData {
  exportedDate: string;
  owner: 'guest' | 'user';
  cards: Card[];
  uploads: Media[];
  orders: Order[];
  sentCards: Delivery[];
}

export interface Erased {
  draftsDeleted: number;
  uploadsDeleted: number;
}

/** A card's design as drawn: its template, with the artwork the sender picked. */
export function cardDesign(card: Card): TemplateConfig {
  return { ...card.template.config, frontArt: card.frontArt };
}
