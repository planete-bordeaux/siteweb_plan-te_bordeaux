# DA 40 · habillage et pages propres à la DA (V2, retour de Lucas du 2 novembre au soir)
#  - en-tête, menu (avec « Vous êtes… » et « Espace adhérent »), menu mobile, recherche, porte d'âge et pied de page de la maquette 40,
#    reliés aux vraies pages (nouvelles pages de la DA + toutes les rubriques du site actuel) ;
#  - l'accueil de la maquette tel quel (/da40/), les liens de gabarit (#cave, #salles…) remplacés par de vraies adresses ;
#  - 5 pages nouvelles tirées de la maquette : /le-syndicat, /la-cave-des-bordeaux, /location-de-salles, /service-capsules, /vous-etes.
# Utilisé par build_da40.py.
import os, re, json, base64, html

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SRC = os.path.join(PROJ, 'sources')
# DA 53 « selon les remarques d'Annabelle » : même code que la DA 40, avec ses changements (style_da53.css, script_da53.js,
# blocs marqués FUSION). Lancée par build_da53.py (variable PB_DA=da53).
SITE_DA = os.environ.get('PB_DA', 'da40')
FUSION = SITE_DA in ('da53', 'da54')
# DA 54 « l'arborescence du 23 novembre » : la DA 53 + l'arborescence validée par Annabelle et Cécile (fusion54_arbo.py)
ARBO = SITE_DA == 'da54'
B = '/' + SITE_DA
DA = B + '/_da'

def _read(p):
    with open(p, encoding='utf-8') as f: return f.read()

DA_SRC = _read(os.path.join(SRC, 'da40_src.html'))
esc = lambda s: html.escape(s or '', quote=True)

# ------------------------------------------------------------------ images de la DA -> fichiers
_IM = None
def _images():
    global _IM
    if _IM is None:
        _IM = {}
        # images_drive_nov.json : photos d'Emma Tournier du Drive client (6 nov. 2026), utilisées par la DA 53
        for f in ('images.json', 'images_client.json', 'images_drive_nov.json', 'images_drive_dec.json'):
            p = os.path.join(SRC, f)
            if os.path.exists(p): _IM.update(json.load(open(p, encoding='utf-8')))
    return _IM

USED = set()
def img_url(key):
    USED.add(key)
    uri = _images().get(key, {}).get('uri', '')
    ext = {'image/webp': 'webp', 'image/png': 'png', 'image/jpeg': 'jpg', 'image/svg+xml': 'svg'}.get(uri[5:uri.find(';')] if uri.startswith('data:') else '', 'webp')
    return '%s/img/%s.%s' % (DA, key, ext)

def export_images(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    for k in sorted(USED):
        uri = _images().get(k, {}).get('uri')
        if not uri: continue
        mime, b64 = re.match(r'data:([^;]+);base64,(.*)', uri, re.S).groups()
        ext = {'image/webp': 'webp', 'image/png': 'png', 'image/jpeg': 'jpg', 'image/svg+xml': 'svg'}.get(mime, 'webp')
        open(os.path.join(out_dir, '%s.%s' % (k, ext)), 'wb').write(base64.b64decode(b64)); n += 1
    return n

def fill(s):
    """Placeholders de la maquette -> fichiers de _da/ (pas de data URI dans les pages)."""
    # Loi Evin : la maquette 40 d'origine montrait deux silhouettes qui se servent et trinquent ; photo exclue, remplacée.
    s = s.replace('{{IMG:c_vigneron_tournier26_29}}" alt="Silhouettes de deux vignerons qui goûtent un vin, à contre-jour sur un mur clair" width="1112"',
                  '{{IMG:c_vigneron_tournier26_08}}" alt="Deux vignerons traversent le chai entre les cuves, un chien à leurs côtés" width="1067"')
    s = s.replace('{{IMG:c_vigneron_tournier26_29}}', '{{IMG:c_vigneron_tournier26_08}}')
    s = re.sub(r'\{\{IMG:([a-z_0-9]+)\}\}', lambda m: img_url(m.group(1)), s)
    s = s.replace('{{LOGO_SVG}}', '<img class="logo-svg" src="%s/img/logo-bbs.svg" alt="" width="112" height="44">' % DA)
    return s

# ------------------------------------------------------------------ feuille de style et script
def css():
    st = re.search(r'<style>(.*?)</style>', DA_SRC, re.S).group(1)
    st = st.replace('{{EDO_FONT_FACE}}', '@font-face{font-family:"EDO SZ";src:url(edo-sz.ttf) format("truetype");font-display:swap}')
    st = re.sub(r'\{\{IMG:([a-z_0-9]+)\}\}', lambda m: img_url(m.group(1)).replace(DA + '/', ''), st)
    # outils de maquette retirés (sélecteur de gabarits, fiche DA)
    a = st.find('/* ---------- sélecteur de gabarits'); b = st.find('/* ---------- gabarits ----------')
    if a > 0 and b > a: st = st[:a] + st[b:]
    # le menu de la recopie est plus long : il passe en burger sous 1280 px
    st = st.replace('@media (min-width:1100px){\n .nav{display:flex', '@media (min-width:1280px){\n .nav{display:flex', 1)
    st = st + '\n' + _read(os.path.join(HERE, 'style_da40.css'))
    if FUSION:
        import fusion53
        st += '\n' + _read(os.path.join(HERE, 'style_da53.css')) + '\n' + fusion53.css()
    if ARBO:
        st += '\n' + _read(os.path.join(HERE, 'style_da54.css'))
        for c in sorted(os.listdir(os.path.join(HERE, 'css54'))) if os.path.isdir(os.path.join(HERE, 'css54')) else ():
            if c.endswith('.css'): st += '\n' + _read(os.path.join(HERE, 'css54', c))
    return st

def js():
    sh = _read(os.path.join(SRC, 'shared.js')) if os.path.exists(os.path.join(SRC, 'shared.js')) else ''
    if 'window.PB' not in sh:
        m = re.search(r'<script>(window\.PB=.*?)</script>', _read(os.path.join(PROJ, 'maquettes', '40-ensemble-tous-singuliers.html')), re.S)
        sh = m.group(1) if m else ''
    sh = sh.replace("{act:'cave',date:'2026-11-02',why:'inventaire'},", '')  # fermeture « inventaire » inventée par la maquette
    sh = sh + '\n' + _read(os.path.join(HERE, 'script_da40.js'))
    if FUSION: sh += '\n' + _read(os.path.join(HERE, 'script_da53.js'))
    if ARBO and os.path.exists(os.path.join(HERE, 'script_da54.js')): sh += '\n' + _read(os.path.join(HERE, 'script_da54.js'))
    return sh

# ------------------------------------------------------------------ navigation
FR, EN = 'fr', 'en'
def L(lang, fr, en): return en if lang == EN else fr

def nav_model(lang, exists):
    """Menu de la DA 40 relié aux vraies pages. exists(path) dit si une page existe dans la recopie."""
    def p(fr, en=None):
        return B + (en if (lang == EN and en and exists(en)) else fr)
    if ARBO:
        import fusion54_arbo
        return fusion54_arbo.nav(lang, p)
    return [
        {'label': L(lang, 'Le Syndicat', 'The Syndicate'), 'href': p('/le-syndicat'), 'c': 'var(--beige)', 'kids': [
            (L(lang, 'Le Syndicat', 'The Syndicate'), p('/le-syndicat')),
            ('Présentation', p('/pro/syndicat/presentation')),
            ('Services', p('/pro/syndicat/services')),
            ('Délégués de secteur', p('/pro/syndicat/delegues-cantonaux')),
            ('Chiffres-clés', p('/pro/syndicat/chiffres-cles')),
            (L(lang, 'Histoire', 'History'), p('/syndicat/histoire', '/en/who-are-we/history')),
            (L(lang, 'Nos appellations', 'Our appellations'), p('/syndicat/nos-appellations', '/en/who-are-we/our-appellations')),
            (L(lang, 'Nos partenaires', 'Partners'), p('/syndicat/partenaires', '/en/who-are-we/partners')),
        ]},
        {'label': L(lang, 'La Cave', 'The Wine Shop'), 'href': p('/la-cave-des-bordeaux'), 'c': 'var(--rouge)'},
        {'label': L(lang, 'Les salles', 'Venue hire'), 'href': p('/location-de-salles'), 'c': 'var(--rose)'},
        {'label': L(lang, 'Capsules', 'Capsules'), 'href': p('/pro/services/service-capsules'), 'c': 'var(--jaune)'},
        {'label': L(lang, 'Nos Bordeaux', 'Our Bordeaux'), 'href': p('/cepages', '/en/cepages'), 'c': 'var(--sup)', 'kids': [
            (L(lang, 'Cépages', 'Grape varieties'), p('/cepages', '/en/cepages')),
            (L(lang, 'Millésimes', 'Vintages'), p('/millesimes', '/en/millesimes')),
            (L(lang, 'Accords mets et vins', 'Food and wine'), p('/accords-mets-vins', '/en/accords-mets-vins')),
            (L(lang, 'Vies de vignerons', 'Winegrowers'), p('/vies-vignerons', '/en/vies-vignerons')),
            (L(lang, 'Les mots du vin', 'Wine glossary'), p('/lexique-mots-vin')),
        ]},
        {'label': L(lang, 'Actualités', 'News'), 'href': p('/actualites', '/en/actualites'), 'c': 'var(--claret)', 'kids': [
            (L(lang, 'Toutes les actualités', 'All the news'), p('/actualites', '/en/actualites')),
            (L(lang, 'Agenda', 'Diary'), p('/agenda', '/en/agenda')),
            (L(lang, 'Contact', 'Contact'), p('/contact', '/en/contact')),
        ]},
    ]

PROFILS = {
    FR: [('particulier', 'var(--rouge)', 'Particulier', 'Goûter et acheter à la Cave, fêter un événement, suivre l’agenda.', 'La Cave, les événements, l’agenda'),
         ('producteur', 'var(--beige)', 'Producteur', 'Espace adhérent, cahiers des charges, capsules, dépôt à la Cave.', 'Espace adhérent, capsules, dépôt-vente'),
         ('professionnel', 'var(--rose)', 'Professionnel', 'Séminaires, réunions et réceptions jusqu’à 250 personnes.', 'Séminaires, réunions, réceptions')],
    EN: [('particulier', 'var(--rouge)', 'Visitor', 'Taste and buy at the Wine Shop, celebrate an event, follow the diary.', 'Wine Shop, events, diary'),
         ('producteur', 'var(--beige)', 'Producer', 'Member area, specifications, capsules, sale at the Wine Shop.', 'Member area, capsules, sale'),
         ('professionnel', 'var(--rose)', 'Professional', 'Seminars, meetings and receptions for up to 250 guests.', 'Seminars, meetings, receptions')],
}
PRO = B + '/pro'

def header(lang, cur, fr_href, en_href, exists):
    nav = []; mob = []
    def on(h): return h == cur
    for it in nav_model(lang, exists):
        ac = ' aria-current="page"' if on(it['href']) else ''
        kids = it.get('kids') or []
        if kids:
            sub = ''.join('<a href="%s"%s style="--c:%s"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>%s</a>' % (
                esc(h), ' aria-current="page"' if on(h) else '', it['c'], esc(l)) for l, h in kids)
            any_on = any(on(h) for _, h in kids)
            nav.append('<div class="vous dd%s"><a href="%s"%s>%s</a><button class="vb" type="button" aria-expanded="false" aria-label="%s"><svg class="ico"><use href="#i-down"/></svg></button><div class="vpanel">%s</div></div>' % (
                ' on' if any_on else '', esc(it['href']), ac, esc(it['label']), esc(L(lang, 'Sous-menu ', 'Submenu ') + it['label']), sub))
            mob.append('<a class="has-sub" href="%s">%s<svg class="ico"><use href="#i-arrow"/></svg></a><div class="m2">%s</div>' % (
                esc(it['href']), esc(it['label']), ''.join('<a href="%s">%s</a>' % (esc(h), esc(l)) for l, h in kids if not (h == it['href'] and l in (it['label'], 'Toutes les actualités', 'All the news')))))
        else:
            nav.append('<a href="%s"%s>%s</a>' % (esc(it['href']), ac, esc(it['label'])))
            mob.append('<a href="%s">%s<svg class="ico"><use href="#i-arrow"/></svg></a>' % (esc(it['href']), esc(it['label'])))
    vp = ''.join('<a href="%s/vous-etes#%s" style="--c:%s"><b><svg class="rd"><use href="#raisin"/></svg>%s</b><span>%s</span></a>' % (B, k, c, esc(t), esc(d)) for k, c, t, d, _ in PROFILS[lang])
    mvl = ''.join('<a href="%s/vous-etes#%s" style="--c:%s"><svg class="rd"><use href="#raisin"/></svg><span><b>%s</b><span>%s</span></span></a>' % (B, k, c, esc(t), esc(s)) for k, c, t, _, s in PROFILS[lang])
    vous = L(lang, 'Vous êtes…', 'You are…')
    adh = L(lang, 'Espace adhérent', 'Member area')
    lng = '<div class="lng" role="group" aria-label="%s"><a href="%s" hreflang="fr" lang="fr"%s>FR</a><a href="%s" hreflang="en" lang="en"%s>EN</a></div>' % (
        L(lang, 'Langue', 'Language'), esc(fr_href), ' aria-current="true"' if lang == FR else '', esc(en_href), ' aria-current="true"' if lang == EN else '')
    home = B + ('/en' if lang == EN else '/')
    q = L(lang, 'Que cherchez-vous ?', 'What are you looking for?')
    ph = L(lang, 'Cépages, salle Merlot, contact, mentions légales…', 'Grape varieties, contact, news…')
    out = f'''<a class="skip" href="#main">{L(lang, 'Aller au contenu', 'Skip to content')}</a>
<header class="hd" id="hd">
 <div class="hd-in">
  <a class="brand" href="{home}" aria-label="{L(lang, 'Planète Bordeaux, accueil', 'Planète Bordeaux, home')}">{fill('{{LOGO_SVG}}')}</a>
  <nav class="nav" aria-label="{L(lang, 'Navigation principale', 'Main navigation')}">
   {''.join(nav)}
   <div class="vous dd vp3">
    <button class="vb" type="button" aria-expanded="false">{vous} <svg class="ico"><use href="#i-down"/></svg></button>
    <div class="vpanel">{vp}</div>
   </div>
  </nav>
  <div class="hd-act">
   {lng}
   <button class="ib" id="searchBtn" type="button" aria-label="{L(lang, 'Rechercher', 'Search')}" aria-expanded="false" aria-controls="search"><svg class="ico"><use href="#i-search"/></svg></button>
   <a class="btn adh" href="{PRO}"><svg class="ico"><use href="#i-user"/></svg>{adh}</a>
   <button class="ib burger" id="burger" type="button" aria-label="{L(lang, 'Ouvrir le menu', 'Open the menu')}" data-o="{L(lang, 'Ouvrir le menu', 'Open the menu')}" data-c="{L(lang, 'Fermer le menu', 'Close the menu')}" aria-expanded="false" aria-controls="menu"><svg class="ico"><use href="#i-menu"/></svg></button>
  </div>
 </div>
</header>
<div class="search" id="search" role="search">
 <div class="wrap">
  <form class="sform" action="{home}" method="get"><label for="q">{q}</label>
  <input type="search" id="q" name="s" placeholder="{esc(ph)}" autocomplete="off"></form>
  <div class="sres" id="sres" aria-live="polite" data-empty="{esc(L(lang, 'Aucune page ne correspond.', 'No page matches.'))}"></div>
 </div>
</div>
<div class="menu" id="menu" aria-label="Menu">
 <nav aria-label="{L(lang, 'Navigation mobile', 'Mobile navigation')}">{''.join(mob)}</nav>
 <p class="mv">{vous}</p>
 <div class="mvl">{mvl}</div>
 <div class="mtools"><a href="{B}{'/en/contact' if lang == EN else '/contact'}">Contact</a>{lng}</div>
 <a class="btn" href="{PRO}"><svg class="ico"><use href="#i-user"/></svg>{adh}</a>
</div>'''
    if FUSION:
        import fusion53_chrome
        out = fusion53_chrome.header53(out, lang)
    return out

SOC = [('Facebook', 'https://www.facebook.com/planetebordeaux/?fref=ts', 'i-fb'), ('Twitter', 'https://twitter.com/planetebordeaux', 'i-tw'),
       ('Instagram', 'https://www.instagram.com/planeteBordeaux/', 'i-ig'), ('Pinterest', 'https://fr.pinterest.com/planetebordeaux/', 'i-pi')]

def footer(lang, exists, about_links, nl, pro=False, intro='', promenu=()):
    """Pied de la DA 40 (quatre pôles) + une rangée pour les rubriques du site actuel (Nos Bordeaux, à propos, newsletter, réseaux)."""
    def p(fr, en=None): return B + (en if (lang == EN and en and exists(en)) else fr)
    if ARBO:
        import fusion54_arbo
        return fusion54_arbo.footer(lang, p, pro)
    nb = ''.join('<li><a href="%s">%s</a></li>' % (esc(h), esc(l)) for l, h in nav_model(lang, exists)[4]['kids'])
    ab = ''.join('<li><a href="%s">%s</a></li>' % (esc(h), esc(l)) for l, h in about_links)
    soc = ''.join('<li><a href="%s" target="_blank" rel="noopener"><svg class="ico" aria-hidden="true"><use href="#%s"/></svg> %s</a></li>' % (h, i, l) for l, h, i in SOC)
    soc_i = ''.join('<a href="%s" target="_blank" rel="noopener" aria-label="%s"><svg class="ico"><use href="#%s"/></svg></a>' % (h, l, i) for l, h, i in SOC)
    txt = esc(intro)
    if pro:
        # pied pro actuel : le menu de l'espace adhérent remplace « Nos Bordeaux »
        nb = ''.join('<li><a href="%s">%s</a></li>' % (esc(it['href'].replace('{{B}}', B)), esc(it['label'])) for it in promenu) + '<li><a href="%s/">%s</a></li>' % (B, 'Visiter le site grand public')
    T = lambda fr, en: L(lang, fr, en)
    return f'''<footer class="ft">
 <div class="wrap">
  <div class="ft-top">
   <div class="ft-brand">
    <a href="{B}{'/en' if lang == EN else '/'}" aria-label="Planète Bordeaux">{fill('{{LOGO_SVG}}')}</a>
    <p>{txt}</p>
    <img class="ft-stamp" src="{DA}/img/tampon.svg" alt="" width="180" height="180" loading="lazy">
   </div>
   <div class="ft-cols">
    <div style="--c:var(--rouge)">
     <img class="cv-logo" src="{img_url('c_logo_cave_h')}" alt="La Cave des Bordeaux, vins et épicerie fine" width="851" height="143" loading="lazy">
     <div class="st" data-st="cave"><span class="lab">—</span><span class="txt"></span></div>
     <ul><li>{T('Lun–ven', 'Mon–Fri')} · 10 h–12 h 30 · 14 h–18 h 30</li><li><a href="tel:+33557971935">05 57 97 19 35</a></li><li><a href="{B}/la-cave-des-bordeaux">{T('Dégustation et ateliers', 'Tastings and workshops')}</a></li><li><a href="{B}/vous-etes#producteur">{T('Mettre son vin à la Cave', 'Sell your wine at the Shop')}</a></li></ul>
    </div>
    <div style="--c:var(--rose)">
     <h3><svg class="rd"><use href="#raisin"/></svg>{T('Location de salles', 'Venue hire')}</h3>
     <div class="st" data-st="salles"><span class="lab">—</span><span class="txt"></span></div>
     <ul><li><a href="{B}/location-de-salles#espaces">{T('Les six espaces', 'The six spaces')}</a></li><li><a href="{B}/location-de-salles#devis">{T('Demander un devis', 'Request a quote')}</a></li><li><a href="mailto:accueil@planete-bordeaux.pro">accueil@planete-bordeaux.pro</a></li><li><a href="tel:+33557971920">05 57 97 19 20</a></li></ul>
    </div>
    <div style="--c:var(--beige)">
     <h3><svg class="rd"><use href="#raisin"/></svg>{T('Le Syndicat', 'The Syndicate')}</h3>
     <div class="st" data-st="syndicat"><span class="lab">—</span><span class="txt"></span></div>
     <ul><li><a href="{PRO}">{T('Espace adhérent', 'Member area')}</a></li><li><a href="{B}/pro/services/reglement-et-formulaires">Règlements et formulaires</a></li><li><a href="{B}/pro/actus/bordeaux-info/linfo-des-bordeaux-2026">L’Info des Bordeaux</a></li><li><a href="{p('/syndicat/histoire', '/en/who-are-we/history')}">{T('Histoire', 'History')}</a></li><li><a href="{p('/syndicat/nos-appellations', '/en/who-are-we/our-appellations')}">{T('Nos appellations', 'Our appellations')}</a></li></ul>
    </div>
    <div style="--c:var(--jaune)">
     <h3><svg class="rd"><use href="#raisin"/></svg>{T('Service capsules', 'Capsule service')}</h3>
     <div class="st" data-st="capsules"><span class="lab">—</span><span class="txt"></span></div>
     <ul><li>{T('Lun–jeu', 'Mon–Thu')} · 8 h 30–12 h · 14 h–16 h 30</li><li>{T('Ven', 'Fri')} · 8 h 30–12 h</li><li><a href="{B}/pro/services/service-capsules">{T('Service capsules', 'Capsule service')}</a></li></ul>
    </div>
   </div>
  </div>
  <div class="ft-mid">
   <div style="--c:var(--sup)"><h3><svg class="rd"><use href="#raisin"/></svg>{'Espace adhérent' if pro else T('Nos Bordeaux', 'Our Bordeaux')}</h3><ul>{nb}</ul></div>
   <div style="--c:var(--beige)"><h3><svg class="rd"><use href="#raisin"/></svg>{T('À propos', 'About us')}</h3><ul>{ab}<li><a href="{B}/vous-etes">{T('Vous êtes…', 'You are…')}</a></li></ul></div>
   <div style="--c:var(--rouge)"><h3><svg class="rd"><use href="#raisin"/></svg>{T('Suivez-nous', 'Follow us')}</h3><ul class="soc-l">{soc}</ul></div>
   {nl}
  </div>
  <div class="ft-bot">
   <span>Planète Bordeaux · 1 route de Pasquina, 33750 Beychac-et-Caillau · RN 89, {T('sortie 5', 'exit 5')}</span>
   <nav aria-label="{T('Liens légaux', 'Legal links')}">{''.join('<a href="%s">%s</a>' % (esc(h), esc(l)) for l, h in about_links if 'contact' not in h)}</nav>
   <div class="soc">{soc_i}</div>
  </div>
 </div>
 <p class="evin">L’abus d’alcool est dangereux pour la santé, à consommer avec modération.</p>
 <div class="band4" aria-hidden="true"></div>
 <div class="ft-pad" aria-hidden="true"></div>
</footer>'''

HUB = '''<a class="pb-hub" href="/" aria-label="Revenir à toutes les directions artistiques"><svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M10 3 5 8l5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>Toutes les pistes</span></a>'''

# ------------------------------------------------------------------ sections de la maquette
def _tpl(id_):
    m = re.search(r'<div class="tpl" id="%s"[^>]*>(.*?)\n</div>\n\n<!-- =====' % id_, DA_SRC, re.S)
    if not m: m = re.search(r'<div class="tpl" id="%s"[^>]*>(.*?)\n</div>\n</main>' % id_, DA_SRC, re.S)
    return m.group(1)

def section(html_, sid):
    m = re.search(r'(<section[^>]*\bid="%s"[^>]*>.*?\n </section>)' % sid, html_, re.S)
    return m.group(1)

LINKS = {
    '#accueil': B + '/', '#cave': B + '/la-cave-des-bordeaux', '#salles': B + '/location-de-salles', '#syndicat': B + '/le-syndicat',
    '#capsules': B + '/pro/services/service-capsules', '#une': B + '/actualites', '#article': B + '/vies-vignerons', '#profils': B + '/vous-etes',
    '#venir': B + '/#venir', '#visages': B + '/#visages', '#lettre': B + '/#lettre', '#devis': B + '/location-de-salles#devis',
    '#shelfT': B + '/la-cave-des-bordeaux#shelfT', '#combien': B + '/location-de-salles#combien',
}
def relink(s, here=None):
    def r(m):
        h = m.group(1)
        if h.startswith('#esp-'): return 'href="%s/location-de-salles%s"' % (B, h)
        u = LINKS.get(h)
        if u is None: return m.group(0)
        if here and u.startswith(here + '#'): u = u[len(here):]
        return 'href="%s"' % u
    return re.sub(r'href="(#[^"]*)"', r, s)

def unstar(h):
    """Retire les textes de maquette signalés « * » (citations, prix, équipements et délais supposés, noms fictifs)."""
    h = re.sub(r'\s*<blockquote>[^<]*?\*</blockquote>', '', h)
    h = re.sub(r'<div class="foot"><p class="note">\*.*?</p>', '<div class="foot">', h, flags=re.S)
    h = re.sub(r'\s*·\s*dès [0-9,]+&nbsp;€\*', '', h)
    h = re.sub(r'<figcaption><b>Claire et Bernard Lacoste\*</b><span>[^<]*</span></figcaption>', '', h)
    h = re.sub(r'<div class="eq">(?:(?!</div>).)*?\*</span></div>', '', h, flags=re.S)
    h = re.sub(r'<span>[^<]*?\*</span></span>', '<span></span></span>', h)
    h = re.sub(r'<div class="incl">.*?</div>\s*(?=<div class="dv-ph">)', '', h, flags=re.S)
    h = h.replace(' L’équipe des salles vous rappelle pour affiner, puis vous envoie un devis sous 48&nbsp;h ouvrées*.', ' L’équipe des salles vous rappelle pour affiner.')
    h = h.replace('<p class="note">Sans engagement · réponse sous 48&nbsp;h ouvrées*.</p>', '<p class="note">Sans engagement.</p>')
    h = h.replace('L’équipe des salles vous rappelle sous 48&nbsp;h ouvrées* pour préparer votre devis.', 'L’équipe des salles vous rappelle pour préparer votre devis.')
    h = h.replace('<p>* Configurations et équipements indicatifs, à confirmer avec l’équipe des salles.</p>', '')
    h = h.replace('* Prix de maquette. ', '')
    # la lettre : sans promesse inventée
    h = h.replace('<p>Une fois par mois&nbsp;: les portraits de vignerons, les ateliers de la Cave et l’agenda. Pas plus.</p>', '')
    h = h.replace('J’accepte de recevoir la lettre. Désinscription en un clic, à tout moment (Brevo).', 'J’accepte de recevoir la lettre de Planète Bordeaux.')
    h = h.replace('C’est noté&nbsp;! Première lettre au début du mois prochain.', 'Maquette&nbsp;: rien n’est envoyé.')
    return h

def _news_cards(items):
    out = []
    for it in items:
        img = '<img src="%s" alt="%s" loading="lazy">' % (esc(it['img']), esc(it['alt'])) if it['img'] else ''
        out.append('<a class="nw" href="%s"><div class="ph">%s</div><div><span class="tag cav">Actualité</span><h4>%s</h4><p>%s</p></div></a>' % (
            esc(it['href']), img, esc(it['title']), esc(it['ex'])))
    return ''.join(out)

def _ev(n):
    img = '<img src="%s" alt="" loading="lazy">' % esc(n['img']) if n['img'] else ''
    ex = n['ex'][:140] + ('…' if len(n['ex']) > 140 else '')
    return '<a class="ev" href="%s"><span class="d">%s</span><span><span class="tag syn">Syndicat</span><h4>%s</h4><p>%s</p></span></a>' % (esc(n['href']), img, esc(n['title']), esc(ex))

UNE = """<section class="sec" id="une" aria-labelledby="uneT" style="padding-top:0">
  <div class="wrap">
   <div class="sh"><h2 class="t2" id="uneT">À la une</h2><a class="lk" href="#une">Toutes les actualités <svg class="ico"><use href="#i-arrow"/></svg></a></div>
   <div class="une-g">
    <a class="feat" href="%(href)s"><div class="ph"><img src="%(img)s" alt="%(alt)s"></div><div class="meta"><span class="tag por">Actualité</span></div><h3>%(title)s</h3><p>%(ex)s</p></a>
    <div class="agenda" aria-labelledby="agT">
     <h3 class="k" id="agT">Espace adhérent <a href="%(B)s/pro/news-pro">Toutes les actus</a></h3>
     %(evs)s
    </div>
   </div>
   <div class="news" aria-labelledby="nwT"><h3 class="k" id="nwT">Actualités</h3><div class="news-g">%(cards)s</div></div>
  </div>
 </section>"""

def home_main(news_www, news_pro):
    """Accueil de la maquette 40 ; liens de gabarit -> vraies pages ; « À la une » et l'agenda : les vraies dernières actualités."""
    h = _tpl('accueil')
    h = h.replace('<p class="note" style="margin-top:18px">* Prix de maquette.',
                  '<p class="btns" style="margin-top:22px"><a class="lk" href="%s/accords-mets-vins">Les accords mets et vins <svg class="ico"><use href="#i-arrow"/></svg></a><a class="lk" href="%s/cepages">Les cépages</a><a class="lk" href="%s/millesimes">Les millésimes</a></p>\n     <p class="note" style="margin-top:18px">* Prix de maquette.' % (B, B, B), 1)
    h = h.replace('<a class="lk" href="#syndicat">Espace adhérent', '<a class="lk" href="%s">Espace adhérent' % PRO, 1)
    h = h.replace('<a class="lk" href="#syndicat">Les services</a>', '<a class="lk" href="%s/pro/syndicat/services">Les services</a><a class="lk" href="%s/syndicat/nos-appellations">Nos appellations</a>' % (B, B), 1)
    h = h.replace('<a class="lk" href="#article">Lire le portrait de la semaine', '<a class="lk" href="#article">Les vies de vignerons', 1)
    h = h.replace('<li><a href="#syndicat">Espace adhérent', '<li><a href="%s">Espace adhérent' % PRO, 1)
    docs = ''.join('<li><a href="%s%s"><span>%s</span><svg class="ico"><use href="#i-arrow"/></svg></a></li>' % (B, u, l) for u, l in (
        ('/pro/services/reglement-et-formulaires', 'Règlements et formulaires'), ('/pro/actus/bordeaux-info/linfo-des-bordeaux-2026', 'L’Info des Bordeaux 2026'),
        ('/pro/services/gdon/presentation', 'GDON'), ('/pro/services/boite-a-outils', 'Boîte à outils')))
    h = re.sub(r'<ul class="docs">.*?</ul>', lambda m: '<ul class="docs">' + docs + '</ul>', h, count=1, flags=re.S)
    h = h.replace('<h3>Documents 2026</h3>', '<h3>Espace adhérent</h3>', 1)
    h = h.replace(' Numéro d’accises obligatoire depuis 2026.', '', 1)
    h = h.replace('<a class="lk" href="#capsules">Le catalogue', '<a class="lk" href="#capsules">Service capsules', 1)
    h = h.replace('<div class="cap"><b>La Confrérie a 30 ans</b>', '<a class="cap" href="%s/30-ans-de-lordre-des-vignerons-des-bordeaux-et-bordeaux-superieur" style="text-decoration:none"><b>La Confrérie a 30 ans</b>' % B, 1)
    h = h.replace('depuis 1996</span></div></div>', 'depuis 1996</span></a></div>', 1)
    if news_www:
        f = news_www[0]
        une = UNE % dict(href=esc(f['href']), img=esc(f['img']), alt=esc(f['alt']), title=esc(f['title']), ex=esc(f['ex']), B=B,
                         evs=''.join(_ev(n) for n in news_pro[:4]), cards=_news_cards(news_www[1:4]))
        h = re.sub(r'<section class="sec" id="une".*?\n </section>', lambda m: une, h, count=1, flags=re.S)
    h = h.replace('<p>Une fois par mois&nbsp;: les portraits de vignerons, les ateliers de la Cave et l’agenda. Pas plus.</p>', '')
    h = h.replace('J’accepte de recevoir la lettre. Désinscription en un clic, à tout moment (Brevo).', 'J’accepte de recevoir la lettre de Planète Bordeaux.')
    h = h.replace('C’est noté&nbsp;! Première lettre au début du mois prochain.', 'Maquette&nbsp;: rien n’est envoyé.')
    h = h.replace('<a class="btn" href="#venir"><svg class="ico"><use href="#i-pin"/></svg>Itinéraire</a>',
                  '<a class="btn" href="https://goo.gl/maps/J8ZyMx7Dx7A2" target="_blank" rel="noopener"><svg class="ico"><use href="#i-pin"/></svg>Itinéraire</a>', 1)
    h = relink(fill(unstar(h)), B + '/')
    h = h.replace('href="%s/#' % B, 'href="#')
    h = '<div class="tpl" id="accueil">' + h + '\n</div>'
    if FUSION:
        import fusion53_accueil
        h = fusion53_accueil.home53(h, news_www, news_pro)
    if ARBO:
        import fusion54_arbo
        h = fusion54_arbo.home54(h, news_www, news_pro)
    return h

def _crumb(label):
    return '<nav class="crumb" aria-label="Fil d’Ariane"><a href="%s/">Accueil</a><span aria-hidden="true">/</span><span>%s</span></nav>' % (B, label)

def page_salles():
    h = _tpl('salles')
    h = h.replace('<div class="s-intro">\n    <div>', '<div class="s-intro">\n    <div>' + _crumb('Location de salles'), 1)
    h = h.replace('<a class="btn" href="#accueil">Retour à l’accueil</a>', '<a class="btn" href="#accueil">Retour à l’accueil</a></div><p class="mq-note">Maquette&nbsp;: aucune demande n’est envoyée.</p><div hidden>', 1)
    # l'Espace Bordeaux réutilisait une photo de l'accueil (#im-merlot2) : on l'ajoute au registre des photos de la page
    h = h.replace('<div id="roomImgs" hidden>', '<div id="roomImgs" hidden>\n    <img id="im-merlot2" src="{{IMG:c_salle_03_salle}}" alt="" width="1600" height="1067">', 1)
    h = relink(fill(unstar(h)), B + '/location-de-salles')
    return '<div class="tpl" id="salles">' + h + '\n</div>'

def page_cave():
    a = _tpl('accueil')
    cave = section(a, 'cave').replace('<h2 id="caveT">', '<h1 id="caveT" class="cave-h1">').replace('Le prix du producteur, la dégustation en plus.</h2>', 'Le prix du producteur, la dégustation en plus.</h1>', 1)
    cave = cave.replace('<div class="cave-l">', '<div class="cave-l">' + _crumb('La Cave des Bordeaux').replace('class="crumb"', 'class="crumb on-red-c"'), 1)
    cave = cave.replace('<p class="note" style="margin-top:18px">* Prix de maquette.',
                        '<p class="btns" style="margin-top:22px"><a class="lk" href="%s/accords-mets-vins">Les accords mets et vins <svg class="ico"><use href="#i-arrow"/></svg></a><a class="lk" href="%s/cepages">Les cépages</a><a class="lk" href="%s/millesimes">Les millésimes</a></p>\n     <p class="note" style="margin-top:18px">* Prix de maquette.' % (B, B, B), 1)
    pick = '''
 <section class="sec" aria-labelledby="pickT" style="padding-top:0">
  <div class="wrap">
   <div class="sh"><h2 class="t2" id="pickT">Bien choisir son <span class="edo rv">vin</span></h2><p>Les fiches du site pour préparer votre visite&nbsp;: les cépages, les millésimes et les recettes des vignerons.</p></div>
   <div class="rel-g rel3">
    <a class="rc" href="%s/accords-mets-vins"><div class="ph"><img src="{{IMG:c_vin_shootingn2_civb_emmatournier_89}}" alt="" width="1061" height="1600" loading="lazy"></div><span class="tag cav" style="justify-self:start">Recettes</span><h3>Accords mets et vins</h3><p>Une recette, un vin de Bordeaux pour l’accompagner.</p></a>
    <a class="rc" href="%s/cepages"><div class="ph"><img src="{{IMG:c_vignoble_06_raisin}}" alt="" width="1600" height="1067" loading="lazy"></div><span class="tag syn" style="justify-self:start">Vignoble</span><h3>Les cépages</h3><p>Merlot, cabernets, sauvignon, sémillon…</p></a>
    <a class="rc" href="%s/millesimes"><div class="ph"><img src="{{IMG:c_vin_019_vin}}" alt="" width="1067" height="1600" loading="lazy"></div><span class="tag sal" style="justify-self:start">Millésimes</span><h3>Les millésimes</h3><p>Les tendances année par année.</p></a>
   </div>
  </div>
 </section>''' % (B, B, B)
    venir = section(a, 'venir')
    return relink(fill(unstar(cave + pick + venir)), B + '/la-cave-des-bordeaux')

def page_syndicat():
    a = _tpl('accueil')
    syn = section(a, 'syndicat')
    syn = syn.replace('<section class="sec" id="syndicat" aria-labelledby="synT" style="padding-top:0">', '<section class="sec" id="syndicat" aria-labelledby="synT">', 1)
    syn = syn.replace('<div class="sh"><h2 class="t2" id="synT">', '<div class="sh">' + _crumb('Le Syndicat').replace('class="crumb"', 'class="crumb" style="flex-basis:100%;margin-bottom:0"') + '<h1 class="t2 syn-h1" id="synT">', 1)
    syn = syn.replace('<span class="edo rv">vignerons</span></h2>', '<span class="edo rv">vignerons</span></h1>', 1)
    syn = syn.replace('<div class="bx line">\n     <h3>Documents 2026</h3>', '<div class="bx line" id="documents">\n     <h3>Documents 2026</h3>', 1)
    more = '''
 <section class="sec" aria-labelledby="moreT" style="padding-top:0">
  <div class="wrap">
   <div class="sh"><h2 class="t2" id="moreT">Le Syndicat, en <span class="edo rv">détail</span></h2></div>
   <div class="types">
    <a class="ty" href="%s/syndicat/histoire" style="--c:var(--beige)"><svg class="rd"><use href="#raisin"/></svg><span><b>Histoire</b><span>De 1936 à aujourd’hui, en frise</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
    <a class="ty" href="%s/syndicat/nos-appellations" style="--c:var(--rouge)"><svg class="rd"><use href="#raisin"/></svg><span><b>Nos appellations</b><span>3 AOP, 1 IG et l’art de la dégustation</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
    <a class="ty" href="%s/syndicat/partenaires" style="--c:var(--rose)"><svg class="rd"><use href="#raisin"/></svg><span><b>Nos partenaires</b><span>Ceux avec qui nous travaillons</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
    <a class="ty" href="%s/millesimes" style="--c:var(--jaune)"><svg class="rd"><use href="#raisin"/></svg><span><b>Millésimes</b><span>Les tendances année par année</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
    <a class="ty" href="%s/cepages" style="--c:var(--sup)"><svg class="rd"><use href="#raisin"/></svg><span><b>Cépages</b><span>Les cépages du vignoble bordelais</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
    <a class="ty" href="%s/actualites" style="--c:var(--claret)"><svg class="rd"><use href="#raisin"/></svg><span><b>Actualités</b><span>La vie du Syndicat et du vignoble</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
   </div>
  </div>
 </section>''' % (B, B, B, B, B, B)
    vis = section(a, 'visages').replace('<section class="sec vis" id="visages"', '<section class="sec vis" id="visages" style="padding-top:0"', 1)
    return relink(fill(syn + more + vis), B + '/le-syndicat')

def page_capsules():
    return relink(fill('''
 <section class="cap-head" aria-labelledby="capT">
  <div class="wrap cave-g">
   <div>
    ''' + _crumb('Service capsules') + '''
    <h1 class="t1" id="capT">Service <span class="edo rv">capsules</span></h1>
    <p class="lead" style="margin-top:18px">Capsules et CRD pour les producteurs de toutes les AOP, à retirer sur place. Numéro d’accises obligatoire depuis 2026.</p>
    <ul class="facts">
     <li><svg class="ico"><use href="#i-clock"/></svg><span><span class="st" data-st="capsules"><span class="lab">—</span><span class="txt"></span></span><br>Du lundi au jeudi, 8 h 30–12 h et 14 h–16 h 30 · le vendredi, 8 h 30–12 h</span></li>
     <li><svg class="ico"><use href="#i-users"/></svg><span><b>Pour les producteurs de toutes les AOP</b>, adhérents ou non</span></li>
     <li><svg class="ico"><use href="#i-doc"/></svg><span><b>Numéro d’accises obligatoire</b> depuis 2026</span></li>
     <li><svg class="ico"><use href="#i-phone"/></svg><span><b>05 57 97 19 20</b> · à retirer sur place, à Planète Bordeaux</span></li>
    </ul>
    <div class="btns"><a class="btn" href="''' + PRO + '''"><svg class="ico"><use href="#i-user"/></svg>Espace adhérent</a><a class="btn line" href="#contact-capsules">Contact</a></div>
   </div>
   <div class="cave-ph cap-ph"><img src="{{IMG:c_vin_010_cuve}}" alt="Des jarres de vinification en terre cuite, au chai, avec leurs étiquettes de millésime" width="1600" height="1067"></div>
  </div>
 </section>
 <section class="sec" aria-labelledby="capP">
  <div class="wrap">
   <div class="sh"><h2 class="t2" id="capP">Vous êtes <span class="edo rv">producteur</span></h2><p>Le Syndicat, la Cave et les capsules&nbsp;: tout est sous le même toit, à Beychac-et-Caillau.</p></div>
   <div class="types">
    <a class="ty" href="''' + PRO + '''" style="--c:var(--beige)"><svg class="rd"><use href="#raisin"/></svg><span><b>Espace adhérent</b><span>Documents, services, élus</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
    <a class="ty" href="#syndicat" style="--c:var(--beige)"><svg class="rd"><use href="#raisin"/></svg><span><b>Le Syndicat</b><span>Cahiers des charges 2026, L’Info des Bordeaux</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
    <a class="ty" href="#cave" style="--c:var(--rouge)"><svg class="rd"><use href="#raisin"/></svg><span><b>Mettre son vin à la Cave</b><span>Dépôt-vente pour les producteurs</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
    <a class="ty" href="''' + B + '''/syndicat/nos-appellations" style="--c:var(--rouge)"><svg class="rd"><use href="#raisin"/></svg><span><b>Nos appellations</b><span>Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux, Fine Bordeaux</span></span><svg class="ico"><use href="#i-arrow"/></svg></a>
   </div>
  </div>
 </section>
 <section class="sec" id="contact-capsules" aria-labelledby="ccT" style="padding-top:0">
  <div class="wrap">
   <div class="bx jaune cap-box">
    <h2 id="ccT">Une question sur vos capsules&nbsp;?</h2>
    <p>Appelez le service au <a href="tel:+33557971920"><b>05 57 97 19 20</b></a>, ou écrivez-nous depuis la page contact.</p>
    <div class="bt"><a class="lk" href="''' + B + '''/contact">Nous écrire <svg class="ico"><use href="#i-arrow"/></svg></a><a class="lk" href="#venir">Venir à Planète Bordeaux</a></div>
   </div>
  </div>
 </section>'''), B + '/service-capsules')

PF_LINKS = {  # liens réels
    'particulier': [('Goûter et acheter à la Cave', '#cave'), ('Organiser une réception', '#devis'), ('Les rendez-vous de l’agenda', '#une'), ('Accords mets et vins', B + '/accords-mets-vins'), ('Les mots du vin', B + '/lexique-mots-vin')],
    'producteur': [('Espace adhérent', PRO), ('Service capsules', '#capsules'), ('Règlements et formulaires', B + '/pro/services/reglement-et-formulaires'), ('L’Info des Bordeaux', B + '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026'), ('Mettre son vin à la Cave', '#cave'), ('Nos appellations', B + '/syndicat/nos-appellations')],
    'professionnel': [('Séminaires et réunions', '#salles'), ('Demander un devis', '#devis'), ('Accès et parking', '#venir'), ('Nous contacter', B + '/contact'), ('Les actualités', B + '/actualites')],
}
PF_IMG = {'particulier': ('c_cave_08_cave', 'Le caveau de dégustation de la Cave, avec ses barriques blanches'),
          'producteur': ('c_vignoble_recolte_main_12_favoreat', 'Deux mains déposent des grappes de raisin noir dans une caisse de vendange'),
          'professionnel': ('c_salle_03_salle', 'La salle Merlot, vaste et lumineuse, ouverte sur les vignes par de grandes baies')}

def page_vous():
    cards = []
    for k, c, t, d, _ in PROFILS[FR]:
        im, alt = PF_IMG[k]
        li = ''.join('<li><a href="%s">%s<svg class="ico"><use href="#i-arrow"/></svg></a></li>' % (h, esc(l)) for l, h in PF_LINKS[k])
        cards.append(f'''<article class="pf2" id="{k}" style="--c:{c}"><div class="ph"><img src="{{{{IMG:{im}}}}}" alt="{alt}" width="1600" height="1067" loading="lazy"></div>
<div class="pf2-t"><h2><svg class="rd"><use href="#raisin"/></svg>{t}</h2><p>{d}</p><ul>{li}</ul></div></article>''')
    return relink(fill('''
 <section class="art-h vous-h" aria-labelledby="vT"><div class="wrap"><div class="in">''' + _crumb('Vous êtes…') + '''
  <h1 id="vT">Vous êtes… <span class="edo rv">bienvenue</span></h1>
  <p class="chapo">Planète Bordeaux, c’est la maison des vignerons de Bordeaux et Bordeaux Supérieur. Leur Cave au prix producteur, six salles à louer, leur Syndicat et le service capsules&nbsp;: tout est sous le même toit, à Beychac-et-Caillau.</p>
 </div></div></section>
 <section class="sec" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap"><div class="pf2-g">''' + ''.join(cards) + '''</div></div></section>'''), B + '/vous-etes')

NEW_PAGES = {
    '/la-cave-des-bordeaux': ('La Cave des Bordeaux – Planète Bordeaux', 'Plus de 500 vins des vignerons de Bordeaux et Bordeaux Supérieur, au prix du domaine, avec la dégustation en plus.', None, 'tpl-da tpl-cave'),
    '/location-de-salles': ('Location de salles – Planète Bordeaux', 'Six espaces pour recevoir jusqu’à 250 personnes au milieu des vignes, à Beychac-et-Caillau : séminaires, réunions, réceptions.', None, 'tpl-da tpl-salles'),
    '/vous-etes': ('Vous êtes… – Planète Bordeaux', 'Particulier, producteur ou professionnel : ce que Planète Bordeaux vous propose.', None, 'tpl-da tpl-vous'),
    '/le-syndicat': ('Le Syndicat – Planète Bordeaux', 'Les pages du Syndicat des Bordeaux et Bordeaux Supérieur : présentation, services, délégués, chiffres-clés, histoire, appellations, partenaires.', None, 'tpl-da tpl-syndicat'),
}
FR_SEUL = ()
if ARBO:   # DA 54 : le parcours « Publier dans l'agenda » (maquette Figma « Formulaire événements V2 », 30 nov.)
    import fusion54_agenda
    NEW_PAGES.update(fusion54_agenda.PAGES)
    FR_SEUL = tuple(fusion54_agenda.PAGES)
    import fusion54_confrerie   # corrections du 1er déc. : la page de la Confrérie (FR et EN)
    NEW_PAGES.update(fusion54_confrerie.PAGES)
