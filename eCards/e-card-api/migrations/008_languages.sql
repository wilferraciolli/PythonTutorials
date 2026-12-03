-- Languages: English (en-GB, the default), Brazilian Portuguese (pt-BR) and Greek (el-GR).
-- Each design carries its name, description and default greeting/message in the
-- other languages; a card remembers the language it was written in, which is
-- also the language of its emails and of the recipient's card page.
ALTER TABLE card_templates ADD COLUMN translations TEXT NOT NULL DEFAULT '{}';
ALTER TABLE cards ADD COLUMN language TEXT NOT NULL DEFAULT 'en-GB';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Árvore de Natal", "description": "Uma árvore cintilante sob uma neve suave.", "defaultFrontText": "Feliz Natal", "defaultMessage": "Desejo a você um Natal cheio de luz, alegria e amor."},
 "el-GR": {"name": "Χριστουγεννιάτικο Δέντρο", "description": "Ένα δέντρο που λαμπυρίζει κάτω από απαλό χιόνι.", "defaultFrontText": "Καλά Χριστούγεννα", "defaultMessage": "Σου εύχομαι γιορτές γεμάτες φως, γέλιο και αγάπη."}
}' WHERE slug = 'o-christmas-tree';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Boneco de Neve Alegre", "description": "Um boneco de neve sorridente acenando para você.", "defaultFrontText": "Um Natal bem fresquinho!", "defaultMessage": "Que suas festas sejam cheias de diversão!"},
 "el-GR": {"name": "Χαρούμενος Χιονάνθρωπος", "description": "Ένας εύθυμος χιονάνθρωπος που σε χαιρετά.", "defaultFrontText": "Χιονισμένες ευχές!", "defaultMessage": "Εύχομαι οι γιορτές σου να είναι γεμάτες διασκέδαση!"}
}' WHERE slug = 'jolly-snowman';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Bola Dourada", "description": "Uma elegante bola de Natal balançando, com brilhos.", "defaultFrontText": "Boas Festas", "defaultMessage": "Que o seu Natal brilhe com momentos de amor e alegria."},
 "el-GR": {"name": "Χρυσή Μπάλα", "description": "Μια κομψή χριστουγεννιάτικη μπάλα που αιωρείται ανάμεσα σε λάμψεις.", "defaultFrontText": "Χρόνια Πολλά", "defaultMessage": "Είθε τα Χριστούγεννά σου να λάμπουν με στιγμές αγάπης και χαράς."}
}' WHERE slug = 'golden-bauble';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Noite de Rena", "description": "Uma rena sob um céu estrelado de inverno.", "defaultFrontText": "Felizes Festas", "defaultMessage": "Desejo a você festas tranquilas e mágicas."},
 "el-GR": {"name": "Νύχτα με Τάρανδο", "description": "Ένας τάρανδος κάτω από έναστρο χειμωνιάτικο ουρανό.", "defaultFrontText": "Καλές Γιορτές", "defaultMessage": "Σου εύχομαι ήρεμες και μαγικές γιορτές."}
}' WHERE slug = 'reindeer-night';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Estrela Encantada", "description": "Uma estrela brilhante iluminando a noite.", "defaultFrontText": "Alegria ao Mundo", "defaultMessage": "Que a luz desta época guie você a um ano novo maravilhoso."},
 "el-GR": {"name": "Αστέρι του Θαύματος", "description": "Ένα λαμπερό αστέρι που φωτίζει τη νύχτα.", "defaultFrontText": "Χαρά στον Κόσμο", "defaultMessage": "Είθε το φως των ημερών να σε οδηγήσει σε μια υπέροχη νέα χρονιά."}
}' WHERE slug = 'star-of-wonder';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Guirlanda Festiva", "description": "Uma guirlanda de azevinho num cartão creme.", "defaultFrontText": "Paz e Alegria", "defaultMessage": "Enviando votos carinhosos a você e aos seus neste Natal."},
 "el-GR": {"name": "Γιορτινό Στεφάνι", "description": "Ένα στεφάνι από πουρνάρι σε ζεστή κρεμ κάρτα.", "defaultFrontText": "Χαρούμενες Γιορτές", "defaultMessage": "Στέλνω θερμές ευχές σε εσένα και τους δικούς σου αυτά τα Χριστούγεννα."}
}' WHERE slug = 'festive-wreath';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Debaixo da Árvore", "description": "Uma pilha de presentes cheia de brilho.", "defaultFrontText": "Ho Ho Ho!", "defaultMessage": "Que o Papai Noel traga tudo o que está na sua lista!"},
 "el-GR": {"name": "Κάτω από το Δέντρο", "description": "Ένας σωρός από δώρα γεμάτα λάμψη.", "defaultFrontText": "Χο Χο Χο!", "defaultMessage": "Εύχομαι ο Άγιος Βασίλης να σου φέρει ό,τι έχεις στη λίστα σου!"}
}' WHERE slug = 'under-the-tree';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Aurora Boreal", "description": "Uma cabana nevada sob a aurora dançante.", "defaultFrontText": "Votos de Natal", "defaultMessage": "Desejo a você noites aconchegantes e dias luminosos nestas festas."},
 "el-GR": {"name": "Βόρειο Σέλας", "description": "Ένα χιονισμένο σαλέ κάτω από το σέλας που χορεύει.", "defaultFrontText": "Χειμωνιάτικες Ευχές", "defaultMessage": "Σου εύχομαι ζεστές νύχτες και φωτεινές μέρες αυτές τις γιορτές."}
}' WHERE slug = 'northern-lights';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Fogos da Meia-Noite", "description": "Fogos de artifício explodindo no céu da meia-noite.", "defaultFrontText": "Feliz Ano Novo!", "defaultMessage": "Um brinde a um ano cheio de novas aventuras, saúde e momentos felizes."},
 "el-GR": {"name": "Πυροτεχνήματα Μεσάνυχτων", "description": "Πυροτεχνήματα που σκάνε στον ουρανό των μεσάνυχτων.", "defaultFrontText": "Καλή Χρονιά!", "defaultMessage": "Εύχομαι η νέα χρονιά να είναι γεμάτη νέες περιπέτειες, υγεία και χαρούμενες στιγμές."}
}' WHERE slug = 'midnight-fireworks';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Brinde de Champanhe", "description": "Duas taças brindando, com bolhas subindo.", "defaultFrontText": "Um brinde ao Ano Novo", "defaultMessage": "Levanto minha taça para você e para tudo o que o novo ano trouxer."},
 "el-GR": {"name": "Πρόποση με Σαμπάνια", "description": "Δύο ποτήρια που τσουγκρίζουν, με φυσαλίδες που ανεβαίνουν.", "defaultFrontText": "Στη νέα χρονιά!", "defaultMessage": "Σηκώνω το ποτήρι μου για εσένα και για όλα όσα θα φέρει η νέα χρονιά."}
}' WHERE slug = 'champagne-toast';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Badalada da Meia-Noite", "description": "Um relógio marcando a chegada do ano novo.", "defaultFrontText": "Feliz Ano Novo", "defaultMessage": "Desejo a você um ano maravilhoso, cheio de momentos felizes."},
 "el-GR": {"name": "Το Χτύπημα των Μεσάνυχτων", "description": "Ένα ρολόι που μετρά αντίστροφα για τη νέα χρονιά.", "defaultFrontText": "Ευτυχισμένο το Νέο Έτος", "defaultMessage": "Σου εύχομαι μια υπέροχη χρονιά, με τη μια χαρούμενη στιγμή μετά την άλλη."}
}' WHERE slug = 'stroke-of-midnight';

UPDATE card_templates SET translations = '{
 "pt-BR": {"name": "Balões de Festa", "description": "Balões e confete para um ano novo divertido.", "defaultFrontText": "Olá, Ano Novo!", "defaultMessage": "Vamos fazer deste o melhor ano de todos. Que venha a festa!"},
 "el-GR": {"name": "Μπαλόνια Γιορτής", "description": "Μπαλόνια και κομφετί για μια διασκεδαστική χρονιά.", "defaultFrontText": "Γεια σου, Νέα Χρονιά!", "defaultMessage": "Ας κάνουμε αυτή τη χρονιά την καλύτερη. Πάρτι!"}
}' WHERE slug = 'party-balloons';
