# Inventaire du site actuel Planète Bordeaux (préparation de la refonte Triaina)

Relevé effectué le 14 octobre 2026. Sources : HTML des pages publiques (curl / WebFetch), sitemaps WordPress, API REST publique WordPress, PDF publics, navigateur intégré uniquement pour vérifier les pop-ups (bandeau cookies refusé sur le site pro). Aucun formulaire soumis, aucune connexion.

Légende : **[site]** = information publiée sur planete-bordeaux.fr ou pro.planete-bordeaux.fr ; **[ext.]** = source externe ; **[à confirmer]** = information incohérente ou ancienne, à valider avec le client.

---

## 0. Domaines et variantes

| Domaine | Statut constaté | Remarque |
|---|---|---|
| https://www.planete-bordeaux.fr | 200, WordPress 6.8.11, thème « planete-bordeaux », WPML 4.2.7.1 (FR + EN) | Site grand public |
| https://pro.planete-bordeaux.fr | 200, WordPress, Yoast (sitemap_index), CookieYes | Site professionnels / adhérents |
| http://planete-bordeaux.fr | redirige vers www | En HTTPS sans « www », certificat invalide (nom non couvert) |
| http://www.planete-bordeaux.com | redirige vers www.planete-bordeaux.fr | HTTPS : certificat invalide |
| planete-bordeaux.pro | pas de site (timeout / DNS) | Domaine utilisé uniquement pour les e-mails (`@planete-bordeaux.pro`) |
| www.maisondesbordeaux.com | ancien site du Syndicat (archives 1999-2004) | **Domaine perdu**, aujourd'hui repris par un site de spam japonais |
| www.bx-bxsup.com (« Mon espace personnel » dans l'en-tête pro) | **ne résout plus (DNS)** | Lien mort dans le menu pro |
| www.bordeaux-rose.com (en-tête pro) | **redirige vers un site sans rapport** (le-bagnolard.fr) | Lien à supprimer d'urgence |
| www.apero-bordeaux.fr (en-tête pro) | site média cuisine sans lien apparent | [à confirmer] probablement domaine perdu |
| www.gdon-bordeaux.fr | 200 | Site du GDON (lié depuis le pro) |

Adresses e-mail mélangées sur les deux sites : `@planete-bordeaux.fr` et `@planete-bordeaux.pro` (ex. contact@, accueil@, com@, capsules@). À harmoniser.

---

## 1. Arborescence réelle

### 1.1 Séparation actuelle grand public / professionnels

Deux WordPress distincts :
- **www.planete-bordeaux.fr** : grand public (découverte des vins, Cave, actualités/événements grand public). Bouton « Visiter le site pro » dans l'en-tête.
- **pro.planete-bordeaux.fr** : adhérents et opérateurs (syndicat, services, formulaires, capsules, GDON, newsletter hebdo « L'Info des Bordeaux »). Bouton « Visiter le site grand public ».
- Les deux partagent le même gabarit, le même footer et le même formulaire newsletter, mais la **location de salles n'apparaît sur aucun des deux sites** (seulement une phrase sur la page Contact). La **Cave** est traitée en page d'actualité, sans rubrique dédiée. Le **service capsules** n'existe que sur le site pro.

### 1.2 www.planete-bordeaux.fr (grand public)

**Barre supérieure**
- « Cave des 1001 Châteaux » → https://www.planete-bordeaux.fr//boutique/ (**redirige vers l'accueil** : ancienne e-boutique supprimée ; ancien nom de la Cave)
- FR / EN → https://www.planete-bordeaux.fr/en (version anglaise **figée en 2017-2018** : actus 2017, agenda 2018, « Cellar of 1 001 Châteaux »)
- « Visiter le site pro » → https://pro.planete-bordeaux.fr/
- Recherche → https://www.planete-bordeaux.fr/?s=

**Menu principal**
- Qui sommes-nous → https://www.planete-bordeaux.fr/category/syndicat
  - Nos partenaires → https://www.planete-bordeaux.fr/syndicat/partenaires (23 logos)
  - Nos appellations → https://www.planete-bordeaux.fr/syndicat/nos-appellations
  - Histoire → https://www.planete-bordeaux.fr/syndicat/histoire
- Nos Bordeaux → http://www.planete-bordeaux.fr/cepages
  - Cépages → /cepages (12 fiches cépages, ex. /cepages/cabernet-franc, /cepages/carmenere)
  - Millésimes → /millesimes
  - Accords Mets et Vins → /accords-mets-vins/ (146 recettes)
  - Nos vies de vignerons → /vies-vignerons (30 portraits)
  - DECOUVERTES → /actualites?ft=98&fs= (filtre d'actualités)
- Actualités → https://www.planete-bordeaux.fr/actualites (rubriques : Vignoble, Syndicat, A ne pas louper, Actu Planète, Actu du Vignoble, Découvertes, Accueil)
- Contact → https://www.planete-bordeaux.fr/contact

**Pages existantes hors menu**
- Agenda → https://www.planete-bordeaux.fr/agenda (**vide** : « Il n'y a pas d'événement… »)
- Page Cave → https://www.planete-bordeaux.fr/actualites/cave-1001-chateaux (titre « La Cave des Bordeaux », c'est la vraie page Cave, rangée en actualité)
- Lexique « Les mots du vin » → https://www.planete-bordeaux.fr/lexique-mots-vin
- ~80 pages « e-mailing » de la Cave hébergées comme pages WordPress (ex. /octobre-le-mot-de-la-cave-des-bordeaux, /special-fete-des-peres) + ~250 pages résiduelles 2017-2019 (« transactions-… », « reunion-de-canton-… », « test », « brouillon ») encore indexables dans le sitemap.

**Accueil (blocs)** : slider 3 visuels (Bienvenue / Bordeaux Claret / La Cave des Bordeaux) ; bloc « Voir la cave » ; 3 dernières actualités ; agenda (vide) ; « Nos appellations et couleurs » ; « Notre vignoble » ; 4 tuiles (Cépages, Millésimes, Accords mets & vins, Vies de vignerons).

**Footer** : texte « à propos » (obsolète : « 4 couleurs et 7 AOC ») ; Contact → /contact ; Mentions légales → /mentions-legales ; Plan du site → /plan-site ; Cookies → /cookies ; Politique de confidentialité → /politique-de-confidentialite ; réseaux sociaux ; newsletter ; « Les mots du vin » → /lexique-mots-vin ; bandeau Loi Evin.

### 1.3 pro.planete-bordeaux.fr (professionnels)

**Barre supérieure (« Nos sites »)** : Apéro Bordeaux (http://www.apero-bordeaux.fr/), Bordeaux Rosé (http://www.bordeaux-rose.com/), Mon espace personnel (http://www.bx-bxsup.com/), Visiter le site grand public. → les trois premiers sont morts ou détournés (voir §0).

**Menu principal**
- Votre syndicat → https://pro.planete-bordeaux.fr/syndicat
  - Présentation → /syndicat/presentation (sous-pages : Historique /syndicat/presentation/historique, Rôles & Missions /syndicat/presentation/roles-missions)
  - Services → /syndicat/services (Les services /syndicat/services/les-services, Organigramme /syndicat/services/organigramme)
  - Délégués de secteur → /syndicat/delegues-cantonaux (« Qui sont-ils ? »)
  - Chiffres-clés → /syndicat/chiffres-cles (« Tout savoir sur Bordeaux Bordeaux Supérieur »)
- Services à l'adhérent → /services/service-capsules/actualite
  - Service capsules → /services/service-capsules (Actualités /…/actualite, Magasin /…/horaires, Catalogue /…/gammes-tarifs)
  - Règlements et formulaires → /services/reglement-et-formulaires/reglement-et-formulaires
  - GDON → /services/gdon/presentation (Symptômes /services/gdon/symptomes, Documents à télécharger /services/gdon/documents-a-telecharger, Procédure vignes en friche /services/gdon/procedure-de-suivi-vignes-friche)
  - Boîte à outils → /services/boite-a-outils (Vos outils /services/boite-a-outils/vos-outils)
- L'Info des Bordeaux → /actus/bordeaux-info/linfo-des-bordeaux-2026 (archives 2023, 2024, 2025)
- Contacts → /contact

**Autres** : Actualités → /news-pro (filtres « Actu Professionnelle », « Planète Bordeaux » ; contenu daté 2021-2022 sauf Claret et rapports d'activité) ; Agenda → /agenda (**redirige vers l'accueil**, derniers événements 2022) ; Concours → /concours/concours ; archives newsletters /newsletter/… (141 numéros 2024-2026) + /lettre-dinformation-pro-… (≈420 numéros 2016-2024) ; /service-capsule-mise-a-jour-de-donnees ; /aide-au-stockage-de-vin.

**Accueil pro (blocs)** : slider (Bienvenue/Cave, Bordeaux CLARET, Rapport d'activité 2025) ; encart « Les visuels de la campagne… Téléchargez le kit » (bordeaux-superieur-kit-communication.zip) ; actualités (**les 3 affichées datent de 2022**) ; agenda (vide) ; 4 tuiles Services à l'adhérent ; bloc Nous contacter (adresse, tél., fax, Google Maps) ; « Vos infos » (L'Info des Bordeaux 2025 / 2024 — 2026 absent du bloc).

**Footer pro** : identique au www (Contacts, Plan du site, Cookies, Mentions légales, Politique de confidentialité, réseaux, newsletter, lexique, bandeau Loi Evin).

---

## 2. Contenu factuel par activité

### 2.1 Syndicat des AOP Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux (+ IG Fine Bordeaux)

**Dénomination** : Syndicat Viticole Régional des AOC Bordeaux et Bordeaux Supérieur (ODG reconnu par l'INAO le 5 juillet 2007). « Planète Bordeaux » = siège et structure œnotouristique du Syndicat. [site]

**Périmètre** : 3 AOP (Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux) + 1 IG (Fine Bordeaux), « 10 produits » selon la page Contact (Bordeaux rouge, Bordeaux Supérieur rouge, Bordeaux blanc sec, Bordeaux blanc moelleux, Bordeaux Supérieur blanc, Bordeaux clairet, Bordeaux rosé, Bordeaux claret, Crémant de Bordeaux, Fine Bordeaux) ; « 11 produits » selon l'accueil. [site, incohérence à trancher]

**Chiffres** [site, deux jeux de chiffres non alignés] :
- Page Nos appellations (récolte 2023) : 49 000 ha ; 49 % du vignoble girondin ; 2,56 millions de bouteilles [sic, probablement hl] ; 55 % France / 45 % export. Détail : Bordeaux rouge 53 % (28 235 ha), Claret (production à partir du millésime 2025), Clairet 0,7 % (364 ha), Rosé 7 % (3 779 ha), Blanc sec et doux 10 % (5 551 ha), Bordeaux Supérieur rouge 25 % (13 582 ha), Bordeaux Supérieur blanc et liquoreux 0,1 % (21 ha), Crémant blanc 0,1 % (15 ha), Crémant rosé 0,05 % (6 ha), IG Fine Bordeaux 16 hl.
- Page Chiffres-clés pro : 49 % du vignoble girondin ; 53 357 ha ; 1,539 million de litres/an [sic] ; 2,52 millions de bouteilles [sic] ; **4 100 adhérents ; 24 caves coopératives ; 300 maisons de négoce**.
- Accueil www : « 55 % du vignoble girondin ». Footer : « 4 couleurs et 7 AOC » (obsolète).

**Histoire (frise)** [site] : 1936 décret des AOC Bordeaux et Bordeaux Supérieur ; 1967 naissance du Syndicat ; 1974 décret examens analytiques et organoleptiques ; 1979 Maison de la Qualité à Beychac-et-Caillau ; 1980 organisme agréé INAO ; 1990 création AOC Crémant de Bordeaux ; 1998 création du site touristique Planète Bordeaux ; 2001 ISO 9001 (agrément) ; 2007 reconnu ODG ; 2008 réforme de l'agrément ; 2010 plan « Bordeaux demain » ; 2014 IG Fine Bordeaux ; 2016 ISO 9001 (service technique) ; 2021 intégration de 6 nouveaux cépages expérimentaux ; 2025 renaissance du Bordeaux CLARET. Citation de Bernard Ginestet (1988) en tête de la page pro.

**Missions** (page Rôles & Missions) [site] :
1. Gestion et défense des AOC : contrôle interne des conditions de production (5 personnes, audits), gestion/protection des terroirs (délimitation parcellaire, révision de l'aire, SCOT/PLUi), études techniques (Commission Jeunes : nouveaux cépages, réseau enrichissement, rosé, Fine de Bordeaux…).
2. Promotion des AOC en France et à l'étranger, avec le CIVB (8 personnes ; commission promotion 2 fois/an, ouverte sur inscription) ; site touristique et Cave = outils promotionnels.
3. Services aux adhérents : information technique/réglementaire, rendez-vous techniques (« 18 à Vin », petits-déjeuners), vente de capsules, BIB, timbres de garantie, WIT (Wine In Tube) ; commission de viticulteurs 2 à 3 fois/an.

**Services du Syndicat (page Les services)** [site] — horaires et contacts :
| Service | Rôle | Horaires | Contact |
|---|---|---|---|
| Relation Adhérents | Identifications/habilitations, info adhérents, réunions de canton/secteur, rencontres techniques, formations, **rendez-vous juridiques gratuits** (marques, droit vitivinicole, étiquetage, Loi Evin) | L-V 9h-12h30 / 14h-17h30 | 05 57 97 19 28 · adherent@planete-bordeaux.fr |
| Promotion | Promotion France/étranger, presse, œnotourisme, cofinancement CIVB | L-V 9h-12h30 / 14h-17h30 | 05 57 97 19 22 (chargée promotion & œnotourisme) · 05 57 97 19 48 (chargée promotion & communication) |
| Technique | Contrôle des conditions de production, ODG clients | L-V 8h30-12h30 / 14h-17h30 | 05 57 97 38 10 · technique@planete-bordeaux.fr |
| Capsules | Capsules, BIB, pions fiscaux, habillage | L-J 8h30-12h / 14h-16h30 ; V 8h30-12h | 05 57 97 19 33 · capsules@planete-bordeaux.fr |
| Communication | Image de Planète Bordeaux, relais adhérents/filière/grand public | L-V 9h-12h30 / 14h-17h30 | 05 57 97 19 27 · com@planete-bordeaux.fr |
| Confrérie | Défense/promotion des AOC, transmission des traditions | L-V 9h-12h30 / 14h-17h | 05 57 97 19 20 · confrerie@planete-bordeaux.fr |
| Direction | Instances, personnel, relations filière | L-V 8h30-12h30 / 14h-17h30 | 05 57 97 19 23 · contact@planete-bordeaux.fr |
| Comptabilité | 4 structures : Syndicat, EURL (Cave), GDON, Confrérie | L-V 8h30-12h30 / 13h30-17h | 05 57 97 19 34 · compta@planete-bordeaux.fr |

**Élus — membres du bureau** (page Organigramme, mise à jour 2 oct. 2026) [site] : Stéphane GABARD (Président) ; Agnès JOUGLET-SUEUR (Vice-présidente / Présidente Territoire) ; Jérémy DUCOURT, Stéphane HERAUD, Fabien VINCENT (Vice-présidents) ; Pascal NERBESSON (Secrétaire général) ; Olivier METZINGER (Secrétaire général adjoint) ; Olivier CAILLEUX (Trésorier) ; Antoine CARTEYRON (Trésorier adjoint). Autres membres : Denis BARO, Florian FOSSAT, Dominique FURLAN, Edouard le GRIX de la SALLE, Laurence IMPERIALE, Marc MEDEVILLE, Vincent PAILHET, Agnès PERSON, Armand SCHUSTER de BALLWIL, Céline WLOSTOWICER. Liste du personnel en PDF : https://pro.planete-bordeaux.fr/wp-content/uploads/Organigramme-2025.pdf
(Données nominatives publiques : pour les maquettes, préférer des noms/rôles génériques ou valider avec le client.)

**Délégués de secteur** [site] : élus pour 3 ans lors des réunions de secteur ; relais des adhérents, interlocuteurs privilégiés du Service Adhérents, relais climatiques/sanitaires. Liste officielle 2025 : https://pro.planete-bordeaux.fr/wp-content/uploads/Liste-des-delegues-2025-1.pdf. AG du 13 mars 2026 : « 164 délégués ». Réunions de secteur annuelles (Gauriaguet, Pujols, Saint-Brice… en juillet).

**Confrérie** [site] : « Ordre des Vignerons des Bordeaux et Bordeaux Supérieur », 30 ans célébrés le samedi 20 juin 2026 à Planète Bordeaux (journée médiévale gratuite, rencontre des confréries bachiques, banquet médiéval et soirée dansante 75 € tout compris, billetterie Billetweb). Page : https://www.planete-bordeaux.fr/30-ans-de-lordre-des-vignerons-des-bordeaux-et-bordeaux-superieur. Contact : confrerie@planete-bordeaux.fr, 05 57 97 19 20. **Aucune page de présentation dédiée** sur les sites.

**Publications** [site]
- **L'Info des Bordeaux** (lettre hebdomadaire pro, ~1 numéro/semaine, N°42 du 15 oct. 2026) : archives par année https://pro.planete-bordeaux.fr/actus/bordeaux-info/linfo-des-bordeaux-2026 (et -2025, -2024, -2023). Rubriques type : Adhérents, Promo France, Promo Export, La Cave des Bordeaux, Service Capsules, Le GDON communique, Le CIVB communique, Aides. Plus des « Info spéciale » (ex. 4 sept. 2026 enrichissement). Inscription : par e-mail à com@planete-bordeaux.pro. Désinscription : mailto com@planete-bordeaux.fr.
- **Rapports d'activité** : 2025 (AG du 13 mars 2026) https://pro.planete-bordeaux.fr/news-pro/le-rapport-dactivite-2025 → PDF https://pro.planete-bordeaux.fr/wp-content/uploads/rapport-final-V2.pdf ; 2024, 2022, 2021 également en ligne.
- **Bordeaux CLARET** (kit presse) : https://pro.planete-bordeaux.fr/news-pro/bordeaux-claret — dossiers de presse FR/EN, charte graphique (CHARTE-GRAPHIQUE_Bordeaux-Claret_Fev-2026.pdf), blocs-marque FR/EN, photos Emma Tournier « Evin compatibles » (France) vs « Non Evin compatibles, réservées à l'international ».
- Kit communication Bordeaux Supérieur (zip) sur l'accueil pro.

**Documents (Règlements et formulaires)** — https://pro.planete-bordeaux.fr/services/reglement-et-formulaires/reglement-et-formulaires [site]
- Cahiers des charges : AOC Bordeaux (CDC-Bordeaux-2026-05-21_compressed.pdf), AOC Bordeaux Supérieur (CDC-Bordeaux-superieur-2026-06-11-1.pdf), AOC Crémant de Bordeaux (CDC-Cremant-de-Bordeaux-2026-06-10-1.pdf), IG Fine Bordeaux (CDC-Fine-Bordeaux-2025-04-17-3.pdf).
- Plans d'inspection : Crémant (PI-Cremant-C7-1.pdf), Fine Bordeaux (PI-Fine-Bordeaux-1.pdf) ; DCC AOC viticoles ; DCS Bordeaux (v4 2026-04-21) et Bordeaux Supérieur (v2 2025-08-26) ; listes des défauts.
- Conditions de production 2026 ; nouveaux cépages (liste + FAQ + conditions).
- Dossier d'identification (déclaration, notice, plan général de cave), cessation d'activité, modification d'identification.
- 10 registres (manipulations, entrée vendanges, enrichissement, sous-produits, acidification, conditionnement, copeaux, coupage, parcelles à manquants, liasse VSI).
- Déclarations : affectation parcellaire (**lien erroné vers « P2-COM-Ligne-éditoriale-le-Flash.pdf »**), renonciation, déclassement, repli ; Crémant : intention de production, carnet de pressurage.
- Boîte à outils (7 calculateurs Excel) : IFT, chaptalisation, coupage, capacité de cuverie, densité, montants de revendication 2025, taux de pieds morts.
Tous les fichiers sont sous https://pro.planete-bordeaux.fr/wp-content/uploads/…

**Liens vers sites institutionnels** : peu présents. Cités : CIVB (promotion, PLV), INAO (historique), Douanes (apurement DAE, CRD), GDON (www.gdon-bordeaux.fr), FranceAgriMer (aides, via newsletter). Partenaires (page www) : Agence Fleurie, Agenda du vin, Aquitaine Tourisme, Bordeaux River Cruise, Bordeaux Wine Trip, Brasserie Bordelaise, Cabanes de la Romaningue, Citron Pressé, CIVB, École du Vin de Bordeaux, Geovina, Gironde Tourisme, Gîtes de France Gironde, LA International Wine Competition, Maison des Vins, MFR de Vayres, Office de tourisme de Bordeaux, OT de l'Entre-deux-Mers, Sakura, UBB, Vin et Société, Vinogusto.

**GDON des Bordeaux** [site] : Groupement de Défense contre les Organismes Nuisibles, créé en 2011 ; lutte collective contre la flavescence dorée (maladie de quarantaine, lutte obligatoire) ; regroupe les ODG Bordeaux et Bordeaux Supérieur, Blaye Côtes de Bordeaux, Cadillac Côtes de Bordeaux, Sainte-Foy Bordeaux, Fronsac, Entre-deux-Mers, Premières Côtes de Bordeaux et Cadillac, Loupiac et Sainte-Croix-du-Mont, Côtes de Bordeaux Saint-Macaire ; 70 000 ha / 350 communes ; prospection ~10 %/an ; contamination divisée par 2 entre 2012 (26 000 ceps) et 2014 (12 000) ; piégeage (1 837 pièges en 2026) ; « Flavescence Info » par e-mail mai-septembre. Animatrice : Sophie Bentejac. Contact newsletter : gdon@gdon-bordeaux.fr, 05 56 85 96 02. Documents : arrêté ministériel du 19/12/2013, arrêté préfectoral du 30/05/2016, plaquette bio, produits homologués, arrêté phyto/personnes vulnérables ; procédure et fiche de relevé des vignes en friche (à renvoyer à technique@planete-bordeaux.fr). Site : https://www.gdon-bordeaux.fr/

### 2.2 La Cave des Bordeaux

- **Nom** : « La Cave des Bordeaux » (ancien nom « Cave des 1001 Châteaux », encore présent dans l'en-tête www et sur l'anglais). Exploitée par l'**EURL Cave des Bordeaux**. Logo rouge « LA CAVE DES BORDEAUX — Rouge · Blanc · Rosé · Crémant ».
- **Adresse** : 1 route de Pasquina, 33750 Beychac-et-Caillau (RN 89, sortie 5).
- **Horaires** : toute l'année, du lundi au vendredi, 10h-12h30 et 14h-18h30 ; fermée samedis, dimanches et jours fériés. Fermetures ponctuelles (inventaire 29-30 sept. 2026 ; fermeture à 17h30 certains jours ; fêtes de fin d'année). Ouvertures exceptionnelles lors d'événements (vernissage, 30 ans de l'Ordre, marché de Noël).
- **Téléphone** : 05 57 97 19 35 (page Contact www) **ou** 05 57 97 19 38 (page Contact pro « visite et cave », responsable de cave) [à confirmer]. E-mail : accueil@planete-bordeaux.pro.
- **Offre** : vins des opérateurs AOC Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux et IG Fine Bordeaux, « au prix producteur / prix propriété » ; épicerie fine (produits locaux, ex. sel de vin, vinaigre, miel, pâtés) ; matériel (verrerie, sommellerie) ; coffrets et paniers cadeaux (ex. coffret monocépages 28,40 €, coffret Fête des pères Fine de Bordeaux 55,50 €, coffret Pâques 21,50 €, kit supporter Coupe du Monde 25,70 €) ; « Le mot de la cave », « Le coup de cœur du caviste ».
- **Nombre de références** : « plus de 600 » (page Cave, Gironde Tourisme, newsletters 2025-2026) ; « 500 » (page Contact) ; « 700 en 2024 » (règlement intérieur) [à harmoniser — retenir « plus de 600 »].
- **Chiffres** : 2024 : 700 références, 22 000 articles vendus, 210 k€ de CA, 3 500 clients, panier moyen 57 € (règlement). 2025 : 20 000 bouteilles, 200 k€ de CA, panier moyen 66 € TTC (newsletter pro 2026).
- **Services** :
  - Dégustation **gratuite** ouverte à tous (slider : « Prix producteur — Dégustation gratuite ») ; dégustations gratuites thématiques (ex. tout janvier 2026). Fiche OT Libournais : visite-dégustation gratuite individuelle et groupe, dégustation payante pour groupes, 3 vins au choix, 90 min ; dégustations thématiques sur RDV : « Vins-Fromages », « Vins-Macarons », « La Gamme » (7 vins), « Vins-Chocolats » ; cours de cuisine avec accords mets-vins pour groupes [ext.].
  - Initiation à la dégustation, ateliers accords mets et vins, « parcours sensoriel », épicerie fine (page Cave).
  - Conseils de cavistes (Raphaël, responsable ; Philippe, caviste).
  - **Fidélité** : aucun programme décrit sur le site ; seule trace : « la conversion de points » mentionnée dans l'avis de fermeture à 17h30 → un système de points existe [à préciser avec le client : nom, règles].
  - **Devis mariage / événements** : rien sur le site ; Gironde Tourisme et OT Libournais citent « accords mets et vins pour vos événements » [ext.]. [à construire avec le client]
  - Pas de vente en ligne (« Il n'y a pas de vente en e-commerce », règlement oct. 2025) ; cave itinérante lors des opérations de promotion (Tournée des Bordeaux).
- **Accès pro « mettre son vin à la Cave »** : règlement intérieur (octobre 2025) https://pro.planete-bordeaux.fr/wp-content/uploads/La-CAVE-des-Bordeaux-_-Nouveau-reglement-interieur_Octobre-2025-1.pdf ; formulaire d'intérêt https://forms.gle/3q8JQ3eVXK3Nke8D9 (diffusé dans L'Info des Bordeaux N°13-2026 et N°49-2025). Points clés :
  - Dépôt-vente ouvert à tout opérateur AOC Bordeaux, Bordeaux Supérieur, Crémant, IG Fine Bordeaux ; casier attribué gratuitement.
  - Stock vente : 36 bouteilles par référence à la première commande + réassort sous 15 jours ; dotation promotion annuelle de 36 bouteilles par référence (épicerie : +10 %).
  - PVC fixé par l'opérateur (prix propriété TTC) ; marge avant possible jusqu'à 20 % du PVC selon le lieu ; +1 € en cave itinérante.
  - **Commission de 30 % sur les ventes TTC** ; inventaires en mars et septembre, paiement par virement dans le mois suivant le décompte-facture.
  - Retrait libre avec préavis de 7 jours ; reprise des invendus avant le 9 janvier ou don caritatif ; promotions max -20 % ou 1 bouteille offerte pour 6, prises sur la marge de la cave.
  - Conditions : signer le formulaire, être à jour des cotisations, proposer le tarif propriété, fournir un RIB. Livraisons L-V 10h-12h30 / 14h-18h.
  - Millésimes autorisés 2025-2026 : Bordeaux blanc 2024-2025 ; blanc barrique 2022-2025 ; rosé 2025 ; clairet 2024-2025 ; claret 2024-2025 ; Bordeaux rouge 2022-2025 ; Bordeaux Supérieur rouge 2020-2024 ; Bordeaux Supérieur blanc 2023-2025 ; Crémant 2021-2024 (si millésimé).

### 2.3 Location de salles

**Sur le site actuel** : une seule mention, page Contact www : « Un service de location de salles pour vos évènements, professionnels et particuliers » ; réservation via les bureaux administratifs du Syndicat (accueil, location de salles), L-V 9h-12h30 / 14h-17h30, tél. 05 57 97 19 20. Aucune page, aucun nom de salle, aucune capacité, aucun tarif. La commune (beychac-caillau.fr) écrit « location de salles pour les professionnels ».

**Trouvé ailleurs** [ext.] — fiche « La Cave des Bordeaux – Planète Bordeaux », Office de Tourisme du Libournais (données issues de la base touristique régionale), https://www.tourisme-libournais.com/degustations/planete-bordeaux/ :

| Salle | Capacité | Surface |
|---|---|---|
| Salle Merlot | 100 places | 217 m² |
| Salle Sauvignon | 80 places | 92 m² |
| Salle Cabernet | 60 places | 76 m² |
| Salle Marinier | 60 places | 76 m² |
| Salle de dégustation | 40 places | 120 m² |

Accueil de groupes de 10 à 100 personnes ; parking autocars. Configuration (théâtre, classe, banquet, cocktail) non précisée. Remarque : « Marinier » est le nom d'un cépage (Merlot × Cabernet-Sauvignon) récemment autorisé, cohérent avec la série de noms de cépages.

**Équipements cités** [ext.] : Gironde Tourisme (fiche dégustation) : accès Internet/Wi-Fi, écran mural, traiteur local, scène, sonorisation, tables et chaises, vidéoprojecteur ; salle de projection et salles de réunion ; parking autocars. Gralon (ancien) : salle de projection et salle de réunion équipée.

**Historique** [ext., archive web 2002 de maisondesbordeaux.com] : « Espace réception » de la Maison des Bordeaux, salles modulables jusqu'à 400 personnes pour réunions, séminaires, conférences, cocktails, présentations, rencontres presse. Capacité actuelle maximale annoncée par l'OT : 100 personnes.

**Tarifs** : aucun tarif publié trouvé (ni site, ni annuaires ABC Salles / 1001 Salles, qui ne référencent pas Planète Bordeaux). [à demander au client : tarifs ½ journée / journée, prestations traiteur, configurations, photos des salles]

### 2.4 Service capsules

- **Ce qui est vendu** [site + catalogue PDF avril 2024 https://pro.planete-bordeaux.fr/wp-content/uploads/Catalogue-Capsules-Beychac-V2024-2.pdf] :
  - Capsules complexe lourd : gamme unie (8 coloris : mis en bouteille au château, argent mat, noir mat, rouge vif, blanc mat, doré 2 filets noirs, bleu marine, crème), gamme « Logo Bordeaux » (10 coloris, logo or/noir/cuivre, écusson), gamme « ton sur ton » (11 coloris) — Ø 29,25/29,3 mm, jupe 55 mm ; formats 37,5 cl, 50 cl, 75 cl, 150 cl ; timbre vert (toutes AOC de Gironde), timbre lie-de-vin (AOC de Gironde, IGP, vins de pays, vins de France) ou neutre.
  - Capsules aluminium embouti (6 coloris), PVC thermorétractables (3), capsules à vis (sur commande, neutre ou CRD, personnalisables), capsules personnalisées (conseil habillage).
  - Vignettes CRD : stock permanent 75 cl, 3 L, 5 L, 10 L, 15 L, 20 L, 22 L, 30 L, 32 L lie-de-vin ; autres centilisations et timbres verts sur commande (minimum 500, délai ~10 jours).
  - Également : BIB, pions fiscaux, timbres de garantie anti-contrefaçon, WIT (Wine In Tube) (pages Services / Rôles & Missions).
- **Horaires** (« Magasin ») : lundi-jeudi 8h30-12h et 14h-16h30 ; vendredi 8h30-12h ; fermé jours fériés ; fermetures inventaire annoncées dans « Actualités » (ex. 31 mars 2026, 30 sept.-1er oct. 2026).
- **Conditions** : depuis le 1er janvier 2026, nouveau logiciel (exigences des Douanes) : **n° d'accises (ou d'agrément) obligatoire pour tout achat de CRD**, sinon pas de délivrance de marchandise fiscalisée ; achats de CRD en droits suspendus : **apurement du DAE** sur le site des Douanes (procédure PDF https://pro.planete-bordeaux.fr/wp-content/uploads/Apurer-un-DAE_Mars-2026.pdf) ; formulaire de mise à jour des données clients (Google Forms https://forms.gle/6PpjTNHTr5XabnjP6) ; échantillons sur demande. Pas de tarifs publiés.
- **Contact** : 05 57 97 19 33 · capsules@planete-bordeaux.fr (et capsules@planete-bordeaux.pro) · 1 route de Pasquina.

---

## 3. Coordonnées, accès, réseaux sociaux

- **Adresse** : Planète Bordeaux — Syndicat des AOC Bordeaux et Bordeaux Supérieur, 1 route de Pasquina, 33750 Beychac-et-Caillau. Variante utilisée sur le site : « RN 89 – sortie 5 – 33750 Beychac et Caillau ».
- **Accès** : RN 89 (Bordeaux → Libourne), **sortie 5** ; « à 20 minutes de Bordeaux, au cœur du vignoble bordelais et aux portes de l'Entre-Deux-Mers » ; parking voitures et autocars. Google Maps : https://goo.gl/maps/nCjdEwTx8dC2
- **Téléphones** : accueil Syndicat 05 57 97 19 20 (affiché « 33 (0)5 57 97 19 20 » sur le pro, format à corriger en +33 5…) ; Cave 05 57 97 19 35 ou 19 38 [à confirmer] ; capsules 05 57 97 19 33 ; technique 05 57 97 38 10 ; adhérents 05 57 97 19 28 ; communication 05 57 97 19 27 ; fax 05 56 72 81 02.
- **E-mails** : contact@planete-bordeaux.pro (Syndicat), accueil@planete-bordeaux.pro (visite et cave), com@planete-bordeaux.fr, + adresses de service.
- **Horaires** :
  - Cave (tout public) : L-V 10h-12h30 / 14h-18h30.
  - Bureaux du Syndicat (accueil, location de salles, services pro) : L-V 9h-12h30 / 14h-17h30.
  - Service capsules : L-J 8h30-12h / 14h-16h30 ; V 8h30-12h.
  - Fermé samedis, dimanches, jours fériés.
- **Réseaux sociaux** (liens du footer) : Facebook https://www.facebook.com/planetebordeaux/ · X/Twitter https://twitter.com/planetebordeaux · Instagram https://www.instagram.com/planeteBordeaux/ · Pinterest https://fr.pinterest.com/planetebordeaux/ . Non lié mais existant : LinkedIn https://fr.linkedin.com/company/planète-bordeaux [ext.].
- Distinctions citées par des tiers : Best Of Wine Tourism 2008 (Or « Découverte et innovation ») [ext.].

---

## 4. Actualités récentes et événements

Les actualités www **n'affichent pas de date**. Dates ci-dessous déduites du contenu ou des métadonnées.

**Actualités / e-mailings récents (grand public)**
1. « Octobre — Le mot de La Cave des Bordeaux » (publié 24 sept. 2026, modifié 9 oct.) — coffret 3 monocépages, coup de cœur Château Lajarre « L'Amphore » 2023. https://www.planete-bordeaux.fr/octobre-le-mot-de-la-cave-des-bordeaux
2. « Fermeture exceptionnelle de La Cave des Bordeaux 29 et 30 septembre 2026 » (inventaire). https://www.planete-bordeaux.fr/fermeture-exceptionnelle-de-la-cave-des-bordeaux-29-et-30-septembre-2026
3. « La Cave des Bordeaux soutient la Coupe du Monde de football 2026 » (juin 2026, kit supporter 25,70 €). https://www.planete-bordeaux.fr/speciale-coupe-du-monde-2026
4. « 30 ans de l'Ordre des Vignerons des Bordeaux et Bordeaux Supérieur » (événement du 20 juin 2026). https://www.planete-bordeaux.fr/30-ans-de-lordre-des-vignerons-des-bordeaux-et-bordeaux-superieur
5. « Vernissage de l'artiste Alban Saro » (vendredi 29 mai 2026, 19h). https://www.planete-bordeaux.fr/vernissage-de-lartiste-alban-saro
6. « Bordeaux CLARET — le nouvel apéro set » (publié 7 février 2026). https://www.planete-bordeaux.fr/actualites/bordeaux-claret

**Actualités officielles listées sur /actualites** (les plus récentes) : Bordeaux CLARET (2026) ; Le Marché de Noël des Bordeaux 2025 (13-14 déc. 2025 : 30+ producteurs et artisans, ateliers œnologiques, shows culinaires, cirque, blind test) ; La guinguette des Bordeaux 2025 (5-6 juillet 2025) ; La tournée des Bordeaux de l'été 2025 (14 juillet-9 août 2025, Montalivet, Hourtin, Biscarrosse, Lacanau — **la page reprend le calendrier 2024**, à corriger) ; Le Marché de Noël des Bordeaux 2024.

**Actualités pro (site pro)** : Le rapport d'activité 2025 (AG du 13 mars 2026) ; Bordeaux CLARET (7 févr. 2026, kit presse) ; puis rien de récent (2022). L'actualité pro réelle vit dans L'Info des Bordeaux (N°42, 15 oct. 2026 : permanence juridique 20 nov. 2026 ; match UBB – Aviron Bayonnais 31 oct. 2026 ; présélection Sélection des Bordeaux 2026 le 6 nov. ; Clairet 2025 « Les 5 du Vin » ; commande groupée PLV CIVB jusqu'au 26 oct. ; fonds d'urgence CASI jusqu'au 21 oct.).

**Agenda** : https://www.planete-bordeaux.fr/agenda vide ; https://pro.planete-bordeaux.fr/agenda redirige vers l'accueil ; derniers événements saisis en 2022. Événements récurrents identifiables (à structurer dans la refonte) : Marché de Noël des Bordeaux (mi-décembre), Guinguette des Bordeaux (début juillet), Tournée des Bordeaux de l'été (juillet-août, littoral), Sélection des Bordeaux (présélections/finale), réunions de secteur (juillet), Assemblée générale (mars), permanences juridiques, vernissages/expositions, journées de confrérie.

---

## 5. Newsletter, mentions légales, Loi Evin, âge, cookies

**Newsletter grand public / footer (les 2 sites)** : plugin maison « planete-newsletter » (WordPress), un seul champ « Votre e-mail » + bouton, message de double opt-in (« Vous allez recevoir un email pour confirmer votre inscription »). Pas de case de consentement ni de lien vers la politique de confidentialité à côté du champ. Les e-mailings de la Cave (« Newsletter Flash – Planète Bordeaux ») sont publiés en pages WordPress sur www. Formulaire de contact (plugin Formidable) avec case « recevoir notre lettre d'information » Oui/Non et case RGPD.

**Newsletter pro « L'Info des Bordeaux »** : hebdomadaire, archivée en type de contenu « newsletter » ; inscription par e-mail à com@planete-bordeaux.pro ; désinscription par mailto ; des liens de suivi Brevo (sp1-brevo.net) apparaissent dans plusieurs archives → envoi probable via **Brevo** [à confirmer].

**Mentions légales** (https://www.planete-bordeaux.fr/mentions-legales, https://pro.planete-bordeaux.fr/mentions-legales) : éditeur Syndicat Viticole Régional des AOC Bordeaux et Bordeaux Supérieur, RN 89 sortie 5, 33750 Beychac-et-Caillau, 05 57 97 19 20 ; directeur de la publication Stéphane Gabard, Président ; conception Citron Pressé (Bordeaux) ; développement Agence AND (Bordeaux) ; hébergement OVH via Agence Fleurie (Royan). Points à mettre à jour : mention « en cours de déclaration CNIL » et loi de 1978 (pré-RGPD), pas de SIRET/RNA, ni de contact DPO, ni de forme juridique ; page Cookies générique sans liste des traceurs réels.

**Bandeau Loi Evin actuel** (footer des 2 sites, texte HTML) : « L'abus d'alcool est dangereux pour la santé. A consommer avec modération. » (« A » sans accent). Dans les e-mailings : « L'ABUS D'ALCOOL EST DANGEREUX POUR LA SANTE. A CONSOMMER AVEC MODERATION » (sans accents).

**Pop-up d'âge** : **aucun**, ni sur www ni sur pro (vérifié au navigateur).

**Cookies / traceurs** (constat technique) :
- www : **aucun bandeau de consentement** ; Google Analytics (G-4DQQJDKGVB + ancien UA-613646-23) et **2 pixels Meta** (793337291105839, 2342795089365481) déposent `_ga`, `_gid`, `_gat`, `_fbp` dès l'arrivée → non conforme aux lignes directrices CNIL.
- pro : bandeau **CookieYes** (« Personnaliser / Tout rejeter / Accepter tout ») ; GA G-NNVPDQ77GV + UA-613646-74.

---

## 6. Images principales du site (URL, sujet) — liste seulement, rien téléchargé

Les fichiers WordPress existent souvent en taille originale : retirer le suffixe `-LARGEURxHAUTEUR` (ex. `-800x390`) pour obtenir l'original (probable, non vérifié).

**Sliders d'accueil (actuels)**
- https://www.planete-bordeaux.fr/wp-content/uploads/20261028_GPV2-La-Cave-des-Bordeaux-1920x800.jpg — Bandeau automne « La CAVE des Bordeaux — vins, épicerie fine — Prix producteur, dégustation gratuite » (feuilles d'automne)
- https://www.planete-bordeaux.fr/wp-content/uploads/20261028_Mobile-La-Cave-des-Bordeaux.jpg — même visuel, mobile
- https://pro.planete-bordeaux.fr/wp-content/uploads/20261028_V4-La-Cave-des-Bordeaux.jpg — même visuel, version pro
- https://www.planete-bordeaux.fr/wp-content/uploads/Slide-accueil-Bordeaux-Claret-1-1920x800.png — Campagne Bordeaux CLARET (desktop) ; mobile : …/Accueil-slide-Bordeaux-CLARET.png
- https://www.planete-bordeaux.fr/wp-content/uploads/accueil-slide-cave-LD-1-1920x800.png — La Cave des Bordeaux (desktop) ; mobile : …/Accueil-slide-cave-mobile-LD-1.png
- https://pro.planete-bordeaux.fr/wp-content/uploads/Slide-Bordeaux-claret_pro-1-1920x645.png — Claret, version pro
- https://pro.planete-bordeaux.fr/wp-content/uploads/Rapport-dactivite-Site_2025-1920x645.png — Rapport d'activité 2025 (mobile : …/Rapport-dactivite-mobile_2025.png)
- https://pro.planete-bordeaux.fr/wp-content/uploads/bienvenue3.png — Affiche « Bienvenue sur la planète Bordeaux », bouteille rouge (kit campagne Bordeaux Supérieur)

**Cave**
- https://www.planete-bordeaux.fr/wp-content/uploads/2026_IMG_9457-450x580.jpg — Photo intérieur Cave 2026
- https://www.planete-bordeaux.fr/wp-content/uploads/IMG_3345-2026-450x580.jpeg, …/IMG_3346-2026-450x580.jpeg, …/IMG_3349-2026-450x580.jpeg — Photos Cave 2026 (rayonnages, épicerie)
- https://www.planete-bordeaux.fr/wp-content/uploads/Slider-cave-generique-scaled.png — Bandeau générique Cave (e-mailings)
- https://www.planete-bordeaux.fr/wp-content/uploads/Logo-la-Cave-des-Bordeaux-V2-300x191.png — Logo La Cave des Bordeaux
- https://www.planete-bordeaux.fr/wp-content/uploads/cave-en-ligne-327x335.png — Vignette « Voir la cave » (accueil)
- https://www.planete-bordeaux.fr/wp-content/uploads/Cave-1001-chateaux-1-bis.png — Ancien visuel « Cave des 1001 châteaux »
- https://www.planete-bordeaux.fr/wp-content/uploads/amphore.jpg — Vin en amphore (coup de cœur octobre 2026)
- https://www.planete-bordeaux.fr/wp-content/uploads/Fete-des-peres_-21-06-26-scaled.png, …/fine-e1780914418622.jpeg — Coffret Fête des pères / Fine de Bordeaux
- https://www.planete-bordeaux.fr/wp-content/uploads/Bandeau-cave-CDM.png — Bandeau Coupe du Monde 2026
- https://www.planete-bordeaux.fr/wp-content/uploads/banquet-e1780317546433.png — Banquet médiéval, 30 ans de l'Ordre des Vignerons (Confrérie)

**Appellations / vins (affiches 2025)**
- https://www.planete-bordeaux.fr/wp-content/uploads/Affiche-Rouges_FINALE_Dec-2025.jpg — « Nos 2 vins rouges traditionnels »
- https://www.planete-bordeaux.fr/wp-content/uploads/Affiche-A4-CLARET.png — Bordeaux CLARET
- https://www.planete-bordeaux.fr/wp-content/uploads/Affiche-Blancs_FINALE_Dec-2025.jpg — « Nos 3 vins blancs »
- https://www.planete-bordeaux.fr/wp-content/uploads/Affiche-Rose_FINALE_Dec-2025.png — « Nos 2 vins rosés »
- https://www.planete-bordeaux.fr/wp-content/uploads/Affiche-Cremants_FINALE_Dec-2025.jpg — « Nos 2 Crémants de Bordeaux »
- https://www.planete-bordeaux.fr/wp-content/uploads/fine-bordeaux.jpg — IG Fine Bordeaux
- https://www.planete-bordeaux.fr/wp-content/uploads/carte.png — Carte de l'aire d'appellation
- https://www.planete-bordeaux.fr/wp-content/uploads/Bandeau-Bordeaux-Claret-scaled.png — Bandeau Claret
- Kit Claret (pro) : https://pro.planete-bordeaux.fr/wp-content/uploads/Bordeaux-CLARET-2.png ; …/Bloc-marque-Bordeaux-Claret-FR.png ; …/Bloc-marque-Bordeaux-Claret-GB.png
- Photos Claret / Vins de Bordeaux, crédit Emma Tournier (miniatures 150x150, originales probablement sans suffixe) : https://pro.planete-bordeaux.fr/wp-content/uploads/VinsdeBordeaux-Shooting2026-EmmaTournier-11_LD-150x150.jpg, …-19-150x150.jpg, …-23_LD-150x150.jpg, …-40_LD-150x150.jpg, …-41_LD-150x150.jpg, …-42-150x150.jpg ; https://pro.planete-bordeaux.fr/wp-content/uploads/Shootingn°2-CIVB-EmmaTournier-29-150x150.jpg, …-52-150x150.jpg, …-109-150x150.jpg (attention : une partie est « non Evin compatible, réservée à l'international »)

**Tuiles thématiques (accueil www)**
- https://www.planete-bordeaux.fr/wp-content/uploads/cepage-bordeaux-superieur-3.png — Cépages
- https://www.planete-bordeaux.fr/wp-content/uploads/millesimes-bordeaux-superieur.png — Millésimes
- https://www.planete-bordeaux.fr/wp-content/uploads/accords-mets-vin-bordeaux-superieur-1.png — Accords mets & vins
- https://www.planete-bordeaux.fr/wp-content/uploads/vie-vignerons-bordeaux-superieur.png — Vies de vignerons

**Événements**
- https://www.planete-bordeaux.fr/wp-content/uploads/Flyer-Le-Marche-de-Noel-des-Bordeaux-2025_Recto-800x390.png (+ …_Verso-2.png) — Marché de Noël 2025
- https://www.planete-bordeaux.fr/wp-content/uploads/Bandeau-net-800x390.png — Guinguette des Bordeaux
- https://www.planete-bordeaux.fr/wp-content/uploads/Tournee-des-BDX-1-e1721894919210-800x390.png — Tournée des Bordeaux de l'été
- https://www.planete-bordeaux.fr/wp-content/uploads/Slider-mobile-2-e1732282149238-798x390.png — Marché de Noël 2024
- https://www.planete-bordeaux.fr/wp-content/uploads/Selection-In-2023-copie-800x390.jpg — Sélection « In » 2023
- https://pro.planete-bordeaux.fr/wp-content/uploads/visuel-selection-des-Bordeaux-2-300x300.jpg — Sélection des Bordeaux

**Histoire (frise)**
- https://www.planete-bordeaux.fr/wp-content/uploads/1936.jpg, …/1967.jpg, …/1998.jpg (légende 1979), …/Crémant.jpg (1990), …/Photo_Planete_1998.jpg (bâtiment Planète Bordeaux 1998), …/fine-bordeaux.jpg (2014)

**Site pro (services, bandeaux)**
- https://pro.planete-bordeaux.fr/wp-content/uploads/service-capsule-265x200.jpg — Service capsules
- https://pro.planete-bordeaux.fr/wp-content/uploads/Capsule-e1703147569907.jpg — Capsules (bandeau)
- https://pro.planete-bordeaux.fr/wp-content/uploads/Catalogue-Capsules-Beychac-V2024-Copie-scaled.jpg — Couverture catalogue capsules
- https://pro.planete-bordeaux.fr/wp-content/uploads/service-reglements-265x200.jpg — Règlements et formulaires
- https://pro.planete-bordeaux.fr/wp-content/uploads/service-gdon-265x200.jpg — GDON
- https://pro.planete-bordeaux.fr/wp-content/uploads/Mock-up-GDON-web-1024x578.png — Mockup du site GDON
- https://pro.planete-bordeaux.fr/wp-content/uploads/symptomes-cepages-rouges-1-300x225.jpg (+ -2, blancs-1, blancs-2) — Symptômes flavescence dorée
- https://pro.planete-bordeaux.fr/wp-content/uploads/service-boite-a-outils-265x200.jpg — Boîte à outils
- Bandeaux de rubrique 800x270 : …/presentation-planete-bordeaux-1-800x270.png, …/reglements-formulaires-planete-bordeaux-800x270.png, …/documents-telecharger-planete-bordeaux-800x270.png, …/outils-planete-bordeaux-800x270.png, …/chiffres-cles-planete-bordeaux-800x270.png, …/contact-planete-bordeaux-800x270.png, …/symptomes-planete-bordeaux-800x270.png, …/procedure-suivi-vigne-planete-bordeaux-800x270.png
- Chiffres-clés (pictos) : https://pro.planete-bordeaux.fr/wp-content/uploads/001-chiffre-vignoble-bordelais.jpg … 007-chiffre-maisons-negoce.jpg
- https://pro.planete-bordeaux.fr/wp-content/uploads/IDB.png — Vignette « L'Info des Bordeaux »
- https://pro.planete-bordeaux.fr/wp-content/uploads/Photo-Stephane-GABARD-NB-3-800x390.jpg — Portrait du Président (N&B)

**Identité / logos**
- https://www.planete-bordeaux.fr/wp-content/themes/planete-bordeaux/images/logo-planete-bordeaux.svg — Logo « B » + BORDEAUX / Bordeaux Supérieur
- https://pro.planete-bordeaux.fr/wp-content/themes/planete-bordeaux/images/logo-planete-bordeaux-pro.svg — Logo version pro
- Fonds décoratifs CSS : …/uploads/actualites-bordeaux-superieur.png, agenda-bordeaux-superieur.png, contact-bordeaux-superieur.png, histoire-bordeaux-superieur.png, appelations-bordeaux-superieur-1.png, partenaires-bordeaux-superieur.png
- 23 logos partenaires sur https://www.planete-bordeaux.fr/syndicat/partenaires

Identité constatée (PDF 2024-2025) : logo « B » calligraphié avec grappe de points (beige, jaune, rouge, rose), typo bâton capitale « BORDEAUX », titrages manuscrits/brush, couleurs dominantes rouge Cave, beige doré, noir.

---

## 7. Obligations légales en France pour un site qui parle de vin

### 7.1 Message sanitaire (Loi Evin)

**Texte** : article L3323-4 du Code de la santé publique (version en vigueur depuis le 1er juillet 2016, ordonnance n° 2016-301). Toute publicité en faveur de boissons alcooliques doit être assortie d'un message de caractère sanitaire « précisant que l'abus d'alcool est dangereux pour la santé ». Exceptions : circulaires commerciales destinées aux professionnels ou publications qui leur sont réservées, et affichettes, tarifs, menus ou objets à l'intérieur des lieux de vente spécialisés. Le même article limite le contenu de la publicité à des éléments objectifs : degré, origine, dénomination, composition, producteur, mode d'élaboration, modalités de vente, mode de consommation, terroir, distinctions, appellations/IG, couleur et caractéristiques olfactives et gustatives.

**Formulation recommandée** (formule d'usage, reprise par la Recommandation Alcool de l'ARPP, art. 3.3.4) :
> **L'abus d'alcool est dangereux pour la santé, à consommer avec modération.**

- Forme courte admise si le support l'impose : « L'abus d'alcool est dangereux pour la santé. » (la partie imposée par la loi).
- Audio/radio (ARPP 3.3.5) : « Pour votre santé, attention à l'abus d'alcool. »
- Corriger l'actuel « A consommer » en « **À** consommer », et les versions sans accents des e-mailings.

**Règles de lisibilité** (ARPP, Recommandation Alcool, art. 3.3 ; règles professionnelles, la loi n'en fixe pas pour le web) :
- message clairement lisible et visible, **exclusivement à l'horizontale** (3.3.1) ;
- caractères **gras**, en **contraste** avec le fond ; aucune lettre plus petite que 1/100e de la somme hauteur + largeur de l'annonce, adaptable au format (3.3.2) ;
- décalé des bords d'au moins **deux fois la hauteur des lettres** (3.3.3).

**Application recommandée pour le web (bonne pratique Triaina, à valider)** : bandeau texte HTML (pas une image) présent sur toutes les pages, en pied de page et à proximité des contenus promotionnels (Cave, prix, coffrets, événements avec dégustation, e-mailings) ; police ≥ 14 px desktop / ≥ 12 px mobile, graisse bold, contraste ≥ 4,5:1 (WCAG AA), jamais tronqué ni masqué au survol ; présent aussi dans chaque e-mailing et sur les visuels promotionnels réutilisés sur les réseaux.

**Autres règles utiles pour les maquettes** :
- L3323-2 9° CSP (loi HPST 2009) : la publicité est autorisée sur les services de communication en ligne, sauf ceux principalement destinés à la jeunesse ou édités par des structures sportives, à condition qu'elle ne soit **ni intrusive ni interstitielle** (pas de pop-up promotionnel pour un vin).
- L3323-3-1 CSP (loi n° 2016-41) : les contenus relatifs à une région de production, un terroir, une AOC/IG, l'œnotourisme ou le patrimoine ne sont pas considérés comme de la publicité. Cela couvre la partie « Syndicat / appellations / histoire » (à faire valider juridiquement).
- ARPP : pas de représentation de consommateurs en train de boire (3.1.9) ; personnages limités à des fonctions professionnelles réelles (vigneron, caviste, sommelier) (3.1.1) ; pas d'association avec sport, réussite, séduction, conduite (1.5-1.7) ; pas de mineurs ni d'univers attractif pour eux (2.1-2.2). **Impact direct sur le choix des photos des maquettes** : privilégier vignes, chais, bouteilles, mains de vignerons, cavistes.
- Le règlement de la Cave rappelle lui-même ces obligations (Loi Evin, vente d'alcool, fiscalité, protection des consommateurs).

### 7.2 Mineurs et pop-up de vérification d'âge

- **Base légale** : L3342-1 CSP, vente et offre gratuite d'alcool aux mineurs interdites, et preuve de majorité exigible. La loi n'impose pas explicitement un pop-up d'âge sur un site d'information. L'**ARPP (art. 3.4.2)** demande, sur les sites de marques, une vérification de l'âge ou de la date de naissance, avec blocage si l'âge indiqué est inférieur à 18 ans. ARPP 2.3 : audience des services en ligne composée d'au moins 70 % d'adultes.
- **Recommandation** : un pop-up d'âge sur www (Cave, recettes, événements avec dégustation) ; facultatif sur pro (public professionnel), mais cohérent si gabarit commun.

**Bonnes pratiques de conception** :
1. **Format** : question « Avez-vous 18 ans ou plus ? » avec deux boutons de même poids « Oui, j'ai 18 ans ou plus » / « Non ». C'est la formule la plus simple et la plus accessible. La saisie de l'année (ou de la date) de naissance est plus dissuasive et répond mieux à la lettre de l'ARPP (« âge ou date de naissance »). Option intermédiaire : sélecteur d'année seul. Dans tous les cas, ne pas pré-remplir, ni pré-cocher.
2. **Refus** : si « Non » ou âge inférieur à 18 ans, bloquer l'accès avec un message neutre (« Vous devez avoir l'âge légal… ») et proposer un lien de prévention (ex. alcool-info-service.fr). Ne pas rediriger vers un site commercial.
3. **Données** : ne pas conserver la date de naissance. Mémoriser seulement « âge validé » (localStorage ou cookie technique, sans identifiant, durée courte : 30 jours ou la session). Le mentionner dans la politique cookies.
4. **Ordre** : afficher le pop-up d'âge **avant** le bandeau cookies, ou les fusionner en deux étapes. Aucun traceur non essentiel avant consentement (CNIL).
5. **Contenu du pop-up** : logo, question, boutons, message sanitaire « L'abus d'alcool est dangereux pour la santé, à consommer avec modération », lien mentions légales / confidentialité. Pas de visuel de consommation.
6. **Accessibilité (RGAA/WCAG)** : vraie modale (`role="dialog"`, `aria-modal="true"`, titre associé), focus piégé, navigation clavier, boutons explicites, contraste AA, non fermable par Échap ou clic extérieur sans réponse.
7. **SEO** : superposition (overlay) sur une page déjà rendue en HTML, pas de redirection ni de page interstitielle bloquante pour les robots. Ne pas cacher le contenu principal dans le DOM.
8. **International (EN)** : formuler « l'âge légal de consommation d'alcool dans votre pays de résidence » ou garder 18 ans pour la France.

### 7.3 Sources

- Article L3323-4 CSP (Légifrance) : https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049070860
- Recommandation Alcool ARPP : https://www.arpp.org/nous-consulter/regles/regles-de-deontologie/alcool/
- Réponse ministérielle sur « ni intrusive ni interstitielle » (L3323-2 9°) : https://questions.assemblee-nationale.fr/dyn/13/questions/QANR5L13QE60181.pdf
- Évolution de la réglementation (synthèse) : https://www.lagbd.org/%C3%89volution_de_la_r%C3%A9glementation_de_la_publicit%C3%A9_des_boissons_alcoolis%C3%A9es_(fr)
- Guide des débits de boissons, ministère de l'Intérieur (2018), rappel de l'interdiction de vente aux mineurs sur les sites de vente : https://mobile.interieur.gouv.fr/content/download/113867/910964/file/2018-12-Guide-des-Debits-de-Boissons.pdf
- Mention sanitaire (synthèse) : https://loievin.fr/mention-sanitaire-obligatoire-publicite-alcool/
- À vérifier sur Légifrance avant mise en ligne : textes en vigueur de L3323-2, L3323-3-1, L3342-1 et l'arrêté du 17 octobre 2016 (affiches mineurs).

---

## 8. Sources externes utilisées (activités)

- Office de Tourisme du Libournais (salles, capacités, surfaces, dégustations) : https://www.tourisme-libournais.com/degustations/planete-bordeaux/
- Gironde Tourisme : https://www.gironde-tourisme.com/en/degustation/planete-bordeaux/ et https://www.gironde-tourisme.com/en/patrimoine-culturel/planete-bordeaux-la-cave-des-bordeaux/
- Commune de Beychac-et-Caillau : https://www.beychac-caillau.fr/tourisme/planete-bordeaux/
- Gralon (fiche ancienne, tarifs de visite historiques) : https://www.gralon.net/tourisme/a-visiter/info-planete-bordeaux-beychac-et-caillau-22847.htm
- Archive web maisondesbordeaux.com (2002, « Espace réception » jusqu'à 400 personnes) : https://web.archive.org/web/20020515060347/http://www.maisondesbordeaux.com:80/location.htm

---

## 9. Points de vigilance pour la refonte (synthèse)

1. Liens d'en-tête pro morts ou détournés (bordeaux-rose.com, bx-bxsup.com, apero-bordeaux.fr) : à retirer tout de suite.
2. Aucune trace en ligne de la location de salles, de la fidélité ni des devis événementiels : contenus à produire avec le client (photos, tarifs, configurations).
3. Agenda vide, actualités pro bloquées en 2022, version EN figée en 2018, ≈ 300 pages résiduelles indexées (« test », « transactions », e-mailings) : plan de redirections 301 à prévoir.
4. Chiffres et numéros incohérents (500 / 600 / 700 références ; 19 35 / 19 38 ; .fr / .pro ; « 7 AOC » au footer).
5. Conformité : pas de bandeau cookies sur www alors que GA et Meta Pixel sont actifs ; pas de pop-up d'âge ; mentions légales pré-RGPD.
6. Le Syndicat (pro), la Cave, les salles et les capsules sont 4 publics différents, mais un seul « lieu » : la refonte peut unifier en un site avec un espace pro, ou garder 2 sites avec un en-tête commun.
