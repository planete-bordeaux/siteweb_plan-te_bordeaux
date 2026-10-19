# Brief — DA 39 et 40 : les premières pistes avec la vraie charte et les vrais contenus

Le client a partagé son Drive le 19 octobre 2026. On y trouve la charte officielle « BBS V2 janvier 2026 », les logos, les polices, les flyers Cave et salles, et 87 photos professionnelles. **Ces deux DA sont les premières à utiliser tout cela.** Elles doivent donner l'impression d'un vrai site, prêt à être construit.

## À lire d'abord
1. `kickoff/charte-bbs-2026-resume.md` : la charte, résumée pour le web. **Elle fait loi**, avant tout ce qui a été fait dans les pistes précédentes. Les pages de la charte, rendues en images, sont dans `/private/tmp/claude-501/-Users-l-l-Desktop-Triaina-Site-Web--Planete-Bordeaux/944a7cdd-7f8a-42ad-9488-bc092e26c193/scratchpad/charte/p01.png` à `p26.png`. Regarde au moins les pages 1, 6 à 8, 10, 13 à 16, 18, 22 et 25.
2. `kickoff/retours-cliente-2026-10-15.md` (Cécile) et `kickoff/retours-annabelle-2026-10-16.md` (Annabelle).
3. `sources/brief-nouvelles-da.md` : le cahier des charges technique commun (gabarits `#accueil` / `#salles` / `#article`, pop-up d'âge, message sanitaire, fiche DA, build, vérification). La liste de photos de ce brief est **remplacée** par les photos du client ci-dessous.
4. `sources/inventaire-site-actuel.md` pour le reste des contenus réels.

## Ce que les retours imposent (rappel court)
- **Cécile** :
  - un site esthétique, lumineux, joyeux et gourmand, sans excès ;
  - fond blanc, photos lumineuses, arrondis mesurés ;
  - navigation toujours accessible ;
  - mettre en avant producteurs, famille, transmission et nature.
- **Annabelle** :
  - rester dans la charte, sans police ni couleur de titre hors charte ;
  - boutons rectangulaires, ni pilules, ni grands ronds, ni arches ;
  - horaires des 4 pôles en direct dès l'arrivée, avec étiquettes ouvert / fermé (`PB.status`) ;
  - « Vous êtes… » dans le menu principal, avec sous-menu ;
  - la Cave en aplat de couleur, des grilles photo bento, un carrousel aux photos arrondies, des étiquettes de catégorie façon CIVB, un footer bien hiérarchisé ;
  - la page +18 et le bandeau sanitaire façon 28.
  - **Salles** : le détail des espaces de la 30 (places selon la configuration, matériel), le curseur « Vous serez combien ? » et le devis sans engagement de la 28.
  - **Articles** : éditoriaux, surlignage aux couleurs de la charte, bloc « En pratique », renvois.
- **Le chef de projet** :
  - pas de concept décoratif (pistes 21 à 26 rejetées) ;
  - pas de structure radicale (pistes 36 à 38 rejetées) ;
  - pas trois habillages d'une même page (critique des 33 à 35) : **les deux DA doivent être nettement différentes l'une de l'autre**.

## Charte : comment la traduire en site
- **Titres** : Syne Bold (700), en bas de casse, initiale en majuscule comme dans la charte (« Socle de marque »), sans capitales intégrales. **Un mot par titre au plus** en EDO SZ, en capitales et en couleur, comme « COULEURS » dans la signature. La police EDO SZ est embarquée par `{{EDO_FONT_FACE}}` (à placer dans le `<style>`), famille `"EDO SZ"`.
- **Texte courant** : une linéale sobre et très lisible, proche d'Arial, comme Inter, Public Sans ou Instrument Sans.
- **Couleurs** : celles de la charte uniquement. Le rouge principal est `#BF1818` ; on ne prend `#E50041` qu'au titre du clin d'œil « Join The Bordeaux Crew ».
- **Éléments faits main** :
  - la **bande verticale aux 4 couleurs** (beige `#E0BF8A`, jaune `#F6D522`, rouge `#BF1818`, rosé `#EF8B94`) ;
  - les **bouteilles dessinées** : `{{IMG:c_bouteilles}}`, PNG transparent, 4 bouteilles côte à côte, à recadrer ou utiliser en grand ;
  - les **ronds de raisin** ;
  - les **étiquettes sur coup de pinceau beige** (les pinceaux de `{{BRUSH:…}}` sont disponibles) ;
  - le **tampon rond** de la signature.
- **Logos** :
  - le logo SVG du projet (`{{LOGO_SVG}}`) est bien le logo BBS vertical ;
  - le logo officiel en PNG existe aussi : `{{IMG:c_logo_bbs}}` (vertical, noir et couleur), `{{IMG:c_logo_bbs_h}}` (horizontal), `{{IMG:c_logo_bbs_blanc}}` (blanc) ;
  - le logo de la Cave est `{{IMG:c_logo_cave}}`.
- **La Cave des Bordeaux** se présente avec sa propre déclinaison (pinceau rouge et cartouche).

## Contenus réels à utiliser (dossier Données)
- **Salles** :
  - Cabernet 76 m² (60 pers.), Merlot 217 m² (100 pers., local traiteur et terrasse), Sauvignon 92 m² (80 pers.) ;
  - **Espace Bordeaux 385 m², modulable**, salle de dégustation 120 m² (40 postes), Marinier 76 m² (60 pers.) ;
  - **jusqu'à 250 personnes, à partir de 300 € la demi-journée** ;
  - contact : 05 57 97 19 20 · accueil@planete-bordeaux.pro.
- **Cave** :
  - prix producteur et dégustation gratuite, du lundi au vendredi, 10 h à 12 h 30 et 14 h à 18 h 30 ;
  - dégustation découverte gratuite de 3 vins, jusqu'à 5 personnes ;
  - atelier à 8 € par personne, offert dès 150 € d'achat ;
  - événements privés sur rendez-vous ;
  - « Rouge · Blanc · Rosé · Crémant », « Vins · Épicerie fine ».
- **Syndicat** :
  - AOP Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux, plus l'IG Fine Bordeaux, et les 11 produits de la charte ;
  - président : Stéphane Gabard (portraits disponibles) ;
  - Confrérie : l'Ordre des Vignerons des Bordeaux et Bordeaux Supérieur, créé en 1996.

## Photos du client
Versions web dans `sources/images_client.json`. Ce sont des clés `c_…`, à utiliser avec `{{IMG:c_…}}`. La planche-contact légendée est `sources/photos-client-planche.jpg` : **regarde-la avant de choisir**. N'utilise que ces photos, plus les visuels de charte.
- **Lumineuses, à privilégier** : vignerons 2026, vins, packshots, salles, vignoble de jour, bâtiment de jour.
- **Loi Evin** :
  - pas de verres levés en toast, ni de photo de bar ou de cocktail en grand ;
  - les photos de dégustation au chai et de service au verre conviennent.
- **Crédits** : sur une photo d'Emma Tournier, de Christophe Gaye ou de Favoreat design, ajoute un petit crédit en légende.
- **Correspondance photos / salles**, d'après les doublons nommés du Drive :
  - Cabernet : `c_salle_01_salle` ;
  - Marinier : `c_salle_05_salle` ;
  - Merlot : `c_salle_02_salle`, `c_salle_03_salle`, `c_salle_04_salle` ;
  - salle de dégustation : `c_salle_salle_degustation` (photo ancienne, à garder petite).
  - Sauvignon et Espace Bordeaux n'ont pas de photo dédiée : utilise une autre vue de grande salle et indique « photo à venir* ».
  - La voile d'entrée est `c_salle_01_voile`.
- **Repères** :
  - bâtiment : `c_inst_planete_bordeaux` (jour) et `c_inst_batimentplanetebordeaux` (crépuscule) ;
  - président : `c_inst_president_1` à `_4` ;
  - Cave : `c_cave_*` ;
  - vignerons 2026 : `c_vigneron_tournier26_*` ;
  - vignoble : `c_vignoble_*` ;
  - vins et packshots : `c_vin_*` ;
  - Confrérie : `c_confrerie_*`.

## Les deux DA

### DA 39 · « Toutes les couleurs »
La charte appliquée au web, fidèlement et avec élégance. C'est la piste « marque ».
- **Mise en page** : l'organisation qu'Annabelle a appréciée dans les 15 et 33, c'est-à-dire en-tête sobre, horaires dès l'arrivée, sections claires, boutons rectangulaires.
- **Expression** : celle de la charte.
  - La **bande verticale aux 4 couleurs** court sur le bord gauche de la page, comme sur chaque page de la charte.
  - Le hero reprend l'**affiche « Toutes les COULEURS sont dans notre nature »** : grandes photos lumineuses, bouteilles dessinées qui débordent, signature en Syne avec « COULEURS » en EDO SZ.
  - Les intitulés de section sont posés sur des **coups de pinceau beige**.
  - Les **4 couleurs de vin** servent de système : une couleur par activité, et une par famille de vins à la Cave.
  - Le **tampon** est un détail.
- **Salles** : les vraies photos des salles, les vraies données (dont l'Espace Bordeaux), le curseur, les configurations, le matériel et le devis.
- **Article** : éditorial, avec le surlignage aux couleurs de la charte.

### DA 40 · « Ensemble tous singuliers »
La piste « gens et terroir », dans l'esprit de la campagne France de la charte (page 8) : des affiches en **collage de portraits de vignerons et de vignoble**. Le site met les visages au premier plan.
- **Accueil** :
  - un hero en collage de photos fragmentées, des portraits et du vignoble (shooting 2026), avec une phrase forte ;
  - puis « Les visages de Planète Bordeaux » : les vignerons, le président du Syndicat, la Confrérie, l'équipe de la Cave, en carrousel aux photos arrondies.
  - La Cave se parcourt **par couleur de vin**, avec les « blocs marque » de la charte redessinés en CSS : un cartouche par produit (Bordeaux rouge, claret, clairet, rosé, blanc sec, blanc doux, Supérieur, Crémant).
  - Les salles sont présentées en grands formats photo.
  - On garde les horaires en direct, « À la une » avec l'agenda et les actualités, Sortie 5 et la newsletter.
- **Organisation** : nettement différente de la 39. L'accueil est plus éditorial et photographique : portraits, grandes images, rythme plus magazine.
- **Salles** : grands formats photo pour chaque espace, avec les mêmes exigences fonctionnelles (curseur, configurations, matériel, devis).
- **Article** : un portrait de producteur, au format reportage, avec citations et « En pratique ».
