CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY,
    owner_key TEXT NOT NULL,
    card_id TEXT NOT NULL,
    currency TEXT NOT NULL,
    unit_amount_minor INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    total_amount_minor INTEGER NOT NULL,
    status TEXT NOT NULL,
    sender_name TEXT NOT NULL,
    sender_email TEXT NOT NULL,
    payment_provider TEXT NOT NULL,
    payment_ref TEXT,
    payment_intent TEXT,
    checkout_url TEXT,
    created_date TEXT NOT NULL,
    paid_date TEXT,
    FOREIGN KEY (card_id) REFERENCES cards(id)
);
CREATE INDEX IF NOT EXISTS ix_orders_owner ON orders(owner_key);
CREATE INDEX IF NOT EXISTS ix_orders_payment_ref ON orders(payment_ref);

-- view_token is the recipient's secret link (/c/<token>); scheduled_at is UTC.
CREATE TABLE IF NOT EXISTS deliveries (
    id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL,
    card_id TEXT NOT NULL,
    recipient_name TEXT NOT NULL,
    recipient_email TEXT NOT NULL,
    personal_message TEXT,
    scheduled_at TEXT NOT NULL,
    sent_at TEXT,
    opened_at TEXT,
    status TEXT NOT NULL,
    view_token TEXT NOT NULL UNIQUE,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (card_id) REFERENCES cards(id)
);
CREATE INDEX IF NOT EXISTS ix_deliveries_order ON deliveries(order_id);
CREATE INDEX IF NOT EXISTS ix_deliveries_due ON deliveries(status, scheduled_at);

CREATE TABLE IF NOT EXISTS replies (
    id TEXT PRIMARY KEY,
    delivery_id TEXT NOT NULL,
    message TEXT NOT NULL,
    created_date TEXT NOT NULL,
    FOREIGN KEY (delivery_id) REFERENCES deliveries(id)
);
CREATE INDEX IF NOT EXISTS ix_replies_delivery ON replies(delivery_id);
