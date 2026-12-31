#!/usr/bin/env python3
"""Choisit, pour chaque article, la photo montrée quand on partage son lien (WhatsApp, Facebook…).
Lit les pages construites et la copie locale des médias (production/medias.nosync) → site/donnees/partage.json : {adresse: [image, largeur, hauteur]}.
Critères : première image de l'article, au moins 600 x 300, ni trop haute ni trop étroite, moins de 500 Ko (au-delà, WhatsApp ne l'affiche pas).
Sans image valable, la page garde la carte de sa rubrique. À lancer après « node site/construire.mjs »."""
import collections, html, json, os, re, urllib.parse
from PIL import Image
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S, M = os.path.join(R, 'site', 'sortie.nosync'), os.path.join(R, 'production', 'medias.nosync')
LISTE = re.compile(r'(^|/)(category|author|tag|page|newscategory|diarycategory|recipe\w+|grapecolor|plan-site)(/|$)')
SEUL = re.compile(r'^(en/)?(accueil|actualites|agenda|contact|la-cave-des-bordeaux|location-de-salles|le-syndicat|la-confrerie|vous-etes|accords-mets-vins|cepages|pro|pro/en)?$')
def local(u):
    u = urllib.parse.unquote(u)
    return os.path.join(M, 'pro', u[5:]) if u.startswith('/pro/') else os.path.join(M, 'www', u[1:])
# vues une par une le 31/12/2026 : verres servis, dégustations, tableaux, logos → jamais en image de partage
EXCLUS = set(json.load(open(os.path.join(R, 'site', 'donnees', 'partage-exclus.json'), encoding='utf8')))
vus = {}
def mesure(u):
    if u not in vus:
        vus[u] = None; f = local(u)
        if os.path.isfile(f) and os.path.getsize(f) <= 500_000 and re.search(r'\.(jpe?g|png)$', u, re.I):
            try:
                with Image.open(f) as i: w, h = i.size
                if w >= 600 and h >= 300 and 1.15 <= w / h <= 2.6: vus[u] = [u, w, h]
            except Exception: pass
    return vus[u]
out = {}
for d, _, fs in os.walk(S):
    rel = os.path.relpath(d, S).replace(os.sep, '/')
    if 'index.html' not in fs or rel == '.' or SEUL.match(rel) or LISTE.search(rel): continue
    t = open(os.path.join(d, 'index.html'), encoding='utf8').read()
    i = t.find('<h1'); m = re.search(r'<main.*?</main>', t, re.S)
    if not m: continue
    c = re.split(r'class="(?:rc-nav|ft54-band|art-suite|suite)', m.group(0))
    # recettes : la première vignette du carrousel est celle de la recette, les autres sont ses voisines
    ims = re.findall(r'<img[^>]+?src="([^"]+)"', c[0]); ims = ims[:1] if 'rc-hero' in c[0] else ims[:4]
    for u in ims:
        u = html.unescape(u).split('?')[0]
        if '/uploads/' not in u or re.search(r'signature|logo|covid', u, re.I): continue
        if u in EXCLUS or re.sub(r'-\d+x\d+(\.\w+)$', r'\1', u) in EXCLUS: continue
        r = mesure(re.sub(r'-\d+x\d+(\.\w+)$', r'\1', u)) or mesure(u)
        if r: out['/' + rel] = r; break
# une même image sur beaucoup de pages n'illustre aucune d'elles : carte de la rubrique
n = collections.Counter(v[0] for v in out.values())
out = {k: v for k, v in out.items() if n[v[0]] <= 8}
json.dump(out, open(os.path.join(R, 'site', 'donnees', 'partage.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
print(len(out), 'articles avec leur propre image')
