-- Card designs. `config` is JSON read by the UI's 3D renderer:
--   palette (cover/coverText/inside/insideText/accent/sky), frontArt, scene,
--   font, defaultFrontText, defaultMessage.
-- Prices are stored in minor units (pence / cents) per currency.
CREATE TABLE IF NOT EXISTS card_templates (
    id TEXT PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    occasion TEXT NOT NULL,
    category TEXT NOT NULL,
    config TEXT NOT NULL,
    price_gbp_minor INTEGER NOT NULL,
    price_eur_minor INTEGER NOT NULL,
    is_premium INTEGER NOT NULL DEFAULT 0,
    is_published INTEGER NOT NULL DEFAULT 1,
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_date TEXT NOT NULL
);

INSERT OR IGNORE INTO card_templates
    (id, slug, name, description, occasion, category, config, price_gbp_minor, price_eur_minor, is_premium, sort_order, created_date)
VALUES
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0a01', 'o-christmas-tree', 'O Christmas Tree',
 'A twinkling tree under gentle snowfall.', 'CHRISTMAS', 'CLASSIC',
 '{"palette":{"cover":"#0f5132","coverText":"#fdf6e3","inside":"#fffaf0","insideText":"#22301f","accent":"#f4c542","sky":"#0a1f17"},"frontArt":"tree","scene":"snowfall","font":"classic","defaultFrontText":"Merry Christmas","defaultMessage":"Wishing you a season full of light, laughter and love."}',
 249, 299, 0, 10, '2026-12-01T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0a02', 'jolly-snowman', 'Jolly Snowman',
 'A cheerful snowman waving hello.', 'CHRISTMAS', 'FUN',
 '{"palette":{"cover":"#1d4e89","coverText":"#ffffff","inside":"#f4f9ff","insideText":"#16324f","accent":"#ff7b54","sky":"#0c2340"},"frontArt":"snowman","scene":"snowfall","font":"playful","defaultFrontText":"Have a Cool Yule!","defaultMessage":"Hope your holidays are snow much fun!"}',
 199, 229, 0, 20, '2026-12-01T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0a03', 'golden-bauble', 'Golden Bauble',
 'An elegant swinging bauble with sparkles.', 'CHRISTMAS', 'ELEGANT',
 '{"palette":{"cover":"#7a0c1b","coverText":"#f8e7b0","inside":"#fff8ec","insideText":"#4a0a12","accent":"#e9c46a","sky":"#2a0509"},"frontArt":"bauble","scene":"sparkles","font":"script","defaultFrontText":"Season''s Greetings","defaultMessage":"May your Christmas sparkle with moments of love and joy."}',
 349, 399, 1, 30, '2026-12-01T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0a04', 'reindeer-night', 'Reindeer Night',
 'A reindeer beneath a starry winter sky.', 'CHRISTMAS', 'CLASSIC',
 '{"palette":{"cover":"#0b1a2e","coverText":"#f1f5ff","inside":"#f7f9ff","insideText":"#13233d","accent":"#c9a227","sky":"#050d18"},"frontArt":"reindeer","scene":"starry","font":"modern","defaultFrontText":"Happy Holidays","defaultMessage":"Wishing you a peaceful and magical holiday season."}',
 249, 299, 0, 40, '2026-12-01T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0a05', 'star-of-wonder', 'Star of Wonder',
 'A glowing star lighting up the night.', 'CHRISTMAS', 'ELEGANT',
 '{"palette":{"cover":"#1b1340","coverText":"#fff4d6","inside":"#fbf8ff","insideText":"#24184f","accent":"#ffd166","sky":"#0d0922"},"frontArt":"star","scene":"starry","font":"classic","defaultFrontText":"Joy to the World","defaultMessage":"May the light of the season guide you into a wonderful new year."}',
 349, 399, 1, 50, '2026-12-01T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0a06', 'festive-wreath', 'Festive Wreath',
 'A holly wreath on a warm cream card.', 'CHRISTMAS', 'CLASSIC',
 '{"palette":{"cover":"#f6efe4","coverText":"#7a1020","inside":"#fffdf8","insideText":"#3b2a1a","accent":"#2d6a4f","sky":"#1f3b2c"},"frontArt":"wreath","scene":"snowfall","font":"script","defaultFrontText":"Merry & Bright","defaultMessage":"Sending warm wishes to you and yours this Christmas."}',
 249, 299, 0, 60, '2026-12-01T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0a07', 'under-the-tree', 'Under the Tree',
 'A pile of presents bursting with sparkle.', 'CHRISTMAS', 'KIDS',
 '{"palette":{"cover":"#b3121f","coverText":"#ffffff","inside":"#fff7f5","insideText":"#5a0a10","accent":"#ffd23f","sky":"#3a0409"},"frontArt":"gift","scene":"sparkles","font":"playful","defaultFrontText":"Ho Ho Ho!","defaultMessage":"Hope Santa brings you everything on your list!"}',
 199, 229, 0, 70, '2026-12-01T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0a08', 'northern-lights', 'Northern Lights',
 'A snowy cabin under dancing aurora.', 'CHRISTMAS', 'ELEGANT',
 '{"palette":{"cover":"#06283d","coverText":"#e8fff6","inside":"#f5fffb","insideText":"#0b3a4f","accent":"#5ce1b5","sky":"#021520"},"frontArt":"cabin","scene":"aurora","font":"modern","defaultFrontText":"Winter Wishes","defaultMessage":"Wishing you cosy nights and bright days this festive season."}',
 349, 399, 1, 80, '2026-12-01T00:00:00+00:00');
