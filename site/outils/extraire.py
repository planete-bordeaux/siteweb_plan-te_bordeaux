#!/usr/bin/env python3
# Sortie des contenus modifiables de la DA 54 pour le CMS (une fois, puis le CMS prend le relais).
#   python3 site/outils/extraire.py --ecraser
# ATTENTION : réécrit site/contenu (et triaina.config.yml) depuis la DA 54. Une fois le CMS en service, les
# modifications faites par l'équipe vivent dans site/contenu : ne relancez plus ce script (d'où --ecraser).
# Lit maquettes/da54 (transformé comme en production : production/build_production.py), et écrit :
#   site/contenu/…      les contenus JSON (Git est la base de données du CMS)
#   site/gabarits/…     les gabarits HTML (la page DA 54 avec les repères ⟦…⟧ et data-triaina)
#   site/gabarits/_modeles.json   les modèles des éléments de liste
#   triaina.config.yml  ce que le CMS affiche (écrans générés à partir des schémas)
# Pages modifiables (décision du 7 décembre 2026) : les pages de structure (accueil, rubriques, Syndicat, Cave,
# salles, Confrérie, agenda, contact, espace adhérent, pages légales…) et toutes les pages publiées depuis le
# 1er janvier 2025 (site/donnees/pages-typo.json, dates de l'ancien WordPress). Les autres restent figées.
import os, re, sys, json, html, importlib.util, copy, subprocess
from bs4 import BeautifulSoup, Tag, NavigableString

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PROJ = os.path.dirname(SITE)
SRC = os.path.join(PROJ, 'maquettes', 'da54')
sys.path.insert(0, HERE)
from compilateur import Compilateur, Portee, _ident, _texte, _classes, _prefixe, fusionne

spec = importlib.util.spec_from_file_location('bp', os.path.join(PROJ, 'production', 'build_production.py'))
BP = importlib.util.module_from_spec(spec); spec.loader.exec_module(BP)

# ------------------------------------------------------------------ quelles pages
STRUCTURE = ['', 'le-syndicat', 'la-cave-des-bordeaux', 'location-de-salles', 'la-confrerie', 'vous-etes', 'agenda', 'actualites',
             'contact', 'proposer-un-evenement', 'pro', 'syndicat/nos-appellations', 'syndicat/histoire', 'syndicat/partenaires',
             'pro/syndicat/presentation/roles-missions', 'pro/syndicat/services/organigramme', 'pro/syndicat/chiffres-cles',
             'pro/syndicat/services/les-services', 'pro/syndicat/delegues-cantonaux', 'pro/info-speciale-le-mot-du-president',
             'mentions-legales', 'politique-de-confidentialite', 'cookies', 'pro/contact', 'pro/news-pro', '404']
TYPO = {'Article / actualité': 'articles', 'Flash (e-mail adhérents)': 'flashs', 'Lettre d’information pro': 'lettres_pro',
        'Pages de contenu': 'pages_recentes', 'Pages pro': 'pages_recentes', 'Article pro': 'pages_recentes'}
COLLECTIONS = {
    'articles': ('Articles et actualités', 'Les articles publiés depuis 2025 (/actualites/…).', True),
    'pages_recentes': ('Autres pages depuis 2025', 'Pages de contenu, pages et articles de l’espace adhérent publiés depuis 2025.', False),
    'flashs': ('Flashs (e-mails)', 'Les flashs envoyés aux adhérents depuis 2025, tels qu’affichés sur le site.', False),
    'lettres_pro': ('Lettres d’information pro', 'L’Info des Bordeaux : les lettres pro depuis 2025, telles qu’affichées sur le site.', False),
}


def lire(rel):
    f = os.path.join(SRC, rel, 'index.html')
    if not os.path.isfile(f): return None
    s = open(f, encoding='utf-8', errors='surrogateescape').read()
    return BP.transforme(s, (rel + '/index.html').lstrip('/'))


def lang_de(rel):
    return 'en' if rel == 'en' or rel.startswith('en/') or rel.startswith('pro/en') else 'fr'


def en_de(h):
    m = re.search(r'<link rel="alternate" hreflang="en" href="([^"]+)"', h) or re.search(r'href="([^"]+)" hreflang="en"', h)
    if not m: return None
    p = re.sub(r'^https?://[^/]+', '', m.group(1)).strip('/')
    return p if p not in ('en', 'pro/en') else None


def ident(rel):
    return _ident(rel.replace('/', '-'), 'accueil') if rel not in ('', 'en') else 'accueil'


# ------------------------------------------------------------------ compilation d'une page
MODELES = {}


def compile_page(rel, h):
    """Renvoie (gabarit, valeurs, champs) pour une page entière."""
    soup = BeautifulSoup(h, 'html.parser')
    comp = Compilateur(MODELES)
    racine = Portee()
    racine.pris = {k: 1 for k in ('titre', 'url', 'date', 'page', 'seo')}   # champs de base des contenus
    # SEO (tête de page)
    seo = Portee()
    t = soup.find('title')
    if t is not None:
        brut = t.get_text()
        seo.ajoute('title', 'Balise title', {'type': 'seo_title'}, brut.strip())
        t.string = brut[:len(brut) - len(brut.lstrip())] + '⟦s:seo.title⟧' + brut[len(brut.rstrip()):]
    for attr, nom, label, typ in (('name', 'description', 'Meta description', 'seo_description'),
                                  ('property', 'og:title', 'Titre de partage', 'string'),
                                  ('property', 'og:description', 'Description de partage', 'text'),
                                  ('property', 'og:image', 'Image de partage', 'image')):
        m = soup.find('meta', attrs={attr: nom})
        if m is not None and m.has_attr('content'):
            n = seo.ajoute(_ident(nom.replace('og:', 'og_')), label, {'type': typ}, m['content'])
            m['content'] = '⟦a:seo.%s⟧' % n
    racine.champs.append({'name': 'seo', 'label': 'SEO', 'type': 'object', 'collapsed': True,
                          'description': 'Ce qui s’affiche dans Google et lors d’un partage sur les réseaux sociaux.', 'fields': seo.champs})
    racine.valeurs['seo'] = seo.valeurs
    main = soup.find('main')
    if main is None:
        # e-mails (flash) : tout le corps est le contenu
        main = soup.find('body')
        cible = main.find(attrs={'data-email-body': True}) or main
        _compile_email(comp, cible, racine)
    else:
        enfants = [c for c in main.children if isinstance(c, Tag)]
        while len(enfants) == 1 and enfants[0].name == 'div' and not comp._est_conteneur_blocs(enfants[0]):
            enfants = [c for c in enfants[0].children if isinstance(c, Tag)]
        for c in enfants:
            if c.name in ('script', 'style'): continue
            body = c.find(attrs={'data-email-body': True}) if c.name == 'section' else None
            if body is not None:
                sous = Portee(2); _compile_email(comp, body, sous)
                racine.champs.append({'name': 'lettre', 'label': 'Lettre', 'type': 'object', 'collapsed': False, 'fields': sous.champs})
                racine.valeurs['lettre'] = sous.valeurs
                _prefixe(body, 'lettre')
                continue
            comp.section(c, racine)
    return str(soup), racine.valeurs, racine.champs


def _compile_email(comp, body, portee):
    """Corps d'un e-mail (tableaux) : on descend jusqu'aux tableaux frères (rubriques, encarts) qui deviennent une liste."""
    comp.parcourt(body, portee)


# ------------------------------------------------------------------ schémas : union pour une collection


def ecrit(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.endswith('.html') and os.sep + 'gabarits' + os.sep in path: s = factorise(s)
    open(path, 'w', encoding='utf-8').write(s)


# Blocs identiques d'une page à l'autre (sprite d'icônes, en-tête, pied de page) : stockés une fois dans
# site/gabarits/_communs.json et appelés par ⟦I:clé⟧ (le menu et le pied sont ensuite refaits par construire.mjs).
COMMUNS = {}
BLOCS_COMMUNS = [re.compile(r'<svg aria-hidden="true" focusable="false" height="0" style="position:absolute" width="0">.*?</svg>', re.S),
                 re.compile(r'<header\b[^>]*class="hd[ "][^>]*>.*?</header>', re.S),
                 re.compile(r'<footer class="ft54">.*?</footer>', re.S)]


def factorise(s):
    import hashlib
    for rx in BLOCS_COMMUNS:
        def rem(m):
            if '⟦' in m.group(0): return m.group(0)
            k = hashlib.sha1(m.group(0).encode('utf-8')).hexdigest()[:10]
            COMMUNS[k] = m.group(0)
            return '⟦I:%s⟧' % k
        s = rx.sub(rem, s, count=1)
    return s


def main():
    if '--ecraser' not in sys.argv:
        sys.exit('site/contenu serait réécrit depuis la DA 54 (modifications faites dans le CMS perdues).\n'
                 'Relancez avec --ecraser si c’est bien voulu.')
    import shutil
    for d in ('contenu', 'gabarits'):
        shutil.rmtree(os.path.join(SITE, d), ignore_errors=True)
    typo = json.load(open(os.path.join(SITE, 'donnees', 'pages-typo.json'), encoding='utf-8'))
    entrees_fichiers = []       # pages de structure : une entrée par page et par langue
    collections = {k: {'fr': [], 'en': []} for k in COLLECTIONS}
    schemas = {k: [] for k in COLLECTIONS}
    faits = set()

    def page_structure(rel):
        if rel in faits: return
        h = lire(rel)
        if h is None: print('  absente :', rel); return
        faits.add(rel)
        lang = lang_de(rel)
        gab, val, champs = compile_page(rel, h)
        pid = ident(rel.replace('en/', '', 1) if rel.startswith('en/') else rel.replace('pro/en/', 'pro/', 1))
        url = '/' + rel if rel else '/'
        titre = _titre(h, rel)
        doc = {'page': titre, 'url': url}; doc.update(val)
        chemin = 'site/contenu/pages/%s/%s.json' % (lang, pid)
        ecrit(os.path.join(PROJ, chemin), json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
        ecrit(os.path.join(PROJ, chemin.replace('site/contenu/', 'site/gabarits/').replace('.json', '.html')), gab)
        entrees_fichiers.append((lang, pid, titre, url, chemin, champs))
        return h

    print('Pages de structure…')
    for rel in STRUCTURE:
        h = page_structure(rel)
        if h:
            en = en_de(h)
            if en and os.path.isfile(os.path.join(SRC, en, 'index.html')): page_structure(en)
    for rel in ('en', 'en/agenda', 'en/404'):
        if os.path.isfile(os.path.join(SRC, rel, 'index.html')): page_structure(rel)

    print('Pages depuis 2025…')
    for url, (t, lang, date) in sorted(typo.items()):
        rel = url.strip('/')
        if not date or date < '2025' or t not in TYPO or rel in faits: continue
        if re.search(r' \d+$', rel): continue
        h = lire(rel)
        if h is None: continue
        coll = TYPO[t]
        gab, val, champs = compile_page(rel, h)
        slug = _ident(rel.replace('/', '--'), 'page')[:80] if False else re.sub(r'[^a-z0-9-]+', '-', rel.lower().replace('/', '--')).strip('-')[:90]
        doc = {'titre': _titre(h, rel), 'url': '/' + rel, 'date': date[:10] if len(date) >= 10 else date}
        doc.update(val)
        chemin = 'site/contenu/%s/%s/%s.json' % (coll, lang, slug)
        ecrit(os.path.join(PROJ, chemin), json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
        ecrit(os.path.join(PROJ, chemin.replace('site/contenu/', 'site/gabarits/').replace('.json', '.html')), gab)
        schemas[coll] = fusionne(schemas[coll], champs)
        collections[coll][lang].append(slug)
        faits.add(rel)

    for lang, rel in (('fr', ''), ('en', 'en')):
        doc = {'url': '/' + rel if rel else '/'}; doc.update(commun(lire(rel)))
        ecrit(os.path.join(SITE, 'contenu', 'commun', lang + '.json'), json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
    # gabarit des nouveaux articles créés dans le CMS : celui de l'article le plus récent de chaque langue
    for lang in ('fr', 'en'):
        recents = sorted((json.load(open(os.path.join(SITE, 'contenu', 'articles', lang, f), encoding='utf-8')).get('date', ''), f)
                         for f in collections['articles'][lang] and [x + '.json' for x in collections['articles'][lang]])
        if recents:
            src = os.path.join(SITE, 'gabarits', 'articles', lang, recents[-1][1].replace('.json', '.html'))
            ecrit(os.path.join(SITE, 'gabarits', 'articles', lang, '_modele.html'), open(src, encoding='utf-8').read())
    ecrit(os.path.join(SITE, 'gabarits', '_modeles.json'), json.dumps(MODELES, ensure_ascii=False, indent=0) + '\n')
    ecrit(os.path.join(SITE, 'gabarits', '_communs.json'), json.dumps(COMMUNS, ensure_ascii=False, indent=0) + '\n')
    ecrit(os.path.join(SITE, 'donnees', 'pages-modifiables.json'), json.dumps(sorted(faits), ensure_ascii=False, indent=0) + '\n')
    config(entrees_fichiers, collections, schemas)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'boites.py')], check=True)  # position et style des textes
    n = len(entrees_fichiers) + sum(len(v['fr']) + len(v['en']) for v in collections.values())
    print('%d pages modifiables, %d modèles d’éléments' % (n, len(MODELES)))


def commun(h):
    """Menu et pied de page, lus dans la page d'accueil (fusion54_arbo.nav et footer)."""
    s = BeautifulSoup(h, 'html.parser')
    nav = s.find('nav', class_='nav')
    menu = []
    for dd in nav.find_all('div', class_='dd', recursive=False):
        a = dd.find('a', recursive=False)
        kids = []
        couleur = None
        for k in dd.select('.pv53-l > a'):
            m = re.search(r'var\(--(\w+)\)', k.get('style', ''))
            couleur = couleur or (m.group(1) if m else None)
            it = {'texte': _texte(k), 'lien': k['href']}
            if k.get('data-pv'): it['apercu'] = k['data-pv']
            kids.append(it)
        menu.append({'texte': _texte(a), 'lien': a['href'], 'couleur': couleur or 'sup', 'sous_menu': kids})
    ft = s.find('footer', class_='ft54')
    ident_ = ft.find(class_='ft54-id')
    tel = ident_.find('p', class_='tel')
    adr = ident_.find('address')
    pied = {'nom': _texte(ident_.find('b')), 'lieu': _texte(ident_.find('small')),
            'adresse': ''.join(str(c) for c in adr.contents),
            'accueil': _texte(tel.find('b')), 'telephone': _texte(tel.find('a', href=re.compile('^tel:'))),
            'email': _texte(tel.find('a', href=re.compile('^mailto:'))),
            'reseaux': [{'texte': _texte(a), 'lien': a['href']} for a in ident_.select('.soc54 a')],
            'mention': _texte(ft.find('p', class_='evin')),
            'copyright': _texte(ft.select_one('.ft54-legal > span')),
            'liens_legaux': [{'texte': _texte(a), 'lien': a['href']} for a in ft.select('.ft54-legal nav a')],
            'espace_adherent': _texte(ft.select_one('.ft54-bt a'))}
    return {'menu': menu, 'pied': pied}


def _titre(h, rel):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S) or re.search(r'<p class="mail-t">(.*?)</p>', h, re.S) or re.search(r'<title>(.*?)</title>', h, re.S)
    t = re.sub(r'<[^>]+>', '', m.group(1)) if m else ''
    t = re.sub(r'\s+', ' ', html.unescape(t)).strip()
    return t or ('Accueil' if rel in ('', 'en') else rel.rsplit('/', 1)[-1])


# ------------------------------------------------------------------ triaina.config.yml
LANGUES = {'fr': 'Français', 'en': 'English'}


MAX_NIVEAUX = 8   # comme le CMS (src/lib/config/parse.ts, MAX_DEPTH)


def limite(champs, niveau=1):
    """Le CMS accepte 8 niveaux d'imbrication : position et style retirés des éléments trop profonds."""
    trop = 0
    for f in champs:
        if niveau > MAX_NIVEAUX: trop += 1
        if f.get('type') == 'object': trop += limite(f['fields'], niveau + 1)
        elif f.get('type') == 'list':
            it = f['item']
            if it.get('type') == 'object':
                if niveau + 3 > MAX_NIVEAUX:
                    it['fields'] = [x for x in it['fields'] if x['name'] not in ('decalage', 'apparence')]
                trop += limite(it['fields'], niveau + 2)
            elif niveau + 1 > MAX_NIVEAUX: trop += 1
    return trop


SECTIONS_COLL = {'art': 'Article', 'pp_hero': 'En-tête de la page', 'lp': 'Contenu', 'lp_main': 'Contenu', 'lnav': 'Navigation de la page',
                 'infos': 'Encadré « Vos infos »', 'mail_h': 'En-tête de la lettre', 'lettre': 'Lettre'}
LISTES_COLL = {'liste_p': 'Paragraphes', 'liste_li': 'Éléments de liste', 'liste_a': 'Liens', 'liste_div': 'Blocs', 'liste_span': 'Textes',
               'tables': 'Tableaux', 'h3s': 'Intertitres', 'corps': 'Corps de la page (blocs)'}


def libelles_generiques(champs):
    """Collections : le schéma réunit des dizaines de pages, les libellés tirés du texte d'une page n'ont plus de sens."""
    for f in champs:
        m = re.match(r'^(.*?)(?:_(\d+))?$', f['name'])
        base, n = m.group(1), m.group(2)
        if f['name'] in ('seo', 'decalage', 'apparence'): continue  # libellés fixes (SEO, position, style)
        if f['type'] == 'object':
            f['label'] = SECTIONS_COLL.get(f['name'], 'Section ' + f['name'].replace('_', ' '))
            libelles_generiques(f['fields'])
        elif f['type'] == 'list':
            f['label'] = LISTES_COLL.get(base, 'Liste ' + base.replace('_', ' ')) + (' ' + n if n else '')
            if f['item'].get('type') == 'object': libelles_generiques(f['item']['fields'])


# Bouton « Mettre en avant » des articles (clé promote du CMS) : la carte de l’article ajoutée en tête de l’accueil
# (10 cartes au plus) ou de la liste des actualités. Photo : la première de l’article, sinon une photo de la DA.
def _mise_en_avant(lang):
    pre = '/en' if lang == 'en' else ''
    lien = ['{url}', pre + '/actualites/{$slug}']
    image = ['{art.corps.*.image}', '/_da/img/c_vignoble_brouillard_paysage_13_favoreat.webp']
    alt = ['{art.corps.*.image_alt}', '{titre}']
    return [
        {'label': 'l’accueil', 'file': 'site/contenu/pages/%s/accueil.json' % lang,
         'list': 'actualites.faces', 'match': 'lien', 'position': 'start', 'max': 10, 'locales': [lang],
         'item': {'lien': lien, 'image': image, 'image_alt': alt, 'etiquette': 'Actualité' if lang == 'fr' else 'News',
                  'sous_titre': '{titre}', 'texte': '{art.corps.*.texte|texte|90}', 'modele': 'mb1f70d5e'}},
        {'label': 'la liste des actualités',
         'file': 'site/contenu/pages/%s/actualites.json' % lang,
         'list': 'arch.items', 'match': 'lien', 'position': 'start', 'locales': [lang],
         'item': {'lien': lien, 'image': image, 'image_alt': alt,
                  'sous_titre': ['<a href="{url}">{titre|html}</a>', '<a href="%s/actualites/{$slug}">{titre|html}</a>' % pre],
                  'texte': '{art.corps.*.texte|texte|300}', 'lien_2': 'lire plus' if lang == 'fr' else 'read more',
                  'lien_2_adresse': lien, 'modele': 'm05f78d55'}},
    ]


MISE_EN_AVANT = _mise_en_avant('fr') + _mise_en_avant('en')


def config(entrees, collections, schemas):
    import yaml
    global SansAlias

    class SansAlias(yaml.SafeDumper):
        # pas d'ancres YAML (&id001 / *id001) : le CMS les refuse au-delà d'un petit nombre
        def ignore_aliases(self, data): return True
    contenu = []
    base = [{'name': 'page', 'label': 'Page', 'type': 'string', 'readonly': True},
            {'name': 'url', 'label': 'Adresse', 'type': 'string', 'readonly': True}]
    contenu.append({'name': 'commun', 'label': 'Menu et pied de page', 'description': 'Le menu, le pied de page et les coordonnées, sur toutes les pages.',
                    'type': 'file', 'path': 'site/contenu/commun/{locale}.json', 'preview': '{url}', 'group': 'Tout le site',
                    'fields': COMMUN_CHAMPS})
    for _, _, _, _, _, champs in entrees: limite(champs, 1)
    for coll in schemas: limite(schemas[coll], 1); libelles_generiques(schemas[coll])
    for lang, pid, titre, url, chemin, champs in entrees:
        contenu.append({'name': ('page-' if lang == 'fr' else 'page-en-') + pid.replace('_', '-'), 'label': titre,
                        'type': 'file', 'path': chemin, 'preview': url, 'group': 'Pages principales · ' + LANGUES[lang],
                        'fields': base + champs})
    for coll, (label, desc, creer) in COLLECTIONS.items():
        if not (collections[coll]['fr'] or collections[coll]['en']): continue
        champs = [{'name': 'titre', 'label': 'Titre', 'type': 'string', 'required': True},
                  {'name': 'url', 'label': 'Adresse', 'type': 'string', 'readonly': not creer,
                   'description': 'Adresse de la page sur le site (ex. /actualites/mon-article).'},
                  {'name': 'date', 'label': 'Date de publication', 'type': 'string'}] + schemas[coll]
        contenu.append({'name': coll.replace('_', '-'), 'label': label, 'description': desc, 'type': 'collection',
                        'path': 'site/contenu/%s/{locale}' % coll, 'format': 'json', 'label_field': 'titre', 'create': creer,
                        'delete': creer, 'preview': '{url}', 'group': 'Depuis 2025',
                        'view': {'columns': ['titre', 'date'], 'sort': 'date', 'order': 'desc'}, 'fields': champs,
                        **({'promote': MISE_EN_AVANT} if coll == 'articles' else {})})
    cfg = {'site': {'name': 'Planète Bordeaux', 'url': 'https://www.planete-bordeaux.fr',
                    'preview_url': 'https://sitewebplan-tebordeaux-production.up.railway.app', 'locales': ['fr', 'en'], 'default_locale': 'fr'},
           'media': {'dir': 'site/medias', 'public_path': '/medias', 'max_size_mb': 10},
           'content': contenu}
    entete = ('# Configuration du CMS Planète Bordeaux × Triaina (générée par site/outils/extraire.py, puis modifiable à la main).\n'
              '# Ce fichier décrit ce que l’équipe de Planète Bordeaux peut modifier elle-même depuis le CMS.\n'
              '# Les pages sont reconstruites par site/construire.mjs à chaque enregistrement (voir site/LISEZMOI.md).\n')
    open(os.path.join(PROJ, 'triaina.config.yml'), 'w', encoding='utf-8').write(
        entete + yaml.dump(cfg, Dumper=SansAlias, allow_unicode=True, sort_keys=False, width=140, default_flow_style=False))


# Menu et pied de page (site/construire.mjs, fonction chrome) : un seul contenu par langue pour toutes les pages
LIEN = [{'name': 'texte', 'label': 'Texte', 'type': 'string', 'required': True}, {'name': 'lien', 'label': 'Lien', 'type': 'string'}]
COMMUN_CHAMPS = [
    {'name': 'url', 'label': 'Adresse de l’accueil', 'type': 'string', 'readonly': True, 'hidden': True},
    {'name': 'menu', 'label': 'Menu principal', 'type': 'list', 'summary': '{texte}',
     'description': 'Les rubriques du menu (ordinateur et mobile) et des colonnes du pied de page.',
     'item': {'type': 'object', 'fields': LIEN + [
         {'name': 'couleur', 'label': 'Couleur', 'type': 'select', 'options': [
             {'value': 'sup', 'label': 'Bordeaux Supérieur', 'color': '#7d1d2e'}, {'value': 'rouge', 'label': 'Rouge', 'color': '#bf1818'},
             {'value': 'rose', 'label': 'Rosé', 'color': '#ef8b94'}, {'value': 'claret', 'label': 'Claret', 'color': '#9b2335'},
             {'value': 'jaune', 'label': 'Crémant', 'color': '#f6d522'}]},
         {'name': 'sous_menu', 'label': 'Sous-menu', 'type': 'list', 'summary': '{texte}',
          'item': {'type': 'object', 'fields': LIEN + [{'name': 'apercu', 'label': 'Photo d’aperçu', 'type': 'image'}]}}]}},
    {'name': 'pied', 'label': 'Pied de page', 'type': 'object', 'fields': [
        {'name': 'nom', 'label': 'Nom', 'type': 'string'}, {'name': 'lieu', 'label': 'Lieu', 'type': 'string'},
        {'name': 'adresse', 'label': 'Adresse', 'type': 'richtext', 'format': 'html', 'inline': True},
        {'name': 'accueil', 'label': 'Libellé du téléphone', 'type': 'string'},
        {'name': 'telephone', 'label': 'Téléphone', 'type': 'string'}, {'name': 'email', 'label': 'E-mail', 'type': 'email'},
        {'name': 'reseaux', 'label': 'Réseaux sociaux', 'type': 'list', 'summary': '{texte}', 'item': {'type': 'object', 'fields': LIEN}},
        {'name': 'mention', 'label': 'Mention sanitaire', 'type': 'string'},
        {'name': 'copyright', 'label': 'Copyright', 'type': 'string'},
        {'name': 'liens_legaux', 'label': 'Liens légaux', 'type': 'list', 'summary': '{texte}', 'item': {'type': 'object', 'fields': LIEN}},
        {'name': 'espace_adherent', 'label': 'Bouton « Espace adhérent »', 'type': 'string'}]},
]

if __name__ == '__main__':
    main()
