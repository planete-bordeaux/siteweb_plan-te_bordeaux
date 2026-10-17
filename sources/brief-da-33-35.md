# Brief — DA 33 à 35 (après les retours d'Annabelle du 16 octobre)

À lire avec `kickoff/retours-annabelle-2026-10-16.md` (ses retours) et `sources/brief-nouvelles-da.md` (cahier des charges technique commun : gabarits `#accueil` / `#salles` / `#article`, pop-up d'âge, message sanitaire, fiche DA, build, photos autorisées, vérification).

Ces trois DA ne sont pas des concepts nouveaux : elles **assemblent ce que la cliente a aimé dans les pistes précédentes**, dans la charte. On doit reconnaître ses retours à chaque écran. Le code des pistes précédentes est réutilisable (sources dans `sources/daNN_src.html`, maquettes dans `maquettes/`).

## Socle commun aux trois DA (obligatoire)

**Charte et identité**
- Rester dans la charte : rouge `#E50041`, les 4 couleurs d'activité (beige Syndicat `#E0C18C`, rouge Cave `#C2382B`, rose Salles `#F2A2A8`, jaune Capsules `#F6D50D`), logo Bordeaux, **Syne** pour les titres (la police du CIVB et de bordeaux.com).
- Fond blanc, photos lumineuses. Pas de bleu marine, pas de police hors charte pour les titres.

**Formes**
- Arrondis **mesurés** : 8 à 12 px pour les photos et les cartes, 4 à 6 px pour les boutons.
- **Boutons rectangulaires**, comme sur la 15.
- Ni pilules partout, ni cercles décoratifs, ni arches, ni menu flottant arrondi. Rien d'enfantin.

**Horaires**
- **Bandeau des horaires des 4 pôles dès l'arrivée**, sous l'en-tête (repris de la 15 et de la 16), avec des **étiquettes rectangulaires « Ouvert · ferme à 18 h 30 » en direct** (`PB.status`, repris de la 27).
- Jamais de badges ronds d'horaires. Pas de vue semaine façon agenda Outlook.

**Navigation**
- En-tête fixe et sobre : les 4 activités, Agenda et actualités, recherche, Espace adhérent.
- Une entrée **« Vous êtes… »** dans le menu principal, avec un **sous-menu** : Particulier, Producteur adhérent, Professionnel de la filière, chacun avec ses 3 ou 4 liens utiles. C'est la demande d'Annabelle à propos du bloc de la 29.

**Accueil**
- **Hero léger**, sans surcharge d'informations (le hero de la 16 était jugé trop lourd).
- Puis un bloc **« À la une » + agenda + actualités** réunis, repris de la 29.
- La **Cave en color block** rouge Cave, repris de la 20.
- Des **grilles photo bento**, reprises de la 31.
- Un **carrousel de photos aux bords arrondis**, repris de la 20.
- Les blocs **Sortie 5 (venir à Beychac)** et **newsletter**, aussi clairs que ceux de la 29.
- Un **footer bien hiérarchisé** avec le **bandeau sanitaire** de la 28.

**Étiquettes de catégorie** façon CIVB / bordeaux.com (petits rectangles colorés) pour l'agenda et les actualités, reprises de la 20.

**Page Location de salles**
- **Le détail des espaces de la 30** : pour chaque salle (Merlot 100 places / 217 m², Sauvignon 80 / 92 m², Cabernet 60 / 76 m², Marinier 60 / 76 m², salle de dégustation 40 / 120 m²), les capacités selon la configuration (théâtre ou assis, classe, banquet, cocktail ; valeurs marquées d'un astérisque) et des **blocs de matériel disponible**.
- **« Vous serez combien ? » avec un curseur**, repris de la 28, qui met en avant les salles adaptées.
- Un **devis sans engagement** en étapes, fluide.

**Page Article**
- **Éditoriale et claire**, comme la 31 : grande lisibilité et **effet surlignage aux couleurs de la charte** (rose Salles ou rouge clair) sur les mots clés au défilement.
- Un **bloc « En pratique »** avec les infos clés (date, heures, lieu, prix, accès), repris de la 28.
- Des **renvois vers d'autres contenus** (« À lire aussi », liens dans le texte), repris de la 29.
- Les étiquettes de catégorie.

**Pages obligatoires**
- **Page +18 à l'arrivée** dans l'esprit de la 28 : belle échelle typographique, quelques petites pastilles de couleur discrètes (pas de grands ronds), message sanitaire dans la fenêtre.

## Ce qui distingue les trois DA

### DA 33 · « Assemblage clair »
La structure de la **15 Assemblage**, celle de l'accueil, des boutons rectangulaires et du bandeau horaires, passée **en clair** : fond blanc, photos lumineuses plein cadre en bento, alternance de sections blanches et de sections aux couleurs d'activité très claires.
- C'est la piste la plus sobre et la plus institutionnelle.
- Titres en Syne 800, texte en Archivo.
- À regarder : `maquettes/15-assemblage.html`.

### DA 34 · « Pinceau 2 »
La **20 Pinceau**, de la famille bordeaux.com, épurée selon les retours.
- Le coup de pinceau ne souligne plus que le titre principal et un mot par section.
- On garde le carrousel de photos arrondies, le color block Cave, les étiquettes de catégorie CIVB et le footer.
- Les autocollants ronds d'horaires sont **supprimés**, remplacés par le bandeau et les étiquettes rectangulaires.
- Titres en Syne 700, texte en Schibsted Grotesk.
- À regarder : `maquettes/20-pinceau.html` et `sources/da20_*.html`.

### DA 35 · « Le Journal »
La plus **éditoriale**, à partir de ce qu'Annabelle a préféré dans la 31, mais **sans aucune arche**.
- L'accueil met en avant « À la une », l'agenda et les actualités en grand.
- On y trouve l'effet surlignage, les grilles bento, et la **carte des producteurs « Qui a fait ce vin ? »** de la 31 (`{{GIRONDE_PATHS}}`, photos rectangulaires arrondies à 10 px, producteurs fictifs marqués *).
- Titres en Syne. Le texte est dans une sans-serif sobre (Public Sans ou Instrument Sans), avec éventuellement un serif de lecture pour le seul corps des articles (Newsreader).
- À regarder : `maquettes/31-de-la-vigne-au-verre.html` et `sources/da31_src.html`.

## Où récupérer les morceaux déjà faits
- Détail des espaces, configurations et matériel : `sources/da30_src.html`.
- Curseur « Vous serez combien ? », bloc « En pratique », page +18 et bandeau sanitaire : `sources/da28_src.html`.
- « À la une » + agenda + actus, Sortie 5, newsletter, renvois d'articles : `sources/da29_src.html`.
- Carte des producteurs, surlignage, grilles bento : `sources/da31_src.html`.
- Étiquettes ouvert / fermé, articles et agenda : `sources/da27_src.html`.
Reprendre les mécanismes et les contenus, mais **les redessiner dans le style de la DA** : pas de copier-coller visuel.
