# Brief — DA 41 à 45 (20 octobre 2026) : les deux fusions demandées et trois nouvelles pistes

Le 19 et le 20 octobre, Cécile et Annabelle ont relu toutes les pistes dans le hub. Leurs retours sont précis et se recoupent largement. Ces cinq DA doivent y répondre point par point : c'est la dernière ligne droite avant de verrouiller la direction artistique (prochain point le jeudi 22 octobre).

## À lire d'abord
1. `kickoff/retours-2026-10-20.md` : **tous les retours**, c'est-à-dire le journal des décisions et le carnet, piste par piste. Lis-le en entier.
2. `kickoff/charte-bbs-2026-resume.md` : la charte BBS V2 de janvier 2026, qui **fait loi**. Les pages de la charte, en images, sont dans `/private/tmp/claude-501/-Users-l-l-Desktop-Triaina-Site-Web--Planete-Bordeaux/944a7cdd-7f8a-42ad-9488-bc092e26c193/scratchpad/charte/p01.png` à `p26.png`.
3. `sources/brief-da-39-40.md` : comment la charte a été traduite en web, les contenus réels du Drive (salles, Cave, Syndicat), les clés photo `c_…` et la correspondance photos / salles. **Tout ce brief reste valable**, sauf ce que le présent fichier change.
4. `sources/brief-nouvelles-da.md` : le cahier des charges technique commun (gabarits `#accueil`, `#salles`, `#article`, fiche DA, build). Attention, la vérification d'âge change : voir plus bas.
5. Les sources des pistes citées par la cliente : `sources/da27_src.html`, `da29_src.html`, `da32_src.html`, `da33_src.html`, `da34_src.html`, `da35_src.html`, `da39_src.html` et `da40_src.html`. Ouvre aussi les maquettes construites sur http://127.0.0.1:8790/maquettes/NN-….html pour voir ce dont elles parlent.

## Ce que tous les retours imposent (valable pour les 5 DA)

### Structure et navigation
- **Le nom « Planète Bordeaux » dans l'en-tête** : l'identité du lieu doit se lire, pour qu'on sache sur quel site on est. Par exemple, le logo BBS accompagné du nom « Planète Bordeaux », ou un lockup dédié.
- **L'accueil explique d'abord « 1 lieu, 4 activités »** : il présente clairement les 4 activités (Syndicat, la Cave des Bordeaux, location de salles, capsules) et mène à chacune. Cette présentation arrive **avant** le détail de la Cave. Ensuite, des pages plus courtes et bien séparées, pour qu'on comprenne toujours de quelle activité on parle.
- **Le bouton « Vous êtes… » en rouge**, ou « Qui êtes-vous ? », ou « On vous guide », dans l'en-tête. Il mène à une **page ou un panneau dédié** : particuliers, professionnels, producteurs. Pas de méga-menu chargé : le « Vous êtes » de la 35 contenait trop de choses.
- **À retirer du menu** :
  - « Demander un devis », qui appartient à la page des salles ;
  - « Espace adhérent ». Un lien discret dans le pied de page suffit.
- **Le bandeau horaires fin**, comme sur la 29 : la date du jour et l'état des 4 activités, avec une pastille **verte (ouvert) ou rouge (fermé)** en direct (`PB.status`). Il doit être compact et pas trop détaillé : pas de grille d'horaires complète, Annabelle juge celles de la 33, de la 34 et de la 39 trop imposantes. Une fois qu'il est là, **on ne répète pas les horaires** sur chaque bloc.

### Écriture visuelle
- **Typographie** : Syne en bas de casse, comme la charte, mais **avec les graisses et les tailles de la 34**. Annabelle trouve que c'est ce qui ressemble le plus à la charte ; la 33 est trop grasse, surtout sur les chiffres.
  - Les titres ne doivent pas être trop grands (critique de la 32), ni trop arrondis.
  - **Quelques mots en EDO SZ**, comme dans la 39, avec parcimonie.
  - Le texte courant est une linéale sobre.
- **Couleur** : avec du peps, pas de pastel. La 27 et la 29 manquent de peps, alors que les touches de rouge, de jaune et de rosé dynamisent.
  - On alterne des sections sur fond de couleur et des sections sur fond blanc (idée de la 32).
  - La Cave sur un aplat rouge plein (34 et 39).
  - Des touches de jaune.
  - **Moins de rose**, et le rose jamais en grands aplats (34, 35).
  - Pas de bleu (30).
- **Photos** : coins arrondis, alignement décalé, tailles différentes, **bandes qui glissent** de droite à gauche (carrousel de la 34), avec une petite étiquette de légende sur la photo.
  - Pas de fond coloré derrière les légendes (critique de la 34).
  - Les **crédits photo sont discrets**, sans fond blanc.
  - Pas d'arches (31), pas d'esthétique carte postale (07, 30).
  - Pas de style cérémonial ni sombre.
- **Bouteilles graphiques** de la charte (`{{IMG:c_bouteilles}}`, à recadrer bouteille par bouteille) : par endroits, **inclinées dans différents sens**, comme dans la 39. Pas de bouteille sur la bannière d'un article.
- **Surlignage** : trait propre façon 35, **jaune de préférence**, moins répétitif et moins lourd que le rose.
- **Pinceau beige derrière les intitulés** : Annabelle note qu'il contraste peu avec le noir. Préfère un autre traitement : étiquette pleine, pinceau rouge avec texte blanc, ou pinceau beige sur un mot court très gras.
- **Animations mesurées** : une ou deux par page. Le fond coloré qui s'anime derrière le mot « Bordeaux » (34) a plu, mais si on le reprend, en moins large. Le changement de couleur des titres et des boutons au survol (33) aussi.

### Blocs précis qui ont plu
- **Couleurs de vin et AOP** : une section qui associe chaque couleur à ses AOP, avec les bouteilles (39, 40). Les noms d'AOP doivent être **lisibles** : mets-les en liste à puces.
- **« Ceux qui font nos vins »** (39, 40) : les portraits de vignerons, et le **bloc portrait et citation du président** (39), « très bien ».
- **Agenda** : façon 07, une photo avec la **date bien lisible dessus**, puis le nom et une phrase de détail sur fond blanc dessous, avec les **étiquettes de catégorie façon CIVB** (33). Il doit donner envie : celui de la 39 est trop sobre.
- **Grille bento et titre** (39) : ça fonctionne avec la charte.
- **Nous trouver** : une **carte** (Cécile), et la carte des domaines de la 35 (Annabelle : « top »). Le bloc Sortie 5 en **carte avec aplat de couleur**.
- **Pied de page** sur un **bandeau beige** (39), bien hiérarchisé.
- **Vérification d'âge et message sanitaire** : le rendu visuel de la 39 a plu, mais **en vignette, pas en pleine page**, comme la 29 : une carte centrée sur un voile léger, avec Oui / Non, le blocage si « Non », et le message sanitaire dans la vignette. Le bandeau sanitaire du pied de page reste.

### Location de salles
- **Ce qui a plu** :
  - le **quinconce de photos** avec le formulaire de devis intégré dans la page (34) ;
  - la section salles sur **fond beige**, avec les surfaces et un lien clair vers le devis (27) ;
  - la hiérarchie, le récapitulatif par salle et le **matériel disponible** (33) ;
  - la page salles de la 35, préférée par Annabelle ;
  - des **vignettes photo des salles** au moment de choisir la salle dans le devis (28).
- **Ce qu'il faut éviter** :
  - trop de contenu et trop de boutons sur la page (34) ;
  - trop de rose (34) ;
  - les contours noirs sur les fiches salles (33) ;
  - une présentation trop stricte (39).
- **Le curseur « Vous serez combien ? »** : Annabelle l'aime, Cécile n'en voit pas l'intérêt. Remplace-le par un **filtre simple par capacité** (par exemple trois boutons « jusqu'à 40 », « 40–100 », « 100 et plus ») qui grise les salles trop petites. Ou bien n'en mets pas.
- **Données réelles** : Cabernet 76 m² (60 pers.), Merlot 217 m² (100 pers., local traiteur et terrasse), Sauvignon 92 m² (80 pers.), Espace Bordeaux 385 m² modulable, salle de dégustation 120 m² (40 postes), Marinier 76 m² (60 pers.). Jusqu'à 250 personnes, à partir de 300 € la demi-journée. Contact : 05 57 97 19 20, accueil@planete-bordeaux.pro.

### Article
- **Ce qui a plu** :
  - l'éditorial de la 27, de la 29 et de la 39 ;
  - « Très joli, propre, simple mais travaillé » (33) ;
  - la 35 avec l'échelle typographique de la 34.
- **Le bloc « En pratique »** : **jamais sur fond noir**. Fond clair ou beige, avec les boutons de lien à l'intérieur.

### Toujours
- Le site est **clair, sur fond blanc** : c'est décidé, on n'y revient pas.
- Seulement les **couleurs de la charte** : rouge principal `#BF1818` (jamais `#E50041`), rosé `#EF8B94`, blanc `#F6D522`, crémant `#E0BF8A`, noir `#020203`, et les secondaires si besoin.
- Les **boutons sont rectangulaires**, avec des arrondis mesurés.
- Les **photos du client** sont les seules : clés `c_…`, avec la planche-contact `sources/photos-client-planche.jpg`.
- La **Loi Evin** : pas de toast ni de verre levé.

## Les cinq DA

### DA 41 · Fusion 34 × 35 (demande N° 004 d'Annabelle)
« Tester en prenant les paramètres des typographies (graisse et taille) de la DA 34, mais les surlignages bien propres de la DA 35. »
- **Base** : la **35 Le Journal**, qu'Annabelle aime dans son ensemble : la carte des domaines, le menu « Vous êtes… » clair, les articles. Pars de `da35_src.html`.
- **Ce que la 34 apporte** : l'**échelle typographique**, à reprendre exactement (familles, graisses, tailles, interlignages et approches des titres, du texte et des chiffres). Lis-la dans `da34_src.html`.
- **Ce que la 35 garde** : son surlignage propre, avec **moins de rose** (plus transparent, ou jaune).
- **Les retours sur la 35 à intégrer** :
  - « Quatre portes, une adresse » n'est sans doute pas utile à ce niveau : remplace-le par une présentation claire des 4 activités, ou déplace-le ;
  - un bandeau horaires fin, en vert et rouge ;
  - le « Vous êtes » en bouton rouge vers une page dédiée, plutôt qu'un menu chargé ;
  - Cécile la trouvait « trop régulière, un peu sombre » : ajoute de la lumière et du rythme (photos arrondies décalées, une section en couleur), sans perdre ce qu'Annabelle aime.
- Applique aussi les règles communes ci-dessus (nom dans l'en-tête, menu sans devis ni espace adhérent, âge en vignette, « En pratique » clair).

### DA 42 · Fusion des 27, 29, 35, 39 et 40 (demande N° 003 de Cécile)
Sa liste est le cahier des charges exact de cette piste, et chaque point doit s'y retrouver visiblement.
- **À garder** :
  - le message réglementaire dans le style de la 39, en vignette comme la 29 ;
  - le bandeau fin avec les horaires en dynamique, comme la 29 ;
  - les photos aux angles arrondis, décalées, de tailles différentes, plus ou moins glissantes de droite à gauche (29, 27, 35) ;
  - les bouteilles graphiques par-ci par-là, inclinées (39) ;
  - quelques mots en EDO (39) ;
  - une partie qui détaille les AOP par couleur (40, 39).
- **À ajouter** :
  - l'identité « Planète Bordeaux » dans le menu ;
  - une page d'accueil claire sur « **1 lieu, 4 activités** », qui présente les 4 activités et permet d'y aller ;
  - un **bouton rouge « Vous êtes… »** vers une page particuliers, professionnels, producteurs.
- **À supprimer** : « Demander un devis » et « Espace adhérent » dans le menu.
- **Ses autres notes** :
  - du peps, pas de pastel ;
  - les petites annotations manuscrites avec flèches de la 29, qu'elle aime ;
  - le bandeau de pied de page beige de la 39 ;
  - une carte pour nous trouver ;
  - l'agenda façon 07.
- Le gabarit `#salles` suit les règles communes. Le gabarit `#article` reprend celui de la 39 corrigé : pas de noir, pas de bouteille sur la bannière, surlignage jaune.

### DA 43, 44 et 45 · Trois nouvelles pistes
Les trois appliquent **toutes** les règles communes. Elles doivent être **nettement différentes entre elles et des 41 et 42**, par la composition de l'accueil et l'écriture visuelle, **sans paradigme de navigation radical** : les pistes 36 à 38 (barre latérale, grille d'app, recherche d'abord) ont été rejetées. On reste sur des sites clairs, avec en-tête et sections, qui respirent la charte.
- **43 · « Un lieu, quatre portes »** : l'accueil **est** « 1 lieu, 4 activités ».
  - **Hero** : un grand visuel du bâtiment avec sa voile (`c_salle_01_voile`, `c_inst_planete_bordeaux`), puis immédiatement 4 grands blocs, une **couleur de la charte par activité**, en aplats francs : Cave en rouge, salles en rosé, Syndicat en crémant, capsules en jaune.
  - Chaque bloc donne le statut en direct, une phrase et une photo, et mène à l'activité.
  - **Le reste de l'accueil** est court : les couleurs de vin avec les AOP, « Ceux qui font nos vins », l'agenda, nous trouver.
  - **Style** : sections de couleur alternées avec le blanc (comme la 32, en mieux), bouteilles inclinées, mots en EDO.
- **44 · « Ceux qui font Bordeaux »** : la piste la plus **photographique et chaleureuse**.
  - **Hero** : une bande de photos qui glisse, arrondies, décalées, de tailles variées, avec légendes en étiquette, et la promesse « 1 lieu, 4 activités » posée dessus en titre Syne.
  - **Puis** : une grille bento des 4 activités, « Ceux qui font nos vins » en grand (vignerons, président avec citation, Confrérie), et l'agenda façon 07 qui donne envie.
  - **La Cave** en aplat rouge, et le pied de page beige.
  - **Rythme** : plus magazine, mais clair et lumineux, jamais sombre.
- **45 · « La maison des Bordeaux »** : la piste **lieu et carte**.
  - **L'accueil** présente le site physique : un **plan illustré de Planète Bordeaux**, en SVG simple aux couleurs de la charte. Il montre où sont la Cave, les salles, le Syndicat et les capsules, avec l'accès par la RN 89, sortie 5.
  - Chaque zone du plan est cliquable et ouvre l'activité. Le plan sert aussi de « nous trouver ».
  - **Ensuite** : les AOP par couleur sur une carte simplifiée de la Gironde (`{{GIRONDE_PATHS}}` / `{{GIRONDE_VB}}`), les domaines (idée de la carte de la 35), l'agenda et les salles.
  - **Ce n'est pas une piste-concept** : c'est un site clair où la carte remplace le long discours. La typographie et les couleurs suivent les règles communes.

## Technique
- **Source et build** : la source va dans `sources/daNN_src.html`, construite depuis `sources/` avec `python3 build.py daNN_src.html ../maquettes/NN-slug.html`.
  - **Les slugs** : `41-journal-fusion`, `42-un-lieu-quatre-activites`, `43-un-lieu-quatre-portes`, `44-ceux-qui-font-bordeaux`, `45-la-maison-des-bordeaux`. Pour la 41 et la 42, tu peux proposer un nom plus évocateur dans le rapport, mais garde le fichier à ce nom.
- **Placeholders** :
  - `{{IMG:clé}}`, avec les photos client `c_…` de `sources/images_client.json` ;
  - `{{LOGO_SVG}}` : le logo vectoriel n'a pas la ligne « BORDEAUX SUPÉRIEUR », donc préfère `{{IMG:c_logo_bbs}}`, ou `c_logo_bbs_h` en horizontal ;
  - `{{SHARED_JS}}` (`window.PB`), `{{EDO_FONT_FACE}}`, `{{BRUSH:…}}`, `{{GIRONDE_PATHS}}` et `{{GIRONDE_VB}}` ;
  - **une clé image ne doit apparaître qu'une fois** dans la source : pour réutiliser une image, passe par une classe CSS.
- **Trois gabarits** : `#accueil`, `#salles`, `#article`, avec le sélecteur de gabarits en bas à droite comme dans les autres pistes.
  - Pour la **vérification d'âge**, une **vignette** : sessionStorage `pbNN-age` = `ok`, dans un try/catch, plus un lien « Revoir la vérification d'âge » dans le sélecteur.
  - Le **badge « DA NN · Nom »** en bas à gauche ouvre la fiche (`#fiche`, `#ficheBtn`, `#ficheX`, branchés par `PB.fiche()`). La fiche contient le concept, la palette, les typos, le mouvement et surtout **la liste des retours client pris en compte**, piste par piste.
- **Ressources externes** : polices Google Fonts seulement ; scripts externes en version exacte, depuis cdnjs, jsdelivr ou unpkg ; aucune image distante.
- **Contenus fictifs** (dates d'agenda, citations, configurations) : marque-les d'un astérisque `*`.
- **Fichiers** : n'écris que ta source et ta maquette. Ne touche à aucun autre fichier du projet (hub, autres sources, `build.py`, JSON).

## Vérification attendue
- Le serveur local tourne sur http://127.0.0.1:8790, à la racine du projet.
- Lance `node /private/tmp/claude-501/-Users-l-l-Desktop-Triaina-Site-Web--Planete-Bordeaux/944a7cdd-7f8a-42ad-9488-bc092e26c193/scratchpad/check.mjs http://127.0.0.1:8790/maquettes/ <dossier-sortie-dans-le-scratchpad> NN-slug.html`. Crée le dossier de sortie avant.
  - Il ne doit sortir aucune ligne EXC ou ERROR, et `sw` doit être égal à `cw` en desktop comme en mobile.
  - Si l'écran d'âge bloque les captures, ajoute ta clé `pbNN-age` dans le check (déjà fait pour pb41 à pb45 : utilise exactement `sessionStorage.setItem('pbNN-age','ok')`).
- Regarde réellement au moins une capture desktop (1440) et une mobile (390) de chaque gabarit avec `presentation/outils/cap.mjs` (voir son en-tête), et corrige ce qui ne va pas.
- **Le rapport final**, en français, contient :
  - le fichier final et sa taille ;
  - le résultat du check ;
  - pour chaque retour client, comment il a été traité ;
  - la fiche pour le hub : `name`, `sub`, `one`, `desc` (2 phrases, en vouvoyant le client), `palette` (5 hex), `typo`, `motion`, `register` (« Clair »), `motionLevel` (1 à 3) ;
  - les points à valider.
