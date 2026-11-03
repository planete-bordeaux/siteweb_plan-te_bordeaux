# Translating the Planète Bordeaux site into English

Planète Bordeaux is the website of the Syndicat des Bordeaux et Bordeaux Supérieur, the winegrowers' union for the Bordeaux and Bordeaux Supérieur appellations. Its building, the Maison des Bordeaux, houses a wine shop (La Cave des Bordeaux), meeting rooms for hire and a capsule service. The site has a public part (news, recipes with wine pairings, grape varieties, winegrower portraits, newsletters) and a members' area for producers (« espace adhérent »: union services, regulations, forms, professional newsletters).

We are building the English version of the whole site. Each batch file holds French segments to translate: `{"key": "French text"}`. A segment is a paragraph, a heading, a table cell, a button label… sometimes with inline HTML tags.

## Output

- Write the translations to `lotNN.en.partK.json` (K = 1, 2, 3…) in the same folder as the batch, as JSON: `{"key": "English text"}`, with **exactly the same keys**. Write parts of about 150–250 entries each so that every file stays manageable. Every key of the batch must end up in one part. Valid JSON only (escape `"` and `\`).
- Use this to read a slice of the batch: `python3 -c "import json,sys;d=json.load(open('lotNN.fr.json'));it=list(d.items())[int(sys.argv[1]):int(sys.argv[2])];print(json.dumps(dict(it),ensure_ascii=False,indent=0))" 0 200`
- At the end, check completeness and validity with: `python3 -c "import json,glob;fr=json.load(open('lotNN.fr.json'));en={};[en.update(json.load(open(f))) for f in glob.glob('lotNN.en.part*.json')];m=[k for k in fr if k not in en];print(len(fr),len(en),'missing',len(m))"` and fix anything missing.

## Rules

1. **HTML**: keep every tag exactly — same tags, same order of links, same `href`, `src`, `class`, `style`, `id` values. Translate only the visible text and the text of `alt`, `title` and `aria-label` attributes. Do not add or remove `<br>`, `&nbsp;` may become a normal space.
2. **Translate everything that is French**, in natural British English (colour, flavour, organise). If a segment is already in English, or is only a proper name, a code or a brand, return it unchanged.
3. **Faithful, not creative**: no additions, no summaries, no omissions. Keep the tone (warm and simple for the public site, factual for the members' area). Keep emojis and punctuation style. Use typographic apostrophes (’) like the source.
4. **Keep in French** (proper names): Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux, Bordeaux Clairet, Bordeaux Rosé, Planète Bordeaux, Maison des Bordeaux, La Cave des Bordeaux, Cave des 1001 Châteaux, château and estate names, people's names, place names, event names (Oscars des Bordeaux, Talents des Bordeaux, Week-End Gourmand, Bordeaux Fête le Vin, Bordeaux Vin Attitude…), publication titles (L'Info des Bordeaux), dish names that are proper names. Institutions: keep the acronym (INAO, ODG, AOC, AOP, IGP, CIVB, FranceAgriMer, MSA, DGDDI, GDON, HVE, ZNT) and translate the spelled-out part when present.
5. **Glossary** (use consistently):
   - Syndicat des Bordeaux et Bordeaux Supérieur → Syndicat des Bordeaux et Bordeaux Supérieur (name); « le Syndicat » → the Syndicate
   - espace adhérent → Members’ area · adhérent → member · viticulteur / vigneron → winegrower · négociant → négociant (wine merchant)
   - cépage → grape variety · millésime → vintage · appellation → appellation · cahier des charges → specifications
   - accords mets et vins → food and wine pairing · dégustation → tasting · chai → winery / cellar · vendanges → harvest
   - lettre d'information → newsletter · actualités → news · agenda → events · location de salles → room hire · devis → quote
   - capsules (CRD) → capsules (CRD) · service capsules → capsule service · déclaration de récolte → harvest declaration
   - Vous êtes… ? → Who are you? · En savoir plus / Lire plus → Read more · Accueil → Home
6. **Dates and numbers**: « 12 mars 2019 » → « 12 March 2019 »; « lundi » → « Monday »; « 8h30 » → « 8.30am » (or keep 24-hour « 8:30 » when it is a timetable); keep prices as « 8 € ».
7. **Wine and alcohol**: translate the legal health warning faithfully (« L’abus d’alcool est dangereux pour la santé, à consommer avec modération » → « Alcohol abuse is dangerous for your health. Drink in moderation. »). Do not add any wording that encourages drinking.
8. Do not run any other command than reading the batch and writing the output parts. Do not edit any other file.

## Round 2 notes (newsletters)

- Most segments now come from newsletters: the members' newsletter « L'Info des Bordeaux », « Lettre d'information pro » and public newsletters. Keep a clear, factual, professional tone.
- Keep French names of series, campaigns and events as they are (Les Rendez-Vous juridiques, Apéro Bordeaux, Tournée des Bordeaux de l'été, Marché de Noël des Bordeaux…). Keep French names of official forms and procedures, adding a short English gloss in brackets only when it helps (e.g. « déclaration de récolte (harvest declaration) » the first time in a segment).
- If a segment already mixes French and English, translate only the French part.
- Letter formulas: « Cher(e) Collègue » → « Dear colleague »; « Croyez, Cher(e) Collègue, en l’expression de nos meilleures salutations » → « Yours sincerely ».
