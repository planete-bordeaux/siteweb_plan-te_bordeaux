# Mise en ligne Planète Bordeaux · état au 6 décembre 2026

Venue sur place du lundi 7 au mercredi 9 décembre (train de 6 h, arrivée vers 10 h 30 - 11 h).
Principe retenu : mise en ligne partielle, les textes changent ensuite au fil de l'eau.

## Ce qui est prêt

- La DA 54 est validée, avec leur arborescence du 23 novembre et les corrections d'Annabelle du 1er décembre. Elle compte 3 026 pages en français et en anglais, dont l'espace adhérent sous /pro.
- Les 980 pages du site actuel et les 676 pages du site pro sont reprises avec les mêmes adresses. 70 redirections sont en place.
- Les 26 remarques du hub sont traitées, et aucune nouvelle n'est arrivée depuis.

## Ce qui n'est pas arrivé côté client (rien depuis le 1er décembre)

- **Aucune réponse au mail du 1er décembre :** les 15 questions, l'adresse de réception des formulaires, l'accès Search Console.
- **Pas d'invitation Cloudflare :** le compte n'est pas créé, ou nous ne sommes pas invités.
- **Pas encore de textes de Cécile** (Syndicat, espace adhérent), alors qu'ils étaient prévus en fin de semaine.
- **Pièces manquantes :** les photos des salles Sauvignon et Espace Bordeaux, la photo d'équipe, le flyer des salles et le kit presse.

Le DNS du domaine est toujours chez OVH (ns103.ovh.net) : www et pro pointent vers l'ancien serveur 149.202.178.76.

## Fait le 6 décembre (voir `production/LISEZMOI.md`)

- **Version de production autonome** dans `production/site.nosync/`, générée par `production/build_production.py`. Elle est servie à la racine, sans /da54, sans éléments de maquette, avec son sitemap et son robots.txt. La DA 54 reste intacte sur le hub.
- **Médias de l'ancien site rapatriés :** 9 784 fichiers, 2,9 Go. Le contrôle ne trouve aucun appel restant à www ou pro.planete-bordeaux.fr. Seuls 17 médias et 247 liens étaient déjà morts sur l'ancien site.
- **Serveur de production** `production/server.js` : il redirige pro.planete-bordeaux.fr/x vers www…/pro/x, et le domaine sans www vers www. Il applique aussi les redirections de l'ancien site et les 404.
- **Relevé DNS** fait (`production/dns-avant-bascule-2026-12-06.txt`). La messagerie est sur Microsoft 365, à recopier à l'identique.
- **Reste à faire sur place :** formulaires, hébergement, bascule DNS. Le CMS n'est pas branché pour l'instant.

## Bloquants techniques : à régler avant de basculer le DNS (état du 6 au matin)

1. **Images et documents.** La maquette ne contient pas les médias. 9 820 fichiers (dont 1 833 PDF) sont renvoyés vers www.planete-bordeaux.fr et pro.planete-bordeaux.fr. Au moment de la bascule, ces adresses pointeront sur le nouveau site, et ces fichiers seront alors perdus. Il faut les copier avant, soit environ 1 Go.
2. **Version de production.** Aujourd'hui, toutes les adresses commencent par /da54/, et la page porte des éléments de maquette :
   - le bouton « Toutes les pistes » ;
   - le widget de remarques ;
   - les canonicals en `__ORIGIN__/da54/` ;
   - les en-têtes noindex (robots.txt et X-Robots-Tag), pas de sitemap ;
   - les mentions « maquette : rien n'est envoyé ».

   Il faut une version servie à la racine, sans ces éléments, avec son sitemap.
3. **Formulaires.** Aucun n'envoie rien pour l'instant : contact, demande de renseignement des salles, newsletter, proposition d'événement. Il faut un point d'envoi côté serveur, l'envoi des e-mails et l'anti-spam (Turnstile et un piège à robots). L'adresse de réception est à défaut accueil@planete-bordeaux.pro, à confirmer sur place.
4. **Hébergement.** Il faut un service Railway de production séparé du hub des maquettes, avec les domaines www, l'apex et pro, et le certificat.
5. **Ancien site pro.** pro.planete-bordeaux.fr/… doit rediriger vers www.planete-bordeaux.fr/pro/….
6. **DNS et e-mails.** À la bascule, il faut garder à l'identique les MX, SPF, DKIM et les autres enregistrements :
   - **avec Cloudflare :** le client crée le compte sur place (5 min), on importe la zone, on vérifie les MX, puis on change les serveurs DNS chez OVH ;
   - **sans Cloudflare :** on modifie seulement les enregistrements A et CNAME de www, de l'apex et de pro dans la zone OVH.

   Dans les deux cas, il faut les accès OVH du client.
7. **Mesure d'audience.** Le site actuel n'a ni Google Analytics ni Tag Manager visibles dans les pages. Il faut créer la propriété Search Console à la bascule, et décider de l'outil de mesure.

## CMS : le plus gros écart pour les ateliers

Le site n'est pas encore branché au CMS Triaina. Il n'y a ni `triaina.config.yml`, ni contenus en JSON, YAML ou Markdown, ni dépôt relié. Les pages sont générées par les scripts Python de recopie (`presentation/outils/recopie/`) à partir de la copie du site actuel.

Pour les ateliers de mardi et mercredi, il faut au minimum :
- sortir en fichiers de contenu les pages qu'ils modifieront d'abord : accueil, Cave, salles, contact, agenda et articles ;
- les déclarer dans `triaina.config.yml` ;
- brancher la reconstruction du site à chaque enregistrement ;
- ouvrir leur espace client sur le CMS.

Le module agenda des adhérents (proposition, suivi, modération) reste une maquette tant qu'on n'a pas les réponses sur le fichier adhérents et la modération.

## Après la bascule, au fil de l'eau

- Les textes de Cécile, les photos manquantes, le flyer et le kit presse.
- Les questions encore ouvertes : lignes directes, pages archivées, LinkedIn, « 25 membres ».
- L'audit responsive complet (mobile, tablette, ordinateur), promis avant la mise en ligne : au moins l'accueil et les pages des 4 activités avant de basculer.
- La facture de solde : Swann l'envoie avant le 31 décembre.
