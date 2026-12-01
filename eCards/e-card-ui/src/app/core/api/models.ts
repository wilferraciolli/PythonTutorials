// Shapes of e-card-api's `_data` payloads (camelCase on the wire).
import { ILink } from '@wiltech-labs/ngx-api-client';

export type Links = Record<string, ILink & { method?: string }>;

export type Currency = 'GBP' | 'EUR';
export type CardFont = 'classic' | 'script' | 'modern' | 'playful';
export type CardStatus = 'DRAFT' | 'ORDERED';
export type TemplateCategory = 'CLASSIC' | 'FUN' | 'ELEGANT' | 'KIDS';
export type MediaKind = 'IMAGE' | 'ANIMATION';
export type OrderStatus = 'PENDING' | 'PAID' | 'CANCELLED' | 'REFUNDED';
export type DeliveryStatus =
  | 'PENDING_PAYMENT'
  | 'SCHEDULED'
  | 'SENDING'
  | 'SENT'
  | 'FAILED'
  | 'CANCELLED';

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
  frontArt: string;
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
  occasion: string;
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
  createdDate: string;
  links: Links;
}

export interface CardEffects {
  snow: boolean;
  sparkles: boolean;
}

export interface Card {
  id: string;
  title: string;
  frontText: string;
  insideMessage: string;
  signature: string;
  font: CardFont;
  effects: CardEffects;
  frontMedia: MediaRef | null;
  insideMedia: MediaRef | null;
  status: CardStatus;
  template: { id: string; slug: string; name: string; config: TemplateConfig };
  createdDate: string;
  updatedDate: string;
  links: Links;
}

export interface CardUpdate {
  title?: string;
  frontText?: string;
  insideMessage?: string;
  signature?: string;
  font?: CardFont;
  effects?: CardEffects;
  frontMediaId?: string | null;
  insideMediaId?: string | null;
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
