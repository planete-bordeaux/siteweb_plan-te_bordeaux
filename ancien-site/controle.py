# Contrôle de la recopie : chaque lien, image, script, PDF interne existe-t-il ? Reste-t-il des appels à l'ancien serveur ?
#   python3 ancien-site/controle.py
import os, re, json, urllib.parse, collections
HERE = os.path.dirname(os.path.abspath(__file__)); DST = os.path.join(HERE, 'site.nosync')
ATTR = re.compile(r'''(?:href|src|data-src|poster|action)=["']([^"'#]+)["']|srcset=["']([^"']+)["']|url\(["']?(/[^)"']+)''')
ABS_ASSET = re.compile(r'''(?:src|srcset|data-src|poster)=["'][^"']*?https?://(?:www\.|pro\.)?planete-bordeaux\.fr[^"']*|<link[^>]+rel=["']stylesheet["'][^>]+https?://(?:www\.|pro\.)?planete-bordeaux\.fr[^>]*''')
def qslug(q): return re.sub(r'[=&]', '-', re.sub(r'[^a-zA-Z0-9=&_-]', '', q))
for h in ('www', 'pro'):
    R = os.path.join(DST, h); red = json.load(open(os.path.join(R, '_redirects.json')))
    def existe(u):
        p, _, q = u.partition('?'); p = urllib.parse.unquote(p); key = p.rstrip('/') or '/'
        if key in red or (key + '?' + q) in red: return True
        f = os.path.normpath(os.path.join(R, p.lstrip('/')))
        return (q and os.path.isfile(os.path.join(f, 'index--' + qslug(q) + '.html'))) or os.path.isfile(f) or os.path.isfile(os.path.join(f, 'index.html'))
    manque = collections.Counter(); ou = {}; vieux = collections.Counter(); n = 0
    for d, _, fs in os.walk(R):
        if '/wp-content/uploads' in d: continue
        for f in fs:
            if not f.endswith(('.html', '.css')): continue
            s = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
            for m in ABS_ASSET.finditer(s): vieux[re.sub(r'.*?(https?://[^/"\']+[^"\' ]{0,50}).*', r'\1', m.group(0)[:300])] += 1
            for m in ATTR.finditer(s):
                vals = [m.group(1) or m.group(3)] if (m.group(1) or m.group(3)) else [x.strip().split(' ')[0] for x in m.group(2).split(',')]
                for v in vals:
                    if not v or not v.startswith('/') or v.startswith('//'): continue
                    v = v.replace('&amp;', '&'); n += 1
                    if not existe(v): manque[v] += 1; ou.setdefault(v, os.path.relpath(os.path.join(d, f), R))
    med = [u for u in manque if '/wp-content/' in u]; aut = [u for u in manque if '/wp-content/' not in u]
    print(f'{h} : {n} liens internes, introuvables {len(med)} fichiers et {len(aut)} pages ; fichiers encore pris sur l\'ancien serveur : {sum(vieux.values())}')
    for u, c in vieux.most_common(8): print('   ancien serveur', c, u)
    for u in sorted(aut, key=lambda x: -manque[x])[:15]: print(f'   {manque[u]:4d} {u}  (ex. {ou[u]})')
