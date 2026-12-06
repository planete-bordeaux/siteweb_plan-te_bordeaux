# Version de production du site Planète Bordeaux, à partir de la DA 54 (maquettes/da54, qui reste intacte).
#   python3 production/build_production.py
# Écrit production/site.nosync/ : le site servi à la racine de https://www.planete-bordeaux.fr,
# sans aucune dépendance à l'ancien site (www ou pro.planete-bordeaux.fr) :
#   - préfixe /da54 retiré, __ORIGIN__ remplacé par https://www.planete-bordeaux.fr ;
#   - adresses absolues de l'ancien site réécrites : pro.planete-bordeaux.fr/x devient /pro/x,
#     www.planete-bordeaux.fr/x devient /x dans les liens et images (les canonicals, hreflang et og: restent absolus) ;
#   - médias copiés depuis production/medias.nosync/ (www/wp-content → /wp-content, pro/wp-content → /pro/wp-content) ;
#   - éléments de maquette retirés : bouton « Toutes les pistes », mentions « Maquette : … » ;
#   - pages de maquette exclues : modération et suivi des propositions d'agenda (données d'exemple) ;
#   - robots.txt et sitemap.xml générés.
import os, re, shutil, subprocess, sys, json, html
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', 'maquettes', 'da54'))
DST = os.path.join(HERE, 'site.nosync')
MED = os.path.join(HERE, 'medias.nosync')
ORIGIN = 'https://www.planete-bordeaux.fr'
TEXTE = ('.html', '.css', '.js', '.json', '.xml', '.txt', '.webmanifest', '.svg')
# Back-office et suivi de l'agenda : maquettes remplies de données d'exemple, à brancher sur place
EXCLUS = {'moderation-agenda', 'suivi-de-mes-propositions', 'en/moderation-agenda', 'en/suivi-de-mes-propositions'}

HUB = re.compile(r'<a class="pb-hub"[^>]*>.*?</a>', re.S)
NOTE = re.compile(r'<p class="mq-note">.*?</p>', re.S)
LIEN_EXCLU = re.compile(r'<a [^>]*href="/(?:en/)?(?:moderation-agenda|suivi-de-mes-propositions)"[^>]*>.*?</a>', re.S)
PRO_ABS = re.compile(r'https?://pro\.planete-bordeaux\.fr(?=[/"\'\s<?#]|$)')
WWW_ABS = re.compile(r'https?://(?:www\.)?planete-bordeaux\.fr(?=[/"\'\s<?#]|$)')
# liens et images d'une page : rendus relatifs (le site marche aussi avant la bascule, sur l'adresse Railway)
TAG = re.compile(r'<(?:a|img|source|iframe|form|video|audio|embed|object|track|area)\b[^>]*>', re.I)
ATTR = re.compile(r'((?:href|src|srcset|data-src|data-srcset|poster|action|data-href)=["\'])' + re.escape(ORIGIN) + r'(?=/)')
CSSURL = re.compile(r'(url\(["\']?)' + re.escape(ORIGIN) + r'(?=/)')

def relatif(tag):
    return ATTR.sub(lambda m: m.group(1), tag)

def transforme(s, rel):
    s = s.replace('__ORIGIN__/da54', ORIGIN).replace('__ORIGIN__', ORIGIN)
    s = s.replace('data-base="/da54"', 'data-base=""').replace("'/da54'", "''")
    s = s.replace('/da54/', '/')
    s = re.sub(r'(["\'])/da54(?=["\'?#])', r'\1/', s)
    s = s.replace('pro.planete-bordeaux.frjet-', 'www.planete-bordeaux.fr/projet-')   # coquille de la DA 54 (hreflang)
    s = PRO_ABS.sub(ORIGIN + '/pro', s)
    s = WWW_ABS.sub(ORIGIN, s)
    if rel.endswith('.html'):
        s = HUB.sub('', s)
        s = NOTE.sub('', s)
        s = LIEN_EXCLU.sub('', s)
        s = TAG.sub(lambda m: relatif(m.group(0)), s)
        s = CSSURL.sub(lambda m: m.group(1), s)
    elif rel.endswith('.css'):
        s = CSSURL.sub(lambda m: m.group(1), s)
    return s

def copie_medias():
    n = 0
    for h, cible in (('www', DST), ('pro', os.path.join(DST, 'pro'))):
        src = os.path.join(MED, h, 'wp-content')
        if not os.path.isdir(src):
            print('  médias', h, ': dossier absent (lancer production/telecharger_medias.sh)'); continue
        dest = os.path.join(cible, 'wp-content')
        os.makedirs(cible, exist_ok=True)
        # liens physiques (aucune place disque en plus) ; fichiers en cours de téléchargement ignorés
        def lien(a, b):
            try: os.link(a, b)
            except OSError: shutil.copy2(a, b)
        shutil.copytree(src, dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns('*.part'), copy_function=lien)
        n += sum(len(fs) for _, _, fs in os.walk(dest))
    return n

def main():
    if os.path.exists(DST): shutil.rmtree(DST)
    pages = []
    for d, dirs, fs in os.walk(SRC):
        reld = os.path.relpath(d, SRC).replace(os.sep, '/')
        reld = '' if reld == '.' else reld
        if reld in EXCLUS or any(reld.startswith(x + '/') for x in EXCLUS):
            dirs[:] = []; continue
        dirs[:] = [x for x in dirs if not re.search(r' \d+$', x)]   # doublons iCloud « … 2 »
        for f in fs:
            if re.search(r' \d+(\.\w+)?$', f) or f == '.DS_Store': continue
            rel = (reld + '/' + f).lstrip('/')
            a, b = os.path.join(d, f), os.path.join(DST, rel)
            os.makedirs(os.path.dirname(b), exist_ok=True)
            if f.endswith(TEXTE):
                s = open(a, encoding='utf-8', errors='surrogateescape').read()
                s = transforme(s, rel)
                if rel == '_redirects.json':
                    s = s.replace('"' + ORIGIN + '/', '"/')
                open(b, 'w', encoding='utf-8', errors='surrogateescape').write(s)
                if f == 'index.html': pages.append(reld)
            else:
                shutil.copy2(a, b)
    n = copie_medias()
    # robots.txt et sitemap.xml
    open(os.path.join(DST, 'robots.txt'), 'w').write(
        'User-agent: *\nDisallow: /proposer-un-evenement\nDisallow: /en/proposer-un-evenement\n\nSitemap: ' + ORIGIN + '/sitemap.xml\n')
    urls = []
    for p in sorted(pages):
        if p in ('404', 'en/404') or p.startswith(('page-test', 'test', 'brouillon', 'proposer-un-evenement', 'en/proposer-un-evenement')):
            continue
        t = open(os.path.join(DST, p, 'index.html'), encoding='utf-8', errors='ignore').read(4000)
        if re.search(r'<meta name="robots" content="[^"]*noindex', t): continue
        loc = ORIGIN + '/' + p if p else ORIGIN + '/'
        urls.append('<url><loc>' + html.escape(loc) + '</loc></url>')
    open(os.path.join(DST, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + '\n'.join(urls) + '\n</urlset>\n')
    print(f'{len(pages)} pages, {len(urls)} dans le sitemap, {n} médias -> {DST}')

if __name__ == '__main__':
    main()
