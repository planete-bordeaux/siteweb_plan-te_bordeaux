# Recopie statique de l'ancien site (www et pro), en attendant la DA 54

Le but est de quitter l'ancien serveur (149.202.178.76) sans attendre la fin de la DA 54. L'ancien site est recopié tel quel, avec les mêmes adresses, et il est servi par Railway. Plus tard, la DA 54 remplacera cette copie sur le même service, sans retoucher au DNS.

## Fabriquer

```bash
R=presentation/outils/recopie/crawl.py
python3 $R ancien-site/crawl.nosync/www ancien-site/crawl.nosync/www-graines.tsv ressources-client/site-actuel/sitemap-en.tsv
CRAWL_BASE=https://pro.planete-bordeaux.fr python3 $R ancien-site/crawl.nosync/pro ancien-site/crawl.nosync/pro-graines.tsv
python3 ancien-site/recopie.py     # pages, thème, images et PDF → ancien-site/site.nosync/{www,pro} + _hotes.json
python3 ancien-site/controle.py    # liens internes et appels restants à l'ancien serveur
```

`site.nosync` et `crawl.nosync` restent hors Git (3 Go). Les médias déjà présents dans `production/medias.nosync` sont repris en liens physiques.

## État au 7 décembre 2026 (matin)

- **Pages :** 979 pour www, 681 pour pro, dont la lettre pro 49-2026.
- **Fichiers :** 11 826 en tout, pour 3,0 Go.
- **Plus aucun appel à l'ancien serveur.** Il reste 8 images de pro appelées depuis www, et l'inverse : elles seront servies une fois les deux domaines basculés.
- **Introuvables :** 16 fichiers et une centaine de liens, déjà en 404 sur l'ancien site. Il y a aussi 11 pages de catégories qui renvoient une page vide sur l'ancien site.

## Servir (`production/server.js`)

`SITE_DIR` contient `_hotes.json`, donc chaque domaine a son dossier :
- www.planete-bordeaux.fr est servi par `www/` ;
- pro.planete-bordeaux.fr est servi par `pro/` ;
- planete-bordeaux.fr redirige vers www.

Sur l'adresse Railway ou en local :
- c'est www par défaut ;
- `?_hote=pro` passe ce navigateur sur pro, `?_hote=www` le remet sur www ;
- les pages sont en noindex.

**Ce que l'ancien WordPress faisait et que le serveur reprend :**

| Fonction | Ce que fait le serveur |
|---|---|
| Inscription à la lettre (`admin-ajax.php`, `planete_newsletter_ajax`) | Enregistre l'inscription dans `DATA_DIR/newsletter.jsonl` et répond « inscrit » |
| Formulaires (contact…) | Enregistrent dans `DATA_DIR/formulaires.jsonl`, puis affichent une page de remerciement |
| E-mail à chaque envoi | Part si `ENVOI_API` (brevo ou resend), `ENVOI_CLE`, `ENVOI_DE` et `ENVOI_A` sont définis |
| Recherche (`?s=`) | Redirige vers une recherche Google limitée au site |

Pour récupérer les envois (en-tête `Authorization: Bearer $DEPOT_TOKEN`) :
- `/_admin/newsletter.csv`, à importer dans phpList ;
- `/_admin/formulaires.jsonl`.

**Ce qui ne fonctionne plus :**
- l'administration WordPress ;
- les anciens jeux et concours (`/jeuvideo/ajax.php`) ;
- la suppression ou l'export des données personnelles du pro.

`newsletter.planete-bordeaux.fr` (phpList 3.4.6) reste sur l'ancien serveur : on n'y touche pas.

## Mettre en ligne sur Railway

**1. Le service :**
- un nouveau service relié au dépôt ;
- la commande de démarrage `node production/server.js` ;
- un volume sur `/data` ;
- le contrôle de santé `/sante`.

**2. Les variables :**
- `SITE_DIR=/data/site` ;
- `DATA_DIR=/data/donnees` ;
- `DEPOT_TOKEN`, une valeur au hasard.

**3. L'envoi des fichiers**, par paquets de 300 Mo :

```bash
DEPOT_TOKEN=… ancien-site/deployer.sh https://xxx.up.railway.app            # tout (3 Go)
DEPOT_TOKEN=… ancien-site/deployer.sh https://xxx.up.railway.app --pages    # pages et thème seulement (environ 130 Mo)
```

**4. Le test :** sur `https://xxx.up.railway.app/`, puis sur `/?_hote=pro`.

**5. La bascule chez OVH :** www et pro passent en CNAME vers Railway. On ne touche ni à la messagerie, ni à `newsletter`, ni à `mail` (voir `production/dns-avant-bascule-2026-12-06.txt`).

**Quand la DA 54 sera prête :** on envoie `production/site.nosync` sur un volume vidé, sans `_hotes.json`. Le serveur passe alors au mode « un seul site » : pro.planete-bordeaux.fr/x redirige vers www…/pro/x.
