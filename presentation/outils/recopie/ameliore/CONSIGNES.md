# « Contenu amélioré » : une page du site Planète Bordeaux réécrite et étoffée

Contexte : Triaina (agence SEO, GEO et contenus) refait le site de Planète Bordeaux, le site du Syndicat des Bordeaux et Bordeaux Supérieur (www.planete-bordeaux.fr, et l'espace adhérent pro.planete-bordeaux.fr). Les maquettes montrent aujourd'hui les textes actuels du site, souvent courts, datés ou pauvres. Pour chaque type de page, on veut montrer au client **ce que deviendrait la page avec un vrai contenu travaillé** : plus riche, mieux structuré, utile au lecteur, et pensé pour le référencement (Google) et pour les moteurs d'IA (ChatGPT, Perplexity, AI Overviews).

Tu reçois une page source : `sources/<clé>.json` (head, fil d'Ariane, blocs HTML tels que sur le site actuel). Tu écris sa version améliorée dans `pages/<clé>.json`.

## Ce que doit être le contenu amélioré

- **En français**, ton chaleureux et clair pour le grand public, factuel et pratique pour l'espace adhérent.
- **Nettement plus étoffé** que l'original (en général 2 à 4 fois plus de texte, sans délayage) et **mieux structuré** :
  - un chapô de 2–3 phrases qui dit tout de suite l'essentiel ;
  - des intertitres `<h2>` (et `<h3>` si utile) qui répondent aux questions que se pose le lecteur ;
  - des listes, un tableau quand il y a des données à comparer, un encadré « En bref » ou « À retenir » (simple `<ul>` sous un `<h3>`) ;
  - une petite **FAQ** de 3 à 5 questions-réponses (`<h3>` question + `<p>` réponse), formulées comme les gens les poseraient ;
  - des **liens internes** vers de vraies pages du site (`{{B}}/chemin`, chemins existants trouvés avec `cherche.py`) ;
  - un appel à l'action en fin de page (venir à la Cave, demander un devis, contacter le service, lire une recette…), vers une vraie page.
- Le **titre** (`head.title`) et la **meta description** (`head.metas`, clé `description`) sont réécrits : titre 50–60 caractères, description 140–160 caractères, naturels.

## Règles absolues

1. **Que du vrai.** Aucun fait inventé : pas de chiffre, prix, date, horaire, nom, citation, distinction ou témoignage qui ne vienne pas du site actuel (`python3 cherche.py "mot"` et `python3 cherche.py --page /chemin`) ou d'une connaissance générale sûre et non chiffrée sur le vin (ce qu'est un cépage, comment se déroulent les vendanges…). En cas de doute, ne l'écris pas. Ne cite jamais une personne si la citation n'est pas sur le site.
2. **Loi Evin** : informatif, jamais incitatif. Pas de « sans modération », pas d'ivresse, de fête arrosée, de trinquer, d'âge ou de performance associés à l'alcool. On peut parler de dégustation, d'arômes, d'accords mets-vins, de terroir, de savoir-faire.
3. **Garder la mécanique de la page.** Les gabarits des DA lisent la structure HTML d'origine. Donc :
   - garde **tous les blocs** (même `id`, même `cls`, même ordre) et, dans chaque bloc, **tous les éléments qui ont un `id` ou une `class`**, à leur place (titres, vignettes, listes d'ingrédients, cartes, formulaires, images…) ;
   - tu peux réécrire leur texte et ajouter du contenu **à l'intérieur des zones de texte** (là où il y a déjà des `<p>`, `<h2>`, `<ul>`) avec des balises simples sans classe : `p, h2, h3, h4, ul, ol, li, strong, em, a, table, thead, tbody, tr, th, td, blockquote` ;
   - garde les images telles quelles (même `src`) ; n'ajoute pas d'image ;
   - garde les liens `{{B}}/…` existants ; les nouveaux liens internes s'écrivent aussi `{{B}}/chemin`.
4. Ne touche à rien d'autre que ton fichier `pages/<clé>.json`.

## Format de sortie

`pages/<clé>.json` : le même objet que la source (mêmes clés : `path`, `site`, `lang`, `tpl`, `head`, `crumb`, `blocks`), avec `head.title`, la meta `description` et le `html` des blocs réécrits. JSON valide (vérifie avec `python3 -c "import json;json.load(open('pages/<clé>.json'))"`).

Ajoute un champ `notes` (liste de chaînes) : les 3 à 6 choix éditoriaux principaux, et les sources des faits ajoutés (chemins des pages du site utilisées).
