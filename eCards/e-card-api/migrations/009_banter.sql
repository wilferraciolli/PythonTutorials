-- Banter: cheeky, rude-but-loving cards for people who'll get the joke.
-- Original designs and lines (no film characters or quotes). The artworks are
-- drawn by the UI's card-art.ts. Translations follow 008's shape.
INSERT OR IGNORE INTO card_templates
    (id, slug, name, description, occasion, category, config, price_gbp_minor, price_eur_minor, is_premium, sort_order, created_date, translations)
VALUES
('9b7d3c10-5a2e-4f61-8c3b-b4a7e0c1d001', 'bah-humbug', 'Bah Humbug',
 'A grumpy little storm cloud in a Santa hat, raining on its own parade.', 'CHRISTMAS', 'BANTER',
 '{"palette":{"cover":"#2f3a4a","coverText":"#f2f5f9","inside":"#f6f8fb","insideText":"#26303d","accent":"#e23b3b","sky":"#141b26"},"frontArt":"grumpy_cloud","scene":"snowfall","font":"playful","defaultFrontText":"Bah Humbug.","defaultMessage":"Merry Christmas, I suppose. Don''t expect me to wear the jumper."}',
 199, 229, 0, 90, '2026-12-04T00:00:00+00:00',
 '{"pt-BR":{"name":"Nuvem Ranzinza","description":"Uma nuvenzinha emburrada de gorro de Papai Noel, chovendo em si mesma.","defaultFrontText":"Natal? Que preguiça.","defaultMessage":"Feliz Natal, eu acho. E nem vem me pedir pra usar o suéter."},"el-GR":{"name":"Γκρινιάρικο Σύννεφο","description":"Ένα γκρινιάρικο συννεφάκι με σκούφο Αϊ-Βασίλη, που βρέχει τον εαυτό του.","defaultFrontText":"Χριστούγεννα; Βαριέμαι.","defaultMessage":"Καλά Χριστούγεννα, υποθέτω. Και μην περιμένεις να φορέσω το πουλόβερ."}}'),
('9b7d3c10-5a2e-4f61-8c3b-b4a7e0c1d002', 'festive-menace', 'Festive Menace',
 'A cheeky raccoon in a Santa hat, winking as it makes off with a present.', 'CHRISTMAS', 'BANTER',
 '{"palette":{"cover":"#1f4d3a","coverText":"#fff7e6","inside":"#fffaf0","insideText":"#1f3328","accent":"#f2b632","sky":"#0d2219"},"frontArt":"raccoon","scene":"snowfall","font":"playful","defaultFrontText":"Merry Christmas, you festive menace.","defaultMessage":"Hope Santa brings you everything you deserve. So, coal. Lots of coal. Love you really."}',
 249, 299, 0, 92, '2026-12-04T00:00:00+00:00',
 '{"pt-BR":{"name":"Peste Natalina","description":"Um guaxinim atrevido de gorro de Papai Noel, piscando enquanto foge com um presente.","defaultFrontText":"Feliz Natal, sua peste!","defaultMessage":"Que o Papai Noel te traga tudo o que você merece. Ou seja, carvão. Muito carvão. Brincadeira, te amo."},"el-GR":{"name":"Το Τερατάκι των Γιορτών","description":"Ένα αναιδές ρακούν με σκούφο Αϊ-Βασίλη, που κλείνει το μάτι καθώς σουφρώνει ένα δώρο.","defaultFrontText":"Καλά Χριστούγεννα, τερατάκι!","defaultMessage":"Εύχομαι ο Άγιος Βασίλης να σου φέρει ό,τι σου αξίζει. Δηλαδή κάρβουνα. Πολλά κάρβουνα. Πλάκα κάνω, σ’ αγαπώ."}}'),
('9b7d3c10-5a2e-4f61-8c3b-b4a7e0c1d003', 'naughty-list', 'Naughty List',
 'A very long list, one name circled, and a big red stamp.', 'CHRISTMAS', 'BANTER',
 '{"palette":{"cover":"#8e1b24","coverText":"#fff4e0","inside":"#fffaf2","insideText":"#4a1015","accent":"#ffd166","sky":"#3f0a10"},"frontArt":"naughty_list","scene":"sparkles","font":"modern","defaultFrontText":"Checked it twice. Still naughty.","defaultMessage":"Santa''s not angry, just disappointed. Merry Christmas anyway!"}',
 199, 229, 0, 94, '2026-12-04T00:00:00+00:00',
 '{"pt-BR":{"name":"Lista dos Levados","description":"Uma lista enorme, um nome circulado e um carimbo vermelho bem grande.","defaultFrontText":"Conferi duas vezes. Continua na lista dos levados.","defaultMessage":"O Papai Noel não está bravo, só decepcionado. Feliz Natal mesmo assim!"},"el-GR":{"name":"Η Λίστα των Άτακτων","description":"Μια πολύ μεγάλη λίστα, ένα όνομα κυκλωμένο και μια μεγάλη κόκκινη σφραγίδα.","defaultFrontText":"Το έλεγξα δύο φορές. Πάλι στη λίστα των άτακτων.","defaultMessage":"Ο Άγιος Βασίλης δεν είναι θυμωμένος, απλώς απογοητευμένος. Καλά Χριστούγεννα παρ’ όλα αυτά!"}}'),
('9b7d3c10-5a2e-4f61-8c3b-b4a7e0c1d004', 'socks-again', 'Socks Again',
 'Stripy socks swinging on the washing line. The gift that keeps on giving.', 'CHRISTMAS', 'BANTER',
 '{"palette":{"cover":"#3b2a5c","coverText":"#fff8f0","inside":"#fbf8ff","insideText":"#2c2045","accent":"#ff8a5b","sky":"#1b1230"},"frontArt":"socks","scene":"snowfall","font":"playful","defaultFrontText":"Got you socks. Again.","defaultMessage":"Merry Christmas! It''s the thought that counts, and I nearly thought about it."}',
 199, 229, 0, 96, '2026-12-04T00:00:00+00:00',
 '{"pt-BR":{"name":"Meias de Novo","description":"Meias listradas balançando no varal. O presente que nunca falha.","defaultFrontText":"Te dei meias. De novo.","defaultMessage":"Feliz Natal! O que vale é a intenção, e eu quase pensei nisso."},"el-GR":{"name":"Πάλι Κάλτσες","description":"Ριγέ κάλτσες που κουνιούνται στο σκοινί. Το δώρο που δεν αποτυγχάνει ποτέ.","defaultFrontText":"Σου πήρα κάλτσες. Πάλι.","defaultMessage":"Καλά Χριστούγεννα! Η πρόθεση μετράει, και σχεδόν το σκέφτηκα."}}'),
('9b7d3c10-5a2e-4f61-8c3b-b4a7e0c1d005', 'same-you', 'Same You',
 'A list of resolutions, crossed out one by one.', 'NEW_YEAR', 'BANTER',
 '{"palette":{"cover":"#0f4c5c","coverText":"#fdf6e3","inside":"#f8fbfb","insideText":"#123a44","accent":"#ffb703","sky":"#06242c"},"frontArt":"resolutions","scene":"sparkles","font":"modern","defaultFrontText":"New year, same you. Thank goodness.","defaultMessage":"Resolutions are overrated. Don''t change a thing (except maybe the jokes). Happy New Year!"}',
 199, 229, 0, 150, '2026-12-04T00:00:00+00:00',
 '{"pt-BR":{"name":"A Mesma Pessoa","description":"Uma lista de promessas de Ano Novo, riscadas uma a uma.","defaultFrontText":"Ano novo, mesma pessoa. Ainda bem.","defaultMessage":"Promessas de Ano Novo são superestimadas. Não mude nada (talvez só as piadas). Feliz Ano Novo!"},"el-GR":{"name":"Ίδιος Άνθρωπος","description":"Μια λίστα με αποφάσεις για τη νέα χρονιά, σβησμένες μία μία.","defaultFrontText":"Νέα χρονιά, ίδιος άνθρωπος. Ευτυχώς.","defaultMessage":"Οι αποφάσεις της νέας χρονιάς είναι υπερεκτιμημένες. Μην αλλάξεις τίποτα (εκτός ίσως από τα αστεία σου). Καλή χρονιά!"}}'),
('9b7d3c10-5a2e-4f61-8c3b-b4a7e0c1d006', 'party-animal', 'Party Animal',
 'A snoozing moon in a party hat who won''t make it to midnight.', 'NEW_YEAR', 'BANTER',
 '{"palette":{"cover":"#1d1b4f","coverText":"#fff6d8","inside":"#fbfaff","insideText":"#24215c","accent":"#ff6fb5","sky":"#0b0a26"},"frontArt":"sleepy_moon","scene":"starry","font":"playful","defaultFrontText":"Happy New Year. Wake me at midnight.","defaultMessage":"I''ll be asleep by ten, but I''ll be thinking of you. Briefly. Happy New Year!"}',
 199, 229, 0, 160, '2026-12-04T00:00:00+00:00',
 '{"pt-BR":{"name":"Animal de Festa","description":"Uma lua de chapéu de festa, cochilando, que não vai aguentar até a meia-noite.","defaultFrontText":"Feliz Ano Novo. Me acorda à meia-noite.","defaultMessage":"Às dez eu já vou estar dormindo, mas vou pensar em você. Rapidinho. Feliz Ano Novo!"},"el-GR":{"name":"Το Ζώο του Πάρτι","description":"Ένα φεγγάρι με καπελάκι πάρτι που αποκοιμιέται πριν τα μεσάνυχτα.","defaultFrontText":"Καλή χρονιά. Ξύπνα με στα μεσάνυχτα.","defaultMessage":"Στις δέκα θα κοιμάμαι, αλλά θα σε σκέφτομαι. Για λίγο. Καλή χρονιά!"}}');
