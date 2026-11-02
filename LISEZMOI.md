# Planète Bordeaux — refonte du site (Triaina)

Projet signé. Kick-off le 14 octobre 2026 : voir `kickoff/`.

- `maquettes/` : les directions artistiques en HTML autonome, et le hub `index.html`.
  - Les pistes présentées le 23 septembre (20 Pinceau, 07 Cartes postales, 16 Institution, 15 Assemblage) ont été retirées du hub le 19 octobre : voir `archives/pistes-presentees-septembre/`.
  - Nouvelles pistes du 16 octobre, nées des retours de Cécile (`kickoff/retours-cliente-2026-10-15.md`) : 27 À déguster, 28 Les pastilles, 29 La tablée, 30 Bons baisers, 31 De la vigne au verre, 32 Grand ouvert. Chacune a trois gabarits (`#accueil`, `#salles`, `#article`), la vérification d'âge et le message sanitaire. Recherche correspondante : `sources/recherche-design-v2.md`.
  - D'après les retours d'Annabelle du 16 octobre (`kickoff/retours-annabelle-2026-10-16.md`, brief `sources/brief-da-33-35.md`) : 33 Assemblage clair, 34 Pinceau 2, 35 Le Journal. Elles assemblent ce qu'elle a aimé dans les pistes précédentes, dans la charte.
  - Avec les contenus du Drive client du 19 octobre (charte BBS V2 de janvier 2026, logos, police EDO SZ, photos, données salles et Cave ; brief `sources/brief-da-39-40.md`) : 39 Toutes les couleurs (la charte appliquée au web) et 40 Ensemble tous singuliers (les visages et le terroir, façon campagne France).
  - D'après tous les retours du 20 octobre (`kickoff/retours-2026-10-20.md`, brief `sources/brief-da-41-45.md`) : 41 fusion 34 × 35 (demande N° 004), 42 Un lieu, quatre activités (fusion demandée par Cécile, N° 003), et trois nouvelles pistes : 43 Un lieu, quatre portes, 44 Ceux qui font Bordeaux, 45 La maison des Bordeaux. Les 30 et 31 sont retirées à la demande de Cécile (N° 001 et 002), puis les 27, 28, 29 et 32 le 22 octobre : `archives/nouvelles-da-cecile-retirees/`.
  - D'après les retours du 22 au 25 octobre (`kickoff/retours-2026-10-26.md`, classés par personne ; brief `sources/brief-da-46-52.md`) : pour Cécile, 46 Le Journal, en plus léger et 47 Toutes les couleurs, à table ; pour Annabelle, 48 Épure et 49 Magazine ; à mi-chemin entre les deux, 50 Le Journal, à deux voix, 51 Toutes les couleurs, en blanc et 52 La charte, en clair.
- **Recopie iso du site actuel** (2 novembre 2026, brief `sources/brief-recopie-iso.md`) : les 980 pages de www.planete-bordeaux.fr reprises à l'identique (adresses, `<head>`, textes, titres, liens, images) dans la DA 46 et dans la DA 40.
  - En ligne : https://planetebordeaux-production.up.railway.app/da46/ et https://planetebordeaux-production.up.railway.app/da40/ , avec les mêmes chemins que le site actuel (ex. `/da46/accords-mets-vins/acras-bordelais-et-bordeaux-blanc`), les mêmes redirections et les mêmes 404. Les médias (1 Go) ne sont pas copiés : `/daNN/wp-content/…` renvoie vers le fichier du site actuel.
  - Chaîne : `presentation/outils/recopie/crawl.py` (copie du site dans `ressources-client/site-actuel/`), `extract.py` (`pages.json`, `chrome.json`), puis `build_da46.py` / `build_da40.py` (régénèrent `maquettes/da46/` et `maquettes/da40/`), et `check_iso.py da46` (contrôle iso de chaque page : head, titres, mots, liens, images, iframes, menu et pied, redirections).
  - Depuis le 2 novembre au soir : l'accueil `/daNN/` est celui de la maquette ; menu, pied et porte d'âge de la DA partout ; pages propres à la DA : `/le-syndicat`, `/la-cave-des-bordeaux`, `/location-de-salles`, `/vous-etes` (et `/toutes-les-pages` pour la 46). Le hub et le lien d'avis ouvrent ces sites pour les DA 40 et 46.
  - **Espace adhérent** : le site pro (pro.planete-bordeaux.fr, 676 pages) est repris sous `/daNN/pro/…`, mêmes chemins, avec la barre « Espace adhérent » (menu pro actuel). Crawl : `CRAWL_BASE=https://pro.planete-bordeaux.fr python3 crawl.py ressources-client/site-pro ressources-client/site-pro/sitemap.tsv`, puis `EXTRACT_SITE=pro python3 extract.py ressources-client/site-pro`. Le contrôle couvre les deux sites (1 656 pages).
  - Pour mettre à jour après un changement sur les sites actuels : relancer `crawl.py` et `extract.py` (www et pro), les deux builds et le contrôle.
- `kickoff/` : compte rendu du call, mail récapitulatif, retours de Cécile et d'Annabelle, et `charte-bbs-2026-resume.md` (la charte et les données du Drive, résumées pour le web).
- `ressources-client/` (non versionné, 2 Go) : copie complète du Drive client du 19 octobre. Les photos utiles sont reprises en version web dans `sources/images_client.json` (clés `c_…`, planche-contact `sources/photos-client-planche.jpg`), la police EDO SZ dans `sources/edo_font_face.css`.
- `maquettes/presentation/Triaina-Planete-Bordeaux-quatre-pistes.pdf` : la présentation aux élus (pistes 20, 07, 16, 15), rangée avec les maquettes pour être servie en ligne. Sa source est dans `presentation/` (`deck.html` + `assets/`, et `outils/` pour les scripts de capture et de génération).
- `presentation/outils/cdp/` : contrôle des maquettes (`check.mjs` : débordements, images, ancres, erreurs, en 1440 et 390) et aperçus (`prev.mjs`), via Chrome sans interface.
- `sources/` :
  - `brief-nouvelles-da.md` (cahier des charges commun), `recherche-design.md` (références et directions), `inventaire-site-actuel.md` (contenus, salles, obligations légales) ;
  - sources des DA (`daNN_src.html`), à construire avec `python3 build.py daNN_src.html ../maquettes/NN-nom.html` ;
  - le hub : `python3 build_hub.py [dossier]` reconstruit `maquettes/index.html` à partir de `hub20_src.html`, `hub_retours.html` (espace de retours) et `hub_nouvelles.json`.
- `archives/maquettes-ecartees/` : les 16 DA non retenues de septembre, la synthèse comparative et l'ancien hub à 20 pistes.
- `archives/pistes-presentees-septembre/` : les 4 pistes présentées aux élus le 23 septembre, retirées le 19 octobre (leur présentation PDF reste dans `maquettes/presentation/`).
- `archives/da-36-38-architectures/` : les DA 36 à 38 (trois architectures), écartées le 17 octobre, avec leurs sources et leur brief.
- `archives/nouvelles-da-octobre/` : les 6 DA du 14 octobre (21 à 26), écartées le 16 octobre, avec leurs sources et leurs fiches pour le hub (`sources/hub_nouvelles.json`).

Version en ligne à partager au client (privée, partage depuis le menu Partager de claude.ai) :
- Hub des pistes avec retours : https://claude.ai/artifact/STrWeU4ub51NgC2PEdtg5J
  - Pour que Cécile et Annabelle enregistrent leurs avis dans le hub, les inviter par e-mail avec le rôle Éditeur, sans lien public. Avec un autre accès, leurs choix restent sur leur appareil et le bouton « Copier le récapitulatif » permet de les envoyer sur WhatsApp.

Anciennes versions en ligne (20 pistes, non mises à jour) : hub https://claude.ai/artifact/W8UbygytkrYJVAK7CReXpD · synthèse https://claude.ai/artifact/DxUiBnzuY4cquzFZvM1DTV

Mise en ligne sur Railway : `server.js` (Node 18+, sans dépendance, lancé par `npm start`) sert le dossier `maquettes/` (le hub à la racine du site). Le reste du dépôt (kickoff, sources, archives) n'est pas publié.
- **Accès** : pas de mot de passe, le site est ouvert à qui a le lien. On s'identifie en choisissant son nom dans le hub.
- **Avis, notes de 1 à 5 et carnet partagés** : chacun choisit son nom (Cécile, Annabelle, Lucas, Swann) ou ajoute son prénom avec « + Autre prénom » (lien partageable à d'autres personnes ; seuls Lucas et Swann changent le statut des demandes) ; avis et notes sont enregistrés dans `retours.json`, dans le volume Railway monté (ou `DATA_DIR`, sinon `./data`).
- **Journal des décisions** : en tête du hub, chacun demande de fusionner, garder, retravailler ou enlever des pistes. Les demandes sont numérotées, datées et signées ; Lucas et Swann (Triaina) changent leur statut (à traiter, en cours, faite, écartée) et y répondent.
- **Mémoire** : un volume Railway est monté sur `/data` depuis le 17 octobre (`/api/state` renvoie `"persistent": true`) : avis, carnet et journal survivent aux déploiements. En secours, le serveur repart de `sauvegardes/retours.json` s'il ne trouve pas ses données, et chaque navigateur garde une copie complète qu'il renvoie si le serveur en a perdu une partie (les éléments supprimés ne reviennent jamais).
  `curl -s https://planetebordeaux-production.up.railway.app/api/state > sauvegardes/retours.json`
- **Lien de partage** `/avis/` (https://planetebordeaux-production.up.railway.app/avis/) : la sélection finale (40, 44, 46, 47, 48, 50) soumise à l'entourage. Chacun écrit son prénom, note de 1 à 5, dit « J'aime » ou « J'aime pas » et laisse des remarques ; il ne voit que ses propres avis. Les résultats de tous : `/avis/?resultats`. Données séparées du hub de travail (`avis.json` sur le volume ; sauvegarde : `curl -s …/avis/api/state > sauvegardes/avis.json`). La sélection se règle dans `PARTAGE` (`sources/build_hub.py`).
- Les pages ne sont pas indexées (`robots.txt` et en-tête `X-Robots-Tag`).
- En local : `npm start`, puis http://localhost:3000.
