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
import chrome_da40 as K

SITE = K.SITE_DA   # da40, ou da53 (build_da53.py)
FUSION = K.FUSION
if FUSION:
    import fusion53 as F53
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
def _sprite():
    m = re.search(r'(<svg width="0" height="0"[^>]*>\s*<defs>)(.*?)(</defs>\s*</svg>)', read(os.path.join(SRC, 'da40_src.html')), re.S)
    extra = ('<symbol id="i-tw" viewBox="0 0 24 24"><path d="M4 4l16 16M20 4L4 20" stroke-width="1.6"/></symbol>'
             '<symbol id="i-pi" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M10.6 8.2c3.6-1 6 1.2 5 4.3-.6 2-2.6 2.6-3.6 1.6M11.5 10.5L9 20"/></symbol>'
             '<symbol id="i-list" viewBox="0 0 24 24"><path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/></symbol>')
    return m.group(1) + m.group(2) + extra + m.group(3)
SPRITE = _sprite()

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
if K.ARBO:   # DA 54, remarques du 1er déc. : « producteurs » au lieu de « vignerons » dans la pop-up d'âge
    UI['fr']['gate_p'] = 'Ce site parle de vins, de producteurs et de dégustation. Il est réservé aux personnes majeures.'
    UI['en']['gate_p'] = UI['en']['gate_p'].replace('winegrowers', 'producers')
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
        if t.name in ('p', 'address', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li') and not t.find(True) and not t.get_text().replace('\xa0', '').strip():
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
pages, chrome = C.load(traduites=True)
import traduction_en as T
D_EN = T.charger()
BYPATH = {p['path']: p for p in pages}

def live_to_local(u):
    if not u: return u
    for host, pre in C.HOSTS:
        if u == host or u.startswith(host + '/'):
            r = pre + (u[len(host):] or '/')
            if r != '/' and r.endswith('/'): r = r.rstrip('/')
            return B + r
    return u

# ---------------------------------------------------------------- habillage : en-tête
def lang_links(page):
    alts = {a['hreflang']: live_to_local(a['href']) for a in (page.get('head') or {}).get('alternates', [])} if page else {}
    pro = page.get('site') == 'pro' if page else False
    fr = alts.get('fr') or B + ('/pro' if pro else '/')
    en = alts.get('en') or (B + page['en_path'] if page and page.get('en_path') else B + ('/pro/en' if pro else '/en'))
    return fr, en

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

def final(path):
    seen = 0
    while path in BYPATH and BYPATH[path]['status'] in (301, 302) and BYPATH[path].get('to') and seen < 5:
        to = live_to_local(BYPATH[path]['to']); path = to[len(B):] if to.startswith(B) else to; seen += 1
    return path

def page_syndicat():
    """Page de transition : uniquement des renvois vers les vraies pages, avec leurs vrais titres et descriptions."""
    rows = []
    cols = ['var(--beige)', 'var(--rouge)', 'var(--rose)', 'var(--jaune)', 'var(--sup)', 'var(--claret)']
    for i, pth in enumerate(('/pro/syndicat/presentation', '/pro/syndicat/services', '/pro/syndicat/delegues-cantonaux', '/pro/syndicat/chiffres-cles',
                             '/syndicat/histoire', '/syndicat/nos-appellations', '/syndicat/partenaires', '/pro/services/service-capsules',
                             '/pro/services/reglement-et-formulaires', '/pro/services/gdon/presentation', '/pro/services/boite-a-outils', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026')):
        q = BYPATH.get(final(pth))
        if not q or q['status'] != 200: continue
        t = re.split(r'\s+[|–-]\s+Planète Bordeaux', (q['head'].get('title') or '').strip())[0]
        d = next((m['content'] for m in q['head'].get('metas', []) if m['key'] == 'description'), '')
        rows.append('<a class="ty" href="%s%s" style="--c:%s"><svg class="rd"><use href="#raisin"/></svg><span><b>%s</b>%s</span><svg class="ico"><use href="#i-arrow"/></svg></a>' % (
            B, pth, cols[i % 6], esc(t), ('<span>%s</span>' % esc(d)) if d else ''))
    return f'''<section class="art-h"><div class="wrap"><div class="in"><nav class="crumb" aria-label="Fil d’Ariane"><a href="{B}/">Accueil</a><span aria-hidden="true">/</span><span>Le Syndicat</span></nav>
<h1>Le <span class="edo rv">Syndicat</span></h1></div></div></section>
<section class="sec" style="padding-top:clamp(28px,4vw,48px)"><div class="wrap"><div class="types syn-l">{''.join(rows)}</div>
<div class="btns" style="margin-top:32px"><a class="btn" href="{B}/pro"><svg class="ico"><use href="#i-user"/></svg>Espace adhérent</a><a class="btn line" href="{B}/pro/contact">Contacts</a></div></div></section>'''

def news(path, n=4):
    """Les dernières actualités réelles d'une liste du site actuel (ordre de la liste) : titre, lien, image, chapô."""
    p = BYPATH.get(path)
    if not p: return []
    arc = next((b for b in p['blocks'] if b['id'] == 'archive'), None)
    out = []
    for it in S(C.rewrite(arc['html'], SITE)).select('.item')[:n]:
        a = it.select_one('h3 a') or it.select_one('a.title'); im = it.select_one('.thumb img'); ex = it.select_one('.content p')
        if a is None: continue
        out.append({'href': a['href'], 'title': a.get_text(' ', strip=True), 'img': im.get('src') if im else '', 'alt': im.get('alt', '') if im else '',
                    'ex': ex.get_text(' ', strip=True) if ex else ''})
    return out

def exists(path):
    path = path.split('#')[0]
    return path in K.NEW_PAGES or (path in BYPATH and BYPATH[path]['status'] == 200)

def about_links(lang):
    fs = S(C.rewrite(chrome[lang]['footer_html'], SITE))
    return [(a.get_text(strip=True), a['href']) for a in fs.select('.about a')]

def footer_intro(k):
    p = S(C.rewrite(chrome[k]['footer_html'], SITE)).select_one('.logo p')
    return p.get_text(' ', strip=True) if p else ''

def nl_html(lang):
    fs = S(C.rewrite(chrome[lang]['footer_html'], SITE))
    nl = fs.select_one('.newsletter'); form = nl.find('form')
    h = nl.find('h4').get_text(strip=True)
    ok = form.select_one('.message.success p'); bad = form.select_one('.message.alert p')
    inp = form.select_one('#newsletter_email'); btn = form.find('button')
    lab = 'The Planète Bordeaux newsletter' if lang == 'en' else 'La lettre de Planète Bordeaux'
    return (f'<div class="nl ft-nl"><h3>{esc(lab)}</h3>'
            f'<form class="nlf" id="newsletter-form" name="newsletter-form" method="post" novalidate data-mq="{esc(UI["en" if lang == "en" else "fr"]["mq"])}">'
            f'<label class="sr" for="newsletter_email">{esc(h)}</label><div class="row"><input id="newsletter_email" name="newsletter_email" type="email" placeholder="{esc(inp.get("placeholder", ""))}" required autocomplete="email">'
            f'<button class="btn" type="submit">{esc(btn.get_text(strip=True))}</button></div>'
            f'<p class="msg ok" hidden>{esc(ok.get_text(strip=True)) if ok else ""}</p><p class="msg bad" hidden>{esc(bad.get_text(strip=True)) if bad else ""}</p></form></div>')

def probar(cur):
    ch = chrome['pro']; hs = S(C.rewrite(ch['header_html'], SITE))
    items = []
    for i, it in enumerate(ch['menu']):
        href = C.rewrite(it.get('href') or '', SITE); kids = it.get('children') or []
        on = cur and (cur == href or any(cur == C.rewrite(k.get('href') or '', SITE) for k in kids))
        sub = ''.join('<a href="%s"%s>%s</a>' % (esc(C.rewrite(k.get('href') or '', SITE)), ' aria-current="page"' if cur == C.rewrite(k.get('href') or '', SITE) else '', esc(k['label'])) for k in kids)
        items.append('<div class="pbi%s"><a class="pb1" href="%s">%s</a>%s</div>' % (' on' if on else '', esc(href), esc(it['label']), ('<div class="pbs">' + sub + '</div>') if sub else ''))
    sites = ''.join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(a['href']), esc(a.get_text(strip=True))) for a in hs.select('#menu-nos-sites a'))
    gp = hs.select_one('#push-gp a')
    gp_h = '<a class="pb-gp" href="%s">%s</a>' % (esc(gp['href']), esc(gp.get_text(' ', strip=True))) if gp else ''
    return f'''<nav class="probar" aria-label="Espace adhérent"><div class="wrap pb-in">
<a class="pb-home" href="{B}/pro"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>Espace adhérent</a>
<button class="pb-t" type="button" aria-expanded="false">Menu<svg class="ico" aria-hidden="true"><use href="#i-down"/></svg></button>
<div class="pb-menu">{''.join(items)}<div class="pb-tools"><details class="pb-sites"><summary>Nos sites</summary><div>{sites}</div></details>{gp_h}</div></div>
</div></nav>'''

def pro_footer_bits():
    fs = S(C.rewrite(chrome['pro']['footer_html'], SITE))
    about = [(a.get_text(strip=True), a['href']) for a in fs.select('.about a')]
    gl = fs.select('.newsletter h4')
    gla = gl[1].find_next('a') if len(gl) > 1 else None
    if gla is not None: about.append((gl[1].get_text(strip=True), gla['href']))
    return about

def page_doc(page, body_cls, main, lang=None, head=None, title_404=None, cur_path=None):
    lang = lang or page['lang']
    head = head if head is not None else C.head_iso(page, SITE)
    hl = C.html_lang(page) if page else lang
    path = cur_path if cur_path is not None else (page['path'] if page else '')
    fr, en = lang_links(page) if page and page.get('head') else (B + '/', B + '/en')
    if path in K.NEW_PAGES: fr, en = B + path, (B + '/en' if path in getattr(K, 'FR_SEUL', ()) else B + '/en' + path)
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
{K.header(lang, B + path if path else '', fr, en, exists)}
{probar(B + path) if path.startswith('/pro') else ''}
<main id="main">
{main}
</main>
{K.footer(lang, exists, pro_footer_bits() if path.startswith('/pro') else about_links(lang), nl_html('pro' if path.startswith('/pro') else lang), pro=path.startswith('/pro'), intro=footer_intro('pro' if path.startswith('/pro') else lang), promenu=chrome['pro']['menu'])}
{K.HUB}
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
    if kind != 'vigneron' and lead is None and content is not None:
        # visuel d'ouverture : la première image du contenu, si rien d'écrit ne la précède, passe dans l'en-tête de l'article
        for el in content.find_all(True, recursive=False):
            im = el if el.name == 'img' else el.find('img')
            if im is not None:
                if el.get_text(strip=True): break
                lead = (im.find_parent('a') if im.find_parent('a') in el.descendants or im.find_parent('a') is el else None) or im
                lead = lead.extract(); prune(content)
                for x in ([lead] if lead.name == 'img' else lead.find_all('img')): x.attrs.pop('loading', None); x['fetchpriority'] = 'high'
                break
            if el.get_text(strip=True): break
    content_h = inner(content) if content is not None else ''
    if content is not None: content.extract()
    if intro is not None: intro.extract()
    leftover = prune(root)
    left_h = inner(leftover) if leftover.get_text(strip=True) or leftover.find(['img', 'iframe', 'a']) else ''
    vis = ''
    if lead is not None and kind != 'vigneron':
        vis = f'<figure class="art-vis" data-iso><div class="ph">{H(lead)}</div></figure>'
    head = f'''<header class="art-h{' has-vis' if vis else ''}"><div class="wrap art-hg"><div class="in">{crumb_html(p)}<div data-iso class="art-t">{H(h1)}{''.join(str(m) for m in metas) if kind != 'evenement' else ''}</div></div>{vis}</div></header>'''
    lead_h = ''
    if lead is not None and kind == 'vigneron':
        lead_h = f'<figure class="vg-portrait" data-iso><div class="ph">{H(lead)}</div></figure>'
    aside = ''
    if kind == 'evenement' and metas:
        aside = f'''<aside class="prat"><p class="prat-t"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>{ui['prat']}</p><div class="prat-dl" data-iso>{''.join(str(m) for m in metas)}</div>{('<div class="gal" data-iso>' + ''.join(str(i) for i in rest_imgs) + '</div>') if rest_imgs else ''}</aside>'''
        rest_imgs = []
    elif rest_imgs:
        aside = f'''<aside class="prat gal-side"><p class="prat-t"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>{ui['photos']}</p><div class="gal" data-iso>{''.join(str(i) for i in rest_imgs)}</div></aside>'''
    if not aside and kind != 'vigneron':
        pro = p.get('site') == 'pro'
        lst = B + ('/pro/news-pro' if pro else ('/en/actualites' if lang == 'en' else '/actualites'))
        aside = f'''<aside class="prat art-side"><p class="prat-t"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>{'Espace adhérent' if pro else ('News' if lang == 'en' else 'Actualités')}</p>
<a class="lk" href="{lst}"><svg class="ico"><use href="#i-left"/></svg>{'All the news' if lang == 'en' else ('Toutes les actualités pro' if pro else 'Toutes les actualités')}</a>
{('<a class="lk" href="%s/pro/actus/bordeaux-info/linfo-des-bordeaux-2026">L’Info des Bordeaux</a><a class="lk" href="%s/pro/contact">Contacts</a>' % (B, B)) if pro else ('<a class="lk" href="%s/vous-etes">%s</a>' % (B, 'You are…' if lang == 'en' else 'Vous êtes…'))}</aside>'''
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
    if p['path'] == '/plan-site':
        # pages propres à la DA 40 (hors site actuel), listées en plus du plan d'origine
        li = ''.join('<a class="ty" href="%s%s" style="--c:var(--rouge)"><svg class="rd"><use href="#raisin"/></svg><span><b>%s</b><span>%s</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>' % (
            B, pth, esc(t.split(' – ')[0]), esc(d)) for pth, (t, d, *_r) in K.NEW_PAGES.items())
        after.append('<section class="sec" style="padding-bottom:0"><div class="wrap"><div class="sh"><div class="t2">Planète Bordeaux, en un coup d’<span class="edo rv">œil</span></div></div><div class="types">%s</div></div></section>' % li)
        groups = [('Actualités et revue de presse', ('actualite', 'evenement')), ('Accords mets et vins', ('recette',)), ('Vies de vignerons', ('vigneron',)),
                  ('Cépages', ('cepage',)), ('Listes et rubriques', ('liste',)), ('Pages du site', ('page', 'page-titre', 'page-art', 'auteur', 'contact', 'millesimes', 'lexique', 'concours', 'accueil')),
                  ('Lettres d’information', ('email',))]
        groups = [(l, t, 'www') for l, t in groups] + [('Espace adhérent : pages', ('page', 'accueil', 'contact', 'liste'), 'pro'), ('Espace adhérent : actualités', ('actualite',), 'pro'),
                                                       ('Espace adhérent : L’Info des Bordeaux et lettres', ('email',), 'pro')]
        det = []
        for lab, tpls, site_ in groups:
            items = sorted(((q['head'].get('title') or q['path']).strip() or q['path'], q['path'], q['lang']) for q in pages if q['status'] == 200 and q.get('tpl') in tpls and q.get('site', 'www') == site_)
            lis = ''.join('<li><a href="%s%s">%s</a>%s</li>' % (B, esc(pa), esc(t), ' <span class="tag">EN</span>' if lg == 'en' else '') for t, pa, lg in items)
            det.append('<details class="pidx"><summary><b>%s</b><span>%d pages</span></summary><ul>%s</ul></details>' % (esc(lab), len(items), lis))
        after.append('<section class="sec" style="padding-bottom:0"><div class="wrap"><div class="sh"><div class="t2">Toutes les <span class="edo rv">pages</span></div></div>%s</div></section>' % ''.join(det))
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
            if lo_h and lo.find('h1') is not None:
                h1 = lo.find('h1'); edo_last(h1)
                out.append(f'<section class="art-h ct-h"><div class="wrap"><div class="in" data-iso>{inner(prune(lo))}</div></div></section>'); lo_h = ''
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
    hero = home_hero(b0)
    return 'tpl-accueil', hero + home_rest(b1)

def home_hero(b0):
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
    return hero

def home_rest(b1):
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
    return vin + bento + rest_h

def infos_html(blk):
    """#informations du site pro (« Vos infos ») : bandeau beige de la DA."""
    r = S(C.rewrite(blk['html'], SITE)).find(True); clean(r)
    for a in r.select('a.contact'): addc(a, 'btn')
    for ul in r.select('ul'): addc(ul, 'inf-l')
    return f'<section class="infos"><div class="wrap"><div class="inf-in" data-iso>{inner(prune(r))}</div></div></section>'

def tpl_pro_home(p):
    lang = p['lang']
    b0 = S(C.rewrite(p['blocks'][0]['html'], SITE)); clean(b0)
    hero = home_hero(b0)
    out = [hero]
    for b in p['blocks'][1:]:
        r = S(C.rewrite(b['html'], SITE)).find(True)
        if b['id'] == 'front-services':
            clean(r)
            h2 = r.find('h2'); addc(h2, 't2')
            if h2 is not None: edo_last(h2)
            for sv in r.select('.service'): addc(sv, 'svc')
            fc = r.find(id='front-contact')
            if fc is not None:
                fc.extract(); addc(fc, 'bx', 'beige', 'fc-card')
                for a in fc.select('a.contact'): addc(a, 'btn')
            svs = [x.extract() for x in r.select('.svc')]
            lo = prune(r)
            out.append(f'''<section class="sec pro-svc"><div class="wrap"><div class="sh" data-iso>{H(h2.extract()) if h2 is not None and h2.parent is not None else H(h2)}</div>
<div class="svc-g"><div class="svc-l" data-iso>{''.join(str(x) for x in svs)}</div>{('<div data-iso>' + H(fc) + '</div>') if fc is not None else ''}</div>{('<div data-iso>' + H(lo) + '</div>') if lo.get_text(strip=True) else ''}</div></section>''')
        elif b['id'] == 'informations':
            out.append(infos_html(b))
        else:
            out.append(f'<div class="wrap" data-iso>{H(clean(r))}</div>')
    return 'tpl-accueil tpl-pro-home', ''.join(out)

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
<script>/* images introuvables sur le site actuel (src relatifs cassés) : masquées, le HTML de l'e-mail reste intact */document.querySelectorAll('img').forEach(function(i){{function k(){{i.style.display='none'}}if(i.complete&&!i.naturalWidth&&i.getAttribute('src'))k();else i.addEventListener('error',k)}});</script>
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
    if lang == 'en':
        # page introuvable de la version anglaise (servie pour les adresses /en/… inconnues)
        main = T.traduire_html(main, D_EN).replace('data-lang="fr"', 'data-lang="en"').replace('action="%s/"' % B, 'action="%s/en"' % B)
        head = '<title>  Page not found</title>'
        fake = {'lang': 'en', 'head': {'html_lang': 'en-GB', 'alternates': []}, 'path': '/en/404'}
        return page_doc(fake, 'tpl-404', main, lang='en', head=head, cur_path='')
    return page_doc(fake, 'tpl-404', main, lang='fr', head=head, cur_path='')

# ---------------------------------------------------------------- V4 : espace adhérent (site pro) dans la DA 40
# Textes, titres, liens et head iso ; images libres sur /pro (photos client de la DA, conformes Loi Evin).
PRO_SECTIONS = [  # (préfixe, rubrique du menu pro, photo de la DA, couleur)
    ('/pro/syndicat/presentation', 'Votre syndicat', 'c_inst_batimentplanetebordeaux', 'var(--beige)'),
    ('/pro/syndicat/services', 'Votre syndicat', 'c_salle_01_voile', 'var(--beige)'),
    ('/pro/syndicat/delegues', 'Votre syndicat', 'c_vigneron_03_vigneron', 'var(--beige)'),
    ('/pro/syndicat/chiffres', 'Votre syndicat', 'c_vignoble_brouillard_paysage_13_favoreat', 'var(--beige)'),
    ('/pro/services/service-capsules', 'Services à l’adhérent', 'c_cave_05_cave', 'var(--jaune)'),
    ('/pro/services/reglement', 'Services à l’adhérent', 'c_vignoble_02_raisin', 'var(--jaune)'),
    ('/pro/services/gdon', 'Services à l’adhérent', 'c_vignoble_06_raisin', 'var(--jaune)'),
    ('/pro/services/boite', 'Services à l’adhérent', 'c_vin_010_cuve', 'var(--jaune)'),
    ('/pro/en/services', 'Services à l’adhérent', 'c_cave_05_cave', 'var(--jaune)'),
    ('/pro/actus/bordeaux-info', 'L’Info des Bordeaux', 'c_vignoble_brouillard_crepuscule_01_favoreat', 'var(--rouge)'),
    ('/pro/author', 'L’Info des Bordeaux', 'c_vignoble_brouillard_crepuscule_01_favoreat', 'var(--rouge)'),
    ('/pro/newscategory', 'Actualités', 'c_vignoble_recolte_main_12_favoreat', 'var(--rose)'),
    ('/pro/news-pro', 'Actualités', 'c_vignoble_recolte_main_12_favoreat', 'var(--rose)'),
    ('/pro/en/news-pro', 'Actualités', 'c_vignoble_recolte_main_12_favoreat', 'var(--rose)'),
    ('/pro/contact', 'Contacts', 'c_inst_planete_bordeaux', 'var(--rose)'),
    ('/pro', '', 'c_vignoble_03_raisin', 'var(--beige)'),
]
def pro_section(path):
    for pre, lab, img, col in PRO_SECTIONS:
        if path == pre or path.startswith(pre):
            return lab, img, col
    return '', 'c_vignoble_03_raisin', 'var(--beige)'

def pro_menu_href(label):
    for it in chrome['pro']['menu']:
        if it['label'] == label: return C.rewrite(it['href'], SITE)
    return B + '/pro'

def pro_hero(path, region_html, label=None):
    """En-tête des pages de l'espace adhérent : fil, titre (région iso), photo de la DA en tuile, tampon, bande 4 couleurs."""
    lab, img, col = pro_section(path)
    lab = label or lab
    crumb = '<nav class="crumb" aria-label="Fil d’Ariane"><a href="%s/pro">Espace adhérent</a>%s</nav>' % (
        B, ('<span aria-hidden="true">/</span><a href="%s">%s</a>' % (esc(pro_menu_href(lab)), esc(lab))) if lab and lab != 'Actualités' else (
            '<span aria-hidden="true">/</span><a href="%s/pro/news-pro">Actualités</a>' % B if lab == 'Actualités' else ''))
    return f'''<section class="pp-hero" style="--c:{col}"><div class="wrap pp-g">
<div class="pp-tx">{crumb}{region_html}</div>
<div class="pp-ph"><img src="{K.img_url(img)}" alt="" width="1600" height="1067" fetchpriority="high"><img class="pp-stamp" src="{DA}/img/tampon.svg" alt="" width="130" height="130"></div>
</div><span class="pp-band" aria-hidden="true"></span></section>'''

DOC_EXT = re.compile(r'\.(pdf|docx?|xlsx?|zip|pptx?)(\?|$)', re.I)

def pro_dress(rc):
    """Composants DA sur le contenu pro (sans toucher au texte) : documents, chiffres-clés, membres, lettres, frise."""
    for a in rc.find_all('a', href=True):
        if DOC_EXT.search(a['href']):
            addc(a, 'doc-a'); a['data-ext'] = DOC_EXT.search(a['href']).group(1).lower()
    for li in rc.find_all('li'):
        if li.find('a', class_='doc-a'): addc(li, 'doc-li')
    for ul in rc.find_all('ul'):
        if ul.find('li', class_='doc-li'): addc(ul, 'docs-l')
    for f in rc.select('.figure'):
        addc(f, 'kfig')
        for im in f.select('.thumb img'): addc(im, 'kpic')
    for im in rc.select('.diagram img'): addc(im, 'zoomable')
    figs = rc.select('.kfig')
    if figs:
        w = rc.new_tag('div'); w['class'] = ['kfig-g']
        figs[0].insert_before(w)
        for f in figs: w.append(f.extract())
    mem = rc.select('.member')
    for m in mem: addc(m, 'mbr')
    for grp in _runs(rc, 'mbr'):
        w = rc.new_tag('div'); w['class'] = ['mbr-g']; grp[0].insert_before(w)
        for m in grp: w.append(m.extract())
    iss = rc.select('.issue')
    for i in iss:
        addc(i, 'iss')
        for im in i.find_all('img'): im.decompose()
        for a in i.select('a.download'): addc(a, 'btn', 'line')
    for grp in _runs(rc, 'iss'):
        w = rc.new_tag('div'); w['class'] = ['iss-g'] + (['long'] if any(len(x.get_text(' ', strip=True)) > 60 for x in grp) else []); grp[0].insert_before(w)
        for m in grp: w.append(m.extract())
    for tw in rc.select('.timeline-date-wrapper'): addc(tw, 'tl')
    for d in rc.select('.department'): addc(d, 'dept')
    for m in rc.select('.metas'): addc(m, 'kv')
    return rc

def _runs(rc, cls):
    """Suites d'éléments frères consécutifs portant une classe (pour les regrouper en grille)."""
    out = []; seen = set()
    for el in rc.select('.' + cls):
        if id(el) in seen: continue
        grp = [el]; seen.add(id(el)); n = el.find_next_sibling()
        while n is not None and (cls in (n.get('class') or []) or (n.name == 'div' and not n.get_text(strip=True) and not n.find(True))):
            if cls in (n.get('class') or []): grp.append(n); seen.add(id(n))
            n = n.find_next_sibling()
        out.append(grp)
    return out

def tpl_pro_page(p):
    lang = p['lang']
    b = S(C.rewrite(p['blocks'][0]['html'], SITE)); r = b.find(True); clean(r)
    ln = r.find(id='left-nav')
    if ln is not None: ln.extract(); ln.attrs.pop('id', None)
    rc = r.find(id=re.compile(r'^right-content')) or r
    forms_mark(rc)
    # le titre et le chapô passent dans l'en-tête (ils sont déjà en tête de l'ordre des titres)
    h1 = rc.find('h1')
    head_bits = []
    first_h = rc.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
    if h1 is not None and first_h is h1:
        h1.extract(); edo_last(h1); head_bits.append(h1)
        for im in rc.find_all('img', class_='thumb', recursive=False): im.decompose()
        ex = rc.find('div', class_='excerpt', recursive=False)
        if ex is not None: addc(ex.extract(), 'lead'); head_bits.append(ex)
    pro_dress(rc)
    body = inner(rc) if rc is not r else inner(prune(r))
    if rc is not r:
        rc.extract(); lo = prune(r)
        if lo.get_text(strip=True) or lo.find(['img', 'iframe', 'form']): body += inner(lo)
    hero = pro_hero(p['path'], '<div class="pp-t" data-iso>%s</div>' % ''.join(str(x) for x in head_bits) if head_bits else '<p class="pp-k">%s</p>' % esc(pro_section(p['path'])[0] or 'Espace adhérent'))
    bs = S(body)
    noc = not bs.get_text(strip=True) and not bs.find(['img', 'iframe', 'form'])
    nav = ''
    if ln is not None:
        nav = f'''<aside class="lnav pp-nav" aria-label="Dans cette rubrique"><button class="lnav-t" type="button" aria-expanded="false"><svg class="ico" aria-hidden="true"><use href="#i-list"/></svg>Dans cette rubrique<svg class="ico dn" aria-hidden="true"><use href="#i-down"/></svg></button>
<div class="lnav-in" data-iso>{inner(prune(ln))}</div></aside>'''
    grid = f'<div class="wrap lp-g pp-body{" noc" if noc and ln is not None else ""}{"" if ln is not None else " noln"}">{nav}<div class="lp-main prose pp-prose" data-iso>{body}</div></div>'
    return 'tpl-pro tpl-pro-page', hero + f'<div class="lp">{grid}</div>'

def tpl_pro_liste(p):
    """Listes de l'espace adhérent : le titre de la liste passe dans l'en-tête, les filtres en puces, « à la une » en grand."""
    ui = UI[p['lang']]
    r = S(C.rewrite(p['blocks'][0]['html'], SITE)).find(True); clean(r)
    h1 = r.find('h1')
    if h1 is not None: h1.extract(); edo_last(h1)
    flt = ''
    form = r.find('form', id='filters')
    if form is not None:
        d = S('<div></div>').div; d.append(form.extract()); flt = filter_html(d, p)
    for it in r.select('.item'): card_item(it)
    more = r.find(id='more')
    if more is not None: addc(more, 'btn', 'line'); addc(more.parent, 'more-w')
    js = r.select_one('.jscroll')
    if js is not None: addc(js, 'arch-g')
    nr = r.select_one('.no-result')
    if nr is not None: addc(nr, 'no-res')
    hero = pro_hero(p['path'], ('<div class="pp-t" data-iso>%s</div>' % H(h1)) if h1 is not None else '<p class="pp-k">Espace adhérent</p>', 'Actualités')
    arch = f'<section class="arch new"><div class="wrap"><div class="arch-in" data-iso>{inner(prune(r))}</div><p class="flt-note" hidden>{ui["mq_f"]}</p></div></section>'
    return 'tpl-pro tpl-pro-liste tpl-liste', hero + flt + arch

def tpl_pro_article(p):
    cls, main = tpl_article(p, 'actualite')
    return 'tpl-pro tpl-pro-article ' + cls, main

def tpl_pro_contact(p):
    cls, main = tpl_contact(p)
    main = re.sub(r'<section class="art-h ct-h"><div class="wrap"><div class="in" data-iso>(.*?)</div></div></section>',
                  lambda m: pro_hero(p['path'], '<div class="pp-t" data-iso>' + m.group(1) + '</div>'), main, count=1, flags=re.S)
    return 'tpl-pro tpl-pro-contact ' + cls, main

# lettres : numéro et date de chaque newsletter, d'après les pages « L’Info des Bordeaux » de l'année
ISSUES = {}
def index_issues():
    for q in pages:
        if q.get('site') != 'pro' or q['status'] != 200 or '/bordeaux-info/' not in q['path']: continue
        s = S(C.rewrite(q['blocks'][0]['html'], SITE))
        for it in s.select('.issue'):
            a = it.find('a', href=True); h = it.find(['h3', 'h2'])
            if a and h: ISSUES[a['href'].replace(B, '', 1)] = (h.get_text(' ', strip=True), B + q['path'], q['blocks'] and re.sub(r'^.*?(\d{4})$', r'\1', q['path']))

def tpl_pro_email(p):
    body = C.rewrite(p['body_html'], SITE)
    s = S(body)
    for a in s.find_all('a', target='_blank'): a['rel'] = 'noopener'
    iss = ISSUES.get(p['path'])
    title = iss[0] if iss else (p['head'].get('title') or '').strip()
    back = iss[1] if iss else pro_menu_href('L’Info des Bordeaux')
    year = ('L’Info des Bordeaux ' + iss[2]) if iss else 'L’Info des Bordeaux'
    main = f'''<section class="mail-h"><div class="wrap mail-hg">
<div><nav class="crumb" aria-label="Fil d’Ariane"><a href="{B}/pro">Espace adhérent</a><span aria-hidden="true">/</span><a href="{esc(back)}">{esc(year)}</a></nav>
<p class="mail-k"><span class="tag" style="--c:var(--rouge);--tc:#fff">Lettre d’information</span></p>
<p class="mail-t">{esc(title)}</p></div>
<a class="btn line" href="{esc(back)}"><svg class="ico"><use href="#i-left"/></svg>Retour à la liste</a></div></section>
<section class="mail-b"><div class="wrap"><div class="mail-frame" data-iso>{str(s)}</div></div></section>'''
    return page_doc(p, 'tpl-pro tpl-pro-mail', main)

PRO_HOME_IMG = ['c_inst_president_3', 'c_vignoble_brouillard_crepuscule_01_favoreat', 'c_vigneron_03_vigneron']
PRO_SVC_IMG = {'service-capsules': 'c_cave_05_cave', 'reglement': 'c_vignoble_02_raisin', 'gdon': 'c_vignoble_06_raisin', 'boite': 'c_vin_010_cuve'}

def tpl_pro_home_v4(p):
    """Accueil de l'espace adhérent : collage de la DA (diaporama d'origine), services en bento photo, contact, actualités et lettres."""
    lang = p['lang']
    b0 = S(C.rewrite(p['blocks'][0]['html'], SITE)); clean(b0)
    sl = b0.find(id='home-slider')
    slides = sl.select('.carousel-inner > .item') if sl else []
    tabs = sl.select('.carousel-menu a') if sl else []
    pe = b0.find(id='push-event')
    tiles = []
    for i, it in enumerate(slides):
        a = it.find('a')
        if a is None: continue
        for im in a.find_all('img'): im.decompose()
        img = BeautifulSoup('<img src="%s" alt="" width="1600" height="1067"%s>' % (K.img_url(PRO_HOME_IMG[i % 3]), ' fetchpriority="high"' if i == 0 else ' loading="lazy"'), 'html.parser').img
        a.append(img); a['class'] = ['pt-a']
        cap = tabs[i] if i < len(tabs) else None
        if cap is not None:
            cap['class'] = ['pt-cap']; cap['data-go'] = a.get('href', '')
        tiles.append(f'<figure class="ptile pt{i}">{str(a)}{str(cap) if cap is not None else ""}</figure>')
    for extra in tabs[len(slides):]: tiles.append(str(extra))
    pe_h = ''
    if pe is not None:
        pt = pe.select_one('.thumb'); pc = pe.select_one('.content')
        if pt is not None:
            for im in pt.find_all('img'): im.decompose()
            for a in pt.find_all('a'): a.append(BeautifulSoup('<img src="%s" alt="" loading="lazy" width="1067" height="1600">' % K.img_url('c_vin_052_packshot'), 'html.parser').img)
        for a in pc.select('a'): addc(a, 'btn', 'white')
        pe_h = f'<div class="pk-card on-red{"" if pc.get_text(strip=True) else " empty"}" data-iso><div class="pk-tx">{inner(pc)}</div><div class="pk-ph">{inner(pt) if pt is not None else ""}</div></div>'
    hero = f'''<section class="ph-hero"><div class="wrap">
<div class="ph-top"><p class="ph-t">Espace <span class="edo rv">adhérent</span></p>
<p class="ph-sub">Syndicat viticole des AOC Bordeaux &amp; Bordeaux Supérieur · Crémant de Bordeaux · Fine Bordeaux</p></div>
<div class="ph-g{' notiles' if not slides else ''}"><div class="ph-col{' empty' if not slides else ''}" data-iso>{''.join(tiles)}</div>{pe_h}
<img class="ph-stamp" src="{DA}/img/tampon.svg" alt="" width="160" height="160"></div></div></section>'''
    out = [hero]
    for b in p['blocks'][1:]:
        r = S(C.rewrite(b['html'], SITE)).find(True)
        if b['id'] == 'front-services':
            clean(r)
            h2 = r.find('h2'); addc(h2, 't2')
            if h2 is not None: edo_last(h2); h2.extract()
            fc = r.find(id='front-contact')
            if fc is not None: fc.extract(); addc(fc, 'pc-card')
            for a in (fc.select('a.contact') if fc is not None else []):
                addc(a, 'btn', 'red')
                for im in a.find_all('img'): im.decompose()
            cols = ['beige', 'jaune', 'rose', 'rouge']
            cards = []
            for i, sv in enumerate(r.select('.service')):
                sv.extract(); addc(sv, 'svc2', cols[i % 4])
                href = (sv.find('a') or {}).get('href', '')
                key = next((v for k, v in PRO_SVC_IMG.items() if k in href), 'c_vignoble_04_raisin')
                for im in sv.find_all('img'): im.replace_with(BeautifulSoup('<img src="%s" alt="" loading="lazy" width="1600" height="1067">' % K.img_url(key), 'html.parser').img)
                cards.append(str(sv))
            lo = prune(r)
            empty = not cards and not (fc is not None and fc.get_text(strip=True))
            out.append(f'''<section class="sec pro-svc2{' empty' if empty else ''}"><div class="wrap"><div class="sh" data-iso>{H(h2)}</div>
<div class="svc2-g"><div class="svc2-l" data-iso>{''.join(cards)}</div>{('<div class="pc-w" data-iso>' + H(fc) + '</div>') if fc is not None else ''}</div>{('<div data-iso>' + H(lo) + '</div>') if lo.get_text(strip=True) else ''}</div></section>''')
        elif b['id'] == 'informations':
            # « Vos infos » + les vraies dernières actualités pro et les lettres par année (renvois hors contenu iso)
            nw = news('/pro/news-pro' if lang != 'en' else '/pro/en/news-pro', 3)
            cards = ''.join('<a class="rc" href="%s"><div class="ph">%s</div><span class="tag sal" style="justify-self:start">Actualité pro</span><h3>%s</h3><p>%s</p></a>' % (
                esc(n['href']), ('<img src="%s" alt="" loading="lazy">' % esc(n['img'])) if n['img'] else '', esc(n['title']), esc(n['ex'][:150] + ('…' if len(n['ex']) > 150 else ''))) for n in nw)
            years = ''.join('<a class="yr" href="%s%s"><span>L’Info des Bordeaux</span><b>%s</b></a>' % (B, q, q[-4:]) for q in ('/pro/actus/bordeaux-info/linfo-des-bordeaux-2026', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2025', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2024', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2023') if q in BYPATH)
            out.append(f'''<section class="sec ph-news" style="padding-top:0"><div class="wrap"><div class="sh"><p class="t2">Les actus de l’<span class="edo rv">espace</span></p><a class="lk" href="{B}/pro/news-pro">Toutes les actualités pro <svg class="ico"><use href="#i-arrow"/></svg></a></div>
<div class="rel-g rel3">{cards}</div><div class="yrs-l">{years}</div></div></section>''')
            out.append(infos_html(b))
        else:
            out.append(f'<div class="wrap" data-iso>{H(clean(r))}</div>')
    return 'tpl-pro tpl-pro-home', ''.join(out)

# ---------------------------------------------------------------- ressources partagées
def write_assets():
    d = os.path.join(OUT, '_da'); os.makedirs(os.path.join(d, 'img'), exist_ok=True)
    open(os.path.join(d, 'da40.css'), 'w', encoding='utf-8').write(K.css())
    open(os.path.join(d, 'email.css'), 'w', encoding='utf-8').write(read(os.path.join(HERE, 'email_da40.css')))
    open(os.path.join(d, 'da40.js'), 'w', encoding='utf-8').write(K.js())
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
        idx = [[t.split(' – ')[0], B + pth] for pth, (t, *_r) in K.NEW_PAGES.items()]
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

PRO_TPL = {'accueil': lambda p: tpl_pro_home_v4(p), 'page': lambda p: tpl_pro_page(p), 'liste': lambda p: tpl_pro_liste(p),
           'actualite': lambda p: tpl_pro_article(p), 'contact': lambda p: tpl_pro_contact(p)}

def build(only=None):
    index_issues()
    if not only:
        C.clean_site(SITE)
        red = C.write_redirects(SITE, pages)
        red['/service-capsules'] = {'status': 301, 'to': '/pro/services/service-capsules'}
        json.dump(red, open(os.path.join(OUT, '_redirects.json'), 'w'), ensure_ascii=False, indent=0)
        write_assets()
    else:
        write_assets()
    n = 0; errs = []
    for p in pages + C.ameliorees(pages):   # + pages « contenu amélioré » (?contenu=ameliore)
        if p['status'] != 200: continue
        if only and p['path'] not in only and p.get('tpl') not in only: continue
        try:
            if p['tpl'] == 'vide':
                C.write(SITE, p['path'], ''); n += 1; continue
            info = [b for b in p.get('blocks', []) if b['id'] == 'informations']
            if info and p['tpl'] not in ('accueil',):
                p = dict(p, blocks=[b for b in p['blocks'] if b['id'] != 'informations'])
            if p.get('site') == 'pro' and p['tpl'] == 'email':
                doc = tpl_pro_email(p)
            elif p['tpl'] == 'email':
                doc = tpl_email(p)
            elif p.get('site') == 'pro' and p['tpl'] in PRO_TPL:
                cls, main = PRO_TPL[p['tpl']](p)
                if info and p['tpl'] != 'accueil': main += ''.join(infos_html(b) for b in info)
                if FUSION: cls, main = F53.apres_page(p, cls, main, p.get('lang') or 'fr')
                doc = page_doc(p, cls + ' site-pro', main)
            elif p['path'] == '/':
                doc = page_doc(p, 'tpl-home', K.home_main(news('/actualites', 10 if K.ARBO else 9 if FUSION else 4), news('/pro/news-pro', 4)))
            elif p['path'] == '/en':
                # accueil anglais = accueil de la DA, textes traduits
                doc = page_doc(p, 'tpl-home', T.traduire_html(K.home_main(news('/actualites', 10 if K.ARBO else 9 if FUSION else 4), news('/pro/news-pro', 4)), D_EN))
            else:
                cls, main = DISPATCH[p['tpl']](p)
                if info and p['tpl'] != 'accueil': main += ''.join(infos_html(b) for b in info)
                if FUSION: cls, main = F53.apres_page(p, cls, main, p.get('lang') or 'fr')
                doc = page_doc(p, cls + (' site-pro' if p.get('site') == 'pro' else ''), main)
            C.write(SITE, p['path'], doc); n += 1
        except Exception as e:
            import traceback; traceback.print_exc()
            errs.append((p['path'], repr(e)))
    fns = {'/la-cave-des-bordeaux': K.page_cave, '/location-de-salles': K.page_salles, '/vous-etes': K.page_vous, '/le-syndicat': page_syndicat}
    for pth, (title, desc, _fn, cls) in K.NEW_PAGES.items():
        fn = fns.get(pth) or _fn
        head = '<title>%s</title>\n<meta name="description" content="%s">' % (esc(title), esc(desc))
        fake = {'lang': 'fr', 'head': {'html_lang': 'fr-FR', 'alternates': []}, 'path': pth}
        main = fn()
        if FUSION: main = F53.apres_da(pth, main, 'fr')
        C.write(SITE, pth, page_doc(fake, cls, main, lang='fr', head=head, cur_path=pth)); n += 1
        if pth in getattr(K, 'FR_SEUL', ()): continue   # pages de la DA 54 réservées aux producteurs : en français seulement
        # version anglaise : mêmes blocs, textes traduits (traductions_en/)
        fe = {'lang': 'en', 'head': {'html_lang': 'en-GB', 'alternates': [{'hreflang': 'fr', 'href': C.LIVE + pth}, {'hreflang': 'en', 'href': C.LIVE + '/en' + pth}]}, 'path': '/en' + pth}
        C.write(SITE, '/en' + pth, page_doc(fe, cls, T.traduire_html(main, D_EN), lang='en', head=T.traduire_head(head, D_EN), cur_path='/en' + pth)); n += 1
    if not only:
        f = os.path.join(OUT, '404', 'index.html'); os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, 'w', encoding='utf-8').write(tpl_404())
        C.write(SITE, '/en/404', tpl_404('en'))
    K.export_images(os.path.join(OUT, '_da', 'img'))
    print(SITE + ' : %d pages écrites en %.1f s' % (n, time.time() - T0) + (' · erreurs : %d' % len(errs) if errs else ''))
    for e in errs[:10]: print('  ', e)

if __name__ == '__main__':
    build(sys.argv[1:] or None)
