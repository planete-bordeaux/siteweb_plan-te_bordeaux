# Extraction iso du site actuel : une fiche JSON par adresse, sans rien réécrire du texte.
# Entrée : ressources-client/site-actuel/{index.json,html/}  (crawl.py)
# Sortie : ressources-client/site-actuel/pages.json, medias.json
#
# Pour chaque page :
#   url, path (avec ?paramètres), lang, status, tpl (gabarit du site actuel)
#   head : title (texte brut), metas [{name|property, content}], canonical, alternates [{hreflang, href}],
#          jsonld [..], html_lang, robots
#   crumb : [{label, href}]                 fil d'Ariane
#   blocks : [{id, cls, html}]              blocs de contenu du <body> (hors en-tête, menu, pied), HTML nettoyé
#   body_html : (newsletters e-mail) le contenu du <body> complet
# Les liens internes deviennent « {{B}}/chemin », les médias « {{B}}/wp-content/... » ({{B}} = préfixe de la DA).
import json, os, re, sys, urllib.parse
from bs4 import BeautifulSoup, Comment

# Deux sites : le grand public (www, à la racine de la DA) et l'espace pro / adhérents (pro, sous /pro de la DA).
# EXTRACT_SITE=pro python3 extract.py ressources-client/site-pro
SITE = os.environ.get('EXTRACT_SITE', 'www')
ROOT = sys.argv[1] if len(sys.argv) > 1 else ('ressources-client/site-actuel' if SITE == 'www' else 'ressources-client/site-pro')
HOSTMAP = {'www.planete-bordeaux.fr': '', 'planete-bordeaux.fr': '', 'pro.planete-bordeaux.fr': '/pro'}
HOSTS = tuple(HOSTMAP)
B = 'https://www.planete-bordeaux.fr' if SITE == 'www' else 'https://pro.planete-bordeaux.fr'
PREFIX = HOSTMAP[urllib.parse.urlsplit(B).netloc]
idx = json.load(open(os.path.join(ROOT, 'index.json')))
medias = set()
theme_imgs = set()

def internal(href):
    """Lien interne -> {{B}}/chemin ; sinon None."""
    if not href: return None
    h = href.strip()
    if h.startswith(('mailto:', 'tel:', 'javascript:', '#')): return None
    u = urllib.parse.urljoin(B + '/', h)
    p = urllib.parse.urlsplit(u)
    if p.netloc not in HOSTS: return None
    pre = HOSTMAP[p.netloc]
    path = re.sub(r'/{2,}', '/', p.path) or '/'
    if path.startswith('/wp-content/uploads/'):
        medias.add(pre + path); return '{{B}}' + pre + path + (('?' + p.query) if p.query else '')
    if path.startswith('/wp-content/') or path.startswith('/wp-json') or path.startswith('/wp-admin'):
        theme_imgs.add(pre + path); return 'https://' + p.netloc + path + (('?' + p.query) if p.query else '')  # thème / WordPress : gardé en absolu
    if path != '/' and path.endswith('/') and not path.startswith('/wp-'): path = path.rstrip('/')
    full = pre + (path if path != '/' or not pre else '')
    return '{{B}}' + (full or '/') + (('?' + p.query) if p.query else '') + (('#' + p.fragment) if p.fragment else '')

def media_url(src):
    if not src: return src
    r = internal(src)
    return r if r else src

BG = re.compile(r'background(?:-image)?\s*:\s*url\(\s*[\'"]?([^\'")]+)')

def clean(el):
    """Nettoie un fragment : retire scripts, commentaires, styles inline (sauf image de fond -> data-bg), réécrit liens et médias."""
    for t in el.find_all(['script', 'style', 'noscript', 'link', 'meta']): t.decompose()
    # doublons « mobile » du thème actuel (titre, menu de gauche, encadrés répétés en version téléphone)
    # et commandes de carrousel : ce ne sont pas des contenus
    for t in el.select('.visible-xs, .visible-xs-block, #xs-left-nav, .carousel-control, .carousel-indicators'): t.decompose()
    for c in el.find_all(string=lambda x: isinstance(x, Comment)): c.extract()
    for t in el.find_all(True):
        st = t.get('style')
        if st:
            m = BG.search(st)
            if m: t['data-bg'] = media_url(m.group(1))
            del t['style']
        for a in ('href', 'action'):
            if t.get(a):
                r = internal(t[a])
                if r: t[a] = r
        for a in ('src', 'data-src', 'data-lazy-src', 'poster'):
            if t.get(a): t[a] = media_url(t[a])
        for a in ('srcset', 'data-srcset'):
            if t.get(a):
                t[a] = ', '.join(' '.join([media_url(p.strip().split(' ')[0])] + p.strip().split(' ')[1:]) for p in t[a].split(',') if p.strip())
        for a in list(t.attrs):
            if a.startswith('on') or a in ('data-toggle', 'data-ride', 'data-slide', 'data-slide-to', 'data-target', 'data-interval'):
                del t[a]
    return el

def head_of(s):
    h = s.head or s
    title = h.find('title')
    metas = []
    for m in h.find_all('meta'):
        k = m.get('name') or m.get('property') or m.get('http-equiv')
        if not k or k.lower() in ('viewport', 'generator', 'msapplication-tileimage'): continue
        metas.append({'key': k, 'attr': 'name' if m.get('name') else ('property' if m.get('property') else 'http-equiv'), 'content': m.get('content', '')})
    canonical = None; alternates = []
    for l in h.find_all('link'):
        rel = ' '.join(l.get('rel', []))
        if rel == 'canonical': canonical = l.get('href')
        elif rel == 'alternate' and l.get('hreflang'): alternates.append({'hreflang': l['hreflang'], 'href': l.get('href')})
        elif rel == 'shortlink': pass
    jsonld = [x.string for x in s.find_all('script', type='application/ld+json') if x.string]
    htmls = s.find_all('html')
    lang = None
    for x in htmls:
        if x.get('lang'): lang = x['lang']
    return {
        'title': title.get_text() if title else None,
        'metas': metas,
        'canonical': canonical,
        'alternates': alternates,
        'jsonld': jsonld,
        'html_lang': lang,
    }

def to_path(u):
    p = u[len(B):] or '/'
    if PREFIX: return PREFIX + (p if p != '/' else '')
    return p

def tpl_of(s, path, parts):
    if not s.find(id='header'): return 'email'
    ids = [p['id'] for p in parts]
    si = s.find(id='single-item')
    sic = ' '.join(si.get('class', [])) if si else ''
    if s.find(id='front-slider'): return 'accueil'
    if s.find(id='contact'): return 'contact'
    if s.find(id='years'): return 'millesimes'
    if s.find(id='letters'): return 'lexique'
    if s.find(id='archive'): return 'liste'
    if si and 'grape' in sic: return 'cepage'
    if si and 'recipe' in sic: return 'recette'
    if si and 'winegrower' in sic: return 'vigneron'
    if si and 'event' in sic: return 'evenement'
    if si: return 'actualite'
    if s.find(class_='jevote') or s.find(id='toggler'): return 'concours'
    if s.find(id='art') and path.startswith(('/author', '/en/author')): return 'auteur'
    if s.find(id='art'): return 'page-art'
    if s.find(id='main-image'): return 'page-titre'
    if s.find(id='single-content'): return 'page'
    return 'autre'

pages = []
for u, v in sorted(idx.items()):
    path = to_path(u)
    rec = {'url': u, 'path': path, 'status': v['status'], 'site': SITE}
    if v['status'] != 200:
        if v.get('location'):
            loc = v['location']
            lp = urllib.parse.urlsplit(urllib.parse.urljoin(B + '/', loc))
            if lp.netloc in HOSTMAP:
                pp = re.sub(r'/{2,}', '/', lp.path) or '/'
                if pp != '/' and pp.endswith('/'): pp = pp.rstrip('/')
                pre = HOSTMAP[lp.netloc]
                rec['to'] = (pre + (pp if pp != '/' or not pre else '')) or '/'
                if lp.query: rec['to'] += '?' + lp.query
            else:
                rec['to'] = loc
        pages.append(rec); continue
    if 'file' not in v:
        # 200 sans contenu : la page actuelle est blanche ; reproduite telle quelle (fichier vide)
        rec.update({'tpl': 'vide', 'lang': 'fr', 'head': {'title': None, 'metas': [], 'canonical': None, 'alternates': [], 'jsonld': [], 'html_lang': None}, 'blocks': []})
        pages.append(rec); continue
    raw = open(os.path.join(ROOT, 'html', v['file']), encoding='utf-8', errors='replace').read()
    s = BeautifulSoup(raw, 'html.parser')
    rec['head'] = head_of(s)
    rp = path[len(PREFIX):] if PREFIX else path
    rec['site'] = SITE
    rec['lang'] = 'en' if rp == '/en' or rp.startswith(('/en/', '/en?')) else 'fr'
    if not s.find(id='header'):
        body = s.body or s
        rec['tpl'] = 'email'
        rec['body_html'] = str(clean(body)).replace('<body', '<div data-email-body', 1).rsplit('</body>', 1)[0] + '</div>'
        pages.append(rec); continue
    # fil d'Ariane
    crumb = []
    bc = s.find(id='breadcrumb')
    if bc:
        for a in bc.find_all(['a', 'span', 'li', 'strong']):
            if a.name == 'a':
                crumb.append({'label': a.get_text(' ', strip=True), 'href': internal(a.get('href')) or a.get('href')})
        last = bc.get_text(' ', strip=True)
        rec['crumb_text'] = last
    rec['crumb'] = crumb
    blocks = []
    for c in s.body.find_all(recursive=False):
        if c.name in ('script', 'style', 'noscript') or c.get('id') in ('header', 'nav', 'menu-mobile', 'footer', 'breadcrumb'): continue
        if c.name is None: continue
        if not c.get_text(strip=True) and not c.find(['img', 'iframe', 'video']) and not BG.search(str(c)): continue
        blocks.append({'id': c.get('id') or '', 'cls': ' '.join(c.get('class', [])), 'html': str(clean(c))})
    rec['tpl'] = tpl_of(s, path, blocks)
    rec['blocks'] = blocks
    # menu et pied du site actuel (une seule fois par langue)
    pages.append(rec)

# menu principal et pied de page (FR et EN), pour reconstruire la navigation à l'identique
chrome = {}
for lang, path in ((('fr', '/'), ('en', '/en')) if SITE == 'www' else (('pro', '/'),)):
    v = idx.get(B + path) or idx.get(B + path + '/')
    s = BeautifulSoup(open(os.path.join(ROOT, 'html', v['file']), encoding='utf-8').read(), 'html.parser')
    def menu(ul):
        out = []
        for li in ul.find_all('li', recursive=False):
            a = li.find('a', recursive=False)
            sub = li.find('ul', recursive=False)
            out.append({'label': a.get_text(' ', strip=True) if a else '', 'href': internal(a.get('href')) or a.get('href') if a else None,
                        'cls': ' '.join(li.get('class', [])), 'children': menu(sub) if sub else []})
        return out
    nav = s.find(id='nav').find('ul')
    tools = s.find(id='tools'); hdr = s.find(id='header')
    chrome[lang] = {
        'menu': menu(nav),
        'header_html': str(clean(hdr)),
        'footer_html': str(clean(s.find(id='footer'))),
    }

json.dump(pages, open(os.path.join(ROOT, 'pages.json'), 'w'), ensure_ascii=False)
json.dump(chrome, open(os.path.join(ROOT, 'chrome.json'), 'w'), ensure_ascii=False, indent=1)
json.dump({'uploads': sorted(medias), 'theme': sorted(theme_imgs)}, open(os.path.join(ROOT, 'medias.json'), 'w'), indent=0)
import collections
print(len(pages), 'adresses ·', collections.Counter(p.get('tpl', p['status']) for p in pages))
print(len(medias), 'médias uploads ·', len(theme_imgs), 'images du thème')
