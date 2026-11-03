# Repère le français resté dans les pages anglaises construites (DA 46, DA 40) : segments sans traduction qui ont l'air français.
import os, re, sys, json, glob, collections
import traduction_en as T, iso_core as C
D = T.charger()
FR0 = json.load(open(T.FR_F, encoding='utf-8'))
FRW = re.compile(r"\b(le|la|les|des|du|et|est|une|pour|dans|avec|sur|vous|nos|notre|aux|par|cette|sont|plus|lire|voir|accueil|rechercher|fermer|ouvrir|menu|suite|retour|page|ans|mois|janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre|lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\b", re.I)
ACC = re.compile(r"[éèêàçùâîôû]")
def frenchy(t):
    x = re.sub(r'<[^>]+>', ' ', t)
    return len(FRW.findall(x)) >= 1 and (ACC.search(x) or len(FRW.findall(x)) >= 2) or T.langue_fr(x) and len(x) > 20
acc, where = {}, collections.Counter()
for site in ('da46', 'da40'):
    root = C.site_dir(site)
    files = glob.glob(os.path.join(root, 'en', '**', 'index*.html'), recursive=True) + glob.glob(os.path.join(root, 'pro', 'en', '**', 'index*.html'), recursive=True)
    for f in files:
        h = open(f, encoding='utf-8').read()
        m = re.search(r'<body[^>]*>(.*)</body>', h, re.S)
        if not m: continue
        _, segs = T.segments_html(m.group(1))
        for typ, n, attr, t in segs:
            k = T.cle(t)
            if k in D or k in FR0 or not frenchy(t): continue
            acc[k] = t; where[k] += 1
print(len(acc), 'segments français restants')
for k, n in where.most_common(40): print(n, '|', acc[k][:140])
if '--ajoute' in sys.argv:
    fr = json.load(open(T.FR_F, encoding='utf-8')); fr.update(acc)
    json.dump(fr, open(T.FR_F, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True); print('ajoutés à fr.json')
