# Recopie iso du site actuel dans la DA 46 « Le Journal, en plus léger ».
#   python3 presentation/outils/recopie/build_da46.py        -> régénère tout maquettes/da46/ (≈ 1 min)
#   python3 presentation/outils/recopie/build_da46.py /contact /millesimes   -> ne réécrit que ces pages (pour itérer)
# Le <head> SEO, les adresses et les redirections viennent de iso_core.py ; ce script ne fait que la mise en page.
# Règle d'or : le contenu des blocs du site actuel est DÉPLACÉ, jamais réécrit. Chaque région de contenu porte data-iso ;
# les libellés propres à la DA (boutons de carrousel, « Dans cette rubrique »…) sont hors data-iso ou en data-iso-skip.
import os, sys, re, json, html, shutil, time, hashlib
from bs4 import BeautifulSoup, NavigableString, Tag, Comment

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import iso_core as C

SITE = 'da46'
B = C.base(SITE)                       # /da46
ASSETS = os.path.join(HERE, 'assets_da46')
OUT = C.site_dir(SITE)
LIVE = C.LIVE

# ------------------------------------------------------------------ libellés d'interface (hors contenu)
UI = {
    'fr': dict(skip='Aller au contenu', menu_open='Ouvrir le menu', menu_close='Fermer le menu', search='Rechercher',
               search_ph='Recherche', search_lbl='Rechercher sur le site', pro='Visiter le site pro', home='Planète Bordeaux, accueil',
               nav='Navigation principale', sub='Ouvrir le sous-menu', rubrique='Dans cette rubrique', prev='Précédent', next='Suivant',
               lang='Langue', crumb='Fil d’Ariane', maquette='Maquette : ce formulaire n’envoie rien.',
               filt_nok='Maquette : cette combinaison de filtres n’est pas disponible hors ligne. Les filtres déjà visités du site sont repris.',
               nores='Aucun résultat dans cette page.', count='{n} sur {t}',
               g_q='Avez-vous l’âge légal pour consommer de l’alcool ?', g_p='Ce site présente des vins d’appellation. Son accès est réservé aux personnes majeures.',
               g_yes='Oui, j’ai 18 ans ou plus', g_no='Non', g_bye='À bientôt, alors.', g_bye_p='Ce site n’est pas accessible aux mineurs. Les vignes, elles, seront toujours là : revenez nous voir à vos 18 ans.',
               g_back='Je me suis trompé·e', g_san='L’abus d’alcool est dangereux pour la santé, à consommer avec modération.',
               photos='Photos', of='sur'),
    'en': dict(skip='Skip to content', menu_open='Open the menu', menu_close='Close the menu', search='Search',
               search_ph='Search', search_lbl='Search the site', pro='Visit the pro website', home='Planète Bordeaux, home',
               nav='Main navigation', sub='Open the submenu', rubrique='In this section', prev='Previous', next='Next',
               lang='Language', crumb='Breadcrumb', maquette='Mock-up: this form sends nothing.',
               filt_nok='Mock-up: this filter combination is not available offline. Filters already visited on the site are kept.',
               nores='No result on this page.', count='{n} of {t}',
               g_q='Are you of legal drinking age?', g_p='This site presents appellation wines. Access is restricted to adults.',
               g_yes='Yes, I am 18 or older', g_no='No', g_bye='See you soon, then.', g_bye_p='This site is not available to minors. The vines will still be there: come back when you turn 18.',
               g_back='I made a mistake', g_san='L’abus d’alcool est dangereux pour la santé, à consommer avec modération.',
               photos='Photos', of='of'),
}

# couleurs des rubriques du menu (pastilles de la DA)
MENU_SQ = ['var(--creme)', 'var(--rouge)', 'var(--jaune)', 'var(--rose)']

# ------------------------------------------------------------------ outils HTML
def soup(s):
    return BeautifulSoup(s or '', 'html.parser')

def esc(s):
    return html.escape(s or '', quote=True)

def live_to_path(u):
    """https://www.planete-bordeaux.fr/x -> /da46/x ; https://pro.planete-bordeaux.fr/x -> /da46/pro/x"""
    if not u: return u
    v = C.abs_live_to_site(u, SITE)
    if v.startswith('__ORIGIN__'): return v[len('__ORIGIN__'):]
    for pre in (LIVE, LIVE.replace('https://', 'http://'), 'http://planete-bordeaux.fr', 'https://planete-bordeaux.fr'):
        if u.startswith(pre):
            rest = u[len(pre):] or '/'
            return B + rest
    return u

BS_RX = re.compile(r'^(col-.*|row|container|large|hidden|hidden-.*|visible-.*|text-(left|right|center|uppercase|underline|lowercase)|padding-0|'
                   r'img-responsive|list-unstyled|list-inline|clearfix|flex|relative|pull-(left|right)|center-block|flex-order-.*|col|'
                   r'font-portrait-bold|font-raleway-heavy|bottom20|image100|tw-data-text|tw-ta|tw-text-small|round)$')
BG_RX = re.compile(r"background-image:\s*url\(\s*['\"]?([^'\")]+)['\"]?\s*\)")

def is_blank(t):
    """Paragraphe vide (espaces insécables) : masqué en CSS, jamais supprimé."""
    if t.find(['img', 'iframe', 'a', 'input', 'select', 'textarea', 'button', 'video', 'svg', 'table']): return False
    return not t.get_text().replace('\xa0', ' ').replace('​', '').strip()

def clean(root, lazy_after=1):
    """Enlève l'habillage Bootstrap, garde le contenu. Ajoute loading=lazy, rend les fonds data-bg visibles."""
    n_img = 0
    for c in root.find_all(string=lambda s: isinstance(s, Comment)): c.extract()
    for t in list(root.find_all(True)):
        if t.decomposed or t.attrs is None: continue
        cl = t.get('class')
        if cl:
            k = [c for c in cl if not BS_RX.match(c)]
            if k: t['class'] = k
            else: del t['class']
        st = t.get('style')
        if st is not None:
            m = BG_RX.search(st)
            if m: t['style'] = "background-image:url('%s')" % live_to_path(m.group(1))
            else: del t['style']
        if t.has_attr('data-bg'):
            t['style'] = "background-image:url('%s')" % t['data-bg']
            t['class'] = (t.get('class') or []) + ['has-bg']
        for a in ('align', 'valign', 'bgcolor', 'border', 'cellpadding', 'cellspacing', 'data-canvas-width', 'data-placeholder', 'dir', 'data-mce-fragment', 'frameborder', 'autofocus'):
            if t.has_attr(a) and t.name not in ('table', 'td', 'tr', 'th'): del t[a]
        if t.name == 'img':
            n_img += 1
            if t.has_attr('loading'): del t['loading']   # pas de chargement paresseux : rien ne doit rester blanc
            if t.has_attr('decoding'): del t['decoding']
            if '/wp-content/themes/' in (t.get('src') or ''): t['class'] = (t.get('class') or []) + ['theme-ico']
        elif t.name == 'iframe':
            t['loading'] = 'lazy'
            if not (t.parent and 'vid' in (t.parent.get('class') or [])):
                w = root.new_tag('div', attrs={'class': 'vid'}); t.wrap(w)
        elif t.name in ('p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'address', 'pre', 'blockquote') and is_blank(t) and not t.find('img'):
            t['class'] = (t.get('class') or []) + ['sp']
        elif t.name == 'div' and not t.attrs and not t.find(True) and not t.get_text(strip=True):
            # div vide sans attribut (clearfix nettoyé) : sans texte ni image, on peut l'ôter
            t.decompose()
    mark_figures(root)
    return root

# ---- images du contenu : jamais agrandies, jamais recadrées (contrôle visuel du 2 novembre)
DIM_RX = re.compile(r'-(\d{2,4})x(\d{2,4})(?:-[\w]+)?\.(?:jpe?g|png|gif|webp)', re.I)
def img_dims(i):
    w, h = i.get('width'), i.get('height')
    if w and h and str(w).isdigit() and str(h).isdigit() and int(w) > 1 and int(h) > 1: return int(w), int(h)
    m = DIM_RX.search(i.get('src') or '')
    return (int(m.group(1)), int(m.group(2))) if m else None

CARDCTX = {'thumb', 'ph', 'item', 'default-item', 'service', 'member', 'issue', 'grid-item', 'timeline-date', 'partner', 'g-it', 'hs-it',
           'carousel-inner', 'figure', 'kfig', 'pu-ph', 'vg-names', 'contact-address', 'asterisk', 'header-2017-07'}
def mark_figures(root):
    """Un paragraphe sans texte qui ne contient que des images devient une figure de la DA (seule : posée à côté du texte
    si elle est petite ; plusieurs : planche). Structure et classes seulement."""
    for t in root.find_all(['p', 'div', 'figure', 'center', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
        if t.decomposed or t.attrs is None: continue
        if t.get_text(strip=True) or not t.find('img'): continue
        if t.find(['iframe', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'table', 'form', 'input', 'video', 'p']): continue
        cl = set(t.get('class') or [])
        if cl & CARDCTX or t.get('id') in ('item-slider', 'left-nav'): continue
        if any((set(a.get('class') or []) & CARDCTX) or a.get('id') in ('item-slider', 'left-nav', 'front-slider', 'push-event') for a in t.parents if a.name): continue
        if t.find_parent(class_='figp'): continue
        imgs = [i for i in t.find_all('img') if 'theme-ico' not in (i.get('class') or [])]
        if not imgs: continue
        addc(t, 'figp', 'one' if len(imgs) == 1 else 'many')
        for i in imgs:
            d = img_dims(i)
            if d: i['data-nw'] = str(d[0]); i['data-nh'] = str(d[1])
    # les autres images du texte (à côté d'un titre ou d'une phrase) reçoivent le même cadre clair, flottant selon leur alignement
    for i in root.find_all('img'):
        cl = set(i.get('class') or [])
        if 'theme-ico' in cl or i.find_parent(class_='figp') or i.find_parent(class_='figf'): continue
        if any((set(a.get('class') or []) & CARDCTX) or a.get('id') in ('item-slider', 'left-nav', 'front-slider', 'push-event') for a in i.parents if a.name): continue
        d = img_dims(i)
        if d and d[0] < 64: continue                     # petite icône dans la ligne : on n'y touche pas
        side = 'r' if 'alignright' in cl else ('l' if 'alignleft' in cl else 'c')
        w = root.new_tag('span', attrs={'class': 'figf ' + side}); i.wrap(w)

def set_frame(container, sel='img'):
    """Cadre des vignettes au format de leurs images (lu dans l'adresse du fichier), pour ne rien couper."""
    if container is None: return
    for i in container.select(sel):
        d = img_dims(i)
        if d:
            container['style'] = (container.get('style', '') + ';--ar:%d/%d' % d).strip(';'); return

def unwrap_shells(el, keep_ids=()):
    """Retire les div de structure (container/row/col) qui n'ont plus ni classe ni id, en gardant leur contenu."""
    changed = True
    while changed:
        changed = False
        for d in el.find_all('div'):
            if not d.attrs and d.parent is not None:
                d.unwrap(); changed = True
    return el

def first(root, sel):
    return root.select_one(sel)

def inner(t):
    return ''.join(str(c) for c in t.contents) if t else ''

def addc(t, *cls):
    if t is None: return t
    t['class'] = (t.get('class') or []) + [c for c in cls if c not in (t.get('class') or [])]
    return t

def mk(tag, cls=None, **attrs):
    s = soup('')
    t = s.new_tag(tag)
    if cls: t['class'] = cls.split()
    for k, v in attrs.items(): t[k.replace('_', '-')] = v
    return t

def wrap_children(parent, tag, cls):
    w = mk(tag, cls)
    for c in list(parent.contents): w.append(c.extract())
    parent.append(w)
    return w

def hl_tail(h, n=2, cls='hl'):
    """Surlignage jaune de la DA sur les derniers mots d'un titre (mots entiers, rien n'est réécrit)."""
    if h is None: return
    texts = [c for c in h.contents if isinstance(c, NavigableString) and c.strip()]
    if not texts: return
    last = texts[-1]
    s = str(last)
    m = re.match(r'^(.*?)(\s*)((?:\S+\s+){0,%d}\S+)(\s*)$' % (n - 1), s, re.S)
    if not m: return
    head, sp, tail, trail = m.groups()
    if head and not sp: return     # mot collé à autre chose : on n'y touche pas
    span = mk('span', cls); span.string = tail
    new = []
    if head or sp: new.append(NavigableString(head + sp))
    new.append(span)
    if trail: new.append(NavigableString(trail))
    for x in reversed(new): last.insert_after(x)
    last.extract()

def brush_word(h, word_rx=r'Bordeaux'):
    """Pinceau rouge de la DA derrière « Bordeaux » (premier mot entier trouvé)."""
    if h is None: return False
    for t in h.find_all(string=True):
        if not isinstance(t, NavigableString) or isinstance(t, Comment): continue
        m = re.search(r'(^|\s)(%s)(?=\s|$)' % word_rx, str(t), re.I)
        if m:
            s = str(t); a, b = m.start(2), m.end(2)
            span = mk('span', 'pz'); span.string = s[a:b]
            t.insert_after(NavigableString(s[b:])) if s[b:] else None
            t.insert_after(span)
            t.replace_with(NavigableString(s[:a])) if s[:a] else t.extract()
            return True
    return False

def title_fx(h, maxw=9):
    """Habillage typographique de la DA sur un h1 court : pinceau sur « Bordeaux » ou surlignage final."""
    if h is None: return
    words = h.get_text(' ').split()
    if not words or len(words) > maxw: return
    if not brush_word(h): hl_tail(h, 2 if len(words) > 3 else 1)

# ------------------------------------------------------------------ données
PAGES, CHROME = C.load(traduites=True)
import traduction_en as T
D_EN = T.charger()

def page_title(p):
    t = (p['head'].get('title') or '').strip()
    if t: return re.sub(r'\s+', ' ', t)
    for b in p.get('blocks') or []:
        m = re.search(r'<h1[^>]*>(.*?)</h1>', b['html'], re.S)
        if m: return re.sub(r'\s+', ' ', soup(m.group(1)).get_text(' ')).strip()
    return p['path']

# ------------------------------------------------------------------ la maquette DA 46 (source de l'habillage et de l'accueil)
# assets_da46/da46_maquette.html = maquettes/46-le-journal-plus-leger.html dont les images en data URI sont devenues des fichiers
# (assets_da46/img/). On en tire la feuille de style, les pictos, l'en-tête, le pied, la porte d'âge, l'accueil et les gabarits.
DA_SRC = open(os.path.join(ASSETS, 'da46_maquette.html'), encoding='utf-8').read().replace('{{B}}', B)
DA = BeautifulSoup(DA_SRC, 'html.parser')
DA_CSS = DA.find('style').string
IMG_EXT = {os.path.splitext(f)[0]: f for f in os.listdir(os.path.join(ASSETS, 'img'))}

def da(sel):
    """Copie fraîche d'un élément de la maquette, images remises en fichiers."""
    el = DA.select_one(sel)
    s = soup(str(el)).find(True)
    for i in s.select('img[data-img]'):
        k = i['data-img']; del i['data-img']
        i['src'] = '%s/_da/img/%s' % (B, IMG_EXT.get(k, k + '.webp'))
    return s

# adresses réelles des ancres de la maquette
def U(path):
    return B + path

DA_LINKS = {
    '#accueil': '/', '#cave': '/la-cave-des-bordeaux', '#cave-pro': '/la-cave-des-bordeaux#cave-pro', '#couleurs': '/la-cave-des-bordeaux#couleurs',
    '#salles': '/location-de-salles', '#devis': '/location-de-salles#devis', '#espaces': '/location-de-salles#espaces',
    '#syndicat': '/pro/syndicat/presentation', '#adherents': '/pro/syndicat/delegues-cantonaux', '#capsules': '/pro/services/service-capsules', '#vous-etes': '/vous-etes',
    '#article': '/actualites', '#agenda': '/actualites', '#actus': '/actualites', '#producteurs': '/vies-vignerons',
    '#trouver': '/#trouver', '#lettres': '/#lettres', '#pied': '#pied', '#materiel': '/location-de-salles#materiel',
}

def relink(el, keep=(), extra=None):
    """Remplace les #ancres de gabarit de la maquette par de vraies pages. keep : ancres présentes sur la page même."""
    for a in el.find_all('a', href=True):
        h = a['href']
        if not h.startswith('#'): continue
        if h in keep: continue
        if extra and h in extra: a['href'] = U(extra[h]) if extra[h].startswith('/') else extra[h]; continue
        t = DA_LINKS.get(h)
        if t is None: continue
        a['href'] = t if t.startswith('#') else U(t)
    return el

SVG_EXTRA = '''<symbol id="i-down" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></symbol>
<symbol id="i-cave" viewBox="0 0 24 24"><path d="M8 3h8l-.6 6.2A3.4 3.4 0 0 1 12 12.4 3.4 3.4 0 0 1 8.6 9.2z"/><path d="M12 12.4V20M8.5 20h7"/></symbol>
<symbol id="i-play" viewBox="0 0 24 24"><path d="M8 5.5v13l10.5-6.5z"/></symbol>
<symbol id="i-list" viewBox="0 0 24 24"><path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/></symbol>'''
SVG = str(DA.select_one('body > svg')).replace('</svg>', SVG_EXTRA + '</svg>')

def ico(name, cls='ico'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, name)

def lang_links(p):
    alts = {a['hreflang']: live_to_path(a['href']) for a in (p.get('head') or {}).get('alternates', [])}
    fr = alts.get('fr') or B + '/'
    en = alts.get('en') or (B + p['en_path'] if p.get('en_path') else B + '/en')
    return fr, en

# ---- menu de la DA, relié aux pages réelles (FR / EN). Chaque entrée : (libellé, adresse, couleur, sous-menu)
NAV = {
 'fr': [
  ('Le Syndicat', '/pro/syndicat/presentation', 'var(--syn)', [('Espace adhérent', '/pro'), ('Présentation', '/pro/syndicat/presentation'), ('Services', '/pro/syndicat/services'), ('Délégués de secteur', '/pro/syndicat/delegues-cantonaux'), ('Chiffres-clés', '/pro/syndicat/chiffres-cles'), ('L’Info des Bordeaux', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026'), ('Histoire', '/syndicat/histoire'), ('Nos appellations', '/syndicat/nos-appellations'), ('Nos partenaires', '/syndicat/partenaires'), ('Tout le Syndicat', '/le-syndicat')]),
  ('La Cave', '/la-cave-des-bordeaux', 'var(--cave)', [('La Cave des Bordeaux', '/la-cave-des-bordeaux'), ('Les couleurs et les AOP', '/la-cave-des-bordeaux#couleurs'), ('Mettre son vin à la Cave', '/la-cave-des-bordeaux#cave-pro'), ('Cave des 1001 Châteaux', '/boutique')]),
  ('Les salles', '/location-de-salles', 'var(--sal)', [('Location de salles', '/location-de-salles'), ('Le détail des espaces', '/location-de-salles#espaces'), ('Le matériel', '/location-de-salles#materiel'), ('Demander un devis', '/location-de-salles#devis')]),
  ('Capsules', '/pro/services/service-capsules', 'var(--cap)', [('Service capsules', '/pro/services/service-capsules'), ('Actualités', '/pro/services/service-capsules/actualite'), ('Magasin', '/pro/services/service-capsules/horaires'), ('Catalogue', '/pro/services/service-capsules/gammes-tarifs')]),
  ('Nos Bordeaux', '/cepages', '', [('Cépages', '/cepages'), ('Millésimes', '/millesimes'), ('Accords Mets et Vins', '/accords-mets-vins'), ('Nos vies de vignerons', '/vies-vignerons'), ('Les mots du vin', '/lexique-mots-vin'), ('DECOUVERTES', '/actualites?ft=98&fs=')]),
  ('Agenda & actus', '/actualites', '', [('Actualités', '/actualites'), ('Agenda', '/agenda'), ('Contact', '/contact')]),
 ],
 'en': [
  ('The Syndicate', '/pro/syndicat/presentation', 'var(--syn)', [('Members’ area', '/pro'), ('Présentation', '/pro/syndicat/presentation'), ('Services', '/pro/syndicat/services'), ('History', '/en/who-are-we/history'), ('Partners', '/en/who-are-we/partners'), ('Our appellations', '/en/who-are-we/our-appellations'), ('Contact', '/en/contact')]),
  ('La Cave', '/la-cave-des-bordeaux', 'var(--cave)', [('La Cave des Bordeaux', '/la-cave-des-bordeaux'), ('Colours and appellations', '/la-cave-des-bordeaux#couleurs'), ('Cave des 1001 Châteaux', '/boutique')]),
  ('Venues', '/location-de-salles', 'var(--sal)', [('Room hire', '/location-de-salles'), ('Our spaces', '/location-de-salles#espaces'), ('Ask for a quote', '/location-de-salles#devis')]),
  ('Capsules', '/pro/en/services/service-capsules', 'var(--cap)', [('Service capsules', '/pro/en/services/service-capsules'), ('Catalogue', '/pro/en/services/service-capsules/gammes-tarifs')]),
  ('Our Bordeaux', '/en/cepages', '', [('Grape varieties', '/en/cepages'), ('Vintages', '/en/millesimes'), ('Food and wine pairing', '/en/accords-mets-vins'), ('Winegrowers', '/en/vies-vignerons'), ('Wine glossary', '/lexique-mots-vin')]),
  ('News', '/en/actualites', '', [('News', '/en/actualites'), ('Agenda', '/en/agenda'), ('Contact', '/en/contact')]),
 ]}
VOUS = {'fr': 'Vous êtes… ?', 'en': 'Who are you?'}

def header(p, lang):
    ui = UI[lang]
    cur = p.get('path', '/').split('?')[0]
    home = B + ('/en' if lang == 'en' else '/')
    def on(href):
        h = href.split('#')[0].split('?')[0]
        return h != '/' and (cur == h or cur.startswith(h.rstrip('/') + '/'))
    nav, mnav = [], []
    for lab, href, col, kids in NAV[lang]:
        sq = '<i class="sq" style="--c:%s"></i>' % col if col else ''
        cu = ' aria-current="page"' if (on(href) or any(on(k[1]) for k in kids if '?' not in k[1] and '#' not in k[1])) else ''
        if kids:
            sub = ''.join('<li><a href="%s">%s</a></li>' % (esc(U(h)), esc(l)) for l, h in kids)
            nav.append('<div class="nv has-sub"><a class="nv-a" href="%s"%s>%s%s</a><button class="dd" type="button" aria-expanded="false" aria-label="%s : %s">%s</button><ul class="sub">%s</ul></div>'
                       % (esc(U(href)), cu, sq, esc(lab), ui['sub'], esc(lab), ico('down'), sub))
            mnav.append('<div class="m-it"><a class="m-a" href="%s">%s%s</a><ul class="m-sub">%s</ul></div>' % (esc(U(href)), sq, esc(lab), sub))
        else:
            nav.append('<div class="nv"><a class="nv-a" href="%s"%s>%s%s</a></div>' % (esc(U(href)), cu, sq, esc(lab)))
            mnav.append('<div class="m-it"><a class="m-a" href="%s">%s%s</a></div>' % (esc(U(href)), sq, esc(lab)))
    fr, en = lang_links(p)
    lng = '<span class="lng" role="group" aria-label="%s"><a href="%s" hreflang="fr" lang="fr"%s>FR</a><a href="%s" hreflang="en" lang="en"%s>EN</a></span>' % (
        ui['lang'], esc(fr), ' aria-current="true"' if lang == 'fr' else '', esc(en), ' aria-current="true"' if lang == 'en' else '')
    vous = U('/vous-etes')
    sub_nm = 'Beychac-et-Caillau'
    hours = hours_band(lang)
    probar = pro_bar(p) if is_pro(p) else ''
    pro_mnav = pro_mnav_html(p) if is_pro(p) else ''
    contact = U('/en/contact' if lang == 'en' else '/contact')
    return f'''<a class="sr skip" href="#contenu">{ui['skip']}</a>
<header class="hdr" id="hdr">
 <div class="wrap">
  <a class="brand" href="{home}" aria-label="{ui['home']}"><img class="lg-bbs" src="{B}/_da/img/{IMG_EXT['c_logo_bbs']}" alt="" width="1400" height="672"><span class="nm"><b>Planète Bordeaux</b><small>{sub_nm}</small></span></a>
  <nav class="nav" aria-label="{ui['nav']}">{''.join(nav)}</nav>
  <div class="tools">
   {lng}
   <button class="ib" id="srchBtn" type="button" aria-label="{ui['search']}" aria-expanded="false" aria-controls="srch">{ico('search')}</button>
   <a class="btn red sm vbtn" href="{vous}">{VOUS[lang]}</a>
   <button class="ib burger" id="burger" type="button" aria-label="{ui['menu_open']}" data-open="{ui['menu_open']}" data-close="{ui['menu_close']}" aria-expanded="false" aria-controls="mnav">{ico('menu')}</button>
  </div>
 </div>
</header>
<div class="srch" id="srch" role="search">
 <div class="wrap">
  <form action="{home}" method="get" data-search="{lang}"><label>{ico('search')}<span class="sr">{ui['search_lbl']}</span><input type="search" name="s" id="q" placeholder="{ui['search_ph']}" title="{ui['search_ph']}" autocomplete="off"></label></form>
  <div class="res" id="res" aria-live="polite"></div>
 </div>
</div>
<nav class="mnav" id="mnav" aria-label="{ui['nav']}">
 {pro_mnav}{''.join(mnav)}
 <a class="btn red" href="{vous}">{VOUS[lang]} {ico('arrow')}</a>
 <button class="btn line" type="button" id="mSearch" style="margin-top:10px">{ico('search')}{ui['search']}</button>
 <div class="m-tools">{lng}<a class="small" href="{contact}">{'Contact' if lang == 'fr' else 'Contact'}</a><a class="small" href="{U('/#trouver')}">{'Nous trouver · RN 89, sortie 5' if lang == 'fr' else 'Find us · RN 89, exit 5'}</a></div>
</nav>
{hours}{probar}'''

# ---- espace adhérent (site pro) : barre secondaire avec le menu pro actuel et les outils de son en-tête
def is_pro(p):
    return p.get('site') == 'pro' or (p.get('path') or '').startswith('/pro/') or p.get('path') == '/pro'

def pro_bar(p):
    ch = CHROME['pro']
    cur = p.get('path', '').split('?')[0]
    items = []
    for it in ch['menu']:
        href = esc(C.rewrite(it['href'], SITE)); lab = esc(it['label'])
        kids = it.get('children') or []
        on = any(cur.startswith(C.rewrite(x['href'], SITE)[len(B):].rstrip('/')) for x in [it] + kids if C.rewrite(x['href'], SITE)[len(B):] not in ('/pro', ''))
        cu = ' aria-current="page"' if on else ''
        if kids:
            sub = ''.join('<li><a href="%s">%s</a></li>' % (esc(C.rewrite(k['href'], SITE)), esc(k['label'])) for k in kids)
            items.append('<div class="nv has-sub"><a class="nv-a" href="%s"%s>%s</a><button class="dd" type="button" aria-expanded="false" aria-label="Sous-menu : %s">%s</button><ul class="sub">%s</ul></div>' % (href, cu, lab, lab, ico('down'), sub))
        else:
            items.append('<div class="nv"><a class="nv-a" href="%s"%s>%s</a></div>' % (href, cu, lab))
    hs = soup(C.rewrite(ch['header_html'], SITE))
    sites = ''.join('<li><a href="%s"%s>%s %s</a></li>' % (esc(a['href']), ' target="_blank" rel="noopener"' if a.get('target') else '', esc(a.get_text(' ', strip=True)), ico('ext'))
                    for a in hs.select('#menu-nos-sites a'))
    lab_sites = (hs.select_one('#btn-websites img') or {}).get('alt', 'Nos sites') if hs.select_one('#btn-websites img') else 'Nos sites'
    tools = '<div class="nv has-sub pb-sites"><button class="nv-a dd2" type="button" aria-expanded="false">%s %s</button><button class="dd" type="button" aria-expanded="false" aria-label="%s">%s</button><ul class="sub">%s</ul></div>' % (esc(lab_sites), '', esc(lab_sites), ico('down'), sites)
    gp = hs.select_one('#push-gp a')
    gp_html = '<a class="pb-gp" href="%s">%s %s</a>' % (esc(gp['href']), esc(gp.get_text(' ', strip=True)), ico('arrow')) if gp else ''
    return f'''<nav class="probar" aria-label="Espace adhérent">
 <div class="wrap">
  <a class="pb-home" href="{U('/pro')}"><span class="pb-q" aria-hidden="true"><i></i><i></i><i></i><i></i></span><span><small>Planète Bordeaux</small><b>Espace adhérent</b></span></a>
  <div class="pb-nav">{''.join(items)}</div>
  <div class="pb-tools">{tools}{gp_html}</div>
 </div>
</nav>'''

def pro_mnav_html(p):
    ch = CHROME['pro']
    lis = ''.join('<li><a href="%s">%s</a></li>' % (esc(C.rewrite(it['href'], SITE)), esc(it['label'])) for it in ch['menu'])
    return '<div class="m-it m-pro"><a class="m-a" href="%s"><i class="sq" style="--c:var(--ink)"></i>Espace adhérent</a><ul class="m-sub">%s</ul></div>' % (U('/pro'), lis)

def hours_band(lang):
    h = da('section.hours')
    for a in h.find_all('a', href=True):
        a['href'] = U({'#syndicat': '/pro/syndicat/presentation', '#capsules': '/pro/services/service-capsules'}.get(a['href']) or DA_LINKS.get(a['href'], '/'))
    w = h.select_one('.wrap')
    w.append(soup('<a class="hb-pro" href="%s">%s<span>%s</span></a>' % (U('/pro'), ico('user'), 'Espace adhérent' if lang == 'fr' else 'Members’ area')).find(True))
    if lang == 'en':
        lo = h.select_one('.day .lo')
        if lo: lo.string = 'Today · '
        for b, t in zip(h.select('.hc b.f'), ['La Cave', 'Venues', 'The Syndicate', 'Capsules']): b.string = t
        h['aria-label'] = 'Open today, live'
    return str(h)

FOOT = {
 'fr': dict(cave=[('La Cave des Bordeaux', '/la-cave-des-bordeaux'), ('Les couleurs et les AOP', '/la-cave-des-bordeaux#couleurs'), ('Mettre son vin à la Cave', '/la-cave-des-bordeaux#cave-pro'), ('Cave des 1001 Châteaux', '/boutique')],
   cols=[('Le lieu', [('Location de salles', '/location-de-salles'), ('Demande de devis', '/location-de-salles#devis'), ('Agenda et actualités', '/actualites'), ('Nous trouver', '/#trouver'), ('Contact', '/contact'), ('Vous êtes… ?', '/vous-etes')]),
         ('Nos Bordeaux', [('Cépages', '/cepages'), ('Millésimes', '/millesimes'), ('Accords Mets et Vins', '/accords-mets-vins'), ('Nos vies de vignerons', '/vies-vignerons'), ('Les mots du vin', '/lexique-mots-vin')]),
         ('Producteurs', [('Espace adhérent', '/pro'), ('Le Syndicat', '/pro/syndicat/presentation'), ('Service capsules', '/pro/services/service-capsules'), ('L’Info des Bordeaux', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026'), ('Histoire', '/syndicat/histoire'), ('Nos appellations', '/syndicat/nos-appellations'), ('Nos partenaires', '/syndicat/partenaires')]),
         ('Suivre', [('Newsletter', '/#lettres'), ('Facebook', 'https://www.facebook.com/planetebordeaux/?fref=ts'), ('Twitter', 'https://twitter.com/planetebordeaux'), ('Instagram', 'https://www.instagram.com/planeteBordeaux/'), ('Pinterest', 'https://fr.pinterest.com/planetebordeaux/')])],
   adh='Visiter le site pro', legal=[('Toutes les pages', '/toutes-les-pages'), ('Mentions légales', '/mentions-legales'), ('Plan du site', '/plan-site'), ('Cookies', '/cookies'), ('Politique de confidentialité', '/politique-de-confidentialite')],
   addr='Syndicat des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux<br>1, route de Pasquina · 33750 Beychac-et-Caillau<br>RN 89, sortie 5'),
 'en': dict(cave=[('La Cave des Bordeaux', '/la-cave-des-bordeaux'), ('Colours and appellations', '/la-cave-des-bordeaux#couleurs'), ('Cave des 1001 Châteaux', '/boutique')],
   cols=[('The place', [('Room hire', '/location-de-salles'), ('Ask for a quote', '/location-de-salles#devis'), ('News', '/en/actualites'), ('Find us', '/#trouver'), ('Contact', '/en/contact'), ('Who are you?', '/vous-etes')]),
         ('Our Bordeaux', [('Grape varieties', '/en/cepages'), ('Vintages', '/en/millesimes'), ('Food and wine pairing', '/en/accords-mets-vins'), ('Winegrowers', '/en/vies-vignerons'), ('Wine glossary', '/lexique-mots-vin')]),
         ('Producers', [('Members’ area', '/pro/en'), ('The Syndicate', '/pro/syndicat/presentation'), ('Capsule service', '/pro/en/services/service-capsules'), ('History', '/en/who-are-we/history'), ('Our appellations', '/en/who-are-we/our-appellations'), ('Partners', '/en/who-are-we/partners')]),
         ('Follow', [('Newsletter', '/#lettres'), ('Facebook', 'https://www.facebook.com/planetebordeaux/?fref=ts'), ('Twitter', 'https://twitter.com/planetebordeaux'), ('Instagram', 'https://www.instagram.com/planeteBordeaux/'), ('Pinterest', 'https://fr.pinterest.com/planetebordeaux/')])],
   adh='Visit the pro website', legal=[('All pages', '/toutes-les-pages'), ('Terms of use', '/en/legal-notice'), ('Cookies', '/en/cookies'), ('Contact', '/en/contact'), ('Site map', '/plan-site')],
   addr='Syndicat des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux<br>1, route de Pasquina · 33750 Beychac-et-Caillau<br>RN 89, exit 5'),
}

def pro_footer():
    """Le pied du site pro actuel (texte, à propos, suivez-nous, newsletter, les mots du vin), mis en forme DA."""
    f = soup(C.rewrite(CHROME['pro']['footer_html'], SITE))
    txt = f.select_one('.logo p'); logo_a = f.select_one('.logo a')
    cols = []
    for sel in ('.about', '.social'):
        c = f.select_one(sel)
        if c: cols.append('<div><h4>%s</h4><ul>%s</ul></div>' % (esc(c.h4.get_text()), ''.join('<li><a href="%s"%s>%s</a></li>' % (esc(a['href']), ' target="_blank" rel="noopener"' if a.get('target') == '_blank' else '', esc(a.get_text(strip=True))) for a in c.find_all('a', href=True))))
    nl = f.select_one('.newsletter')
    if nl:
        h4s = nl.find_all('h4'); ok = nl.select_one('.message.success p'); bad = nl.select_one('.message.alert p'); inp = nl.select_one('input#newsletter_email'); btn = nl.find('button')
        cols.append(f'''<div><h4>{esc(h4s[0].get_text())}</h4><form class="fnl" novalidate data-nl>
     <div class="row"><label class="sr" for="nlp">{esc(h4s[0].get_text())}</label><input id="nlp" name="newsletter_email" type="email" placeholder="{esc(inp.get('placeholder', '')) if inp else ''}" autocomplete="email" required><button class="btn red sm" type="submit">{esc(btn.get_text(strip=True)) if btn else 'OK'}</button></div>
     <p class="msg ok" role="status" hidden>{ico('check')}<span>{esc(ok.get_text(strip=True)) if ok else ''}</span></p>
     <p class="msg bad" role="alert" hidden>{esc(bad.get_text(strip=True)) if bad else ''}</p>
     <p class="msg mq" hidden>{UI['fr']['maquette']}</p></form></div>''')
        if len(h4s) > 1:
            a = h4s[1].find_next('a', href=True)
            cols.append('<div><h4>%s</h4><a class="lk" href="%s">%s %s</a></div>' % (esc(h4s[1].get_text()), esc(a['href']), esc(a.get_text(' ', strip=True)), ico('arrow')))
    legal = ' '.join(p.get_text(' ', strip=True) for p in f.select('.legal p') if p.get_text(strip=True))
    return f'''<div class="fpro"><div class="wrap fpro-g">
  <div><a class="pb-home" href="{esc(logo_a['href']) if logo_a else U('/pro')}">{ico('user')}<span>Espace adhérent</span></a><p class="ftxt">{esc(txt.get_text(' ', strip=True)) if txt else ''}</p><p class="ftxt fleg">{esc(legal)}</p></div>
  <div class="fpro-c">{''.join(cols)}</div>
 </div></div>'''

def footer(lang, pro=False):
    ui = UI[lang]; F = FOOT[lang]
    home = B + ('/en' if lang == 'en' else '/')
    def L(h): return h if h.startswith('http') else U(h)
    def li(items): return ''.join('<li><a href="%s"%s>%s</a></li>' % (esc(L(h)), ' target="_blank" rel="noopener"' if h.startswith('http') else '', esc(l)) for l, h in items)
    cols = ['<div><img class="cavelogo" src="%s/_da/img/%s" alt="La Cave des Bordeaux" width="600" height="160"><ul>%s</ul></div>' % (B, IMG_EXT['c_logo_cave_h'], li(F['cave']))]
    for t, items in F['cols']:
        extra = ''
        if t in ('Suivre', 'Follow'):
            extra = '<a class="adh" href="%s">%s%s</a>' % (U('/pro'), ico('user'), F['adh'])
        cols.append('<div><h4>%s</h4><ul>%s</ul>%s</div>' % (esc(t), li(items), extra))
    legal = ' · '.join('<a href="%s">%s</a>' % (esc(U(h)), esc(l)) for l, h in F['legal'])
    tels = ('<span><b>Accueil et salles</b> · 05 57 97 19 20</span><span><b>La Cave</b> · 05 57 97 19 35</span><span><b>Capsules</b> · 05 57 97 19 33</span>' if lang == 'fr'
            else '<span><b>Reception and venues</b> · 05 57 97 19 20</span><span><b>La Cave</b> · 05 57 97 19 35</span><span><b>Capsules</b> · 05 57 97 19 33</span>')
    note = 'Données marquées * fictives, à valider' if lang == 'fr' else 'Data marked * are placeholders'
    return f'''<footer class="ftr" id="pied">
 <div class="fband" aria-hidden="true"><i style="--c:var(--creme)"></i><i style="--c:var(--jaune)"></i><i style="--c:var(--rouge)"></i><i style="--c:var(--rose)"></i></div>
 <div class="wrap cols">
  <div>
   <a class="brand" href="{home}" aria-label="{ui['home']}"><img class="lg-bbs" src="{B}/_da/img/{IMG_EXT['c_logo_bbs']}" alt="" width="1400" height="672"><span class="nm"><b>Planète Bordeaux</b><small>Beychac-et-Caillau</small></span></a>
   <address>{F['addr']}</address>
   <p class="tel">{tels}</p>
  </div>
  <div class="fcols f5">{''.join(cols)}</div>
 </div>
 {pro_footer() if pro else ''}
 <div class="health" role="note"><div class="wrap"><p>{UI[lang]['g_san']}</p></div></div>
 <div class="wrap legal"><span>© 2026 Planète Bordeaux · {legal}</span><span>{note}</span></div>
</footer>'''

def gate(lang):
    ui = UI[lang]
    g = da('#gate')
    for h in g.find_all('h2'): h.name = 'p'; addc(h, 'gt')
    if lang == 'en':
        yes = g.select_one('.yes'); no = g.select_one('.no')
        yes.select_one('.gt').string = ui['g_q']; yes.select_one('.q').string = ui['g_p']
        g.select_one('#ageYes').string = ui['g_yes']; g.select_one('#ageNo').string = ui['g_no']
        no.select_one('.gt').string = ui['g_bye']; no.select_one('.q').string = ui['g_bye_p']; g.select_one('#ageBack').string = ui['g_back']
    return str(g)

HUB = '''<a class="pb-hub" href="/" aria-label="Revenir à toutes les directions artistiques"><svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M10 3 5 8l5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>Toutes les pistes</span></a>'''

VER = ''
def shell(p, main, tpl, lang, chrome=True, extra_cls='', head=None):
    head = C.head_iso(p, SITE) if head is None else head
    lang_attr = C.html_lang(p) if 'head' in p and p['head'] is not None else lang
    body_cls = 't-%s %s' % (tpl, extra_cls)
    parts = [f'''<!doctype html>
<html lang="{esc(lang_attr)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#FFFFFF">
{head}
<link rel="icon" href="{B}/_da/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700&amp;family=Syne:wght@600;700&amp;family=Caveat:wght@700&amp;display=swap">
<link rel="stylesheet" href="{B}/_da/da46.css?v={VER}">
<script src="{B}/_da/shared.js?v={VER}" defer></script>
<script src="{B}/_da/da46.js?v={VER}" defer></script>
</head>
<body class="{body_cls.strip()}" data-lang="{lang}" data-base="{B}">
<script>document.documentElement.classList.add('js');try{{if(sessionStorage.getItem('pb46-age')!=='ok')document.documentElement.classList.add('agegate');}}catch(e){{document.documentElement.classList.add('agegate');}}</script>
{SVG}''']
    if chrome:
        parts.append(header(p, lang))
    parts.append(main)
    if chrome:
        parts.append(footer(lang, is_pro(p)))
    parts.append(gate(lang))
    parts.append(HUB)
    parts.append('</body>\n</html>\n')
    return '\n'.join(parts)

# ------------------------------------------------------------------ fil d'Ariane (hors contenu), relié aux rubriques du menu de la DA
RUB = [('/actualites', 5), ('/agenda', 5), ('/non-classe', 5), ('/accords-mets-vins', 4), ('/cepages', 4), ('/millesimes', 4),
       ('/vies-vignerons', 4), ('/lexique-mots-vin', 4), ('/recipemeal', 4), ('/syndicat', 0), ('/who-are-we', 0), ('/category/syndicat', 0)]

def crumb(p, lang, here=None):
    ui = UI[lang]
    home = B + ('/en' if lang == 'en' else '/')
    items = ['<a href="%s">%s</a>' % (home, 'Accueil' if lang == 'fr' else 'Home')]
    if p.get('crumb'):
        for c in p['crumb'][1:]:
            if c.get('href'): items.append('<a href="%s">%s</a>' % (esc(C.rewrite(c['href'], SITE)), esc(c['label'])))
            else: items.append('<span>%s</span>' % esc(c['label']))
    elif p['path'].startswith('/pro'):
        if p['path'] not in ('/pro', '/pro/en'):
            items.append('<a href="%s">%s</a>' % (U('/pro/en' if p['path'].startswith('/pro/en') else '/pro'), 'Espace adhérent' if lang == 'fr' else 'Members’ area'))
    else:
        path = re.sub(r'^/en(?=/|$)', '', p['path'].split('?')[0])
        for pre, mi in RUB:
            if path == pre or path.startswith(pre + '/'):
                lab, href, col, kids = NAV[lang][mi]
                if U(href) != B + p['path'].split('?')[0]:
                    items.append('<a href="%s">%s</a>' % (esc(U(href)), esc(lab)))
                break
    if here: items.append('<span aria-current="page">%s</span>' % esc(here))
    return '<nav class="crumb" aria-label="%s">%s</nav>' % (ui['crumb'], '<span aria-hidden="true">/</span>'.join(items))


# ------------------------------------------------------------------ blocs
def blocks(p):
    out = []
    for b in p.get('blocks') or []:
        s = soup(C.rewrite(b['html'], SITE))
        root = s.find(True)
        out.append((b['id'], b['cls'], s, root))
    return out

USED = set()
def by_id(bl, bid):
    USED.add(bid)
    for i, c, s, r in bl:
        if i == bid: return r
    return None

def region(el, tag='section', cls='', extra=''):
    """Enveloppe un élément dans une région data-iso (balise de structure, pas de texte ajouté)."""
    return '<%s class="%s" data-iso%s>%s</%s>' % (tag, cls, extra, el if isinstance(el, str) else str(el), tag)

def gallery(imgs, lang, cls='gal'):
    """Photos qui glissent (DA 34), sans défilement automatique ; les flèches sont hors contenu (data-iso-skip)."""
    ui = UI[lang]
    figs = ''.join('<figure class="g-it">%s</figure>' % str(i) for i in imgs)
    # cadre au format des photos paysage de la galerie (une bouteille détourée ne doit pas imposer un cadre très haut)
    ds = [img_dims(i) for i in imgs if img_dims(i)]
    d = next((x for x in ds if x[0] >= x[1]), None) or (4, 3)
    cls += '" style="--ar:%d/%d' % d
    nav = ''
    if len(imgs) > 1:
        nav = ('<div class="g-nav" data-iso-skip><span class="g-ct" aria-hidden="true"><b>1</b> / %d</span>'
               '<button type="button" class="g-p" aria-label="%s">%s</button><button type="button" class="g-n" aria-label="%s">%s</button></div>'
               % (len(imgs), ui['prev'], ico('prev'), ui['next'], ico('arrow')))
    return '<div class="%s" data-gal><div class="g-tr" tabindex="0">%s</div>%s</div>' % (cls, figs, nav)

def strip_wrapper(el):
    """Contenu d'un bloc sans ses conteneurs Bootstrap."""
    clean(el); unwrap_shells(el)
    return el

# ------------------------------------------------------------------ gabarit : listes « Vous aimerez aussi » (cross-content)
def cross(el, lang, cls='rel'):
    if el is None: return ''
    clean(el)
    h = el.find(['h2', 'h3'])
    items = el.select('.default-item')
    grid = mk('div', 'xrel')
    for it in items:
        grid.append(it.extract())
    set_frame(grid)
    if h:
        hh = h.extract(); addc(hh, 't2s')
        head = '<div class="sh">%s</div>' % str(hh)
    else:
        head = ''
    rest = el
    for d in rest.find_all(True):
        pass
    leftovers = ''.join(str(x) for x in rest.contents) if rest.get_text(strip=True) or rest.find(['img', 'a']) else ''
    return '<section class="sec %s" data-iso><div class="wrap">%s%s%s</div></section>' % (cls, head, str(grid), leftovers)

# ------------------------------------------------------------------ gabarit : article (actualité, événement, vigneron)
def tpl_article(p, lang, bl):
    si = by_id(bl, 'single-item')
    cc = by_id(bl, 'cross-content')
    clean(si)
    intro = si.select_one('.introduction')
    content = si.select_one('.content') or si
    slider = si.select_one('#item-slider')
    imgs = [i.extract() for i in slider.find_all('img')] if slider else []
    if slider: slider.decompose()
    if not imgs:
        # une seule image hors carrousel (colonne de droite du site actuel) : même traitement que le carrousel
        imgs = [i.extract() for i in si.find_all('img', class_='thumb') if not i.find_parent(class_='content') and not i.find_parent(class_='introduction')]
        for fp in si.select('.figp'):
            if not fp.find('img') and not fp.get_text(strip=True): fp.decompose()
    h1 = intro.find('h1') if intro else None
    if h1: addc(h1, 'a-h1'); title_fx(h1, 8)
    metas = [m.extract() for m in intro.select('p.meta')] if intro else []
    gm = intro.select_one('#ggmap') if intro else None
    if gm and not gm.get_text(strip=True): gm.decompose()
    # visuel d'ouverture : la première image seule du texte passe à côté du titre, dans un cadre de la DA
    lead_fig = ''
    if len(imgs) == 1:
        # une seule photo dans le carrousel : elle accompagne le titre plutôt que de flotter seule dans une bande
        lead_fig = '<figure class="ahead-ph">%s</figure>' % str(imgs[0]); imgs = []
    elif not imgs and content is not None:
        first = next((c for c in content.find_all(True, recursive=False) if 'sp' not in (c.get('class') or [])), None)
        if first is not None and 'figp' in (first.get('class') or []) and 'one' in (first.get('class') or []):
            first = first.extract(); first['class'] = [c for c in first['class'] if c not in ('figp', 'one')] + ['ahead-ph']
            lead_fig = str(first)
    head = '<header class="ahead%s"><div class="ah-t">%s</div>%s</header>' % (' has-ph' if lead_fig else '', inner(intro) if intro else '', lead_fig)
    hero = ''
    if imgs:
        hero = '<figure class="ahero">%s</figure>' % gallery(imgs, lang, 'gal gal-h')
    addc(content, 'prose')
    aside = ''
    if metas:
        rows = ''.join('<div class="pm">%s%s</div>' % (ico('cal' if 'date' in (m.get('class') or []) else 'pin'), str(m)) for m in metas)
        aside = '<aside class="aside"><div class="prat">%s</div></aside>' % rows
    # tout ce qui reste du bloc (rare) suit le texte
    for x in [intro, content]:
        if x is not None: x.extract()
    rest = si.get_text(strip=True) or si.find(['img', 'iframe', 'a'])
    rest_html = inner(si) if rest else ''
    body = '<div class="abd%s">%s%s</div>' % (' has-aside' if aside else '', str(content) + rest_html, aside)
    kick = {'evenement': 'Agenda', 'vigneron': 'Vies de vignerons'}.get(p['tpl'], 'Actualité' if p.get('site') != 'pro' else 'Actualité de l’espace adhérent')
    if lang == 'en': kick = {'evenement': 'Agenda', 'vigneron': 'Winegrowers'}.get(p['tpl'], 'News')
    main = ('<main id="contenu" class="art"><div class="wrap%s">%s<span class="kick red a-kick">%s</span><article class="a-main" data-iso>%s%s%s</article></div>%s</main>'
            % ('' if aside else ' narrow', crumb(p, lang), esc(kick), head, hero, body, cross(cc, lang)))
    return main

# ------------------------------------------------------------------ gabarit : recette
def tpl_recette(p, lang, bl):
    si = by_id(bl, 'single-item'); rw = by_id(bl, 'recipe-wine')
    clean(si)
    slider = si.select_one('#item-slider')
    imgs = [i.extract() for i in slider.find_all('img')] if slider else []
    if slider:
        sl_par = slider.parent; slider.decompose()
    if not imgs:
        imgs = [i.extract() for i in si.find_all('img', class_='thumb') if not i.find_parent(id='instructions') and not i.find_parent(class_='introduction')]
        for fp in si.select('.figp'):
            if not fp.find('img') and not fp.get_text(strip=True): fp.decompose()
    intro = si.select_one('.introduction')
    h1 = intro.find('h1') if intro else None
    if h1: addc(h1, 'a-h1'); title_fx(h1, 7)
    ex = intro.select_one('.excerpt') if intro else None
    if ex: addc(ex, 'chapo')
    metas = intro.select_one('.metas') if intro else None
    if metas:
        for m in metas.find_all('div', recursive=False):
            addc(m, 'rm')
            ps = m.find_all('p', recursive=False)
            if ps: addc(ps[0], 'k')
        addc(metas, 'rmeta')
    ins = si.select_one('#instructions')
    rec = ins.select_one('.recipe') if ins else None
    mak = ins.select_one('.making') if ins else None
    if rec: addc(rec, 'ing')
    if mak: addc(mak, 'prep')
    top = '<div class="rcp-top"><div class="rcp-ph">%s</div><div class="rcp-in">%s</div></div>' % (gallery(imgs, lang, 'gal gal-r') if imgs else '', inner(intro) if intro else '')
    if intro: intro.extract()
    insh = ''
    if ins:
        ins.extract()
        insh = '<div class="rcp-ins">%s%s%s</div>' % (str(rec.extract()) if rec else '', str(mak.extract()) if mak else '', inner(ins))
    rest_html = inner(si) if (si.get_text(strip=True) or si.find(['img', 'iframe', 'a'])) else ''
    wine = ''
    if rw is not None:
        clean(rw)
        th = rw.select_one('.thumb'); ct = rw.select_one('.content')
        if ct:
            h2 = ct.find('h2')
            if h2: addc(h2, 't2s')
        wine = ('<section class="rcp-wine" data-iso><div class="wrap"><div class="rw-g">%s%s</div>%s</div></section>'
                % ('<div class="rw-ph">%s</div>' % inner(th.extract()) if th else '', '<div class="rw-c">%s</div>' % inner(ct.extract()) if ct else '',
                   inner(rw) if rw.get_text(strip=True) or rw.find(['img', 'a']) else ''))
    return ('<main id="contenu" class="rcp"><div class="wrap">%s<article class="rcp-a" data-iso>%s%s%s</article></div>%s</main>'
            % (crumb(p, lang), top, insh, rest_html, wine))

# ------------------------------------------------------------------ gabarit : cépage
def tpl_cepage(p, lang, bl):
    main_b = None; cc = by_id(bl, 'cross-content')
    for i, c, s, r in bl:
        if i == '' and 'background' in c: main_b = r
    clean(main_b)
    item = main_b.select_one('#single-item') or main_b
    th = item.select_one('.thumb'); intro = item.select_one('.introduction')
    img = th.find('img', recursive=False) if th else None
    dyk = th.select_one('.didyouknow') if th else None
    if dyk: addc(dyk, 'dyk')
    h1 = intro.find('h1') if intro else None
    if h1:
        addc(h1, 'a-h1')
        # « CABERNET FRANC, » en gras puis « pour la finesse » : surlignage DA sur la fin
        hl_tail(h1, 3)
    if intro: addc(intro, 'cp-in prose')
    parts = []
    if img: parts.append('<figure class="cp-ph">%s</figure>' % str(img.extract()))
    if dyk: parts.append(str(dyk.extract()))
    if intro: parts.append(str(intro.extract()))
    rest = inner(main_b) if (main_b.get_text(strip=True) or main_b.find(['img', 'a'])) else ''
    return ('<main id="contenu" class="cep"><div class="wrap">%s<article class="cp-g" data-iso>%s%s</article></div>%s</main>'
            % (crumb(p, lang), ''.join(parts), rest, cross(cc, lang, 'rel rel-cp')))

# ------------------------------------------------------------------ bandeau titre (#main-image)
def title_band(mi, lang, p, ph=True):
    """Bandeau titre de la DA : fil d'Ariane (hors contenu), grand titre, chapô, et l'image de fond actuelle posée en photo arrondie."""
    if mi is None: return ''
    st = mi.get('style', '')
    clean(mi)
    m = BG_RX.search(mi.get('style', '') or '')
    bg = m.group(1) if m else ''
    if mi.has_attr('style'): del mi['style']
    h1 = mi.find('h1')
    if h1: addc(h1, 't1s'); title_fx(h1, 6)
    for x in mi.find_all('p'):
        if not is_blank(x): addc(x, 'lead')
    unwrap_shells(mi)
    figure = ('<div class="tb-ph" style="background-image:url(\'%s\')" aria-hidden="true"></div>' % esc(bg)) if (bg and ph) else ''
    return ('<section class="tband%s"><div class="wrap">%s<div class="tb-g" data-iso><div class="tb-t">%s</div>%s</div></div></section>'
            % (' has-ph' if figure else '', crumb(p, lang), inner(mi), figure))

# ------------------------------------------------------------------ gabarit : page à menu de gauche
def left_page(sc, lang, cls=''):
    ui = UI[lang]
    clean(sc)
    ln = sc.select_one('#left-nav')
    rc = sc.select_one('#right-content, #right-content-jeu, #right-content-ambassadeurs')
    out_l = ''
    if ln is not None:
        unwrap_shells(ln)
        ln.name = 'aside'; addc(ln, 'lnav')
        tog = soup('<button class="ln-tog" type="button" aria-expanded="false" data-iso-skip>%s<span>%s</span>%s</button>' % (ico('list'), ui['rubrique'], ico('down', 'ico chev')))
        ln.insert(0, tog.find(True))
        out_l = str(ln.extract())
    out_c = ''
    if rc is not None:
        addc(rc, 'pg-c', 'prose')
        if rc.get('id') == 'right-content-jeu': addc(rc, 'jeu')
        out_c = str(rc.extract())
    rest = inner(sc) if (sc.get_text(strip=True) or sc.find(['img', 'a', 'iframe'])) else ''
    return '<div class="wrap pg%s" data-iso>%s%s%s</div>' % (cls, out_l, out_c, rest)

def tpl_page(p, lang, bl):
    mi = by_id(bl, 'main-image')
    sc = by_id(bl, 'single-content')
    art = by_id(bl, 'art')
    parts = []
    if mi is not None:
        parts.append(title_band(mi, lang, p))
        top = ''
    else:
        top = '<div class="wrap">%s</div>' % crumb(p, lang)
    if sc is not None:
        # une page sans bandeau dont le h1 est dans le texte : on le met en valeur comme un titre DA
        h1 = sc.select_one('#right-content h1, #right-content-jeu h1, #right-content-ambassadeurs h1')
        if h1 is not None and mi is None: addc(h1, 'a-h1')
        parts.append(left_page(sc, lang, ' pg-t' if mi is not None else ''))
    if art is not None:
        clean(art); unwrap_shells(art)
        h = art.find('h2')
        if h: addc(h, 't2')
        parts.append('<section class="sec artband" data-iso><div class="wrap"><div class="ab-g prose">%s</div></div></section>' % inner(art))
    # blocs inattendus : tels quels
    for i, c, s, r in bl:
        if i not in ('main-image', 'single-content', 'art'):
            parts.append(region(strip_wrapper(r), 'section', 'wrap blk'))
    if p['path'] == '/plan-site':
        # hors contenu : les pages propres à la maquette de la DA, absentes du site actuel
        lis = ''.join('<li><a href="%s">%s %s</a></li>' % (U(h), esc(t), ico('arrow')) for h, t, fn in DA_PAGES)
        parts.append('<section class="da-plan"><div class="wrap"><span class="kick red">Maquette DA 46</span><p class="t3" style="font-family:var(--fd);font-weight:700">Les pages de la nouvelle maquette</p><ul><li><a href="%s/">Accueil %s</a></li>%s</ul></div></section>' % (B, ico('arrow'), lis))
    return '<main id="contenu" class="page">%s%s</main>' % (top, ''.join(parts))

# ------------------------------------------------------------------ gabarit : listes avec filtres et pagination
def tpl_liste(p, lang, bl):
    ui = UI[lang]
    mi = by_id(bl, 'main-image'); fl = by_id(bl, 'filter'); ar = by_id(bl, 'archive')
    parts = []
    if mi is not None: parts.append(title_band(mi, lang, p))
    else: parts.append('<div class="wrap">%s</div>' % crumb(p, lang))
    if fl is not None:
        clean(fl); unwrap_shells(fl)
        form = fl.find('form')
        if form:
            form['data-filter'] = p['path'].split('?')[0]
            form['novalidate'] = ''
            for f in form.select('.filter'):
                addc(f, 'fgp')
                lab = f.select_one('.filter-placeholder')
                if lab and lab.name == 'span': addc(lab, 'fgl')
                ul = f.find('ul')
                if ul:
                    addc(ul, 'chips')
                    for a in ul.find_all('a'):
                        a['role'] = 'button'
                        a['aria-pressed'] = 'true' if 'active' in (a.get('class') or []) else 'false'
            q = form.select_one('input.filter-search')
            if q: q['autocomplete'] = 'off'; q['type'] = 'search'
            btn = form.find('button')
            if btn: addc(btn, 'btn', 'red', 'sm', 'fval')
        parts.append('<section class="filters" data-iso><div class="wrap">%s<p class="f-msg" data-iso-skip hidden></p></div></section>' % inner(fl))
    if ar is not None:
        clean(ar); unwrap_shells(ar)
        # listes de l'espace adhérent : titre, filtre et « à la une » sont dans le même bloc ; on les met en forme DA
        h1 = ar.find('h1')
        if h1 is not None and mi is None and not h1.find_previous(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            h1 = h1.extract(); h1['class'] = ['t1s']; title_fx(h1, 6)
            parts[0] = pro_hero(p, lang, str(h1), '', small=True) if p.get('site') == 'pro' else '<section class="tband"><div class="wrap">%s<div class="tb-g" data-iso><div class="tb-t">%s</div></div></div></section>' % (crumb(p, lang), str(h1))
        form = ar.find('form')
        if form is not None and fl is None:
            form = form.extract()
            form['data-filter'] = p['path'].split('?')[0]; form['novalidate'] = ''
            for f_ in form.select('.filter'):
                addc(f_, 'fgp')
                lab = f_.select_one('.filter-placeholder')
                if lab and lab.name == 'span': addc(lab, 'fgl')
                ul = f_.find('ul')
                if ul:
                    addc(ul, 'chips')
                    for a in ul.find_all('a'):
                        a['role'] = 'button'; a['aria-pressed'] = 'true' if 'active' in (a.get('class') or []) else 'false'
            q = form.select_one('input.filter-search')
            if q: q['autocomplete'] = 'off'; q['type'] = 'search'
            btn = form.find('button')
            if btn: addc(btn, 'btn', 'red', 'sm', 'fval')
            parts.append('<section class="filters" data-iso><div class="wrap">%s<p class="f-msg" data-iso-skip hidden></p></div></section>' % str(form))
        hl = ar.select_one('.item.highlight')
        if hl is not None:
            une = hl.find_previous_sibling('h2')
            hl = hl.extract(); hl['class'] = ['une-hl']
            th = hl.select_one('.thumb'); set_frame(th, 'img') if th is not None else None
            u = (str(une.extract()) if une is not None else '')
            parts.append('<section class="sec une-l" data-iso><div class="wrap">%s%s</div></section>' % (u.replace('<h2>', '<h2 class="kick red">', 1), str(hl)))
        js = ar.select_one('.jscroll') or ar
        addc(js, 'arch'); set_frame(js, '.thumb img')
        for it in js.select('.item'): addc(it, 'card')
        more = js.select_one('#more')
        if more is not None:
            par = more.parent
            more = more.extract(); addc(more, 'btn', 'line')
            if par is not None and par is not js and not par.get_text(strip=True) and par.name == 'div' and not par.find(True): par.decompose()
            more_html = '<div class="more-row">%s</div>' % str(more)
        else:
            more_html = ''
        parts.append('<section class="sec lst" data-iso><div class="wrap">%s<p class="l-none" data-iso-skip hidden>%s</p>%s</div></section>' % (inner(ar), ui['nores'], more_html))
    for i, c, s, r in bl:
        if i not in ('main-image', 'filter', 'archive'):
            parts.append(region(strip_wrapper(r), 'section', 'wrap blk'))
    return '<main id="contenu" class="liste">%s</main>' % ''.join(parts)

# ------------------------------------------------------------------ gabarit : millésimes
def tpl_millesimes(p, lang, bl):
    mi = by_id(bl, 'main-image'); fl = by_id(bl, 'filter')
    bg = None
    for i, c, s, r in bl:
        if i == '' and 'background' in c: bg = r
    parts = [title_band(mi, lang, p)]
    if fl is not None:
        clean(fl); unwrap_shells(fl)
        ys = fl.select_one('#years-slider')
        if ys is not None:
            addc(ys, 'years')
            for a in ys.find_all('a'):
                a['role'] = 'button'; a['data-year'] = a.get_text(strip=True)
                a['aria-pressed'] = 'true' if 'active' in (a.get('class') or []) else 'false'
        parts.append('<section class="yrs" data-iso><div class="wrap">%s</div></section>' % inner(fl))
    if bg is not None:
        clean(bg); unwrap_shells(bg)
        for v in bg.select('.vintage'):
            addc(v, 'vtg')
            h2 = v.find('h2')
            if h2: addc(h2, 'v-y')
        parts.append('<section class="sec vtgs" data-iso><div class="wrap">%s</div></section>' % inner(bg))
    return '<main id="contenu" class="mill">%s</main>' % ''.join(parts)

# ------------------------------------------------------------------ gabarit : lexique
def tpl_lexique(p, lang, bl):
    mi = by_id(bl, 'main-image'); le = by_id(bl, 'letters'); wo = by_id(bl, 'words')
    parts = [title_band(mi, lang, p, ph=False)]
    if le is not None:
        clean(le); unwrap_shells(le)
        ul = le.find('ul')
        if ul: addc(ul, 'abc')
        parts.append('<section class="abcbar" data-iso><div class="wrap">%s</div></section>' % inner(le))
    if wo is not None:
        clean(wo); unwrap_shells(wo)
        for w in wo.select('.word'):
            addc(w, 'wd')
        parts.append('<section class="sec words" data-iso><div class="wrap">%s</div></section>' % inner(wo))
    return '<main id="contenu" class="lex">%s</main>' % ''.join(parts)

# ------------------------------------------------------------------ gabarit : contact
def tpl_contact(p, lang, bl):
    mi = by_id(bl, 'main-image')
    parts = [title_band(mi, lang, p, ph=False)] if mi is not None else ['<div class="wrap">%s</div>' % crumb(p, lang)]
    for i, c, s, r in bl:
        if i == 'main-image': continue
        clean(r)
        ct = r if r.get('id') == 'contact' else r.select_one('#contact')
        if ct is not None:
            h1 = ct.find('h1')
            if h1 is not None: addc(h1, 'a-h1')
            cont = ct.select_one('.content'); frm = r.select_one('.form')
            if cont: addc(cont, 'prose', 'ct-txt')
            if frm: addc(frm, 'ct-form')
            for f in r.find_all('form'): f['data-maquette'] = ''; f['novalidate'] = ''
        unwrap_shells(r)
        parts.append('<section class="sec ct" data-iso><div class="wrap ct-g">%s</div></section>' % inner(r))
    return '<main id="contenu" class="contact">%s</main>' % ''.join(parts)

# ------------------------------------------------------------------ gabarit : accueil
def tpl_accueil(p, lang, bl):
    ui = UI[lang]
    fs = by_id(bl, 'front-slider')
    bgb = None
    for i, c, s, r in bl:
        if i == '' and 'background' in c: bgb = r
    parts = []
    if fs is not None:
        clean(fs, lazy_after=1)
        items = fs.select('.carousel-inner .item')
        menu = fs.select_one('.carousel-menu')
        pe = fs.select_one('#push-event')
        slides = ''.join('<figure class="hs-it">%s</figure>' % inner(it) for it in items)
        tabs = ''
        if menu:
            ul = menu.find('ul'); addc(ul, 'hs-tabs')
            for k, a in enumerate(ul.find_all('a')):
                a['data-slide'] = str(k); a['role'] = 'button'
                a['aria-pressed'] = 'true' if 'active' in (a.get('class') or []) else 'false'
            tabs = str(ul)
        nav = ('<div class="g-nav" data-iso-skip><button type="button" class="g-p" aria-label="%s">%s</button><button type="button" class="g-n" aria-label="%s">%s</button></div>'
               % (ui['prev'], ico('prev'), ui['next'], ico('arrow')))
        push = ''
        if pe is not None:
            th = pe.select_one('.thumb'); ct = pe.select_one('.content')
            h2 = ct.find('h2') if ct else None
            if h2: addc(h2, 't2')
            for a in (ct.find_all('a') if ct else []): addc(a, 'btn', 'red')
            push = ('<div class="push"><div class="wrap pu-g"><div class="pu-c">%s</div><div class="pu-ph">%s</div></div></div>'
                    % (inner(ct) if ct else '', inner(th) if th else ''))
        parts.append('<section class="hero" data-iso><div class="wrap"><div class="hs" data-gal><div class="g-tr hs-tr" tabindex="0">%s</div></div>'
                     '<div class="hs-bar">%s%s</div></div>%s</section>' % (slides, tabs, nav, push))
    if bgb is not None:
        clean(bgb)
        fv = bgb.select_one('#front-vineyard')
        if fv is not None:
            names = fv.select_one('.names'); cont = fv.select_one('.content')
            if cont:
                h2 = cont.find('h2')
                if h2: addc(h2, 't2'); hl_tail(h2, 1)
                for a in cont.find_all('a', class_='more'): addc(a, 'btn', 'line')
                ps = cont.find_all('p')
                if ps: addc(ps[0], 'lead')
            if names:
                lst = names.select_one('.list') or names
                h3 = lst.find('h3')
                if h3: addc(h3, 'kick')
                for li in lst.select('ul > li > ul > li'):
                    t = li.get_text(strip=True).lower()
                    addc(li, 'tg', {'rouge': 'c-r', 'red': 'c-r', 'claret': 'c-cl', 'clairet': 'c-ct', 'rosé': 'c-p', 'rose': 'c-p', 'blanc sec': 'c-w', 'blanc doux': 'c-wd', 'blanc': 'c-w'}.get(t, 'c-n'))
            parts.append('<section class="sec vign" data-iso><div class="wrap vg-g"><div class="vg-names">%s</div><div class="vg-c">%s</div></div></section>'
                         % (inner(names) if names else '', inner(cont) if cont else ''))
            fv.decompose()
        fts = bgb.select('.front-text')
        if fts:
            cards = []
            for k, ft in enumerate(fts):
                ct = ft.select_one('.content'); th = ft.select_one('.thumb')
                h2 = ct.find('h2') if ct else None
                if h2:
                    addc(h2, 't3')
                    for s_ in h2.find_all('strong'): addc(s_, 'hl')
                for a in (ct.find_all('a', class_='more') if ct else []):
                    addc(a, 'lk')
                    for sv in a.find_all('svg'): sv.decompose()
                cards.append('<article class="ac ac-%d"><div class="ph">%s</div><div class="tx">%s</div></article>' % (k + 1, inner(th) if th else '', inner(ct) if ct else ''))
                ft.decompose()
            parts.append('<section class="sec acts" data-iso><div class="wrap"><div class="acts4">%s</div></div></section>' % ''.join(cards))
        if bgb.get_text(strip=True) or bgb.find(['img', 'a']):
            unwrap_shells(bgb)
            parts.append(region(inner(bgb), 'section', 'wrap blk'))
    fsv = by_id(bl, 'front-services')
    if fsv is not None:
        # accueil de l'espace adhérent : les services en cartes (« 1 lieu, 4 activités » de la DA), le contact en encadré
        clean(fsv)
        h2 = fsv.find('h2')
        if h2 is not None: addc(h2, 't2'); hl_tail(h2, 1)
        svcs = fsv.select('.service')
        for k, sv in enumerate(svcs):
            addc(sv, 'svc', 'svc-%d' % (k % 4 + 1))
            for a in sv.select('a.title'): addc(a, 't3')
        grid = mk('div', 'svcs')
        for sv in svcs: grid.append(sv.extract())
        fc = fsv.select_one('#front-contact')
        if fc is not None:
            fc = fc.extract(); addc(fc, 'prat', 'fcontact')
            for a in fc.select('a.contact'): addc(a, 'btn', 'red')
        if h2 is not None: h2 = h2.extract()
        unwrap_shells(fsv)
        rest = inner(fsv) if (fsv.get_text(strip=True) or fsv.find(['img', 'a'])) else ''
        parts.append('<section class="sec psrv" data-iso><div class="wrap"><div class="sh">%s</div><div class="ps-g">%s%s</div>%s</div></section>'
                     % (str(h2) if h2 is not None else '', str(grid), str(fc) if fc is not None else '', rest))
    return '<main id="contenu" class="home">%s</main>' % ''.join(parts)

# ------------------------------------------------------------------ gabarit : newsletters e-mail
def tpl_email(p, lang):
    body = C.rewrite(p['body_html'], SITE)
    s = soup(body)
    n = 0
    main = ('<main id="contenu" class="mail"><div class="mail-top" aria-hidden="true"><i style="--c:var(--creme)"></i><i style="--c:var(--jaune)"></i><i style="--c:var(--rouge)"></i><i style="--c:var(--rose)"></i></div>'
            '<div class="mail-frame"><div class="mail-in" data-iso>%s</div></div></main>' % str(s))
    return main

# ------------------------------------------------------------------ 404
def page_404(lang='fr'):
    p = {'path': '/404', 'lang': 'fr', 'tpl': 'page', 'crumb': [],
         'head': {'title': '  Page non trouvée', 'metas': [{'attr': 'name', 'key': 'robots', 'content': 'max-image-preview:large'}], 'alternates': [], 'jsonld': [], 'html_lang': 'fr'}}
    f = soup(C.rewrite(CHROME['fr']['footer_html'], SITE))
    about = f.select_one('#menu-menu-footer')
    lis = ''.join('<li><a href="%s">%s</a></li>' % (esc(a['href']), esc(a.get_text(strip=True))) for a in about.find_all('a', href=True)) if about else ''
    sc = soup('''<div id="single-content"><div id="left-nav"><ul class="single-nav"><li><a href="%s/">Planète Bordeaux</a><ul>%s</ul></li></ul></div>
<div id="right-content"><h2 class="a-h1">Désolé, la page demandée n’existe pas.</h2>
<p>Vous pouvez utiliser le moteur de recherche ci-dessous pour rechercher un article dans le site.</p>
<div class="search-form-in-content"><form action="%s/" class="search-form" method="get" role="search" data-search="fr"><label class="s404">%s<input class="search-field inp" name="s" placeholder="Recherche" title="Recherche" type="search" value=""></label><button class="btn red" type="submit">Rechercher</button></form></div>
</div></div>''' % (B, lis, B, ico('search'))).find(True)
    main = '<main id="contenu" class="page p404"><div class="wrap">%s</div>%s</main>' % (crumb(p, lang), left_page(sc, lang))
    if lang == 'en':
        # page introuvable de la version anglaise (servie pour les adresses /en/… inconnues)
        main = T.traduire_html(main, D_EN).replace('data-search="fr"', 'data-search="en"').replace('action="%s/"' % B, 'action="%s/en"' % B)
        p = dict(p, path='/en/404', lang='en', head=dict(p['head'], title='  Page not found', html_lang='en-GB'))
    return shell(p, main, 'page', lang, extra_cls='t-404')

# ------------------------------------------------------------------ pages de la DA (V2) : l'accueil de la maquette et cinq pages nouvelles
def da_head(title, desc):
    return '<title>%s</title>\n<meta name="description" content="%s">' % (esc(title), esc(desc))

def promote(sec, sel='h2', cls='t1s'):
    """Le titre de section devient le titre de la page (h1)."""
    h = sec.select_one(sel)
    if h is not None:
        h.name = 'h1'; h['class'] = [c for c in (h.get('class') or []) if c != 't2'] + [cls]
    return h

def mk_links(items, cls='btn line sm'):
    return ''.join('<a class="%s" href="%s">%s %s</a>' % (cls, esc(U(h)), esc(l), ico('arrow')) for l, h in items)

def home_main():
    m = da('main#accueil')
    del m['hidden']; m['id'] = 'contenu'; del m['data-tpl']; addc(m, 'da-home')
    keep = ('#agenda', '#actus', '#couleurs', '#producteurs', '#trouver', '#lettres', '#activites', '#pied')
    # liens dirigés avant la règle générale
    for a in m.select('a.evc'): a['href'] = U('/actualites')
    f = m.select_one('a.feat')
    if f: f['href'] = U('/actualites/bordeaux-claret')
    for a in m.select('a.lk.more'): a['href'] = U('/actualites')
    nh = m.select_one('#actus a.lk')
    if nh: nh['href'] = U('/actualites')
    for a in m.select('.who a[data-vous]'):
        a['href'] = U('/vous-etes#pf-' + a['data-vous'])
    for a in m.select('.fam a.fm'): a['href'] = U('/syndicat/nos-appellations')
    for a in m.select('#cave .btns a'): a['href'] = U('/contact')
    for a in m.select('#trouver .btns a'): a['href'] = U('/contact')
    sl = m.select('#syndicat .slinks a')
    for a, h in zip(sl, ['/syndicat/nos-appellations', '/#lettres', '/contact', '/le-syndicat']): a['href'] = U(h)
    for a in m.select('.capband .lks a'): a['href'] = U('/service-capsules')
    conf = m.select_one('.conf a.lk')
    if conf: conf['href'] = U('/actualites')
    relink(m, keep=keep)
    # ancres de l'accueil : vers les sections de cette page
    for a in m.find_all('a', href=True):
        if a['href'] == U('/#trouver'): a['href'] = '#trouver'
        if a['href'] == U('/#lettres'): a['href'] = '#lettres'
    # les sections qui parlent du contenu du site actuel y mènent
    fb = m.select_one('#couleurs .fine-b')
    if fb is not None:
        fb.insert_after(soup('<div class="btns da-more">%s</div>' % mk_links([('Les cépages', '/cepages'), ('Les millésimes', '/millesimes'), ('Accords mets et vins', '/accords-mets-vins'), ('Nos appellations', '/syndicat/nos-appellations')])).find(True))
    nt = m.select_one('#producteurs .note')
    if nt is not None:
        nt.insert_after(soup('<div class="btns da-more">%s</div>' % mk_links([('Nos vies de vignerons', '/vies-vignerons'), ('Histoire du Syndicat', '/syndicat/histoire')])).find(True))
    an = m.select_one('#agenda .note')
    if an is not None:
        an.insert_before(soup('<div class="btns da-more" style="margin-top:28px">%s</div>' % mk_links([('Toutes les actualités', '/actualites'), ('Découvertes', '/actualites?ft=98&fs='), ('Agenda', '/agenda')])).find(True))
    sy = m.select_one('#syndicat .slinks')
    if sy is not None:
        for lab, sub, h in [('Histoire', 'De 1936 à aujourd’hui', '/syndicat/histoire'), ('Nos partenaires', 'Ils travaillent avec nous', '/syndicat/partenaires')]:
            sy.append(soup('<a href="%s"><span>%s<span>%s</span></span>%s</a>' % (U(h), lab, sub, ico('arrow'))).find(True))
    ok = m.select_one('.nl .ok')
    if ok is not None: ok.append(soup('<span class="mq"> Maquette&nbsp;: rien n’a été envoyé.</span>').find(True))
    return str(m)

def page_wrap(main_inner, cls):
    return '<main id="contenu" class="dap %s">%s</main>' % (cls, main_inner)

def p_syndicat():
    s = da('section#syndicat'); del s['id']; s['id'] = 'syndicat'
    h = promote(s); relink(s, keep=('#adherents',))
    for a, hh in zip(s.select('.slinks a'), ['/syndicat/nos-appellations', '/#lettres', '/contact', '/le-syndicat#adherents']): a['href'] = U(hh)
    sy = s.select_one('.slinks')
    for lab, sub, hh in [('Histoire', 'De 1936 à aujourd’hui', '/syndicat/histoire'), ('Nos partenaires', 'Ils travaillent avec nous', '/syndicat/partenaires'), ('Nos appellations', 'Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux', '/syndicat/nos-appellations')]:
        sy.append(soup('<a href="%s"><span>%s<span>%s</span></span>%s</a>' % (U(hh), lab, sub, ico('arrow'))).find(True))
    s.insert(0, soup('<div class="wrap">%s</div>' % crumb_da('Le Syndicat')).find(True))
    addc(s, 'dap-top')
    pres = da('#producteurs .pres'); conf = da('#producteurs .conf')
    relink(pres); relink(conf, extra={'#agenda': '/actualites'})
    cards = related_cards([('Histoire', '/syndicat/histoire', 'c_inst_planete_bordeaux', 'De 1936 à aujourd’hui'),
                           ('Nos partenaires', '/syndicat/partenaires', 'c_confrerie_22_gaye', 'Ils nous font confiance'),
                           ('Nos appellations', '/syndicat/nos-appellations', 'c_vignoble_01_raisin', '3 AOP, 1 IG, 4 couleurs')], 'Qui sommes-nous', 'Le Syndicat, <span class="hl">en détail</span>')
    cap = da('section#capsules'); relink(cap)
    for a in cap.select('.lks a'): a['href'] = U('/service-capsules')
    main = str(s) + '<section class="sec" style="padding-top:0"><div class="wrap">%s%s</div></section>' % (str(pres), str(conf)) + cards + str(cap)
    return page_wrap(main, 'p-syndicat'), da_head('Le Syndicat · Planète Bordeaux', 'Le Syndicat des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux : ses services, ses adhérents en Gironde, son histoire et ses partenaires.')

def related_cards(items, kick, title):
    cards = ''.join('<a href="%s"><span class="ph"><img src="%s/_da/img/%s" alt=""></span><span class="meta"><span>%s</span></span><h3>%s</h3></a>'
                    % (esc(U(h)), B, IMG_EXT.get(k, k), esc(sub), esc(l)) for l, h, k, sub in items)
    return ('<section class="sec" style="padding-top:0"><div class="wrap"><div class="sh"><div style="display:grid"><span class="kick">%s</span><h2 class="t2">%s</h2></div></div><div class="related">%s</div></div></section>'
            % (esc(kick), title, cards))

def crumb_da(here, mid=None):
    items = ['<a href="%s/">Accueil</a>' % B]
    if mid: items.append('<a href="%s">%s</a>' % (esc(U(mid[1])), esc(mid[0])))
    items.append('<span aria-current="page">%s</span>' % esc(here))
    return '<nav class="crumb" aria-label="Fil d’Ariane">%s</nav>' % '<span aria-hidden="true">/</span>'.join(items)

def p_cave():
    c = da('section#cave'); promote(c)
    relink(c, keep=('#cave-pro',))
    for a in c.select('.btns a'): a['href'] = U('/contact')
    for a in c.select('.cpro a'): a['href'] = U('/le-syndicat')
    c.select_one('.wrap').insert(0, soup(crumb_da('La Cave des Bordeaux')).find(True))
    addc(c, 'dap-top')
    col = da('section#couleurs'); relink(col)
    for a in col.select('a.fm'): a['href'] = U('/syndicat/nos-appellations')
    fb = col.select_one('.fine-b')
    fb.insert_after(soup('<div class="btns da-more">%s</div>' % mk_links([('Les cépages', '/cepages'), ('Accords mets et vins', '/accords-mets-vins'), ('Les millésimes', '/millesimes'), ('Cave des 1001 Châteaux', '/boutique')])).find(True))
    tr = da('section#trouver'); relink(tr)
    for a in tr.select('.btns a'): a['href'] = U('/contact')
    return page_wrap(str(c) + str(col) + str(tr), 'p-cave'), da_head('La Cave des Bordeaux · Planète Bordeaux', 'La Cave des Bordeaux à Beychac-et-Caillau : plus de 500 vins des producteurs au prix du domaine, dégustation gratuite, ateliers et toutes les couleurs des Bordeaux.')

def p_salles():
    m = da('main#salles'); del m['hidden']; del m['data-tpl']; m['id'] = 'contenu'; addc(m, 'dap', 'p-salles')
    cr = m.select_one('.crumb'); cr.replace_with(soup(crumb_da('Location de salles')).find(True))
    relink(m, keep=('#devis', '#espaces', '#materiel'))
    db = m.select_one('#doneBox')
    if db is not None: db.append(soup('<p class="note">Maquette&nbsp;: aucune demande n’est envoyée.</p>').find(True))
    return str(m), da_head('Location de salles · Planète Bordeaux', 'Six espaces à louer au milieu des vignes, de 10 à 250 personnes, à vingt minutes de Bordeaux : réunion, séminaire, réception, mariage. Demande de devis en ligne.')

def p_capsules():
    cap = da('section#capsules')
    h2 = cap.find('h2'); p_ = cap.find('p'); lks = cap.select_one('.lks')
    for a in lks.find_all('a'): a['href'] = U('/contact')
    ni = da('a.ni[href="#capsules"]')
    ni['href'] = U('/actualites'); ni.name = 'a'
    h2.name = 'h1'; h2['class'] = ['t1s']; h2['id'] = 't-cap'
    imgs = []
    for k, alt, lg in [('c_vin_053_packshot', 'Bouteilles habillées, capsules posées', 'Habillage'), ('c_cave_07_cave', 'Des cartons de BIB empilés dans la réserve', 'BIB et cartons'), ('c_inst_batimentplanetebordeaux', 'Le bâtiment de Planète Bordeaux au crépuscule', 'Le comptoir, à Beychac')]:
        imgs.append('<figure><img src="%s/_da/img/%s" alt="%s"><figcaption class="lg">%s</figcaption></figure>' % (B, IMG_EXT.get(k, k), alt, lg))
    hero = ('<section class="shero dap-top"><div class="wrap">%s<div class="grid"><div class="txt"><span class="kick" style="background:var(--jaune);color:var(--ink)">Producteurs de toutes les AOP</span>%s<p class="lead">%s</p>%s'
            '<div class="btns"><a class="btn red" href="%s">Contacter le comptoir %s</a><a class="btn line" href="%s">Vous êtes producteur&#8239;?</a></div></div>'
            '<div class="quin"><figure class="q1">%s</figure><figure class="q2">%s</figure><figure class="q3">%s</figure></div></div></div></section>'
            % (crumb_da('Service capsules'), str(h2), inner(p_), str(lks), U('/contact'), ico('arrow'), U('/vous-etes#pf-producteur'),
               imgs[0][8:-9], imgs[1][8:-9], imgs[2][8:-9]))
    news = '<section class="sec" style="padding-top:0"><div class="wrap"><div class="news-h" style="margin-top:0"><h2 class="t3">À savoir</h2><a class="lk" href="%s">Toutes les actualités %s</a></div><div class="nlist">%s</div></div></section>' % (U('/actualites'), ico('arrow'), str(ni))
    return page_wrap(hero + news, 'p-capsules'), da_head('Service capsules · Planète Bordeaux', 'Capsules, CRD, BIB, pions fiscaux et habillage pour les producteurs de toutes les AOP, à retirer au comptoir de Planète Bordeaux.')

def p_vous():
    m = da('main#vous-etes'); del m['hidden']; del m['data-tpl']; m['id'] = 'contenu'; addc(m, 'dap', 'p-vous')
    m.select_one('.crumb').replace_with(soup(crumb_da('Vous êtes…')).find(True))
    links = {'#cave': '/la-cave-des-bordeaux', '#article': '/actualites', '#salles': '/location-de-salles', '#agenda': '/actualites',
             '#devis': '/location-de-salles#devis', '#couleurs': '/syndicat/nos-appellations', '#trouver': '/contact',
             '#syndicat': '/le-syndicat', '#adherents': '/le-syndicat#adherents', '#capsules': '/service-capsules', '#cave-pro': '/la-cave-des-bordeaux#cave-pro'}
    relink(m, extra=links)
    # chaque profil mène aussi aux rubriques du site actuel qui le concernent
    adds = {'pf-particulier': [('Accords mets et vins', 'Recettes et vins conseillés', '/accords-mets-vins'), ('Nos vies de vignerons', 'Portraits et vidéos', '/vies-vignerons')],
            'pf-pro': [('Actualités et presse', 'Palmarès, concours, communiqués', '/actualites'), ('Nos partenaires', 'Ils travaillent avec nous', '/syndicat/partenaires')],
            'pf-producteur': [('Nos appellations', 'Chiffres, cépages, accords', '/syndicat/nos-appellations'), ('Millésimes', 'Les années, une à une', '/millesimes')]}
    for pid, items in adds.items():
        ul = m.select_one('#%s .ll' % pid)
        for l, sub, h in items:
            ul.append(soup('<li><a href="%s"><span>%s<small>%s</small></span>%s</a></li>' % (U(h), l, sub, ico('arrow'))).find(True))
    return str(m), da_head('Vous êtes… ? · Planète Bordeaux', 'Particulier, professionnel ou producteur : ce que Planète Bordeaux vous propose, et les pages qui vous concernent.')

# ------------------------------------------------------------------ V3 : plus aucun texte inventé dans les pages de la DA
# Les contenus « de maquette » (marqués * : citations, faux événements, carte d'adhérents fictive…) sont retirés ou remplacés
# par les vrais contenus du site (dernières actualités, vies de vignerons, pages de l'espace adhérent).
PD = {p['path']: p for p in PAGES if p['status'] == 200}

def unstar(el):
    """Retire les fragments de maquette signalés par un astérisque (et seulement eux)."""
    for t in list(el.find_all(string=lambda x: x and '*' in x)):
        node = t.parent
        while node is not None and node is not el:
            par = node.parent
            if node.name in ('li', 'small', 'p', 'cite', 'blockquote', 'figure', 'article') or (par is not None and node.name in ('span', 'div') and ('three' in (par.get('class') or []) or par.name == 'figcaption')) \
               or 'n' in (node.get('class') or []) or 'soon' in (node.get('class') or []):
                break
            node = par
        if node is not None and node is not el:
            node.decompose()
    return el

def list_items(path, n=4, skip=0):
    """Les vraies cartes d'une liste du site actuel (titre, lien, image, extrait), dans l'ordre du site."""
    p = PD.get(path)
    if not p: return []
    out = []
    for b in p['blocks']:
        if b['id'] != 'archive': continue
        s = soup(C.rewrite(b['html'], SITE))
        for it in s.select('.item'):
            a = it.select_one('h3 a') or it.select_one('a')
            img = it.select_one('img'); ex = it.select_one('.content p')
            if not a: continue
            out.append(dict(href=a['href'], title=a.get_text(' ', strip=True), src=img['src'] if img else '', alt=img.get('alt', '') if img else '',
                            ex=ex.get_text(' ', strip=True) if ex else ''))
    return out[skip:skip + n]

def pro_title(path):
    p = PD.get(path)
    if not p: return path
    for b in p.get('blocks') or []:
        m = re.search(r'<h1[^>]*>(.*?)</h1>', b['html'], re.S)
        if m: return re.sub(r'\s+', ' ', soup(m.group(1)).get_text(' ')).strip()
    return page_title(p)

def first_img(path):
    p = PD.get(path)
    for b in (p.get('blocks') or []) if p else []:
        if b['id'] in ('informations',): continue
        s = soup(C.rewrite(b['html'], SITE))
        for i in s.select('#right-content img, .content img, img'):
            src = i.get('src') or ''
            if '/wp-content/uploads/' in src: return src
    return ''

def home_main():
    m = da('main#accueil')
    del m['hidden']; m['id'] = 'contenu'; del m['data-tpl']; addc(m, 'da-home')
    keep = ('#agenda', '#actus', '#couleurs', '#producteurs', '#trouver', '#lettres', '#activites', '#pied')
    for a in m.select('.who a[data-vous]'):
        a['href'] = U('/pro') if a['data-vous'] == 'producteur' else U('/vous-etes#pf-' + a['data-vous'])
    for a in m.select('.fam a.fm'): a['href'] = U('/syndicat/nos-appellations')
    for a in m.select('#cave .btns a'): a['href'] = U('/contact')
    for a in m.select('#trouver .btns a'): a['href'] = U('/contact')
    # « 1 lieu, 4 activités » : le Syndicat et les capsules mènent à l'espace adhérent
    for a in m.select('.ac.a-syn a'): a['href'] = U('/pro/syndicat/presentation')
    for a in m.select('.ac.a-cap a'): a['href'] = U('/pro/services/service-capsules')
    # agenda et actualités : les vraies dernières actualités du site (titres, images, extraits, liens)
    news = list_items('/actualites', 7)
    ag = m.select_one('#agenda')
    if ag is not None and news:
        rail = ag.select_one('.agrail')
        rail.clear()
        for it in news[:3]:
            rail.append(soup('<a class="evc" href="%s"><span class="ph"><img src="%s" alt="%s"></span><span class="tgs"><span class="tg">Actualité</span></span><span><strong>%s</strong><em>%s</em></span></a>'
                             % (esc(it['href']), esc(it['src']), esc(it['alt']), esc(it['title']), esc(it['ex'][:180] + ('…' if len(it['ex']) > 180 else '')))).find(True))
        f = ag.select_one('a.feat')
        if f is not None and len(news) > 3:
            it = news[3]
            f.replace_with(soup('<a class="feat" href="%s"><div class="ph"><img src="%s" alt="%s"></div><div class="meta"><span class="tg">Actualité</span></div><h3>%s</h3><p class="ch">%s</p></a>'
                                % (esc(it['href']), esc(it['src']), esc(it['alt']), esc(it['title']), esc(it['ex'][:220] + ('…' if len(it['ex']) > 220 else '')))).find(True))
        nl = ag.select_one('.nlist')
        if nl is not None:
            nl.clear()
            for it in news[4:7]:
                nl.append(soup('<a class="ni" href="%s"><span class="ph"><img src="%s" alt="%s"></span><span><span class="meta"><span class="tg">Actualité</span></span><strong>%s</strong></span></a>'
                               % (esc(it['href']), esc(it['src']), esc(it['alt']), esc(it['title']))).find(True))
        for n in ag.select('p.note'): n.decompose()
        for a in ag.select('a.lk'): a['href'] = U('/actualites')
        ag.select_one('.news').insert_after(soup('<div class="btns da-more" style="margin-top:28px">%s</div>' % mk_links([('Toutes les actualités', '/actualites'), ('Découvertes', '/actualites?ft=98&fs='), ('Agenda', '/agenda'), ('Actualités de l’espace adhérent', '/pro/news-pro')])).find(True))
    # ceux qui font nos vins : les vrais portraits de « Nos vies de vignerons »
    pr = m.select_one('#producteurs')
    vg = list_items('/vies-vignerons', 4)
    if pr is not None and vg:
        g = pr.select_one('.vgs'); g.clear()
        for it in vg:
            m_ = DIM_RX.search(it['src']); ar = ' style="aspect-ratio:%s/%s!important"' % m_.groups() if m_ else ''
            g.append(soup('<article class="vgc"><a class="ph" href="%s"%s><img src="%s" alt="%s"></a><h3><a href="%s">%s</a></h3><p class="ap">%s</p></article>'
                          % (esc(it['href']), ar, esc(it['src']), esc(it['alt']), esc(it['href']), esc(it['title']), esc(it['ex'][:140] + ('…' if len(it['ex']) > 140 else '')))).find(True))
        for n in pr.select('p.note'): n.decompose()
        g.insert_after(soup('<div class="btns da-more">%s</div>' % mk_links([('Nos vies de vignerons', '/vies-vignerons'), ('Histoire du Syndicat', '/syndicat/histoire')])).find(True))
        # le président : nom et rôle réels, sans citation inventée
        pres = pr.select_one('.pres')
        if pres is not None:
            bq = pres.find('blockquote')
            if bq: bq.decompose()
            k = pres.select_one('.kick')
            if k: k.contents[-1].replace_with('Le président')
            ct = pres.find('cite')
            if ct:
                for t in ct.find_all(string=lambda x: x and 'maquette' in x): t.replace_with(t.replace(' · propos de maquette*', ''))
            for a in pres.select('a'): a['href'] = U('/pro/syndicat/presentation')
        conf = pr.select_one('.conf')
        if conf is not None:
            for a in conf.select('a.lk'): a['href'] = U('/30-ans-de-lordre-des-vignerons-des-bordeaux-et-bordeaux-superieur')
    # le Syndicat : les vraies pages de l'espace adhérent, à la place des services et de la carte d'adhérents de maquette
    sy = m.select_one('#syndicat')
    if sy is not None:
        sl = sy.select_one('.slinks'); sl.clear()
        for h in ['/pro/syndicat/presentation/historique', '/pro/syndicat/presentation/roles-missions', '/pro/syndicat/services/les-services',
                  '/pro/syndicat/delegues-cantonaux', '/pro/syndicat/chiffres-cles', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026']:
            sl.append(soup('<a href="%s"><span>%s</span>%s</a>' % (U(h), esc(pro_title(h)), ico('arrow'))).find(True))
        bot = sy.select_one('.bot')
        if bot: bot.replace_with(soup('<div class="btns" style="margin-top:22px"><a class="btn red" href="%s">Espace adhérent %s</a></div>' % (U('/pro'), ico('arrow'))).find(True))
        adh = sy.select_one('#adherents')
        if adh is not None: adh.replace_with(soup(pro_services_cards()).find(True))
    cap = m.select_one('#capsules')
    if cap is not None:
        lks = cap.select('.lks a')
        for a, (h, lab) in zip(lks, [('/pro/services/service-capsules/gammes-tarifs', 'Catalogue'), ('/pro/services/service-capsules/horaires', 'Magasin')]):
            a['href'] = U(h); a.contents[0].replace_with(lab + ' ')
    relink(m, keep=keep)
    unstar(m)
    for a in m.find_all('a', href=True):
        if a['href'] == U('/#trouver'): a['href'] = '#trouver'
        if a['href'] == U('/#lettres'): a['href'] = '#lettres'
    fb = m.select_one('#couleurs .fine-b')
    if fb is not None:
        fb.insert_after(soup('<div class="btns da-more">%s</div>' % mk_links([('Les cépages', '/cepages'), ('Les millésimes', '/millesimes'), ('Accords mets et vins', '/accords-mets-vins'), ('Nos appellations', '/syndicat/nos-appellations')])).find(True))
    ok = m.select_one('.nl .ok')
    if ok is not None: ok.append(soup('<span class="mq"> Maquette&nbsp;: rien n’a été envoyé.</span>').find(True))
    return str(m)

def pro_services_cards():
    """Les quatre services de l'accueil pro actuel (vrais titres, vraies images), en cartes DA."""
    p = PD.get('/pro')
    cards = ''
    if p:
        for b in p['blocks']:
            if b['id'] != 'front-services': continue
            s = soup(C.rewrite(b['html'], SITE))
            for k, sv in enumerate(s.select('.service')):
                a = sv.select_one('a.title')
                key = ['c_vin_053_packshot', 'c_vin_010_cuve', 'c_vignoble_06_raisin', 'c_vin_09_cuve'][k % 4]
                cards += '<a href="%s"><span class="ph"><img src="%s" alt=""></span><h3>%s</h3></a>' % (esc(a['href']), IM(key), esc(a.get_text(strip=True)))
    return '<div id="adherents" class="psv"><div class="adh-h"><h3>Services à l’adhérent</h3></div><div class="related psv-g">%s</div></div>' % cards

def p_syndicat():
    """Page de transition : uniquement des renvois vers les vraies pages (titres réels), sans texte inventé."""
    groups = [('Votre syndicat', ['/pro/syndicat/presentation/historique', '/pro/syndicat/presentation/roles-missions', '/pro/syndicat/services/les-services',
                                  '/pro/syndicat/services/organigramme', '/pro/syndicat/delegues-cantonaux', '/pro/syndicat/chiffres-cles']),
              ('Services à l’adhérent', ['/pro/services/service-capsules/actualite', '/pro/services/reglement-et-formulaires/reglement-et-formulaires',
                                         '/pro/services/gdon/presentation', '/pro/services/boite-a-outils/vos-outils', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026', '/pro/contact']),
              ('Qui sommes-nous', ['/syndicat/histoire', '/syndicat/nos-appellations', '/syndicat/partenaires'])]
    secs = ''
    fallback = ['c_inst_batimentplanetebordeaux', 'c_vignoble_brouillard_paysage_13_favoreat', 'c_inst_president_3', 'c_vigneron_03_vigneron', 'c_vignoble_recolte_main_12_favoreat',
                'c_vigneron_tournier26_08', 'c_vin_053_packshot', 'c_vin_010_cuve', 'c_vignoble_06_raisin', 'c_vin_09_cuve', 'c_vignoble_04_raisin', 'c_salle_01_voile', 'c_inst_planete_bordeaux', 'c_vignoble_02_raisin', 'c_confrerie_22_gaye']
    for k, (lab, paths) in enumerate(groups):
        cards = ''
        for j, h in enumerate(paths):
            src = IM(fallback[(j + 2 * k) % len(fallback)])
            cards += '<a href="%s"><span class="ph"><img src="%s" alt=""></span><h3>%s</h3></a>' % (esc(U(h)), esc(src), esc(pro_title(h)))
        secs += '<section class="sec" style="padding-top:%s"><div class="wrap"><div class="sh"><h2 class="t2">%s</h2></div><div class="related rel3">%s</div></div></section>' % ('0' if k else '0', esc(lab), cards)
    head = ('<section class="shero dap-top" style="padding-bottom:clamp(28px,4vw,48px)"><div class="wrap">%s<h1 class="t1s" style="margin-top:18px">Le <span class="hl">Syndicat</span></h1>'
            '<div class="btns" style="margin-top:22px"><a class="btn red" href="%s">Espace adhérent %s</a><a class="btn line" href="%s">%s</a></div></div></section>'
            % (crumb_da('Le Syndicat'), U('/pro'), ico('arrow'), U('/pro/contact'), esc(pro_title('/pro/contact'))))
    return page_wrap(head + secs, 'p-syndicat'), da_head('Le Syndicat · Planète Bordeaux', 'Le Syndicat des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux : historique, rôles et missions, services, délégués, chiffres-clés et espace adhérent.')

def p_cave():
    c = da('section#cave'); promote(c)
    relink(c, keep=('#cave-pro',))
    for a in c.select('.btns a'): a['href'] = U('/contact')
    for a in c.select('.cpro a'): a['href'] = U('/pro')
    c.select_one('.wrap').insert(0, soup(crumb_da('La Cave des Bordeaux')).find(True))
    addc(c, 'dap-top')
    col = da('section#couleurs'); relink(col)
    for a in col.select('a.fm'): a['href'] = U('/syndicat/nos-appellations')
    fb = col.select_one('.fine-b')
    fb.insert_after(soup('<div class="btns da-more">%s</div>' % mk_links([('Les cépages', '/cepages'), ('Accords mets et vins', '/accords-mets-vins'), ('Les millésimes', '/millesimes'), ('Cave des 1001 Châteaux', '/boutique')])).find(True))
    tr = da('section#trouver'); relink(tr)
    for a in tr.select('.btns a'): a['href'] = U('/contact')
    for x in (c, col, tr): unstar(x)
    return page_wrap(str(c) + str(col) + str(tr), 'p-cave'), da_head('La Cave des Bordeaux · Planète Bordeaux', 'La Cave des Bordeaux à Beychac-et-Caillau : plus de 500 vins des producteurs au prix du domaine, dégustation gratuite, ateliers et toutes les couleurs des Bordeaux.')

def p_vous():
    m = da('main#vous-etes'); del m['hidden']; del m['data-tpl']; m['id'] = 'contenu'; addc(m, 'dap', 'p-vous')
    m.select_one('.crumb').replace_with(soup(crumb_da('Vous êtes…')).find(True))
    links = {'#cave': '/la-cave-des-bordeaux', '#article': '/actualites', '#salles': '/location-de-salles', '#agenda': '/actualites',
             '#devis': '/location-de-salles#devis', '#couleurs': '/syndicat/nos-appellations', '#trouver': '/contact',
             '#syndicat': '/pro/syndicat/services/les-services', '#adherents': '/pro/syndicat/delegues-cantonaux', '#capsules': '/pro/services/service-capsules', '#cave-pro': '/la-cave-des-bordeaux#cave-pro'}
    relink(m, extra=links)
    # le profil producteur ouvre l'espace adhérent ; les sous-titres inventés sont retirés
    for li in m.select('#pf-producteur .ll li'):
        a = li.find('a'); sm = a.find('small') if a else None
        if a and '#adherents' in str(a) or (a and a['href'] == U('/pro/syndicat/delegues-cantonaux')):
            sp = a.find('span')
            if sp: sp.contents[0].replace_with(pro_title('/pro/syndicat/delegues-cantonaux'))
            if sm: sm.decompose()
    adds = {'pf-particulier': [('Accords mets et vins', '/accords-mets-vins'), ('Nos vies de vignerons', '/vies-vignerons')],
            'pf-pro': [('Actualités', '/actualites'), ('Nos partenaires', '/syndicat/partenaires')],
            'pf-producteur': [('Espace adhérent', '/pro'), ('L’Info des Bordeaux 2026', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026'), ('Règlements et formulaires', '/pro/services/reglement-et-formulaires/reglement-et-formulaires')]}
    for pid, items in adds.items():
        ul = m.select_one('#%s .ll' % pid)
        for l, h in items:
            li = soup('<li><a href="%s"><span>%s</span>%s</a></li>' % (U(h), esc(l), ico('arrow'))).find(True)
            if h == '/pro': ul.insert(0, li)
            else: ul.append(li)
    unstar(m)
    return str(m), da_head('Vous êtes… ? · Planète Bordeaux', 'Particulier, professionnel ou producteur : ce que Planète Bordeaux vous propose, et les pages qui vous concernent.')

def p_salles():
    m = da('main#salles'); del m['hidden']; del m['data-tpl']; m['id'] = 'contenu'; addc(m, 'dap', 'p-salles')
    cr = m.select_one('.crumb'); cr.replace_with(soup(crumb_da('Location de salles')).find(True))
    relink(m, keep=('#devis', '#espaces', '#materiel'))
    db = m.select_one('#doneBox')
    if db is not None: db.append(soup('<p class="note">Maquette&nbsp;: aucune demande n’est envoyée.</p>').find(True))
    return str(m), da_head('Location de salles · Planète Bordeaux', 'Six espaces à louer au milieu des vignes, de 10 à 250 personnes, à vingt minutes de Bordeaux : réunion, séminaire, réception, mariage. Demande de devis en ligne.')


TPL_LBL = [('accueil', 'Accueil'), ('contact', 'Contact'), ('liste', 'Rubriques et listes'), ('actualite', 'Actualités'), ('evenement', 'Agenda'), ('recette', 'Accords mets et vins'),
           ('cepage', 'Cépages'), ('vigneron', 'Vies de vignerons'), ('millesimes', 'Millésimes'), ('lexique', 'Lexique'), ('page-titre', 'Pages du Syndicat et pages légales'),
           ('page-art', 'Nos appellations'), ('concours', 'Concours'), ('page', 'Autres pages'), ('auteur', 'Auteurs'), ('email', 'Lettres d’information (archives)')]

def email_label(p):
    m = re.search(r'<h[1-3][^>]*>(.*?)</h[1-3]>', p.get('body_html') or '', re.S)
    t = re.sub(r'\s+', ' ', soup(m.group(1)).get_text(' ')).strip() if m else ''
    if len(t) < 6:
        t = p['path'].strip('/').replace('-', ' ')
        t = t[:1].upper() + t[1:]
    return t

def p_toutes():
    """Plan complet de la maquette : chaque page du site actuel, rangée par rubrique (aucune page orpheline)."""
    groups = []
    for site, tpl, lab in [('www', t, l) for t, l in TPL_LBL] + [('pro', t, 'Espace adhérent · ' + l) for t, l in TPL_LBL]:
        items = [p for p in PAGES if p['status'] == 200 and p['tpl'] == tpl and p.get('site', 'www') == site]
        if not items: continue
        lis = ''.join('<li><a href="%s">%s</a>%s</li>' % (esc(B + (p['path'] if p['path'] != '/' else '/')), esc(email_label(p) if tpl == 'email' else ({'/': 'Accueil (maquette DA 46)', '/en': 'Home (English)', '/pro': 'Accueil de l’espace adhérent', '/pro/en': 'Members’ area (English)'}.get(p['path']) or page_title(p))),
                      ' <span class="lg-en">EN</span>' if p['lang'] == 'en' else '') for p in items)
        op = ' open' if len(items) <= 40 else ''
        groups.append('<details class="tp-g"%s><summary><b>%s</b><span>%d</span></summary><ul>%s</ul></details>' % (op, esc(lab), len(items), lis))
    da_l = ''.join('<li><a href="%s">%s</a></li>' % (U(h), esc(t)) for h, t, fn in DA_PAGES if h != '/toutes-les-pages')
    main = ('<section class="sec dap-top"><div class="wrap">%s<div class="sh"><div style="display:grid"><span class="kick red">Plan de la maquette</span><h1 class="t1s">Toutes <span class="hl">les pages</span></h1></div>'
            '<p class="rt">Les pages de la nouvelle maquette, puis les %d pages du site actuel, rangées par rubrique.</p></div>'
            '<details class="tp-g" open><summary><b>Pages de la maquette DA 46</b><span>%d</span></summary><ul><li><a href="%s/">Accueil</a></li>%s</ul></details>%s</div></section>'
            % (crumb_da('Toutes les pages'), sum(1 for p in PAGES if p['status'] == 200), len(DA_PAGES), B, da_l, ''.join(groups)))
    return page_wrap(main, 'p-toutes'), da_head('Toutes les pages · Planète Bordeaux', 'Le plan complet de la maquette : toutes les pages du site, rangées par rubrique.')

DA_PAGES = [('/le-syndicat', 'Le Syndicat', p_syndicat), ('/la-cave-des-bordeaux', 'La Cave des Bordeaux', p_cave), ('/location-de-salles', 'Location de salles', p_salles),
            ('/vous-etes', 'Vous êtes… ?', p_vous), ('/toutes-les-pages', 'Toutes les pages', p_toutes)]
# pages de la V2 retirées : redirigées vers la vraie page
DA_REDIRECTS = {'/service-capsules': '/pro/services/service-capsules'}

def write_da_pages():
    rf = os.path.join(OUT, '_redirects.json')
    red = json.load(open(rf)) if os.path.exists(rf) else {}
    for k, v in DA_REDIRECTS.items(): red[k] = {'status': 301, 'to': v}
    json.dump(red, open(rf, 'w'), ensure_ascii=False, indent=0)
    for path, title, fn in DA_PAGES:
        main, head = fn()
        p = {'path': path, 'lang': 'fr', 'head': {'html_lang': 'fr'}, 'en_path': '/en' + path}
        C.write(SITE, path, shell(p, main, 'da', 'fr', head=head))
        # version anglaise : mêmes blocs, textes traduits (traductions_en/)
        pe = {'path': '/en' + path, 'lang': 'en', 'head': {'html_lang': 'en-GB', 'alternates': [{'hreflang': 'fr', 'href': C.LIVE + path}, {'hreflang': 'en', 'href': C.LIVE + '/en' + path}]}}
        C.write(SITE, '/en' + path, shell(pe, T.traduire_html(main, D_EN), 'da', 'en', head=T.traduire_head(head, D_EN)))

def home_page(p):
    return shell(p, home_main(), 'accueil', 'fr', extra_cls='t-da')


# ------------------------------------------------------------------ V4 : l'espace adhérent (/pro) dans la DA
# Textes, titres, liens et head iso ; les images sont libres sur /pro : les bannières WordPress cèdent la place aux photos
# du client (Loi Evin : ni trinquage, ni verre levé, ni bouchon qui saute).
def IM(k):
    return '%s/_da/img/%s' % (B, IMG_EXT.get(k, k + '.webp'))

PRO_PH = [  # préfixe d'adresse -> photos de la DA (la première est la grande)
    ('/pro/syndicat/chiffres-cles', ['c_vignoble_brouillard_paysage_13_favoreat', 'c_vignoble_recolte_main_12_favoreat']),
    ('/pro/syndicat/delegues-cantonaux', ['c_vigneron_03_vigneron', 'c_vigneron_tournier26_08']),
    ('/pro/syndicat/services/organigramme', ['c_inst_president_3', 'c_inst_batimentplanetebordeaux']),
    ('/pro/syndicat/services', ['c_inst_planete_bordeaux', 'c_salle_01_voile']),
    ('/pro/syndicat', ['c_inst_batimentplanetebordeaux', 'c_vignoble_brouillard_crepuscule_01_favoreat']),
    ('/pro/services/service-capsules', ['c_vin_053_packshot', 'c_cave_07_cave']),
    ('/pro/en/services/service-capsules', ['c_vin_053_packshot', 'c_cave_07_cave']),
    ('/pro/services/reglement', ['c_vin_010_cuve', 'c_vin_09_cuve']),
    ('/pro/en/services/reglement', ['c_vin_010_cuve', 'c_vin_09_cuve']),
    ('/pro/services/gdon', ['c_vignoble_06_raisin', 'c_vignoble_011_raisin']),
    ('/pro/en/services/gdon', ['c_vignoble_06_raisin', 'c_vignoble_011_raisin']),
    ('/pro/services/boite-a-outils', ['c_vin_09_cuve', 'c_cave_05_cave']),
    ('/pro/en/services/boite-a-outils', ['c_vin_09_cuve', 'c_cave_05_cave']),
    ('/pro/actus/bordeaux-info', ['c_vignoble_04_raisin', 'c_vignoble_02_raisin']),
    ('/pro/contact', ['c_salle_01_voile', 'c_inst_planete_bordeaux']),
    ('/pro', ['c_vignoble_brouillard_crepuscule_01_favoreat', 'c_vignoble_01_raisin']),
]
def pro_photos(path):
    for pre, ks in PRO_PH:
        if path == pre or path.startswith(pre): return ks
    return ['c_vignoble_brouillard_crepuscule_01_favoreat', 'c_vignoble_01_raisin']

def pro_section(path):
    """Rubrique du menu pro actuel qui contient la page (libellé exact), pour l'étiquette au-dessus du titre."""
    best = None
    for it in CHROME['pro']['menu']:
        for x in [it] + (it.get('children') or []):
            h = C.rewrite(x['href'], SITE)[len(B):]
            base_ = '/'.join(h.split('/')[:4])
            if base_ and len(base_) > 4 and path.startswith(base_.rstrip('/')):
                if best is None or len(base_) > best[0]: best = (len(base_), it['label'], C.rewrite(it['href'], SITE))
    return (best[1], best[2]) if best else ('Espace adhérent', U('/pro'))

def pro_hero(p, lang, title_html, lead_html, photos=None, small=False):
    ks = photos or pro_photos(p['path'])
    lab, href = pro_section(p['path'])
    ph = ('<div class="ph-ph"><figure class="pq1"><img src="%s" alt=""></figure><figure class="pq2"><img src="%s" alt=""></figure></div>' % (IM(ks[0]), IM(ks[1]))) if not small else ''
    return ('<section class="phero%s"><div class="wrap">%s<div class="ph-g"><div class="ph-t"><a class="kick" href="%s"><i style="--c:var(--creme)"></i>%s</a>'
            '<div class="ph-iso" data-iso>%s%s</div></div>%s</div></div></section>'
            % (' small' if small else '', crumb(p, lang), esc(href), esc(lab), title_html, lead_html, ph))

DOC_RX = re.compile(r'\.(pdf|xlsx?|docx?|pptx?|zip|odt|ods|csv)(\?|$)', re.I)

def group_runs(root, pred, cls):
    """Enveloppe chaque suite d'éléments frères qui vérifient pred dans un div.cls (structure seulement)."""
    for parent in {id(e.parent): e.parent for e in root.find_all(pred)}.values():
        run = []
        kids = [k for k in parent.children if isinstance(k, Tag) or (isinstance(k, NavigableString) and k.strip())]
        groups = []
        for k in kids:
            if isinstance(k, Tag) and pred(k): run.append(k)
            else:
                if run: groups.append(run); run = []
        if run: groups.append(run)
        for g in groups:
            w = mk('div', cls); g[0].insert_before(w)
            for e in g: w.append(e.extract())

def pro_enhance(rc):
    """Mise en forme DA du texte des pages pro (aucun mot ajouté ni retiré)."""
    # bannière WordPress en tête (image libre sur /pro) : retirée
    for el in list(rc.find_all(True, recursive=False)):
        if el.name in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'): break
        ims = [el] if el.name == 'img' else (el.find_all('img') if ('figp' in (el.get('class') or []) or 'figf' in (el.get('class') or [])) else [])
        if ims and all('thumb' in (i.get('class') or []) for i in ims) and not el.get_text(strip=True): el.decompose()
    # chiffres-clés : grandes valeurs en tuiles, pictos retirés
    for f in rc.select('.figure'):
        addc(f, 'kfig')
        for th in f.select('.thumb'): th.decompose()
    group_runs(rc, lambda t: t.name == 'div' and 'kfig' in (t.get('class') or []), 'kfigs')
    # services du syndicat, rôles et missions : fiches
    for b in rc.select('.block'):
        addc(b, 'pcard')
    # membres du bureau : portraits en cartes
    group_runs(rc, lambda t: t.name == 'div' and 'member' in (t.get('class') or []), 'members')
    # L'Info des Bordeaux : les lettres en cartes
    for iss in rc.select('.issue'):
        for im in iss.find_all('img'): im.decompose()
        iss.insert(0, soup('<span class="pb-q" aria-hidden="true"><i></i><i></i><i></i><i></i></span>').find(True))
        for a in iss.select('a.download'): addc(a, 'btn', 'line', 'sm')
    group_runs(rc, lambda t: t.name == 'div' and 'issue' in (t.get('class') or []), 'issues')
    # listes de documents (PDF, tableurs) : lignes avec pastille de format
    for ul in rc.find_all(['ul', 'ol']):
        if any(DOC_RX.search(a.get('href', '')) for a in ul.find_all('a', href=True)): addc(ul, 'docs')
    for a in rc.find_all('a', href=True):
        m = DOC_RX.search(a['href'])
        if m: a['data-fmt'] = m.group(1).upper()[:4]; addc(a, 'doc')
    for a in rc.select('a.download'):
        if 'btn' not in (a.get('class') or []): addc(a, 'btn', 'line', 'sm')
    return rc

def tpl_pro_page(p, lang, bl):
    sc = by_id(bl, 'single-content')
    if sc is None: return generic(p, lang, bl)
    clean(sc)
    rc = sc.select_one('#right-content, #right-content-jeu, #right-content-ambassadeurs')
    h1 = rc.find('h1') if rc is not None else None
    ex = rc.select_one('.excerpt') if rc is not None else None
    title = ''
    lead = ''
    if h1 is not None and not h1.find_previous(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
        h1 = h1.extract(); h1['class'] = ['t1s']; title_fx(h1, 6); title = str(h1)
        if ex is not None and not ex.find_previous(['h2', 'h3', 'h4', 'h5', 'h6']):
            ex = ex.extract(); ex['class'] = ['lead']; lead = str(ex)
    if rc is not None: pro_enhance(rc)
    hero = pro_hero(p, lang, title, lead) if title else '<div class="wrap">%s</div>' % crumb(p, lang)
    body = left_page(sc, lang, ' pg-pro')
    return '<main id="contenu" class="page pro-page">%s%s</main>' % (hero, body)

def pro_news(n=3):
    return list_items('/pro/news-pro', n)

def pro_issues(n=4):
    """Les dernières lettres « L'Info des Bordeaux » (numéro, date, lien réels)."""
    out = []
    for y in ('2026', '2025'):
        p = PD.get('/pro/actus/bordeaux-info/linfo-des-bordeaux-%s' % y)
        if not p: continue
        for b in p['blocks']:
            s = soup(C.rewrite(b['html'], SITE))
            for iss in s.select('.issue'):
                h = iss.find('h3'); a = iss.find('a', href=True)
                if h and a: out.append((h.get_text(' ', strip=True), a['href'], y))
    return out[:n]

ISSUE_OF = {}
def issue_index():
    """Lettre -> (numéro et date, page de l'année) d'après les pages « L'Info des Bordeaux »."""
    if ISSUE_OF: return ISSUE_OF
    for p in PAGES:
        if p['status'] != 200 or not p['path'].startswith('/pro/actus/bordeaux-info/'): continue
        for b in p['blocks']:
            s = soup(C.rewrite(b['html'], SITE))
            for iss in s.select('.issue'):
                h = iss.find('h3'); a = iss.find('a', href=True)
                if h and a:
                    ISSUE_OF.setdefault(a['href'][len(B):], (h.get_text(' ', strip=True), B + p['path'], pro_title(p['path'])))
    return ISSUE_OF

def tpl_pro_home(p, lang, bl):
    ui = UI[lang]
    fs = by_id(bl, 'front-slider'); fsv = by_id(bl, 'front-services')
    parts = []
    hero = ('<section class="phome"><div class="wrap ph-g"><div class="ph-t"><span class="kick red"><i style="--c:#fff"></i>Planète Bordeaux</span>'
            '<p class="t1 phome-t">Espace <span class="hl">adhérent</span></p>'
            '<div class="btns"><a class="btn red" href="%s">%s %s</a><a class="btn line" href="%s">%s</a></div></div>'
            '<div class="ph-ph phome-ph"><figure class="pq1"><img src="%s" alt=""></figure><figure class="pq2"><img src="%s" alt=""></figure><figure class="pq3"><img src="%s" alt=""></figure></div></div></section>'
            % (U('/pro/syndicat/presentation'), esc(CHROME['pro']['menu'][0]['label']), ico('arrow'), U('/pro/contact'), esc(CHROME['pro']['menu'][-1]['label']),
               IM('c_vignoble_brouillard_crepuscule_01_favoreat'), IM('c_inst_batimentplanetebordeaux'), IM('c_vignoble_recolte_main_12_favoreat')))
    parts.append(hero)
    # blocs vides sur le site actuel (accueil pro anglais) : gardés dans le HTML, sans cadre vide à l'écran
    def empty_block(b):
        clean(b)
        for im in b.find_all('img'): im.decompose()
        return '<div class="blk-empty" data-iso hidden>%s</div>' % inner(b)
    if fs is not None and not fs.get_text(strip=True):
        parts.append(empty_block(fs)); fs = None
    empty_fsv = ''
    if fsv is not None and not fsv.get_text(strip=True):
        empty_fsv = empty_block(fsv); fsv = None
    if fs is not None:
        clean(fs)
        items = fs.select('.carousel-inner .item'); tabs = fs.select('.carousel-menu a')
        pe = fs.select_one('#push-event')
        ph = ['c_vignoble_brouillard_paysage_13_favoreat', 'c_vin_tournier26_32', 'c_inst_president_3']
        cards = ''
        for k, it in enumerate(items):
            a = it.find('a')
            if a is not None:
                for im in a.find_all('img'): im.decompose()
                a.append(soup('<img src="%s" alt="">' % IM(ph[k % 3])).find(True)); a['class'] = ['une-ph']
            tab = tabs[k] if k < len(tabs) else None
            if tab is not None:
                tab = tab.extract(); tab['class'] = ['une-t']; tab['data-to'] = a['href'] if a is not None else ''
            cards += '<article class="une-c">%s%s</article>' % (str(a) if a is not None else '', str(tab) if tab is not None else '')
        rest_tabs = ''.join(str(t.extract()) for t in fs.select('.carousel-menu a'))
        push = ''
        if pe is not None:
            th = pe.select_one('.thumb'); ct = pe.select_one('.content')
            h2 = ct.find('h2') if ct else None
            if h2: addc(h2, 't2')
            for a in (ct.find_all('a') if ct else []): addc(a, 'btn', 'red')
            push = '<div class="pkit"><div class="pk-ph">%s</div><div class="pk-c">%s</div></div>' % (inner(th) if th else '', inner(ct) if ct else '')
        parts.append('<section class="sec une" data-iso><div class="wrap"><div class="une-g">%s</div>%s%s</div></section>' % (cards, rest_tabs, push))
    # accès rapides : le menu pro actuel, libellés exacts (hors contenu)
    quick = []
    for it in CHROME['pro']['menu']:
        for x in (it.get('children') or [it]):
            quick.append('<a href="%s"><span><small>%s</small>%s</span>%s</a>' % (esc(C.rewrite(x['href'], SITE)), esc(it['label']), esc(x['label']), ico('arrow')))
    parts.append('<section class="sec pquick"><div class="wrap"><div class="sh"><div style="display:grid"><span class="kick">Accès rapides</span><p class="t2 pq-t">Tout votre <span class="hl">espace</span></p></div></div><div class="qgrid">%s</div></div></section>' % ''.join(quick))
    if fsv is not None:
        clean(fsv)
        h2 = fsv.find('h2')
        if h2 is not None: addc(h2, 't2'); hl_tail(h2, 1)
        svk = ['c_vin_053_packshot', 'c_vin_010_cuve', 'c_vignoble_06_raisin', 'c_vin_09_cuve']
        svcs = fsv.select('.service')
        for k, sv in enumerate(svcs):
            addc(sv, 'svc', 'svc-%d' % (k % 4 + 1))
            for im in sv.select('img'): im.replace_with(soup('<img src="%s" alt="">' % IM(svk[k % 4])).find(True))
        grid = mk('div', 'svcs')
        for sv in svcs: grid.append(sv.extract())
        fc = fsv.select_one('#front-contact')
        if fc is not None:
            fc = fc.extract(); addc(fc, 'prat', 'fcontact')
            for a in fc.select('a.contact'): addc(a, 'btn', 'red')
        if h2 is not None: h2 = h2.extract()
        unwrap_shells(fsv)
        rest = inner(fsv) if (fsv.get_text(strip=True) or fsv.find(['img', 'a'])) else ''
        parts.append('<section class="sec psrv" data-iso><div class="wrap"><div class="sh">%s</div><div class="ps-g">%s%s</div>%s</div></section>'
                     % (str(h2) if h2 is not None else '', str(grid), str(fc) if fc is not None else '', rest))
    # actualités pro et dernières lettres (vrais titres, vrais liens ; hors contenu)
    nw = pro_news(3)
    if nw:
        cards = ''.join('<a href="%s"><span class="ph"><img src="%s" alt="%s"></span><span class="meta"><span class="tg">Actualité pro</span></span><h3>%s</h3></a>'
                        % (esc(it['href']), esc(it['src']), esc(it['alt']), esc(it['title'])) for it in nw)
        parts.append('<section class="sec pnews" style="padding-top:0"><div class="wrap"><div class="news-h"><p class="t3">Les actualités de l’espace adhérent</p><a class="lk" href="%s">%s %s</a></div><div class="related">%s</div></div></section>'
                     % (U('/pro/news-pro'), 'Toutes les actualités', ico('arrow'), cards))
    iss = pro_issues(4)
    if iss:
        lis = ''.join('<a class="iss-row" href="%s"><span class="pb-q" aria-hidden="true"><i></i><i></i><i></i><i></i></span><span><small>L’Info des Bordeaux</small><b>%s</b></span>%s</a>' % (esc(h), esc(t), ico('arrow')) for t, h, y in iss)
        parts.append('<section class="pidb"><div class="wrap pidb-g"><div><span class="kick" style="background:var(--jaune);color:var(--ink)">Chaque semaine</span><p class="t2">L’Info <span class="hl">des Bordeaux</span></p><a class="lk" href="%s">Toutes les lettres %s</a></div><div class="iss-list">%s</div></div></section>'
                     % (U('/pro/actus/bordeaux-info/linfo-des-bordeaux-2026'), ico('arrow'), lis))
    return '<main id="contenu" class="home pro-home">%s%s</main>' % (''.join(parts), empty_fsv)

def tpl_pro_contact(p, lang, bl):
    ct = None
    for i, c, s_, r in bl:
        if i == 'contact': ct = r
    USED.add('contact')
    if ct is None: return tpl_contact(p, lang, bl)
    clean(ct)
    h1 = ct.find('h1')
    title = ''
    if h1 is not None:
        h1 = h1.extract(); h1['class'] = ['t1s']; title = str(h1)
    cont = ct.select_one('.content'); frm = ct.select_one('.form')
    if cont is not None: addc(cont, 'prose', 'ct-txt', 'pct')
    if frm is not None: addc(frm, 'ct-form')
    for f in ct.find_all('form'): f['data-maquette'] = ''; f['novalidate'] = ''
    for d in ct.select('.contact-phone'): addc(d, 'pphone')
    for d in ct.select('.contact-address'): addc(d, 'paddr')
    unwrap_shells(ct)
    hero = pro_hero(p, lang, title, '')
    return '<main id="contenu" class="contact pro-contact">%s<section class="sec ct" data-iso><div class="wrap ct-g">%s</div></section></main>' % (hero, inner(ct))

def tpl_pro_email(p, lang):
    ix = issue_index()
    info = ix.get(p['path'])
    if info:
        num, back, year_t = info
        t = '<p class="mh-k"><span class="kick" style="background:var(--jaune);color:var(--ink)">L’Info des Bordeaux</span></p><p class="t2 mh-t">%s</p>' % esc(num)
        back_l = '<a class="lk" href="%s">%s %s</a>' % (esc(back), ico('prev'), esc(year_t))
    else:
        t = '<p class="mh-k"><span class="kick">Lettre d’information</span></p><p class="t2 mh-t">%s</p>' % esc(email_label(p))
        back_l = '<a class="lk" href="%s">%s %s</a>' % (U('/pro/actus/bordeaux-info/linfo-des-bordeaux-2026'), ico('prev'), esc(pro_title('/pro/actus/bordeaux-info/linfo-des-bordeaux-2026')))
    head = '<section class="mhead"><div class="wrap">%s<div class="mh-g"><div>%s</div>%s</div></div></section>' % (crumb(p, lang), t, back_l)
    body = tpl_email(p, lang).replace('<main id="contenu" class="mail">', '<main id="contenu" class="mail pro-mail">' + head, 1)
    return body

# ------------------------------------------------------------------ aiguillage
TPL = {'actualite': tpl_article, 'evenement': tpl_article, 'vigneron': tpl_article, 'recette': tpl_recette, 'cepage': tpl_cepage,
       'page': tpl_page, 'page-titre': tpl_page, 'page-art': tpl_page, 'auteur': tpl_page, 'concours': tpl_page,
       'liste': tpl_liste, 'millesimes': tpl_millesimes, 'lexique': tpl_lexique, 'contact': tpl_contact, 'accueil': tpl_accueil}

def generic(p, lang, bl):
    parts = ['<div class="wrap">%s</div>' % crumb(p, lang)]
    for i, c, s, r in bl:
        parts.append(region(strip_wrapper(r), 'section', 'wrap blk prose'))
    return '<main id="contenu" class="generic">%s</main>' % ''.join(parts)

def infos_band(r):
    """Bloc « Vos infos » des pages pro : bandeau crème très léger sous un filet, liens en étiquettes."""
    clean(r); unwrap_shells(r)
    h = r.find('h3')
    if h is not None: addc(h, 't3')
    for a in r.select('a.contact'): addc(a, 'btn', 'line', 'sm')
    ul = r.select_one('ul')
    if ul is not None: addc(ul, 'ib-links')
    return '<section class="infos" data-iso><div class="wrap ib-g">%s</div></section>' % inner(r)

NOLOOP = {'actualite', 'evenement', 'vigneron', 'recette', 'cepage', 'millesimes', 'lexique', 'accueil'}
def render(p):
    lang = p.get('lang') or 'fr'
    tpl = p['tpl']
    if p['path'] == '/':
        return home_page(p)
    if p['path'] == '/en':
        return shell(p, T.traduire_html(home_main(), D_EN), 'accueil', 'en', extra_cls='t-da')
    if tpl == 'vide':
        return ''          # page blanche sur le site actuel (200 sans contenu) : fichier vide, à l'identique
    pro = p.get('site') == 'pro'
    if tpl == 'email':
        if pro: return shell(p, tpl_pro_email(p, lang), 'pmail', lang)
        return shell(p, tpl_email(p, lang), 'email', lang, chrome=False)
    bl = blocks(p)
    infos = [x for x in bl if x[0] == 'informations']
    bl = [x for x in bl if x[0] != 'informations']
    fn = TPL.get(tpl, generic)
    if pro:
        fn = {'accueil': tpl_pro_home, 'page': tpl_pro_page, 'contact': tpl_pro_contact}.get(tpl, fn)
    USED.clear()
    main = fn(p, lang, bl)
    tail = ''
    if tpl in NOLOOP:
        for i, c, s_, r in bl:
            if i and i not in USED:
                tail += region(strip_wrapper(r), 'section', 'wrap blk prose')
    for i, c, s_, r in infos:
        tail += infos_band(r)
    if tail:
        k = main.rfind('</main>'); main = main[:k] + tail + main[k:]
    return shell(p, main, tpl, lang)

# ------------------------------------------------------------------ ressources partagées
FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="8" height="32" fill="#E0BF8A"/><rect x="8" width="8" height="32" fill="#F6D522"/><rect x="16" width="8" height="32" fill="#BF1818"/><rect x="24" width="8" height="32" fill="#EF8B94"/></svg>'

def write_assets(pages):
    global VER
    d = os.path.join(OUT, '_da')
    os.makedirs(os.path.join(d, 'img'), exist_ok=True)
    # feuille = celle de la maquette DA 46, puis les compléments des gabarits iso (da46.css)
    css = '/* DA 46 : feuille de la maquette */\n' + DA_CSS + '\n' + open(os.path.join(ASSETS, 'da46.css'), encoding='utf-8').read()
    js = open(os.path.join(ASSETS, 'da46.js'), encoding='utf-8').read()
    VER = hashlib.md5((css + js).encode()).hexdigest()[:8]
    shutil.copyfile(os.path.join(ASSETS, 'shared.js'), os.path.join(d, 'shared.js'))
    open(os.path.join(d, 'da46.css'), 'w', encoding='utf-8').write(css.replace('{{B}}', B))
    open(os.path.join(d, 'da46.js'), 'w', encoding='utf-8').write(js.replace('{{B}}', B))
    for f in os.listdir(os.path.join(ASSETS, 'img')):
        shutil.copyfile(os.path.join(ASSETS, 'img', f), os.path.join(d, 'img', f))
    shutil.copyfile(os.path.join(ASSETS, 'edo-sz.woff2'), os.path.join(d, 'edo-sz.woff2'))
    open(os.path.join(d, 'favicon.svg'), 'w').write(FAVICON)
    # index de recherche (titres et adresses du site actuel), chargé à l'ouverture du panneau
    idx = {'fr': [], 'en': []}
    seen = set()
    for p in pages:
        if p['status'] != 200 or p['tpl'] == 'email' or '?' in p['path']: continue
        t = page_title(p)
        k = (p['lang'], t.lower())
        if k in seen: continue
        seen.add(k)
        idx[p['lang']].append([t, B + (p['path'] if p['path'] != '/' else '/'), p['tpl']])
    # filtres déjà publiés (adresses à paramètres du site actuel)
    qs = sorted(p['path'] for p in pages if p['status'] == 200 and '?' in p['path'])
    for path, title, fn in DA_PAGES:
        idx['fr'].insert(0, [title, B + path, 'da']); idx['en'].insert(0, [title, B + path, 'da'])
    for l in idx:
        json.dump({'pages': idx[l], 'q': qs}, open(os.path.join(d, 'search-%s.json' % l), 'w'), ensure_ascii=False, separators=(',', ':'))

def main():
    t0 = time.time()
    only = [a for a in sys.argv[1:] if a.startswith('/')]
    pages = PAGES
    if not only:
        C.clean_site(SITE)
        C.write_redirects(SITE, pages)
    write_assets(pages)
    n = 0
    for p in pages + C.ameliorees(pages):   # + pages « contenu amélioré » (?contenu=ameliore)
        if p['status'] != 200: continue
        if only and p['path'] not in only: continue
        C.write(SITE, p['path'], render(p))
        n += 1
    if not only or '/404' in only:
        C.write(SITE, '/404', page_404())
        C.write(SITE, '/en/404', page_404('en'))
    write_da_pages()
    print('da46 : %d pages écrites en %.1f s' % (n, time.time() - t0))

if __name__ == '__main__':
    main()
