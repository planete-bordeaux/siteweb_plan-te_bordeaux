# Noyau commun des recopies iso (DA 46 et DA 40).
# Les gabarits de chaque DA (build_da46.py, build_da40.py) ne s'occupent que de la mise en page :
# le <head> SEO, l'emplacement des fichiers, les redirections et le plan du site viennent d'ici, à l'identique du site actuel.
import json, os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DATA = os.path.join(PROJ, 'ressources-client', 'site-actuel')
DATA_PRO = os.path.join(PROJ, 'ressources-client', 'site-pro')
LIVE = 'https://www.planete-bordeaux.fr'
LIVE_PRO = 'https://pro.planete-bordeaux.fr'
# hôte actuel -> préfixe dans la DA (le site pro / espace adhérent est servi sous /daNN/pro/)
HOSTS = ((LIVE_PRO, '/pro'), (LIVE, ''), ('https://planete-bordeaux.fr', ''))

EN_CARTE = {}   # {chemin FR: chemin EN}, rempli par load(traduites=True)

def load(pro=True, traduites=False):
    """Pages des deux sites (www puis pro, champ 'site') et habillages : chrome['fr'], chrome['en'], chrome['pro'].
    traduites=True : ajoute la version anglaise complète (traduction_en.py) — pages anglaises nouvelles, pages anglaises
    restées en français remplacées par leur traduction, et p['en_path'] sur chaque page française."""
    pages = json.load(open(os.path.join(DATA, 'pages.json'), encoding='utf-8'))
    chrome = json.load(open(os.path.join(DATA, 'chrome.json'), encoding='utf-8'))
    for p in pages: p.setdefault('site', 'www')
    if pro and os.path.exists(os.path.join(DATA_PRO, 'pages.json')):
        pages += json.load(open(os.path.join(DATA_PRO, 'pages.json'), encoding='utf-8'))
        chrome.update(json.load(open(os.path.join(DATA_PRO, 'chrome.json'), encoding='utf-8')))
    if traduites:
        import traduction_en as T
        ajout, remplace, carte = T.pages_traduites(pages)
        pages = [remplace.get(p['path'], p) for p in pages] + ajout
        for x in T.DA_SEULES: carte.setdefault(x, '/en' + x)
        for p in pages:
            if p.get('lang') == 'fr' and p['path'] in carte: p['en_path'] = carte[p['path']]
        EN_CARTE.clear(); EN_CARTE.update(carte)
    return pages, chrome

# « Contenu amélioré » : pour chaque type de page nouveau, la page d'exemple réécrite et étoffée (ameliore/pages/*.json).
# Servie à la même adresse suivie de ?contenu=ameliore ; hors contrôle iso (ce n'est pas le contenu du site actuel).
AMELIORE = os.path.join(HERE, 'ameliore', 'pages')
SUFFIXE_AMELIORE = '?contenu=ameliore'

def ameliorees(pages=None):
    import glob, copy
    if pages is None: pages, _ = load()
    by = {p['path']: p for p in pages}
    out = []
    for f in sorted(glob.glob(os.path.join(AMELIORE, '*.json'))):
        try: a = json.load(open(f, encoding='utf-8'))
        except ValueError as e: print('contenu amélioré illisible :', f, e); continue
        o = by.get(a.get('path'))
        if not o: print('contenu amélioré : page inconnue', a.get('path')); continue
        q = copy.deepcopy(o)
        for k in ('head', 'blocks', 'crumb'):
            if a.get(k) is not None: q[k] = a[k]
        for b in q.get('blocks', []):   # tableaux dans un cadre qui défile sur mobile (.t-am, feuilles des DA)
            b['html'] = re.sub(r'(<table\b)', r'<div class="t-am">\1', b['html']).replace('</table>', '</table></div>')
        q['path'] = o['path'] + SUFFIXE_AMELIORE
        q['ameliore'] = True; q['cle'] = os.path.basename(f)[:-5]
        out.append(q)
    return out

def est_en(path):
    return path == '/en' or path.startswith('/en/') or path.startswith('/en?') or path == '/pro/en' or path.startswith('/pro/en/')

def site_dir(site):
    return os.path.join(PROJ, 'maquettes', site)

def base(site):
    return '/' + site

def rewrite(s, site):
    """{{B}} -> /da46 (liens internes et médias)."""
    return s.replace('{{B}}', base(site)) if s else s

def qslug(q):
    return re.sub(r'[=&]', '-', re.sub(r'[^a-zA-Z0-9=&_-]', '', q))

def out_file(site, path):
    """Chemin du fichier HTML pour une adresse du site actuel (mêmes règles que server.js)."""
    p, _, q = path.partition('?')
    p = p.strip('/')
    d = os.path.join(site_dir(site), *[x for x in p.split('/') if x])
    return os.path.join(d, ('index--' + qslug(q) + '.html') if q else 'index.html')

def abs_live_to_site(u, site):
    """https://www.planete-bordeaux.fr/x -> __ORIGIN__/da46/x (le serveur remplace __ORIGIN__ par l'adresse de la maquette)."""
    if not u: return u
    for host, pre in HOSTS:
        if u == host or u.startswith(host + '/') or u.startswith(host + '?'):
            rest = u[len(host):] or '/'
            if pre and rest == '/': return '__ORIGIN__' + base(site) + pre
            return '__ORIGIN__' + base(site) + pre + rest
    return u

def jsonld_to_site(j, site):
    """Adresses du site actuel dans le JSON-LD (Yoast) -> adresses de la maquette."""
    for host, pre in HOSTS:
        j = j.replace(host + '/', '__ORIGIN__' + base(site) + pre + '/').replace(host.replace('/', '\\/') + '\\/', ('__ORIGIN__' + base(site) + pre).replace('/', '\\/') + '\\/')
    return j

def esc(s):
    return html.escape(s or '', quote=True)

def head_iso(page, site):
    """Balises SEO du site actuel, à l'identique : title, metas, canonical, hreflang, JSON-LD.
    Seules les adresses absolues du site actuel sont transposées vers la maquette (__ORIGIN__/da46/...)."""
    h = page['head']
    out = []
    t = h.get('title')
    out.append('<title>%s</title>' % esc(t) if t is not None else '')
    for m in h.get('metas', []):
        out.append('<meta %s="%s" content="%s">' % (m['attr'], esc(m['key']), esc(abs_live_to_site(m['content'], site))))
    if h.get('canonical'):
        out.append('<link rel="canonical" href="%s">' % esc(abs_live_to_site(h['canonical'], site)))
    for a in h.get('alternates', []):
        out.append('<link rel="alternate" hreflang="%s" href="%s">' % (esc(a['hreflang']), esc(abs_live_to_site(a['href'], site))))
    for j in h.get('jsonld', []):
        out.append('<script type="application/ld+json">%s</script>' % jsonld_to_site(j, site))
    return '\n'.join(x for x in out if x)

def html_lang(page):
    return (page.get('head') or {}).get('html_lang') or ('en' if page.get('lang') == 'en' else 'fr')

def write(site, path, content):
    # pages anglaises : liens vers les pages anglaises et derniers libellés de l'habillage traduits
    if content and EN_CARTE and est_en(path):
        import traduction_en as T
        content = T.finir(content, base(site))
    f = out_file(site, path)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8').write(content)
    return f

def write_redirects(site, pages):
    """Redirections du site actuel (301/302), reproduites par server.js."""
    red = {}
    for p in pages:
        if p['status'] in (301, 302, 303, 307, 308):
            to = p.get('to') or ''
            for host, pre in HOSTS:
                if to and to.startswith(host): to = (pre + (to[len(host):] or '/')) if pre else (to[len(host):] or '/')
            if to and to != '/' and to.endswith('/') and not to.startswith('http'): to = to.rstrip('/')
            red[p['path']] = {'status': p['status'], 'to': to}
    os.makedirs(site_dir(site), exist_ok=True)
    json.dump(red, open(os.path.join(site_dir(site), '_redirects.json'), 'w'), ensure_ascii=False, indent=0)
    return red

def clean_site(site):
    """Vide le dossier de sortie (sauf les ressources _da/ si on le demande)."""
    import shutil
    d = site_dir(site)
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d)
