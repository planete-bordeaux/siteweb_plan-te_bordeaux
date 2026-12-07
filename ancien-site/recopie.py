# Recopie statique de l'ancien site (www et pro.planete-bordeaux.fr), servie par production/server.js
# en attendant la DA 54. Les adresses restent identiques ; chaque domaine a son dossier.
#   python3 presentation/outils/recopie/crawl.py …   (copie HTML, voir LISEZMOI.md)
#   python3 ancien-site/recopie.py                    → ancien-site/site.nosync/{www,pro}/ + _hotes.json
# Les pages viennent de ancien-site/crawl.nosync/<hôte>/ ; le thème, les images et les PDF sont téléchargés
# (ou repris en liens physiques depuis production/medias.nosync quand ils y sont déjà).
import os, re, json, sys, shutil, urllib.parse, urllib.request, html
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CRAWL = os.path.join(HERE, 'crawl.nosync')
DST = os.path.join(HERE, 'site.nosync')
MED = os.path.join(HERE, '..', 'production', 'medias.nosync')
SITES = {'www': 'www.planete-bordeaux.fr', 'pro': 'pro.planete-bordeaux.fr'}
HOTE = {'www.planete-bordeaux.fr': 'www', 'planete-bordeaux.fr': 'www', 'pro.planete-bordeaux.fr': 'pro'}
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'}
EXT = re.compile(r'\.(css|js|mjs|json|xml|txt|ico|png|jpe?g|gif|webp|avif|svg|bmp|tiff?|woff2?|ttf|otf|eot|pdf|zip|rar|docx?|xlsx?|pptx?|odt|ods|csv|mp4|webm|mov|m4v|mp3|wav|ogg|swf|flv|kml|gpx|map)$', re.I)
ATTR = re.compile(r'''(?:src|href|data-src|data-lazy-src|data-bg|data-background|data-image|data-thumb|data-full|poster|content|data-href|data-url)\s*=\s*["']([^"']+)["']''', re.I)
SRCSET = re.compile(r'''(?:srcset|data-srcset|data-lazy-srcset)\s*=\s*["']([^"']+)["']''', re.I)
STYLEURL = re.compile(r'''url\(\s*(?:&quot;|["'])?([^)"'&]+?)(?:&quot;|["'])?\s*\)''', re.I)
CSSIMPORT = re.compile(r'''@import\s+(?:url\()?["']?([^"')\s;]+)''', re.I)

def qslug(q): return re.sub(r'[=&]', '-', re.sub(r'[^a-zA-Z0-9=&_-]', '', q))

def chemin_page(u):
    p = urllib.parse.urlsplit(u)
    path = urllib.parse.unquote(p.path).strip('/')
    f = 'index--' + qslug(p.query) + '.html' if p.query else 'index.html'
    return os.path.join(path, f) if path else f

def resout(base, v):
    """URL d'un fichier de nos hôtes → (site, chemin) ou None."""
    v = html.unescape(v.strip())
    if not v or v.startswith(('data:', 'mailto:', 'tel:', 'javascript:', '#')): return None
    u = urllib.parse.urljoin(base, v)
    p = urllib.parse.urlsplit(u)
    h = HOTE.get(p.netloc.lower())
    if not h: return None
    path = re.sub(r'/{2,}', '/', p.path)
    if not path or path.endswith('/'): return None
    if not (EXT.search(path) or path.startswith(('/wp-content/', '/wp-includes/'))): return None
    if path.endswith('.php'): return None
    return h, path

def cible(h, path):
    return os.path.normpath(os.path.join(DST, h, urllib.parse.unquote(path).lstrip('/')))

def telecharge(item):
    h, path = item
    f = cible(h, path)
    if not f.startswith(os.path.join(DST, h) + os.sep): return item, 'refusé'
    if os.path.isfile(f): return item, 'déjà'
    os.makedirs(os.path.dirname(f), exist_ok=True)
    m = os.path.join(MED, h, urllib.parse.unquote(path).lstrip('/'))
    if os.path.isfile(m):
        try: os.link(m, f)
        except OSError: shutil.copy2(m, f)
        return item, 'repris'
    url = 'https://' + SITES[h] + urllib.parse.quote(urllib.parse.unquote(path), safe='/%:@!$&\'()*+,;=~-._')
    for _ in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60)
            data = r.read()
            open(f + '.part', 'wb').write(data); os.replace(f + '.part', f)
            return item, 'téléchargé'
        except urllib.error.HTTPError as e:
            return item, 'http %d' % e.code
        except Exception:
            continue
    return item, 'échec'

# --- réécriture des pages : liens et fichiers du même domaine en relatif (le site marche sur l'adresse Railway avant la bascule)
GARDE_ABS = re.compile(r'''\brel\s*=\s*["'](?:canonical|alternate|shortlink|prev|next|pingback|https://api\.w\.org/)["']|<meta\b''', re.I)
TAG = re.compile(r'<(?:a|img|source|link|script|iframe|form|video|audio|embed|object|track|area|input|div|section|span|li|figure)\b[^>]*>', re.I)

def relatifs(s, h):
    dom = re.escape(SITES[h]) if h == 'pro' else r'(?:www\.)?planete-bordeaux\.fr'
    absu = re.compile(r'''((?:href|src|srcset|data-src|data-srcset|data-lazy-src|data-bg|poster|action|data-href|style)\s*=\s*["'](?:[^"']*?,\s*)?)(?:https?:)?//''' + dom + r'''(?=[/"'?#])''', re.I)
    def tag(m):
        t = m.group(0)
        if GARDE_ABS.search(t): return t
        for _ in range(20):   # plusieurs adresses dans un même attribut (srcset)
            t2 = absu.sub(r'\1', t)
            if t2 == t: break
            t = t2
        return t
    s = TAG.sub(tag, s)
    s = re.sub(r'url\((\s*["\']?)(?:https?:)?//' + dom + r'(?=/)', r'url(\1', s)
    s = re.sub(r'"ajax_url":"https?:\\/\\/' + dom + r'\\/', r'"ajax_url":"\\/', s)
    return s

def main():
    os.makedirs(DST, exist_ok=True)
    a_telecharger = set(); n_pages = 0
    for h, dom in SITES.items():
        idx = json.load(open(os.path.join(CRAWL, h, 'index.json')))
        redir = {}
        for u, r in idx.items():
            p = urllib.parse.urlsplit(u)
            key = (p.path.rstrip('/') or '/') + ('?' + p.query if p.query else '')
            if r.get('location'):
                to = r['location']; q = urllib.parse.urlsplit(to)
                if HOTE.get(q.netloc.lower()) == h: to = (q.path or '/') + ('?' + q.query if q.query else '')
                redir[key] = {'to': to, 'status': r['status']}
            if r.get('status') != 200 or 'file' not in r: continue
            s = open(os.path.join(CRAWL, h, 'html', r['file']), encoding='utf-8', errors='surrogateescape').read()
            for m in ATTR.finditer(s):
                x = resout(u, m.group(1))
                if x: a_telecharger.add(x)
            for m in SRCSET.finditer(s):
                for part in m.group(1).split(','):
                    x = resout(u, part.strip().split(' ')[0])
                    if x: a_telecharger.add(x)
            for m in STYLEURL.finditer(s):
                x = resout(u, m.group(1))
                if x: a_telecharger.add(x)
            f = os.path.join(DST, h, chemin_page(u))
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, 'w', encoding='utf-8', errors='surrogateescape').write(relatifs(s, h))
            n_pages += 1
        json.dump(redir, open(os.path.join(DST, h, '_redirects.json'), 'w'), ensure_ascii=False, indent=0)
        # page 404, robots.txt et plans du site d'origine
        for chem, dest in (('/page-introuvable-recopie-' + h, '404/index.html'), ('/robots.txt', 'robots.txt')):
            try:
                body = urllib.request.urlopen(urllib.request.Request('https://' + dom + chem, headers=UA), timeout=40).read()
            except urllib.error.HTTPError as e:
                body = e.read()
            except Exception:
                continue
            ff = os.path.join(DST, h, dest); os.makedirs(os.path.dirname(ff), exist_ok=True)
            txt = body.decode('utf-8', 'surrogateescape')
            if dest.endswith('.html'):
                txt = relatifs(txt, h)
                for m in ATTR.finditer(txt):
                    x = resout('https://' + dom + '/', m.group(1))
                    if x: a_telecharger.add(x)
            open(ff, 'w', encoding='utf-8', errors='surrogateescape').write(txt)
        vus = set(); file = ['/wp-sitemap.xml', '/sitemap.xml', '/sitemap_index.xml']
        while file:
            chem = file.pop()
            if chem in vus: continue
            vus.add(chem)
            try: body = urllib.request.urlopen(urllib.request.Request('https://' + dom + chem, headers=UA), timeout=40).read()
            except Exception: continue
            if not body.lstrip().startswith(b'<?xml') and b'<urlset' not in body and b'<sitemapindex' not in body: continue
            ff = os.path.join(DST, h, chem.lstrip('/')); os.makedirs(os.path.dirname(ff), exist_ok=True)
            open(ff, 'wb').write(body)
            for loc in re.findall(rb'<loc>\s*([^<]+?\.xml[^<]*)\s*</loc>', body):
                q = urllib.parse.urlsplit(html.unescape(loc.decode()))
                if HOTE.get(q.netloc) == h: file.append(q.path + ('?' + q.query if q.query else ''))
            for xsl in re.findall(rb'href="([^"]+\.xsl[^"]*)"', body):
                x = resout('https://' + dom + chem, xsl.decode())
                if x: a_telecharger.add(x)
    print(f'{n_pages} pages écrites, {len(a_telecharger)} fichiers à récupérer', flush=True)

    stats = {}; echecs = []; faits = set(); tour = 0
    while a_telecharger:
        tour += 1
        lot = sorted(a_telecharger - faits); faits |= set(lot); a_telecharger = set()
        with ThreadPoolExecutor(16) as ex:
            for i, (item, st) in enumerate(ex.map(telecharge, lot)):
                stats[st] = stats.get(st, 0) + 1
                if st.startswith(('http', 'échec', 'refusé')): echecs.append((item, st))
                if i % 1000 == 999: print(f'  tour {tour} : {i + 1}/{len(lot)} {stats}', flush=True)
        # feuilles de style : polices, images de fond, @import
        for h, path in lot:
            if not path.lower().endswith('.css'): continue
            f = cible(h, path)
            if not os.path.isfile(f): continue
            css = open(f, encoding='utf-8', errors='ignore').read()
            base = 'https://' + SITES[h] + path
            for m in list(STYLEURL.finditer(css)) + list(CSSIMPORT.finditer(css)):
                x = resout(base, m.group(1))
                if x and x not in faits: a_telecharger.add(x)
    print('fichiers :', stats)
    json.dump([[h, p, st] for (h, p), st in echecs], open(os.path.join(HERE, 'recopie-echecs.json'), 'w'), ensure_ascii=False, indent=0)
    json.dump({'www.planete-bordeaux.fr': 'www', 'pro.planete-bordeaux.fr': 'pro', 'planete-bordeaux.fr': '=https://www.planete-bordeaux.fr', '*': 'www'},
              open(os.path.join(DST, '_hotes.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
