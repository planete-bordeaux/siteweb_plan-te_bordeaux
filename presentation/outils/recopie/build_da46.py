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
    """https://www.planete-bordeaux.fr/x -> /da46/x"""
    if not u: return u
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
        for a in ('align', 'valign', 'bgcolor', 'border', 'cellpadding', 'cellspacing', 'data-canvas-width', 'data-placeholder', 'dir', 'data-mce-fragment', 'frameborder'):
            if t.has_attr(a) and t.name not in ('table', 'td', 'tr', 'th'): del t[a]
        if t.name == 'img':
            n_img += 1
            if n_img > lazy_after: t['loading'] = 'lazy'
            if t.has_attr('fetchpriority') and n_img > lazy_after: del t['fetchpriority']
            t['decoding'] = 'async'
            if '/wp-content/themes/' in (t.get('src') or ''): t['class'] = (t.get('class') or []) + ['theme-ico']
        elif t.name == 'iframe':
            t['loading'] = 'lazy'
            if not (t.parent and 'vid' in (t.parent.get('class') or [])):
                w = root.new_tag('div', attrs={'class': 'vid'}); t.wrap(w)
        elif t.name == 'p' and is_blank(t):
            t['class'] = (t.get('class') or []) + ['sp']
        elif t.name == 'div' and not t.attrs and not t.find(True) and not t.get_text(strip=True):
            # div vide sans attribut (clearfix nettoyé) : sans texte ni image, on peut l'ôter
            t.decompose()
    return root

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
PAGES, CHROME = C.load()

def page_title(p):
    t = (p['head'].get('title') or '').strip()
    if t: return re.sub(r'\s+', ' ', t)
    for b in p.get('blocks') or []:
        m = re.search(r'<h1[^>]*>(.*?)</h1>', b['html'], re.S)
        if m: return re.sub(r'\s+', ' ', soup(m.group(1)).get_text(' ')).strip()
    return p['path']

# ------------------------------------------------------------------ en-tête, menu, pied
SVG = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6"/></symbol>
<symbol id="i-prev" viewBox="0 0 24 24"><path d="M19 12H6M11 6l-6 6 6 6"/></symbol>
<symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/></symbol>
<symbol id="i-menu" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></symbol>
<symbol id="i-close" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></symbol>
<symbol id="i-down" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></symbol>
<symbol id="i-ext" viewBox="0 0 24 24"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></symbol>
<symbol id="i-cave" viewBox="0 0 24 24"><path d="M8 3h8l-.6 6.2A3.4 3.4 0 0 1 12 12.4 3.4 3.4 0 0 1 8.6 9.2z"/><path d="M12 12.4V20M8.5 20h7"/></symbol>
<symbol id="i-cal" viewBox="0 0 24 24"><rect x="4" y="5" width="16" height="15" rx="1.5"/><path d="M4 10h16M8.5 3v4M15.5 3v4"/></symbol>
<symbol id="i-pin" viewBox="0 0 24 24"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.4"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></symbol>
<symbol id="i-play" viewBox="0 0 24 24"><path d="M8 5.5v13l10.5-6.5z"/></symbol>
<symbol id="i-list" viewBox="0 0 24 24"><path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/></symbol>
</svg>'''

def ico(name, cls='ico'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, name)

def lang_links(p):
    alts = {a['hreflang']: live_to_path(a['href']) for a in (p.get('head') or {}).get('alternates', [])}
    fr = alts.get('fr') or B + '/'
    en = alts.get('en') or B + '/en'
    return fr, en

def header(p, lang):
    ui = UI[lang]; ch = CHROME[lang]
    home = B + ('/en' if lang == 'en' else '/')
    cur = p.get('path', '').split('?')[0]
    def is_cur(href):
        h = C.rewrite(href, SITE)[len(B):] or '/'
        h = h.split('?')[0]
        return h != '/' and (cur == h or cur.startswith(h + '/'))
    nav, mnav = [], []
    for i, it in enumerate(ch['menu']):
        href = esc(C.rewrite(it['href'], SITE)); lab = esc(it['label'])
        sq = '<i class="sq" style="--c:%s"></i>' % MENU_SQ[i % 4]
        kids = it.get('children') or []
        on = ' aria-current="page"' if is_cur(it['href']) or any(is_cur(k['href']) for k in kids if '?' not in k['href']) else ''
        if kids:
            sub = ''.join('<li><a href="%s">%s</a></li>' % (esc(C.rewrite(k['href'], SITE)), esc(k['label'])) for k in kids)
            nav.append('<div class="nv has-sub"><a class="nv-a" href="%s"%s>%s%s</a><button class="dd" type="button" aria-expanded="false" aria-label="%s : %s">%s</button><ul class="sub">%s</ul></div>'
                       % (href, on, sq, lab, ui['sub'], lab, ico('down'), sub))
            msub = ''.join('<li><a href="%s">%s</a></li>' % (esc(C.rewrite(k['href'], SITE)), esc(k['label'])) for k in kids)
            mnav.append('<div class="m-it"><a class="m-a" href="%s">%s%s</a><ul class="m-sub">%s</ul></div>' % (href, sq, lab, msub))
        else:
            nav.append('<div class="nv"><a class="nv-a" href="%s"%s>%s%s</a></div>' % (href, on, sq, lab))
            mnav.append('<div class="m-it"><a class="m-a" href="%s">%s%s</a></div>' % (href, sq, lab))
    # outils actuels : Cave des 1001 Châteaux, FR / EN, site pro, recherche
    hs = soup(ch['header_html'])
    cave = hs.select_one('#menu-nos-sites a')
    cave_h, cave_l = (esc(C.rewrite(cave['href'], SITE)), esc(cave.get_text(strip=True))) if cave else (B + '/boutique', 'Cave des 1001 Châteaux')
    pro = hs.select_one('#push-gp a')
    pro_h = esc(pro['href']) if pro else 'https://pro.planete-bordeaux.fr/'
    pro_l = esc(pro.get_text(' ', strip=True)) if pro else ui['pro']
    fr, en = lang_links(p)
    lng = '<span class="lng" role="group" aria-label="%s"><a href="%s" hreflang="fr" lang="fr"%s>FR</a><a href="%s" hreflang="en" lang="en"%s>EN</a></span>' % (
        ui['lang'], esc(fr), ' aria-current="true"' if lang == 'fr' else '', esc(en), ' aria-current="true"' if lang == 'en' else '')
    return f'''<a class="sr skip" href="#contenu">{ui['skip']}</a>
<header class="hdr" id="hdr">
 <div class="wrap">
  <a class="brand" href="{home}" aria-label="{ui['home']}"><img class="lg-bbs" src="{B}/_da/img/c_logo_bbs.webp" alt="" width="1400" height="672"><span class="nm"><b>Planète Bordeaux</b></span></a>
  <nav class="nav" aria-label="{ui['nav']}">{''.join(nav)}</nav>
  <div class="tools">
   <a class="tl tl-cave" href="{cave_h}">{ico('cave')}<span>{cave_l}</span></a>
   {lng}
   <button class="ib" id="srchBtn" type="button" aria-label="{ui['search']}" aria-expanded="false" aria-controls="srch">{ico('search')}</button>
   <a class="btn red sm vbtn" href="{pro_h}">{pro_l}</a>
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
 {''.join(mnav)}
 <div class="m-tools">
  <a class="btn red" href="{pro_h}">{pro_l} {ico('ext')}</a>
  <a class="btn line" href="{cave_h}">{ico('cave')}{cave_l}</a>
  <button class="btn line" type="button" id="mSearch">{ico('search')}{ui['search']}</button>
  {lng}
 </div>
</nav>'''

def footer(lang):
    ui = UI[lang]
    f = soup(C.rewrite(CHROME[lang]['footer_html'], SITE))
    logo_a = f.select_one('.logo a')
    home = esc(logo_a['href']) if logo_a else B + '/'
    txt = f.select_one('.logo p')
    cols = []
    about = f.select_one('.about')
    if about:
        cols.append('<div><h4>%s</h4><ul>%s</ul></div>' % (esc(about.h4.get_text()), ''.join(
            '<li><a href="%s">%s</a></li>' % (esc(a['href']), esc(a.get_text(strip=True))) for a in about.find_all('a', href=True))))
    soc = f.select_one('.social')
    if soc:
        cols.append('<div><h4>%s</h4><ul>%s</ul></div>' % (esc(soc.h4.get_text()), ''.join(
            '<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (esc(a['href']), esc(a.get_text(strip=True))) for a in soc.find_all('a', href=True))))
    nl = f.select_one('.newsletter')
    if nl:
        h4s = nl.find_all('h4')
        ok = nl.select_one('.message.success p'); bad = nl.select_one('.message.alert p')
        inp = nl.select_one('input#newsletter_email')
        ph = esc(inp.get('placeholder', '')) if inp else ''
        btn = nl.find('button')
        form = f'''<form class="fnl" novalidate data-nl>
     <div class="row"><label class="sr" for="nlm">{h4s[0].get_text()}</label><input id="nlm" name="newsletter_email" type="email" placeholder="{ph}" autocomplete="email" required><button class="btn red sm" type="submit">{esc(btn.get_text(strip=True)) if btn else 'OK'}</button></div>
     <p class="msg ok" role="status" hidden>{ico('check')}<span>{esc(ok.get_text(strip=True)) if ok else ''}</span></p>
     <p class="msg bad" role="alert" hidden>{esc(bad.get_text(strip=True)) if bad else ''}</p>
     <p class="msg mq" hidden>{ui['maquette']}</p>
    </form>'''
        cols.append('<div><h4>%s</h4>%s</div>' % (esc(h4s[0].get_text()), form))
        if len(h4s) > 1:
            a = h4s[1].find_next('a', href=True)
            cols.append('<div><h4>%s</h4><a class="lk" href="%s"%s>%s %s</a></div>' % (
                esc(h4s[1].get_text()), esc(a['href']), ' target="%s"' % esc(a['target']) if a.get('target') else '', esc(a.get_text(' ', strip=True)), ico('arrow')))
    legal = ' '.join(p.get_text(' ', strip=True) for p in f.select('.legal p') if p.get_text(strip=True))
    return f'''<footer class="ftr" id="pied">
 <div class="fband" aria-hidden="true"><i style="--c:var(--creme)"></i><i style="--c:var(--jaune)"></i><i style="--c:var(--rouge)"></i><i style="--c:var(--rose)"></i></div>
 <div class="wrap cols">
  <div class="fbrand">
   <a class="brand" href="{home}" aria-label="{ui['home']}"><img class="lg-bbs" src="{B}/_da/img/c_logo_bbs.webp" alt="" width="1400" height="672" loading="lazy"><span class="nm"><b>Planète Bordeaux</b></span></a>
   <p class="ftxt">{esc(txt.get_text(' ', strip=True)) if txt else ''}</p>
  </div>
  <div class="fcols">{''.join(cols)}</div>
 </div>
 <div class="health" role="note"><div class="wrap"><p>{esc(legal)}</p></div></div>
 <div class="wrap legal"></div>
</footer>'''

def gate(lang):
    ui = UI[lang]
    return f'''<div class="gate" id="gate" role="dialog" aria-modal="true" aria-labelledby="gateT">
 <div class="gcardx">
  <div class="bots" aria-hidden="true"><i class="bt bt-rouge b1"></i><i class="bt bt-rose b2"></i><i class="bt bt-blanc b3"></i><i class="bt bt-cremant b4"></i></div>
  <div class="in">
   <div class="gbrand"><img src="{B}/_da/img/c_logo_bbs.webp" alt="Bordeaux, Bordeaux Supérieur" width="1400" height="672"><b>Planète Bordeaux</b></div>
   <div class="yes"><p class="gt" id="gateT">{ui['g_q']}</p><p class="q">{ui['g_p']}</p>
    <div class="btns"><button class="btn red" id="ageYes" type="button">{ui['g_yes']}</button><button class="btn line" id="ageNo" type="button">{ui['g_no']}</button></div></div>
   <div class="no"><p class="gt">{ui['g_bye']}</p><p class="q">{ui['g_bye_p']}</p><div class="btns"><button class="btn line" id="ageBack" type="button">{ui['g_back']}</button></div></div>
   <p class="san">{ui['g_san']}</p>
  </div>
 </div>
</div>'''

VER = ''
def shell(p, main, tpl, lang, chrome=True, extra_cls=''):
    head = C.head_iso(p, SITE)
    lang_attr = C.html_lang(p)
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700&amp;family=Syne:wght@600;700&amp;display=swap">
<link rel="stylesheet" href="{B}/_da/da46.css?v={VER}">
<script src="{B}/_da/da46.js?v={VER}" defer></script>
</head>
<body class="{body_cls.strip()}" data-lang="{lang}" data-base="{B}">
<script>document.documentElement.classList.add('js');try{{if(sessionStorage.getItem('pb46-age')!=='ok')document.documentElement.classList.add('agegate');}}catch(e){{document.documentElement.classList.add('agegate');}}</script>
{SVG}''']
    if chrome:
        parts.append(header(p, lang))
    parts.append(main)
    if chrome:
        parts.append(footer(lang))
    parts.append(gate(lang))
    parts.append('</body>\n</html>\n')
    return '\n'.join(parts)

# ------------------------------------------------------------------ fil d'Ariane (hors contenu : le site actuel n'en a presque jamais)
RUB = [('/actualites', 2, None), ('/agenda', 2, None), ('/non-classe', 2, None), ('/accords-mets-vins', 1, 2), ('/cepages', 1, 0),
       ('/millesimes', 1, 1), ('/vies-vignerons', 1, 3), ('/syndicat', 0, None), ('/who-are-we', 0, None), ('/contact', 3, None)]

def crumb(p, lang):
    ui = UI[lang]; ch = CHROME[lang]
    home = B + ('/en' if lang == 'en' else '/')
    items = [('<a href="%s">Planète Bordeaux</a>' % home)]
    if p.get('crumb'):
        items = []
        for c in p['crumb']:
            if c.get('href'): items.append('<a href="%s">%s</a>' % (esc(C.rewrite(c['href'], SITE)), esc(c['label'])))
            else: items.append('<span>%s</span>' % esc(c['label']))
        return '<nav class="crumb" aria-label="%s">%s</nav>' % (ui['crumb'], '<span aria-hidden="true">/</span>'.join(items))
    path = re.sub(r'^/en(?=/|$)', '', p['path'].split('?')[0])
    for pre, mi, ci in RUB:
        if path == pre or path.startswith(pre + '/'):
            it = ch['menu'][mi]
            if ci is not None and it.get('children'): it = it['children'][ci]
            href = C.rewrite(it['href'], SITE)
            if href.split('?')[0] != B + p['path'].split('?')[0]:
                items.append('<a href="%s">%s</a>' % (esc(href), esc(it['label'])))
            break
    return '<nav class="crumb" aria-label="%s">%s</nav>' % (ui['crumb'], '<span aria-hidden="true">/</span>'.join(items))

# ------------------------------------------------------------------ blocs
def blocks(p):
    out = []
    for b in p.get('blocks') or []:
        s = soup(C.rewrite(b['html'], SITE))
        root = s.find(True)
        out.append((b['id'], b['cls'], s, root))
    return out

def by_id(bl, bid):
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
    grid = mk('div', 'related')
    for it in items:
        grid.append(it.extract())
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
    h1 = intro.find('h1') if intro else None
    if h1: addc(h1, 'a-h1'); title_fx(h1, 8)
    metas = [m.extract() for m in intro.select('p.meta')] if intro else []
    gm = intro.select_one('#ggmap') if intro else None
    if gm and not gm.get_text(strip=True): gm.decompose()
    head = '<header class="ahead">%s</header>' % (inner(intro) if intro else '')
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
    body = '<div class="abody%s">%s%s</div>' % (' has-aside' if aside else '', str(content) + rest_html, aside)
    main = ('<main id="contenu" class="art"><div class="wrap%s">%s<article class="a-main" data-iso>%s%s%s</article></div>%s</main>'
            % ('' if aside else ' narrow', crumb(p, lang), head, hero, body, cross(cc, lang)))
    return main

# ------------------------------------------------------------------ gabarit : recette
def tpl_recette(p, lang, bl):
    si = by_id(bl, 'single-item'); rw = by_id(bl, 'recipe-wine')
    clean(si)
    slider = si.select_one('#item-slider')
    imgs = [i.extract() for i in slider.find_all('img')] if slider else []
    if slider:
        sl_par = slider.parent; slider.decompose()
    intro = si.select_one('.introduction')
    h1 = intro.find('h1') if intro else None
    if h1: addc(h1, 'a-h1'); title_fx(h1, 7)
    ex = intro.select_one('.excerpt') if intro else None
    if ex: addc(ex, 'chapo')
    metas = intro.select_one('.metas') if intro else None
    if metas:
        for m in metas.find_all('div', recursive=False):
            addc(m, 'mt')
            ps = m.find_all('p', recursive=False)
            if ps: addc(ps[0], 'k')
        addc(metas, 'cfg')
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
        js = ar.select_one('.jscroll') or ar
        addc(js, 'arch')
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
        ct = r.select_one('#contact')
        if ct is not None:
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
    return '<main id="contenu" class="home">%s</main>' % ''.join(parts)

# ------------------------------------------------------------------ gabarit : newsletters e-mail
def tpl_email(p, lang):
    body = C.rewrite(p['body_html'], SITE)
    s = soup(body)
    n = 0
    for im in s.find_all('img'):
        n += 1
        if n > 2: im['loading'] = 'lazy'
    main = ('<main id="contenu" class="mail"><div class="mail-top" aria-hidden="true"><i style="--c:var(--creme)"></i><i style="--c:var(--jaune)"></i><i style="--c:var(--rouge)"></i><i style="--c:var(--rose)"></i></div>'
            '<div class="mail-frame"><div class="mail-in" data-iso>%s</div></div></main>' % str(s))
    return main

# ------------------------------------------------------------------ 404
def page_404():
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
    main = '<main id="contenu" class="page p404"><div class="wrap">%s</div>%s</main>' % (crumb(p, 'fr'), left_page(sc, 'fr'))
    return shell(p, main, 'page', 'fr', extra_cls='t-404')

# ------------------------------------------------------------------ aiguillage
TPL = {'actualite': tpl_article, 'evenement': tpl_article, 'vigneron': tpl_article, 'recette': tpl_recette, 'cepage': tpl_cepage,
       'page': tpl_page, 'page-titre': tpl_page, 'page-art': tpl_page, 'auteur': tpl_page, 'concours': tpl_page,
       'liste': tpl_liste, 'millesimes': tpl_millesimes, 'lexique': tpl_lexique, 'contact': tpl_contact, 'accueil': tpl_accueil}

def generic(p, lang, bl):
    parts = ['<div class="wrap">%s</div>' % crumb(p, lang)]
    for i, c, s, r in bl:
        parts.append(region(strip_wrapper(r), 'section', 'wrap blk prose'))
    return '<main id="contenu" class="generic">%s</main>' % ''.join(parts)

def render(p):
    lang = p.get('lang') or 'fr'
    tpl = p['tpl']
    if tpl == 'email':
        return shell(p, tpl_email(p, lang), 'email', lang, chrome=False)
    bl = blocks(p)
    fn = TPL.get(tpl, generic)
    main = fn(p, lang, bl)
    return shell(p, main, tpl, lang)

# ------------------------------------------------------------------ ressources partagées
FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="8" height="32" fill="#E0BF8A"/><rect x="8" width="8" height="32" fill="#F6D522"/><rect x="16" width="8" height="32" fill="#BF1818"/><rect x="24" width="8" height="32" fill="#EF8B94"/></svg>'

def write_assets(pages):
    global VER
    d = os.path.join(OUT, '_da')
    os.makedirs(os.path.join(d, 'img'), exist_ok=True)
    css = open(os.path.join(ASSETS, 'da46.css'), encoding='utf-8').read()
    js = open(os.path.join(ASSETS, 'da46.js'), encoding='utf-8').read()
    VER = hashlib.md5((css + js).encode()).hexdigest()[:8]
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
    for p in pages:
        if p['status'] != 200: continue
        if only and p['path'] not in only: continue
        C.write(SITE, p['path'], render(p))
        n += 1
    if not only or '/404' in only:
        C.write(SITE, '/404', page_404())
    print('da46 : %d pages écrites en %.1f s' % (n, time.time() - t0))

if __name__ == '__main__':
    main()
