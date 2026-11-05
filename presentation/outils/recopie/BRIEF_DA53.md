# DA 53 « selon les remarques d’Annabelle » — brief commun

## Contexte
Triaina refait le site de Planète Bordeaux (Syndicat des Bordeaux et Bordeaux Supérieur). Deux directions artistiques complètes existent déjà en recopie du site actuel : **DA 40** (`/da40/`) et **DA 46** (`/da46/`), toutes pages, FR + EN, espace adhérent (`/pro/…`). Annabelle (cliente) a comparé les deux et a fait des remarques. On ajoute une **troisième DA, la DA 53**, qui applique ses remarques. **On ne touche ni à la DA 40 ni à la DA 46.**

La DA 53 est construite avec le **code de la DA 40** (`build_da40.py`, `chrome_da40.py`, `style_da40.css`) lancé par `build_da53.py` (variable `PB_DA=da53`, `chrome_da40.FUSION == True`). Elle reprend donc la DA 40 par défaut, et on y apporte :
- des styles en plus : `style_da53.css` (règles générales, tenu par le coordinateur) et `css53/<partie>.css` (un fichier par partie) ;
- des retouches de HTML : `fusion53_<partie>.py` avec deux fonctions facultatives, appelées après le gabarit DA 40 :
  - `apres_page(p, cls, main, lang) -> (cls, main)` pour chaque page de la recopie (`p` = la page : `p['path']`, `p['tpl']`, `p['site']`…, `main` = le HTML du `<main>` produit par la DA 40, `cls` = classes du `<body>`) ;
  - `apres_da(path, main, lang) -> main` pour les pages propres à la DA : `/la-cave-des-bordeaux`, `/location-de-salles`, `/vous-etes`, `/le-syndicat`.
  Tu peux transformer `main` (BeautifulSoup, regex) ou le remplacer entièrement pour les pages propres à la DA.

Références à regarder (serveur local déjà lancé) :
- DA 40 : http://localhost:3151/da40/… — DA 46 : http://localhost:3151/da46/… — DA 53 : http://localhost:3151/da53/…
- Code des gabarits : `build_da46.py` (DA 46) et `build_da40.py` / `chrome_da40.py` (DA 40) ; maquettes source : `sources/da40_src.html`, `maquettes/46-le-journal-plus-leger.html`, archives `maquettes/35-le-journal.html`, `48-epure.html`, `49-magazine.html`.
- Les variables de couleur de la DA 40 : `--rouge #BF1818`, `--rose #EF8B94`, `--jaune #F6D522`, `--sup #6D1924`, `--claret`, `--clairet`, `--ink #020203`, polices `var(--sy)` (Syne) et `"EDO SZ"` (pinceau, classe `.edo`).
- Images de la DA : `import chrome_da40 as K` puis `K.img_url('cle')` (clés dans `sources/images_client.json` / `images.json` ; photos clientes conformes Loi Evin — jamais `c_vigneron_tournier26_02`, `c_vigneron_tournier26_29`, `c_vin_01_cremant`). `K.B` vaut `/da53`.

## Règles générales d’Annabelle (s’appliquent partout ; le coordinateur les met dans style_da53.css, respecte-les aussi)
- **Pas de beige** (#E0BF8A, ni fonds crème #FBF5EC). Le beige est remplacé par le bordeaux `--sup` comme couleur du Syndicat ; les fonds clairs sont blancs ou gris très clair (#F5F5F4).
- **Pas de flèche rouge façon écriture à la main**, pas de **pastille ronde « B » avec slogan** (tampon), pas de **bouteilles en autocollant**.
- **La couleur en accent, pas en aplat** (pas de grands blocs remplis de jaune, rose, rouge, beige…). Les **teintes transparentes** sont admises (ex. `color-mix(in srgb, var(--c) 10%, #fff)`). Seule exception : le bandeau de la Cave sur l’accueil.
- **Mots en pinceau rouge ponctuels**, harmonisés avec la Syne (au plus un par page, dans le grand titre).
- Pied de page DA 46 (blanc, simple), pop-up +18 petite et centrée, bandeau horaires sous l’en-tête : faits par le coordinateur.

## Contraintes
- **Contenu** : sur les pages de la recopie (tout sauf les 4 pages propres à la DA et l’accueil), le texte, les titres, les liens et les images restent ceux du site actuel : tu changes la mise en page (ordre visuel, grilles, classes, styles), tu peux **masquer** un élément (ex. un formulaire) en CSS, mais tu ne réécris ni n’inventes de texte. Sur les pages propres à la DA, uniquement des contenus réels (déjà présents sur le site ou dans la DA 40 / DA 46) : aucun chiffre, prix, nom ou citation inventé.
- Accessibilité et responsive : vérifie à 1440 et 390 px, pas de débordement horizontal.
- Ne modifie **que tes fichiers** (`fusion53_<partie>.py`, `css53/<partie>.css`). Si tu as besoin d’un autre branchement, dis-le dans ta réponse finale plutôt que de toucher aux fichiers partagés.

## Construire et vérifier
- Construction partielle (rapide) : `python3 build_da53.py /chemin/a /chemin/b` ou par gabarit `python3 build_da53.py liste`. Les 4 pages propres à la DA sont reconstruites à chaque fois. Construction complète : `python3 build_da53.py` (≈ 3 min). Plusieurs agents construisent en parallèle : c’est normal.
- Contrôle visuel : `node lint_visuel.mjs http://localhost:3151/da53 fichier_de_chemins.txt --w 1440,390 --shots <dossier>` (règles AGRANDIE, RECADREE, ETROITE, COLONNE, TITRE, DEBORDE, VIDE…). Pour une capture pleine page même sans défaut : `TOUTES=1 node lint_visuel.mjs …`. Regarde les captures (Read sur les .jpg) et compare avec la DA 40 et la DA 46.
- Le cache du navigateur n’a pas d’importance (pages servies sans cache).
