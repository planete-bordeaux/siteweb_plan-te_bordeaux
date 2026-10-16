# Planète Bordeaux : recherche d'inspiration et 6 nouvelles directions artistiques

Recherche menée le 14 octobre 2026. Méthode : pages d'accueil et pages clés consultées en direct (navigateur, captures en 1366 px), HTML et CSS récupérés pour relever les polices réellement chargées et les couleurs les plus utilisées. Les cookies non essentiels ont été refusés ou le bandeau masqué. Aucune vérification d'âge n'a été validée : l'écran derrière a été inspecté sans cliquer sur « Entrer ».

Quand une police est notée « (CSS) », elle est relevée dans le code du site. Sinon, c'est une identification visuelle.

---

## 0. Ce qu'il faut retenir de bordeaux.com (CIVB), la famille visée

Relevé dans le code de https://www.bordeaux.com/fr/ :

- **Typographies (CSS)** : **Syne** 400 à 800 (fichiers `Syne-latin-400-800.woff2`) pour les titres en capitales très grasses, et **Edo SZ**, une script au pinceau rouge, pour les mots d'accent (« DE BORDEAUX », « LE VIGNOBLE », « VOTRE BALADE », « ANECDOTES »). Le site est construit sur WordPress, Tailwind 4, Swiper 12 et typed.js (texte qui se tape).
- **Rouge** : `#E50041`. Le CSS contient aussi un **nuancier par couleur de vin**, une vraie base de système :

| Type de vin | Couleur | Fond teinté | Texte |
|---|---|---|---|
| Rouge | `#E50041` | `#FFDBDB` | `#E50041` |
| Rosé / clairet | `#EFAAB9` | `#FFF0FB` | `#D2284D` |
| Blanc sec | `#D4DD69` | `#F9F9D7` | `#6D741A` |
| Blanc doux / liquoreux | `#F8AD26` | `#FFF5E0` | `#BC7900` |
| Crémant | `#E0C18E` | `#FFF4E3` | `#E0C18E` |

  Neutres : `#000000`, `#F5F5F5`, `#E5E5E5`, `#737373`, `#404040`. Beige : `#E0C18E`.
- **Mise en page** : bandeau rouge en haut avec un lien vers l'École du Vin, logo « B » manuscrit, **bord de papier déchiré** sous l'en-tête, hero photographique pleine largeur (portrait de groupe de vignerons avec bouteilles au premier plan, lumière du jour, couleurs franches). Puis cartes d'articles avec pastilles noires (« Pulpe Magazine », « Article »), **macaron rouge rond « Édito du mois »**, carte rouge pleine « Histoires & Anecdotes », carte du vignoble aquarellée et « Pour prolonger votre balade ».
- **Vérification d'âge** : une fenêtre blanche avec le logo, le **choix de langue intégré** (Français, English, 日本語), la phrase « En visitant ce site, je certifie que j'ai l'âge légal… » et **un seul bouton noir « Entrer »**. Le préchargeur montre le logo « B » sur une photo découpée en forme de coup de pinceau, sur fond rouge.
- **Bandeau santé** : seulement en pied de page. Il faudra faire mieux pour Planète Bordeaux, qui veut un bandeau bien visible.
- **Ton** : tutoiement collectif (« On déguste ! », « Rejoignez le crew »), rubriques formulées en verbes.

L'École du Vin de Bordeaux (https://www.ecoleduvindebordeaux.com/fr/) charge les mêmes **Syne + EdoSZ (CSS)**, avec Roboto pour le texte. Le système est donc partagé au sein du CIVB.

---

## 1. Les références retenues (19)

### Région Bordeaux et vin

**1. La Cité du Vin**, https://www.laciteduvin.com/fr et https://www.laciteduvin.com/fr/vos-privatisations
- **Distinctif** : l'en-tête affiche un **statut d'ouverture en direct** (pastille verte « aujourd'hui de 10h à 19h ») et un **onglet rouge fixe « Achetez votre billet »** en haut à droite. Un **rail vertical d'icônes** à gauche donne accès à l'agenda, aux infos, aux billets et au restaurant. Le hero est une photo immersive sombre de l'intérieur, avec une carte « push » rouge en bas à droite (« Ateliers de dégustation → Je réserve »).
- **Typographies (CSS)** : **Supra**, plus des polices d'icônes et de motifs maison (« Pattern Cite du Vin »).
- **Palette (CSS)** : bleu nuit `#1A232D`, framboise `#D42A4E`, bordeaux `#AF2240`, vert d'eau `#15AF9C`, gris `#EBEEF2`. Les boutons changent de couleur selon la thématique.
- **Privatisation** : les espaces sont nommés d'après les **contenants du vin** (salles Amphore, Kylix, Canthare, Dolia, Salmanazar, Melchior, Salle impériale). Chaque espace a son bouton « Découvrir », la capacité est donnée « de 10 à 1 500 personnes », les **photos HD sont téléchargeables** par espace et les ateliers de dégustation sont proposés en team building.
- **À reprendre** : le statut « Ouvert maintenant » dans l'en-tête pour La Cave, et un CTA persistant unique par profil (« Demander un devis » pour les salles). Nommer les salles de Planète Bordeaux d'après les formats de bouteille (Magnum, Jéroboam…) ou des termes du chai. Prévoir des visuels téléchargeables pour les organisateurs.

**2. Château Les Carmes Haut-Brion**, https://www.les-carmes-haut-brion.com/fr
- **Distinctif** : la page d'accueil est un **triptyque en chiffres romains géants** (I « Regards », II, III « Caractères ») posé sur une photo monochrome grise. Grandes capitales serif façon gravure, beaucoup de vide.
- **Vérification d'âge** : écran anthracite texturé, gravure du château au trait blanc, bouton fin « ENTRER ». À ne pas reprendre : la vérification d'âge y est **fusionnée avec le consentement cookies**, ce que la CNIL déconseille.
- **À reprendre** : numéroter les 4 activités comme des chapitres (I à IV), avec un grand chiffre comme repère de navigation.

**3. Vins de l'Entre-deux-Mers**, https://vinsentredeuxmers.com
- **Distinctif** : fond noir intégral, **vidéo aérienne cadrée avec de larges marges** (pas en plein écran), petit monogramme en haut à gauche. La navigation est très fine et intègre les couleurs de vin comme rubriques (« Terroir, Rouge, Blanc, Œnotourisme, Vignerons »). Accroche : « Ici, l'Homme est un terroir ».
- **Typographies (CSS, Adobe Fonts)** : **PF Marlet Display** (serif de titrage) et **Gravesend Sans** (capitales géométriques).
- **À reprendre** : la vidéo dans un cadre (plus éditorial que le plein écran) et des rubriques nommées par couleur de vin pour La Cave.

**4. Vins du Médoc**, https://www.medoc-bordeaux.com
- **Distinctif** : la vérification d'âge se fait **en plein écran sur une vidéo voilée de prune**, avec un monogramme géant « M' » et un **bouton pilule partagé OUI | NON**.
- **Typographies (CSS, Adobe Fonts)** : **Baskerville URW** et **Brandon Grotesque**.
- **Palette (CSS)** : magenta `#D92D89`, prune `#550A38` / `#46152E`, lin `#EAE9E0`.
- **À reprendre** : le contrôle d'âge en pilule Oui/Non, compact et lisible, et un monogramme fort (un « P » ou un « PB » pour Planète Bordeaux).

**5. Maison du Vin de Saint-Émilion**, https://www.maisonduvinsaintemilion.com. C'est le cas le plus proche de La Cave des Bordeaux.
- **Distinctif** : la promesse est « **au prix de la propriété** ». Le menu contient « **Une envie ? Un vin !** », une **entrée par l'envie ou l'occasion** plutôt que par l'appellation. Les rubriques « Le salon dégustation » et « Formations école du vin » sont reliées à la cave.
- **Vérification d'âge** : un carré crème avec un logo sur un carré rouge, et un bouton rouge pleine largeur « ENTRER ».
- **À reprendre** : l'entrée par envie (« pour un barbecue », « à offrir », « moins de 10 € »), mais **sans panier** : la fiche vin se termine sur « Disponible en cave, venez la goûter ». Le slogan « 500 références au prix producteur » doit être visible tout de suite.

**6. Vins de Bordeaux, Médoc, Saint-Émilion, Pessac-Léognan : contre-exemples utiles**
- https://www.vins-saint-emilion.com : Playfair Display et Open Sans, framboise `#EC3354`, base Bootstrap. https://www.pessac-leognan.com : Sorts Mill Goudy et Poppins. Ces sites sont corrects mais génériques, ce qui montre l'écart que Planète Bordeaux peut creuser.

### Interprofessions françaises et étrangères

**7. Champagne (Comité Champagne)**, https://www.champagne.fr/fr
- **Distinctif** : la fenêtre d'âge **précède tout contenu** et pose la question « Avez-vous l'âge légal requis ? » avec **Oui / Non**. « Non » renvoie hors du site, et le message de modération figure **dans la fenêtre même**. La navigation principale est faite de **verbes** (Découvrir, Visiter, Déguster, Approfondir, Engagements, Magazine). Une navigation secondaire séparée contient **Media room, FAQ, Glossaire, Contacts, Espace Pro**. L'accueil se termine sur un bandeau-slogan : « Il n'est Champagne que de la Champagne ».
- **Typographies (CSS)** : **Domaine** (serif Klim) avec **Gotham**, plus une police maison « civc ».
- **Palette (CSS)** : or `#B69E64` / `#917A42`, gris `#333333`, `#E6E6E6`.
- **À reprendre** : le texte de modération dans la fenêtre d'âge, une barre utilitaire séparée pour les producteurs (« Espace adhérents » ou « Pro »), et un glossaire (Planète Bordeaux a déjà un lexique).

**8. Cognac (BNIC)**, https://www.cognac.fr
- **Distinctif** : **4 verbes en capitales condensées** forment toute la navigation (**DÉCOUVRIR · VISITER · DÉGUSTER · S'ENGAGER**), avec au-dessus une barre utilitaire minuscule (Actualités, BNIC, Presse…) et un **onglet rouge « ESPACE PRO »**. Le hero est un ciel crépusculaire avec deux lignes centrées : « UN PRODUIT / UNE EXPÉRIENCE ».
- **Typographies (CSS)** : **Oswald**, **Fjalla One**, **Castoro Titling**, **DM Sans**, **Inter**, plus des polices de campagne (**Gasoek One**, **Oooh Baby**, Vibur).
- **Palette (CSS)** : vert cognac `#046049`, brique `#B54535`, jaune `#FFC53F`, crème `#FFF9F0`.
- **À reprendre** : c'est le **modèle le plus direct pour les 4 activités de Planète Bordeaux**. On peut écrire une navigation en 4 verbes : *S'informer* (Syndicat), *Déguster et acheter* (Cave), *Recevoir* (Salles), *Capsuler* (Capsules), avec un onglet rouge « Espace producteurs » à part.

**9. Vins de Loire (InterLoire)**, https://www.vinsdeloire.fr/fr
- **Distinctif** : l'intro montre « Vins de Loire » en **serif italique très grasse, géante et navy, posée sur une vidéo drone du fleuve**. La vérification d'âge est en plein écran crème avec le logo « Loire » à point rond, la question en serif italique et **deux boutons contour « Oui » / « Non »**, le message santé en pied.
- **Typographies (CSS)** : **Albra** (serif display, version d'essai chargée en production) et **Poppins**.
- **Palette (CSS)** : vert profond `#062A10`, navy `#2D3875`, or sable `#D1B986`, crème `#F2F1EC`, rose `#F4BFD9`.
- **À reprendre** : le grand titre typographique superposé à la vidéo, et une fenêtre d'âge qui ressemble à une page de marque plutôt qu'à une boîte de dialogue.

**10. Vins de Provence (CIVP)**, https://www.vinsdeprovence.com/fr
- **Distinctif** : la vérification d'âge est une **carte crème** qui porte le logo, la mention « ÂGE LÉGAL » et deux boutons navy (« J'ai l'âge légal » / « Je n'ai pas l'âge légal »). La barre utilitaire contient **« ADHÉRENTS »** (accès producteurs) et « Observatoire mondial du rosé ». Les actualités ont des **pavés de date saumon** qui chevauchent la photo (« 15–17 mars 2026 »). Les blocs de contenu sont des cartes crème posées sur des photos de vignes.
- **Palette (CSS)** : aubergine `#1A0F1E`, navy `#263C8F`, saumon `#E5AC9B` / `#F8C4AF`, crème `#F3EDE1`, sauge `#879E82`.
- **À reprendre** : le lien « Adhérents » dans la barre utilitaire, et les dates en pavé coloré qui chevauche la photo pour l'agenda et les actualités.

**11. Vins Rhône (Inter Rhône)**, https://www.vins-rhone.com/fr
- **Distinctif** : la vérification d'âge demande l'**année de naissance à saisir (AAAA)**. C'est plus contraignant ; à éviter pour un lieu grand public, mais utile si l'on veut une preuve plus forte. Le menu est un burger vertical à gauche, avec la recherche mise en avant dans le hero.
- **Typographies (CSS)** : **Josefin Sans**.
- **Palette (CSS)** : oxblood `#701512`, presque noir `#1A0000`, safran `#FABE5A`, pêche `#FFE2B3`, olive `#4D6100`.

**12. Bourgogne (BIVB)**, https://www.bourgogne-wines.com
- **Distinctif** : les **Climats** (patrimoine UNESCO) sont mis en avant, avec l'outil **Bourgogne Maps (plus de 500 cartes)**, une « Cave de prestige », des chiffres clés en infographie, et des accès séparés en en-tête (« professional access », « Educator Area », « extranet »).
- **Typographies (CSS)** : Roboto et Fritz (serif). **Palette** : ambre `#A16B01`, bordeaux `#9D0034`.
- **À reprendre** : des ressources pour les producteurs regroupées dans un bloc « Ressources et documents » (cahiers des charges, chiffres clés, formulaires capsules).

**13. Wines of Portugal (ViniPortugal)**, https://www.winesofportugal.com
- **Distinctif** : un paysage du Douro en plein écran, un logo-monogramme « P » rouge à motifs d'azulejo, une accroche en capitales sur trois lignes, et le monogramme répété comme bouton flottant.
- **Typographies (CSS, Adobe Fonts)** : **Soho** (slab) et **Hero New**. **Palette** : rouge `#BA2229`, noir `#1A1919`.
- **À reprendre** : un monogramme motif répétable, utilisable comme bouton, cachet ou fond.

**14. Napa Valley Vintners**, https://napavintners.com
- **Distinctif** : la navigation sépare nettement **Trade / Press / Membership** du contenu grand public, avec un appel au magazine papier juste sous le hero.
- **Typographies (CSS)** : Bodoni, Manrope et Proxima Nova.

### Sites vin primés et caves à forte identité

**15. Klimt Wine (Esterházy)**, https://klimtwine.com/en. Awwwards Honorable Mention, juillet 2026, agence Dops.
- **Distinctif** : le **préchargeur est un verre de vin qui se remplit** jusqu'au pourcentage de chargement (« Passion and culture loading… »). Le hero montre une **bouteille en 3D qui tourne au scroll**, posée sur un vieux cep tortueux, sur fond gris chaud. Le titre géant en serif très fine (« Where Art Meets… ») est coupé par le bas de l'écran. Une **pilule fixe « Our Wines » centrée en bas** sert de navigation produit, et une navigation texte minuscule est placée en haut à gauche.
- **À reprendre** : le verre qui se remplit comme indicateur, que l'on peut réutiliser pour le chargement, la capacité d'une salle ou une jauge. La pilule fixe en bas d'écran peut porter le CTA contextuel (« Venir à la cave » ou « Demander un devis »).

**16. Pasqua Wines**, https://www.pasqua.it/en/. Awwwards Site of the Day (8 juin 2023) et Site of the Month, agence Adoratorio.
- **Distinctif** : une ouverture façon générique de film (« PASQUA WINES PRESENTS ») qui mélange une sans-serif et une serif en capitales, sur un **brun olive `#6E6548`** avec un seul accent **rouge orangé `#C1380F`**. Le récit est en plein écran avec de la 3D, et le jury Awwwards note l'animation à 8,6.
- **À reprendre** : une palette réduite à deux tons, et la mise en scène en séquences pour un lieu à raconter.

**17. Noble Rot**, https://noblerot.co.uk. Restaurants et magazine, Londres.
- **Distinctif** : la page est **encadrée d'un épais filet noir** comme une planche imprimée. Logo script au pinceau, **couverture du magazine comme hero**, trois boutons contour (« Tell me more », « Reserve a table », « Show me the magazine ») et une **barre de navigation basse** qui court sous le cadre.
- **À reprendre** : traiter les actualités de Planète Bordeaux comme un magazine (couverture du mois), et proposer trois CTA de même poids pour trois publics.

**18. Feudi di San Gregorio**, https://feudi.com
- **Distinctif** : le hero est une **illustration dessinée** (des mains tenant deux bouteilles) sur fond presque noir, avec des chapitres numérotés et un titre en capitales serif fines.
- **À reprendre** : l'illustration au trait pour les pages de service, comme les capsules CRD ou le plan d'accès, là où la photo est pauvre.

**Autres repères vus sans fiche** (via siiimple.com/category/winery-vineyard) : Château Margaux (blason doré gravé, menu en 3 colonnes), Ornellaia (crème et blason), Jordan Winery (bord de papier déchiré vers la photo, un procédé partagé avec bordeaux.com).

### Lieux de réception et parcours de devis

**19. Châteauform'**, https://www.chateauform.com/fr et `/fr/brief/`
- **Distinctif** :
  - Le hero est une photo d'intérieur avec un **titre serif** et un **accent en italique rouge** (« pour *tous vos événements d'entreprise* »).
  - Des **onglets par type d'événement** (Séminaire résidentiel · à la journée · Dîner/Cocktail · Événementiel · Formation) sont branchés à une **barre de recherche Où / Date / Participants**.
  - Dans l'en-tête, le numéro de téléphone est affiché en clair et un bouton pilule sombre dit « **Envoyer mon brief** ».
  - Les cartes de lieu indiquent « **120 Participants** », « **à 50 min de Paris** » et « À partir de 290 € HT par participant/jour tout compris ».
  - Un **tableau « Tout compris » face à la concurrence**, avec des coches.
- **Parcours de devis** : la promesse « Partagez votre brief en **2 min**, recevez une proposition gratuite et personnalisée en **24 h** », un **indicateur de progression circulaire en %**, un formulaire en plusieurs étapes sur fond crème et une **barre basse fixe** « Préférez-vous un échange en direct ? Téléphone · WhatsApp · Réserver un appel ».
- **À reprendre** : tout le parcours, adapté à Planète Bordeaux.
  - Étape 1 : type d'événement (séminaire, mariage, réception, soirée d'entreprise).
  - Étape 2 : date, souple ou fixe.
  - Étape 3 : nombre d'invités.
  - Étape 4 : options (traiteur, dégustation par La Cave, hébergement).
  - Étape 5 : coordonnées.
  - Autour : la promesse « réponse sous 48 h », l'accès « à 20 min de Bordeaux, RN89 sortie 5 » et la barre « Appeler / Être rappelé ».

**Complément : Privateaser**, fiche Cité du Vin (https://www.privateaser.com/lieu/10848-la-cite-du-vin)
- Une fiche lieu bien normalisée : onglets Présentation / Infos utiles / Accès / Avis, résumé (prix « Sur devis », « Jusqu'à 300 pers. », privatisation « Complète »), **pictos d'équipements** (projection, sono, micro, Wi-Fi, vestiaire, parking, paperboard) et accès en transports.
- **À reprendre** : la fiche salle avec les équipements en pictos et le bloc « Accès ».

### Styles Refero utiles (https://styles.refero.design, recherche « wine »)

- **Fallen Grape** (fallengrape.com) : crème `#ECE0D2`, encre noyer `#573D21`, terracotta `#E3A36E`, sauge `#D8DEB7`. Serif Romie (substitut : Fraunces) avec une sans condensée en capitales. Angles droits, aucune ombre, filets bruns de 1 px.
- **Incommonwith** : une seule encre oxblood `#4A0A05` sur crème `#FAFAF9`, serif Caslon Ionic avec Mier A. Pas de bouton plein, seulement des liens soulignés, et une étiquette latérale reliée au contenu par un filet.
- **Daylit** : « wine ink » `#4D1520`, fond parchemin `#FBF9F6`, accent citron `#FAFFA7`, badges en mono (Geist Mono) en pilule. Le bordeaux sert de couleur de texte par défaut.
- **Redbrick Coffee** : un seul rouge brique `#E82C2A` sur blanc, serif display fine (Editorial Old) de 100 à 150 px, micro-libellés en mono et **boutons uniquement en contour**.
- **Slab** : hero `#42022E` (« midnight wine »), un seul accent corail `#FF4143` et des surtitres de 12 px en capitales espacées.

---

## 2. Techniques des pages fournies (bonus, résumé)

- **Guide « 4 repos GitHub effets visuels »** (guides.0xloucash.xyz) :
  - **ShaderGradient** : dégradés 3D animés, générateur sur shadergradient.co.
  - **Liquid Logo** (`@paper-design/shaders-react`, composant `LiquidMetal`) : logo en métal liquide.
  - **Liquid Glass JS** : verre réfractif façon Apple, WebGL 2.
  - **React Three Fiber** avec drei : 3D.
  - Le guide recommande lui-même de **limiter ces effets à une seule section**, surtout sur mobile.
- **Scrolltide** (scrolltide.co) : un catalogue payant de prompts et templates pilotés par le scroll (GSAP, Lenis, Framer Motion, Three.js, shaders). Effets utiles ici :
  - *Reveal Gallery* et *Overlap Reel* : révélations de photos au scroll ;
  - *Image Trail* : traînée d'images derrière le curseur ;
  - *Fluted Glass* : verre cannelé, qui évoque un verre à vin ou une vitrine ;
  - *Step Path* et *Step Accordion* : parcours en étapes, utiles pour le devis ;
  - *Intro Loader*, *Grainy Carousel*, et des shaders en dégradé maillé ou halftone.
- **Prompt Motion** (prompt-motion.com) : une galerie de motion design générée par Claude, classée par catégories. Les plus pertinentes ici sont *Kinetic type* (97 entrées), *Photos*, *Shapes* et *Particles*. Les techniques citées sont Three.js, HTML/SVG, Remotion et des styles risographie ou pixel. C'est utile pour les titres animés et les vidéos courtes des réseaux sociaux.
- **Refero Styles** : chaque style est livré avec un DESIGN.md (couleurs, typographies, composants) directement exploitable. Les styles « vin » trouvés sont listés plus haut.

---

## 3. Enseignements transverses pour Planète Bordeaux

1. **Vérification d'âge**
   - Le format le plus courant et le plus lisible est **Oui / Non**, en deux boutons ou une pilule partagée (Champagne, Loire, Médoc, Provence). Le bouton unique « Entrer » est utilisé par bordeaux.com, Saint-Émilion et Carmes.
   - Le **message santé doit figurer dans la fenêtre même** (Champagne, Rhône).
   - Le **choix de langue peut s'y intégrer** (bordeaux.com).
   - À éviter : fusionner la vérification d'âge avec le consentement cookies (Carmes), et la saisie de l'année de naissance (Rhône), trop contraignante.
2. **Bandeau santé « bien visible »** : aucun site de référence ne le rend vraiment visible, puisqu'il est presque toujours en pied de page. Proposition : une **barre fixe fine en bas d'écran** ou intégrée au bandeau supérieur, dans la typo de la DA, jamais masquable. C'est un élément différenciant à assumer.
3. **Producteurs** : l'usage dominant est un **lien ou onglet séparé dans une barre utilitaire** : « Espace Pro » (Champagne, Cognac), « Adhérents » (Provence), « professional access » (BIVB). Pour Planète Bordeaux : « **Espace adhérents** » pour le Syndicat et « **Capsules CRD** » dans la même barre.
4. **Faire venir à la cave** : le statut d'ouverture en direct (Cité du Vin), la promesse prix (« au prix de la propriété »), l'entrée par l'envie (Saint-Émilion) et l'accès exprimé en minutes (Châteauform').
5. **Devis** : la promesse de délai, un formulaire par étapes avec progression, un canal direct toujours visible, des capacités par configuration, les équipements en pictos et des photos téléchargeables (Châteauform', Cité du Vin, Privateaser).
6. **Loi Evin** (à faire valider juridiquement)
   - Les contenus liés au terroir, au patrimoine, au savoir-faire et à l'œnotourisme sont admis.
   - En revanche, **pas d'association de l'alcool à la réussite sociale, à la fête ou à la performance**.
   - Les visuels de réception (salles) doivent montrer **le lieu et l'organisation** plutôt que des verres levés. C'est surtout vrai pour la DA « Guinguette » ci-dessous.

---

## 4. Six nouvelles directions artistiques

Rappel des pistes déjà présentées, que l'on évite : 20 Pinceau, 07 Cartes postales, 16 Institution, 15 Assemblage.
Toutes les DA ci-dessous gardent le rouge `#E50041` comme couleur de marque et s'inscrivent dans la famille bordeaux.com.

---

### DA 21 · « Sortie 5 » (signalétique)

**Concept.** Planète Bordeaux est d'abord un lieu où l'on se rend, en sortant de la RN89 à la sortie 5. Le site emprunte le langage des panneaux routiers et des **panneaux touristiques marron des autoroutes françaises** (le système d'illustrations de Jean Widmer, années 1970) pour orienter chaque public vers la bonne porte.

**Références.**
- Cognac.fr : navigation en 4 verbes et onglet « Espace Pro ».
- Cité du Vin : statut d'ouverture en direct et rail d'icônes.
- Châteauform' : « à 50 min de Paris ».
- La signalétique autoroutière française (pictogrammes, panneaux marron).

**Palette.**

| Rôle | Hex |
|---|---|
| Rouge marque | `#E50041` |
| Marron touristique | `#6B4A35` |
| Blanc panneau | `#FFFFFF` |
| Noir bitume | `#141414` |
| Jaune chantier (alertes, horaires exceptionnels) | `#FFC629` |
| Gris glissière | `#C9CCCF` |
| Vert « ouvert » | `#1E8E4E` |

**Typographies Google Fonts.**
- **Overpass**, graisses 800 et 900 en titres. Cette police est dérivée de la Highway Gothic des panneaux.
- **Overpass** 400 et 600 pour le texte.
- **Overpass Mono** pour les horaires, distances et capacités.

**Traitement photo.** Photos franches en lumière du jour, **cadrées dans des panneaux à coins arrondis de 12 px avec un liseré blanc de 4 px** comme un panneau. Les 4 activités ont chacune un **pictogramme blanc au trait épais** (grappe, bouteille, salle, capsule) dessiné dans l'esprit Widmer.

**Motion (3 signatures).**
1. **Panneau qui bascule** : au survol, une carte d'activité pivote de 8° sur son axe vertical, comme un panneau sur son mât, avec une ombre portée.
2. **Afficheur à volets** (split-flap) pour « Ouvert maintenant · ferme à 19h » et pour les compteurs (« 500 références »).
3. **Route au scroll** : une ligne de marquage blanche en pointillés défile verticalement le long de la page et mène au bloc « Venir », où une flèche de sortie apparaît.

**Hero.** Un grand **panneau de sortie** rouge porte « **Planète Bordeaux** » et en dessous « Beychac-et-Caillau · Sortie 5 ». Quatre **panneaux directionnels** empilés pointent chacun vers une activité avec une flèche : ← Syndicat des AOP · ↑ La Cave des Bordeaux · → Location de salles · ↗ Capsules CRD. À droite, la photo du bâtiment dans un cadre de panneau. En haut, une barre jaune fine et toujours visible porte le message santé.

**Navigation des 4 activités.** Une barre de 4 panneaux colorés : marron pour la Cave (tourisme), rouge pour les Salles, noir pour le Syndicat et blanc à contour pour les Capsules (pro). Chacun a son pictogramme, et la barre se fige en haut au scroll. La barre utilitaire contient « Espace adhérents », « Horaires » (pastille verte en direct) et « Itinéraire ».

**Page Location de salles.**
- Chaque salle est un **panneau d'information** : nom, puis capacités en Overpass Mono avec des pictos de configuration (théâtre 120 · banquet 80 · cocktail 150), puis les pictos d'équipements à la manière de Privateaser.
- Le formulaire de devis est un **itinéraire en 5 étapes**, comme les sorties d'une route numérotées 1 à 5, avec une barre de progression façon pointillés de route.
- Une barre basse fixe propose « Appeler » et « Être rappelé ».

**Page Article d'actualité.** L'en-tête est un **panneau marron** (rubrique et date en Mono), suivi d'un titre en Overpass 900. La colonne de texte fait 680 px de large. En marge, un « panneau de rappel » renvoie vers l'activité liée (« Cet événement a lieu en salle Magnum → »).

**Vérification d'âge.** Un écran noir bitume, un panneau rond barré du chiffre « 18 » en clin d'œil, la question « Avez-vous l'âge légal pour consommer de l'alcool ? » et les boutons [Oui] [Non]. Le message santé apparaît en jaune.

---

### DA 22 · « Nuancier des robes »

**Concept.** Le site reprend le nuancier des couleurs de vin déjà présent dans le CSS de bordeaux.com (rouge, clairet, blanc sec, blanc doux, crémant) et en fait l'ossature. Chaque activité, chaque rubrique de la cave et chaque appellation a sa **robe** : des aplats francs et des teintes douces, comme un nuancier d'imprimeur.

**Références.**
- Tokens CSS de bordeaux.com (`--color-rouge`, `--color-clairet`, `--color-blanc-sec`…).
- Pasqua : une palette réduite à deux tons.
- Daylit (Refero) : le bordeaux comme couleur de texte.
- Entre-deux-Mers : rubriques Rouge et Blanc.

**Palette.**

| Rôle | Hex |
|---|---|
| Rouge | `#E50041` |
| Fond rouge | `#FFDBDB` |
| Clairet | `#EFAAB9` |
| Fond clairet | `#FFF0FB` |
| Texte clairet | `#D2284D` |
| Blanc sec | `#D4DD69` |
| Fond blanc sec | `#F9F9D7` |
| Texte blanc sec | `#6D741A` |
| Blanc doux | `#F8AD26` |
| Fond blanc doux | `#FFF5E0` |
| Texte blanc doux | `#BC7900` |
| Crémant | `#E0C18E` |
| Fond crémant | `#FFF4E3` |
| Encre (texte, à la place du noir) | `#2A0A12` |

Attribution des robes par activité :
- Syndicat : rouge (Bordeaux Supérieur).
- Cave : clairet.
- Salles : crémant (la fête et l'accueil).
- Capsules : blanc sec (le côté technique et frais).

**Typographies Google Fonts.**
- **Syne** 700 et 800 pour les titres, en capitales serrées à −0,02 em : c'est le lien direct avec bordeaux.com.
- **Hanken Grotesk** 400 et 600 pour le texte.
- Les étiquettes de nuancier sont en **Hanken Grotesk 600** en capitales espacées (« ROBE N°03 · BLANC SEC »).

**Traitement photo.** Photos **teintées en duotone** dans la robe de la section : la photo est en niveaux de gris, multipliée par la couleur. Au survol, la photo revient en couleur naturelle. Les bouteilles sont détourées sur fond teinté.

**Motion (3 signatures).**
1. **Versement** : à chaque changement de section, la couleur de fond monte du bas comme un vin versé dans un verre, avec un bord supérieur ondulé en SVG animé.
2. **Pastilles de nuancier** : les cartes sont empilées comme un éventail de Pantone, et elles s'ouvrent en éventail au survol ou au scroll.
3. **Le fil de couleur** : un trait de 6 px dans la robe courante suit la position de lecture en haut de l'écran, comme barre de progression.

**Hero.** Un écran divisé en **5 bandes verticales**, une par robe. Au survol d'une bande, elle s'élargit pour révéler sa photo et son entrée (la bande Clairet s'ouvre sur « La Cave des Bordeaux · 500 références au prix producteur »). Le titre en Syne 800 qui traverse les bandes : « TOUTES LES COULEURS DE BORDEAUX ». Le message santé est posé sur la bande inférieure en encre `#2A0A12`.

**Navigation des 4 activités.** Quatre **pastilles de nuancier** dans l'en-tête, avec un rond de couleur et un intitulé. La page active prend tout le fond teinté de sa robe. L'« Espace adhérents » est une pastille encre.

**Page Location de salles.**
- Fond crémant. Chaque salle est une **carte-nuancier** avec un grand aplat, le nom, le nombre de m² et un mini-graphique en barres de capacité selon la configuration.
- Le **formulaire de devis est une suite de puces de couleur** : chaque réponse donnée colore une pastille de la barre de progression.
- Le CTA unique est « Demander un devis », en rouge sur crémant.

**Page Article d'actualité.** L'en-tête est un aplat dans la robe de la catégorie (agenda = blanc doux, syndicat = rouge…). Le titre est en Syne 800 et le chapeau en Hanken 20 px. Les citations sont mises en exergue dans un bloc de la robe avec une grande guillemet Syne. En fin d'article, « Dans la même robe » propose 3 articles.

**Vérification d'âge.** Les 5 bandes de couleur sont fermées comme un rideau, avec au centre le logo, la question et la pilule Oui | Non. Quand on répond « Oui », les bandes s'écartent pour ouvrir le site.

---

### DA 23 · « Kiosque » (magazine)

**Concept.** Planète Bordeaux devient une publication : chaque mois, l'accueil est une **couverture** et les 4 activités sont les **rubriques** d'un magazine du vin de Bordeaux. Le ton est rédactionnel, propice au référencement naturel et aux moteurs génératifs, avec un nombre et une date pour chaque numéro.

**Références.**
- Noble Rot : page encadrée, magazine en hero, 3 boutons contour.
- bordeaux.com : « Pulpe Magazine », « Édito du mois », « Le Mag ».
- Incommonwith et Redbrick (Refero) : une seule encre, liens soulignés, serif display.
- Slab : surtitres de 12 px en capitales.

**Palette.**

| Rôle | Hex |
|---|---|
| Papier journal | `#F4F0E8` |
| Encre | `#151313` |
| Rouge | `#E50041` |
| Oxblood (titres secondaires) | `#4A0A05` |
| Clairet (surlignage) | `#EFAAB9` |
| Gris filet | `#CFC8BC` |

**Typographies Google Fonts.**
- **Instrument Serif** (regular et italique) pour les titres, de 72 à 160 px, avec interlignage à 0,95.
- **Instrument Sans** 400, 500 et 600 pour le texte et l'interface.
- **DM Mono** pour les numéros, dates et folios (« N°14 · OCTOBRE 2026 · P. 03 »).

**Traitement photo.** Une photo de couverture **portrait, au cadrage serré**, avec titres superposés comme en kiosque. Ailleurs, photos rectangulaires à **coins vifs avec légende en Mono sous chaque image** (crédit et lieu). Léger grain argentique uniforme.

**Motion (3 signatures).**
1. **Feuilletage** : le passage d'une rubrique à l'autre se fait par une transition de page (View Transitions API), où le nouveau contenu glisse en tournant légèrement depuis la droite.
2. **Titres en cinétique typographique** : les mots du titre montent ligne par ligne, coupés par un masque. On peut s'inspirer de la catégorie *Kinetic type* de Prompt Motion.
3. **Surligneur** : les mots-clés du chapeau se surlignent en clairet au moment où ils entrent dans l'écran.

**Hero.** La **couverture du numéro du mois** occupe toute la page dans un **cadre noir de 10 px** (comme Noble Rot). On y trouve le logo-titre « Planète Bordeaux » en Instrument Serif géant, une photo plein cadre et les « titres de une » sur les côtés (« La Guinguette revient », « 3 Crémants à moins de 12 € », « Mariage d'automne : la salle Jéroboam »). Le **message santé est imprimé sur la couverture**, comme une mention légale de magazine. En bas, trois boutons contour : *Lire le numéro* · *Venir à la cave* · *Réserver une salle*.

**Navigation des 4 activités.** Un **sommaire** fixe en haut en DM Mono (« 01 Syndicat · 02 La Cave · 03 Salles · 04 Capsules »). En ouvrant le menu, on voit un vrai sommaire en double page avec numéros de page et vignettes. L'« Espace adhérents » s'appelle « Abonnés » en clin d'œil, ou garde « Adhérents ».

**Page Location de salles.** Mise en page de **reportage** : une double page par salle, avec une grande photo, un texte d'ambiance en serif et une **fiche technique en encadré** (Mono : m², capacités, équipements). Le devis prend la forme d'un **« courrier des lecteurs »** : un formulaire par étapes en Instrument Sans sur papier, avec la promesse « Réponse sous 48 h » en surtitre et la barre basse « Appeler · Être rappelé ».

**Page Article d'actualité.** C'est la page vitrine de cette DA.
- Surtitre de rubrique en Mono rouge, titre Instrument Serif en 96 px, chapeau en italique, signature et date, temps de lecture.
- Lettrine, colonne de texte de 640 px, notes en marge à droite (glossaire du vin au survol).
- Images pleine largeur avec légende Mono.
- En fin d'article, « À lire aussi dans ce numéro ». Données structurées `NewsArticle`.

**Vérification d'âge.** Une **fausse couverture fermée** : le logo, « Numéro réservé aux personnes majeures », la question et Oui / Non. La réponse « Oui » ouvre la couverture.

---

### DA 24 · « Chai technique » (plans et cotes)

**Concept.** Le site emprunte le langage du **plan d'architecte et de la fiche technique de cuverie** : traits fins, cotes, grilles, jauges. Cette DA parle d'abord aux professionnels (producteurs, capsules CRD, organisateurs de séminaires), mais reste accueillante grâce au rouge et à la photo.

**Références.**
- Cité du Vin : espaces détaillés et photos téléchargeables.
- Privateaser : équipements en pictos.
- Klimt : le verre qui se remplit, réinterprété en jauge.
- BIVB : cartes et chiffres clés.
- Châteauform' : capacité en gros chiffre.
- Le style *industrial-brutalist* (grille stricte, échelle typographique contrastée).

**Palette.**

| Rôle | Hex |
|---|---|
| Béton clair (fond) | `#E6E3DC` |
| Calque blanc | `#FAFAF7` |
| Inox | `#A9AEB2` |
| Encre plan | `#1B1F22` |
| Rouge (cotes, accents) | `#E50041` |
| Bleu tirage (lignes de plan, à 30 % d'opacité) | `#2F4A6D` |

**Typographies Google Fonts.**
- **Big Shoulders Display** 800 et 900 pour les titres, en capitales condensées très hautes.
- **IBM Plex Sans** 400 et 500 pour le texte.
- **IBM Plex Mono** 400 et 500 pour les cotes, capacités, références capsules et horaires.

**Traitement photo.** Photos d'architecture et de matières (cuves, béton, tables dressées vides, capsules en gros plan) avec un **contraste légèrement désaturé**, posées sur une **grille millimétrée** fine. Chaque photo porte un **repère de cote** (une ligne fléchée et une mesure en Mono) et un numéro de planche (« PL. 04 »).

**Motion (3 signatures).**
1. **Tracé de plan** : au scroll, les plans de salle et le plan d'accès se dessinent trait par trait (SVG `stroke-dashoffset`).
2. **Jauge de cuve** : les capacités et les chiffres (500 références, 300 m², 120 couverts) s'affichent dans une jauge verticale qui se remplit de rouge, avec un compteur Mono.
3. **Bascule de configuration** : sur un plan de salle, un sélecteur Théâtre / Classe / Banquet / Cocktail réorganise les chaises et tables en animation fluide (FLIP), et la capacité se met à jour.

**Hero.** Une **axonométrie du site de Beychac**, ou à défaut une photo aérienne avec calque de plan. Les 4 bâtiments ou zones sont repérés (A Syndicat, B La Cave, C Salles, D Capsules) avec des lignes de rappel et des étiquettes Mono. Le titre en Big Shoulders : « PLANÈTE BORDEAUX — 4 SERVICES, UN SEUL LIEU ». Un cartouche d'architecte en bas à droite contient l'adresse, la sortie 5, les horaires du jour et le message santé.

**Navigation des 4 activités.** Des **onglets de classeur technique** (A · B · C · D) en Mono, avec le nom en Plex Sans. L'onglet actif est rouge. La barre utilitaire contient « Espace adhérents », « Documents » (cahiers des charges, formulaires) et « Commande capsules ».

**Page Location de salles.**
- Chaque salle a son **plan interactif** avec le sélecteur de configuration, sa fiche « planche » (surface, hauteur sous plafond, lumière du jour, accès PMR, équipements en pictos au trait) et ses photos téléchargeables.
- Le formulaire de devis est présenté comme un **bon de commande technique** en 5 étapes numérotées avec une progression en %. Le récapitulatif s'affiche en direct dans un cartouche à droite (date, effectif, configuration, options).

**Page Article d'actualité.** L'en-tête comporte un **numéro de document**, la date et la rubrique en Mono, puis un titre Big Shoulders. Le texte est en Plex Sans sur une grille de 12 colonnes, avec des **encadrés techniques** (chiffres, à retenir) bordés d'un filet de cote. Les illustrations sont sur fond de grille.

**Vérification d'âge.** Un cartouche de plan centré avec la mention « ACCÈS RÉSERVÉ AUX PERSONNES MAJEURES — Avez-vous l'âge légal ? » et deux boutons rectangulaires à angles vifs [OUI] [NON]. Le message santé figure en Mono.

---

### DA 25 · « Pochoir » (caisses bois et marques au fer) — REMPLACE « Guinguette »

« Guinguette » est écartée : c'était déjà la DA 02, non retenue, et c'est la plus exposée à la Loi Evin (association alcool et fête).

**Concept.** Le site prend la matière des **caisses de vin en bois** que l'on empile à la Cave : bois clair, **marquages au pochoir** (lettres à ponts, numéros de lot), **marques au fer** brûlées et étiquettes d'expédition. C'est un langage d'atelier et de producteur, chaleureux sans être festif, qui parle autant aux particuliers qui viennent remplir leur coffre qu'aux producteurs qui déposent leurs vins.

**Références.** Les caisses bois des châteaux bordelais (fonds gravés au fer, logos au pochoir), les étiquettes d'expédition et bons de livraison, la signalétique de chai, Cognac.fr (navigation en 4 verbes), la Maison du Vin de Saint-Émilion (« au prix de la propriété »), Châteauform' (devis en 2 min, réponse en 24 h).

**Palette.** Bois clair `#E9D9BF`, bois foncé `#B8936A`, brûlé (marque au fer) `#3B2416`, encre pochoir `#1D1A17`, rouge marque `#E50041`, kraft `#CDB08A`, papier étiquette `#FBF7EF`.

**Typographies Google Fonts.** **Stardos Stencil** 700 ou **Big Shoulders Stencil Display** 800 pour les titres au pochoir, en capitales ; **Work Sans** 400 et 600 pour le texte ; **Courier Prime** pour les numéros de lot, horaires et références (façon bon de livraison).

**Traitement photo.** Photos chaudes et franches (caves, rayonnages, bouteilles, vignerons, salles dressées sans convives qui boivent), cadrées dans des **planches de caisse** (bord bois avec veinage léger en CSS/SVG, vis aux coins) ou collées comme des **étiquettes d'expédition** avec œillet et ficelle.

**Motion (3 signatures).**
1. **Coup de pochoir** : les titres apparaissent lettre par lettre comme une bombe passée sur un pochoir (masque qui se remplit avec grain).
2. **Marque au fer** : les badges (« 500 références », « Prix producteur », « Sortie 5 ») s'impriment comme un fer chaud, avec un léger fondu brûlé.
3. **Caisses empilées** : les cartes d'activités et d'agenda s'empilent puis glissent comme des caisses que l'on range ; au survol, le couvercle se soulève de quelques pixels.

**Hero.** Une **façade de caisses empilées** (grille de planches) porte « PLANÈTE BORDEAUX » au pochoir rouge et « Beychac-et-Caillau · Sortie 5 » en Courier. Quatre caisses, une par activité, avec un fond gravé au fer (pictogramme) et le statut d'ouverture en direct sur une étiquette.

**Navigation des 4 activités.** Quatre **étiquettes d'expédition** suspendues (Syndicat, Cave, Salles, Capsules), et une barre utilitaire « Espace adhérents » · « Horaires » · « Itinéraire ».

**Page Location de salles.** Chaque salle est une **caisse ouverte** : photo dedans, fiche Courier sur l'étiquette (surface, capacités par configuration, équipements). Le devis est un **bon de commande** en étapes avec progression, récapitulatif tenu sur une étiquette, et la barre « Appeler / Être rappelé ».

**Page Article d'actualité.** Titre au pochoir, date et rubrique en Courier sur une étiquette, corps en Work Sans sur fond papier, citation marquée au fer, photos cadrées en planche, « À lire aussi » en petites caisses.

**Vérification d'âge.** Une **caisse fermée** avec la mention au pochoir « RÉSERVÉ AUX MAJEURS », la question et deux boutons [OUI] [NON] ; « Oui » soulève le couvercle. Message sanitaire marqué au fer en dessous.

---

### (Archivé, ne pas réaliser) DA 25 · « Guinguette »

**Concept.** Planète Bordeaux organise déjà **La Guinguette des Bordeaux** et **Le Marché de Noël des Bordeaux** : le lieu vit, il accueille, il rassemble. La DA reprend les codes de la guinguette et du kiosque d'été (stores rayés, festons de lampions, billets d'entrée), traités de façon graphique et moderne, sans tomber dans le kitsch.

**Points de vigilance Loi Evin.** Pas de verres levés ni de scènes de fête alcoolisée. On montre **le lieu, les produits, les vignerons, les dates**. La fête passe par le graphisme, pas par l'alcool.

**Références.**
- Cognac.fr : polices de campagne (Gasoek One, script) pour l'événementiel.
- Vins de Provence : pavés de date colorés.
- bordeaux.com : macaron rouge « Édito du mois », pastilles et ton « On déguste ! ».
- Scrolltide : *Grainy Carousel* pour l'agenda.

**Palette.**

| Rôle | Hex |
|---|---|
| Rouge store | `#E50041` |
| Ivoire toile | `#FFF8EC` |
| Vert tonnelle | `#2E5E3E` |
| Jaune lampion | `#FFC94A` |
| Clairet | `#EFAAB9` |
| Encre | `#1C1414` |

**Typographies Google Fonts.**
- **Bricolage Grotesque** variable : en 800 avec un axe de largeur étroit pour les titres, en 400 pour le texte. Ses formes légèrement irrégulières donnent un côté « peint à la main » sans être une police manuscrite.
- **DM Mono** pour les dates, horaires et prix.

**Traitement photo.** Photos chaudes de fin de journée, prises sur place : le lieu, les tables, les étals du marché, les vignerons derrière leur stand. Elles sont **découpées avec un bord festonné** (bas en arc de cercle, comme un store), et certaines sont en **pastille ronde**.

**Motion (3 signatures).**
1. **Lampions** : une guirlande SVG traverse l'en-tête et chaque ampoule s'allume l'une après l'autre au scroll ; au survol d'un événement, la guirlande clignote doucement.
2. **Store qui se déroule** : les sections s'ouvrent par une bande rayée rouge et ivoire qui descend puis se replie en feston.
3. **Billet détachable** : les cartes d'événements sont des billets avec un talon perforé ; au clic, le talon se détache pour révéler « Ajouter au calendrier ».

**Hero.** Un **store rayé rouge et ivoire** borde le haut de l'écran avec un bas festonné, et la guirlande de lampions passe dessous. Titre en Bricolage 800 : « ICI, LE VIN DE BORDEAUX SE PARTAGE », avec le **prochain événement en billet** (« Guinguette des Bordeaux · 12–14 juin · Entrée libre »). Le message santé occupe une bande ivoire sous le store, toujours visible.

**Navigation des 4 activités.** Quatre **fanions** suspendus à la guirlande de l'en-tête, avec une couleur et un intitulé chacun. Ils oscillent légèrement au survol. Dans la barre utilitaire, un billet « Agenda » et « Espace adhérents ».

**Page Location de salles.** C'est le pendant « réception » : mariages, séminaires, soirées d'entreprise.
- Les **cartes de salle sont des affiches de bal** (nom en grand, capacités, saisons recommandées).
- Une galerie montre le lieu dressé, sans convives qui boivent.
- Le devis est une **« invitation à remplir »** en 5 étapes. Chaque étape est un carton qui se retourne, avec une barre de progression en lampions et la barre « Appeler / Être rappelé ».

**Page Article d'actualité.** Le titre est en Bricolage 800, la date est un billet rouge en Mono, le texte en Bricolage 400 sur ivoire. Les photos sont en pastilles et festons. En fin d'article, un encart « Prochain rendez-vous au lieu » renvoie vers l'agenda.

**Vérification d'âge.** Un **billet d'entrée** centré sur fond rayé : « ENTRÉE RÉSERVÉE AUX MAJEURS — Avez-vous l'âge légal ? » et Oui / Non. La réponse « Oui » détache le talon.

---

### DA 26 · « Reflets » (verre et lumière)

**Concept.** Le site est traité comme une matière, **le verre et la lumière du vin à travers lui**. Les fonds sont des **dégradés liquides animés** dans les robes de Bordeaux, et l'interface est faite de **verre réfractif** (cartes, boutons, barre de navigation). C'est une DA contemporaine et lumineuse, à l'opposé de la piste sombre Assemblage.

**Références.**
- Guide « 4 repos » : ShaderGradient, Liquid Glass JS, LiquidMetal de Paper Design.
- Scrolltide : *Fluted Glass*, dégradés maillés.
- Klimt : préchargeur en verre qui se remplit et pilule fixe en bas.
- Cité du Vin : son architecture, souvent comparée au vin qui tourne dans un verre.

**Palette.**

| Rôle | Hex |
|---|---|
| Rouge | `#E50041` |
| Grenat profond | `#7A0026` |
| Clairet | `#EFAAB9` |
| Blanc doux (reflet doré) | `#F8AD26` |
| Blanc lumière (fond) | `#FBFAF8` |
| Verre (surfaces) | `rgba(255,255,255,0.55)` |
| Encre | `#1E1418` |

**Typographies Google Fonts.**
- **Syne** 600 à 800 pour les titres, avec des grandes tailles en interlettrage serré.
- **Manrope** 400 et 600 pour le texte et l'interface. Manrope est aussi la police de texte de Napa Valley Vintners.
- **Geist Mono** pour les micro-libellés.

**Traitement photo.** Photos **haute clé** (lumière blanche, verres, bouteilles en contre-jour, reflets sur l'inox), avec beaucoup d'air. Elles sont souvent **vues à travers un panneau de verre cannelé** qui déforme une partie de l'image.

**Motion (3 signatures).**
1. **Fond liquide** : un dégradé ShaderGradient en rouge, grenat et clairet réagit lentement au scroll et à la souris. Il est **limité au hero et à la fenêtre d'âge**, avec une image fixe sur mobile et quand le mouvement réduit est demandé.
2. **Verre cannelé** : les cartes d'activités sont des panneaux de verre cannelé ; au survol, les cannelures s'aplanissent et révèlent la photo nette.
3. **Le remplissage** : le préchargeur, les jauges de capacité et la progression du devis sont un verre qui se remplit, inspiré de Klimt Wine.

**Hero.** Un fond liquide plein écran dans les robes, avec le titre en Syne 800 blanc « PLANÈTE BORDEAUX » et en dessous « Le lieu des vins de Bordeaux, Bordeaux Supérieur et Crémant ». Les **4 activités sont 4 panneaux de verre** alignés en bas, et chaque panneau laisse deviner la photo de l'activité à travers les cannelures. Le message santé est dans une **pilule de verre fixe en bas** de l'écran, toujours visible.

**Navigation des 4 activités.** Une **barre de navigation en verre** flottante, aux coins de 24 px et au flou d'arrière-plan, qui contient les 4 activités et le CTA contextuel (« Venir à la cave » sur la page Cave, « Demander un devis » sur la page Salles). L'« Espace adhérents » est un petit bouton contour à droite.

**Page Location de salles.** Chaque salle est en grande photo haute clé, avec une **fiche en verre** posée dessus (capacités et équipements). Le formulaire de devis est un **panneau de verre unique** dont le contenu change par étapes (glissement horizontal), avec à côté une jauge-verre qui se remplit à chaque étape et la barre « Appeler / Être rappelé ».

**Page Article d'actualité.** Fond blanc lumière et une bande de dégradé liquide fine en haut, aux couleurs de la catégorie. Le titre est en Syne 700 et le texte en Manrope 18 px. Les citations sont dans un bloc de verre, et les images ont des coins de 16 px.

**Vérification d'âge.** C'est la vitrine de cette DA : le fond liquide en plein écran, une **carte de verre** centrée avec le logo, le **choix de langue intégré** (comme bordeaux.com), la question, la pilule Oui | Non et le message santé.

**Performance.** Prévoir un repli CSS (dégradé animé en `@property` et `backdrop-filter`) si WebGL est indisponible.

---

## 5. Tableau de différenciation

| DA | Ambiance | Fond dominant | Titres | Point fort pour Planète Bordeaux |
|---|---|---|---|---|
| 21 Sortie 5 | Signalétique, orientation | Blanc et panneaux colorés | Overpass 900 | Faire venir (accès, horaires, 4 portes claires) |
| 22 Nuancier des robes | Couleur, système | Teintes de robes | Syne 800 | Cohérence maximale avec bordeaux.com |
| 23 Kiosque | Éditorial, magazine | Papier journal | Instrument Serif | Référencement et contenus, actualités |
| 24 Chai technique | Plan, fiche technique | Béton et calque | Big Shoulders Display | Salles et capsules (pros, organisateurs) |
| 25 Guinguette | Festif, accueil | Ivoire et rayures rouges | Bricolage Grotesque | Événements et lieu de vie (vigilance Loi Evin) |
| 26 Reflets | Verre, lumière, contemporain | Blanc lumière et liquide | Syne 800 | Effet « waouh » maîtrisé, identité premium |

## Sources principales

- https://www.bordeaux.com/fr/ · https://www.ecoleduvindebordeaux.com/fr/ · https://www.laciteduvin.com/fr · https://www.laciteduvin.com/fr/vos-privatisations
- https://www.les-carmes-haut-brion.com/fr · https://vinsentredeuxmers.com · https://www.medoc-bordeaux.com · https://www.maisonduvinsaintemilion.com · https://www.vins-saint-emilion.com · https://www.pessac-leognan.com
- https://www.champagne.fr/fr · https://www.cognac.fr · https://www.vinsdeloire.fr/fr · https://www.vinsdeprovence.com/fr · https://www.vins-rhone.com/fr · https://www.bourgogne-wines.com · https://www.winesofportugal.com · https://napavintners.com · https://www.riojawine.com (Inter et Inter Tight, interface très sobre, non retenu)
- https://klimtwine.com/en · https://www.pasqua.it/en/ · https://www.awwwards.com/sites/pasqua-wines · https://www.awwwards.com/websites/?text=wine · https://noblerot.co.uk · https://feudi.com · https://siiimple.com/category/winery-vineyard/
- https://www.chateauform.com/fr · https://www.chateauform.com/fr/brief/?eventType=default · https://www.privateaser.com/lieu/10848-la-cite-du-vin
- https://styles.refero.design (Fallen Grape, Incommonwith, Daylit, Redbrick Coffee, Slab) · https://scrolltide.co · https://prompt-motion.com · guide « 4 repos GitHub effets visuels » (guides.0xloucash.xyz)
