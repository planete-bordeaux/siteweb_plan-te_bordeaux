# Liste tous les fichiers de l'ancien site (www et pro) encore appelés par la DA 54 :
# chemins relatifs /da54/wp-content/… et /da54/pro/wp-content/…, et adresses absolues
# https://www|pro.planete-bordeaux.fr/wp-content/… (newsletters, liens vers les PDF, og:image).
# Sortie : production/medias.tsv  (hôte<TAB>chemin), chemin décodé et sans ?query.
import os, re, sys, urllib.parse
ROOT = os.path.join(os.path.dirname(__file__), '..', 'maquettes', 'da54')
rel = re.compile(r'/da54/(pro/)?(wp-content/[^"\'\s<>)]+)')
ab = re.compile(r'https?://(www\.|pro\.)?planete-bordeaux\.fr/(wp-content/[^"\'\s<>)]+)')
out = set()
for d, _, fs in os.walk(ROOT):
    for f in fs:
        if not f.endswith(('.html', '.css', '.js', '.json')): continue
        s = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
        for m in rel.finditer(s): out.add(('pro' if m.group(1) else 'www', m.group(2)))
        for m in ab.finditer(s): out.add(('pro' if m.group(1) == 'pro.' else 'www', m.group(2)))
rows = set()
for h, p in out:
    p = re.split(r'&(?:quot|#\d+|lt|gt|nbsp)', p)[0]
    p = re.split(r'[?#]', p)[0].rstrip('.,;&\\')
    p = urllib.parse.unquote(p.replace('&amp;', '&'))
    if p.endswith('/') or '/../' in p or p.startswith('../'): continue
    rows.add((h, '/' + p))
with open(os.path.join(os.path.dirname(__file__), 'medias.tsv'), 'w') as o:
    for h, p in sorted(rows): o.write(f'{h}\t{p}\n')
print(len(rows), 'fichiers', sum(1 for h, _ in rows if h == 'pro'), 'pro')
