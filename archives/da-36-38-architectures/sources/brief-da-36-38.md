# Brief — DA 36 à 38 : trois architectures différentes

## Pourquoi ce brief
Les DA 33, 34 et 35 respectaient bien les retours, mais elles avaient **la même architecture** : en-tête, bandeau horaires dessous, hero, « À la une », Cave, bento, Sortie 5, newsletter, footer. On voyait trois habillages d'une même page.

Les DA 36, 37 et 38 doivent chacune proposer **une autre façon d'organiser le site** :
- une autre navigation ;
- un autre accueil ;
- une autre page Location de salles ;
- un autre article.

On garde les retours de la cliente comme **qualités à atteindre**, pas comme un ordre de blocs à recopier. **Le droit d'innover est explicite**, à une condition : innover dans l'organisation et l'usage, utile au visiteur. Pas de métaphore décorative : les DA concept 21 à 26 ont été rejetées pour ça.

À lire aussi :
- `kickoff/retours-cliente-2026-10-15.md` (Cécile) et ses visuels dans `kickoff/references-cliente/` ;
- `kickoff/retours-annabelle-2026-10-16.md` (Annabelle) ;
- `sources/brief-nouvelles-da.md` (cahier des charges technique commun : gabarits `#accueil`, `#salles` et `#article`, pop-up d'âge, message sanitaire, fiche DA, build, photos autorisées, vérification).

## Qualités communes (ce que les clientes ont demandé, à traduire librement)

**Cécile**
- Un site esthétique, qui donne envie et transpire la joie et le plaisir, **sans excès**.
- Fond blanc ou clair, photos lumineuses, formes arrondies mais mesurées, de la couleur.
- Navigation **toujours accessible** (fixe).
- Ses mots clés : vin, plaisir, partage, convivialité, couleur, gourmandise, accessible, qualité-prix, dynamisme, producteur, transmission, famille, amour du métier, nature.
- Elle aime beaujolais.com et bordeaux.com, ainsi que coclico.fr sans ses effets de souris. Elle n'aime ni tariquet.com (trop strict) ni Michel et Augustin (trop excessif).

**Annabelle**
- Rester **dans la charte** : Syne pour les titres, rouge `#E50041`, couleurs d'activité (Syndicat `#E0C18C`, Cave `#C2382B`, Salles `#F2A2A8`, Capsules `#F6D50D`). Pas de bleu ni de police de titre hors charte.
- Arrondis mesurés, **boutons rectangulaires**. Rien d'enfantin : ni grands ronds, ni pilules partout, ni arches.
- **Horaires des 4 pôles visibles tout de suite, avec étiquettes ouvert / fermé en direct** (`PB.status`). La forme est libre, mais ni badges ronds ni vue semaine façon Outlook.
- « Vous êtes particulier / producteur / professionnel » accessible **depuis la navigation**.
- Elle aime :
  - la Cave mise en avant en aplat de couleur ;
  - les grilles photo bento et les photos arrondies ;
  - les étiquettes de catégorie façon CIVB ;
  - un footer bien hiérarchisé ;
  - la page +18 et le bandeau sanitaire de la 28.
- **Salles** : le détail des espaces de la 30 (places selon la configuration, matériel disponible), le « Vous serez combien ? » à curseur et le devis sans engagement de la 28.
- **Articles** : éditoriaux et lisibles, avec le surlignage aux couleurs de la charte, le bloc « En pratique » et des renvois vers d'autres contenus.

**Loi Evin** : pas de verres levés en toast, pas de vin associé à la fête, à la réussite ou à la séduction. Le message sanitaire est visible et la vérification d'âge se fait à l'entrée.

## Les trois architectures

### DA 36 · « Aujourd'hui à Beychac » (barre latérale et fil du jour)
**Navigation** : sur ordinateur, une **colonne latérale fixe à gauche**, pas d'en-tête horizontal. Elle contient :
- le logo ;
- les 4 pôles, chacun avec son statut en direct ;
- « Vous êtes… » ;
- la recherche et l'accès.

Sur mobile, cette colonne devient une barre basse et un tiroir.

**Accueil** : un **fil chronologique**. En tête, « Aujourd'hui, samedi 17 octobre », ce qui est ouvert maintenant. Puis le fil : cette semaine, les prochains rendez-vous, les nouveautés de la Cave, les actualités du Syndicat, les créneaux de salles. Chaque élément est une carte datée, qui s'insère dans une ligne de temps.
- C'est un site qui vit au jour le jour : la qualité « dynamisme » de Cécile.
- La Cave apparaît dans le fil en grand aplat de couleur.

**Salles** : présentées comme une **disponibilité**. On choisit une date et un nombre de personnes, la page montre les salles possibles avec leur détail (configurations, matériel), puis le devis.

**Article** : lecture en colonne, avec la barre latérale qui devient un **sommaire et un bloc « En pratique » collants**.

**Typo** : Syne pour les titres et les dates, Inter Tight ou Figtree pour le texte.

### DA 37 · « La Mosaïque » (un accueil qui fonctionne comme une application)
**Accueil** : l'écran d'accueil est **une seule grande grille bento interactive**, pas une suite de sections empilées. Les tuiles ont des tailles variées :
- le hero ;
- les horaires en direct des 4 pôles ;
- la Cave en aplat rouge ;
- l'agenda ;
- la dernière actualité ;
- les salles avec un mini-curseur « Combien ? » ;
- la carte d'accès Sortie 5 ;
- la newsletter ;
- les capsules ;
- « Vous êtes… ».

Chaque tuile **s'ouvre en panneau** (tiroir latéral ou feuille sur mobile), sans changer de page.
- Sur ordinateur, tout l'essentiel tient dans le premier écran.
- La grille garde de l'air et des arrondis mesurés (10 px), sans effet de souris excessif.

**Navigation** : un en-tête compact fixe et une **barre de filtres** par public (Tout, Particulier, Producteur, Professionnel), qui réorganise et met en avant les tuiles utiles. « Vous êtes… » devient donc un filtre.

**Salles** : une **grille comparative** des 5 salles. Le curseur et le choix de configuration grisent les salles trop petites. La fiche détaillée de chaque salle s'ouvre en panneau, et le devis se fait dans un panneau en étapes.

**Article** : en **blocs modulaires**, avec chapô, photos en bento, encadré « En pratique » en tuile, citation en tuile colorée et articles liés en tuiles.

**Typo** : Syne pour les titres, Schibsted Grotesk ou Hanken Grotesk pour le texte.

### DA 38 · « Une question ? » (accueil par la recherche, pensé pour Google et les IA)
**Accueil** : il s'ouvre sur **une grande question** : « Que cherchez-vous à Planète Bordeaux ? ». Sous le champ de recherche, des **questions fréquentes cliquables** :
- « La Cave est-elle ouverte ? »
- « Combien de personnes dans la salle Merlot ? »
- « Où acheter des capsules CRD ? »
- « Comment devenir adhérent ? »

Une question cliquée ou tapée affiche **une carte-réponse immédiate** : texte court, statut en direct, bouton d'action, liens. La réponse vient d'un index local d'une trentaine de questions et réponses : c'est une maquette, pas une IA.

Sous la recherche, des réponses rangées par pôle en accordéons, et des photos lumineuses.
- Le site devient utile et accessible tout de suite : c'est aussi la structure de contenus qui sert le référencement et les moteurs IA (format FAQ, données structurées `FAQPage` dans le code).

**Navigation** : en-tête fixe très simple. La recherche reste accessible partout avec ⌘K et un bouton.

**Salles** : un **configurateur guidé par questions**, une question à la fois :
1. « Quel événement ? »
2. « Combien ? »
3. « Quelle date ? »
4. « Besoin de matériel ? »

Il recommande une salle, avec son détail (configurations, matériel), puis ouvre le devis pré-rempli.

**Article** : structuré **en questions et réponses**, avec des intertitres qui sont des questions, un bloc « En pratique » et des « Questions liées » en renvois. Le surlignage reste aux couleurs de la charte.

**Typo** : Syne pour les titres, Instrument Sans ou Public Sans pour le texte.

## Règles de fabrication
- Chaque DA garde les 3 gabarits (`#accueil`, `#salles`, `#article`) et un sélecteur de gabarits discret, en bas à droite.
- Le badge DA en bas à gauche porte l'id `ficheBtn` : un bouton « Toutes les pistes » viendra se caler au-dessus. Il ouvre la fiche DA (`#fiche`, `#ficheBtn`, `#ficheX`, `PB.fiche()`).
- La fiche de la DA explique son architecture et dit comment chaque retour de Cécile et d'Annabelle est traité.
- Mobile d'abord, aucun débordement horizontal, `prefers-reduced-motion` respecté, aucune erreur console.
- Données inventées marquées d'un astérisque.
- On peut reprendre des mécanismes (code) des pistes précédentes, mais **pas leur mise en page**. Les sources sont dans `sources/daNN_src.html`.
