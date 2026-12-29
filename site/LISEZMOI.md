# Site modifiable dans le CMS Planète Bordeaux × Triaina

Le site de production (DA 54) devient modifiable par l'équipe de Planète Bordeaux dans le CMS
Planète Bordeaux × Triaina (dépôt `CMS Sur Mesure Planète Bordeaux`). Le principe est celui du CMS Triaina :

- les contenus vivent ici, dans Git (`site/contenu/**.json`) ;
- `triaina.config.yml` (racine du dépôt) décrit les écrans du CMS ;
- enregistrer dans le CMS = un commit au nom de la personne ; Railway reconstruit le site à chaque commit.

## Ce qui est modifiable (décision du 7 décembre 2026)

- **Tout le site** : le menu (ordinateur, mobile, colonnes du pied de page) et le pied de page
  (`site/contenu/commun/{fr,en}.json`).
- **Pages principales**, en français et en anglais : accueil, Le Syndicat, La Cave, location de salles,
  la Confrérie, Vous êtes, agenda, actualités, contact, proposer un événement, espace adhérent, pages du Syndicat
  (appellations, histoire, partenaires, rôles et missions, organigramme, chiffres clés, services, délégués
  cantonaux, mot du président), contact pro, news pro, mentions légales, confidentialité, cookies, page 404
  (`site/contenu/pages/{fr,en}/`).
- **Depuis 2025** : toutes les pages publiées depuis le 1er janvier 2025 (dates de l'ancien WordPress) :
  articles (on peut en créer), flashs, lettres pro, pages récentes (`site/contenu/<collection>/{fr,en}/`).

Les autres pages (archives d'avant 2025, environ 2 600) restent figées : elles sont servies telles que la
DA 54 les a produites, avec le menu et le pied de page à jour.

Dans l'aperçu du CMS : double-clic sur un texte pour l'écrire dans la page, photos remplaçables, listes
(tuiles, cartes, liens, blocs du corps d'un article) à dupliquer, déplacer ou supprimer, position libre
(vue ordinateur) et taille réglable de chaque élément de liste, fenêtre Claude.

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `site/construire.mjs` | Construit le site complet dans `site/sortie.nosync/` (Node 18+, sans dépendance, ~2 s). |
| `site/contenu/` | Les contenus modifiés par le CMS. **C'est la source de vérité.** |
| `site/gabarits/` | La page DA 54 de chaque contenu, avec ses repères (`⟦…⟧`, `data-triaina`). |
| `site/gabarits/_modeles.json` | Les modèles des éléments de liste (une tuile, une carte, un paragraphe…). |
| `site/gabarits/_communs.json` | Blocs identiques d'une page à l'autre (sprite d'icônes, en-tête, pied). |
| `site/medias/` | Photos et fichiers déposés depuis le CMS (servis en `/medias/…`). |
| `site/outils/extraire.py` | A produit contenus, gabarits et config depuis la DA 54 (une seule fois). |
| `site/outils/compilateur.py` | Transforme une page DA 54 en gabarit + contenu + schéma de champs. |
| `site/outils/controle_iso.py` | Compare le site construit à la DA 54 (DOM normalisé). |
| `site/donnees/` | Dates et typologies des pages (ancien WordPress), liste des pages modifiables. |

## Construire et vérifier

```bash
node site/construire.mjs                       # → site/sortie.nosync/
python3 site/outils/controle_iso.py            # → site/donnees/iso-rapport.json
PAGES_DIR=site/sortie.nosync SITE_DIR=production/site.nosync PORT=3161 node production/server.js
```

État au 7 décembre 2026 : 3 003 pages (372 depuis le CMS), 2 992 dans le sitemap. Contrôle d'iso :
2 631 pages figées et 366 pages du CMS identiques à la DA 54 ; les 6 autres sont des pages anglaises de
rubrique où le menu marque désormais la rubrique courante, comme en français (la DA 54 l'oubliait).

`site/outils/extraire.py` ne se relance plus une fois le CMS en service : il réécrirait `site/contenu`
depuis la DA 54 et effacerait les modifications de l'équipe (il exige `--ecraser`).

## Gabarits

Repères des gabarits, remplacés par `construire.mjs` :

- `⟦s:chemin⟧` texte, `⟦h:chemin⟧` texte riche (HTML nettoyé par le CMS), `⟦a:chemin⟧` attribut ;
- `⟦p:chemin⟧` chemin absolu du champ, pour les repères du CMS (`data-triaina`, `data-triaina-item`…) ;
- `⟦L:liste|modèle|séparateurs⟧` une liste : chaque élément est rendu avec son modèle (`modele` dans le
  contenu ; pour un élément ajouté sans modèle, celui de la liste qui couvre le mieux ses champs remplis) ;
- `⟦V:.⟧` (dans `style`) et `⟦W:.⟧` : position libre (`decalage` → `--triaina-x/-y`) et style réglable
  (`apparence.taille`, `.largeur`, `.hauteur` → `--triaina-<nom>` + `data-triaina-<nom>` : taille en %, largeur du bloc
  et hauteur minimale en px), voir la règle CSS ajoutée à `_da/da40.css` ;
- `⟦I:clé⟧` un bloc de `_communs.json`.

Une photo remplacée perd ses variantes `srcset` (elles décrivaient l'ancienne photo). Un élément dupliqué dans le
CMS garde son `modele` (champ caché). Un nouvel article
reprend le gabarit de l'article le plus récent (`site/gabarits/articles/<langue>/_modele.html`) ; son adresse
est le champ « Adresse » (sinon `/actualites/<nom du fichier>`), son titre d'onglet le « Titre » tant que le
titre SEO est vide, et son encadré latéral n'apparaît que s'il est rempli.

Bouton **« Mettre en avant »** d'un article (clé `promote` de `triaina.config.yml`, écrite par `extraire.py`) : il
ajoute la carte de l'article en tête de l'accueil (10 cartes au plus, la plus ancienne sort) ou de la liste des
actualités, ou l'en retire, en un commit. La carte reprend le titre, la première photo de l'article (sinon une
photo de la DA) et le début de son premier paragraphe ; elle reste modifiable ensuite sur la page de destination.

## Mise en ligne (Railway)

Le service du site garde `production/server.js`. Pour servir le site modifiable :

- **Build** : `node site/construire.mjs`
- **Start** : `node production/server.js`
- **Variables** : `PAGES_DIR=site/sortie.nosync` (pages construites) et `SITE_DIR=/data/site` (volume : médias
  de l'ancien site, 2,9 Go, à plat ou dans une recopie `www/` et `pro/`). Avec `PAGES_DIR`, `_hotes.json`
  est ignoré : un seul site, celui des pages construites, les médias absents étant cherchés sur le volume.

Sans `PAGES_DIR`, le serveur fonctionne exactement comme avant (recopie de l'ancien site ou DA 54 déposée).
Le CMS doit être relié au dépôt GitHub du site (GitHub App « Planète Bordeaux CMS ») ; l'aperçu du CMS lit
`site.preview_url` de `triaina.config.yml` (adresse Railway du site).

### Médias de l'ancien site et pages publiées après la recopie

- **Volume** : attacher un volume Railway au service (point de montage `/data`, 5 Go ou plus). Au démarrage, `server.js` y copie
  les fichiers de `production/medias.tsv` qui manquent, depuis l'ancien site. État : `/sante/medias` (`terminée` = plus aucun appel
  à l'ancien site). À finir **avant** la bascule DNS. Les envois de formulaires sont écrits sur ce même volume.
- **`python3 site/outils/reprendre.py`** : reprend les flashs et lettres pro parus sur l'ancien WordPress et absents d'ici
  (avec une adresse en paramètre : réécrit cette page). Utilisable jusqu'à la bascule seulement.
- `site/donnees/redirections.json` : redirections ajoutées ; `site/donnees/liens-remplaces.json` : liens de suivi remplacés.

## Position et taille des textes, images et boutons

Comme dans les autres sites du CMS Triaina (Beef Lodge, Loire Valley Lodges), chaque élément se place et se
redimensionne dans l'aperçu du CMS (ordinateur) : glisser pour le déplacer, poignées pour la taille et la largeur,
réglages « Style » de l'élément sélectionné (taille en %, largeur, hauteur minimale).

- Éléments de liste (tuiles, cartes, agenda…) : champs `decalage` et `apparence` de l'élément.
- Textes seuls (titres, paragraphes, citations), images et boutons : champs voisins `<champ>_decalage` et
  `<champ>_apparence`, masqués du formulaire. La règle est dans `site/boites.mjs` (repères posés par
  `construire.mjs`) ; `python3 site/outils/boites.py` ajoute les champs à `triaina.config.yml` (relançable).
- Menu et pied de page (contenu « Menu et pied de page », rendu par `chrome()` dans `construire.mjs`) : textes et liens
  repérés ; chaque rubrique du menu (ordinateur) est un élément de liste avec `decalage` / `apparence`, sa colonne du
  pied a `colonne_decalage` / `colonne_apparence` ; les blocs du pied (marque, adresse, téléphone, réseaux, mention,
  copyright, liens légaux, bouton) ont `<bloc>_decalage` / `<bloc>_apparence`. Ils se règlent depuis ce contenu.
- CSS commune dans `construire.mjs` (`--triaina-x/-y`, `zoom` pour la taille, `width` / `min-height`).

## Recherche de l'en-tête

L'index (`_da/index-fr.json`, `index-en.json`) est refait à chaque construction par `site/recherche.mjs` : les titres
des pages (index de la maquette + pages créées dans le CMS) et leurs **rubriques** — intertitres h2/h3, surtitres
(`kick53`, `kk54`…), cartes qui mènent à une section (`href="#…"`). Une rubrique ouvre sa page à l'endroit voulu :
`#id` de la rubrique ou de la section qu'elle titre, sinon fragment de texte `#:~:text=…` (aucun id ajouté : l'iso
compare les attributs). Sont écartés l'habillage (en-tête, menu, pied), les pages de liste (`/page/2`, auteurs…) et
les libellés présents sur plus de 25 pages. Classement (`render` de `_da/da40.js`, source
`presentation/outils/recopie/script_da40.js`) : libellé exact, puis titres de pages, puis rubriques.

## Limites connues

- Les listes dynamiques de la DA (actualités récentes de l'accueil, agenda) sont des listes modifiables à la main.
- Les flashs et lettres pro existants sont modifiables, pas créables (leur mise en page est propre à chaque envoi).
- La médiathèque du CMS ne montre que `site/medias/` : les photos de l'ancien site restent sur le volume (remplaçables
  par une photo déposée, pas choisies dans la médiathèque).
- Les éléments imbriqués très profondément (tableaux des lettres, au-delà de 8 niveaux) sont modifiables un
  par un, sans liste ; position et style ne sont proposés que jusqu'à 6 niveaux.
