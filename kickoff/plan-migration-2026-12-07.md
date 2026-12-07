# Plan de bascule de www.planete-bordeaux.fr · lundi 7 décembre 2026

## État ce matin (7 h)

- **Le site de production est prêt** sur le Mac, dans `production/site.nosync`. Il pèse 3,0 Go pour 12 879 fichiers, dont 115 Mo de pages sans les médias. Le contrôle des liens est fait.
- **Le DNS est toujours chez OVH**, avec un TTL d'une heure : un changement se propage en une heure environ.
- **Rien n'est arrivé du client depuis le 1er décembre :** ni réponse, ni invitation Cloudflare.
- **Le hub Railway** a envoyé deux alertes « crash » samedi pendant les envois. Il a redémarré seul. Ce matin il répond normalement, et les retours sont bien sur le volume.

**Deux bloquants trouvés ce matin**

1. **Les formulaires mentent.** Après l'envoi, 27 pages affichent « Maquette : rien n'est envoyé ». Pire, la demande de devis des salles affiche « Merci, c'est bien parti » alors que rien ne part. On ne peut pas basculer dans cet état (étape 2).
2. **https://planete-bordeaux.fr (sans www) est déjà en erreur aujourd'hui :** il n'a pas de certificat. Seul http redirige vers www. La bascule ne change rien à ça, mais Cloudflare le réglerait (étape 4B).

## 0. À l'arrivée (10 min)

| À obtenir | Pourquoi |
|---|---|
| L'accès à la zone DNS OVH du client | Pour la bascule (étape 4) |
| Cloudflare : oui ou non aujourd'hui | Si oui, Cécile crée le compte sur place et nous invite (5 min) |
| L'adresse de réception des formulaires | Par défaut accueil@planete-bordeaux.pro |
| L'outil de la newsletter actuelle (Mailchimp, Brevo, autre ?) | Pour brancher l'inscription |
| La promesse de ne pas résilier l'ancien hébergement avant fin janvier | C'est notre retour arrière, et la seule copie de l'ancien WordPress |

## 1. Hébergement Railway (30 à 45 min)

C'est un nouveau service dans le projet Railway « Planète Bordeaux ». Il utilise le même dépôt, mais il est séparé du hub des maquettes.

- **Commande de démarrage :** `node production/server.js`.
- **Volume** monté sur `/data`.
- **Variables :**
  - `SITE_DIR=/data/site` ;
  - `DEPOT_TOKEN` : une valeur au hasard, que tu crées toi-même.
- **Contrôle de santé :** `/sante`.
- **Copie du site sur le volume :**
  - 3 Go depuis le Mac. Avec la connexion mesurée ce matin (49 Mbit/s en envoi), cela prend environ 10 minutes. Sur le wifi de chez eux, ce sera peut-être plus lent : le partage de connexion du téléphone fera l'affaire.
  - Il faut pour ça une route de dépôt, qui reste à préparer (voir la dernière partie).
- **Test sur l'adresse `….up.railway.app` :** accueil, /pro, l'anglais, les images, les PDF, quelques anciennes adresses redirigées, la page 404.

## 2. Formulaires (1 à 2 h) : obligatoire avant le DNS

**Option a, l'envoi réel (recommandée)**

- Une route `POST` dans `server.js` envoie chaque demande par e-mail via un service d'envoi (Brevo ou Resend). Tu crées le compte et la clé sur place. La clé va dans une variable Railway.
- Chaque demande est aussi enregistrée sur le volume : rien n'est perdu, même si l'e-mail échoue.
- Contre les robots : un champ piège invisible et une limite de débit. Turnstile viendra quand Cloudflare sera là.
- Pour envoyer depuis @planete-bordeaux.fr, il faut ajouter dans le DNS les enregistrements du service d'envoi. **Attention, il ne faut qu'un seul SPF :** on ajoute leur `include:` dans le SPF existant, on n'en crée pas un second.
- Les messages de confirmation deviennent vrais, sans la mention « Maquette ».

**Option b, le repli si on manque de temps**

- On retire les 4 formulaires vivants (contact, devis salles, newsletter, proposer un événement). À la place, on affiche l'e-mail et le téléphone qui figurent déjà sur le site.
- Sur les pages d'archives des concours 2017 à 2020 (quiz, « je vote »), on masque le formulaire.

## 3. Recette sur l'adresse Railway (30 min)

- Accueil, les 4 activités, la Cave, les salles, le contact, l'agenda, /pro, la version anglaise.
- L'audit responsive promis : au moins l'accueil et les 4 activités, sur mobile, tablette et ordinateur.
- Un envoi de test de chaque formulaire vers la vraie adresse.

## 4. Bascule DNS (15 min d'action, puis environ 1 h de propagation)

**Ne toucher à aucun enregistrement de messagerie :**
- MX ;
- autodiscover ;
- selector1._domainkey et selector2._domainkey ;
- _dmarc ;
- le SPF ;
- les TXT `MS=`, `google-site-verification` et `facebook-domain-verification` ;
- `mail`.

Le relevé complet est dans `production/dns-avant-bascule-2026-12-06.txt`.

**4A. Sans Cloudflare (possible dès aujourd'hui, c'est ce que je recommande)**

Dans la zone OVH :
- **www :** supprimer le A `149.202.178.76`, puis ajouter le CNAME vers la cible donnée par Railway ;
- **pro :** même chose, le serveur renvoie ensuite pro.planete-bordeaux.fr/x vers www…/pro/x ;
- **ajouter les TXT de vérification** que Railway demande, s'il en demande ;
- **planete-bordeaux.fr (sans www) :** ne rien changer pour l'instant. L'ancien serveur redirige déjà http vers www, qui arrivera alors sur le nouveau site.

**4B. Avec Cloudflare (mieux, à faire mardi si le compte existe)**

1. Ajouter le domaine et importer la zone, puis la comparer ligne par ligne avec le relevé.
2. **Mettre en nuage gris (DNS seulement)** le MX, autodiscover, selector1 et selector2. Proxyfiés, ils casseraient la messagerie.
3. Pointer www, pro et le domaine sans www vers Railway, en CNAME. Cloudflare sait le faire pour le domaine sans www, ce qui règle son https. Laisser ces enregistrements en gris jusqu'à ce que Railway valide les certificats. Ensuite, passer en orange avec le SSL en mode « Full (strict) ».
4. Chez OVH, remplacer les serveurs DNS par les deux serveurs Cloudflare. Il faut compter quelques heures de propagation, et jusqu'à 24 h. À faire le matin, pas le soir avant de repartir.

**Retour arrière :** remettre le A `149.202.178.76` sur www et pro. L'ancien site revient en une heure.

## 5. Contrôles juste après la bascule (30 min)

- `dig www.planete-bordeaux.fr` pointe vers Railway, et le certificat https est valide.
- pro.planete-bordeaux.fr/x arrive bien sur www…/pro/x.
- Une vingtaine d'anciennes adresses très visitées répondent en 200 ou en 301.
- **La messagerie fonctionne :** un e-mail envoyé vers une adresse @planete-bordeaux.fr et un e-mail reçu depuis cette adresse. C'est le point le plus important.
- Un vrai envoi de chaque formulaire.
- Search Console : un TXT `google-site-verification` existe déjà. Il faut demander à qui appartient la propriété, puis soumettre `sitemap.xml`.
- Les journaux Railway : les erreurs et les 404 les plus fréquentes.

## 6. Mardi et mercredi : corrections au fil de l'eau

- Une modification se fait dans la DA 54. On relance ensuite `build_production.py` et `controle_liens.py`, puis on envoie seulement les pages (115 Mo, une à deux minutes).
- Le CMS n'est pas branché, comme décidé : les changements de texte passent par nous.

## Ce que je peux préparer pendant le trajet

1. **La route de dépôt** dans `production/server.js`, protégée par `DEPOT_TOKEN`, avec le script `production/deployer.sh` (le site complet, ou les pages seules). Je la teste en local.
2. **La route des formulaires** : l'enregistrement sur le volume, l'envoi via la clé du service d'envoi, le champ piège, et les vrais messages de confirmation. Je la teste en local.
3. **`production/verifier_bascule.sh`** : les contrôles de l'étape 5 en une commande.

Pour que Railway les trouve, il faut les pousser sur GitHub. Avant l'envoi, je sauvegarde l'état du hub, comme d'habitude. L'envoi redéploie le hub, ce qui a donné deux alertes samedi, sans perte.
