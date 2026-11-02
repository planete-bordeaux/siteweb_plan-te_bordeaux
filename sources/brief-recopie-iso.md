# Recopie iso du site actuel dans les DA 46 et 40

Demande de Lucas (2 novembre 2026) : reprendre **tout** le site officiel www.planete-bordeaux.fr dans la DA 46 et dans la DA 40. Le but est d'être **iso SEO et iso GEO** : mêmes adresses, même `<head>`, mêmes textes, mêmes titres, mêmes liens, mêmes images. **On ne modifie pas le contenu. On garde la DA** (typographies, couleurs, composants, mise en page, comportement mobile). Quand un type de page n'existe pas dans la DA, on **crée le gabarit** dans l'esprit de la DA, et on le **signale** à Lucas.

## Ce qui est déjà prêt (ne pas modifier)

- `ressources-client/site-actuel/` (gitignoré) : le crawl complet.
  - `pages.json` : 1 073 adresses, dont 980 pages en ligne (200), 49 redirections et 44 erreurs 404.
  - `chrome.json` : le menu principal, l'en-tête et le pied de page actuels, en FR et en EN.
  - `html/` : le HTML brut, si besoin.
  - `index.json` : la table « adresse → fichier ».
- `presentation/outils/recopie/extract.py` : l'extraction du crawl vers `pages.json`.
- `presentation/outils/recopie/iso_core.py` : le noyau commun.
  - `load()`, `head_iso(page, site)`, `html_lang(page)`, `rewrite(html, site)` (`{{B}}` devient `/da46`).
  - `out_file` / `write(site, path, html)` : l'emplacement des fichiers.
  - `write_redirects(site, pages)` et `clean_site(site)`.
- `presentation/outils/recopie/check_iso.py` : **le juge**. `python3 presentation/outils/recopie/check_iso.py da46 [--verbose] [--tpl recette] [--path /contact]`. Objectif : **980/980** et 0 redirection manquante. S'il te semble y avoir un bug dans le juge, signale-le, ne l'assouplis pas.
- `server.js` : le serveur sert `/da46/...` et `/da40/...` avec les mêmes chemins que le site actuel.
  - Les adresses sont sans barre finale ; celles qui en ont une renvoient en 301 vers l'adresse sans barre.
  - Les fichiers sont dans `maquettes/da46/<chemin>/index.html`.
  - Les adresses à paramètres vont dans `index--<paramètres>.html`.
  - Les redirections sont lues dans `_redirects.json` ; une page 404 est servie depuis `404/index.html`.
  - `/da46/wp-content/...` renvoie vers le fichier du site actuel : les médias pèsent 1 Go, on ne les copie pas.
  - Pour tester en local : `PORT=<port libre> DATA_DIR=<dossier du scratchpad> node server.js`, puis ouvrir `http://127.0.0.1:<port>/da46/`.

## Structure d'une page dans `pages.json`

- `url`, `path` (avec `?paramètres`), `status`, `lang` (fr/en), `tpl` (gabarit du site actuel), `head`.
- `crumb` : le fil d'Ariane, liste de `{label, href}`, plus `crumb_text`.
- `blocks` : une liste de `{id, cls, html}`. Ce sont les blocs de contenu du `<body>` actuel, hors en-tête, menu, fil d'Ariane et pied de page. Le HTML est nettoyé :
  - pas de scripts ni de styles inline ;
  - une image de fond devient `data-bg` ;
  - un lien interne devient `{{B}}/chemin` ;
  - les doublons « mobile » sont déjà retirés.
- `body_html` : uniquement pour les 301 newsletters e-mail (`tpl: email`). C'est le corps complet de l'e-mail.

Les gabarits du site actuel (`tpl`), avec le nombre de pages :

| tpl | pages | exemple |
|---|---|---|
| email | 301 | /transactions-du-9-au-13-septembre-2019 (newsletters publiées telles quelles, sans en-tête ni pied du site) |
| actualite | 242 | /actualites/bordeaux-sups-got-talents (inclut la revue de presse /non-classe/…) |
| recette | 176 | /accords-mets-vins/acras-bordelais-et-bordeaux-blanc (carrousel photos, personnes, ingrédients, préparation, « Quel vin choisir ? ») |
| page | 94 | pages simples, souvent avec menu de gauche (#left-nav) |
| page-titre | 60 | page avec bandeau titre (#main-image), ex. /syndicat/histoire (frise), /syndicat/partenaires |
| vigneron | 44 | /vies-vignerons/... (vidéo YouTube intégrée) |
| cepage | 24 | /cepages/cabernet-franc (« Le saviez-vous ? », autres cépages) |
| liste | 20 | /actualites, /accords-mets-vins, /vies-vignerons, /cepages, pagination /page/2, filtres ?ft= |
| concours | 8 | pages de concours avec formulaire de vote |
| accueil | 2 | / et /en |
| contact | 2 | /contact, /en/contact (texte + formulaire) |
| millesimes | 2 | /millesimes (frise des années) |
| page-art | 2 | /syndicat/nos-appellations |
| auteur, evenement, lexique | 1 chacun | /author/wpdev, /lexique-mots-vin (glossaire A-Z) |

## Règles iso (vérifiées par le juge)

1. **Head.** Il vient de `C.head_iso(page, site)`, sans y toucher, avec `<html lang="{C.html_lang(page)}">`.
   - Tu peux ajouter : `charset`, `viewport`, `theme-color`, la feuille de style et les polices de la DA, le favicon et tes scripts.
   - Tu ne dois **pas** ajouter d'autre `<meta name/property>`, de canonical, de hreflang ni de JSON-LD.
   - Le `<title>` reste celui du site actuel, même vide (l'accueil a un `<title>` vide aujourd'hui : on le reproduit, Lucas en sera informé).
2. **Contenu.** Tout le contenu des `blocks` (ou de `body_html`) doit se retrouver dans des éléments marqués `data-iso`.
   - Ce qui doit être identique :
     - les mêmes mots, autant de fois ;
     - les mêmes titres h1 à h6, dans le même ordre et aux mêmes niveaux ;
     - les mêmes liens `<a href>`, autant de fois ;
     - les mêmes images, avec le même `src` (`/da46/wp-content/uploads/…`) et le même `alt` ;
     - les mêmes `data-bg`, gardés sur un élément ; tu les affiches en CSS ou en JS ;
     - les mêmes iframes.
   - Ce que tu peux faire : réorganiser, déplacer, envelopper, changer les balises qui ne sont pas des titres, enlever les classes Bootstrap, ajouter `loading="lazy"`, des classes ou des attributs ARIA.
   - Ce que tu ne dois pas faire : supprimer, réécrire ou ajouter du texte, des titres ou des liens à l'intérieur de `data-iso`.
   - Les libellés propres à la DA vont **hors** de `data-iso`, ou dans un élément `data-iso-skip` (par exemple « Lire plus » en doublon, ou les boutons de carrousel).
3. **Hors contenu : seulement l'habillage de la DA**, avec le contenu de l'habillage actuel.
   - **En-tête.** Le menu actuel de la langue de la page (`chrome[lang].menu`, libellés et liens exacts, sous-menus compris), plus les outils actuels :
     - « Cave des 1001 Châteaux » (lien `//boutique`) ;
     - FR / EN, qui pointent vers les hreflang de la page ;
     - « Visiter le site pro » vers https://pro.planete-bordeaux.fr/ ;
     - la recherche.
   - **Pied de page.** Le contenu du pied actuel (`chrome[lang].footer_html`), mis en forme DA :
     - le texte de présentation ;
     - les rubriques h4 « à propos », « suivez-nous », « newsletter » et « Les mots du vin » ;
     - les liens légaux, les réseaux sociaux et le formulaire newsletter ;
     - la mention Loi Evin.
   - Le juge vérifie que chaque lien du menu et du pied est présent sur chaque page.
   - **N'invente aucun contenu** : pas d'horaires, de location de salles, de capsules, de bandeau « vous êtes », d'agenda ni de chiffres de la DA, puisque rien de tout ça n'existe sur le site actuel.
   - Pas de titres h1 à h6 hors `data-iso`, sauf les h4 du pied actuel.
   - On garde la **porte d'âge** de la DA : c'est de l'interface, pas du contenu.
   - On retire les outils de maquette : sélecteur de gabarits, fiche « DA » et bouton de la fiche.
4. **Newsletters e-mail (301 pages).** Aujourd'hui elles s'affichent sans menu ni pied de site. Garde le HTML de l'e-mail intact dans `data-iso`, sur un fond et un cadre DA très légers, sans menu ajouté. Le juge ne vérifie pas la navigation sur ces pages.
5. **Formulaires** (contact, newsletter, vote, filtres) : mêmes champs et mêmes libellés.
   - Ils ne doivent rien envoyer au site actuel : à l'envoi, affiche un message « maquette ».
   - Les filtres des listes (`#filter`) doivent filtrer en JavaScript quand c'est possible.
6. **Performance.** Une feuille de style et un script partagés dans `maquettes/<site>/_da/`.
   - Les images propres à la DA (logo, textures…) sont exportées en fichiers dans `_da/img/` : les sources utilisent des `{{IMG:clé}}` en data URI (`sources/images.json`, `images_client.json`, `brush.json`).
   - La police EDO SZ (`sources/edo_font_face.css`) devient un fichier `.woff2` dans `_da/`.
   - Pas de data URI lourde dans les 980 pages.
7. **Responsive** desktop 1440 et mobile 390, sans débordement horizontal.
   - Outils : `presentation/outils/cdp/cdp.mjs` (Chrome headless, `launch()`). Inspire-toi de `check.mjs` pour écrire ton propre script de captures.
   - Tes scripts et captures vont dans ton dossier de travail ou dans le scratchpad.
8. **404.** Crée `maquettes/<site>/404/index.html` dans la DA, avec le texte de la page 404 actuelle (récupère-le avec `curl https://www.planete-bordeaux.fr/nimporte-quoi`).

## Livrables par DA

- `presentation/outils/recopie/build_da46.py` (ou `build_da40.py`) : il régénère tout `maquettes/da46/` en une commande.
  - Il appelle `C.clean_site`, `C.write_redirects`, écrit les `_da/` et toutes les pages.
  - Il doit tourner en moins de 2 minutes.
- `python3 presentation/outils/recopie/check_iso.py da46` doit donner **980/980**.
- Des captures desktop et mobile d'au moins une page par gabarit, vérifiées à l'œil.
- Un compte rendu court :
  - les gabarits repris de la DA (accueil, article…) ;
  - les **gabarits nouveaux** que tu as dû créer, avec une phrase sur le parti pris de chacun ;
  - les points non iso, s'il en reste, et pourquoi ;
  - les anomalies du site actuel remarquées (title vide, liens morts…).

Ne fais ni commit ni push. Ne modifie ni `server.js`, ni `extract.py`, ni `iso_core.py`, ni `check_iso.py`, ni les fichiers de l'autre DA.

---

## V2 — retour de Lucas du 2 novembre au soir : « ça ne va pas du tout »

Ses mots : « il faut la DA 46 et la DA 40, il faut qu'il y ait toutes les pages maintenant. La homepage, tu gardes le design, pas besoin d'être iso. Les utilisateurs sur DA 46 et DA 40 doivent trouver toutes les pages avec le bon design en fonction de la DA. »

En clair : quand on ouvre la DA 46 (ou la 40), on doit être **dans la DA**, et pouvoir cliquer partout et tomber sur de vraies pages, toutes au design de la DA. On n'habille plus l'ancienne arborescence.

1. **L'accueil `/daNN/`, c'est l'accueil de la maquette de la DA**, tel quel : mêmes sections, mêmes textes, mêmes photos, mêmes animations. On retire seulement les outils de maquette (sélecteur de gabarits, fiche DA). Il n'est plus contrôlé en iso, sauf le `<head>`, qu'on garde. Tous les liens de l'accueil mènent à de vraies pages, plus à des `#ancres` de gabarit.
2. **L'en-tête, le menu, le menu mobile, la recherche, la porte d'âge et le pied de page sont ceux de la DA, sur toutes les pages** (l'accueil comme les 979 autres). Plus de menu de l'ancien site. Les entrées du menu de la DA mènent à des pages :
   - **Le Syndicat** → nouvelle page `/le-syndicat`, au design de la DA, tirée de la section Syndicat de la maquette. Elle renvoie vers les pages actuelles `/syndicat/histoire`, `/syndicat/partenaires` et `/syndicat/nos-appellations`.
   - **La Cave** → nouvelle page `/la-cave-des-bordeaux`, tirée de la section Cave de la maquette.
   - **Les salles** → `/location-de-salles` : le gabarit Salles de la maquette, en page réelle (espaces, matériel, devis avec message « maquette »).
   - **Capsules** → `/service-capsules`, tirée de la section Capsules de la maquette.
   - **Agenda / actualités** → `/actualites` (la liste actuelle).
   - **Vous êtes…** → `/vous-etes` : le gabarit « Vous êtes » de la DA 46 ; pour la DA 40, les profils de son accueil.
   - Les « Nous trouver », « Newsletter »… de l'accueil restent des ancres de l'accueil (`/daNN/#trouver`).
3. **Tout le contenu du site actuel reste accessible et reste iso** : actualités, recettes, cépages, millésimes, vignerons, lexique, contact, pages légales, pages du syndicat, newsletters. On les relie depuis le menu de la DA (sous-menus ou méga-menu, si la DA s'y prête, avec les rubriques actuelles « Nos Bordeaux », « Actualités », « Contact »…), depuis les sections de l'accueil qui en parlent (couleurs et cépages, producteurs et vies de vignerons, actus…) et depuis le pied de page (rubriques du pied actuel : à propos, contact, mentions, plan du site, lexique, réseaux, newsletter). **Aucune page ne doit être orpheline** : une personne qui part de l'accueil doit pouvoir atteindre chaque rubrique en deux ou trois clics.
4. **Les pages en anglais** gardent leur contenu. L'en-tête de la DA y est traduit en anglais et mène aux pages anglaises quand elles existent, sinon aux pages françaises.
5. **Le design doit être celui de la DA, de façon évidente**, sur chaque gabarit. Il ne doit pas y avoir de grands blancs : les animations d'apparition ne doivent jamais cacher du contenu, même sans défilement, sans IntersectionObserver ou dans une capture d'écran pleine page. Vérifie avec des **captures pleine page** (pas seulement le haut de l'écran) en 1440 et en 390.
6. **Retour au hub** : comme dans les maquettes, garde le petit bouton de retour vers les pistes (`?avis` ou `sessionStorage pb-retour` mène à `../avis/`, sinon au hub).
7. **Le juge** (`check_iso.py`) a été mis à jour. `/` est hors iso (seul le `<head>` est vérifié) et le menu de l'ancien site n'est plus imposé. Il vérifie en plus que chaque page a un `<header>` et un `<footer>`. Les 979 autres pages doivent toujours être iso sur le contenu (`data-iso`). Les nouvelles pages de la DA (`/le-syndicat`, etc.) n'existent pas sur le site actuel : elles ne sont pas contrôlées, mais elles sont listées dans le plan du site de la DA et dans la recherche.

---

## V3 — 2 novembre au soir : l'espace adhérent (site pro) aussi

Lucas : « sur l'espace adhérent, il faut récupérer aussi la partie espace adhérent du vrai site et mettre en place les DA en fonction de la DA 40 et 46, mettre en place les pages, etc. Il faut tout récupérer, là c'est n'importe quoi. »

L'espace adhérent, c'est le second WordPress, **https://pro.planete-bordeaux.fr** : même thème que le grand public, plus Yoast (meta descriptions, Open Graph, JSON-LD). Il est maintenant crawlé et extrait dans `ressources-client/site-pro/`.
- `pages.json` : 914 adresses, dont **676 en ligne**, et 238 redirections ou 404.
- `chrome.json` : clé `pro`, avec le menu, l'en-tête et le pied pro.

`C.load()` renvoie désormais **les deux sites ensemble** : chaque page a un champ `site` (`www` ou `pro`), et le juge compte **1 656 pages**.

1. **Adresses.** Le site pro est servi sous **`/daNN/pro/…`**, avec les mêmes chemins que sur pro.planete-bordeaux.fr : `https://pro.planete-bordeaux.fr/syndicat/presentation` devient `/da46/pro/syndicat/presentation`.
   - L'accueil pro est `/daNN/pro`.
   - Les pages pro ont un `path` qui commence par `/pro`, et `C.out_file`, les redirections et le head s'en chargent déjà.
   - Les médias pro (`/daNN/pro/wp-content/…`) sont renvoyés vers pro.planete-bordeaux.fr par server.js.
   - Tous les liens entre les deux sites sont devenus **internes à la maquette**. « Visiter le site pro » donne `{{B}}/pro`, et le lien « site grand public » du pro donne `{{B}}/`. Les données des deux sites ont été ré-extraites dans ce sens, il suffit de reconstruire.
2. **Les 676 pages pro passent dans la DA**, avec les mêmes règles iso que le grand public : mêmes mots, titres, liens, images et head (Yoast compris, transposé par `C.head_iso`). Les gabarits sont les mêmes :
   - `email` : 570 newsletters, dont « L'Info des Bordeaux » et les infos spéciales ;
   - `page` : 51 pages (syndicat, services, GDON, règlements et formulaires, boîte à outils, délégués, chiffres-clés…) ;
   - `actualite` : 41 actualités pro ;
   - `liste` : 7 pages ;
   - `accueil` : 2 pages, l'accueil pro (avec ses blocs `#front-services` et `#informations`) et `/pro/en` ;
   - `contact` : 1 page ;
   - `vide` : 4 pages blanches sur le site actuel (200 sans contenu), à écrire en fichier vide, ce que le juge vérifie.

   L'accueil pro **est contrôlé en iso** (seul `/` est hors iso) : mets son contenu dans un accueil « Espace adhérent » au design de la DA.
3. **Habillage pro.** Les pages `/pro/…` portent l'en-tête et le pied de la DA, **plus une barre secondaire « Espace adhérent »** : c'est le menu pro actuel (`chrome['pro'].menu`), qui affiche « Votre syndicat », « Services à l'adhérent », « L'Info des Bordeaux » et « Contacts » avec leurs sous-menus, libellés et liens exacts.
   - On y garde les outils de l'en-tête pro actuel : « Mon espace personnel », « Visiter le site grand public » (vers `{{B}}/`) et les liens externes tels quels.
   - Garde aussi le pied pro actuel (`chrome['pro'].footer_html`) dans le pied de la DA quand on est dans `/pro`.
4. **L'entrée dans l'espace adhérent.** Le bouton « Espace adhérent » de la DA 40, le profil « Producteur » de « Vous êtes… » et le lien « Visiter le site pro » mènent à **`/daNN/pro`**. Plus aucun lien vers pro.planete-bordeaux.fr.
5. **Les pages créées en V2 reprennent les vrais contenus** à la place des textes de maquette (c'est le « n'importe quoi » de Lucas) :
   - **Le Syndicat** : l'entrée du menu mène à l'accueil pro ou à `/pro/syndicat/presentation`. Si tu gardes une page `/le-syndicat` de transition, elle ne contient que des renvois vers les vraies pages pro (présentation, services, délégués, chiffres-clés, histoire, appellations, partenaires) avec leurs vrais titres, **pas de texte inventé**.
   - **Capsules** : l'entrée du menu mène à la vraie page **`/pro/services/service-capsules`**. On retire `/service-capsules` ou on la redirige.
   - **La Cave des Bordeaux** et **Location de salles** : ces contenus viennent du Drive client (vraies données salles et Cave). On les garde.
   - Les horaires « en direct » viennent aussi des données client. On les garde.
   - Supprime tout texte de maquette signalé « * » ou inventé (citations, faux événements de l'agenda de la maquette…). L'agenda et les actualités de l'accueil doivent montrer **les vraies dernières actualités** du site (titres, dates, images, liens réels). C'est vrai aussi pour les visages et les témoignages s'ils sont fictifs : garde les vrais noms et rôles connus (Stéphane Gabard, président…) et retire les citations inventées.
6. **Le juge** compte maintenant 1 656 pages. Objectif : **1 656/1 656**, et 0 redirection manquante.

---

## V4 — l'espace adhérent, en plus propre et dans la DA

Lucas : « l'espace adhérent, fais le plus clean, tu peux changer les images etc., le but c'est d'avoir un truc sympa » et « le rentrer dans la DA ».

- **Le but : que `/daNN/pro/…` soit aussi soigné et aussi « DA » que l'accueil de la DA**, et pas une page WordPress rhabillée. Un adhérent doit sentir qu'il est sur le même site, dans un espace à lui. Pense « espace adhérent » d'un beau site institutionnel : accès rapides, services en cartes, actualités, documents, contacts, avec la hiérarchie, les rythmes, les composants, la typo, les surlignages et les couleurs de la DA.
- **Les images sont libres sur `/pro`** (le juge ne les vérifie plus là). Remplace les visuels datés ou de mauvaise qualité (bannières WordPress, vignettes floues, captures, pictos du thème) par les photos du client de la DA (`sources/images_client.json`, clés `c_…`, exportées en webp dans `_da/img/`), ou par des compositions de la DA (aplats légers, filets, étiquettes, pictogrammes). Respecte la Loi Evin : pas de photos de trinquage, de verres levés ni de bouchon qui saute (`c_vigneron_tournier26_02`, `c_vigneron_tournier26_29` et `c_vin_01_cremant` sont exclues). Les PDF et documents téléchargeables gardent leurs liens.
- **Les textes, les titres, les liens et le `<head>` restent iso**, ce que le juge vérifie toujours : on ne réécrit pas, on met en forme. Tu peux réorganiser la page, regrouper, mettre en cartes, en accordéons ou en onglets, à condition que tout le texte reste dans le HTML.
- **Les gabarits à soigner en priorité :**
  1. l'accueil pro ;
  2. les pages « Votre syndicat » (présentation et historique, services, délégués de secteur avec la liste des délégués en fiches ou en tableau propre, chiffres-clés mis en valeur) ;
  3. les services (service capsules avec actualité, magasin et catalogue ; règlements et formulaires en liste de documents claire ; GDON ; boîte à outils) ;
  4. L'Info des Bordeaux, avec les lettres par année ;
  5. les actualités pro, en liste et en article ;
  6. le contact pro.
- **Les newsletters e-mail** (570) restent intactes dans leur cadre, mais la page qui les entoure doit être propre : en-tête de la DA, barre « Espace adhérent », titre et date au-dessus de l'e-mail, retour à la liste.
- **La barre « Espace adhérent »** doit être un vrai sous-menu de la DA, élégant, et pas une barre ajoutée.
