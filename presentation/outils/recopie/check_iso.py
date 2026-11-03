# Contrôle iso SEO / GEO d'une recopie : python3 check_iso.py da46 [--verbose] [--tpl recette] [--path /contact]
#
# Pour chaque page en ligne du site actuel (200), compare l'original et la copie :
#   HEAD   : <html lang>, <title>, toutes les meta, canonical, hreflang, JSON-LD (adresses transposées vers la maquette)
#   CONTENU: régions marquées data-iso dans la copie (hors data-iso-skip) contre les blocs de contenu de l'original
#            - titres h1..h6 : même suite, mêmes niveaux, même texte
#            - texte : exactement les mêmes mots, autant de fois (l'ordre peut suivre la mise en page de la DA)
#            - liens : mêmes destinations, autant de fois
#            - images : mêmes fichiers (src ou image de fond) avec le même texte alternatif
#            - vidéos intégrées (iframe) : mêmes sources
#   ACCUEIL : / garde l'accueil de la DA (demande de Lucas du 2 novembre) : seul le head est contrôlé
#   NAVIGATION (option --nav) : chaque lien du menu et du pied actuels est présent sur la page. Depuis le 2 novembre,
#   les pages portent le menu de la DA : ce contrôle n'est plus imposé, mais on vérifie que la page a un en-tête et un pied.
#   REDIRECTIONS : chaque 301/302 du site actuel est dans _redirects.json
# Sortie : rapport par gabarit + maquettes/<site>/_iso-rapport.json
import json, os, re, sys, html, collections
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iso_core as C

site = sys.argv[1]
VERB = '--verbose' in sys.argv
NAVCHK = '--nav' in sys.argv
HORS_ISO = {'/', '/en'}  # accueils FR et EN : design de la DA, pas iso
only_tpl = sys.argv[sys.argv.index('--tpl') + 1] if '--tpl' in sys.argv else None
only_path = sys.argv[sys.argv.index('--path') + 1] if '--path' in sys.argv else None
pages, chrome = C.load(traduites=True)  # version anglaise complète : les pages traduites sont jugées sur leur traduction
B = C.base(site)

def norm(t):
    t = html.unescape(t or '').replace('\xa0', ' ').replace('​', '').replace('­', '')
    return re.sub(r'\s+', ' ', t).strip()

def words(soup_list):
    c = collections.Counter()
    for s in soup_list:
        for w in norm(s.get_text(' ')).split(' '):
            if w: c[w] += 1
    return c

def headings(soup_list):
    out = []
    for s in soup_list:
        for h in s.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            out.append((h.name, norm(h.get_text(' '))))
    return out

def links(soup_list):
    c = collections.Counter()
    for s in soup_list:
        for a in s.find_all('a', href=True):
            c[a['href'].strip()] += 1
    return c

def imgs(soup_list):
    c = collections.Counter()
    for s in soup_list:
        for i in s.find_all('img'):
            src = i.get('src') or i.get('data-src') or ''
            if '/wp-content/themes/' in src: continue
            c[(src, norm(i.get('alt')))] += 1
        for e in s.find_all(attrs={'data-bg': True}):
            if '/wp-content/themes/' in e['data-bg']: continue
            c[(e['data-bg'], '<fond>')] += 1
    return c

def iframes(soup_list):
    return collections.Counter(i.get('src', '') for s in soup_list for i in s.find_all('iframe'))

def orig_regions(p):
    if p['tpl'] == 'email':
        return [BeautifulSoup(C.rewrite(p['body_html'], site), 'html.parser')]
    return [BeautifulSoup(C.rewrite(b['html'], site), 'html.parser') for b in p['blocks']]

def new_regions(doc):
    regs = doc.select('[data-iso]')
    # régions imbriquées : on ne garde que les plus hautes
    top = [r for r in regs if not any(p in regs for p in r.parents)]
    out = []
    for r in top:
        r2 = BeautifulSoup(str(r), 'html.parser')
        for sk in r2.select('[data-iso-skip]'): sk.decompose()
        out.append(r2)
    return out

def head_of(doc):
    h = doc.head or doc
    t = h.find('title')
    metas = sorted((m.get('name') and 'name' or m.get('property') and 'property' or 'http-equiv', m.get('name') or m.get('property') or m.get('http-equiv'), m.get('content', ''))
                   for m in h.find_all('meta') if (m.get('name') or m.get('property') or m.get('http-equiv')) and (m.get('name') or m.get('property') or m.get('http-equiv')).lower() not in ('viewport', 'theme-color', 'color-scheme', 'generator', 'msapplication-tileimage'))
    can = [l.get('href') for l in h.find_all('link') if 'canonical' in (l.get('rel') or [])]
    alt = sorted((l.get('hreflang'), l.get('href')) for l in h.find_all('link') if 'alternate' in (l.get('rel') or []) and l.get('hreflang'))
    ld = [x.string for x in doc.find_all('script', type='application/ld+json')]
    lang = (doc.find('html') or {}).get('lang') if doc.find('html') else None
    return {'title': t.get_text() if t else None, 'metas': metas, 'canonical': can[0] if can else None, 'alternates': alt, 'jsonld': ld, 'lang': lang}

def head_expected(p):
    h = p['head']
    return {
        'title': h.get('title'),
        'metas': sorted((m['attr'], m['key'], C.abs_live_to_site(m['content'], site)) for m in h.get('metas', [])),
        'canonical': C.abs_live_to_site(h.get('canonical'), site) if h.get('canonical') else None,
        'alternates': sorted((a['hreflang'], C.abs_live_to_site(a['href'], site)) for a in h.get('alternates', [])),
        'jsonld': [C.jsonld_to_site(j, site) for j in h.get('jsonld', [])],
        'lang': C.html_lang(p),
    }

def nav_links(lang):
    """Liens du menu principal et du pied de page actuels (attendus sur chaque page à gabarit)."""
    ch = chrome[lang]
    out = set()
    def walk(items):
        for it in items:
            if it.get('href'): out.add(C.rewrite(it['href'], site))
            walk(it.get('children', []))
    walk(ch['menu'])
    f = BeautifulSoup(C.rewrite(ch['footer_html'], site), 'html.parser')
    for a in f.find_all('a', href=True): out.add(a['href'].strip())
    return out

def diffc(a, b, n=6):
    miss = list((a - b).items())[:n]; extra = list((b - a).items())[:n]
    return {'manque': miss, 'en_trop': extra}

report = {'site': site, 'pages': {}, 'par_gabarit': {}}
red_file = os.path.join(C.site_dir(site), '_redirects.json')
red = json.load(open(red_file)) if os.path.exists(red_file) else {}
red_ko = [p['path'] for p in pages if p['status'] in (301, 302) and p['path'] not in red]

stats = collections.defaultdict(lambda: collections.Counter())
NAV = {k: nav_links(k) for k in chrome}
for p in pages:
    if p['status'] != 200: continue
    if only_tpl and p['tpl'] != only_tpl: continue
    if only_path and p['path'] != only_path: continue
    tpl = p['tpl']; stats[tpl]['pages'] += 1
    f = C.out_file(site, p['path'])
    errs = {}
    if not os.path.exists(f):
        errs['fichier'] = 'absent'
    elif tpl == 'vide':
        if open(f, encoding='utf-8').read().strip(): errs['vide'] = 'la page actuelle est blanche (200 sans contenu) : le fichier doit être vide'
    else:
        doc = BeautifulSoup(open(f, encoding='utf-8').read(), 'html.parser')
        he, hn = head_expected(p), head_of(doc)
        for k in he:
            if he[k] != hn[k]: errs['head.' + k] = {'attendu': he[k], 'trouve': hn[k]}
        o, n = orig_regions(p), new_regions(doc)
        if p['path'] in HORS_ISO: n = None; o = None
        if o is None: pass
        elif not n: errs['data-iso'] = 'aucune région data-iso'
        else:
            ho, hn2 = headings(o), headings(n)
            if ho != hn2: errs['titres'] = {'attendu': ho[:12], 'trouve': hn2[:12]}
            wo, wn = words(o), words(n)
            if wo != wn: errs['texte'] = diffc(wo, wn)
            lo, ln = links(o), links(n)
            if lo != ln: errs['liens'] = diffc(lo, ln)
            io, in_ = imgs(o), imgs(n)
            # Espace adhérent (/pro) : images libres depuis le 3 novembre (Lucas : « tu peux changer les images, le but c'est d'avoir un truc sympa »)
            if io != in_ and p.get('site') != 'pro': errs['images'] = diffc(io, in_)
            fo, fn = iframes(o), iframes(n)
            if fo != fn: errs['iframes'] = diffc(fo, fn)
        if tpl != 'email' and not (doc.find('header') and doc.find('footer')):
            errs['habillage'] = 'en-tête ou pied de la DA absent'
        if tpl != 'email' and NAVCHK:
            outside = BeautifulSoup(str(doc), 'html.parser')
            for r in outside.select('[data-iso]'): r.decompose()
            have = set(a['href'].strip() for a in outside.find_all('a', href=True))
            miss = sorted(NAV[p['lang']] - have)
            if miss: errs['navigation'] = miss[:10]
    for k in errs: stats[tpl][k.split('.')[0] if not k.startswith('head') else k] += 1
    if errs: report['pages'][p['path']] = {'tpl': tpl, 'erreurs': errs}
    else: stats[tpl]['ok'] += 1

report['par_gabarit'] = {k: dict(v) for k, v in stats.items()}
report['redirections_manquantes'] = red_ko
tot = sum(v['pages'] for v in stats.values()); ok = sum(v['ok'] for v in stats.values())
os.makedirs(C.site_dir(site), exist_ok=True)
json.dump(report, open(os.path.join(C.site_dir(site), '_iso-rapport.json'), 'w'), ensure_ascii=False, indent=1)
print(f'{site} : {ok}/{tot} pages iso · redirections manquantes : {len(red_ko)}')
for k, v in sorted(stats.items(), key=lambda x: -x[1]['pages']):
    print(f"  {k:12} {v['ok']:4}/{v['pages']:<4}", ' '.join(f'{a}:{b}' for a, b in v.items() if a not in ('ok', 'pages')))
if VERB:
    for pth, r in list(report['pages'].items())[:int(os.environ.get('N', '5'))]:
        print('\n==', pth, r['tpl'])
        print(json.dumps(r['erreurs'], ensure_ascii=False, indent=1)[:3000])
