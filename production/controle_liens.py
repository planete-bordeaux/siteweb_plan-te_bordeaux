# Contrôle de la version de production : chaque lien, image, script ou PDF interne existe-t-il ?
#   python3 production/controle_liens.py [--detail]
# Résout comme production/server.js : fichier, dossier/index.html, index--<paramètres>.html, redirection.
# Signale aussi tout appel restant à l'ancien site (pro.planete-bordeaux.fr, /da54).
import os, re, sys, json, urllib.parse
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, 'site.nosync')
red = json.load(open(os.path.join(ROOT, '_redirects.json')))
ATTR = re.compile(r'(?:href|src|data-src|poster|action)=["\']([^"\'#]+)["\']|srcset=["\']([^"\']+)["\']|url\(["\']?(/[^)"\']+)')
def qslug(q): return re.sub(r'[=&]', '-', re.sub(r'[^a-zA-Z0-9=&_-]', '', q))
cache = {}
def existe(u):
    if u in cache: return cache[u]
    p, _, q = u.partition('?')
    try: p = urllib.parse.unquote(p)
    except Exception: pass
    key = p.rstrip('/') or '/'
    ok = False
    if (key + ('?' + q if q else '')) in red or key in red: ok = True
    else:
        f = os.path.normpath(os.path.join(ROOT, p.lstrip('/')))
        if q and os.path.isfile(os.path.join(f, 'index--' + qslug(q) + '.html')): ok = True
        elif os.path.isfile(f) or os.path.isfile(os.path.join(f, 'index.html')): ok = True
    cache[u] = ok; return ok
manque = Counter(); ou = defaultdict(set); vieux = Counter(); n = 0
for d, _, fs in os.walk(ROOT):
    if '/wp-content' in d: continue
    for f in fs:
        if not f.endswith(('.html', '.css')): continue
        rel = os.path.relpath(os.path.join(d, f), ROOT)
        s = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'https?://pro\.planete-bordeaux\.fr|/da54\b', s): vieux[m.group(0)] += 1
        for m in ATTR.finditer(s):
            vals = [m.group(1) or m.group(3)] if (m.group(1) or m.group(3)) else [x.strip().split(' ')[0] for x in m.group(2).split(',')]
            for v in vals:
                if not v or not v.startswith('/') or v.startswith('//'): continue
                v = v.replace('&amp;', '&'); n += 1
                if not existe(v): manque[v] += 1; ou[v].add(rel)
media = {u: c for u, c in manque.items() if '/wp-content/' in u}
autres = {u: c for u, c in manque.items() if '/wp-content/' not in u}
print(f'{n} liens internes vérifiés ; introuvables : {len(media)} médias, {len(autres)} pages ou fichiers ; ancien site : {dict(vieux) or "aucun"}')
if '--detail' in sys.argv or len(autres) < 60:
    for u, c in sorted(autres.items(), key=lambda x: -x[1])[:60]: print(f'  {c:4d}  {u}   (ex. {sorted(ou[u])[0]})')
json.dump({'medias': sorted(media), 'autres': {u: sorted(ou[u])[:5] for u in autres}}, open(os.path.join(HERE, 'controle-liens.json'), 'w'), ensure_ascii=False, indent=1)
