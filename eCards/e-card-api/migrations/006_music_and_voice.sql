-- Phase 2: background music, one of the built-in carols (NULL = none), and its volume (0-100).
ALTER TABLE cards ADD COLUMN music TEXT;
ALTER TABLE cards ADD COLUMN music_volume INTEGER NOT NULL DEFAULT 60;

-- Phase 3: the sender's own audio (recorded in the browser or uploaded), an AUDIO media asset.
ALTER TABLE cards ADD COLUMN voice_media_id TEXT REFERENCES media_assets(id);
