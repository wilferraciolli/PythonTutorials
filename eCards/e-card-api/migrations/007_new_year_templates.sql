-- Happy New Year: four designs for the week after Christmas. Same config shape
-- as 002; the new artworks (fireworks, champagne, clock, balloons) are drawn by
-- the UI's card-art.ts. sort_order 100+ keeps them after the Christmas ones.
INSERT OR IGNORE INTO card_templates
    (id, slug, name, description, occasion, category, config, price_gbp_minor, price_eur_minor, is_premium, sort_order, created_date)
VALUES
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0b01', 'midnight-fireworks', 'Midnight Fireworks',
 'Fireworks bursting over a midnight sky.', 'NEW_YEAR', 'CLASSIC',
 '{"palette":{"cover":"#0b1033","coverText":"#fff4d6","inside":"#fbfaff","insideText":"#1a1f4d","accent":"#ffcf4a","sky":"#04061a"},"frontArt":"fireworks","scene":"starry","font":"modern","defaultFrontText":"Happy New Year!","defaultMessage":"Here''s to a year full of new adventures, good health and happy moments."}',
 249, 299, 0, 110, '2026-12-03T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0b02', 'champagne-toast', 'Champagne Toast',
 'Two glasses clinking, with bubbles rising.', 'NEW_YEAR', 'ELEGANT',
 '{"palette":{"cover":"#1a1410","coverText":"#f5dfa3","inside":"#fffaf0","insideText":"#3a2a12","accent":"#d4a94a","sky":"#0c0905"},"frontArt":"champagne","scene":"sparkles","font":"script","defaultFrontText":"Cheers to the New Year","defaultMessage":"Raising a glass to you, and to everything the new year brings."}',
 349, 399, 1, 120, '2026-12-03T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0b03', 'stroke-of-midnight', 'Stroke of Midnight',
 'A clock ticking into the new year.', 'NEW_YEAR', 'ELEGANT',
 '{"palette":{"cover":"#14213d","coverText":"#f8f1e3","inside":"#fbf9f4","insideText":"#14213d","accent":"#e5b84b","sky":"#070d1c"},"frontArt":"clock","scene":"starry","font":"classic","defaultFrontText":"Happy New Year","defaultMessage":"Wishing you a wonderful year ahead, one happy moment after another."}',
 249, 299, 0, 130, '2026-12-03T00:00:00+00:00'),
('6f1c2a4e-1b0d-4a43-9d52-0c1f9b7e0b04', 'party-balloons', 'Party Balloons',
 'Balloons and confetti for a fun new year.', 'NEW_YEAR', 'FUN',
 '{"palette":{"cover":"#5b2a86","coverText":"#ffffff","inside":"#fff8ff","insideText":"#3d1a5c","accent":"#ffd23f","sky":"#2a0f45"},"frontArt":"balloons","scene":"sparkles","font":"playful","defaultFrontText":"Hello, New Year!","defaultMessage":"Let''s make this year the best one yet. Party on!"}',
 199, 229, 0, 140, '2026-12-03T00:00:00+00:00');
