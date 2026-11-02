#!/usr/bin/env python3
# Recopie iso du site actuel www.planete-bordeaux.fr dans la DA 40 « Ensemble, tous singuliers ».
#   python3 presentation/outils/recopie/build_da40.py
# Régénère tout maquettes/da40/ : _da/ (feuille de style, script, police, images), les 980 pages, la 404, les redirections.
# Contenu : les blocs du site actuel (pages.json) sont déplacés et enveloppés dans les composants de la DA, jamais réécrits.
#   - chaque bloc de contenu finit dans un élément data-iso ;
#   - on ne déplace que des éléments entiers (le texte, les titres et leur ordre, les liens et les images restent identiques) ;
#   - les libellés propres à la DA (boutons, « Dans cette rubrique »…) sont hors data-iso.
# Habillage : menu, outils et pied de page actuels (chrome.json), mis en forme DA 40.
import json, os, re, sys, html, time, base64, shutil
from bs4 import BeautifulSoup, NavigableString, Tag

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import iso_core as C

SITE = 'da40'
B = C.base(SITE)
PROJ = C.PROJ
SRC = os.path.join(PROJ, 'sources')
OUT = C.site_dir(SITE)
DA = B + '/_da'
VER = time.strftime('%Y%m%d%H%M')
FAV = 'favicon.png'

T0 = time.time()

# ---------------------------------------------------------------- ressources de la DA
def read(p, mode='r'):
    with open(p, mode, **({} if 'b' in mode else {'encoding': 'utf-8'})) as f:
        return f.read()

def edo_font_bytes():
    """La police EDO SZ : sources/edo_font_face.css, sinon la maquette 40 (police embarquée en data URI)."""
    for p in (os.path.join(SRC, 'edo_font_face.css'), os.path.join(PROJ, 'maquettes', '40-ensemble-tous-singuliers.html')):
        try:
            s = read(p)
        except Exception:
            continue
        m = re.search(r'@font-face\{[^}]*EDO SZ[^}]*?url\(["\']?data:[^;]+;base64,([A-Za-z0-9+/=]+)', s)
        if m:
            return base64.b64decode(m.group(1))
    raise SystemExit('Police EDO SZ introuvable (sources/edo_font_face.css ou maquettes/40-ensemble-tous-singuliers.html)')

def client_image(key):
    for f in ('images_client.json', 'images.json'):
        p = os.path.join(SRC, f)
        if os.path.exists(p):
            d = json.load(open(p, encoding='utf-8'))
            if key in d:
                uri = d[key]['uri']
                mime, b64 = re.match(r'data:([^;]+);base64,(.*)', uri, re.S).groups()
                return mime, base64.b64decode(b64)
    return None, None

LOGO = read(os.path.join(SRC, 'logo_svg.html')).strip()

STAMP_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 200 200">
<defs><path id="stTop" d="M33 100a67 67 0 0 1 134 0" fill="none"/><path id="stBot" d="M21 100a79 79 0 0 0 158 0" fill="none"/>
<symbol id="bmark" viewBox="109 -1 84 65">%s</symbol></defs>
<circle cx="100" cy="100" r="96" fill="#fff"/>
<path d="M100 8a92 92 0 0 1 92 92" fill="none" stroke="#F6D522" stroke-width="7"/><path d="M192 100a92 92 0 0 1-92 92" fill="none" stroke="#BF1818" stroke-width="7"/>
<path d="M100 192a92 92 0 0 1-92-92" fill="none" stroke="#EF8B94" stroke-width="7"/><path d="M8 100A92 92 0 0 1 100 8" fill="none" stroke="#E0BF8A" stroke-width="7"/>
<text font-family="Syne,Arial,sans-serif" font-weight="700" font-size="15.5" fill="#020203" letter-spacing=".2"><textPath xlink:href="#stTop" startOffset="50%%" text-anchor="middle">Toutes les couleurs</textPath></text>
<text font-family="Syne,Arial,sans-serif" font-weight="700" font-size="15.5" fill="#020203" letter-spacing=".2"><textPath xlink:href="#stBot" startOffset="50%%" text-anchor="middle">sont dans notre nature</textPath></text>
<use xlink:href="#bmark" x="62" y="70" width="76" height="60" color="#020203" style="color:#020203"/>
</svg>'''

def bmark_paths():
    s = read(os.path.join(SRC, 'da40_src.html'))
    m = re.search(r'<symbol id="bmark"[^>]*>(.*?)</symbol>', s, re.S)
    return m.group(1).replace('currentColor', '#020203')

# Icônes (sprite inline, petit) : reprises de la DA 40, plus Twitter et Pinterest pour les réseaux actuels.
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
<symbol id="raisin" viewBox="113.4 26.5 10.3 10.6"><path d="M123.405 31.7507C123.405 32.6475 123.109 33.388 122.689 34.112C122.27 34.836 121.883 35.6999 121.134 36.136C120.386 36.5721 119.505 36.8436 118.608 36.8436C117.712 36.8436 116.872 36.4322 116.148 36.0126C115.424 35.593 114.75 34.9759 114.322 34.2272C113.894 33.4785 113.738 32.6475 113.738 31.7507C113.738 30.8539 114.108 30.1134 114.528 29.3894C114.947 28.6654 115.408 27.9249 116.148 27.4888C116.889 27.0528 117.703 26.7484 118.6 26.7484C119.497 26.7484 120.262 27.1926 120.978 27.6122C121.694 28.0319 122.36 28.5749 122.788 29.3154C123.216 30.0558 123.38 30.8457 123.38 31.7425L123.405 31.7507Z"/></symbol>
<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M4 12h15M13 6l6 6-6 6"/></symbol>
<symbol id="i-left" viewBox="0 0 24 24"><path d="M20 12H5M11 6l-6 6 6 6"/></symbol>
<symbol id="i-down" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></symbol>
<symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></symbol>
<symbol id="i-menu" viewBox="0 0 24 24"><path d="M3 7h18M3 12h18M3 17h18"/></symbol>
<symbol id="i-x" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></symbol>
<symbol id="i-ext" viewBox="0 0 24 24"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></symbol>
<symbol id="i-fb" viewBox="0 0 24 24"><path d="M14 21v-7.5h2.6l.4-3H14V8.6c0-.9.3-1.5 1.6-1.5H17V4.4a20 20 0 0 0-2.3-.1c-2.3 0-3.8 1.4-3.8 3.9v2.3H8.4v3H11V21"/></symbol>
<symbol id="i-ig" viewBox="0 0 24 24"><rect x="3.5" y="3.5" width="17" height="17" rx="4.5"/><circle cx="12" cy="12" r="3.8"/><circle cx="17.2" cy="6.8" r=".6"/></symbol>
<symbol id="i-tw" viewBox="0 0 24 24"><path d="M4 4l16 16M20 4L4 20" stroke-width="1.6"/><path d="M4 4h4.5L20 20h-4.5z"/></symbol>
<symbol id="i-pin" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M10.6 8.2c3.6-1 6 1.2 5 4.3-.6 2-2.6 2.6-3.6 1.6M11.5 10.5L9 20"/></symbol>
<symbol id="i-mail" viewBox="0 0 24 24"><rect x="3" y="5.5" width="18" height="13" rx="1.5"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/></symbol>
<symbol id="i-user" viewBox="0 0 24 24"><circle cx="12" cy="8.5" r="3.8"/><path d="M4.5 20.5c.8-4 3.8-6.2 7.5-6.2s6.7 2.2 7.5 6.2"/></symbol>
<symbol id="i-glass" viewBox="0 0 24 24"><path d="M7.5 3h9l-.6 5.2a3.9 3.9 0 0 1-7.8 0z"/><path d="M12 12.5V20M8.5 20.5h7"/></symbol>
<symbol id="i-list" viewBox="0 0 24 24"><path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/></symbol>
</defs></svg>'''

# ---------------------------------------------------------------- textes d'interface (hors contenu)
UI = {
    'fr': {
        'skip': 'Aller au contenu', 'menu_o': 'Ouvrir le menu', 'menu_c': 'Fermer le menu', 'search': 'Rechercher',
        'sub': 'Ouvrir le sous-menu', 'q': 'Que cherchez-vous ?', 'q_ph': 'Recherche', 'no_res': 'Aucune page ne correspond.',
        'gate_q': 'Avez-vous l’âge légal pour consommer de l’alcool ?',
        'gate_p': 'Ce site parle de vins, de vignerons et de dégustation. Il est réservé aux personnes majeures.',
        'gate_y': 'Oui, j’ai 18 ans ou plus', 'gate_n': 'Non', 'gate_no': 'Revenez nous voir à vos', 'gate_18': '18 ans',
        'gate_no_p': 'Ce site n’est pas accessible aux mineurs.', 'gate_back': 'Je me suis trompé de réponse',
        'rub': 'Dans cette rubrique', 'prat': 'En pratique', 'prev': 'Précédent', 'next': 'Suivant',
        'mq': 'Maquette : rien n’est envoyé.', 'mq_f': 'Maquette : ce filtre interroge le site en ligne, il sera branché sur le site final.',
        'photos': 'Photos', 'langs': 'Langue', 'home': 'Planète Bordeaux, accueil', 'social': 'Réseaux sociaux',
    },
    'en': {
        'skip': 'Skip to content', 'menu_o': 'Open the menu', 'menu_c': 'Close the menu', 'search': 'Search',
        'sub': 'Open the submenu', 'q': 'What are you looking for?', 'q_ph': 'Search', 'no_res': 'No page matches.',
        'gate_q': 'Are you of legal drinking age?',
        'gate_p': 'This website talks about wines, winegrowers and tasting. It is restricted to adults.',
        'gate_y': 'Yes, I am 18 or older', 'gate_n': 'No', 'gate_no': 'Come back and see us when you are', 'gate_18': '18',
        'gate_no_p': 'This website is not accessible to minors.', 'gate_back': 'I gave the wrong answer',
        'rub': 'In this section', 'prat': 'Practical info', 'prev': 'Previous', 'next': 'Next',
        'mq': 'Mock-up: nothing is sent.', 'mq_f': 'Mock-up: this filter queries the live website, it will be connected on the final site.',
        'photos': 'Photos', 'langs': 'Language', 'home': 'Planète Bordeaux, home', 'social': 'Social networks',
    },
}
EVIN_GATE = 'L’abus d’alcool est dangereux pour la santé, à consommer avec modération.'

# ---------------------------------------------------------------- outils HTML
def S(h):
    return BeautifulSoup(h or '', 'html.parser')

def esc(s):
    return html.escape(s or '', quote=True)

PRES = re.compile(r'^(col-.*|row|container|large|padding-0|hidden-xs|hidden-sm|visible-.*|text-(uppercase|center|left|right|underline)|img-responsive|clearfix|flex|flex-order-.*|relative|order-xs-.*|list-unstyled|list-inline|pull-.*|hidden|marginT10|bottom20|fz110|lh120|background|font-portrait-bold|font-raleway-heavy)$')

def clean(root, lazy=True):
    """Retire les classes Bootstrap, transpose les images de fond, ajoute lazy/noopener. Le texte n'est jamais touché."""
    els = [root] if isinstance(root, Tag) else []
    els += root.find_all(True)
    for t in els:
        cl = t.get('class')
        if cl:
            k = [c for c in cl if not PRES.match(c)]
            if k: t['class'] = k
            else: del t['class']
        st = t.get('style')
        if st:
            m = re.search(r"background-image:\s*url\(['\"]?([^'\")]+)", st)
            if m:
                u = m.group(1)
                if u.startswith(C.LIVE): u = B + u[len(C.LIVE):]
                t['style'] = "--bg:url('%s')" % u
            else:
                del t['style']
        if t.has_attr('data-bg'):
            t['style'] = "--bg:url('%s')" % t['data-bg']
        if t.name == 'img':
            if lazy and not t.get('fetchpriority'):
                t['loading'] = 'lazy'
            t['decoding'] = 'async'
            if t.get('src', None) == '':
                t['class'] = (t.get('class') or []) + ['nosrc']
        if t.name == 'p' and not t.find(True) and not t.get_text().replace('\xa0', '').strip():
            t['class'] = (t.get('class') or []) + ['blank']
        if t.name == 'iframe':
            t['loading'] = 'lazy'
        if t.name == 'a' and t.get('target') == '_blank':
            t['rel'] = 'noopener'
    return root

def has_payload(t):
    if not isinstance(t, Tag): return bool(str(t).strip())
    if t.name in ('img', 'iframe', 'input', 'select', 'textarea', 'button', 'form', 'svg', 'video', 'audio', 'object', 'embed'): return True
    if t.has_attr('data-bg') or t.has_attr('id'): return True
    if t.get_text(strip=True): return True
    return bool(t.find(['img', 'iframe', 'input', 'select', 'textarea', 'button', 'form', 'svg', 'a', 'video', 'object', 'embed']) or t.find(attrs={'data-bg': True}))

def prune(t):
    """Supprime les enveloppes vides (sans texte, image, lien ni champ)."""
    for d in list(t.find_all(['div', 'span', 'p', 'section'])):
        if d.parent is None: continue
        if not has_payload(d) and not d.find(True):
            d.decompose()
    return t

def inner(t):
    return ''.join(str(c) for c in t.contents) if t else ''

def take(t):
    """Retire l'élément de son arbre et le renvoie (None si absent)."""
    if t is None: return None
    return t.extract()

def H(t):
    return str(t) if t is not None else ''

ACCENT_SKIP = re.compile(r'^[\W\d_]+$')

def edo_last(h):
    """Met le dernier mot d'un titre en EDO SZ (signature DA : un seul mot par titre). Le texte ne change pas."""
    if h is None: return h
    last = None
    for c in reversed(h.contents):
        if isinstance(c, NavigableString) and not c.strip(): continue
        last = c; break
    if not isinstance(last, NavigableString) or isinstance(last, type(None)): return h
    s = str(last)
    m = re.match(r'^(.*\s)(\S+?)(\s*)$', s, re.S)
    if not m: return h
    pre, word, post = m.groups()
    core = re.sub(r'[^\w’\'-]', '', word)
    if len(core) < 3 or ACCENT_SKIP.match(word) or len(word) > 12: return h
    sp = BeautifulSoup('', 'html.parser').new_tag('span')
    sp['class'] = ['edo', 'rv']
    sp.string = word
    last.replace_with(NavigableString(pre))
    h.append(sp)
    if post: h.append(NavigableString(post))
    return h

def addc(t, *cls):
    if t is not None:
        t['class'] = list(dict.fromkeys((t.get('class') or []) + list(cls)))
    return t

# ---------------------------------------------------------------- données
pages, chrome = C.load()
BYPATH = {p['path']: p for p in pages}

def live_to_local(u):
    if not u: return u
    if u.startswith(C.LIVE):
        r = u[len(C.LIVE):] or '/'
        if r != '/' and r.endswith('/'): r = r.rstrip('/')
        return B + r
    return u

# ---------------------------------------------------------------- habillage : en-tête
def lang_links(page):
    alts = {a['hreflang']: live_to_local(a['href']) for a in (page.get('head') or {}).get('alternates', [])} if page else {}
    fr = alts.get('fr') or B + '/'
    en = alts.get('en') or B + '/en'
    return fr, en

def header_html(lang, page, cur_path):
    ch = chrome[lang]; ui = UI[lang]
    hs = S(ch['header_html'])
    pro = hs.select_one('#push-gp a')
    pro_href = pro['href'] if pro else 'https://pro.planete-bordeaux.fr/'
    pro_lbl = pro.get_text(' ', strip=True) if pro else 'Visiter le site pro'
    cave = hs.select_one('#menu-nos-sites a')
    cave_href = C.rewrite(cave['href'], SITE) if cave else B + '/boutique'
    cave_lbl = cave.get_text(strip=True) if cave else 'Cave des 1001 Châteaux'
    home = C.rewrite((hs.select_one('#logo a') or {}).get('href', '{{B}}/'), SITE)
    fr, en = lang_links(page)
    cur = B + cur_path if cur_path else ''
    dots = ['var(--beige)', 'var(--jaune)', 'var(--rouge)', 'var(--rose)']

    def is_cur(href):
        return href and cur and href == cur

    nav = []; mob = []
    for i, it in enumerate(ch['menu']):
        href = C.rewrite(it.get('href') or '', SITE); lab = esc(it['label'])
        kids = it.get('children') or []
        on = is_cur(href) or any(is_cur(C.rewrite(k.get('href') or '', SITE)) for k in kids)
        ac = ' aria-current="page"' if is_cur(href) else ''
        if kids:
            sub = ''.join('<a href="%s"%s style="--c:%s"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>%s</a>' % (
                esc(C.rewrite(k.get('href') or '', SITE)), ' aria-current="page"' if is_cur(C.rewrite(k.get('href') or '', SITE)) else '', dots[j % 4], esc(k['label'])) for j, k in enumerate(kids))
            nav.append('<div class="dd%s"><a class="nv" href="%s"%s>%s</a><button class="ddb" type="button" aria-expanded="false" aria-controls="dd%d" aria-label="%s : %s"><svg class="ico"><use href="#i-down"/></svg></button><div class="vpanel" id="dd%d">%s</div></div>' % (
                ' on' if on else '', esc(href), ac, lab, i, esc(ui['sub']), lab, i, sub))
            msub = ''.join('<a href="%s">%s</a>' % (esc(C.rewrite(k.get('href') or '', SITE)), esc(k['label'])) for k in kids)
            mob.append('<div class="mg"><a class="m1" href="%s">%s<svg class="ico"><use href="#i-arrow"/></svg></a><div class="m2">%s</div></div>' % (esc(href), lab, msub))
        else:
            nav.append('<a class="nv%s" href="%s"%s>%s</a>' % (' on' if on else '', esc(href), ac, lab))
            mob.append('<div class="mg"><a class="m1" href="%s">%s<svg class="ico"><use href="#i-arrow"/></svg></a></div>' % (esc(href), lab))
    lng = '<div class="lng" role="group" aria-label="%s"><a href="%s" hreflang="fr" lang="fr"%s>FR</a><a href="%s" hreflang="en" lang="en"%s>EN</a></div>' % (
        ui['langs'], esc(fr), ' aria-current="true"' if lang == 'fr' else '', esc(en), ' aria-current="true"' if lang == 'en' else '')
    cavel = '<a class="hd-cave" href="%s"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>%s</a>' % (esc(cave_href), esc(cave_lbl))
    return f'''<a class="skip" href="#main">{ui['skip']}</a>
<header class="hd" id="hd"><div class="hd-in">
<a class="brand" href="{esc(home)}" aria-label="{esc(ui['home'])}"><img class="logo-img" src="{DA}/img/logo-bbs.svg" alt="" width="112" height="44"></a>
<nav class="nav" aria-label="Navigation principale">{''.join(nav)}</nav>
<div class="hd-act">{cavel}{lng}
<button class="ib" id="searchBtn" type="button" aria-label="{ui['search']}" aria-expanded="false" aria-controls="search"><svg class="ico"><use href="#i-search"/></svg></button>
<a class="btn adh" href="{esc(pro_href)}"><svg class="ico"><use href="#i-user"/></svg>{esc(pro_lbl)}</a>
<button class="ib burger" id="burger" type="button" aria-label="{ui['menu_o']}" data-o="{ui['menu_o']}" data-c="{ui['menu_c']}" aria-expanded="false" aria-controls="menu"><svg class="ico"><use href="#i-menu"/></svg></button>
</div></div></header>
<div class="search" id="search" role="search"><div class="wrap">
<form class="sform" action="{esc(home)}" method="get" data-lang="{lang}"><label for="q">{ui['q']}</label>
<input type="search" id="q" name="s" placeholder="{esc(ui['q_ph'])}" title="{esc(ui['q_ph'])}" autocomplete="off"></form>
<div class="sres" id="sres" aria-live="polite" data-empty="{esc(ui['no_res'])}"></div></div></div>
<div class="menu" id="menu"><nav aria-label="Navigation mobile">{''.join(mob)}</nav>
<div class="mtools">{cavel}{lng}</div>
<a class="btn red" href="{esc(pro_href)}"><svg class="ico"><use href="#i-user"/></svg>{esc(pro_lbl)}</a></div>'''

# ---------------------------------------------------------------- habillage : pied de page
SOC_ICO = {'facebook': 'i-fb', 'twitter': 'i-tw', 'instagram': 'i-ig', 'pinterest': 'i-pin'}

def footer_html(lang):
    ch = chrome[lang]; ui = UI[lang]
    fs = S(C.rewrite(ch['footer_html'], SITE))
    logo_a = fs.select_one('.logo a')
    home = logo_a['href'] if logo_a else B + '/'
    intro = fs.select_one('.logo p')
    about = fs.select_one('.about'); social = fs.select_one('.social'); nl = fs.select_one('.newsletter')
    cols = []
    h = about.find('h4')
    links = ''.join('<li><a href="%s">%s</a></li>' % (esc(a['href']), esc(a.get_text(strip=True))) for a in about.select('a'))
    cols.append('<div class="fc" style="--c:var(--beige)"><h4><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>%s</h4><ul>%s</ul></div>' % (esc(h.get_text(strip=True)), links))
    h = social.find('h4'); soc = []
    for a in social.select('a'):
        lab = a.get_text(strip=True); ico = SOC_ICO.get(lab.lower(), 'i-ext')
        soc.append('<li><a href="%s" target="_blank" rel="noopener"><svg class="ico" aria-hidden="true"><use href="#%s"/></svg>%s</a></li>' % (esc(a['href']), ico, esc(lab)))
    cols.append('<div class="fc soc" style="--c:var(--rouge)"><h4><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>%s</h4><ul>%s</ul></div>' % (esc(h.get_text(strip=True)), ''.join(soc)))
    h4s = nl.find_all('h4')
    form = nl.find('form')
    ok = form.select_one('.message.success p'); bad = form.select_one('.message.alert p')
    inp = form.select_one('#newsletter_email')
    btn = form.find('button')
    nlh = '''<div class="fc fnl" style="--c:var(--jaune)"><h4><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>%s</h4>
<form class="nlf" id="newsletter-form" name="newsletter-form" method="post" novalidate data-mq="%s">
<label class="sr" for="newsletter_email">%s</label>
<div class="row"><input id="newsletter_email" name="newsletter_email" type="email" placeholder="%s" required autocomplete="email"><button class="btn" type="submit">%s</button></div>
<p class="msg ok" hidden>%s</p><p class="msg bad" hidden>%s</p></form></div>''' % (
        esc(h4s[0].get_text(strip=True)), esc(ui['mq']), esc(inp.get('placeholder', '')), esc(inp.get('placeholder', '')), esc(btn.get_text(strip=True)),
        esc(ok.get_text(strip=True)) if ok else '', esc(bad.get_text(strip=True)) if bad else '')
    cols.append(nlh)
    gl = h4s[1] if len(h4s) > 1 else None
    gla = gl.find_next('a') if gl else None
    if gl and gla:
        cols.append('<div class="fc" style="--c:var(--rose)"><h4><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>%s</h4><a class="lk" href="%s"%s>%s <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a></div>' % (
            esc(gl.get_text(strip=True)), esc(gla['href']), ' target="%s"' % esc(gla['target']) if gla.get('target') else '', esc(gla.get_text(' ', strip=True))))
    legal = ' '.join(p.get_text(' ', strip=True) for p in fs.select('.legal p') if p.get_text(strip=True))
    return f'''<footer class="ft"><div class="wrap"><div class="ft-top">
<div class="ft-brand"><a href="{esc(home)}" aria-label="{esc(ui['home'])}"><img class="logo-img" src="{DA}/img/logo-bbs.svg" alt="" width="163" height="64" loading="lazy"></a>
<p>{esc(intro.get_text(' ', strip=True)) if intro else ''}</p>
<img class="ft-stamp" src="{DA}/img/tampon.svg" alt="" width="160" height="160" loading="lazy"></div>
<div class="ft-cols">{''.join(cols)}</div></div></div>
<p class="evin">{esc(legal)}</p><div class="band4" aria-hidden="true"></div></footer>'''

def gate_html(lang):
    ui = UI[lang]
    ev = EVIN_GATE if lang == 'fr' else 'Alcohol abuse is dangerous for your health, drink responsibly.'
    return f'''<div class="gate" id="gate" role="dialog" aria-modal="true" aria-labelledby="gateT"><div class="band4" aria-hidden="true"></div>
<div class="gate-in"><div class="g-top"><img class="logo-img" src="{DA}/img/logo-bbs.svg" alt="" width="132" height="52"><img class="g-stamp" src="{DA}/img/tampon.svg" alt="" width="180" height="180"></div>
<div class="yes-msg"><p class="gq" id="gateT">{ui['gate_q']}</p><p class="gp">{ui['gate_p']}</p>
<div class="btns"><button class="btn red" id="ageYes" type="button">{ui['gate_y']}</button><button class="btn line" id="ageNo" type="button">{ui['gate_n']}</button></div></div>
<div class="no-msg" role="alert"><p class="gq">{ui['gate_no']} <span class="edo">{ui['gate_18']}</span>.</p><p class="gp">{ui['gate_no_p']}</p>
<div class="btns"><button class="btn line" id="ageBack" type="button">{ui['gate_back']}</button></div></div>
<p class="evin-g">{ev}</p></div></div>'''

def page_doc(page, body_cls, main, lang=None, head=None, title_404=None, cur_path=None):
    lang = lang or page['lang']
    head = head if head is not None else C.head_iso(page, SITE)
    hl = C.html_lang(page) if page else lang
    return f'''<!doctype html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#FFFFFF">
{head}
<link rel="icon" href="{DA}/img/{FAV}">
<script>document.documentElement.classList.add('js');try{{if(sessionStorage.getItem('pb40-age')==='ok')document.documentElement.classList.add('age-ok')}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&family=Syne:wght@700&display=swap">
<link rel="stylesheet" href="{DA}/da40.css?v={VER}">
<script src="{DA}/da40.js?v={VER}" defer></script>
</head>
<body class="pb40 {body_cls}" data-lang="{lang}" data-base="{B}">
{SPRITE}
{gate_html(lang)}
{header_html(lang, page, cur_path if cur_path is not None else (page['path'] if page else ''))}
<main id="main">
{main}
</main>
{footer_html(lang)}
</body>
</html>'''

# ---------------------------------------------------------------- composants de contenu
def crumb_html(page):
    cr = page.get('crumb') or []
    if not cr: return ''
    items = []
    for c in cr:
        items.append('<a href="%s">%s</a>' % (esc(C.rewrite(c['href'], SITE)), esc(c['label'])) if c.get('href') else '<span>%s</span>' % esc(c['label']))
    return '<nav class="crumb" aria-label="Fil d’Ariane">' + '<span aria-hidden="true">/</span>'.join(items) + '</nav>'

def bandeau(mi, extra_cls=''):
    """Bandeau titre (#main-image) : titre en Syne, mot EDO, image de fond en tuile collage."""
    if mi is None: return ''
    clean(mi)
    h1 = mi.find(['h1', 'h2'])
    if h1 is not None and h1.name == 'h1': edo_last(h1)
    bg = mi.get('style', '')
    mi.attrs.pop('style', None)
    tile = '<div class="pg-tile" style="%s" aria-hidden="true"></div>' % esc(bg) if bg else ''
    addc(mi, 'pg-txt')
    has_ex = bool(mi.find('p'))
    return f'''<section class="pg-hero{' ex' if has_ex else ''}{(' ' + extra_cls) if extra_cls else ''}"><div class="wrap pg-g">
<div class="pg-in" data-iso>{H(prune(mi))}</div>{tile}<span class="pg-band" aria-hidden="true"></span></div></section>'''

def card_item(it, kind='list'):
    """Carte d'archive ou de « vous aimerez aussi » : vignette + titre + chapô + lire plus (éléments d'origine)."""
    clean(it)
    addc(it, 'card')
    th = it.select_one('.thumb')
    if th is not None: addc(th, 'ph')
    more = it.select_one('a.more')
    if more is not None: addc(more, 'lk')
    return it

def left_nav_html(ln, lang):
    if ln is None: return ''
    clean(ln)
    body = inner(prune(ln))
    return f'''<aside class="lnav" aria-label="{UI[lang]['rub']}"><button class="lnav-t" type="button" aria-expanded="false"><svg class="ico" aria-hidden="true"><use href="#i-list"/></svg>{UI[lang]['rub']}<svg class="ico dn" aria-hidden="true"><use href="#i-down"/></svg></button>
<div class="lnav-in" id="left-nav" data-iso>{body}</div></aside>'''

def art_block(blk):
    """#art : « L’art de la dégustation » en bloc beige bento."""
    if blk is None: return ''
    clean(blk)
    return f'<section class="art-blk"><div class="wrap"><div class="bx beige art-in" data-iso>{inner(prune(blk))}</div></div></section>'

def forms_mark(t):
    for f in t.find_all('form'):
        f['data-mq'] = '1'
        for a in ('action',):
            if f.has_attr(a): del f[a]
    return t

# ---------------------------------------------------------------- gabarits
def tpl_article(p, kind='actualite'):
    lang = p['lang']; ui = UI[lang]
    blocks = p['blocks']
    si = next((S(C.rewrite(b['html'], SITE)) for b in blocks if b['id'] == 'single-item'), None)
    cross = next((S(C.rewrite(b['html'], SITE)) for b in blocks if b['id'] == 'cross-content'), None)
    others = [S(C.rewrite(b['html'], SITE)) for b in blocks if b['id'] not in ('single-item', 'cross-content')]
    root = si.find(id='single-item') if si else None
    clean(root)
    intro = root.select_one('.introduction')
    h1 = intro.find('h1') if intro else None
    edo_last(h1)
    metas = intro.select('p.meta') if intro else []
    for m in metas: m.extract()
    for g in intro.select('#ggmap'): g.extract() if not g.get_text(strip=True) else None
    content = root.select_one('.content')
    slider_imgs = [im.extract() for im in root.select('#item-slider img')]
    lead = slider_imgs[0] if slider_imgs else None
    if lead is not None:
        lead.attrs.pop('loading', None); lead['fetchpriority'] = 'high'
    rest_imgs = slider_imgs[1:]
    if content is not None: forms_mark(content)
    if kind == 'vigneron' and content is not None and lead is None:
        first = content.find('img')
        if first is not None and (not first.find_parent('a') or True):
            par = first.find_parent('a') or first
            lead = par.extract()
            if lead.name == 'img': lead.attrs.pop('loading', None)
    content_h = inner(content) if content is not None else ''
    if content is not None: content.extract()
    if intro is not None: intro.extract()
    leftover = prune(root)
    left_h = inner(leftover) if leftover.get_text(strip=True) or leftover.find(['img', 'iframe', 'a']) else ''
    head = f'''<header class="art-h"><div class="wrap"><div class="in">{crumb_html(p)}<div data-iso class="art-t">{H(h1)}{''.join(str(m) for m in metas) if kind != 'evenement' else ''}</div></div></div></header>'''
    lead_h = ''
    if lead is not None:
        if kind == 'vigneron':
            lead_h = f'<figure class="vg-portrait" data-iso><div class="ph">{H(lead)}</div></figure>'
        else:
            lead_h = f'<figure class="art-lead" data-iso><div class="ph">{H(lead)}</div></figure>'
    aside = ''
    if kind == 'evenement' and metas:
        aside = f'''<aside class="prat"><p class="prat-t"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>{ui['prat']}</p><div class="prat-dl" data-iso>{''.join(str(m) for m in metas)}</div>{('<div class="gal" data-iso>' + ''.join(str(i) for i in rest_imgs) + '</div>') if rest_imgs else ''}</aside>'''
        rest_imgs = []
    elif rest_imgs:
        aside = f'''<aside class="prat gal-side"><p class="prat-t"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>{ui['photos']}</p><div class="gal" data-iso>{''.join(str(i) for i in rest_imgs)}</div></aside>'''
    main_cls = 'art-g' + (' solo' if not aside else '')
    if kind == 'vigneron':
        body = f'''<div class="wrap vg-g{' noph' if not lead_h else ''}">{lead_h}<div class="prose" data-iso>{content_h}{left_h}</div></div>'''
    else:
        body = f'''<div class="wrap">{lead_h}<div class="{main_cls}"><div class="prose" data-iso>{content_h}{left_h}</div>{aside}</div></div>'''
    rel = ''
    if cross is not None:
        cc = cross.find(id='cross-content'); clean(cc)
        h3 = cc.find(['h2', 'h3'])
        items = [card_item(x.extract()) for x in cc.select('.default-item')]
        lo = prune(cc)
        if h3 is not None: h3.extract(); addc(h3, 't2')
        rest = inner(lo) if lo.get_text(strip=True) else ''
        rel = f'''<section class="rel"><div class="wrap"><div class="sh" data-iso>{H(h3)}</div><div class="rel-g" data-iso>{''.join(str(i) for i in items)}{rest}</div></div></section>'''
    oth = ''.join(f'<div class="wrap" data-iso>{H(clean(o))}</div>' for o in others)
    cls = {'actualite': 'tpl-article', 'evenement': 'tpl-article tpl-event', 'vigneron': 'tpl-vigneron'}[kind]
    return cls, f'<article class="art">{head}{body}{rel}{oth}</article>'

def rc_nav(n, lang):
    if n < 2: return ''
    ui = UI[lang]
    return ('<div class="rc-nav"><button type="button" class="rprev" aria-label="%s"><svg class="ico"><use href="#i-left"/></svg></button>'
            '<span class="rc-n" aria-live="polite"><b>1</b> / %d</span><button type="button" class="rnext" aria-label="%s"><svg class="ico"><use href="#i-arrow"/></svg></button></div>') % (ui['prev'], n, ui['next'])

def tpl_recette(p):
    lang = p['lang']
    si = S(C.rewrite(next(b['html'] for b in p['blocks'] if b['id'] == 'single-item'), SITE))
    rw = next((S(C.rewrite(b['html'], SITE)) for b in p['blocks'] if b['id'] == 'recipe-wine'), None)
    root = si.find(id='single-item'); clean(root)
    instr = root.find(id='instructions')
    if instr is not None: instr.extract()
    slides = [im.extract() for im in root.select('#item-slider img')]
    if not slides:
        t = root.find('img', class_='thumb') or root.find('img')
        if t is not None: slides = [t.extract()]
    for i, im in enumerate(slides):
        if i == 0: im.attrs.pop('loading', None); im['fetchpriority'] = 'high'
    intro = root.select_one('.introduction')
    h1 = intro.find('h1') if intro else None
    edo_last(h1)
    ex = intro.select_one('.excerpt') if intro else None
    if ex is not None: addc(ex, 'lead')
    metas = intro.select_one('.metas') if intro else None
    if metas is not None:
        for d in metas.find_all('div', recursive=False): addc(d, 'kpi')
    if intro is not None: intro.extract()
    rest = prune(root)
    rest_h = inner(rest) if (rest.get_text(strip=True) or rest.find(['img', 'iframe'])) else ''
    hero = f'''<section class="rc-hero"><div class="wrap rc-g">
<div class="rc-phw"><figure class="rc-ph{' multi' if len(slides) > 1 else ''}" data-iso>{''.join('<div class="rs%s">%s</div>' % (' on' if i == 0 else '', str(im)) for i, im in enumerate(slides))}</figure>{rc_nav(len(slides), lang)}</div>
<div class="rc-intro" data-iso>{inner(intro) if intro else ''}{rest_h}</div>
</div></section>'''
    steps = ''
    if instr is not None:
        ing = instr.select_one('.recipe') or instr.select_one('.ingredient')
        mk = instr.select_one('.making')
        parts = []
        for c in instr.find_all(True, recursive=False):
            if c is ing: parts.append(f'<div class="ingr">{inner(c)}</div>')
            elif c is mk: parts.append(f'<div class="making">{inner(c)}</div>')
            else: parts.append(f'<div class="rc-x">{H(c)}</div>')
        steps = f'<section class="rc-steps"><div class="wrap rc-sg" data-iso>{"".join(parts)}</div></section>'
    wine = ''
    if rw is not None:
        r = rw.find(id='recipe-wine'); clean(r)
        th = r.select_one('.thumb'); ct = r.select_one('.content')
        if ct is not None:
            h2 = ct.find('h2')
            if h2 is not None: addc(h2, 'rw-k')
        wine = f'''<section class="rc-wine"><div class="wrap"><div class="rw-g on-red">
<div class="rw-ph" data-iso>{inner(th) if th else ''}</div><div class="rw-tx" data-iso>{inner(ct) if ct else ''}</div>
{('<div data-iso>' + H(prune(r)) + '</div>') if (th is None and ct is None) else ''}</div></div></section>'''
    return 'tpl-recette', hero + steps + wine

def tpl_cepage(p):
    lang = p['lang']; ui = UI[lang]
    b0 = S(C.rewrite(p['blocks'][0]['html'], SITE))
    root = b0.find(id='single-item') or b0
    clean(b0)
    th = root.select_one('.thumb')
    dyk = root.select_one('.didyouknow')
    if dyk is not None: dyk.extract()
    img = th.find('img') if th else None
    if img is not None: img.extract(); img.attrs.pop('loading', None); img['fetchpriority'] = 'high'
    intro = root.select_one('.introduction')
    h1 = intro.find('h1') if intro else None
    if h1 is not None:
        # « <strong>MALBEC (ou côt),</strong>pour l’arôme » : le nom en Syne, l’atout en EDO
        for c in h1.contents:
            if isinstance(c, NavigableString) and c.strip():
                sp = b0.new_tag('span'); sp['class'] = ['edo', 'rv', 'cp-edo']
                c.replace_with(sp); sp.append(NavigableString(str(c)))
                break
    # h4 + paragraphe -> fiche
    hero = f'''<section class="cp-hero"><div class="wrap cp-g">
{('<div class="cp-dyk" data-iso>' + inner(dyk) + '</div>') if dyk is not None else ''}
<figure class="cp-ph" data-iso>{H(img)}</figure>
<div class="cp-intro" data-iso>{inner(intro) if intro else ''}</div>
<span class="cp-stamp" aria-hidden="true"></span></div></section>'''
    # dans l'ordre d'origine, « Le saviez-vous ? » (h3) précède le h1 : la grille le replace sous la photo sans changer l'ordre du DOM
    rest = prune(root)
    if intro is not None and intro.parent is not None: intro.extract()
    rest = prune(root)
    rest_h = ('<div class="wrap" data-iso>' + H(rest) + '</div>') if rest.get_text(strip=True) or rest.find('img') else ''
    cross = ''
    if len(p['blocks']) > 1:
        cc = S(C.rewrite(p['blocks'][1]['html'], SITE)); clean(cc)
        ccr = cc.find(id='cross-content') or cc
        h3 = ccr.find(['h2', 'h3'])
        if h3 is not None: h3.extract(); addc(h3, 't2')
        items = []
        for x in ccr.select('.default-item'):
            x.extract(); clean(x); addc(x, 'face')
            t = x.select_one('.thumb'); addc(t, 'ph')
            m = x.select_one('a.more'); addc(m, 'lk')
            items.append(str(x))
        lo = prune(ccr)
        lo_h = ('<div class="wrap" data-iso>' + H(lo) + '</div>') if lo.get_text(strip=True) else ''
        cross = f'''<section class="sec vis cp-cross"><div class="wrap"><div class="sh"><div data-iso>{H(h3)}</div>
<div class="ctr"><button type="button" class="vprev" aria-label="{ui['prev']}"><svg class="ico"><use href="#i-left"/></svg></button><button type="button" class="vnext" aria-label="{ui['next']}"><svg class="ico"><use href="#i-arrow"/></svg></button></div></div></div>
<div class="vis-track" tabindex="0" data-iso>{''.join(items)}</div>{lo_h}</section>'''
    return 'tpl-cepage', hero + rest_h + cross

def tpl_liste(p):
    lang = p['lang']; ui = UI[lang]
    out = []
    for b in p['blocks']:
        s = S(C.rewrite(b['html'], SITE)); r = s.find(True)
        if b['id'] == 'main-image':
            out.append(bandeau(r))
        elif b['id'] == 'filter':
            clean(r)
            out.append(filter_html(r, p))
        elif b['id'] == 'archive':
            clean(r)
            items = r.select('.item')
            for it in items: card_item(it)
            more = r.find(id='more')
            if more is not None:
                addc(more, 'btn', 'line')
                mp = more.parent
                addc(mp, 'more-w')
            nr = r.select_one('.no-result')
            if nr is not None: addc(nr, 'no-res')
            js = r.select_one('.jscroll')
            if js is not None: addc(js, 'arch-g')
            cl = ' '.join(c for c in (r.get('class') or []) if c in ('recipe', 'new', 'grape', 'event', 'winegrower'))
            out.append(f'<section class="arch {cl}"><div class="wrap"><div class="arch-in" data-iso>{inner(prune(r))}</div><p class="flt-note" hidden>{ui["mq_f"]}</p></div></section>')
        else:
            out.append(f'<div class="wrap" data-iso>{H(clean(r))}</div>')
    return 'tpl-liste', ''.join(out)

def filter_html(r, p):
    lang = p['lang']
    form = r.find('form')
    if form is not None:
        form['data-filter'] = '1'
        avail = {}
        base_path = p['path'].split('?')[0]
        for a in form.select('a[data-term-id]'):
            tid = a.get('data-term-id')
            cand = '%s?ft=%s' % (base_path, tid)
            if tid and cand in BYPATH and BYPATH[cand]['status'] == 200: avail[tid] = B + cand
            if not tid and base_path in BYPATH: avail[''] = B + base_path
        form['data-avail'] = json.dumps(avail)
        for f in form.select('.filter'): addc(f, 'fgrp')
        for sp in form.select('.filter-placeholder'): addc(sp, 'fk')
        for ul in form.select('.filter ul'): addc(ul, 'chips')
        cur = (p['path'].partition('?')[2])
        m = re.search(r'ft=(\d+)', cur)
        if m:
            for a in form.select('a[data-term-id]'):
                if a.get('data-term-id') == m.group(1): addc(a, 'active')
                elif 'active' in (a.get('class') or []): a['class'] = [c for c in a['class'] if c != 'active'] or None; a.attrs.pop('class', None) if not a.get('class') else None
        for a in form.select('a[data-term-id]'):
            a['role'] = 'button'
            a['aria-pressed'] = 'true' if 'active' in (a.get('class') or []) else 'false'
        bt = form.find('button')
        if bt is not None: addc(bt, 'btn', 'red', 'fbtn')
        fs = form.select_one('input.filter-search')
        if fs is not None: fs['aria-label'] = fs.get('placeholder', '')
    return f'<section class="flt"><div class="wrap"><div class="flt-in" data-iso>{inner(prune(r))}</div></div></section>'

def tpl_leftnav(p, kind):
    lang = p['lang']
    out_top = []; grid = ''; after = []
    for b in p['blocks']:
        s = S(C.rewrite(b['html'], SITE)); r = s.find(True)
        if b['id'] == 'main-image':
            out_top.append(bandeau(r))
        elif b['id'] == 'single-content':
            clean(r)
            ln = r.find(id='left-nav')
            if ln is not None:
                ln.extract()
                ln.attrs.pop('id', None)
            forms_mark(r)
            for tw in r.select('.timeline-date-wrapper'): addc(tw, 'tl')
            for pr in r.select('.partner'): addc(pr, 'partner')
            rc = r.find(id=re.compile(r'^right-content'))
            body = inner(rc) if rc is not None else None
            if rc is not None:
                rc.extract()
                lo = prune(r)
                if lo.get_text(strip=True) or lo.find(['img', 'iframe', 'form']):
                    body += inner(lo)
            else:
                body = inner(prune(r))
            pcls = ' timeline' if r and 'timeline-date-wrapper' in body else ''
            bs = S(body)
            noc = not bs.get_text(strip=True) and not bs.find(['img', 'iframe', 'form'])
            grid = f'''<div class="wrap lp-g{'' if ln is not None else ' noln'}{' noc' if noc and ln is not None else ''}">{left_nav_html(ln, lang)}<div class="lp-main prose{pcls}" data-iso>{body}</div></div>'''
        elif b['id'] == 'art':
            after.append(art_block(r))
        else:
            after.append(f'<div class="wrap" data-iso>{H(clean(r))}</div>')
    cls = 'tpl-' + kind
    return cls, ''.join(out_top) + f'<div class="lp">{grid}</div>' + ''.join(after)

def tpl_contact(p):
    lang = p['lang']
    out = []
    for b in p['blocks']:
        s = S(C.rewrite(b['html'], SITE)); r = s.find(True)
        if b['id'] == 'main-image':
            out.append(bandeau(r))
        else:
            clean(r); forms_mark(r)
            ct = r.select_one('#contact .content')
            fm = r.select_one('.form')
            for x in r.select('p'):
                if re.fullmatch(r'_+', x.get_text(strip=True) or 'x'): addc(x, 'sep')
            if fm is not None:
                fm.extract(); addc(fm, 'ct-form')
                if not fm.find('form'): addc(fm, 'empty')
            if ct is not None:
                ct.extract(); addc(ct, 'prose')
            lo = prune(r)
            lo_h = inner(lo) if lo.get_text(strip=True) or lo.find(['img', 'form', 'a']) else ''
            out.append(f'''<section class="ct"><div class="wrap ct-g"><div class="ct-l" data-iso>{H(ct)}{lo_h}</div><div class="ct-r" data-iso>{H(fm)}</div></div></section>''')
    return 'tpl-contact', ''.join(out)

def tpl_millesimes(p):
    out = []
    for b in p['blocks']:
        s = S(C.rewrite(b['html'], SITE)); r = s.find(True)
        if b['id'] == 'main-image':
            out.append(bandeau(r))
        elif b['id'] == 'filter':
            clean(r)
            for a in r.select('a'):
                a['role'] = 'button'; a['data-year'] = a.get_text(strip=True)
            out.append(f'<section class="yrs"><div class="wrap"><div class="yrs-in" data-iso>{inner(prune(r))}</div></div></section>')
        else:
            clean(r)
            for v in r.select('.vintage'): addc(v, 'vt')
            for q in r.select('blockquote'): addc(q, 'pq')
            out.append(f'<section class="vts"><div class="wrap"><div class="vts-in" data-iso>{inner(prune(r))}</div></div></section>')
    return 'tpl-millesimes', ''.join(out)

def tpl_lexique(p):
    out = []
    for b in p['blocks']:
        s = S(C.rewrite(b['html'], SITE)); r = s.find(True)
        if b['id'] == 'main-image':
            out.append(bandeau(r))
        elif b['id'] == 'letters':
            clean(r)
            out.append(f'<section class="lx-letters"><div class="wrap"><div class="lx-l" data-iso>{inner(prune(r))}</div></div></section>')
        else:
            # les définitions soulignées (dégustation) : le soulignement porte du sens, on le garde en surlignage DA
            for w in r.select('.word'):
                if w.select_one('.title .text-underline'): addc(w, 'u')
            hl = r.select_one('.highlight')
            if hl is not None: addc(hl, 'u-key')
            clean(r)
            out.append(f'<section class="lx-words"><div class="wrap"><div class="lx-w" data-iso>{inner(prune(r))}</div></div></section>')
    return 'tpl-lexique', ''.join(out)

COLORS = {'rouge': 'rouge', 'red': 'rouge', 'claret': 'claret', 'clairet': 'clairet', 'rosé': 'rose', 'rose': 'rose', 'blanc sec': 'jaune', 'dry white': 'jaune',
          'blanc doux': 'supb', 'sweet white': 'supb', 'blanc': 'jaune', 'white': 'jaune'}

def tpl_accueil(p):
    lang = p['lang']; ui = UI[lang]
    b0 = S(C.rewrite(p['blocks'][0]['html'], SITE)); clean(b0)
    b1 = S(C.rewrite(p['blocks'][1]['html'], SITE)); clean(b1)
    # ---- héro : diaporama en collage + Cave en aplat rouge
    sl = b0.find(id='home-slider')
    slides = sl.select('.carousel-inner > .item') if sl else []
    tabs = sl.select('.carousel-menu a') if sl else []
    pe = b0.find(id='push-event')
    sh = []
    for i, it in enumerate(slides):
        img = it.find('img')
        if img is not None and i == 0:
            img.attrs.pop('loading', None); img['fetchpriority'] = 'high'
        sh.append(f'<div class="hs{" on" if i == 0 else ""}" data-i="{i}">{inner(it)}</div>')
    th = []
    dots = ['var(--rouge)', 'var(--jaune)', 'var(--rose)', 'var(--beige)']
    for i, a in enumerate(tabs):
        a['data-i'] = str(i); a['role'] = 'tab'; a['aria-selected'] = 'true' if i == 0 else 'false'; a['style'] = '--c:%s' % dots[i % 4]
        th.append(f'<li>{str(a)}</li>')
    pe_h = ''
    if pe is not None:
        pt = pe.select_one('.thumb'); pc = pe.select_one('.content')
        for a in pc.select('a'): addc(a, 'btn', 'white')
        pe_h = f'<div class="hm-cave on-red" data-iso><div class="hc-tx">{inner(pc)}</div><div class="hc-ph">{inner(pt)}</div></div>'
    if sl is not None: sl.extract()
    if pe is not None: pe.extract()
    lo = prune(b0)
    lo_h = ('<div data-iso>' + H(lo) + '</div>') if lo.get_text(strip=True) or lo.find('img') else ''
    hero = f'''<section class="hm-hero"><div class="wrap hm-g">
<div class="hm-slider"><div class="hm-slides" data-iso>{''.join(sh)}</div>
<div class="hm-tabs" data-iso><ul role="tablist">{''.join(th)}</ul></div>
<img class="hm-stamp" src="{DA}/img/tampon.svg" alt="" width="150" height="150"></div>
{pe_h}{lo_h}</div></section>'''
    # ---- vignoble
    fv = b1.find(id='front-vineyard')
    vin = ''
    if fv is not None:
        names = fv.select_one('.names'); ct = fv.select_one('.content')
        if names is not None:
            for li in names.select('ul ul li'):
                k = COLORS.get(li.get_text(strip=True).lower())
                if k: addc(li, 'cc', 'c-' + k)
            for ul in names.select('ul ul'): addc(ul, 'cols')
        if ct is not None:
            h2 = ct.find('h2'); addc(h2, 't2')
            if h2 is not None: edo_last(h2)
            for a in ct.select('a.more'): addc(a, 'lk')
        vin = f'''<section class="sec hm-vin"><div class="wrap hm-vg"><div class="hm-names" data-iso>{inner(names) if names else ''}</div><div class="hm-vt" data-iso>{inner(ct) if ct else ''}</div></div></section>'''
        fv.extract()
    # ---- nos cépages, millésimes, accords, vies de vignerons : bento 4 couleurs
    fts = b1.select('.front-text')
    cols = ['beige', 'jaune', 'rose', 'rouge']
    cards = []
    for i, ft in enumerate(fts):
        ft.extract()
        ct = ft.select_one('.content'); th = ft.select_one('.thumb')
        for a in ct.select('a.more'):
            addc(a, 'lk')
            for svg in a.find_all('svg'): svg['aria-hidden'] = 'true'; addc(svg, 'arr')
        h2 = ct.find('h2')
        if h2 is not None: addc(h2, 'hm-h')
        cards.append(f'<div class="bx {cols[i % 4]} hm-card" id="{ft.get("id", "")}"><div class="hm-ct">{inner(ct)}</div><div class="hm-th">{inner(th) if th else ""}</div></div>')
    rest = prune(b1)
    rest_h = ('<div class="wrap" data-iso>' + H(rest) + '</div>') if rest.get_text(strip=True) or rest.find('img') else ''
    bento = f'<section class="sec hm-bento"><div class="wrap"><div class="bento4" data-iso>{"".join(cards)}</div></div></section>'
    return 'tpl-accueil', hero + vin + bento + rest_h

def tpl_email(p):
    body = C.rewrite(p['body_html'], SITE)
    s = S(body)
    for a in s.find_all('a', target='_blank'): a['rel'] = 'noopener'
    return f'''<!doctype html>
<html lang="{C.html_lang(p)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#FBF5EC">
{C.head_iso(p, SITE)}
<link rel="icon" href="{DA}/img/{FAV}">
<link rel="stylesheet" href="{DA}/email.css?v={VER}">
</head>
<body class="pb40-mail">
<div class="mb-band" aria-hidden="true"></div>
<div class="mb-wrap"><div class="mb-frame" data-iso>{str(s)}</div></div>
<div class="mb-band" aria-hidden="true"></div>
</body>
</html>'''

def tpl_404(lang='fr'):
    left = '''<ul class="single-nav"><li><a href="%s/">Planète Bordeaux</a><ul>%s</ul></li></ul>''' % (B, ''.join(
        '<li><a href="%s">%s</a></li>' % (esc(C.rewrite(h, SITE)), esc(l)) for h, l in (
            ('{{B}}/contact', 'Contact'), ('{{B}}/mentions-legales', 'Mentions légales'), ('{{B}}/plan-site', 'Plan du site'),
            ('{{B}}/cookies', 'Cookies'), ('{{B}}/politique-de-confidentialite', 'Politique de confidentialité'))))
    main = f'''<section class="e404"><div class="wrap e4-g">
<div class="e4-big" aria-hidden="true"><span>4</span><img src="{DA}/img/tampon.svg" alt="" width="200" height="200"><span>4</span></div>
<div class="e4-tx" data-iso><h2>Désolé, la page demandée n’existe pas.</h2>
<p>Vous pouvez utiliser le moteur de recherche ci-dessous pour rechercher un article dans le site.</p>
<form class="sform e4-f" action="{B}/" method="get" role="search" data-lang="fr"><input class="search-field" name="s" placeholder="Recherche" title="Recherche" type="search" value="" autocomplete="off"><button class="btn red" type="submit"><svg class="ico"><use href="#i-search"/></svg>Rechercher</button></form>
<div class="sres e4-res" aria-live="polite" data-empty="{esc(UI['fr']['no_res'])}"></div></div>
<aside class="e4-nav" data-iso>{left}</aside></div></section>'''
    head = '<title>  Page non trouvée</title>'
    fake = {'lang': 'fr', 'head': {'html_lang': 'fr-FR', 'alternates': []}, 'path': '/404'}
    return page_doc(fake, 'tpl-404', main, lang='fr', head=head, cur_path='')

# ---------------------------------------------------------------- ressources partagées
def write_assets():
    d = os.path.join(OUT, '_da'); os.makedirs(os.path.join(d, 'img'), exist_ok=True)
    css = read(os.path.join(HERE, 'style_da40.css'))
    open(os.path.join(d, 'da40.css'), 'w', encoding='utf-8').write(css)
    open(os.path.join(d, 'email.css'), 'w', encoding='utf-8').write(read(os.path.join(HERE, 'email_da40.css')))
    open(os.path.join(d, 'da40.js'), 'w', encoding='utf-8').write(read(os.path.join(HERE, 'script_da40.js')))
    open(os.path.join(d, 'edo-sz.ttf'), 'wb').write(edo_font_bytes())
    logo = LOGO.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1) if 'xmlns=' not in LOGO.split('>')[0] else LOGO
    logo = logo.replace('currentColor', '#020203')
    open(os.path.join(d, 'img', 'logo-bbs.svg'), 'w', encoding='utf-8').write(logo)
    open(os.path.join(d, 'img', 'tampon.svg'), 'w', encoding='utf-8').write(STAMP_SVG % bmark_paths())
    mime, data = client_image('c_favicon_couleur')
    if data:
        ext = {'image/png': 'png', 'image/webp': 'webp', 'image/jpeg': 'jpg'}.get(mime, 'png')
        global FAV
        FAV = 'favicon.' + ext
        open(os.path.join(d, 'img', FAV), 'wb').write(data)
    # index de recherche (titres des pages), chargé à la demande par la recherche de l'en-tête
    for lang in ('fr', 'en'):
        idx = []
        for p in pages:
            if p['status'] != 200 or p.get('tpl') == 'email' or p['lang'] != lang: continue
            t = (p['head'].get('title') or '').strip()
            if t: idx.append([t, B + p['path']])
        json.dump(idx, open(os.path.join(d, 'index-%s.json' % lang), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------------------------------------------------------------- build
DISPATCH = {
    'actualite': lambda p: tpl_article(p, 'actualite'),
    'evenement': lambda p: tpl_article(p, 'evenement'),
    'vigneron': lambda p: tpl_article(p, 'vigneron'),
    'recette': tpl_recette,
    'cepage': tpl_cepage,
    'liste': tpl_liste,
    'page': lambda p: tpl_leftnav(p, 'page'),
    'page-titre': lambda p: tpl_leftnav(p, 'page-titre'),
    'page-art': lambda p: tpl_leftnav(p, 'page-art'),
    'auteur': lambda p: tpl_leftnav(p, 'auteur'),
    'concours': lambda p: tpl_leftnav(p, 'concours'),
    'contact': tpl_contact,
    'millesimes': tpl_millesimes,
    'lexique': tpl_lexique,
    'accueil': tpl_accueil,
}

def build(only=None):
    if not only:
        C.clean_site(SITE)
        C.write_redirects(SITE, pages)
        write_assets()
    else:
        write_assets()
    n = 0; errs = []
    for p in pages:
        if p['status'] != 200: continue
        if only and p['path'] not in only and p.get('tpl') not in only: continue
        try:
            if p['tpl'] == 'email':
                doc = tpl_email(p)
            else:
                cls, main = DISPATCH[p['tpl']](p)
                doc = page_doc(p, cls, main)
            C.write(SITE, p['path'], doc); n += 1
        except Exception as e:
            import traceback; traceback.print_exc()
            errs.append((p['path'], repr(e)))
    if not only:
        f = os.path.join(OUT, '404', 'index.html'); os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, 'w', encoding='utf-8').write(tpl_404())
    print('da40 : %d pages écrites en %.1f s' % (n, time.time() - T0) + (' · erreurs : %d' % len(errs) if errs else ''))
    for e in errs[:10]: print('  ', e)

if __name__ == '__main__':
    build(sys.argv[1:] or None)
