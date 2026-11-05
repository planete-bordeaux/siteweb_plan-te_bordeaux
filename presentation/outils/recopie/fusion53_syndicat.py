# DA 53 · rubrique « Le Syndicat » (remarques d'Annabelle, 4 nov. 2026). Pages iso : mise en page seulement, aucun texte réécrit.
#  - Rôles et missions : blocs de la DA 46 (cartes à filet de couleur) ;
#  - Histoire / Historique : frise centrale alternée de la DA 40, couleurs sobres de la DA 46 (les dates « une colonne » alternent aussi) ;
#  - Chiffres-clés : disposition DA 40 avec les pictos, cartes blanches sans beige ; fiche d'identité dans un cadre blanc ;
#  - Délégués : DA 46 (titres sans puce, menu de rubrique en filets) ;
#  - Organigramme : DA 40, photos toutes en noir et blanc ;
#  - Services : cartes DA 46 sur deux colonnes, la suite des longs textes repliée (« Lire la suite »), horaires et contacts compacts ;
#  - Contact : formulaire masqué ; un petit bloc contact rapide (textes de la page Contact) sous le menu de rubrique de chaque page.
# Styles : css53/syndicat.css (tout est préfixé par la classe de page .syn53).
import re, sys, html
from bs4 import BeautifulSoup
import chrome_da40 as K

B = K.B
SUFFIXES = ('?contenu=ameliore',)

def S(h): return BeautifulSoup(h or '', 'html.parser')
def addc(t, *c):
    cl = t.get('class') or []
    t['class'] = cl + [x for x in c if x not in cl]

def cle(path):
    """Chemin français sans préfixe de langue ni suffixe : /pro/en/syndicat/x -> /pro/syndicat/x, /en/who-are-we/history -> /syndicat/histoire."""
    p = path.split('?')[0]
    for s in SUFFIXES:
        if p.endswith(s): p = p[:-len(s)]
    p = re.sub(r'^/index--.*$', '', p)
    if p.startswith('/pro/en/'): p = '/pro/' + p[len('/pro/en/'):]
    elif p == '/pro/en': p = '/pro'
    p = {'/en/who-are-we/history': '/syndicat/histoire', '/en/who-are-we/our-appellations': '/syndicat/nos-appellations',
         '/en/who-are-we/partners': '/syndicat/partenaires', '/en/contact': '/contact'}.get(p, p)
    return p

PAGES = {
    '/pro/syndicat/presentation/roles-missions': 'roles',
    '/pro/syndicat/presentation/historique': 'hist',
    '/syndicat/histoire': 'hist',
    '/pro/syndicat/chiffres-cles': 'chiffres',
    '/pro/syndicat/delegues-cantonaux': 'delegues',
    '/pro/syndicat/services/les-services': 'services',
    '/pro/syndicat/services/organigramme': 'orga',
    '/pro/contact': 'contact',
    '/contact': 'contact',
    '/syndicat/nos-appellations': 'autre',
    '/syndicat/partenaires': 'autre',
}

# ------------------------------------------------------------------ bloc contact rapide (textes de la page Contact)
_INFO = {}
def _pages():
    m = sys.modules.get('__main__')
    return getattr(m, 'pages', None) or []

def _rewrite(h):
    m = sys.modules.get('__main__')
    C = getattr(m, 'C', None); site = getattr(m, 'SITE', None)
    return C.rewrite(h, site) if C and site else h

def _txt(t): return t.get_text(' ', strip=True) if t is not None else ''
def _vide(p):
    """Paragraphe vide ou séparateur « ____ » du site actuel."""
    t = p.get_text(strip=True)
    return not t or bool(re.fullmatch(r'_+', t)) or 'blank' in (p.get('class') or []) or 'sep' in (p.get('class') or [])

def contact_info(pro, lang):
    """Coordonnées du Syndicat telles qu'écrites sur la page Contact du même site et de la même langue."""
    k = (pro, lang)
    if k in _INFO: return _INFO[k]
    path = ('/pro' if pro else '') + ('/en' if lang == 'en' else '') + '/contact'
    pg = next((q for q in _pages() if q.get('path') == path and q.get('status') == 200), None)
    info = None
    if pg:
        s = S(_rewrite(''.join(b.get('html', '') for b in pg.get('blocks', []))))
        ct = s.select_one('.content') or s
        info = {'href': B + path, 'org': '', 'lines': [], 'hours': []}
        # carte « SYNDICAT DES BORDEAUX » de la page (pro FR/EN, www EN)
        for p in ct.select('.contact-phone p'):
            st = p.find('strong')
            if st and 'SYNDICAT' in _txt(st).upper():
                info['org'] = _txt(st)
                rest = S(str(p)); rest.find('strong').decompose()
                for part in re.split(r'<br\s*/?>', ''.join(str(c) for c in rest.p.contents)):
                    if S(part).get_text(strip=True): info['lines'].append(part.strip())
                break
        kids = [c for c in ct.find_all(['p', 'div'], recursive=False)]
        if pro:
            # premier horaire de la page (accueil et services aux professionnels) ; sur la page anglaise du grand public,
            # le seul horaire est celui des visites : il n'est pas repris sous « SYNDICAT DES BORDEAUX (reception) »
            for i, p in enumerate(kids):
                st = p.find('strong')
                if p.name == 'p' and st and _txt(st) == _txt(p) and re.search(r'horaire|hours', _txt(st), re.I):
                    info['hours_t'] = _txt(st)
                    j = i + 1
                    while j < len(kids) and kids[j].name == 'p' and not _vide(kids[j]) and not kids[j].find('strong'):
                        info['hours'].append(''.join(str(c) for c in kids[j].contents).strip()); j += 1
                    break
        elif lang != 'en':
            # www FR : horaires des bureaux administratifs du Syndicat des Bordeaux, puis fermeture et téléphone
            for i, p in enumerate(kids):
                st = p.find('strong')
                if p.name == 'p' and st and 'Syndicat des Bordeaux' in _txt(st):
                    info['hours_t'] = _txt(st)
                    rest = S(str(p)); rest.find('strong').decompose()
                    h = ''.join(str(c) for c in rest.p.contents).strip()
                    h = re.sub(r'^(<br\s*/?>\s*)+', '', h)
                    if S(h).get_text(strip=True): info['hours'].append(h)
                    j = i + 1
                    while j < len(kids) and kids[j].name == 'p' and not _vide(kids[j]):
                        t = _txt(kids[j])
                        if re.match(r'T[ée]l', t): info['lines'].append(''.join(str(c) for c in kids[j].contents).strip())
                        else: info['hours'].append(''.join(str(c) for c in kids[j].contents).strip())
                        j += 1
                    break
        if not info['lines'] and not info['hours']: info = None
    _INFO[k] = info
    return info

def _tel(line):
    """Le numéro devient un lien d'appel (le texte ne change pas)."""
    m = re.search(r'(0\d(?:[ .]?\d\d){4})', line)
    if not m or '<a' in line: return line
    num = '+33' + re.sub(r'\D', '', m.group(1))[1:]
    return line.replace(m.group(1), '<a href="tel:%s">%s</a>' % (num, m.group(1)), 1)

def quick_contact(pro, lang):
    info = contact_info(pro, lang)
    if not info: return ''
    T = lambda fr, en: en if lang == 'en' else fr
    li = []
    for l in info['lines']:
        ico = 'i-mail' if '@' in l else 'i-phone'
        li.append('<li><svg class="ico" aria-hidden="true"><use href="#%s"/></svg><span>%s</span></li>' % (ico, _tel(l)))
    if info['hours']:
        li.append('<li><svg class="ico" aria-hidden="true"><use href="#i-clock"/></svg><span>%s</span></li>' % '<br>'.join(info['hours']))
    org = '<p class="qc53-o">%s</p>' % html.escape(info['org']) if info['org'] else ''
    ht = '<p class="qc53-h">%s</p>' % html.escape(info['hours_t'].rstrip(' :')) if info.get('hours_t') and not info['org'] else ''
    lk = T('Contacts', 'Contacts') if pro else T('Contact', 'Contact')
    return ('<div class="qc53" role="group" aria-labelledby="qc53-t"><p class="qc53-t" id="qc53-t">%s</p>%s%s<ul>%s</ul>'
            '<a class="qc53-a" href="%s">%s<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a></div>') % (
        T('Nous contacter', 'Contact us'), org, ht, ''.join(li), html.escape(info['href']), lk)

def with_quick(s, pro, lang):
    """Bloc contact rapide placé sous le menu de rubrique (dans la colonne de gauche)."""
    ln = s.select_one('aside.lnav')
    if ln is None: return
    q = quick_contact(pro, lang)
    if q: ln.append(S(q))

# ------------------------------------------------------------------ retouches par page
def roles(s):
    for k, b in enumerate(s.select('.pp-prose .block.task')):
        addc(b, 'rm53', 'c%d' % (k % 3))

def frise(s):
    """Les dates « une colonne » (sans photo à côté) prennent le côté opposé à la date précédente : la frise alterne jusqu'au bout."""
    prev = 'right'
    for w in s.select('.tl'):
        ds = w.find_all('div', class_='timeline-date', recursive=False)
        side = None
        for d in ds:
            if d.find('h2') is not None:
                cl = d.get('class') or []
                side = 'left' if 'left' in cl else 'right' if 'right' in cl else None
        if len(ds) == 1 and 'column-1' in (ds[0].get('class') or []):
            side = 'left' if prev == 'right' else 'right'
            addc(ds[0], side); addc(w, 'tl1')
            # images de remplissage blanches du site actuel (« temp-…-histoire ») : masquées
            for im in ds[0].find_all('img'):
                if re.search(r'/temp-[^/]*histoire', im.get('src', '')):
                    th = im.find_parent(class_='thumb') or im
                    addc(th, 'tl53-vide')
        if side: prev = side

def chiffres(s):
    d = s.select_one('.pp-prose .diagram')
    if d is not None: addc(d, 'fid53')

def services(s, lang):
    more = 'Read more' if lang == 'en' else 'Lire la suite'
    for d in s.select('.pp-prose .dept'):
        addc(d, 'sv53')
        ct = d.find('div', class_='content', recursive=False)
        if ct is None: continue
        ps = [p for p in ct.find_all('p', recursive=False) if p.get_text(strip=True)]
        if len(ps) > 1:
            det = s.new_tag('details'); det['class'] = ['sv53-more']
            # libellé d'interface hors texte de la page (contrôle iso) : affiché par la feuille de style
            sm = s.new_tag('summary'); sm['data-l'] = more; sm['aria-label'] = more; det.append(sm)
            ps[1].insert_before(det)
            for p in ps[1:]: det.append(p.extract())
        ms = d.find_all('div', class_='metas', recursive=False)
        if ms:
            w = s.new_tag('div'); w['class'] = ['sv53-m']
            ms[0].insert_before(w)
            for m in ms: w.append(m.extract())
    g = s.select('.pp-prose .sv53')
    if g:
        w = s.new_tag('div'); w['class'] = ['sv53-g']
        g[0].insert_before(w)
        for d in g: w.append(d.extract())

def contact(s):
    """Page Contact : formulaire masqué (CSS) ; les horaires et coordonnées passent en petites cartes."""
    ct = s.select_one('.ct-l .content')
    if ct is None: return
    groups, cur = [], []
    def flush():
        if cur: groups.append(list(cur)); cur.clear()
    for c in list(ct.children):
        if not getattr(c, 'name', None):
            if str(c).strip(): cur.append(c)
            continue
        cl = c.get('class') or []
        if c.name == 'p' and ({'blank', 'sep'} & set(cl)):
            flush(); continue
        if c.name == 'div' and ({'contact-phone', 'contact-address'} & set(cl)):
            flush(); groups.append([c]); continue
        cur.append(c)
    flush()
    intro, hours, cards, trash = [], [], [], []
    for g in groups:
        els = [x for x in g if getattr(x, 'name', None)]
        if not els: continue
        if any(x.name in ('h2', 'ul') for x in els):
            intro.append(g); continue
        if len(els) == 1 and 'contact-phone' in (els[0].get('class') or []):
            for p in els[0].find_all('p', recursive=False):
                if p.get_text(strip=True): cards.append(('ph', [p]))
            trash.append(els[0]); continue
        if len(els) == 1 and 'contact-address' in (els[0].get('class') or []):
            cards.append(('ad', [els[0]])); continue
        if not any(x.find('strong') for x in els) and hours:
            hours[-1].extend(g); continue   # mention seule (fermeture…) : avec l'horaire qui précède
        hours.append(list(g))
    for g in intro + hours + [c[1] for c in cards]:
        for x in g: x.extract()
    for t in trash: t.decompose()
    for c in list(ct.children):
        if getattr(c, 'name', None) is None: c.extract()
        elif c.name == 'p' and ({'blank', 'sep'} & set(c.get('class') or [])): addc(c, 'sep53-h')   # séparateurs « ____ » masqués, gardés dans la page
    if intro:
        wi = s.new_tag('div'); wi['class'] = ['ct53-i']
        for g in intro:
            for x in g: wi.append(x)
        ct.append(wi)
    def card(kind, els):
        d = s.new_tag('div'); d['class'] = ['ct53-c', kind]
        for x in els:
            if getattr(x, 'name', None) == 'div' and 'contact-address' in (x.get('class') or []):
                addc(x, 'ct53-ad')
            d.append(x)
        return d
    side = s.new_tag('div'); side['class'] = ['ct53-s']
    wq = None
    if cards:
        wq = s.new_tag('div'); wq['class'] = ['ct53-q']
        for k, els in cards: wq.append(card(k, els))
    wh = None
    if hours:
        wh = s.new_tag('div'); wh['class'] = ['ct53-hg']
        for g in hours: wh.append(card('hr', g))
    # les coordonnées (téléphone, e-mail) d'abord ; l'adresse seule passe après les horaires
    order = [wq, wh] if any(k == 'ph' for k, _ in cards) else [wh, wq]
    for w in order:
        if w is not None: side.append(w)
    ct.append(side)
    if intro: addc(ct, 'ct53-2')

# ------------------------------------------------------------------ branchement
def apres_page(p, cls, main, lang='fr'):
    k = cle(p.get('path') or '')
    kind = PAGES.get(k)
    if not kind: return cls, main
    pro = k.startswith('/pro/')
    s = S(main)
    if kind == 'roles': roles(s)
    elif kind == 'hist': frise(s)
    elif kind == 'chiffres': chiffres(s)
    elif kind == 'services': services(s, lang)
    elif kind == 'contact': contact(s)
    if kind != 'contact': with_quick(s, pro, lang)
    return cls + ' syn53 syn53-' + kind, str(s)
