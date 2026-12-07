# Contrôle d'iso : le site construit par site/construire.mjs (site/sortie.nosync) doit donner exactement les mêmes pages
# que la DA 54 transformée pour la production (production/build_production.py), aux repères du CMS près.
#   node site/construire.mjs && python3 site/outils/controle_iso.py [préfixe de page…]
# Comparaison sur le DOM : attributs triés, repères data-triaina* retirés, espaces regroupés, <span> sans attribut
# déballés (le compilateur enveloppe parfois un texte voisin d'une icône). Rapport : site/donnees/iso-rapport.json.
import os, re, sys, json, difflib
from multiprocessing import Pool
from bs4 import BeautifulSoup, NavigableString, Comment, Tag

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PROJ = os.path.dirname(SITE)
SRC = os.path.join(PROJ, 'maquettes', 'da54')
OUT = os.path.join(SITE, 'sortie.nosync')
sys.path.insert(0, os.path.join(PROJ, 'production'))
import importlib.util
_spec = importlib.util.spec_from_file_location('bp', os.path.join(PROJ, 'production', 'build_production.py'))
BP = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(BP)


AGE = "if(sessionStorage.getItem('pb40-age')==='ok')"
AGE_APERCU = "if(sessionStorage.getItem('pb40-age')==='ok'||/^\\/apercu\\//.test(location.pathname))"


def canon(h):
    s = BeautifulSoup(h, 'html.parser')
    for c in s.find_all(string=lambda x: isinstance(x, Comment)): c.extract()
    for t in s.find_all(True):
        for k in [k for k in t.attrs if k.startswith('data-triaina')]: del t[k]
        if t.get('style') == '': del t['style']
    for t in s.find_all('span'):
        if not t.attrs: t.unwrap()
    out = []

    def walk(n):
        for c in n.children:
            if isinstance(c, Tag):
                attrs = []
                for k in sorted(c.attrs):
                    v = c.attrs[k]
                    v = ' '.join(v) if isinstance(v, list) else v
                    attrs.append('%s="%s"' % (k, re.sub(r'\s+', ' ', v).strip()))
                out.append('<%s%s>' % (c.name, ''.join(' ' + a for a in attrs)))
                if c.name in ('script', 'style'):
                    out.append(re.sub(r'\s+', ' ', c.get_text()))
                else:
                    walk(c)
                out.append('</%s>' % c.name)
            elif isinstance(c, NavigableString):
                out.append(re.sub(r'\s+', ' ', str(c)))
    walk(s)
    txt = ''.join(out)
    txt = re.sub(r'(?<=>) (?=<)', ' ', txt)
    return txt


def lignes(t):
    return re.sub(r'(<(?!/)(?:div|p|section|article|header|footer|nav|main|li|ul|figure|h[1-6]|aside|a)\b)', r'\n\1', t).split('\n')


def compare(rel):
    a = os.path.join(SRC, rel, 'index.html')
    b = os.path.join(OUT, rel, 'index.html')
    if not os.path.isfile(b): return rel, 'absente', None
    ref = BP.transforme(open(a, encoding='utf-8', errors='surrogateescape').read(), (rel + '/index.html').lstrip('/'))
    # seul ajout voulu de construire.mjs : le contrôle d'âge passé d'office dans l'aperçu du CMS
    ref = canon(ref.replace(AGE, AGE_APERCU))
    got = canon(open(b, encoding='utf-8', errors='surrogateescape').read())
    if ref == got: return rel, 'ok', None
    sans = lambda t: re.sub(r'\s+', '', t)
    if sans(ref) == sans(got): return rel, 'espaces', None
    return rel, 'diff', ecarts(ref, got)


def ecarts(a, b, n=3):
    """Les premiers écarts, avec leur contexte (on se recale sur la balise fermante suivante)."""
    out = []
    while len(out) < n:
        i = 0
        while i < min(len(a), len(b)) and a[i] == b[i]: i += 1
        if i >= min(len(a), len(b)) and len(a) == len(b): break
        out.append('DA54: ' + a[max(0, i - 120):i + 200] + '\nSITE: ' + b[max(0, i - 120):i + 200])
        ja, jb = a.find('</', i + 1), b.find('</', i + 1)
        if ja < 0 or jb < 0: break
        a, b = a[ja:], b[jb:]
    return '\n'.join(out)


def pages():
    for d, dirs, fs in os.walk(SRC):
        reld = os.path.relpath(d, SRC).replace(os.sep, '/')
        reld = '' if reld == '.' else reld
        if reld in BP.EXCLUS or any(reld.startswith(x + '/') for x in BP.EXCLUS): dirs[:] = []; continue
        dirs[:] = [x for x in dirs if not re.search(r' \d+$', x)]
        if 'index.html' in fs: yield reld


def main():
    modif = set(json.load(open(os.path.join(SITE, 'donnees', 'pages-modifiables.json'), encoding='utf-8')))
    filtre = sys.argv[1:]
    liste = [p for p in pages() if not filtre or any(p.startswith(f) for f in filtre)]
    with Pool() as pool:
        res = pool.map(compare, liste, chunksize=16)
    bilan = {}
    rapport = {'diff': {}, 'espaces': [], 'absente': []}
    for rel, etat, d in res:
        k = ('cms' if rel in modif else 'figee') + ':' + etat
        bilan[k] = bilan.get(k, 0) + 1
        if etat == 'diff': rapport['diff'][rel] = d
        elif etat != 'ok': rapport[etat].append(rel)
    json.dump(rapport, open(os.path.join(SITE, 'donnees', 'iso-rapport.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(bilan, sort_keys=True))
    for rel, d in list(rapport['diff'].items())[:3]:
        print('---', rel or '/'); print(d[:2500])


if __name__ == '__main__':
    main()
