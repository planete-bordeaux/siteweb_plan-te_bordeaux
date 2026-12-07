# Version de production · www.planete-bordeaux.fr

La DA 54 (`maquettes/da54/`, toujours servie sur le hub en /da54/) est transformée en site de production autonome. Il ne dépend plus de l'ancien site : ni www.planete-bordeaux.fr, ni pro.planete-bordeaux.fr.

## Régénérer

```bash
python3 production/liste_medias.py        # liste des fichiers de l'ancien site appelés par la DA 54 → medias.tsv
production/telecharger_medias.sh          # les télécharge dans medias.nosync/ (reprend où il s'est arrêté)
python3 production/build_production.py    # écrit site.nosync/ (pages + médias en liens physiques)
python3 production/controle_liens.py      # vérifie chaque lien, image et PDF interne
PORT=3160 node production/server.js       # serveur de production en local
```

Après une modification de la DA 54 (`build_da54.py`), relancer `build_production.py` puis `controle_liens.py`.

## Ce que fait la transformation

- Le préfixe /da54 est retiré, et `__ORIGIN__` devient https://www.planete-bordeaux.fr.
- Les adresses de l'ancien site sont réécrites :
  - pro.planete-bordeaux.fr/x devient /pro/x ;
  - les liens et images en www.planete-bordeaux.fr deviennent relatifs ;
  - les canonicals, hreflang, og: et JSON-LD restent absolus.
- Les médias sont repris de `medias.nosync/` :
  - `www/wp-content` est servi en /wp-content ;
  - `pro/wp-content` est servi en /pro/wp-content.

  Cela représente 9 784 fichiers et 2,9 Go, hors Git et hors iCloud (suffixe .nosync).
- Les éléments de maquette sont retirés : le bouton « Toutes les pistes », les mentions « Maquette : … », et les pages de modération et de suivi de l'agenda (données d'exemple), ainsi que leurs liens.
- `robots.txt` et `sitemap.xml` sont générés.

## Serveur (`server.js`, Node 18+, sans dépendance)

- **Domaines :**
  - planete-bordeaux.fr redirige vers https://www.planete-bordeaux.fr (301) ;
  - pro.planete-bordeaux.fr/x redirige vers https://www.planete-bordeaux.fr/pro/x (301), médias compris.
- **Redirections :** celles de l'ancien site (`_redirects.json`). Les adresses sans barre finale sont servies comme sous WordPress.
- **Adresses à paramètres :** elles sont servies par `index--<paramètres>.html`.
- **404 :** en français ou en anglais selon l'adresse.
- **En-têtes :** sécurité, gzip et cache.
- **Variables :** `SITE_DIR` (par défaut `site.nosync`), `PORT`, `CANON_HOST`, `PAGES_DIR` (pages construites pour le CMS, médias cherchés ensuite dans `SITE_DIR`). `/sante` répond `ok`.

## Pas encore fait (à faire sur place)

- **Formulaires :** contact, salles, newsletter et proposition d'événement n'envoient rien pour l'instant.
- **Hébergement :** le service et les domaines.
- **DNS :** relevé dans `dns-avant-bascule-2026-12-06.txt`. La messagerie est sur Microsoft 365 : MX, autodiscover, DKIM selector1 et selector2, DMARC et SPF sont à recopier à l'identique.
- **CMS :** prêt dans `site/` (voir `site/LISEZMOI.md`) : pages construites par `node site/construire.mjs`, servies avec `PAGES_DIR=site/sortie.nosync`. À brancher à la mise en ligne du CMS.

## État au 6 décembre

- 3 003 pages, dont 2 992 dans le sitemap.
- 258 128 liens internes vérifiés, sans aucun appel à l'ancien site.
- Introuvables, déjà en 404 sur l'ancien site :
  - 17 médias ;
  - 247 liens morts hérités, surtout dans les vieilles lettres pro.
