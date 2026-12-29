#!/usr/bin/env python3
# Reprend dans le CMS les e-mails publiés sur l'ancien WordPress APRÈS la recopie (flashs de www, lettres de l'espace pro).
#   python3 site/outils/reprendre.py                     toutes les pages manquantes (sitemaps de l'ancien site)
#   python3 site/outils/reprendre.py /pro/newsletter/x   ces pages seulement, réécrites si elles existent déjà
# Pour chaque page : même nettoyage que la recopie (presentation/outils/recopie/extract.py), même habillage que les pages
# du même type de la DA 54, puis contenu + gabarit (extraire.compile_page). Ne touche à aucun autre contenu, sauf la liste
# « L'Info des Bordeaux <année> » (les lettres manquantes y sont ajoutées en tête) et triaina.config.yml (champs en plus).
# Médias : téléchargés dans production/medias.nosync et ajoutés à production/medias.tsv (à déposer sur le volume).
# À lancer AVANT la bascule DNS : ensuite, l'ancien WordPress ne répond plus à ces adresses.
import concurrent.futures as cf, datetime, html, json, os, re, subprocess, sys, tempfile, urllib.error, urllib.parse as up, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extraire as X
from compilateur import fusionne
from bs4 import BeautifulSoup
import yaml

PROJ, SITE = X.PROJ, X.SITE
SORTIE = os.path.join(SITE, 'sortie.nosync')
MED = os.path.join(PROJ, 'production', 'medias.nosync')
HOTE = {'www': 'https://www.planete-bordeaux.fr', 'pro': 'https://pro.planete-bordeaux.fr'}
# pages servant d'habillage (DA 54)
MODELE = {'www': 'reunion-de-secteur-targon-2026', 'pro': 'pro/newsletter/lettre-dinformation-pro-44-2026'}
COLL = {'www': 'flashs', 'pro': 'lettres_pro'}
# en ligne sur l'ancien site mais vides (préparées, jamais envoyées)
BROUILLONS = {'/pro/newsletter/lettre-dinformation-pro-1-2027'}


def get(u, brut=False):
    r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (migration Planete Bordeaux)'}), timeout=60)
    b = r.read()
    return b if brut else b.decode('utf-8', 'replace')


def nettoyeur(site):
    """Les fonctions de extract.py (clean, internal…), sans son traitement par lot."""
    src = open(os.path.join(PROJ, 'presentation', 'outils', 'recopie', 'extract.py'), encoding='utf-8').read().split('\npages = []')[0]
    tmp = tempfile.mkdtemp(); open(os.path.join(tmp, 'index.json'), 'w').write('{}')
    os.environ['EXTRACT_SITE'] = site
    argv, sys.argv = sys.argv, ['extract.py', tmp]
    g = {'__name__': 'extract_' + site}
    try: exec(compile(src, 'extract.py', 'exec'), g)
    finally: sys.argv = argv
    return g


def chemin(url):
    p = up.urlsplit(url); c = up.unquote(p.path).rstrip('/')
    return ('/pro' if p.netloc.startswith('pro.') else '') + c


def ancienne(path):
    return HOTE['pro'] + up.quote(path[4:]) if path.startswith('/pro/') else HOTE['www'] + up.quote(path)


def sitemaps():
    out = set()
    for h in HOTE.values():
        todo, vus = [h + '/sitemap.xml'], set()
        while todo:
            u = todo.pop(); vus.add(u)
            for l in re.findall(r'<loc>\s*(?:<!\[CDATA\[)?([^<\]\s]+)', get(u)):
                l = html.unescape(l)
                if l.split('?')[0].endswith('.xml'):
                    if l not in vus: todo.append(l)
                elif not re.search(r'\.(jpe?g|png|webp|gif|pdf|svg)$', l, re.I): out.add(chemin(l) or '/')
    return out


def existe(path):
    for p in (path, up.quote(path).lower()):
        if os.path.isfile(os.path.join(SORTIE, p.strip('/'), 'index.html')): return True
    return False


def dates():
    d = {}
    for h, t in (('www', 'pages'), ('pro', 'newsletter')):
        for x in json.loads(get(HOTE[h] + '/wp-json/wp/v2/' + t + '?per_page=100&orderby=date&order=desc&_fields=date,link,title')):
            d[chemin(x['link'])] = (x['date'][:10], html.unescape(x['title']['rendered']))
    return d


def lit(rel):
    return open(os.path.join(X.SRC, rel, 'index.html'), encoding='utf-8').read()


def page(path, raw, G):
    """HTML complet de la page, comme si la DA 54 l'avait produite."""
    site = 'pro' if path.startswith('/pro/') else 'www'
    s = BeautifulSoup(raw, 'html.parser')
    titre = re.sub(r'\s+', ' ', s.title.get_text()).strip() if s.title else ''
    body = G[site]['clean'](s.body)
    for a in body.find_all('a', target='_blank'): a['rel'] = 'noopener'
    corps = str(body).replace('<body', '<div data-email-body=""', 1).rsplit('</body>', 1)[0] + '</div>'
    corps = corps.replace('{{B}}', '/da54')
    h, mod = lit(MODELE[site]), '/' + MODELE[site]
    i = h.index('<div data-email-body')
    j = h.index('</div></div>\n<div class="mb-band"', i) if site == 'www' else h.index('</div></div></section>', i)
    # adresse de la page servant d'habillage : pas de version anglaise pour ces pages, le bouton EN mène à l'accueil anglais
    av, ap = (x.replace('/da54/pro/en/' + MODELE['pro'][4:], '/da54/pro/en').replace('/da54' + mod + '"', '/da54' + path + '"') for x in (h[:i], h[j:]))
    h = av + corps + ap
    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % html.escape(titre, quote=False), h, count=1, flags=re.S)
    if site == 'pro':
        m = re.search(r'N°\s*(\d+)\s*-\s*\d{4}\s+du\s+(\d+\w*\s+\S+\s+\d{4})', body.get_text(' ', strip=True))
        t = 'n°%s - %s' % m.groups() if m else re.split(r'(?<=\d{4})\s', body.get_text(' ', strip=True).split('navigateur', 1)[1].strip())[0]
        h = re.sub(r'<p class="mail-t">.*?</p>', lambda _: '<p class="mail-t">%s</p>' % html.escape(t, quote=False), h, count=1, flags=re.S)
    return h


def reprend(path, date, titre_wp, G, schemas):
    site = 'pro' if path.startswith('/pro/') else 'www'
    raw = get(ancienne(path))
    if BeautifulSoup(raw, 'html.parser').find(id='header'): return 'page ordinaire (pas un e-mail) : à traiter à la main'
    rel = path.strip('/')
    h = X.BP.transforme(page(path, raw, G), rel + '/index.html')
    gab, val, champs = X.compile_page(rel, h)
    slug = re.sub(r'[^a-z0-9-]+', '-', rel.lower().replace('/', '--')).strip('-')[:90]
    m = re.search(r'<p class="mail-t">(.*?)</p>', h, re.S)
    titre = html.unescape(m.group(1)) if m else titre_wp or X._titre(h, rel)   # titre dans la liste du CMS
    doc = {'titre': titre, 'url': path, 'date': date}; doc.update(val)
    c = os.path.join(SITE, 'contenu', COLL[site], 'fr', slug + '.json')
    X.ecrit(c, json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
    X.ecrit(c.replace(os.sep + 'contenu' + os.sep, os.sep + 'gabarits' + os.sep).replace('.json', '.html'), gab)
    schemas[COLL[site]] = fusionne(schemas.get(COLL[site], []), champs)
    return doc


def liste_annee(annee, lettres):
    """Ajoute les lettres en tête de la grille de « L'Info des Bordeaux <année> » (un seul bloc, renuméroté)."""
    f = os.path.join(SITE, 'contenu', 'pages_recentes', 'fr', 'pro--actus--bordeaux-info--linfo-des-bordeaux-%s.json' % annee)
    if not os.path.isfile(f): print('  liste absente :', annee); return []
    doc = json.load(open(f, encoding='utf-8'))
    bloc = next(b for b in doc['lp']['corps'] if 'iss-g' in X.MODELES.get(b.get('modele'), ''))
    mod = X.MODELES[bloc['modele']]
    deb = mod.index('<div class="issue')
    items = []
    for m in re.finditer(r'<div class="issue (?:left|right) iss">(.*?)</div>', mod, re.S):
        bt = re.search(r'⟦h:(bouton(?:_\d+)?)⟧', m.group(1))
        items.append((m.group(1), bloc, bloc.get(bt.group(1) + '_adresse', '') if bt else ''))
    deja = {a for _, _, a in items}
    type_ = re.search(r'<div class="issue left iss">(.*?)</div>', mod, re.S).group(1)   # un numéro ordinaire
    champs1 = re.findall(r'⟦h:(sous_titre\w*|bouton\w*)⟧', type_)
    neuves = [(type_, {champs1[0]: t, champs1[1]: 'consultez', champs1[1] + '_adresse': a}, a) for t, a in lettres if a not in deja]
    if not neuves: return []
    items = neuves + items
    val, corps, champs = {}, [], []
    for i, (h, src, _) in enumerate(items):
        n = '' if i == 0 else '_%d' % (i + 1)
        noms = {}
        for x in dict.fromkeys(re.findall(r'⟦[pha]:(\w+)⟧', h)):
            base = re.sub(r'(_\d+)?(_adresse)?$', '', x)
            noms[x] = base + n + ('_adresse' if x.endswith('_adresse') else '')
            if x in src: val[noms[x]] = src[x]
            lab = {'sous_titre': 'Sous-titre', 'bouton': 'Bouton', 'texte': 'Texte'}.get(base, base) + n.replace('_', ' ')
            champs.append({'name': noms[x], 'label': 'Adresse du lien', 'type': 'string'} if x.endswith('_adresse') else
                          {'name': noms[x], 'label': lab, 'type': 'richtext', 'format': 'html', 'inline': True})
        h = re.sub(r'⟦([pha]):(\w+)⟧', lambda m: '⟦%s:%s⟧' % (m.group(1), noms[m.group(2)]), h)
        corps.append('<div class="issue %s iss">%s</div>' % ('right' if i % 2 else 'left', h))
    cle = 'mlettres%s' % annee
    X.MODELES[cle] = mod[:deb] + ''.join(corps) + '</div>'
    garde = {k: v for k, v in bloc.items() if k in ('decalage', 'apparence')}
    bloc.clear(); bloc.update(val); bloc.update(garde); bloc['modele'] = cle
    X.ecrit(f, json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
    print('  liste %s : %d lettres ajoutées' % (annee, len(neuves)))
    return champs


def medias():
    """Tous les médias appelés par le site construit (srcset compris) : liste complétée, fichiers manquants téléchargés."""
    vus = set()
    for d, _, fs in os.walk(SORTIE):
        for f in fs:
            if not f.endswith(('.html', '.css', '.js', '.json')): continue
            t = html.unescape(open(os.path.join(d, f), encoding='utf-8', errors='ignore').read())
            for m in re.finditer(r'(?<![\w.])(?:https://www\.planete-bordeaux\.fr)?/(pro/)?(wp-content/[^"\'\s<>)\\]+)', t):
                p = '/' + up.unquote(re.split(r'[?#]', m.group(2))[0]).rstrip('.,;&')
                if not p.endswith('/') and '..' not in p: vus.add(('pro' if m.group(1) else 'www', p))
    tsv = os.path.join(PROJ, 'production', 'medias.tsv')
    connus = set(tuple(l.split('\t')) for l in open(tsv, encoding='utf-8').read().splitlines())

    vus -= connus   # les autres ont déjà été traités

    def dl(x):
        h, p = x; d = os.path.join(MED, h, p.lstrip('/'))
        if os.path.isfile(d) and os.path.getsize(d): return x, 'déjà là'
        try: b = get(HOTE[h] + up.quote(p), True)
        except urllib.error.HTTPError as e: return x, 'absent de l’ancien site (%d)' % e.code
        os.makedirs(os.path.dirname(d), exist_ok=True); open(d, 'wb').write(b)
        return x, 'téléchargé'
    with cf.ThreadPoolExecutor(6) as ex: res = list(ex.map(dl, sorted(vus)))
    ok = {x for x, r in res if not r.startswith('absent')}
    open(tsv, 'w', encoding='utf-8').write(''.join('%s\t%s\n' % x for x in sorted(connus | ok)))
    for x, r in res:
        if r.startswith('absent'): print('  média', r, ':', *x)
    print('  médias : %d nouveaux, %d téléchargés' % (len(res), sum(r == 'téléchargé' for _, r in res)))


def config(schemas):
    cfgf = os.path.join(PROJ, 'triaina.config.yml')
    cfg = yaml.safe_load(open(cfgf, encoding='utf-8'))
    for e in cfg['content']:
        s = schemas.get(e['name'].replace('-', '_'))
        if s:
            X.limite(s, 1); X.libelles_generiques(s)
            e['fields'] = fusionne(e['fields'], s)

    class SansAlias(yaml.SafeDumper):
        def ignore_aliases(self, data): return True
    lignes = open(cfgf, encoding='utf-8').read().split('\n'); n = 0
    while lignes[n].startswith('#'): n += 1
    open(cfgf, 'w', encoding='utf-8').write('\n'.join(lignes[:n]) + '\n' + yaml.dump(cfg, Dumper=SansAlias, allow_unicode=True, sort_keys=False,
                                                                                       width=140, default_flow_style=False))
    subprocess.run([sys.executable, os.path.join(HERE, 'boites.py')], check=True)


def main():
    subprocess.run(['node', os.path.join(SITE, 'construire.mjs')], check=True)
    for k, nom in ((X.MODELES, '_modeles.json'), (X.COMMUNS, '_communs.json')):
        k.update(json.load(open(os.path.join(SITE, 'gabarits', nom), encoding='utf-8')))
    G = {s: nettoyeur(s) for s in HOTE}
    voulues = ['/' + up.unquote(a).strip('/') for a in sys.argv[1:]]
    D = dates()
    if not voulues:
        redir = json.load(open(os.path.join(SORTIE, '_redirects.json'), encoding='utf-8'))
        voulues = sorted(p for p in sitemaps() | set(D) if p != '/' and p not in BROUILLONS and p not in redir and not existe(p))
    print(len(voulues), 'adresses à examiner')
    schemas, faites, lettres = {}, [], {}
    aujourd = datetime.date.today().isoformat()

    def statut(p):
        try: get(ancienne(p)); return 200
        except urllib.error.HTTPError as e: return e.code
    with cf.ThreadPoolExecutor(10) as ex: st = dict(zip(voulues, ex.map(statut, voulues)))
    print(' ', sum(v != 200 for v in st.values()), 'déjà en erreur sur l’ancien site : ignorées')
    for p in voulues:
        if st[p] != 200: continue
        r = reprend(p, *D.get(p, (aujourd, '')), G, schemas)
        if isinstance(r, str): print('  %s : %s' % (p, r)); continue
        faites.append((p, r)); print('  repris :', p, '·', r['titre'])
        m = re.match(r'n°(\d+) - .* (\d{4})$', r['titre'])
        if m: lettres.setdefault(m.group(2), []).append((int(m.group(1)), r['titre'], p))
    for a, l in lettres.items():
        champs = liste_annee(a, [(t, p) for _, t, p in sorted(l, reverse=True)])
        if champs:
            schemas['pages_recentes'] = fusionne(schemas.get('pages_recentes', []), [
                {'name': 'lp', 'label': 'Contenu', 'type': 'object', 'fields': [
                    {'name': 'corps', 'label': 'Corps', 'type': 'list', 'item': {'type': 'object', 'fields': champs}}]}])
    if not faites: return
    X.ecrit(os.path.join(SITE, 'gabarits', '_modeles.json'), json.dumps(X.MODELES, ensure_ascii=False, indent=0) + '\n')
    X.ecrit(os.path.join(SITE, 'gabarits', '_communs.json'), json.dumps(X.COMMUNS, ensure_ascii=False, indent=0) + '\n')
    fm = os.path.join(SITE, 'donnees', 'pages-modifiables.json')
    X.ecrit(fm, json.dumps(sorted(set(json.load(open(fm, encoding='utf-8'))) | {p.strip('/') for p, _ in faites}), ensure_ascii=False, indent=0) + '\n')
    config(schemas)
    subprocess.run(['node', os.path.join(SITE, 'construire.mjs')], check=True)
    medias()


if __name__ == '__main__':
    main()
