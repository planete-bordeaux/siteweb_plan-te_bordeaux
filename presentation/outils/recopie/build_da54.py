#!/usr/bin/env python3
# DA 54 « l'arborescence du 23 novembre » : la DA 53 (même recopie iso, FR et EN) avec l'arborescence validée
# par Annabelle et Cécile : fusion54_arbo.py (menu, accueil, pied de page, salles, Syndicat, pages archivées)
# et style_da54.css. L'espace adhérent devient une seule page à faire défiler, montée ici après la construction
# à partir des vraies pages pro déjà écrites (documents, capsules, équipe).
#   python3 presentation/outils/recopie/build_da54.py      ->   maquettes/da54/
import os, sys, runpy, re
os.environ['PB_DA'] = 'da54'
HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
sys.argv = [os.path.join(HERE, 'build_da40.py')] + argv
G = runpy.run_path(sys.argv[0], run_name='__main__')

from bs4 import BeautifulSoup
import html
import chrome_da40 as K
# les six blocs de l'en-tête (photos choisies par Annabelle ; « Agenda pro » : la photo proposée montrait un verre
# servi, loi Evin : remplacée par des bouteilles couchées du même reportage)
PR54 = [('documents', 'sup', 'd_raisin_samuel', 'Base documentaire', 'Les documents'),
        ('capsules', 'jaune', 'd_cave_samuel', 'Service capsules', 'Le service'),
        ('cave', 'rouge', 'd_am220576', 'Mettre son vin à la Cave', 'Le dépôt-vente'),
        ('info', 'claret', 'd_piote_076', 'Newsletter · L’Info des Bordeaux', 'Les lettres'),
        ('agenda-pro', 'rose', 'd_bonhoste_108', 'Agenda pro', 'Publier un événement'),
        ('equipe', 'sup', 'd_carsin_024', 'L’équipe du Syndicat', 'Les permanents')]
OUT = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'maquettes', 'da54'))
B = '/da54'

def _f(path):
    return os.path.join(OUT, path.strip('/'), 'index.html')

def _prose(path):
    f = _f(path)
    if not os.path.exists(f): return None
    s = BeautifulSoup(open(f, encoding='utf-8').read(), 'html.parser')
    return s.select_one('.pp-prose')

def _sec(id_, kick, titre, chapo, corps):
    return ('<section class="sec pro54" id="%s" aria-labelledby="%sT"><div class="wrap pro54-g"><div class="pro54-h"><p class="kick53">%s</p>'
            '<h2 class="t2" id="%sT">%s</h2><p>%s</p></div><div>%s</div></div></section>') % (id_, id_, kick, id_, titre, chapo, corps)

def page_pro():
    f = _f('/pro')
    if not os.path.exists(f): return
    h = open(f, encoding='utf-8').read()
    if 'class="pr54-g"' in h: return
    s = BeautifulSoup(h, 'html.parser')
    main = s.find('main')
    hero = main.select_one('section.ph-hero')
    svc = main.select_one('section.pro-svc2')
    news = main.select_one('section.ph-news')
    kit = hero.select_one('.pk-card a[href]') if hero else None
    # 1. base documentaire : la page « Règlements et formulaires », plus le kit de la campagne
    doc = _prose('/pro/services/reglement-et-formulaires/reglement-et-formulaires')
    doc_h = ''.join(str(c) for c in doc.contents) if doc else ''
    if kit:
        doc_h += ('<div class="card54" style="margin-top:20px"><h3>Kit communication</h3><p>Les visuels de la campagne sont à votre disposition.</p>'
                  '<a class="lk54" href="%s">Téléchargez le kit <svg class="ico"><use href="#i-arrow"/></svg></a></div>') % kit['href']
    secs = [_sec('documents', 'Base documentaire', 'Règlements et formulaires',
                 'De la Déclaration d’identification au registre unique de manipulation, tous les documents nécessaires aux adhérents des Bordeaux et Bordeaux Supérieur sont téléchargeables.',
                 '<div class="prose pp-prose">%s</div>' % doc_h)]
    # 2. mettre son vin à la Cave
    secs.append(_sec('cave', 'La Cave des Bordeaux', 'Mettre son vin à la Cave', 'Dépôt-vente, 36 bouteilles minimum.',
                     '<div class="cards54"><div class="card54"><h3>La Cave des Bordeaux</h3><p>Du lundi au vendredi, 10&nbsp;h–12&nbsp;h&nbsp;30 et 14&nbsp;h–18&nbsp;h&nbsp;30</p>'
                     '<p><a href="tel:+33557971935">05 57 97 19 35</a></p><a class="lk54" href="%s/la-cave-des-bordeaux">La Cave des Bordeaux <svg class="ico"><use href="#i-arrow"/></svg></a></div></div>' % B))
    # 3. service capsules : magasin (horaires) et catalogue
    hor = _prose('/pro/services/service-capsules/horaires')
    cat = _prose('/pro/services/service-capsules/gammes-tarifs')
    cap_h = '<div class="cards54"><div class="card54 prose">%s</div><div class="card54 prose"><h3>Catalogue</h3>%s<p><a href="tel:+33557971933">Comptoir · 05 57 97 19 33</a></p></div></div>' % (
        ''.join(str(c) for c in hor.contents) if hor else '', ''.join(str(c) for c in cat.contents) if cat else '')
    secs.append(_sec('capsules', 'Services à l’adhérent', 'Service capsules', 'Capsules, CRD, BIB, pions fiscaux et habillage pour les producteurs de toutes les AOP.', cap_h))
    # 4. L'Info des Bordeaux : le bloc des actualités et des lettres de la page actuelle
    if news:
        news['id'] = 'info'; news['class'] = news.get('class', []) + ['pro54']
    # 5. agenda pro : rubrique demandée dans l'arborescence, à alimenter
    secs_after = [_sec('agenda-pro', 'Agenda', 'Publier dans l’agenda',
                       'Vos événements et offres œnotouristiques dans l’agenda de Planète Bordeaux, sans compte&nbsp;: votre adresse e-mail suffit.',
                       ('<div class="cards54"><div class="card54"><h3>Proposer un événement</h3><p>Un rendez-vous à date précise ou une offre toute l’année. Relu par l’équipe sous 3 jours ouvrés.</p>'
                        '<a class="lk54" href="%s/proposer-un-evenement">Proposer un événement <svg class="ico"><use href="#i-arrow"/></svg></a></div>'
                        '<div class="card54"><h3>Suivi de mes propositions</h3><p>Retrouvez, corrigez ou actualisez vos publications.</p>'
                        '<a class="lk54" href="%s/suivi-de-mes-propositions">Mes propositions <svg class="ico"><use href="#i-arrow"/></svg></a></div></div>') % (B, B))]
    # 6. l'équipe du Syndicat (sans horaires ni contacts)
    org = _prose('/pro/syndicat/services/organigramme')
    lien = None
    if org:
        for a in org.select('a[href]'):
            if 'personnel' in a.get_text().lower(): lien = a; break
    eq = ('<div class="card54"><h3>Personnel du Syndicat des Bordeaux</h3>%s<a class="lk54" href="%s/pro/syndicat/services/organigramme">Les élus et l’organigramme <svg class="ico"><use href="#i-arrow"/></svg></a></div>') % (
        ('<p><a href="%s">%s</a></p>' % (lien['href'], lien.get_text(' ', strip=True))) if lien else '', B)
    secs_after.append(_sec('equipe', 'Le Syndicat', 'L’équipe', 'Les permanents qui travaillent à l’année dans les différents services&nbsp;: adhérents, technique, promotion.', eq))
    nav = [('documents', 'Base documentaire'), ('cave', 'Mettre son vin à la Cave'), ('capsules', 'Service capsules'), ('info', 'L’Info des Bordeaux'),
           ('agenda-pro', 'Publier dans l’agenda'), ('equipe', 'L’équipe'), ('contact', 'Nous contacter')]
    # remarques du 1er déc. : plus de barre de boutons ; en tête, six blocs photo en quinconce qui mènent aux sections
    nav_h = ''
    if hero:
        sub = hero.select_one('.ph-sub')
        if sub: sub.string = 'Syndicat viticole des AOP Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux et IG Fine Bordeaux'
        g = hero.select_one('.ph-g')
        if g:
            g.replace_with(BeautifulSoup('<div class="pr54-g">%s</div>' % ''.join(
                ('<a class="pr54-c" href="#%s" style="--c:var(--%s)"><span class="ph"><img src="%s" alt="%s" loading="lazy"></span>'
                 '<span class="t"><i aria-hidden="true"></i>%s</span><span class="lk">%s <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></span></a>') % (
                    a, c, K.img_url(k), html.escape(K._images().get(k, {}).get('alt', ''), quote=True), t, l)
                for a, c, k, t, l in PR54), 'html.parser'))
    # contact : la carte « Nous contacter » de la page actuelle, sans la liste des services (ils sont sur la page)
    if svc:
        svc['id'] = 'contact'; svc['class'] = svc.get('class', []) + ['pro54']
        l = svc.select_one('.svc2-l')
        if l: l.decompose()
    hero.insert_after(BeautifulSoup(nav_h + ''.join(secs), 'html.parser'))
    if news:
        news.insert_after(BeautifulSoup(''.join(secs_after), 'html.parser'))
        if svc: secs_after_end = svc.extract(); main.select('section.pro54')[-1].insert_after(secs_after_end)
    open(f, 'w', encoding='utf-8').write(str(s))
    print('da54 : espace adhérent en une seule page')

if not argv or '/pro' in argv:
    page_pro()

# ------------------------------------------------------------------ corrections du 1er déc. sur les pages écrites
import fusion54_apres as AP
if not argv or any(a in argv for a in ('/actualites', '/en/actualites', '/agenda', '/en/agenda', '/contact', '/en/contact')):
    AP.tout(G['news']('/actualites', 400), G.get('D_EN'))

def sans_probar():
    # le bandeau « Espace adhérent » répète le menu et renvoie au site grand public : retiré des pages adhérents
    n = 0
    for root, _d, files in os.walk(OUT):
        if 'index.html' not in files: continue
        f = os.path.join(root, 'index.html'); h = open(f, encoding='utf-8').read()
        if '<nav class="probar"' not in h and 'class="probar"' not in h: continue
        h2 = re.sub(r'<nav[^>]*class="probar"[^>]*>.*?</nav>', '', h, count=1, flags=re.S)
        if h2 != h: open(f, 'w', encoding='utf-8').write(h2); n += 1
    print('da54 : bandeau « Espace adhérent » retiré de %d pages' % n)
sans_probar()
AP.telephones()
# photos ajoutées après la construction (en-têtes, espace adhérent) : exportées avec les autres
K.export_images(os.path.join(OUT, '_da', 'img'))
