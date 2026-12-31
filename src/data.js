/* ---------- Données : exercices, programme, aliments, recettes, menus ---------- */

// Exercices. fig = mouvement animé (voir FIG), a/b = légendes des deux positions.
const EX = {
  'squat-chaise': { n: 'Squat sur chaise', g: 'Jambes', fig: 'squatChaise', mat: 'Chaise, élastique jaune', a: 'Debout, élastique tendu sous les pieds', b: 'Les fesses frôlent la chaise',
    how: ['Passe l’élastique sous tes deux pieds et tiens-le à hauteur d’épaules.', 'Pieds écartés à la largeur des épaules, pousse les fesses en arrière.', 'Descends en 3 secondes jusqu’à frôler la chaise, puis remonte en poussant dans les talons.'],
    err: 'Les genoux rentrent vers l’intérieur. Garde-les dans l’axe des orteils.' },
  'fente-arriere': { n: 'Fente arrière', g: 'Jambes', fig: 'fente', mat: 'Sans matériel', a: 'Debout, bras le long du corps', b: 'Un pas en arrière, buste droit',
    how: ['Fais un grand pas vers l’arrière et pose la pointe du pied.', 'Descends à la verticale, le poids sur le talon avant.', 'Pousse dans le talon avant pour revenir. Finis toutes les répétitions d’une jambe, puis change.'],
    err: 'Le genou avant part vers l’avant. Le tibia avant reste presque vertical.' },
  'pont-fessier': { n: 'Pont fessier avec élastique', g: 'Jambes', fig: 'pont', mat: 'Élastique au-dessus des genoux', a: 'Sur le dos, pieds à plat', b: 'Hanches hautes, fessiers serrés',
    how: ['Allonge-toi, talons proches des fesses, élastique juste au-dessus des genoux.', 'Monte les hanches jusqu’à aligner épaules, hanches et genoux.', 'Serre les fessiers une seconde en haut, redescends lentement.'],
    err: 'Le bas du dos se cambre. Arrête de monter quand les hanches sont alignées.' },
  'genou-elastique': { n: 'Montée de genou à l’élastique', g: 'Hanches', fig: 'genouElas', mat: 'Élastique en boucle, mur ou poteau', a: 'Élastique sous un pied et sur l’autre', b: 'Genou à hauteur de hanche',
    how: ['Passe la boucle sous ton pied d’appui et sur le dessus de l’autre pied.', 'Une main sur le mur, monte le genou à hauteur de hanche, pied relevé.', 'Marque 1 seconde en haut, puis redescends en 3 secondes. Finis une jambe avant de changer.'],
    err: 'Le buste part en arrière pour aider. Reste grand, ventre serré, et prends un élastique plus léger.' },
  'jambe-cote': { n: 'Jambe tendue levée sur le côté', g: 'Hanches', fig: 'jambeCote', mat: 'Mur ou poteau',
    how: ['Debout, une main sur le mur, jambe tendue.', 'Lève la jambe sur le côté, aussi haut que tu peux sans pencher le buste.', 'Tiens 3 secondes en haut, puis redescends lentement.'],
    err: 'Pencher le corps pour monter plus haut.' },
  'kick-lent': { n: 'Coup de pied latéral lent', g: 'Hanches', fig: 'kickLent', mat: 'Mur ou poteau pour l’équilibre', a: 'Genou armé haut sur le côté', b: 'Jambe tendue, tenue 2 secondes',
    how: ['Une main sur le mur, arme le genou haut sur le côté.', 'Tends la jambe lentement et tiens 2 secondes, à la hauteur que tu contrôles.', 'Reviens genou armé avant de reposer le pied. Finis une jambe avant de changer.'],
    err: 'Lancer la jambe. Ici c’est la hanche qui porte, pas l’élan.' },
  'fente-basse': { n: 'Étirement avant de la hanche', g: 'Hanches', fig: 'fenteBasse', mat: 'Coussin ou tapis épais', a: 'Un genou posé sur le coussin', b: 'Bassin avancé, buste droit',
    how: ['Un genou sur le coussin, l’autre pied devant.', 'Serre la fesse du côté du genou posé et rentre le bassin.', 'Avance le bassin jusqu’à sentir l’avant de la hanche. Respire, puis change de côté.'],
    err: 'Creuser le bas du dos. Avance moins et garde la fesse serrée.' },
  'papillon': { n: 'Papillon', g: 'Hanches', fig: 'papillon', mat: 'Sans matériel', a: 'Assis, plantes de pieds jointes', b: 'Genoux ouverts, dos long',
    how: ['Assis, plantes de pieds l’une contre l’autre, tiens tes chevilles.', 'Ouvre les genoux avec la force des hanches, sans appuyer dessus.', 'Penche-toi un peu en avant, dos droit, et respire lentement.'],
    err: 'Rebondir avec les genoux ou forcer avec les mains.' },
  'pont-rapide': { n: 'Pont fessier, montée rapide', g: 'Explosivité', fig: 'pontVite', mat: 'Sans matériel', a: 'Sur le dos, pieds à plat', b: 'Montée la plus rapide possible',
    how: ['Même départ que le pont fessier.', 'Monte les hanches le plus vite possible, comme pour renverser quelqu’un au sol.', 'Redescends en 2 secondes avant de repartir.'],
    err: 'Rebondir sur le sol. Marque un arrêt entre deux montées.' },
  'pompes': { n: 'Pompes', g: 'Haut du corps', fig: 'pompe', mat: 'Sans matériel', a: 'Bras tendus, corps aligné', b: 'Poitrine proche du sol',
    how: ['Mains un peu plus larges que les épaules, corps gainé.', 'Descends en 2 secondes, coudes à 45° du buste.', 'Repousse le sol sans casser l’alignement.'],
    err: 'Le bassin s’affaisse. Mains sur une table ou un banc si tu n’arrives plus à rester aligné.' },
  'pompes-explosives': { n: 'Pompes explosives', g: 'Explosivité', fig: 'pompeVite', mat: 'Sans matériel', a: 'Poitrine proche du sol', b: 'Les mains se décollent',
    how: ['Descends normalement.', 'Repousse le sol le plus vite possible, jusqu’à décoller les mains si tu y arrives.', 'Réception coudes souples, replace-toi, puis repars.'],
    err: 'Continuer quand la vitesse baisse. Arrête la série à ce moment-là.' },
  'tirage': { n: 'Tirage à l’élastique', g: 'Haut du corps', fig: 'tirage', mat: 'Élastique bleu, ancrage solide', a: 'Bras tendus vers l’ancrage', b: 'Mains aux côtes, omoplates serrées',
    how: ['Accroche l’élastique à hauteur de poitrine et recule jusqu’à le tendre.', 'Tire les coudes vers l’arrière, près du corps.', 'Serre les omoplates une seconde, puis reviens lentement.'],
    err: 'Le buste se penche en arrière pour tricher. Rapproche-toi de l’ancrage.' },
  'tirage-rapide': { n: 'Tirage rapide à l’élastique', g: 'Explosivité', fig: 'tirageVite', mat: 'Élastique, ancrage solide', a: 'Bras tendus vers l’ancrage', b: 'Tirage sec, comme une saisie',
    how: ['Même position que le tirage normal.', 'Tire d’un coup sec, comme pour amener ton adversaire à toi.', 'Reviens en contrôlant pendant 2 secondes.'],
    err: 'Laisser l’élastique te ramener. Le retour se freine.' },
  'gainage': { n: 'Gainage', g: 'Tronc', fig: 'gainage', mat: 'Sans matériel', a: 'Sur les avant-bras', b: 'Ligne droite, respiration calme',
    how: ['Coudes sous les épaules, pointes de pieds au sol.', 'Serre les fessiers et rentre légèrement le bassin.', 'Respire normalement jusqu’à la fin du chrono.'],
    err: 'Bloquer la respiration ou creuser le dos.' },
  'gainage-lateral': { n: 'Gainage latéral', g: 'Tronc', fig: 'lateral', mat: 'Sans matériel', a: 'Hanche posée, coude sous l’épaule', b: 'Hanche haute, corps aligné',
    how: ['Sur le côté, coude sous l’épaule, pieds l’un sur l’autre.', 'Monte la hanche jusqu’à former une ligne droite.', 'Tiens le temps prévu, puis change de côté.'],
    err: 'La hanche redescend. Mieux vaut couper en deux temps plus courts.' },
  'corde': { n: 'Corde à sauter', g: 'Cardio', fig: 'corde', mat: 'Corde, sol souple', a: 'Coudes près du corps', b: 'Sauts bas, deux pieds',
    how: ['Saute à deux pieds, à 2 ou 3 cm du sol.', 'La corde tourne avec les poignets, pas avec les épaules.', 'Réception silencieuse, genoux souples.'],
    err: 'Sauter haut. Plus c’est bas, mieux c’est.' },
  'shadow': { n: 'Shadow-boxing', g: 'Cardio', fig: 'shadow', mat: 'Sans matériel', a: 'Garde haute', b: 'Direct, puis retour en garde',
    how: ['Déplace-toi en garde, appuis légers, sans sauter.', 'Une ou deux frappes, puis un pas hors de l’axe.', 'Ramène toujours la main au visage.'],
    err: 'Rester immobile devant l’adversaire imaginaire.' },
  'uchikomi': { n: 'Uchikomi à l’élastique', g: 'Combat', fig: 'uchikomi', mat: 'Élastiques de judo, ancrage solide', a: 'Face à l’ancrage, élastiques tendus', b: 'Entrée de projection, genoux fléchis',
    how: ['Saisis les élastiques comme les revers et la manche.', 'Tire, pivote et place tes hanches sous celles de l’adversaire imaginaire.', 'Reviens en position et repars aussitôt, à vitesse maximale mais propre.'],
    err: 'Pivoter sans tirer. Le déséquilibre vient avant le pivot.' },
  'chaise-explosif': { n: 'Lever de chaise explosif', g: 'Explosivité', fig: 'leverVite', mat: 'Chaise', a: 'Assis, buste penché', b: 'Debout d’un coup, sans sauter',
    how: ['Assieds-toi au bord, pieds sous les genoux.', 'Lève-toi le plus vite possible, sans décoller les pieds.', 'Rassieds-toi en 3 secondes.'],
    err: 'Se laisser tomber sur la chaise.' },
  'petits-sauts': { n: 'Petits sauts', g: 'Explosivité', fig: 'saut', mat: 'Sol souple', a: 'Petite flexion', b: 'Saut bas, réception souple',
    how: ['Petite flexion, bras en arrière.', 'Saute sur place, à mi-hauteur.', 'Réception sans bruit, genoux fléchis. Stabilise 2 secondes avant de repartir.'],
    err: 'Enchaîner les sauts sans se stabiliser.' },
  'pieds-poings': { n: 'Pieds-poings puis entrée', g: 'Combat', fig: 'combo', mat: 'Sans matériel, à vide', a: 'Garde, frappe, coup de pied', b: 'Entrée de projection',
    how: ['Garde, une ou deux frappes.', 'Coup de pied, repose le pied vers l’avant.', 'Saisis juste après la frappe et entre en projection.', 'Sors de l’axe, replace-toi et recommence.'],
    err: 'Marquer une pause entre la frappe et la saisie. C’est là que l’adversaire te prend.' },
  'montees': { n: 'Montées de genoux douces', g: 'Échauffement', fig: 'montees', mat: 'Sans matériel', a: 'Un genou monte', b: 'Puis l’autre',
    how: ['Sur place, monte un genou à hauteur de hanche, puis l’autre.', 'Sans sauter, les bras accompagnent.', 'Accélère un peu à chaque minute.'], err: 'Se pencher en arrière.' },
  'squat-lent': { n: 'Squat lent', g: 'Échauffement', fig: 'squatLent', mat: 'Sans matériel', a: 'Debout, bras le long du corps', b: 'Descente confortable',
    how: ['Laisse les bras venir devant toi pour l’équilibre.', 'Descends en 4 secondes, à une profondeur confortable.', 'Remonte en 2 secondes.'], err: 'Décoller les talons.' },
  'mob-hanches': { n: 'Mobilité des hanches', g: 'Hanches', fig: 'hanches', mat: 'Mur ou poteau pour l’équilibre', a: 'Genou levé devant', b: 'Hanche ouverte vers l’arrière',
    how: ['Debout, une main sur le mur ou le poteau.', 'Lève un genou, ouvre-le sur le côté, puis ramène-le derrière toi.', 'Fais des cercles lents, dans les deux sens, 5 fois par jambe.'], err: 'Le buste tourne avec la jambe.' },
  'mob-epaules': { n: 'Mobilité des épaules', g: 'Mobilité', fig: 'epaules', mat: 'Élastique léger', a: 'Élastique tenu bras devant', b: 'Bras tendus au-dessus de la tête',
    how: ['Tiens l’élastique mains très écartées.', 'Monte les bras tendus au-dessus de la tête, lentement.', 'Redescends devant. 10 répétitions sans douleur.'], err: 'Cambrer le dos pour monter plus haut.' },
  'uchikomi-duo': { n: 'Uchikomi avec partenaire', g: 'Combat', fig: 'uchikomi', mat: 'Un partenaire, ou les élastiques à prises bien ancrés', a: 'Saisie prise, genoux souples', b: 'Entrée de projection, genoux fléchis',
    how: ['Prends ta saisie et enchaîne les entrées à fond pendant 20 secondes.', 'Au bip, projette ton partenaire.', 'Repose-toi 10 secondes, puis repars. Le chrono s’enchaîne tout seul.', 'S’il y a deux blocs, souffle 5 minutes entre les deux.'],
    err: 'Bâcler le déséquilibre pour aller plus vite.' },
  'sauts': { n: 'Sauts verticaux', g: 'Explosivité', fig: 'saut', mat: 'Sol souple',
    how: ['Petite flexion rapide, bras en arrière.', 'Saute le plus haut possible, en lançant les bras.', 'Réception souple, replace-toi, puis repars. Chaque saut est au maximum.'],
    err: 'Enchaîner vite avec des sauts de plus en plus bas. Mieux vaut souffler 2 secondes entre deux sauts.' },
  'bulgare': { n: 'Squat bulgare', g: 'Jambes', fig: 'bulgare', mat: 'Chaise calée contre un mur, sac à dos lesté', mes: 'Poids du sac (kg)',
    how: ['Sac sur le dos, sangles serrées. Pose le dessus du pied arrière sur la chaise, derrière toi.', 'Avance l’autre pied d’un grand pas, buste légèrement penché.', 'Descends en 2 secondes, jusqu’à ce que la cuisse avant soit à peu près horizontale.', 'Pousse fort dans le pied avant pour remonter. Fais une jambe, puis l’autre.'],
    err: 'Pousser avec la jambe arrière. Elle sert seulement à l’équilibre.' },
  'souleve': { n: 'Soulevé de terre sur une jambe', g: 'Jambes', fig: 'souleve', mat: 'Sac à dos lesté, tenu dans les mains', mes: 'Poids du sac (kg)',
    how: ['Debout sur une jambe, genou à peine plié, sac tenu à deux mains devant toi.', 'Pousse les fesses en arrière et penche le buste, dos plat. L’autre jambe part derrière, dans l’alignement du dos.', 'Descends le sac le long du tibia, jusqu’à sentir l’arrière de la cuisse s’étirer.', 'Remonte en serrant la fesse. Fais une jambe, puis l’autre.'],
    err: 'Arrondir le dos ou ouvrir le bassin sur le côté.' },
  'pont-une-jambe': { n: 'Pont fessier sur une jambe', g: 'Jambes', fig: 'pontUne', mat: 'Sac à dos posé sur les hanches',
    how: ['Allonge-toi, un pied à plat près des fesses, l’autre jambe levée dans l’alignement de la cuisse.', 'Pose le sac sur tes hanches et tiens-le.', 'Pousse dans le talon et monte les hanches jusqu’à l’alignement épaule, hanche, genou.', 'Serre une seconde en haut, puis redescends. Fais une jambe, puis l’autre.'],
    err: 'Laisser tomber la hanche du côté de la jambe levée.' },
  'saut-sac': { n: 'Saut avec le sac', g: 'Explosivité', fig: 'sautSac', mat: 'Second sac de 5 kg, ou bouteilles d’eau dans un sac fermé',
    how: ['Serre le sac de 5 kg contre ta poitrine, avec les deux bras.', 'Petite flexion rapide, puis saute le plus haut possible.', 'Réception souple, replace-toi, puis repars.'],
    err: 'Laisser le sac bouger. Il reste collé à toi.' },
  'saut-longueur': { n: 'Saut en longueur', g: 'Explosivité', fig: 'sautLongueur', mat: 'Sol souple, 3 m libres devant toi',
    how: ['Pieds à la largeur des hanches, bras en arrière.', 'Lance les bras et saute le plus loin possible vers l’avant.', 'Réception fléchie et stable, reviens en marchant, puis repars.'],
    err: 'Perdre l’équilibre à la réception. Saute un peu moins loin, mais arrive stable.' },
  'contraste': { n: 'Bloc contraste', g: 'Jambes', fig: 'bulgare', mat: 'Chaise calée, sac à dos lesté, élastique',
    how: ['Prépare le sac lourd, 5 kg à part (un second sac, ou des bouteilles d’eau dans un sac fermé), la chaise calée et 3 m libres.', '5 squats bulgares par jambe. Pose le sac, souffle 20 secondes.', '5 sauts verticaux au maximum. Souffle 20 secondes.', '5 sauts avec 5 kg serrés contre toi. Souffle 20 secondes.', '5 sauts en longueur, puis 3 minutes de repos. Si tu sautes nettement moins haut ou moins loin, arrête le bloc.'],
        err: 'Te presser sur les sauts. Chacun est au maximum.' },
  'combat': { n: 'Cardio de combat', g: 'Cardio', fig: 'combo', mat: 'Élastique bien ancré, un peu de place au sol',
    phases: [['Pieds-poings dans le vide', 15, 'frappes'], ['Entrées à l’élastique', 10, 'uchikomi'], ['Ventre au sol, puis debout', 5, 'auSol']],
    how: ['Avant de lancer : élastique ancré, poignées à portée de main, sol dégagé.', '15 secondes de pieds-poings dans le vide, vite, à environ 9 sur 10 : un rythme que tu peux tenir cinq fois.', '10 secondes d’entrées à l’élastique : tire, puis pivote.', '5 secondes : mains au sol, jambes jetées en arrière, ventre au sol, puis debout en garde.', 'Marche 25 secondes, souffle long. Cinq efforts font un combat.'],
        err: 'Partir trop vite et t’écrouler. Le cinquième effort doit ressembler au premier.' },
  'tirage-lourd': { n: 'Tirage lourd à un bras', g: 'Haut du corps', fig: 'tirageLourd', mat: 'Élastique jaune, ancrage solide, serviette',
    how: ['Passe une serviette dans l’élastique jaune. Teste l’ancrage, à hauteur de poitrine.', 'Recule, pieds décalés, buste droit et immobile.', 'Tire le coude derrière toi en 1 seconde. Tiens 2 secondes, omoplate serrée.', 'Reviens en 2 secondes. Souffle en tirant.', 'Trop facile à 12 répétitions ? Recule d’un demi-pas. Moins de 10 ? Avance.'],
        err: 'Tourner le buste pour tricher. Rapproche-toi un peu de l’ancrage.' },
  'pompes-elastique': { n: 'Pompes avec élastique', g: 'Haut du corps', fig: 'pompeElas', mat: 'Élastique jaune dans le dos',
    how: ['Passe l’élastique jaune à plat sur tes omoplates, jamais sur la nuque. Coince chaque bout sous une paume.', 'Corps droit, ventre et fesses serrés.', 'Descends en 2 secondes en inspirant, coudes à 45°.', 'Repousse le sol à fond en soufflant.', 'Si 5 pompes explosives suivent : retire l’élastique en 15 secondes, puis pars.'],
        err: 'Le bassin s’affaisse. Détends un peu l’élastique et garde le corps droit.' },
  'tirage-un-bras': { n: 'Tirage léger à un bras', g: 'Haut du corps', fig: 'tirageUn', mat: 'Élastique bleu, ancrage solide',
    how: ['Élastique bleu à hauteur de poitrine, tenu d’une main. Buste droit.', 'Tire le coude près du corps en 1 seconde et serre l’omoplate 1 seconde.', 'Reviens en 2 secondes, en freinant.', 'Si la séance dit « rapide » : tire d’un coup sec, sans tenir, mais freine toujours le retour.'],
        err: 'Laisser l’élastique te ramener. Le retour se freine.' },
  'poing-elastique': { n: 'Coup de poing à l’élastique', g: 'Combat', fig: 'poingElas', mat: 'Élastique bleu, ancrage solide derrière toi',
    how: ['Élastique bleu ancré derrière toi, à hauteur d’épaule. Il passe sous ton bras, son bout dans la main arrière.', 'En garde, avance jusqu’à une légère tension.', 'Pousse dans le pied arrière, tourne le bassin, puis envoie le poing. Souffle court à l’impact. Ne claque pas le coude.', 'Reviens en garde en freinant. Un coup toutes les 3 secondes.', 'Pour l’autre bras, inverse ta garde : la main qui frappe reste la main arrière.'],
        err: 'Frapper avec le bras seul. La force vient du pied et du bassin.' },
  'gainage-complet': { n: 'Gainage, trois positions', g: 'Tronc', fig: 'gainageSac', mat: 'Sac à dos lesté, porté sur le dos',
    phases: [['Planche, sac sur le dos', 0, 'gainageSac'], ['Pose le sac, tourne-toi sur un côté', -10, 'lateral'], ['Planche latérale, premier côté', 0, 'lateral'], ['Change de côté', -10, 'lateral', 1], ['Planche latérale, second côté', 0, 'lateral', 1]],
    how: ['Enfile le sac, sangles serrées. Avant-bras au sol, coudes sous les épaules.', 'Serre le ventre et les fesses. Respire sans creuser le dos.', 'Au bip, tu as 10 secondes : pose le sac et tourne-toi sur un côté, coude sous l’épaule, hanches hautes.', 'Au bip suivant, 10 secondes pour changer de côté. Les trois positions font une série.'],
        err: 'Bloquer la respiration ou creuser le dos.' },
  'kick-elastique': { n: 'Coup de pied à l’élastique', g: 'Combat', fig: 'kickElas', mat: 'Élastique bleu à la cheville, ancrage solide derrière toi',
    how: ['Attache l’élastique bleu à la cheville arrière, par-dessus la chaussette. Ancrage bas, derrière toi.', 'En garde, élastique à peine tendu. Premiers coups à 70 %, hauteur de cuisse.', 'Monte le genou, pivote sur le pied d’appui, passe le bassin, puis fouette.', 'Repose le pied en contrôle : l’élastique te tire en arrière.', 'Un coup toutes les 3 secondes. Inverse ta garde pour l’autre jambe.'],
        err: 'Tendre trop l’élastique. Le geste doit rester rapide et propre.' },
  'kick-vite': { n: 'Coup de pied, vitesse maximale', g: 'Combat', fig: 'kickVite', mat: 'Sans matériel',
    how: ['Enlève l’élastique et attends 5 minutes, en marchant.', 'Le même coup de pied circulaire, le plus vite possible.', 'Reprends ta garde complète entre deux coups. Fais une jambe, puis l’autre.'],
    err: 'Enchaîner fatigué. Arrête la série dès que la vitesse baisse.' },
  'ecart': { n: 'Grand écart latéral', g: 'Hanches', fig: 'ecart', mat: 'Tapis',
    how: ['Assis au sol, écarte les jambes jusqu’à une tension supportable, genoux vers le plafond.', 'Bascule le bassin vers l’avant, dos long, mains devant toi.', 'Souffle lentement et avance un peu à chaque expiration, 30 secondes.', 'Corps chaud uniquement. Reviens en t’aidant des mains.'],
        err: 'Forcer ou rebondir. L’étirement reste confortable.' },
  'entrees-duo': { n: 'Entrées rapides avec partenaire', g: 'Combat', fig: 'uchikomi', mat: 'Un partenaire',
    how: ['Prends ta vraie saisie de combat. Ton partenaire reste souple.', 'Tire, pivote, place tes hanches, puis ressors. Ne projette pas.', '10 secondes à vitesse maximale, gestes propres.', '2 minutes de repos complet. Quatre séries et tu t’arrêtes, même si tu te sens bien.'],
    err: 'En faire plus parce que tu te sens frais. La fraîcheur, garde-la pour samedi.' },
  'accelerations': { n: 'Accélérations', g: 'Échauffement', fig: 'accel', mat: 'Un peu d’espace, ou sur place',
    how: ['Pars doucement et accélère jusqu’à presque ta vitesse maximale.', 'Sans espace, fais-le sur place, genoux hauts.', 'Marche un peu entre deux.'], err: 'Partir à fond dès le premier pas.' },
  'cercles-bras': { n: 'Cercles de bras', g: 'Échauffement', fig: 'cercles', mat: 'Sans matériel',
    phases: [['Vers l’avant', 30], ['Vers l’arrière', 30]],
    how: ['Bras tendus, fais de grands cercles vers l’avant.', 'Change de sens à la moitié.'], err: 'Aller trop vite dès le début.' },
  'test': { n: 'Tests du jour', g: 'Tests', fig: 'sautLongueur', mat: 'Mètre ruban, élastique, chrono',
    how: ['Saut en longueur sans élan : mesure des orteils au talon le plus proche, garde le meilleur de 3 essais, avec 45 secondes entre deux essais.', 'Tirages à un bras : le maximum en une série, élastique jaune, toujours à la même distance de l’ancrage. 1 seconde pour tirer, 1 seconde pour revenir, sans tenir. Fais les deux bras et note le plus faible.', 'Entrées à l’élastique : compte-les pendant 30 secondes.', 'Souffle 3 minutes entre deux tests et avant la suite. Refais-les toujours de la même façon.'], err: 'Changer d’élastique ou de distance d’un test à l’autre : les résultats ne se comparent plus.' },
};

// Rythme : [secondes par répétition, consigne, repos avant l'exercice suivant]. RAPIDE remplace la consigne quand la séance demande de la vitesse.
const RYTHME = {
  'corde': [0, '', 30], 'squat-lent': [6, 'Descends en 4 s, remonte en 2 s', 30], 'fente-arriere': [3, 'Descends en 2 s, remonte en 1 s', 30], 'montees': [0, '', 30], 'accelerations': [0, '', 120], 'cercles-bras': [0, '', 15],
  'pompes': [3, 'Descends en 2 s, pousse en 1 s', 45], 'tirage': [4, 'Tire en 1 s, tiens 1 s, reviens en 2 s', 90], 'test': [0, '', 180], 'sauts': [3, 'Un saut toutes les 3 s', 120],
  'bulgare': [3, 'Descends en 2 s, remonte vite, 15 s pour changer de jambe', 120], 'souleve': [4, 'Descends en 3 s, remonte en 1 s', 60], 'pont-une-jambe': [4, 'Monte en 1 s, tiens 1 s, descends en 2 s', 180], 'contraste': [0, '', 180],
  'saut-sac': [3, 'Un saut toutes les 3 s', 120], 'saut-longueur': [5, 'Un saut toutes les 5 s, le temps de revenir', 120], 'combat': [0, '', 180],
  'tirage-lourd': [5, 'Tire en 1 s, tiens 2 s, reviens en 2 s', 150], 'pompes-elastique': [3, 'Descends en 2 s, remonte à fond', 120], 'tirage-un-bras': [4, 'Tire en 1 s, tiens 1 s, reviens en 2 s', 90],
  'poing-elastique': [3, 'Un coup toutes les 3 s', 60], 'pompes-explosives': [3, 'Une pompe toutes les 3 s', 180], 'gainage-complet': [0, '', 60], 'genou-elastique': [5, 'Monte en 1 s, tiens 1 s, redescends en 3 s', 30],
  'jambe-cote': [6, 'Monte en 1 s, tiens 3 s, redescends en 2 s', 30], 'fente-basse': [0, '', 15], 'papillon': [0, '', 15], 'ecart': [0, '', 60], 'kick-elastique': [3, 'Un coup toutes les 3 s', 300], 'kick-vite': [4, 'Un coup toutes les 4 s', 180],
  'uchikomi-duo': [0, '', 180], 'pont-fessier': [4, 'Monte en 1 s, tiens 1 s, descends en 2 s', 60],
};
const RAPIDE = { 'tirage-un-bras': 'Tire d’un coup sec, reviens en 2 s', 'pont-une-jambe': 'Monte le plus vite possible, tiens 1 s, descends en 2 s', 'pompes-elastique': 'Descends en 2 s, remonte à fond, puis 15 s pour retirer l’élastique' };
const AVEC_ANCRAGE = ['tirage', 'tirage-lourd', 'tirage-un-bras', 'poing-elastique', 'kick-elastique', 'uchikomi', 'combat', 'test'];
const ANCRAGE = 'Poteau fixe, ou porte fermée à clé que tu dois pousser pour ouvrir. Ainsi, ta traction la plaque contre son cadre. Si elle s’ouvre en tirant vers toi, ne l’utilise pas. Fais un gros nœud, coince-le derrière la porte, côté gonds. Jamais une poignée ni une chaise. Tire trois fois doucement pour tester. Vérifie que l’élastique n’est pas fendu.';

// Programme validé le 31 décembre 2026, recopié de l'onglet « Programme » du document de préparation.
// Colonnes : semaine 1, semaines 2 et 3, semaine 4, semaines 5 et 6, semaine 7, semaine 8.
const COL = [0, 0, 1, 1, 2, 3, 3, 4, 5];
// [exercice, dose ou doses par colonne, { n: précision, r: repos (60 s sinon), p: pause entre deux blocs, a: pause après l'exercice }]
const HANCHES = [['genou-elastique', '2 x 10', { n: 'par jambe, élastique bleu', r: 30 }], ['jambe-cote', '2 x 6', { n: 'par jambe, tenue 3 s', r: 30 }], ['fente-basse', '2 x 30 s', { n: 'par côté', r: 10 }], ['papillon', '2 x 30 s', { r: 10 }], ['ecart', '2 x 30 s', { r: 15 }]];
const ECHAUF_A = [['corde', '3 min', { r: 0 }], ['squat-lent', '1 x 10'], ['fente-arriere', '1 x 8', { n: 'par jambe' }], ['montees', '2 min', { r: 0 }], ['accelerations', '3 x 10 s', { r: 20 }]];
const ECHAUF_B = [['corde', '4 min', { r: 0 }], ['cercles-bras', '1 min', { r: 0 }], ['pompes', '1 x 10', { n: 'faciles' }], ['tirage', '1 x 15', { n: 'léger' }]];
const RESERVE = 'S’il te reste plus de 2 répétitions en réserve, ajoute 2 kg dans le sac ou tends plus l’élastique. Si c’est trop dur, baisse la charge et garde la vitesse.';
const SACS = ['5 à 10 kg', '10 à 15 kg', '10 kg', '15 à 20 kg', '15 à 20 kg', '15 kg']; // le même sac pour toute la séance du samedi
const LEGER = 'N’ajoute ni poids ni tension. Garde 3 répétitions en réserve et bouge vite.';
const PLAN = {
  1: { titre: 'Hanches, 15 min', l: HANCHES },
  2: { nom: 'Haut du corps', mot: 'Haut', conseil: RESERVE, ech: ECHAUF_B, l: [
    ['tirage-lourd', ['4 x 10 à 12', '4 x 10 à 12', '3 x 10', '4 x 10 à 12', '4 x 10', '3 x 10'], { r: [120, 120, 120, 120, 120, 150], a: [120, 120, 120, 120, 120, 150], n: ['par bras', 'par bras', 'par bras', 'par bras, élastique plus tendu', 'par bras, élastique plus tendu', 'par bras'] }],
    ['pompes-elastique', ['4 x 8', '4 x 6', '2 x 6', '3 x 5', '3 x 5', '2 x 5'], { r: [120, 120, 120, 120, 120, 150], n: ['', 'élastique plus tendu', '', 'puis 5 pompes explosives sans élastique, à chaque série', 'puis 5 pompes explosives sans élastique, à chaque série', ''] }],
    ['tirage-un-bras', ['2 x 10', '2 x 12', '2 x 10', '2 x 10', '2 x 10', ''], { n: ['par bras', 'par bras', 'par bras', 'par bras, tirage rapide', 'par bras, tirage rapide', ''] }],
    ['poing-elastique', ['2 x 8', '2 x 8', '2 x 8', '3 x 6', '3 x 5', '2 x 5'], { r: [60, 60, 60, 90, 90, 60], n: ['par côté', 'par côté', 'par côté', 'par côté, vitesse maximale', 'par côté, vitesse maximale', 'par côté'] }],
    ['gainage-complet', ['2 x 30 s', '2 x 45 s', '2 x 30 s', '2 x 45 s', '2 x 40 s', '2 x 30 s'], { n: ['5 kg', '5 à 10 kg', '5 kg', '5 à 10 kg', '5 à 10 kg', '5 kg'].map(k => `dans chaque position, sac de ${k}`) }]] },
  3: { titre: 'Avant la boxe', l: [['corde', '5 min', { r: 0 }],
    ['kick-elastique', ['2 x 5', '3 x 5', '2 x 5', '3 x 5', '3 x 5', '2 x 5'], { n: 'par jambe', a: 300 }],
    ['kick-vite', ['3 x 3', '3 x 5', '2 x 3', '4 x 4', '4 x 3', '3 x 3'], { n: 'par jambe, 5 min après' }]] },
  4: { titre: 'À la fin du cours', l: [['uchikomi-duo', [1, 2, 2, 2, 2, 1].map(n => `${n} bloc${n > 1 ? 's' : ''} de 10 x 20 s`), { n: 'projection au bip', r: 10, p: 300 }]] },
  5: { titre: 'Hanches, 15 min', mot: 'Hanches', l: HANCHES },
  6: { nom: 'Jambes et cardio', mot: 'Jambes', conseil: RESERVE, ech: ECHAUF_A, l: [
    ['sauts', ['3 x 4', '4 x 5', '3 x 4', '', '', '3 x 3'], { r: 90, n: 'au maximum' }],
    ['bulgare', ['3 x 8', '4 x 8', '3 x 6', '', '', '2 x 5'], { r: 120, n: ['par jambe, sac de 5 à 10 kg', 'par jambe, sac de 10 à 15 kg', 'par jambe, sac de 10 kg', '', '', 'par jambe, sac de 15 kg'] }],
    ['contraste', ['', '', '', '4 tours de 4 exercices', '3 tours de 4 exercices', ''], { r: 20, p: 180, n: 'sac de 15 à 20 kg pour le squat' }],
    ['souleve', ['3 x 8', '3 x 10', '2 x 8', '3 x 8', '2 x 8', ''], { n: SACS.map(k => `par jambe, sac de ${k}`) }],
    ['pont-une-jambe', ['3 x 10', '3 x 12', '2 x 10', '3 x 10', '2 x 8', ''], { n: SACS.map((k, i) => `par jambe, sac de ${k}${i > 2 ? ', montée rapide' : ''}`) }],
    ['combat', [2, 3, 2, 4, 3, 2].map(n => n + ' combats de 5 x 30 s'), { r: 25, p: [240, 180, 180, 180, 180, 300], n: ['4 min', '3 min', '3 min', '3 min', '3 min', '5 min'].map(t => t + ' de repos entre deux combats') }]] },
};
// Un tour du bloc contraste
const TOUR = [['bulgare', '5 répétitions', 'par jambe, sac de 15 à 20 kg'], ['sauts', '5 sauts', 'au maximum'], ['saut-sac', '5 sauts', 'sac de 5 kg serré contre toi'], ['saut-longueur', '5 sauts', 'le plus loin possible']];
// Avant le 11 janvier : apprendre les gestes, 2 séries, charge légère, sans cardio de combat
const DEPART = '2026-12-31';
const APPRENDRE = {
  2: [['tirage-lourd', '2 x 10 à 12', { r: 150, n: 'par bras' }], ['pompes-elastique', '2 x 8', { r: 150 }], ['tirage-un-bras', '2 x 10', { n: 'par bras' }], ['poing-elastique', '2 x 8', { n: 'par côté' }], ['gainage-complet', '2 x 30 s', { n: 'dans chaque position' }]],
  6: [['sauts', '2 x 4', { r: 90, n: 'au maximum' }], ['bulgare', '2 x 8', { r: 120, n: 'par jambe, sac léger' }], ['souleve', '2 x 8', { n: 'par jambe, sac léger' }], ['pont-une-jambe', '2 x 10', { n: 'par jambe' }]],
};
const TESTS = { dates: ['2027-01-16', '2027-02-06', '2027-02-27'], l: [['saut', 'Saut en longueur (cm)'], ['tirages', 'Tirages à un bras, bras le plus faible'], ['entrees', 'Entrées à l’élastique en 30 s']] };
// Séances légères faites avant le nouveau programme, gardées pour l'historique
const REPRISE = [['squat-chaise', '2 x 8', { n: 'facile' }], ['pompes', '2 x 8', { n: 'facile' }], ['tirage', '2 x 8', { n: 'facile' }], ['pont-fessier', '2 x 12'], ['gainage', '2 x 30 s'], ['mob-hanches', '3 min', { r: 0 }], ['mob-epaules', '2 min', { r: 0 }], ['genou-elastique', '2 x 10', { n: 'par jambe, facile', r: 0 }], ['papillon', '2 x 30 s', { r: 0 }]];
const ECHAUF = [['montees', '3 min', { n: 'après 3 min de marche rapide', r: 0 }], ['pont-fessier', '1 x 15', { n: 'sans élastique' }], ['squat-lent', '1 x 10']];
const SPORT = ['Repos ou marche', 'Foot, 90 min', '', 'Boxe, 1 h à 1 h 30', 'Jiu-jitsu fighting, 1 h 30', 'Hanches, 15 min', ''];
const JEUDI = { 1: ['Sorties d’immobilisation, projection principale', '6 départs au sol de 15 s, puis 20 entrées propres'], 4: ['Enchaîner frappe, saisie, projection', '6 enchaînements, 40 s de repos'], 7: ['Combat complet', '3 combats de 3 min, 5 min de repos'], 8: ['Vitesse et scénarios', '2 combats souples de 3 min : mener d’un point, être mené d’un point'] };
const SEM9 = {
  1: { t: 'Hanches et marche, 25 min', s: 'Pas de foot aujourd’hui. Marche tranquille, puis les hanches.', l: HANCHES },
  2: { t: 'Séance courte, 35 min', s: 'Peu de répétitions, mais toutes rapides.', mot: 'Vitesse', ech: [ECHAUF_B[0], ['squat-lent', '1 x 10'], ['accelerations', '3 x 10 s', { r: 20 }], ...ECHAUF_B.slice(1)], l: [['sauts', '3 x 3', { r: 90, n: 'au maximum' }], ['tirage-un-bras', '2 x 6', { r: 90, n: 'par bras, tirage rapide' }], ['pompes-explosives', '2 x 5', { r: 120 }], ['combat', '1 combat de 5 x 30 s', { r: 25 }]] },
  3: { t: 'Boxe technique, 45 min', s: 'Sans sparring dur.', l: [] },
  4: { t: 'Jiu-jitsu court', s: 'Quelques entrées rapides, puis tu t’arrêtes frais.', titre: 'À la fin du cours', l: [['entrees-duo', '4 x 10 s', { n: 'sans projeter, repos complet', r: 120 }]] },
  5: { t: 'Repos, sac prêt', s: 'Coucher tôt. Coche ton sac ci-dessous.', l: [] },
};
const JOURJ = [['Pesée', 'À partir de 9 h, à confirmer sur ta convocation. T-shirt et short : prends-en un sous le genou et un plus court.'], ['Avant la pesée', 'Petit-déjeuner léger et habituel si le poids le permet.'], ['Après la pesée', 'Pain, banane et eau. Aucun nouvel aliment.'], ['Échauffement', 'À finir 5 à 10 min avant l’appel : corde 3 min, mobilité 3 min, garde et frappes 3 min, puis 3 x 10 s d’entrées rapides. Reste au chaud.'], ['Entre les combats', '5 min de récupération au maximum : marche, respire lentement, bois quelques gorgées, puis 2 x 10 s d’accélérations.']];
const SAC = ['Judogi blanc', 'Protections rouges (mains, tibias, pieds)', 'Protections bleues (mains, tibias, pieds)', 'Protège-dents', 'Passeport sportif', 'Justificatif médical demandé par le club', 'T-shirt et deux shorts pour la pesée', 'Pain, bananes, eau'];

// Aliments : nom, kcal et protéines pour 100 g (valeurs moyennes), rayon, poids d'une pièce, famille
const AL = {
  oeuf: ['Œufs', 140, 12.7, 'Frais', 50, 'œufs'], comte: ['Comté', 418, 27, 'Frais', 0, 'fromage'],
  poulet: ['Blanc de poulet', 110, 23.5, 'Viande et poisson', 0, 'volaille'], dinde: ['Escalope de dinde', 109, 24, 'Viande et poisson', 0, 'volaille'],
  porc: ['Filet mignon de porc', 120, 22, 'Viande et poisson', 0, 'porc'],
  boeuf: ['Bœuf haché 5 %', 128, 21, 'Viande et poisson', 0, 'bœuf'], saumon: ['Pavé de saumon', 200, 20.5, 'Viande et poisson', 0, 'poisson'],
  cabillaud: ['Dos de cabillaud', 78, 18, 'Viande et poisson', 0, 'poisson'], thon: ['Thon au naturel, égoutté', 113, 26, 'Épicerie', 0, 'poisson'],
  riz: ['Riz, poids cru', 350, 7.3, 'Épicerie', 0, ''], pates: ['Pâtes, poids cru', 355, 12.5, 'Épicerie', 0, 'gluten'],
  quinoa: ['Quinoa, poids cru', 360, 14, 'Épicerie', 0, ''], pdt: ['Pommes de terre', 80, 1.9, 'Fruits et légumes', 0, ''],
  patate: ['Patate douce', 80, 1.6, 'Fruits et légumes', 0, ''], pain: ['Pain complet', 245, 9, 'Épicerie', 0, 'gluten'],
  avoine: ['Flocons d’avoine', 370, 12.5, 'Épicerie', 0, 'gluten'], farine: ['Farine de blé', 350, 10, 'Épicerie', 0, 'gluten'],
  corail: ['Lentilles corail, poids cru', 345, 25, 'Épicerie', 0, ''], rouges: ['Haricots rouges cuits', 110, 8, 'Épicerie', 0, ''],
  tomate: ['Tomates concassées', 25, 1.2, 'Épicerie', 0, ''], coco: ['Lait de coco', 185, 1.8, 'Épicerie', 0, ''],
  poivron: ['Poivron', 28, 1, 'Fruits et légumes', 0, ''], courgette: ['Courgette', 17, 1.2, 'Fruits et légumes', 0, ''],
  brocoli: ['Brocoli', 32, 2.8, 'Fruits et légumes', 0, ''], haricots: ['Haricots verts', 30, 2, 'Fruits et légumes', 0, ''],
  epinards: ['Épinards', 24, 2.8, 'Fruits et légumes', 0, ''], carotte: ['Carottes', 38, 0.7, 'Fruits et légumes', 0, ''],
  champi: ['Champignons', 24, 2.6, 'Fruits et légumes', 0, ''], salade: ['Salade verte', 15, 1.3, 'Fruits et légumes', 0, ''],
  crudites: ['Tomate et concombre', 17, 0.8, 'Fruits et légumes', 0, ''], avocat: ['Avocat', 180, 1.8, 'Fruits et légumes', 0, ''],
  oignon: ['Oignon', 40, 1.2, 'Fruits et légumes', 0, ''], banane: ['Bananes', 90, 1.1, 'Fruits et légumes', 120, ''],
  orange: ['Oranges', 46, 0.8, 'Fruits et légumes', 150, ''], rougesf: ['Fruits rouges surgelés', 45, 1, 'Surgelés', 0, ''],
  soja: ['Boisson de soja enrichie en calcium', 40, 3.4, 'Frais', 0, 'soja'], laitsl: ['Lait sans lactose', 46, 3.3, 'Frais', 0, 'lait'],
  yaourt: ['Yaourts de soja', 55, 4, 'Frais', 100, 'soja'], cacahuete: ['Beurre de cacahuète', 610, 26, 'Épicerie', 0, 'arachide'],
  huile: ['Huile d’olive ou de colza', 900, 0, 'Épicerie', 0, ''], miel: ['Miel', 325, 0.4, 'Épicerie', 0, ''], sojasauce: ['Sauce soja', 60, 8, 'Épicerie', 0, 'soja'],
};

// Prix en euros par kilo ou par litre, à revoir de temps en temps. Relevés en décembre 2026 sur e.leclerc (marques du magasin), complétés par
// des relevés publics chez E.Leclerc (kostoapp.fr, plassiette.com). ESTIMES : pas de prix Leclerc trouvé, ordre de grandeur en grande surface.
// Le drive de Paridis n'affiche pas ses prix sans connexion : ce ne sont donc pas les prix exacts de ce magasin.
const PRIX = {
  oeuf: 3.85, comte: 14.03, poulet: 12.97, dinde: 14.54, porc: 12, boeuf: 15, saumon: 20.58, cabillaud: 19.98, thon: 13.07, riz: 2.58, pates: 1.1,
  quinoa: 4.78, pdt: .9, patate: 3.3, pain: 2.27, avoine: 1.58, farine: .54, corail: 3.5, rouges: 2.78, tomate: 1.18, coco: 3.3, poivron: 3.8, courgette: 2.66,
  brocoli: 2.2, haricots: 1.85, epinards: 1.29, carotte: 1.49, champi: 2.65, salade: 5, crudites: 3.2, avocat: 6.5, oignon: 2, banane: 1.65, orange: 1.33,
  rougesf: 6.5, soja: .96, laitsl: 1.25, yaourt: 2.67, cacahuete: 7.66, huile: 8, miel: 4.99, sojasauce: 4.75,
};
const ESTIMES = ['porc', 'boeuf', 'salade', 'crudites', 'avocat', 'rougesf', 'huile'];

// Recettes : quantités en grammes pour 1 portion.
const RE = {
  oeufs: { n: 'Œufs, pain et orange', c: 'matin', m: 10, i: { oeuf: 150, pain: 100, orange: 150, comte: 20 },
    s: ['Fais chauffer une poêle avec quelques gouttes d’huile, à feu moyen.', 'Casse les 3 œufs et cuis-les 3 min, ou brouille-les 2 min.', 'Sers avec le pain, le comté et l’orange.'], k: 'À manger tout de suite.' },
  porridge: { n: 'Porridge banane et cacahuète', c: 'matin', m: 8, i: { avoine: 80, soja: 300, banane: 120, cacahuete: 20 },
    s: ['Verse l’avoine et la boisson de soja dans une casserole.', 'Remue 5 min à feu doux, jusqu’à ce que ça épaississe.', 'Ajoute la banane en rondelles et le beurre de cacahuète.'], k: 'Se prépare aussi la veille, à froid, au frigo.' },
  galette: { n: 'Pancakes avoine et banane', c: 'matin', m: 15, i: { avoine: 80, oeuf: 100, banane: 120, soja: 100, miel: 10, huile: 5 },
    s: ['Mixe l’avoine, les œufs, la banane et la boisson de soja.', 'Laisse reposer 5 min.', 'Cuis des petites galettes 2 min par face dans une poêle huilée.', 'Ajoute le miel.'], k: '24 h au frigo, à réchauffer à la poêle.' },
  crepes: { n: 'Crêpes sans lactose, banane, yaourt', c: 'gouter', m: 30, base: 5, i: { farine: 50, laitsl: 100, oeuf: 30, huile: 4, banane: 120, yaourt: 100 },
    s: ['Creuse un puits dans la farine, ajoute les œufs et l’huile, puis mélange.', 'Verse le lait sans lactose petit à petit, en fouettant. Laisse reposer 20 min si tu peux.', 'Cuis une petite louche de pâte 1 min par face dans une poêle chaude et huilée.', 'Compte 2 crêpes par portion, avec une banane et un yaourt de soja.'], k: 'Pour 5 portions, tu obtiens environ 10 crêpes. 2 jours au frigo sous film, ou au congélateur.' },
  tartines: { n: 'Tartines cacahuète et banane', c: 'gouter', m: 5, i: { pain: 80, cacahuete: 25, banane: 120, soja: 200 },
    s: ['Grille le pain.', 'Tartine-le de beurre de cacahuète et ajoute la banane en rondelles.', 'Accompagne d’un verre de boisson de soja.'], k: 'Se transporte bien avant l’entraînement.' },
  smoothie: { n: 'Smoothie fruits rouges et avoine', c: 'gouter', m: 5, i: { soja: 300, banane: 120, avoine: 40, rougesf: 100, yaourt: 100 },
    s: ['Mets tout dans le blender.', 'Mixe 1 min, ajoute un peu d’eau si c’est trop épais.'], k: 'À boire dans l’heure.' },
  'poulet-riz': { n: 'Poulet, riz et légumes sautés', c: 'plat', f: 'moitie', m: 25, i: { poulet: 150, riz: 115, poivron: 100, courgette: 120, huile: 12 },
    s: ['Lance la cuisson du riz.', 'Coupe le poulet en lanières et dore-le 6 à 8 min à feu vif, jusqu’à ce qu’il soit bien blanc au centre.', 'Réserve-le, puis fais sauter les légumes 6 min.', 'Remets le poulet, sale, poivre et sers avec le riz.'], k: '2 jours au frigo. Mets le riz au frais dans l’heure qui suit la cuisson.' },
  'porc-champi': { n: 'Filet mignon aux champignons et riz', c: 'plat', f: 'moitie', m: 30, i: { porc: 140, riz: 115, champi: 180, oignon: 50, coco: 30, huile: 10 },
    s: ['Lance la cuisson du riz.', 'Coupe le porc en médaillons de 2 cm et dore-les 4 min par face, puis réserve-les.', 'Fais sauter l’oignon et les champignons 7 min dans la même poêle.', 'Ajoute le lait de coco et un peu de moutarde, remets la viande et laisse mijoter 5 min.'], k: '2 jours au frigo.' },
  'pates-poulet': { n: 'Pâtes au poulet et champignons', c: 'plat', f: 'moitie', m: 25, i: { pates: 120, poulet: 125, champi: 150, epinards: 80, huile: 12 },
    s: ['Fais cuire les pâtes et garde une louche d’eau de cuisson.', 'Dore le poulet en morceaux 7 min, jusqu’à ce qu’il soit bien blanc au centre.', 'Ajoute les champignons 6 min, puis les épinards 2 min.', 'Mélange avec les pâtes et l’eau de cuisson.'], k: '2 jours au frigo.' },
  'pates-thon': { n: 'Pâtes au thon et à la tomate', c: 'plat', f: 'moitie', m: 15, i: { pates: 120, thon: 110, tomate: 200, oignon: 50, huile: 10 },
    s: ['Fais cuire les pâtes.', 'Fais revenir l’oignon 4 min dans l’huile, puis ajoute la tomate et laisse réduire 8 min.', 'Ajoute le thon égoutté hors du feu et mélange avec les pâtes.'], k: '2 jours au frigo.' },
  bolo: { n: 'Pâtes bolognaise', c: 'plat', f: 'moitie', m: 30, i: { pates: 120, boeuf: 130, tomate: 200, carotte: 80, oignon: 50, huile: 8 },
    s: ['Fais revenir l’oignon et la carotte râpée 5 min dans l’huile.', 'Ajoute le bœuf et émiette-le jusqu’à ce qu’il soit bien cuit.', 'Verse la tomate et laisse mijoter 15 min pendant que les pâtes cuisent.'], k: '2 jours au frigo. La sauce se congèle.' },
  saumon: { n: 'Saumon, pommes de terre, haricots verts', c: 'plat', f: 'moitie', m: 30, i: { saumon: 150, pdt: 450, haricots: 200, huile: 8 },
    s: ['Coupe les pommes de terre en morceaux et cuis-les 20 min à l’eau salée.', 'Ajoute les haricots verts pour les 8 dernières minutes.', 'Cuis le saumon 4 min côté peau, puis 2 à 3 min de l’autre côté.', 'Assaisonne avec l’huile, du citron, du sel et du poivre.'], k: '24 h au frigo.' },
  'poulet-patate': { n: 'Poulet rôti, patate douce, brocoli', c: 'plat', f: 'moitie', m: 35, i: { poulet: 150, patate: 450, brocoli: 200, huile: 12 },
    s: ['Préchauffe le four à 200 °C.', 'Mélange la patate douce en dés avec l’huile et du paprika, puis enfourne 15 min.', 'Ajoute le poulet et le brocoli, puis cuis encore 18 à 20 min.', 'Vérifie que le poulet est blanc au centre.'], k: '2 jours au frigo.' },
  coco: { n: 'Cabillaud coco, riz et carottes', c: 'plat', f: 'moitie', m: 25, i: { cabillaud: 180, riz: 115, carotte: 150, coco: 60, oignon: 40, huile: 6 },
    s: ['Lance la cuisson du riz.', 'Fais revenir l’oignon et les carottes en fines rondelles 8 min dans l’huile.', 'Ajoute le lait de coco, un peu d’eau et du curry.', 'Pose le poisson dedans, couvre et cuis 7 min à feu doux.'], k: '24 h au frigo.' },
  dahl: { n: 'Dahl de lentilles, riz et œufs', c: 'plat', f: 'moitie', m: 25, i: { corail: 60, riz: 90, oeuf: 100, tomate: 150, epinards: 100, oignon: 40, huile: 8 },
    s: ['Fais revenir l’oignon et du curry 3 min dans l’huile.', 'Ajoute les lentilles rincées, la tomate et 200 ml d’eau, puis cuis 15 min.', 'Ajoute les épinards pour les 3 dernières minutes.', 'Sers avec le riz et les œufs durs (9 min dans l’eau bouillante).'], k: '2 jours au frigo. À garder pour un soir sans sport juste après.' },
  chili: { n: 'Chili de bœuf et riz', c: 'plat', f: 'moitie', m: 35, i: { boeuf: 130, rouges: 120, riz: 95, tomate: 200, poivron: 80, oignon: 40, huile: 6 },
    s: ['Fais revenir l’oignon, le poivron et le bœuf 8 min dans l’huile.', 'Ajoute la tomate, les haricots rincés et du cumin.', 'Laisse mijoter 20 min pendant que le riz cuit.'], k: '2 jours au frigo, ou au congélateur. À éviter juste avant le sport à cause des haricots.' },
  quinoa: { n: 'Salade de poulet, quinoa et avocat', c: 'plat', f: 'quart', m: 20, i: { poulet: 160, quinoa: 60, crudites: 200, salade: 50, avocat: 70, huile: 12 },
    s: ['Rince le quinoa et cuis-le 12 min.', 'Fais dorer le poulet 6 à 8 min, puis coupe-le.', 'Mélange avec les légumes et l’avocat.', 'Assaisonne avec l’huile et du citron.'], k: '24 h au frigo, assaisonnement à part.' },
  omelette: { n: 'Omelette aux légumes', c: 'plat', f: 'quart', m: 15, i: { oeuf: 200, poivron: 100, champi: 120, salade: 60, pain: 60, comte: 20, huile: 10 },
    s: ['Fais sauter le poivron et les champignons 6 min dans la moitié de l’huile.', 'Verse les 4 œufs battus et cuis à feu moyen 4 min.', 'Ajoute le comté et plie. Sers avec la salade et le pain.'], k: 'À manger tout de suite.' },
  papillote: { n: 'Cabillaud en papillote', c: 'plat', f: 'quart', m: 30, i: { cabillaud: 200, pdt: 200, courgette: 200, crudites: 100, huile: 14 },
    s: ['Préchauffe le four à 200 °C et cuis les pommes de terre à l’eau.', 'Pose la courgette en fines rondelles, la tomate et le poisson sur du papier cuisson.', 'Ajoute l’huile, du citron et des herbes, puis referme.', 'Enfourne 18 min.'], k: 'À manger le jour même.' },
  wok: { n: 'Wok de dinde aux légumes', c: 'plat', f: 'quart', m: 20, i: { dinde: 170, riz: 45, brocoli: 150, carotte: 100, poivron: 80, sojasauce: 10, huile: 12 },
    s: ['Lance la cuisson du riz.', 'Saisis la dinde en lanières 6 min à feu vif, puis réserve-la.', 'Fais sauter les légumes 7 min : ils doivent rester croquants.', 'Remets la dinde, ajoute la sauce soja et mélange.'], k: '2 jours au frigo.' },
};
const CRENEAUX = [['matin', 'Matin', 'matin'], ['midi', 'Midi', 'plat'], ['gouter', 'Goûter', 'gouter'], ['soir', 'Soir', 'plat']];
// Deux semaines qui alternent, dimanche en premier (index de getDay)
const MENUS = [
  [['porridge', 'omelette', 'smoothie', 'chili'], ['oeufs', 'poulet-riz', 'crepes', 'saumon'], ['porridge', 'pates-thon', 'tartines', 'poulet-patate'], ['oeufs', 'porc-champi', 'crepes', 'bolo'], ['porridge', 'pates-poulet', 'crepes', 'poulet-patate'], ['galette', 'quinoa', 'smoothie', 'papillote'], ['oeufs', 'poulet-riz', 'crepes', 'dahl']],
  [['oeufs', 'quinoa', 'crepes', 'dahl'], ['porridge', 'bolo', 'smoothie', 'poulet-patate'], ['oeufs', 'pates-thon', 'crepes', 'coco'], ['galette', 'poulet-riz', 'crepes', 'saumon'], ['oeufs', 'pates-poulet', 'tartines', 'porc-champi'], ['porridge', 'omelette', 'crepes', 'wok'], ['galette', 'saumon', 'smoothie', 'chili']],
];
