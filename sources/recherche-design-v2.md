# Planète Bordeaux : recherche design v2 et directions artistiques 27 à 32

Suite aux retours de Cécile (Planète Bordeaux) du 15 octobre 2026. Relevés faits le 16 octobre 2026 dans le navigateur, avec le code rendu des pages (polices chargées, couleurs et rayons calculés, positions fixes, transitions). Les vérifications d'âge ont été masquées localement pour l'observation, sans jamais être validées. Les cookies non essentiels ont été refusés partout où un bouton de refus existait.

**Ce que veut Cécile, en une phrase** : un site esthétique, blanc et lumineux, coloré et arrondi, qui « transpire la joie et le plaisir » et donne envie de venir, avec une énergie maîtrisée (ni la rigueur de Tariquet, ni l'excès de Michel et Augustin, ni les effets de souris de Coclico), et une navigation toujours à portée de main.

**Garde-fous hérités** : pas de métaphore conceptuelle (panneaux routiers, magazine, plans, caisses, verre WebGL, nuancier ont été rejetés). Les DA ci-dessous partent toutes des quatre pistes retenues (20 Pinceau, 07 Cartes postales, 16 Institution, 15 Assemblage) et des sites aimés par la cliente.

---

## 1. Les cinq sites cités par la cliente

### 1.1 beaujolais.com (Inter Beaujolais) : la référence n° 1

**Typographies (relevées dans les polices chargées et le style calculé)**
- **Montserrat**, auto-hébergée en fichiers séparés (`Montserrat-Black` 900, `Montserrat-Bold`, `montserratsemibold`, `Montserrat-Medium` 500, `MontserratMediumItalic`, `montserratregular`). Les intertitres sont en **Montserrat Black, capitales**, sans interlettrage ajouté, interligne 1 (ex. h3 16 px `#072437`, titres d'actualité 33,6 px blancs).
- **RogueSerif W05 Medium** : c'est la police condensée « à empattements légers » des visuels de campagne. **Rogue Serif** est dessinée par **Rian Hughes** (fonderie **Device**, Londres), publiée en 2005, à l'origine compagne de la Paralucent pour le magazine *Loaded* ; 6 styles (Light, Medium, Bold et italiques), licence payante (MyFonts / Monotype, d'où le suffixe « W05 »). Caractère étroit, panses presque rectangulaires aux angles adoucis, empattements courts en coin, contraste faible. Sur le site : h2 de section en 61 px `#0C263C`, mot « Beaujolais » en contour 81 px dans le hero, dates d'agenda.
- **Source Sans Pro** chargée via Google Fonts pour le courant de certains blocs.
- **Équivalent Google Fonts le plus proche de Rogue Serif** : **Rokkitt** (variable 100 à 900 ; prendre 500 ou 600). C'est une égyptienne étroite et géométrique, avec la même impression de lettres hautes et serrées et des empattements discrets. Deuxième choix, plus doux et plus « livre » : **Roboto Serif** avec l'axe de largeur `wdth` réglé vers 60 à 70 et une graisse 500. À éviter : Oswald, Bebas ou Fjalla (pas d'empattements), Bodoni ou Playfair (trop contrastés).

**Le système de titres en cartouches (mesuré sur « 12 appellations / À DÉCOUVRIR »)**
- Deux `span` en `display:inline-block` empilés dans un `h2.title-wrapper`.
- Ligne serif : Rogue Serif **55 px**, interligne 1, **blanc sur bleu nuit `#0C263C`**, `padding: 5.5px 16.5px` (soit 0,1 em / 0,3 em), angles vifs.
- Ligne capitales : Montserrat Black **37 px**, interligne 1, **bleu nuit sur blanc**, `padding: 5px 10px`.
- Rapport serif / capitales ≈ **1,5**. Les deux cartouches sont décalés (pas alignés à gauche ensemble), ce qui crée l'effet « étiquettes posées » des visuels envoyés par Cécile. Même principe sur « PENDANT CE TEMPS-LÀ, / dans le Beaujolais » (Montserrat Black 29 px + Rogue Serif 55 px, blancs sur fond bleu nuit).

**Palette (style calculé)**
- Bleu nuit des titres `#0C263C`, bleu nuit des intertitres `#072437` (Cécile a estimé `#10263F` : c'est la même famille).
- Rouge Beaujolais `#9F001C` (boutons pilules, onglet newsletter, motif).
- Crème `#ECE8E3`, blanc `#FFFFFF`.
- Couleurs des appellations (carte) : `#7FAA00`, `#1B7348`, `#002D4F`, `#00707E`, `#C5E1EE`, `#CEAF66`, `#EBAB1C`, `#E67600`.

**Formes et composants**
- Boutons « DÉCOUVRIR » en **pilule** (`border-radius: 100px`), rouge `#9F001C`, capitales.
- Hero : « À chaque / Beaujolais / son univers… » sur fond blanc, posé sur un **motif d'ondes concentriques rouges et blanches** (identité « Beaujolais Nouvelle Génération », agence New Compact, 2020) d'où sortent des silhouettes de verres. Trois cartes blanches carrées à photo (« Les Beaujolais Nouveaux », « La Beaujonomie, la passion des belles tablées », « Pur Terroir »).
- Bandeau d'actualités en carrousel photo pleine largeur (titres Montserrat Black blancs, bouton pilule rouge).
- Bloc « Pendant ce temps-là, dans le Beaujolais » : fond bleu nuit, portraits de vignerons au travail, lumière naturelle.
- Carte des 12 appellations en aplats colorés, liste numérotée en pastilles rondes de couleur.
- Frise d'illustrations au trait rouge (villages, moulin, cœur) en pied de page.

**Navigation** : en-tête **fixe** blanc (`#masthead`, `position: fixed`) : logo à gauche, rubriques en petites capitales grasses (« 3 univers, Découvrir, Déguster, Visiter, Le blog »), une puce bleu nuit « ACCÈS PRO », la recherche. Une **barre basse fixe** en plus : réseaux sociaux + onglet rouge « S'abonner à la newsletter ». Deux barres fixes, mais fines.

**Mouvement** : transitions simples `all .3s` à `.5s` sur les survols, carrousels Slick, aucun effet de curseur, aucune animation lourde au défilement.

**Vérification d'âge** : un seul bouton « Entrer sur le site » avec phrase de certification, en Rogue Serif blanche. Pour Planète Bordeaux, garder Oui / Non (brief).

**Ton** : verbes d'invitation et mots inventés chaleureux : « Déguster », « Visiter », « La Beaujonomie, la passion des belles tablées », « L'émotion des grandes cuvées », « Pendant ce temps-là, dans le Beaujolais ».

**À prendre** : les **cartouches empilés** (une ligne capitales grasses, une ligne serif étroite, deux couleurs inversées) posés sur des **photos très lumineuses** (accords mets-vins vus de dessus, paysages) ; la deuxième ligne en minuscules comme une invitation (« à déguster », « à visiter et à adopter ») ; les boutons pilules ; la barre basse fixe ; le ton « verbe + plaisir ».
**À adapter** : arrondir légèrement les cartouches (4 à 8 px) pour coller aux « formes arrondies » demandées ; remplacer le rouge Beaujolais par le rouge de la charte `#E50041` pour les actions, et garder le bleu nuit uniquement pour les cartouches et le texte.
**À éviter** : le motif d'ondes concentriques tel quel (c'est leur signature, et il est très chargé) ; les angles vifs partout ; la double barre fixe si elle mange l'écran sur mobile.

### 1.2 coclico.fr (agence Coclico, Le Mans)

**Typographies** : **Work Sans** 400 à 900 (Google Fonts) pour tout le site, titres en capitales très grasses (« WEB », « PRINT ») en couleur pastel ; Montserrat en appoint ; Poppins, Quicksand, Marvel, Bungee Shade aussi chargées (excès de familles). Les lettres géantes « c o c l i c o » du hero sont un serif Didone gras en images, une couleur par lettre.

**Palette** : fond **crème `#FFFCF4`** ; sept couleurs vives des lettres : citron vert `#BDC800`, vert `#009548`, bleu `#00589A`, magenta `#CB167A`, rouge `#E60049`, orange `#F49B00`, jaune `#FFDF00` ; versions pastel pour les titres et textes d'accent : `#FDE7AA`, `#F9C35B`, `#F47C7C` (corail), `#59C68A`, `#4B79D0` ; texte `#333333`.

**Formes** : **ronds partout** (`border-radius: 50%` sur 85 éléments) : boutons circulaires « EN SAVOIR + » au trait fin, logo dans un anneau ; grandes **formes organiques (blobs)** à texture grainée pointillée (vert d'eau, corail) derrière les visuels ; menu plein écran moitié crème, moitié corail avec un blob.

**Navigation** : en-tête latéral **fixe** : « Menu » (burger) collé à gauche, logo coloré fixe en haut à droite, bouton « retour en haut » fixe. Le menu s'ouvre en volet.

**Mouvement** : préchargeur (anneau magenta), apparitions au défilement très lentes (le contenu reste invisible plusieurs secondes), **curseur personnalisé** (point rose), **lettres du hero qui explosent en particules** au survol et révèlent un mot (« ORIGINAUX »), Slider Revolution, GSAP. Transitions `all .5s ease`.

**Ton** : complice et affirmé (« Créatifs, Originaux, Compétents, Libres, Inspirés, Cultivés, OUF ! »).

**À prendre** : le **fond crème très clair**, la **couleur franche par petites touches** (une couleur = une chose), les **formes rondes et organiques** comme fonds de section ou masques de photo, les boutons ronds, le logo et le menu **toujours accessibles** au défilement.
**À éviter** (c'est ce que Cécile appelle « trop d'effets là où la souris passe ») : curseur personnalisé, particules au survol, contenu qui n'apparaît qu'après une animation, préchargeur, menu caché derrière un burger sur ordinateur, textures grainées partout, six familles de polices.

### 1.3 micheletaugustin.com (Michel et Augustin)

**Typographies** : **natronmedium** (capitales condensées dessinées à la main, titres « NOS RECETTES STAR », « BIENVENUE PAR ICI ! » en 44 px), **skip** (écriture manuscrite pour les sous-titres « Des recettes à l'apogée du goût ! »), **univers** pour le courant. Équivalents Google Fonts : **Londrina Solid** pour les capitales dessinées, **Gochi Hand** ou **Caveat** pour la main.

**Palette** : magenta `#E6007E`, orange `#E94E1B` (et `#FF6600`), bleu ardoise `#27455C`, noir chaud `#1D1D1B`, gris clairs `#F8F8F8` / `#F0F0F0`, fond blanc.

**Formes et composants** : photos produits détourées ou à bords irréguliers arrondis, légèrement inclinées ; **pointillés orange** qui serpentent d'une section à l'autre ; gribouillis (étoiles, cœurs, traits d'emphase) autour des titres ; mascottes dessinées ; bannière magenta pleine ; mot barré remplacé à la main (« notre plus ~~vilain~~ JOLI défaut »). Rayons faibles (2 px) sur l'interface.

**Navigation** : en-tête blanc **fixe** au défilement, logo centré, rubriques en capitales.

**Mouvement** : survols à **rebond** (`cubic-bezier(.175,.885,.32,1.4)`, 0,2 à 0,3 s), carrousel d'accueil, lazy-load.

**Ton** : jeux de mots permanents (« Actus torrides », « Bavardons », « Vaches à boire », « Recettes parties trop tôt », « Les trublions du goût »).

**À prendre (l'énergie maîtrisée)** : le **rebond léger** des survols, une **seule** annotation manuscrite par section pour un mot d'humeur, la **gourmandise des photos** (produit en gros plan, matière, miettes), le **ton chaleureux** qui tutoie le plaisir, un mot d'emphase en couleur dans un titre (« NOS **RECETTES STAR** »).
**À éviter** : gribouillis partout, pointillés qui traversent la page, mascottes, calembours à chaque rubrique, trois polices d'affichage, rotation des photos systématique. Le site est fun mais fatigant : Cécile le dit « trop dans l'excès ».

### 1.4 bordeaux.com (CIVB) : la famille

**Typographies** : **Syne** 400 à 800 pour tout (h1 80 px 700, h2 50 px 700 en capitales, h3 18 à 24 px), **Edo SZ** (script pinceau rouge) pour un mot d'accent par titre (« DE BORDEAUX » en travers du titre).

**Palette** : rouge `#E50041`, noir `#000000`, blanc, gris `#F5F5F5`, `#737373`, et le nuancier des vins (rosé `#EFAAB9` / `#D2284D`, blanc sec `#D4DD69` / `#6D741A`, liquoreux `#F8AD26`, crémant `#E0C18E`).

**Formes** : **rayon 8 px** partout (56 images, 40 figures, cartes, boutons), avatars ronds (`999px`), champs de saisie en pilule (`25px`).

**Composants** : **hero en collage de photos lumineuses** aux coins arrondis (une grande photo centrale de vignerons souriants avec leurs bouteilles, quatre petites autour qui débordent de l'écran), titre « TOUT L'UNIVERS / DE BORDEAUX » au-dessus ; cartes d'articles avec étiquettes noires ; carte rouge pleine « Histoires & Anecdotes » ; carte du vignoble ; rangée de vignettes d'appellations.

**Navigation** : bandeau rouge fixe en haut (lien École du Vin) + en-tête blanc **fixe**, rubriques en verbes (« Au cœur du vignoble, Vivre le vignoble, On déguste !, Bordeaux engagé, Le Mag »), bouton « retour en haut » fixe.

**Mouvement** : `all .25s ease-in-out` sur presque tout, préchargeur « B » sur rouge, texte qui se tape (typed.js).

**À prendre** : fond blanc, **photos lumineuses de gens**, **rayon 8 à 16 px** comme langage commun, le **collage photo** du hero, le mot d'accent en rouge, les rubriques en verbes. C'est la base visuelle que Cécile cite (« formes arrondies, fond blanc, nombreuses photos lumineuses »).
**À éviter** : copier Syne + Edo SZ à l'identique (Planète Bordeaux doit avoir sa voix), le préchargeur, le bandeau santé relégué en pied de page.

### 1.5 tariquet.com : le contre-exemple

**Typographies** : **Neuton** 200 (serif très fin) pour les titres, **Roboto** 300 en capitales **justifiées** pour les paragraphes.
**Palette** : noir `#000000` / `#161615`, blanc, gris ; quasiment aucune couleur.
**Formes** : angles vifs, aucun arrondi structurant.
**Photos** : portraits **noir et blanc** sur fond noir, paysage au crépuscule voilé de noir.
**Navigation** : burger seul en haut à droite, rien de visible.
**Mouvement** : écran de chargement, Lottie, Swiper.
**Cookies** : bandeau à consentement implicite (« OK » seul).

**Pourquoi Cécile le trouve « strict, sans modernité ni dynamisme »** : fond sombre, photos désaturées, texte en capitales justifiées difficile à lire, pas de couleur, navigation cachée. **À éviter absolument** : hero sombre, noir et blanc, capitales justifiées, menu uniquement en burger sur ordinateur, serif fin comme seule voix.

### 1.6 Synthèse : ce que les cinq sites disent ensemble

| Critère | À faire | À ne pas faire |
|---|---|---|
| Fond | Blanc ou crème très clair (`#FFFFFF`, `#FFFCF4`, `#FAF6F0`) | Noir, gris foncé, photo assombrie (Tariquet) |
| Photos | Lumière du jour, gens, tables, gros plans gourmands, coins arrondis | Noir et blanc, crépuscule, voile sombre |
| Couleur | Franche, une couleur = une activité, en aplats | Arc-en-ciel partout (Coclico), magenta saturé partout (M&A) |
| Formes | Rayons 8 à 24 px, pilules, ronds, une forme organique par section au plus | Angles vifs (Tariquet), blobs grainés partout |
| Titres | Deux voix : capitales grasses + serif étroit ou mot d'accent | Une seule voix fine, ou trois polices d'affichage |
| Navigation | Fixe, visible, courte, avec un bouton d'action | Burger seul, menu latéral caché |
| Mouvement | Survols courts (200 à 300 ms), un léger rebond, apparitions discrètes | Curseur custom, particules, préchargeur, contenu masqué tant que l'animation n'a pas joué |
| Ton | Verbes d'invitation, chaleur, un clin d'œil par page | Calembour à chaque ligne, ton institutionnel froid |

---

## 2. Autres références (vérifiées le 16 octobre 2026)

**1. Vins de Provence (interprofession)**, https://www.vinsdeprovence.com
- Fond blanc et crème `#F3EDE1`, bleu `#263C8F`, aplat pêche `#F8C4AF`, vert sauge `#879E82`, texte aubergine `#1A0F1E`. Typographies Adobe (noms masqués), titres en capitales grasses espacées.
- **Photos alternativement rectangulaires et en cercle parfait**, chevauchées par un **carré pêche** qui porte l'étiquette (« VIN ROSÉ »). Rubrique « À table » avec recettes et accords.
- **À prendre** : l'alternance photo ronde / photo rectangulaire, l'aplat de couleur qui chevauche la photo pour porter une info, les fiches recettes + vin recommandé. Vérification d'âge en deux boutons bleus « J'ai l'âge légal / Je n'ai pas l'âge légal ».

**2. Le Petit Ballon**, https://www.lepetitballon.com
- **Titres en deux lignes de deux couleurs** (vert très foncé `#001E0A` puis bleu ciel `#54B2E9` : « TOUS NOS VINS / SANS BOUGER DE CHEZ VOUS »), police condensée très grasse (ABC Condensed), Montserrat pour le texte. Jaune `#FFCE2E`, rose `#F5B6C7`, corail `#F0877F`, crème `#F3EEDE`.
- Rayons 16, 32, 40, 48 px ; boutons pilules jaunes ; en-tête fixe.
- **À prendre** : le titre bicolore sur deux lignes (cousin des cartouches Beaujolais, plus léger), les pilules jaunes, des cartes très arrondies, un ton direct et souriant (« Vous êtes entre de bons vins »).

**3. Bonne Maman**, https://www.bonne-maman.com
- Blanc `#FFFFFF` / `#FBFAF9`, rouge vichy `#D92926`, **Lora** (serif) + **DM Sans**, boutons pilules (`50px`).
- « Nos *gourmandises* » : titre romain + mot en italique d'écriture ; **catégories en photos rondes** (pots, tartines, tables du petit-déjeuner, lumière douce).
- **À prendre** : la rangée de vignettes rondes pour les 4 activités ou les familles de vins, le mot gourmand en italique, la photo de table matinale et lumineuse, la sobriété joyeuse.

**4. La Fourche**, https://lafourche.fr
- Jaune pâle `#FFE78D`, jaune `#FFCB03`, bleu lavande `#DFE4F3`, orange `#FF573E`, bleu `#3C71DA`. Titres **Antique Olive** gras (équivalent Google : **Rubik** 700 ou **Archivo Black** pour l'esprit), texte Aktiv Grotesk. Pilules (`9999px`) très présentes, cartes 16 à 24 px.
- **À prendre** : la clarté « prix accessibles » (le message qualité-prix est écrit gros, en clair), les pastilles de valeur, une couleur de fond par bloc en version très claire. Exactement le registre « accessible / qualité-prix » de la Cave.

**5. Les Grappes**, https://www.lesgrappes.com
- Vente directe vignerons. **Poppins 800**, rouge-corail `#EC4F3E`, abricot `#FFC871`, prune `#560C3A`, vert `#48AC27`, crème `#FBF6EE`. Rayons 16 et 25 px, pastilles rondes, **hero dont la photo est découpée par un grand demi-cercle** abricot.
- **À prendre** : la photo découpée par un grand arc de cercle coloré, l'étiquetage des vins (« Coup de cœur », « Nouveauté », « Bio ») en pastilles, le vocabulaire « directement auprès des vignerons » (= prix producteur).

**6. Côtes du Rhône (interprofession)**, https://www.cotesdurhone.com
- Rouge `#ED1C24`, bleu `#089BD9`, crème `#F8F2ED`, DIN Pro, Josefin Sans.
- **Barre d'onglets fixe en bas d'écran** avec 4 entrées illustrées (« Les appellations, Les savoir-faire, La dégustation, Actualités et événements ») en plus de l'en-tête fixe.
- **À prendre** : le principe d'une **barre basse fixe à 4 entrées** pour les 4 activités, sur mobile comme sur ordinateur. À éviter : leur hero assombri.

**7. Vins de Loire (InterLoire)**, https://www.vinsdeloire.fr
- Serif **Albra** (équivalent Google : **Fraunces**), titre **en deux temps : romain bleu marine `#2D3875` puis italique doré `#D1B986`** (« La Loire / *est notre mère* »), Poppins pour le texte.
- **À prendre** : la deuxième ligne de titre dans une autre couleur et un autre style, l'emploi d'une couleur sable proche du beige Syndicat `#E0C18C`. À éviter : l'écran d'intro noir.

**8. Maison Mirabeau**, https://www.maisonmirabeau.com
- Rose poudré `#F0DCD7`, `#DCC1B9`, `#FCF7F6`, **Mulish**, boutons 30 px. Photos de **partage en plein jour** (mains, tartines, verres, sable), bouteilles sur fond clair.
- **À prendre** : le traitement photo chaud et doux (lumière naturelle, tons pêche), les packshots sur fond très clair, le registre « plaisir partagé ». Trop sage seul : à doser avec plus de couleur.

**9. Lillet (apéritif de Podensac, Gironde)**, https://www.lillet.com
- Rouge `#E40521`, **Mostra Nuova** (capitales Art déco) + Begum (serif), rayures rouges, **bandeau défilant** (« NOUVEAU ◆ DESIGN »), recettes de spritz en deux étapes.
- **À prendre** : l'apéritif girondin comme univers (recettes simples, verre, glaçons, été), un bandeau défilant d'informations (pour les horaires ou l'agenda), le rouge franc qui rythme la page. À éviter : les rayures Art déco (trop marquées « marque »), la vérification d'âge par date de naissance (lourde).

**Références écartées après visite** : Tariquet (déjà contre-exemple), Comté (hero sombre), Maison Sassy (script italique illisible, hero sombre), Oé (élégant mais trop sobre), Plaimont et Vignerons de Tutiac (écrans d'entrée sombres), Gironde Tourisme (vidéo sombre), Pays d'Oc (redirections cassées). **Ruinart** : univers de luxe sombre et minimal, à l'opposé de la demande, non retenu.

---

## 3. Six directions artistiques : 27 à 32

**Socle commun aux six** : fond blanc ou crème très clair dominant ; photos lumineuses aux coins arrondis ; rouge charte `#E50041` pour les actions (texte rouge sur blanc en `#A80031` pour le contraste AA) ; les quatre couleurs d'activité (Syndicat `#E0C18C`, Cave `#C2382B`, Salles `#F2A2A8`, Capsules `#F6D50D`) ; navigation fixe toujours visible avec un bouton d'action ; vérification d'âge Oui / Non ; bande sanitaire pleine largeur, en gras, contrastée ; corps de texte 17 px minimum ; `prefers-reduced-motion` respecté ; aucun curseur personnalisé, aucune particule, aucun préchargeur, aucun contenu masqué tant qu'une animation n'a pas joué.

**Photos : la liste vérifiée à l'œil dans `brief-nouvelles-da.md` fait foi** et remplace les listes de photos de chaque DA ci-dessous. Elle exclut les photos sombres et les verres levés en toast (`cheers_sky`, `cheers_white`, `cheers_red`, `groupe_selfie`), interdits par la Loi Evin. Quand une DA ci-dessous cite une photo exclue, la remplacer par une photo de la liste autorisée.

**Loi Evin, pour toutes les DA** : aucun mot ni visuel qui associe le vin à la fête, au toast ou à l'apéritif (« santé ! », « on trinque », « apéro » sont exclus). On parle du lieu, des producteurs, des accords mets-vins et de la dégustation sur place.

---

### DA 27 · « À déguster » (titres en cartouches)

**Fusion** : 20 Pinceau (fond blanc, autocollants ronds des horaires, couleur d'activité en aplat) + **beaujolais.com** (cartouches empilés, photos lumineuses vues de dessus, pilules, barre basse fixe).

**Concept** : chaque titre du site est un petit assemblage de deux cartouches posés sur une photo lumineuse : une ligne en capitales grasses sur cartouche blanc, puis une ligne en serif étroit, blanche sur cartouche bleu nuit, toujours une invitation (« DES ACCORDS METS-VINS / à déguster », « 500 BORDEAUX / au prix du producteur », « CINQ SALLES / à réserver »). Le coup de pinceau de la 20 devient le cartouche : même rôle (porter la couleur sous le titre), forme plus nette et plus joyeuse.

**Palette**
- Blanc `#FFFFFF` (fond), crème `#FAF6F0` (sections alternées)
- Bleu nuit des cartouches et du texte `#10263F`
- Rouge charte `#E50041` (boutons pilules, liens), `#A80031` (texte rouge)
- Activités : `#E0C18C`, `#C2382B`, `#F2A2A8`, `#F6D50D` (le cartouche serif prend la couleur de l'activité sur sa page : rose Salles avec texte bleu nuit, jaune Capsules avec texte bleu nuit, rouge Cave avec texte blanc, beige Syndicat avec texte bleu nuit)

**Typographies (Google Fonts)**
- **Montserrat 900** capitales pour la ligne « cartouche blanc » (rapport 1 ; interligne 1 ; `padding: .12em .3em`)
- **Rokkitt 600** pour la ligne serif étroite (taille 1,5 × la ligne capitales ; `padding: .08em .28em`), en minuscules
- **Montserrat 400 / 500** pour le texte courant, 17 px
- Cartouches arrondis à **6 px** (Beaujolais est à 0 : on adoucit), légèrement décalés l'un sous l'autre (retrait de 0,6 em sur la seconde ligne)

**Traitement photo** : très lumineuses, saturation naturelle, cadrages vus de dessus pour les tables, rayon 16 px ; aucune superposition sombre : le contraste du titre est porté par les cartouches, ce qui permet de garder des photos claires (c'est tout l'intérêt du système).

**3 signatures de mouvement**
1. Ouverture d'un titre : le cartouche blanc glisse de 12 px et apparaît, puis le cartouche bleu nuit le rejoint 120 ms plus tard (300 ms, `cubic-bezier(.16,1,.3,1)`), une seule fois.
2. Survol d'une carte : la photo zoome à 1,03 et le cartouche serif passe du bleu nuit à la couleur de l'activité (200 ms).
3. Les autocollants ronds des horaires (repris de la 20) se posent avec un léger rebond (échelle 0,9 → 1, 250 ms) et se mettent à jour en direct.

**Innovation (une seule) : l'accord mets-vins express**. Dans le hero et sur la page Cave, une rangée de pastilles « Ce soir, je cuisine… » (grillades, poisson, fromages, dessert, plat mijoté, cuisine du monde). Un clic affiche trois Bordeaux de la Cave (appellation, couleur, fourchette de prix producteur*, rayon où les trouver) et le statut d'ouverture de la Cave. Utile, gourmand, et ça fait venir en boutique sans e-commerce.

**Hero** : photo pleine largeur d'une table vue de dessus (verres, planche, mains), coins arrondis 24 px avec 16 px de marge ; en bas à gauche, trois cartouches empilés « PLANÈTE BORDEAUX / le vin à partager / à 20 min de Bordeaux » ; en dessous, la rangée de pastilles de l'accord mets-vins. À droite, deux autocollants ronds « Cave ouverte · jusqu'à 18 h 30 » et « Sortie 5 · RN 89 ».

**Navigation des 4 activités** : en-tête blanc fixe (logo, 4 activités avec leur pastille de couleur, Agenda, recherche, « Espace adhérent » en puce bleu nuit, bouton pilule rouge « Demander un devis »). Barre basse fixe à la Beaujolais : horaires du jour de la Cave à gauche, onglet rouge « Venir à Beychac » à droite. Sur l'accueil, quatre grandes cartes photo arrondies, chacune titrée par ses deux cartouches dans sa couleur (« LA CAVE / 500 Bordeaux à prix producteur »).

**Page Location de salles** : titre « CINQ SALLES / à réserver » ; une carte par salle (Merlot, Sauvignon, Cabernet, Marinier, dégustation) avec photo, cartouche du nom de salle et pastilles de capacité (« 100 pers. », « 217 m² ») ; types d'événements en cartouches cliquables (« UN SÉMINAIRE / à organiser », « UN MARIAGE / à célébrer ») ; formulaire de devis sur fond crème, champs arrondis 12 px, bouton pilule rouge, confirmation en cartouches « DEMANDE / bien reçue ».

**Page Article** : photo lumineuse en tête, catégorie en cartouche rose ou beige, titre en deux cartouches, chapô en Montserrat 500 20 px, intertitres en Rokkitt, citation en grand Rokkitt bleu nuit sur cartouche crème, encadré pratique en carte arrondie avec pastilles, articles liés en cartes à cartouches.

**Photos** : `rose_top`, `cheers_white`, `cheers_sky`, `glass_rose`, `rose_pour`, `four_bottles`, `bottles_labels`, `degustation`, `vg_rows_sky`, `chateau_sky`, `wedding_table`, `salle_event`, `seminar_room`, `capsules_red`, `cave_claret`.

---

### DA 28 · « Les pastilles » (formes rondes, info claire)

**Fusion** : 16 Institution (hiérarchie nette, grille des horaires de la semaine, pastilles de statut vivantes) + **coclico.fr** (fond crème, ronds et formes organiques, couleur franche par touches) + bordeaux.com (photos lumineuses, rayon généreux).

**Concept** : les quatre pastilles du logo deviennent le langage du site : de grands ronds de couleur portent les photos, les chiffres et les statuts, et la grille des horaires de la 16 devient une rangée de pilules colorées. La rigueur d'information de la 16, mais habillée de formes douces et de couleurs pleines, sans aucun effet de souris.

**Palette**
- Crème clair `#FFFCF4` (fond, repris de Coclico), blanc `#FFFFFF` (cartes)
- Encre chaude `#2A1F1D` (texte)
- Rouge charte `#E50041`, `#A80031`
- Activités en plein `#E0C18C`, `#C2382B`, `#F2A2A8`, `#F6D50D` et leurs versions très claires pour les fonds de bloc : `#F7EEDD`, `#F6DCD8`, `#FCE8EA`, `#FDF6C4`

**Typographies (Google Fonts)**
- **Syne 700** pour les titres (continuité charte CIVB et pistes 15 / 16), en minuscules, interlettrage −0,02 em
- **Figtree 400 / 600** pour le texte, 17 px, chiffres tabulaires sur les horaires

**Traitement photo** : photos lumineuses masquées en **cercle**, en **pilule verticale** ou en **forme organique douce** (une seule forme par section), posées sur un grand rond de la couleur de l'activité qui dépasse de 24 px ; jamais de voile.

**3 signatures de mouvement**
1. Pastilles de statut qui « respirent » quand une activité est ouverte (échelle 1 → 1,08, 2,4 s), éteintes sinon (repris de la 16).
2. Au défilement, les grands ronds de couleur glissent de 20 px derrière leurs photos (parallaxe très légère, désactivée en mouvement réduit).
3. Survol d'un bouton rond : il se remplit de sa couleur depuis le centre (220 ms) ; aucune autre réaction au curseur.

**Innovation (une seule) : « Je passe quand ? »**. Un sélecteur jour + heure (« samedi, 11 h ») allume ou éteint les quatre pastilles (Syndicat, Cave, Salles, Capsules) pour ce moment précis, avec les fermetures exceptionnelles, puis propose le prochain créneau commun si l'une est fermée (« Capsules fermées samedi : revenez lundi dès 8 h 30* »). La grille hebdomadaire de la 16 devient une question qu'on pose.

**Hero** : à gauche, titre Syne « Le vin de Bordeaux, à partager. » et le sélecteur « Je passe quand ? » en pilules ; à droite, trois photos en cercles de tailles différentes (vigneronne, dégustation à un stand, rayons de la Cave), chacune adossée à un rond de couleur d'activité.

**Navigation des 4 activités** : en-tête crème fixe en forme de **grande pilule flottante** (marge 12 px, rayon 999 px, ombre douce) avec logo, les 4 activités précédées de leur pastille vivante, Agenda, recherche, bouton rouge « Devis salles ». Sur l'accueil, quatre grands ronds photo alignés, nom et statut en dessous.

**Page Location de salles** : chaque salle est une carte blanche arrondie 24 px avec photo en pilule, capacité dans une grande pastille rose ; un « comparateur » de capacités en barres arrondies (10 à 100 personnes) ; formulaire de devis sur fond rose très clair `#FCE8EA`, étapes numérotées dans des pastilles, date choisie dans un calendrier aux jours ronds.

**Page Article** : image en tête masquée en arche douce (rayon 200 px en haut), catégorie en pastille de couleur, titre Syne, chapô Figtree 600, citation dans un grand rond beige, encadré pratique en pilules (date, lieu, prix, accès), articles liés en ronds.

**Photos** : `vigneronne`, `cheers_sky`, `shop_shelves`, `cave_display`, `grapes_hands`, `harvest_cut`, `white_sun`, `stand_femme`, `salle_reunion`, `meeting_room`, `wedding_hall`, `capsules_red`, `confrerie`, `st_emilion`.

---

### DA 29 · « La tablée » (collage photo et énergie)

**Fusion** : 15 Assemblage (photos à pleine force qui portent les sections, défilement rythmé, barre de statut collante) + **bordeaux.com** (hero en collage de photos arrondies) + **l'énergie maîtrisée de Michel et Augustin** (rebond léger, mot d'humeur manuscrit, gourmandise).

**Concept** : le site est une grande tablée : un collage de photos lumineuses aux coins arrondis où l'on voit des producteurs à leur stand, des mains dans les grappes, des bouteilles sur la table, et des titres francs qui donnent faim. La 15 sans ses fonds noirs : on garde son rythme et sa force photographique, sur blanc, avec un seul mot manuscrit par section pour le sourire.

**Palette**
- Blanc `#FFFFFF`, crème `#FFF8F1`
- Encre bordeaux `#2B0F16` (texte et titres)
- Rouge charte `#E50041`, `#A80031`
- Activités `#E0C18C`, `#C2382B`, `#F2A2A8`, `#F6D50D`
- Orange `#F28A3A` réservé au mot manuscrit (une touche par section)

**Typographies (Google Fonts)**
- **Bricolage Grotesque 800** (axe `opsz` au maximum) pour les titres, très grands, serrés
- **Bricolage Grotesque 400** pour le texte, 17 px
- **Caveat 700** pour un seul mot d'humeur par section (« à demain ? », « fait maison », « de saison », « en famille »), jamais pour une information

**Traitement photo** : collage de 5 à 7 photos par grand bloc, rayon 16 px, tailles variées, légère rotation (±1,5°) **uniquement** dans le hero ; photos chaudes et franches (on peut monter la chaleur de 3 à 5 %), visages souriants, matière (verre, raisin, pain).

**3 signatures de mouvement**
1. À l'ouverture, les photos du collage se posent une à une avec un rebond court (`cubic-bezier(.34,1.4,.64,1)`, 320 ms, 60 ms d'écart), comme des assiettes qu'on pose.
2. Survol d'une carte : soulèvement de 4 px et ombre qui s'allonge (220 ms, rebond léger hérité de M&A).
3. Bandeau défilant lent en rouge sous l'en-tête (« Cave ouverte jusqu'à 18 h 30 · Dégustation samedi 10 h* · Sortie 5, RN 89 ») qui s'arrête au survol et en mouvement réduit.

**Innovation (une seule) : le devis en trois questions**. Sur l'accueil et en tête de la page Salles : « Combien serez-vous ? » (curseur 10 à 100), « Pour quoi faire ? » (séminaire, réunion, réception, mariage, dégustation), « Quand ? ». Les cartes de salles se filtrent en direct (les salles trop petites se grisent, la meilleure s'entoure de rose) et le formulaire de devis arrive pré-rempli. Le visiteur sait dès la première seconde quelle salle lui convient.

**Hero** : titre « On se retrouve à la Cave ? » sur deux lignes au-dessus d'un collage pleine largeur (une grande photo centrale de producteurs avec leurs bouteilles, quatre plus petites qui débordent des bords, à la bordeaux.com), mot manuscrit orange « en famille » à côté du titre, bouton rouge « Venir à Beychac ».

**Navigation des 4 activités** : en-tête blanc fixe compact, rubriques en clair, bouton rouge « Demander un devis » ; sous lui, la barre de statut collante de la 15 avec les 4 activités en pastilles (« Cave · ouverte », « Capsules · ferme à 17 h* »). Sur l'accueil, quatre blocs photo alternés gauche / droite, chacun dans la couleur très claire de l'activité.

**Page Location de salles** : le devis en trois questions en tête, puis les cinq salles en grandes cartes photo arrondies (capacité, surface, configurations*, équipements* en pastilles), une bande de photos d'événements (réception, mariage, séminaire) en collage, puis le formulaire complet sur fond rose très clair, bouton rouge à rebond.

**Page Article** : photo d'ouverture large arrondie, catégorie en étiquette de couleur, titre Bricolage 800, chapô 21 px, un mini-collage de trois photos au milieu du texte, citation en grand avec un mot manuscrit, encadré pratique en carte crème, articles liés en cartes à rebond.

**Photos** : `groupe_selfie`, `cheers_sky`, `cheers_white`, `vigneron_tablier`, `harvest_crates`, `grapes_hands`, `pour_stand`, `stand_femme`, `red_pour`, `glass_red`, `bottles_crate`, `wedding_table`, `salle_event`, `seminar_room`, `wedding_hall`.

---

### DA 30 · « Bons baisers » (cartes postales lumineuses)

**Fusion** : 07 Cartes postales (cartes, timbres, cachet daté du jour, mot écrit à la main, carte-réponse pour le devis) + **bordeaux.com** (fond blanc, rayons, photos de plein jour) + beaujolais.com (paysages lumineux, accords mets-vins).

**Concept** : on garde l'idée la plus chaleureuse de la 07, la carte postale envoyée de Beychac, mais on enlève la table en kraft : les cartes sont blanches, très arrondies, posées sur un fond clair et ensoleillé, avec des timbres colorés (un par activité) et un cachet qui affiche la vraie date et le statut du jour. Moins de manipulation (pas de pile à jeter), plus de lisibilité.

**Palette**
- Blanc `#FFFFFF` (cartes), ciel très clair `#F2F7FA` (fond, remplace le kraft)
- Encre de stylo `#234C8A` (écriture, liens secondaires)
- Encre `#2A211C` (texte)
- Rouge charte `#E50041` (tampons, actions), `#A80031`
- Timbres : `#E0C18C`, `#C2382B`, `#F2A2A8`, `#F6D50D`

**Typographies (Google Fonts)**
- **Young Serif 400** pour les titres de cartes (serif chaleureux, rond, plus léger qu'Alfa Slab One)
- **Instrument Sans 400 / 600** pour l'interface et le texte, 17 px
- **Caveat 600** pour le mot écrit à la main au verso, en bleu stylo, une ligne par carte

**Traitement photo** : photo au recto de chaque carte, rayon 20 px, bord blanc de 10 px comme un tirage ; lumière de plein jour, ciel bleu, verdure ; jamais de crépuscule.

**3 signatures de mouvement**
1. Retournement d'une carte (recto photo, verso mot + horaires) au clic ou au clavier, 3D léger (500 ms), jamais au survol.
2. Les timbres se « collent » à l'apparition (rotation −4° → 0°, 260 ms) et le cachet daté se tamponne une fois (échelle 1,15 → 1).
3. Survol : la carte se redresse de son léger angle (±1°) et monte de 3 px (200 ms).

**Innovation (une seule) : la liste à emporter**. Sur la page Cave, chaque vin a un bouton « Ajouter à ma liste ». La liste (sans paiement, sans compte) s'affiche comme une carte postale « Ma liste pour la Cave » avec le total indicatif au prix producteur*, l'adresse, les horaires du jour et un QR code ; on l'envoie sur son téléphone ou on l'imprime, et on la montre au comptoir. C'est le substitut honnête à l'e-commerce : on prépare sa visite.

**Hero** : trois cartes postales en éventail légèrement décalé sur fond ciel clair (vignes sous le ciel, table vue de dessus, la boutique), la carte du dessus porte le cachet du jour « Beychac · 16 oct. · Cave ouverte » ; titre Young Serif « Bons baisers de Planète Bordeaux », sous-titre manuscrit « à 20 min de Bordeaux, sortie 5 ».

**Navigation des 4 activités** : en-tête blanc fixe ; sur mobile **et** ordinateur, **barre basse fixe à 4 timbres** (inspirée des Côtes du Rhône) : Syndicat, Cave, Salles, Capsules, chaque timbre portant sa pastille de statut. Sur l'accueil, quatre cartes timbrées, retournables pour lire les horaires.

**Page Location de salles** : chaque salle est une carte postale (photo, nom en Young Serif, timbre rose avec la capacité) ; le formulaire de devis prend la forme d'une **carte-réponse** blanche, champs soulignés comme des lignes d'écriture, case « Type d'événement » en timbres à cocher ; à l'envoi, la carte se tamponne « Bien reçu » avec la date.

**Page Article** : en-tête en grande carte postale (photo + titre), cachet de date de publication, chapô en Instrument Sans 20 px, intertitres en Young Serif, citation écrite en Caveat bleu sur une carte crème, encadré pratique en carte timbrée, articles liés en cartes.

**Photos** : `vg_rows_sky`, `chateau_sky`, `st_emilion`, `white_sun`, `vine_gold`, `rose_top`, `flutes`, `cave_display`, `cave_claret`, `shop_shelves`, `bottles_labels`, `salle_reunion`, `wedding_hall`, `confrerie`, `capsules_red`.

---

### DA 31 · « De la vigne au verre » (nature, producteurs, transmission)

**Fusion** : 16 Institution (beaucoup d'air, page ouverte, hiérarchie nette, sérieux du Syndicat) + **bordeaux.com** (photos lumineuses de vignerons, rayon, fond blanc) + beaujolais.com (bloc « Pendant ce temps-là, dans le Beaujolais » : portraits de producteurs au travail).

**Concept** : le site raconte ceux qui font le vin, de la vigne au verre : grandes photos de nature et de producteurs, masques en arche douce, un serif généreux pour la transmission et la famille. Chaque bouteille de la Cave renvoie à un visage et à un lieu de la Gironde : la qualité-prix devient concrète.

**Palette**
- Blanc `#FFFFFF`, lin très clair `#F7F4EC`
- Vert feuille `#5E7F3A` (accent nature, liens « producteurs ») et vert tendre `#E6EDD8` (fonds)
- Encre `#1F1A17`
- Rouge charte `#E50041`, `#A80031`
- Activités `#E0C18C`, `#C2382B`, `#F2A2A8`, `#F6D50D`

**Typographies (Google Fonts)**
- **Fraunces 600** pour les titres, axe `SOFT` à 100 (empattements arrondis) et `WONK` à 0 ; italique 400 pour un mot d'accent (« de la vigne *au verre* »)
- **Outfit 400 / 500** pour le texte, 17 px

**Traitement photo** : photos en **arche** (rayon 999 px en haut, 16 px en bas) pour les portraits, en rectangle 16 px pour les paysages ; lumière du matin, verts francs, ciel ; portraits de producteurs à hauteur d'yeux, mains et outils en gros plan.

**3 signatures de mouvement**
1. Apparition des arches : le masque s'ouvre de bas en haut (clip-path, 500 ms, une fois).
2. Sur la carte de la Gironde, les points des producteurs s'allument un par un au défilement (40 ms d'écart), puis restent fixes.
3. Survol d'un portrait : la photo passe de 1 à 1,03 et le nom du vin apparaît en dessous (200 ms) ; rien d'autre.

**Innovation (une seule) : « Qui a fait ce vin ? »**. Chaque vin de la Cave (et chaque fiche producteur) est relié à une carte de la Gironde : on clique sur un point, on voit le producteur (photo, commune, appellation, génération, une phrase), ses vins disponibles à la Cave avec leur fourchette de prix producteur*, et l'allée où les trouver. Inversement, depuis un vin, « Rencontrer le producteur ». C'est utile au client (choisir), aux adhérents (être visibles) et au Syndicat (transmission).

**Hero** : à gauche, titre Fraunces « Des producteurs, *des Bordeaux*, une maison. » et deux boutons (« Venir à la Cave », « Louer une salle ») ; à droite, une grande arche avec une vigneronne dans les rangs sous le ciel, et une petite arche en chevauchement (mains dans les grappes).

**Navigation des 4 activités** : en-tête blanc fixe qui devient compact au défilement, 4 activités avec leur pastille de couleur, lien vert « Producteurs », bouton rouge « Devis salles », « Espace adhérent » en lien encadré. Sur l'accueil, quatre arches photo alignées, chacune avec une bande de 8 px dans la couleur de l'activité sous la photo.

**Page Location de salles** : ton « la maison des producteurs ouvre ses portes » ; salles présentées en alternance texte / grande photo arrondie, fiche technique en tableau aéré (capacité, surface, configurations*, équipements*), option « dégustation commentée par un producteur* » mise en avant ; formulaire de devis sur fond vert tendre, champs arrondis 12 px, bouton rouge.

**Page Article** : photo de paysage pleine largeur arrondie, catégorie en pastille verte ou beige, titre Fraunces, chapô Outfit 500 21 px, portrait en arche intégré au texte, citation en Fraunces italique, encadré pratique en lin, articles liés en arches.

**Photos** : `vigneronne`, `vigneron_tablier`, `harvest_crates`, `harvest_cut`, `grapes_hands`, `vg_rows_sky`, `chateau_sky`, `st_emilion`, `white_sun`, `vine_gold`, `bottles_crate`, `stand_femme`, `confrerie`, `seminar_room`, `wedding_table`.

---

### DA 32 · « Grand ouvert » (couleur pleine et accueil par intention)

**Fusion** : 20 Pinceau (chaque activité habite une section de sa couleur, autocollants ronds) + **l'énergie maîtrisée de Michel et Augustin** (rebond, ton enjoué, mot d'emphase coloré) + **coclico.fr** (couleur franche, boutons ronds, navigation toujours visible).

**Concept** : la version la plus joyeuse : de grandes sections pleines dans les couleurs des activités (jaune Capsules, rose Salles, beige Syndicat, rouge Cave) séparées par beaucoup de blanc, des titres ronds et francs, et un accueil qui demande simplement au visiteur ce qu'il vient faire. L'énergie de Michel et Augustin, mais avec une seule police d'affichage, aucun gribouillis et des couleurs déjà présentes dans le logo.

**Palette**
- Blanc `#FFFFFF` (dominant, au moins 60 % de la page)
- Encre `#1E1416`
- Rouge charte `#E50041`, `#A80031`
- Sections pleines : jaune `#F6D50D` (texte encre), rose `#F2A2A8` (texte encre), beige `#E0C18C` (texte encre), rouge Cave `#C2382B` (texte blanc)
- Rose très clair `#FFF0F1` pour les fonds de formulaires

**Typographies (Google Fonts)**
- **Rubik 800** pour les titres (terminaisons légèrement arrondies, joviales sans être enfantines), en minuscules, mot d'emphase en rouge `#E50041`
- **Rubik 400 / 500** pour le texte, 17 px
- Aucune police manuscrite

**Traitement photo** : photos lumineuses et gourmandes, souvent **détourées ou posées dans de grands ronds** sur la couleur de section (verre, bouteille, planche), rayon 24 px pour les autres ; contraste et saturation francs, jamais de filtre.

**3 signatures de mouvement**
1. Boutons et autocollants à rebond court au survol (échelle 1,04, `cubic-bezier(.34,1.5,.64,1)`, 200 ms), repris de M&A, sans rotation.
2. Changement de couleur du fond de l'en-tête selon la section traversée (jaune, rose, beige, rouge clair), transition 300 ms : on sait toujours où l'on est.
3. Au défilement, les ronds photo de chaque section montent de 24 px et s'arrêtent (une fois, 400 ms).

**Innovation (une seule) : l'accueil « Je viens pour… »**. Le hero est une phrase à compléter : « Je suis **[particulier ▾]** et je viens pour **[acheter du vin ▾]** ». Les choix (particulier, producteur adhérent, professionnel ; acheter du vin, louer une salle, acheter des capsules, trouver un document, venir à un événement) réorganisent l'accueil : la bonne section remonte en premier, avec ses horaires du jour et son bouton d'action ; le choix est mémorisé pour la visite suivante. Les trois publics trouvent leur chemin sans espace séparé.

**Hero** : fond blanc, la phrase « Je viens pour… » en Rubik 800 très grand, les deux menus déroulants en pilules de couleur, et à droite un grand rond jaune où est posée une photo lumineuse de rosés vus de dessus (`rose_top`) avec deux autocollants « Cave ouverte » et « 500+ Bordeaux à prix producteur ».

**Navigation des 4 activités** : en-tête fixe dont la couleur suit la section ; **dock bas fixe** de quatre boutons ronds aux couleurs des activités (icône + nom + point de statut) sur mobile comme sur ordinateur, plus un bouton rouge « Devis ». Sur l'accueil, quatre sections pleines successives, chacune avec un titre court (« la Cave, *à prix producteur* », « les salles, *pour 10 à 100 invités* »).

**Page Location de salles** : section rose pleine en tête (« Cinq salles pour *vos grands moments* »), cartes de salles blanches à rayon 24 px sur le rose, capacité en autocollant rond, types d'événements en grosses pilules ; formulaire de devis sur rose très clair, gros champs arrondis, boutons de choix ronds, bouton rouge à rebond ; confirmation « C'est noté ! On vous répond sous 48 h* ».

**Page Article** : bandeau de couleur de la rubrique en tête avec la photo dans un grand rond, titre Rubik 800, chapô Rubik 500 21 px, intertitres avec un mot rouge, citation sur fond jaune pâle, encadré pratique en autocollants ronds (date, heure, lieu, prix), articles liés en cartes colorées.

**Photos** : `rose_pour`, `glass_rose`, `rose_top`, `flutes`, `cheers_white`, `cheers_sky`, `pour_bar`, `groupe_selfie`, `degustation`, `four_bottles`, `capsules_red`, `shop_shelves`, `salle_event`, `wedding_hall`, `meeting_room`.

---

## 4. Tableau de différenciation

| DA | Fusion | Signe visuel majeur | Fond | Typo titres | Navigation fixe | Innovation |
|---|---|---|---|---|---|---|
| 27 À déguster | 20 + beaujolais.com | Cartouches empilés sur photo | Blanc | Montserrat 900 + Rokkitt 600 | En-tête + barre basse « Venir » | Accord mets-vins express |
| 28 Les pastilles | 16 + coclico + bordeaux.com | Grands ronds de couleur, photos en cercle | Crème `#FFFCF4` | Syne 700 | Pilule flottante en haut | « Je passe quand ? » |
| 29 La tablée | 15 + bordeaux.com + M&A | Collage photo arrondi, mot manuscrit | Blanc | Bricolage Grotesque 800 | En-tête + barre de statut | Devis en 3 questions |
| 30 Bons baisers | 07 + bordeaux.com + beaujolais | Cartes postales blanches et timbres | Ciel clair `#F2F7FA` | Young Serif | Barre basse à 4 timbres | Liste à emporter |
| 31 De la vigne au verre | 16 + bordeaux.com + beaujolais | Arches photo, vert nature | Blanc et lin | Fraunces 600 SOFT | En-tête compact | « Qui a fait ce vin ? » |
| 32 Grand ouvert | 20 + M&A + coclico | Sections pleines aux couleurs des activités | Blanc dominant | Rubik 800 | En-tête coloré + dock à 4 ronds | Accueil « Je viens pour… » |

**Recommandation** : présenter 27 en premier (c'est la demande la plus explicite de Cécile, avec ses propres visuels comme preuve), puis 29 et 32 pour la joie et la gourmandise, 28 et 31 pour rassurer le Syndicat, 30 pour prolonger la piste 07 qu'elle a retenue.

---

## Sources

- https://www.beaujolais.com/ (polices, cartouches, palette et navigation relevées dans le navigateur)
- https://www.myfonts.com/fonts/device/rogue-serif/ (Rogue Serif, Rian Hughes, Device)
- https://www.beaujolais.com/wp-content/uploads/sites/2/2020/09/CP-Beaujolais-Nouvelle-Generation-Nouvelle-identite-visuelle-1.pdf (identité 2020)
- https://www.coclico.fr/
- https://www.micheletaugustin.com/
- https://www.bordeaux.com/fr/
- https://www.tariquet.com/
- https://www.vinsdeprovence.com/
- https://www.lepetitballon.com/
- https://www.bonne-maman.com/
- https://lafourche.fr/
- https://www.lesgrappes.com/
- https://www.cotesdurhone.com/fr
- https://www.vinsdeloire.fr/fr
- https://www.maisonmirabeau.com/
- https://www.lillet.com/fr-fr
- Google Fonts (vérifier les axes au moment du build) : Montserrat, Rokkitt, Roboto Serif, Syne, Figtree, Bricolage Grotesque, Caveat, Young Serif, Instrument Sans, Fraunces, Outfit, Rubik, Londrina Solid, Gochi Hand
