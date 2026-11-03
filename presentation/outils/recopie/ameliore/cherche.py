# Recherche dans le texte des sites actuels (www + espace adhérent), pour étoffer un contenu avec des faits réels.
#   python3 cherche.py "malbec"            -> pages qui en parlent, avec extraits
#   python3 cherche.py --page /cepages/malbec  -> texte complet d'une page
import sys, os, re, json, html
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import iso_core as C
P, _ = C.load()
def texte(p):
    h = ' '.join(b.get('html', '') for b in p.get('blocks', [])) + ' ' + (p.get('body_html') or '')
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
a = sys.argv[1:]
if a and a[0] == '--page':
    p = next((x for x in P if x['path'] == a[1]), None)
    print(texte(p) if p else 'page inconnue'); sys.exit()
q = ' '.join(a).lower(); n = 0
for p in P:
    if p.get('status') != 200 or p.get('lang') != 'fr': continue
    t = texte(p); i = t.lower().find(q)
    if i < 0: continue
    n += 1
    if n <= 25: print('%s [%s] … %s …' % (p['path'], p.get('tpl'), t[max(0, i - 160):i + 220]))
print('%d pages' % n)
