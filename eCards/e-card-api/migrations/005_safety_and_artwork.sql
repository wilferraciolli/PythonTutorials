-- Moderation: an admin can take an upload down (REMOVED); it then disappears
-- from every card and its content URL stops working.
ALTER TABLE media_assets ADD COLUMN status TEXT NOT NULL DEFAULT 'ACTIVE';

-- The animated artwork on the cover, when the sender picked a different one
-- from the template's (NULL = the template's own).
ALTER TABLE cards ADD COLUMN front_art TEXT;

-- Recipients who asked not to get cards: from one sender (sender_email) or
-- from anyone at all (sender_email = '*').
CREATE TABLE IF NOT EXISTS email_blocks (
    recipient_email TEXT NOT NULL,
    sender_email TEXT NOT NULL,
    created_date TEXT NOT NULL,
    PRIMARY KEY (recipient_email, sender_email)
);

CREATE INDEX IF NOT EXISTS ix_media_assets_created ON media_assets(created_date);
CREATE INDEX IF NOT EXISTS ix_cards_created ON cards(owner_key, created_date);
CREATE INDEX IF NOT EXISTS ix_orders_created ON orders(owner_key, created_date);
