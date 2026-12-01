# DA 54 · corrections d'Annabelle du 1er décembre 2026 (« Correction sur DA54_Au 30112026.pdf ») appliquées après la
# construction, sur les pages écrites (comme l'espace adhérent de build_da54.py) :
#  - Articles (ex-Actualités) : renommée, photo en tête, chapô, sans « Rubriques » ni « valider », et seuls les articles
#    depuis 2023 sont listés (les anciens restent en ligne à leur adresse, pour le référencement) ;
#  - Agenda : photo en tête, recherche et filtre par mois, les événements datés (tirés des articles), photos des
#    événements passés en noir et blanc, extraits limités à 150 caractères ;
#  - Contact : sans bloc en tête, texte « Planète Bordeaux » et quatre blocs horaires en direct, numéros espacés ;
#  - téléphones : un seul numéro de contact, l'accueil (05 57 97 19 20), sauf le service capsules (05 57 97 19 33) ;
#    numéros écrits avec des espaces.
import os, re, json, html, datetime
from bs4 import BeautifulSoup
import chrome_da40 as K

B = K.B
esc = lambda s: html.escape(s or '', quote=True)
IM = K.img_url
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(PROJ, 'maquettes', 'da54')
ARR = '<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg>'

def _f(path): return os.path.join(OUT, path.strip('/'), 'index.html')
def _lire(path):
    f = _f(path)
    return BeautifulSoup(open(f, encoding='utf-8').read(), 'html.parser') if os.path.exists(f) else None
def _ecrire(path, s): open(_f(path), 'w', encoding='utf-8').write(str(s))
def _frag(h): return BeautifulSoup(h, 'html.parser')
def T(en, fr, e): return e if en else fr

def _tete_photo(s, key):
    t = s.select_one('.pg-hero .pg-tile')
    if t:
        t['style'] = "--bg:url('%s')" % IM(key)
        t['class'] = t.get('class', []) + ['pg54-ph']

# ------------------------------------------------------------------ Articles
DATES = None
def _date(href):
    global DATES
    if DATES is None:
        DATES = json.load(open(os.path.join(PROJ, 'sources', 'dates_actualites.json'), encoding='utf-8'))
    p = href[len(B):] if href.startswith(B) else href
    if p.startswith('/en/'): p = p[3:]
    return DATES.get(p.split('#')[0].rstrip('/'))

def articles(path):
    en = path.startswith('/en')
    s = _lire(path)
    if not s or s.find(class_='ar54p'): return
    m = s.find('main')
    h1 = m.select_one('.pg-hero h1')
    if h1: h1.string = 'Articles'
    p = m.select_one('.pg-hero .pg-txt p')
    if p:
        p.clear()
        p.append(T(en, 'Tous les articles d’actualités des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux. Résultats de notre Sélection des Bordeaux, offres de la Cave des Bordeaux et temps forts au cœur du vignoble…',
                   'All the news articles from the Bordeaux, Bordeaux Supérieur and Crémant de Bordeaux appellations: results of our Sélection des Bordeaux, Cave des Bordeaux offers and highlights from the heart of the vineyards…'))
    _tete_photo(s, 'd_lepin_101')
    for x in m.select('.fgrp, button.fbtn'): x.decompose()
    n_av = n_ap = 0
    for it in m.select('.arch-g .item'):
        a = it.select_one('h3 a[href]')
        d = _date(a['href']) if a else None
        if d and d < '2023-01-01': it.decompose(); n_av += 1
        else: n_ap += 1
    for x in m.select('.more-w'): x.decompose()
    m['class'] = m.get('class', []) + ['ar54p']
    for c in s.select('nav.crumb span'):
        if c.get_text(strip=True) in ('Actualités', 'News'): c.string = 'Articles'
    _ecrire(path, s)
    print('da54 : %s, %d articles depuis 2023 (%d plus anciens archivés)' % (path, n_ap, n_av))

# ------------------------------------------------------------------ Agenda
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
MOIS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

def _cut(t, n=150):
    t = re.sub(r'\s+', ' ', (t or '')).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'

JOURS = {'lundi': 'Monday', 'mardi': 'Tuesday', 'mercredi': 'Wednesday', 'jeudi': 'Thursday', 'vendredi': 'Friday', 'samedi': 'Saturday', 'dimanche': 'Sunday'}
def _quand_en(t):
    for fr, en in JOURS.items(): t = re.sub(r'\b%s\b' % fr, en, t, flags=re.I)
    for i, mo in enumerate(MOIS): t = re.sub(r'\b%s\b' % mo, MOIS_EN[i], t, flags=re.I)
    return t.replace(' et ', ' and ').replace(' au ', ' to ')

def _en(t, D):
    import traduction_en as TR
    return (D or {}).get(TR.cle(TR.norm(t))) or t

def agenda(path, news, D=None):
    """news : les articles de la liste /actualites (titre, lien, image, chapô), en français."""
    en = path.startswith('/en')
    s = _lire(path)
    if not s or s.find(class_='ag54p'): return
    import fusion53_accueil as FA
    evs = []
    for n in news:
        q = FA._quand(n)
        if q and q[3]: evs.append((q[3], n, q))
    evs.sort(key=lambda x: x[0], reverse=True)
    m = s.find('main')
    _tete_photo(s, 'd_bonhoste_005')
    # colonne de gauche : la recherche, puis le filtre rapide par mois
    form = m.select_one('form#filters')
    mois = []
    for iso, _n, _q in evs:
        k = iso[:7]
        if k not in mois: mois.append(k)
    lab = lambda k: (MOIS_EN if en else MOIS)[int(k[5:7]) - 1] + ' ' + k[:4]
    if form:
        form.clear()
        form['class'] = ['ag54-f']
        form.append(_frag(('<label class="sr" for="ag54q">%s</label><input id="ag54q" class="filter-search" type="search" placeholder="%s">'
                           '<p class="ag54-ml">%s</p><div class="ag54-m" role="group" aria-label="%s"><button type="button" class="on" data-m="">%s</button>%s</div>') % (
            T(en, 'Rechercher', 'Search'), T(en, 'Rechercher', 'Search'), T(en, 'Filtrer par mois', 'Filter by month'), T(en, 'Filtrer par mois', 'Filter by month'),
            T(en, 'Tous', 'All'), ''.join('<button type="button" data-m="%s">%s</button>' % (k, esc(lab(k))) for k in mois))))
    # la liste : les événements datés, du plus récent au plus ancien
    cartes = []
    for iso, n, q in evs:
        y, mo, d = iso.split('-')
        cartes.append(('<a class="ag54-c" href="%s" data-date="%s" data-m="%s"><span class="ph">%s<span class="dd"><b>%s</b>%s</span></span>'
                       '<span class="tx"><span class="cg54 ev">%s</span><span class="mt">%s</span><h3>%s</h3><p>%s</p></span></a>') % (
            esc(n['href'] if not en else n['href'].replace(B + '/actualites', B + '/en/actualites')), iso, iso[:7],
            FA._img(n), int(d), (MOIS_EN[int(mo) - 1][:3] if en else FA.MOIS[MOIS[int(mo) - 1]]), T(en, 'Événement', 'Event'),
            esc(_quand_en(q[2]) if en else q[2]), esc(_en(n['title'], D) if en else n['title']), esc(_cut(_en(n.get('ex') or '', D) if en else n.get('ex'), 150))))
    liste = m.select_one('.l53-m') or m.select_one('.arch-in')
    if liste:
        liste.clear()
        liste.append(_frag('<div class="ag54-l">%s</div><p class="ag54-0" hidden>%s</p><p class="ag54-n">%s</p>' % (
            ''.join(cartes), T(en, 'Aucun événement ne correspond à votre recherche.', 'No event matches your search.'),
            T(en, 'Les photos des événements passés s’affichent en noir et blanc.', 'Photos of past events are shown in black and white.'))))
    m['class'] = m.get('class', []) + ['ag54p']
    _ecrire(path, s)
    print('da54 : %s, %d événements datés' % (path, len(evs)))

# ------------------------------------------------------------------ Contact
SERVICES = [  # clé du statut en direct, titre, phrases, téléphone
    ('cave', 'Horaires – La Cave des Bordeaux', 'Hours – La Cave des Bordeaux',
     'Toute l’année, du lundi au vendredi de 10 h à 12 h 30 et de 14 h à 18 h 30.', 'All year round, Monday to Friday, 10 am to 12.30 pm and 2 pm to 6.30 pm.',
     '05 57 97 38 17', 'var(--rouge)'),
    ('salles', 'Horaires – Location de salles', 'Hours – Venue hire',
     'Toute l’année, du lundi au vendredi de 9 h à 12 h 30 et de 14 h à 17 h 30.', 'All year round, Monday to Friday, 9 am to 12.30 pm and 2 pm to 5.30 pm.',
     '05 57 97 19 20', 'var(--rose)'),
    ('syndicat', 'Horaires – Le Syndicat', 'Hours – The Syndicate',
     'Toute l’année, du lundi au vendredi de 9 h à 12 h 30 et de 14 h à 17 h 30.', 'All year round, Monday to Friday, 9 am to 12.30 pm and 2 pm to 5.30 pm.',
     '05 57 97 19 20', 'var(--sup)'),
    ('capsules', 'Horaires – Service capsules', 'Hours – Capsule service',
     'Toute l’année, du lundi au jeudi de 8 h 30 à 12 h et de 14 h à 16 h 30, le vendredi de 8 h 30 à 12 h.', 'All year round, Monday to Thursday, 8.30 am to 12 pm and 2 pm to 4.30 pm; Friday, 8.30 am to 12 pm.',
     '05 57 97 19 33', 'var(--jaune)'),
]

def contact(path):
    en = path.startswith('/en')
    s = _lire(path)
    if not s or s.find(class_='cn54'): return
    m = s.find('main')
    for t in m.select('.pg-hero .pg-tile'): t.decompose()
    l = m.select_one('.ct-l')
    if l:
        blocs = ''.join(('<div class="cn54-c" style="--c:%s"><h3>%s</h3><p class="st" data-st="%s"><span class="lab">—</span><span class="txt"></span></p>'
                         '<p>%s</p><p class="cn54-t">%s <a href="tel:+33%s">%s</a></p></div>') % (
            c, T(en, tf, te), k, T(en, pf, pe), T(en, 'Tél.', 'Tel.'), tel.replace(' ', '')[1:], tel)
            for k, tf, te, pf, pe, tel, c in SERVICES)
        l.clear()
        l.append(_frag(('<div class="cn54"><h2 class="cn54-h"><span class="edo">Planète Bordeaux</span></h2><p class="lead">%s</p>'
                        '<div class="cn54-g">%s</div><p class="cn54-ad"><svg class="ico" aria-hidden="true"><use href="#i-pin"/></svg>'
                        '<span><b>RN 89, %s</b> · 1, route de Pasquina · 33750 Beychac-et-Caillau<br>%s <a href="tel:+33557971920">05 57 97 19 20</a> · '
                        '<a href="mailto:accueil@planete-bordeaux.pro">accueil@planete-bordeaux.pro</a></span></p></div>') % (
            T(en, 'À 20 minutes de Bordeaux, aux portes de l’Entre-Deux-Mers, partez à la découverte des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux.',
              '20 minutes from Bordeaux, at the gateway to the Entre-Deux-Mers, come and discover the Bordeaux, Bordeaux Supérieur and Crémant de Bordeaux appellations.'),
            blocs, T(en, 'sortie 5', 'exit 5'), T(en, 'Accueil', 'Reception'))))
    _ecrire(path, s)
    print('da54 : %s, horaires des 4 activités' % path)

# ------------------------------------------------------------------ téléphones
TEL = re.compile(r'0\s?5[ . ]?57[ . ]?97[ . ]?(\d\d)[ . ]?(\d\d)')
CAVE = ('1935', '1938')

def telephones():
    """Numéro unique : l'accueil, sauf le service capsules. Les numéros de la Cave (19 35, 19 38) deviennent celui de
    l'accueil (la page Contact garde la ligne de la Cave, 38 17) ; tous les numéros s'écrivent avec des espaces.
    Les lignes directes nominatives (personnel du Syndicat) ne changent pas : question posée à Annabelle."""
    n_f = n_r = 0
    for root, _d, files in os.walk(OUT):
        if 'index.html' not in files or '/_da' in root: continue
        f = os.path.join(root, 'index.html')
        h = open(f, encoding='utf-8').read()
        if '57' not in h: continue
        def num(mt):
            nonlocal n_r
            a, b = mt.group(1), mt.group(2)
            if a + b in CAVE: a, b = '19', '20'; n_r += 1
            return '05 57 97 %s %s' % (a, b)
        h2 = TEL.sub(num, h)
        h2 = re.sub(r'tel:\+33557971935|tel:\+33557971938', 'tel:+33557971920', h2)
        h2 = re.sub(r'tel:0557971935|tel:0557971938', 'tel:+33557971920', h2)
        if h2 != h:
            open(f, 'w', encoding='utf-8').write(h2); n_f += 1
    print('da54 : téléphones, %d pages revues, %d numéros de la Cave remplacés par l’accueil' % (n_f, n_r))

def tout(news, D=None):
    for p in ('/actualites', '/en/actualites'): articles(p)
    for p in ('/agenda', '/en/agenda'): agenda(p, news, D)
    for p in ('/contact', '/en/contact'): contact(p)
