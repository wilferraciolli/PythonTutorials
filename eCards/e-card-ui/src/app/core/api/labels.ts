import { DeliveryStatus, OrderStatus } from './models';

export const DELIVERY_STATUS_LABELS: Record<DeliveryStatus, string> = {
  PENDING_PAYMENT: 'Awaiting payment',
  SCHEDULED: 'Scheduled',
  SENDING: 'Sending',
  SENT: 'Delivered',
  FAILED: "Couldn't deliver",
  CANCELLED: 'Cancelled',
  REVOKED: 'Link switched off',
  BLOCKED: 'Recipient opted out',
  EXPIRED: 'Expired (over a year old)',
};

export const ORDER_STATUS_LABELS: Record<OrderStatus, string> = {
  PENDING: 'Awaiting payment',
  PAID: 'Paid',
  CANCELLED: 'Cancelled',
  REFUNDED: 'Refunded',
};

const dateTime = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });

/** An API timestamp (UTC, ...Z) in the viewer's own time zone. */
export function formatDateTime(value: string | null | undefined): string {
  return value ? dateTime.format(new Date(value)) : '';
}
