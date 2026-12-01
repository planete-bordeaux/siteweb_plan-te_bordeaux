# DA 54 « l'arborescence du 23 novembre » : la DA 53, avec l'arborescence validée par Annabelle et Cécile
# (FigJam « Arborescence planète-bordeaux.com », partie de droite, notes jaunes comprises).
#  - menu : Le Syndicat · La Cave · Les salles · Agenda, plus « Espace adhérent », EN et la recherche ;
#  - accueil : menu, bandeau horaires, hero (un seul bouton « Nous contacter », les 4 activités dans la mosaïque),
#    agenda seul, Cave, lettre de la Cave seule, couleurs, actualités (mise en page des visages, 10 derniers articles),
#    Nous trouver, pied de page (kit presse, mentions légales, plan du site, cookies, confidentialité) ;
#  - salles : plus de « Pour quel moment », ni devis, ni tarif « à partir de » : une demande de renseignements ;
#  - Syndicat : dans la colonne de gauche, seulement le bloc générique « Nous contacter » ;
#  - pages archivées (Historique, Accords mets et vins, Vies de vignerons, Les mots du vin, Millésimes, Cépages) :
#    elles restent en ligne à leur adresse, mais ne sont plus proposées dans les menus ;
#  - espace adhérent : une seule page à faire défiler (construite après coup par build_da54.py).
import os, re, html
from bs4 import BeautifulSoup
import chrome_da40 as K

B = K.B
esc = lambda s: html.escape(s or '', quote=True)
IM = K.img_url
PROJ = K.PROJ

def _s(h):
    return BeautifulSoup(h, 'html.parser')

def T(lang, fr, en):
    return en if lang == 'en' else fr

ARCHIVES = {'/pro/syndicat/presentation/historique', '/syndicat/histoire', '/en/who-are-we/history',
            '/accords-mets-vins', '/en/accords-mets-vins', '/vies-vignerons', '/en/vies-vignerons',
            '/lexique-mots-vin', '/millesimes', '/en/millesimes', '/cepages', '/en/cepages'}

def _arch(href):
    if not href or not href.startswith(B): return False
    return href[len(B):].split('#')[0].rstrip('/') in ARCHIVES

def _cr(k):
    if k.startswith('d_'): return K._images().get(k, {}).get('credit', '')
    if k.startswith('n_') or 'tournier' in k: return 'Photo Emma Tournier'
    if 'favoreat' in k: return '© Favoreat design · CIVB'
    if 'gaye' in k: return '© Christophe Gaye'
    return ''

# ------------------------------------------------------------------ menu
APERCU54 = {'/pro/syndicat/presentation': 'c_inst_planete_bordeaux', '/pro/syndicat/presentation/roles-missions': 'c_inst_batimentplanetebordeaux',
            '/pro/syndicat/services/organigramme': 'c_confrerie_22_gaye', '/pro/info-speciale-le-mot-du-president': 'c_inst_president_3',
            '/syndicat/nos-appellations': 'c_vignoble_06_raisin', '/30-ans-de-lordre-des-vignerons-des-bordeaux-et-bordeaux-superieur': 'c_confrerie_1170_gaye', '/la-confrerie': 'c_confrerie_1170_gaye',
            '/la-cave-des-bordeaux': 'c_cave_08_cave', '/octobre-le-mot-de-la-cave-des-bordeaux': 'c_cave_06_cave',
            '/location-de-salles': 'c_salle_03_salle', '/agenda': 'c_salle_02_salle', '/actualites': 'n_v073', '/en/agenda': 'c_salle_02_salle',
            '/en/actualites': 'n_v073', '/le-syndicat': 'c_inst_batimentplanetebordeaux', '/en/who-are-we/our-appellations': 'c_vignoble_06_raisin'}

def nav(lang, p):
    import fusion53_chrome
    fusion53_chrome.APERCU.update(APERCU54)
    home = B + ('/en' if lang == 'en' else '/')
    return [
        {'label': T(lang, 'Le Syndicat', 'The Syndicate'), 'href': p('/le-syndicat'), 'c': 'var(--sup)', 'kids': [
            (T(lang, 'Présentation', 'Presentation'), p('/pro/syndicat/presentation')),
            (T(lang, 'Rôles et missions', 'Roles and missions'), p('/pro/syndicat/presentation/roles-missions')),
            (T(lang, 'Organigramme des élus', 'Elected board'), p('/pro/syndicat/services/organigramme')),
            (T(lang, 'Le mot du président', 'A word from the President'), p('/pro/info-speciale-le-mot-du-president')),
            (T(lang, 'Nos AOP', 'Our appellations'), p('/syndicat/nos-appellations', '/en/who-are-we/our-appellations')),
            (T(lang, 'Les couleurs', 'The colours'), home + '#couleurs'),
            (T(lang, 'La Confrérie', 'The Brotherhood'), p('/la-confrerie')),
        ]},
        {'label': T(lang, 'La Cave', 'The Wine Shop'), 'href': p('/la-cave-des-bordeaux'), 'c': 'var(--rouge)', 'kids': [
            (T(lang, 'Présentation', 'Presentation'), p('/la-cave-des-bordeaux')),
            (T(lang, 'Dégustations et offres', 'Tastings and offers'), p('/la-cave-des-bordeaux') + '#cave'),
            (T(lang, 'Le mot de la Cave', 'The Wine Shop letter'), p('/octobre-le-mot-de-la-cave-des-bordeaux')),
        ]},
        {'label': T(lang, 'Les salles', 'Venue hire'), 'href': p('/location-de-salles'), 'c': 'var(--rose)', 'kids': [
            (T(lang, 'Les six espaces', 'The six spaces'), p('/location-de-salles') + '#espaces'),
            (T(lang, 'Demande de renseignements', 'Enquiries'), p('/location-de-salles') + '#devis'),
        ]},
        {'label': T(lang, 'Agenda', 'Diary'), 'href': p('/agenda', '/en/agenda'), 'c': 'var(--claret)', 'kids': [
            (T(lang, 'Agenda', 'Diary'), p('/agenda', '/en/agenda')),
            (T(lang, 'Articles', 'Articles'), p('/actualites', '/en/actualites')),
        ]},
    ]

# ------------------------------------------------------------------ pied de page (disposition DA 46, comme dans l'arborescence)
SOC54 = [('Instagram', 'https://www.instagram.com/planeteBordeaux/'), ('Facebook', 'https://www.facebook.com/planetebordeaux/?fref=ts')]

def footer(lang, p, pro=False):
    """Pied de page (remarques du 1er déc.) : l'arborescence exacte du menu, « La Cave » écrit en toutes lettres,
    le contact de l'accueil seul, « Espace adhérent » et « Kit presse » en boutons, en bas à droite."""
    t = lambda fr, en: T(lang, fr, en)
    home = B + ('/en' if lang == 'en' else '/')
    def ul(items):
        return '<ul>%s</ul>' % ''.join('<li><a href="%s"%s>%s</a></li>' % (esc(h), ' target="_blank" rel="noopener"' if h.startswith('http') else '', esc(l)) for l, h in items)
    cols = ''.join('<div><h3><a href="%s">%s</a></h3>%s</div>' % (esc(m['href']), esc(m['label']), ul(m['kids'])) for m in nav(lang, p))
    soc = ''.join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(h), esc(l)) for l, h in SOC54)
    legal = [(t('Mentions légales', 'Legal notice'), p('/mentions-legales')), (t('Plan du site', 'Site map'), p('/plan-site')),
             ('Cookies', p('/cookies')), (t('Politique de confidentialité', 'Privacy policy'), p('/politique-de-confidentialite'))]
    leg = ''.join('<a href="%s">%s</a>' % (esc(h), esc(l)) for l, h in legal)
    return f'''<footer class="ft54">
 <div class="ft54-band" aria-hidden="true"><i style="--c:var(--sup)"></i><i style="--c:var(--jaune)"></i><i style="--c:var(--rouge)"></i><i style="--c:var(--rose)"></i></div>
 <div class="wrap ft54-g">
  <div class="ft54-id">
   <a class="ft54-brand" href="{home}" aria-label="{t('Planète Bordeaux, accueil', 'Planète Bordeaux, home')}">{K.fill('{{LOGO_SVG}}')}<span><b>Planète Bordeaux</b><small>Beychac-et-Caillau</small></span></a>
   <address>{t('Syndicat des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux', 'Syndicat des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux')}<br>1, route de Pasquina · 33750 Beychac-et-Caillau<br>RN 89, {t('sortie 5', 'exit 5')}</address>
   <p class="tel"><span><b>{t('Accueil', 'Reception')}</b> · <a href="tel:+33557971920">05 57 97 19 20</a></span><span><a href="mailto:accueil@planete-bordeaux.pro">accueil@planete-bordeaux.pro</a></span></p>
   <p class="soc54">{soc}</p>
  </div>
  <div class="ft54-cols ft54-m">{cols}</div>
 </div>
 <p class="evin">L’abus d’alcool est dangereux pour la santé, à consommer avec modération.</p>
 <div class="wrap ft54-legal"><span>© 2026 Planète Bordeaux</span><nav aria-label="{t('Liens légaux', 'Legal links')}">{leg}</nav>
  <p class="ft54-bt"><a class="btn line sm" href="{B}/pro"><svg class="ico" aria-hidden="true"><use href="#i-user"/></svg>{t('Espace adhérent', 'Member area')}</a><span class="btn line sm kp54" aria-disabled="true" title="{t('Page à créer avec vos documents', 'Page to be created with your documents')}">{t('Kit presse', 'Press kit')}<small>{t('à venir', 'coming soon')}</small></span></p></div>
 <div class="ft-pad" aria-hidden="true"></div>
</footer>'''

# ------------------------------------------------------------------ accueil
import fusion53_accueil as FA

HERO54 = {   # tuile du collage -> activité (photo, titre, sous-titre, lien)
    't-b': ('c_cave_08_cave', 'Le caveau de la Cave des Bordeaux, ses barriques blanches', 'La Cave des Bordeaux', 'Plus de 500 vins au prix du domaine', '/la-cave-des-bordeaux'),
    't-c': ('c_salle_03_salle', 'Une salle lumineuse ouverte sur les vignes', 'Location de salles', 'Six espaces, jusqu’à 250 personnes', '/location-de-salles'),
    't-a': ('d_piote_035', 'Des vendangeurs rient autour des caisses de raisin noir, dans les rangs de vigne', 'Le Syndicat', '4 100 producteurs adhérents', '/le-syndicat'),
    't-f': ('c_cave_05_cave', 'Des bouteilles couchées dans les casiers, coiffées de leurs capsules', 'Service capsules', 'Capsules, CRD et BIB', '/pro#capsules'),
    't-d': (None, None, 'L’Ordre des Vignerons', 'la Confrérie, depuis 1996', '/la-confrerie'),
}

def _hero(hero):
    for cls, (k, alt, titre, sous, href) in HERO54.items():
        fig = hero.select_one('figure.tile.' + cls)
        if not fig: continue
        if k:
            im = fig.find('img')
            im['src'] = IM(k); im['alt'] = alt
            for a in ('width', 'height', 'style', 'id'):
                if im.has_attr(a): del im[a]
            for c in fig.select('.cr'): c.decompose()
            if _cr(k): fig.append(_s('<span class="cr">%s</span>' % esc(_cr(k))).find('span'))
        cap = fig.find('figcaption')
        if cap: cap.decompose()
        fig['class'] = fig.get('class', []) + ['act54']
        fig.append(_s('<figcaption><b>%s<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></b><span>%s</span></figcaption>' % (esc(titre), esc(sous))).find('figcaption'))
        fig.append(_s('<a class="tl54" href="%s%s"><span class="sr">%s</span></a>' % (B, href, esc(titre))).find('a'))
    # remarques du 1er déc. : la photo de la main dans la vigne (tuile de droite) est retirée
    for fig in hero.select('figure.tile.t-e'): fig.decompose()
    h1 = hero.select_one('h1')
    if h1:
        h1.clear(); h1.append(_s('Bienvenue chez les <span class="edo rv">Bordeaux</span>'))
    lead = hero.select_one('.hl .lead')
    if lead:
        lead.string = ('Planète Bordeaux, c’est la maison des producteurs de vin en AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux. '
                       'Vous y trouverez leur Cave au prix producteur ouverte au public, 6\u00a0salles à louer pour vos événements privés ou professionnels, '
                       'leur Syndicat professionnel\u00a0: tout est sous le même toit, à Beychac-et-Caillau.')
    for q in hero.select('.ve53q'): q.decompose()
    sub = hero.select_one('.hl .sub')
    if sub:
        ic = sub.find('svg'); sub.clear()
        if ic: sub.append(ic)
        sub.append('RN 89, sortie 5, Beychac-et-Caillau · à 20 minutes de Bordeaux')
    btns = hero.select_one('.hl .btns')
    if btns:
        btns.clear()
        btns.append(_s('<a class="btn red" href="%s/contact">Nous contacter <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>' % B).find('a'))
    cm = hero.select_one('.cr-m')
    if cm: cm.string = 'Photos Favoreat design · CIVB, Emma Tournier, Christophe Gaye'

def _agenda(news_www):
    """Disposition validée avec le parcours « Publier dans l'agenda » (maquette Figma, écran « Rendu public · Accueil ») :
    l'événement à la une en grand, la liste « À l'agenda » à côté, et l'accès au formulaire."""
    evs = []
    for n in news_www:
        q = FA._quand(n)
        if q: evs.append((n, q))
        if len(evs) == 5: break
    if not evs: return ''
    (f, qf), rest = evs[0], evs[1:]
    une = ('<a class="un54" href="%s"><span class="ph">%s<span class="dd"><b>%s</b>%s</span></span>'
           '<span class="cgs"><span class="cg54 ev">Événement</span><span class="mt">%s</span></span><h3>%s</h3><p>%s</p>'
           '<span class="lk">Voir la fiche <svg class="ico"><use href="#i-arrow"/></svg></span></a>') % (
        esc(f['href']), FA._img(f, lazy=False), esc(qf[0]), esc(qf[1]), esc(qf[2]), esc(f['title']), esc(FA._cut(f.get('ex'), 160)))
    ag = ''.join(('<a href="%s"%s><span class="dt"><b>%s</b><span>%s</span></span><span class="cs"><span class="cg54 ev">Événement</span></span>'
                  '<strong>%s</strong><em>%s</em></a>') % (
        esc(n['href']), (' data-date="%s"' % q[3]) if q[3] else '', esc(q[0]), esc(q[1]), esc(n['title']), esc(q[2])) for n, q in rest)
    return '''<section class="sec ag54" id="agenda" aria-labelledby="agT54">
 <div class="wrap">
  <div class="ag54-top"><h2 class="t2" id="agT54">À la une cette <span class="edo rv">semaine</span></h2></div>
  <div class="ag54-g">%s
   <div><h3 class="sub53">À l’agenda <a href="%s/agenda">Tout l’agenda</a></h3>
    <div class="ag53" id="ag53">%s</div>
   </div>
  </div>
 </div>
</section>''' % (une, B, ag)

def _lettre():
    return '''<section class="nl54" id="lettre" aria-labelledby="nlT54">
 <div class="wrap nl54-g">
  <div><h2 class="t2" id="nlT54">Le mot de la Cave</h2><p>La lettre de la Cave des Bordeaux&nbsp;: les arrivages, les coffrets et les ateliers.</p></div>
  <form class="nl54-f" onsubmit="event.preventDefault();this.querySelector('.ok').hidden=false">
   <div class="row"><label class="sr" for="nl54m">Votre adresse e-mail</label><input id="nl54m" type="email" placeholder="vous@exemple.fr" autocomplete="email"><button class="btn red" type="submit">Je m’inscris</button></div>
   <p class="ok" hidden>Maquette&nbsp;: rien n’est envoyé.</p>
  </form>
 </div>
</section>'''

_COUL46 = None
def _couleurs46():
    """« Toutes les couleurs » de la DA 46 (remarques du 1er déc.), sans ses boutons vers les pages archivées et Nos AOP."""
    global _COUL46
    if _COUL46 is None:
        h = open(os.path.join(PROJ, 'maquettes', 'da46', 'index.html'), encoding='utf-8').read()
        i = h.find('id="couleurs"'); a = h.rfind('<section', 0, i); e = h.find('</section>', i) + len('</section>')
        sec = _s(h[a:e]).find('section')
        sec['class'] = ['sec', 'cl46']
        for d in sec.select('.da-more'): d.decompose()
        IM('c_bouteilles')                               # le dessin des bouteilles (fond CSS) : à exporter avec la DA
        _COUL46 = str(sec).replace('/da46/', B + '/')
    return _COUL46

def _actus(vis, news_www):
    vis['id'] = 'actualites'; vis['aria-labelledby'] = 'acT54'
    h2 = vis.select_one('#visT')
    if h2:
        h2['id'] = 'acT54'; h2.clear()
        h2.append(_s('Les <span class="edo rv">actualités</span><br>de Planète Bordeaux'))
    p = vis.select_one('.sh > p')
    if p: p.string = 'Les derniers articles de la maison\u00a0: la Cave, les événements et la vie du vignoble.'
    for b, lab in (('#visPrev', 'Articles précédents'), ('#visNext', 'Articles suivants')):
        x = vis.select_one(b)
        if x: x['aria-label'] = lab
    tr = vis.select_one('.vis-track')
    if tr:
        tr['aria-label'] = 'Carrousel des actualités'
        tr.clear()
        for n in news_www[:10]:
            q = FA._quand(n)
            tag, c = ('Événement', 'var(--rose)') if q else ('Actualité', 'var(--rouge)')
            role = q[2] if q else FA._cut(n.get('ex'), 90)
            tr.append(_s(('<figure class="face" style="--c:%s"><a class="fa54" href="%s"><div class="ph">%s<span class="tag" style="--c:%s;--tc:#fff">%s</span></div>'
                          '<figcaption><h3><svg class="rd"><use href="#raisin"></use></svg>%s</h3><p class="role">%s</p></figcaption></a></figure>') % (
                c, esc(n['href']), FA._img(n), c, esc(tag), esc(n['title']), esc(role))).find('figure'))
    foot = vis.select_one('.foot')
    if foot:
        foot.clear(); foot.append(_s('<a class="lk" href="%s/actualites">Toutes les actualités <svg class="ico"><use href="#i-arrow"/></svg></a>' % B).find('a'))

_TROUVER = None
def _trouver():
    """« Nous trouver » de la DA 46 (carte de la Gironde et « Sortie 5 »), comme dans l'arborescence."""
    global _TROUVER
    if _TROUVER is None:
        h = open(os.path.join(PROJ, 'maquettes', 'da46', 'index.html'), encoding='utf-8').read()
        i = h.find('id="trouver"'); s = h.rfind('<section', 0, i); e = h.find('</section>', i) + len('</section>')
        sec = _s(h[s:e]).find('section')
        sec['id'] = 'venir'; sec['class'] = ['sec', 'tr54']
        t = sec.select_one('h2')
        if t: t.clear(); t.append('Nous trouver')
        im = sec.select_one('.addr .ph img')
        if im: im['src'] = IM('c_salle_01_voile')
        for a in sec.select('.addr .btns a'):
            if 'Itinéraire' in a.get_text(): a['href'] = 'https://goo.gl/maps/J8ZyMx7Dx7A2'; a['target'] = '_blank'; a['rel'] = 'noopener'
            else: a['href'] = 'tel:+33557971920'
        # remarques du 1er déc. : texte raccourci, plus de flèche « c'est ici » sur la carte
        rt = sec.select_one('.sh .rt')
        if rt: rt.string = 'Entre Bordeaux et Libourne, au bord de la RN 89. Grand parking gratuit.'
        for x in sec.select('text.hand, path.harr'): x.decompose()
        _TROUVER = str(sec).replace('/da46/', B + '/')
    return _TROUVER

def home54(h, news_www, news_pro):
    s = _s(h)
    acc = s.select_one('#accueil')
    secs = {}
    for sec in acc.find_all('section', recursive=False):
        secs[sec.get('id') or ' '.join(sec.get('class') or [])] = sec
    hero = secs.get('hero')
    _hero(hero)
    coul = secs.get('couleurs')
    vis = secs.get('visages')
    if vis: _actus(vis, news_www)
    cave = secs.get('cave')
    if cave: _cave(cave)
    out = [str(hero), _agenda(news_www), str(cave) if cave else '', _lettre(), _couleurs46() if coul else '', str(vis) if vis else '', _trouver()]
    h = '<div class="tpl" id="accueil">' + '\n'.join(out) + '\n</div>'
    import fusion54_en; fusion54_en.inscrire(h, EN_ACC)
    return h

EN_ACC = [   # textes de l'accueil ajoutés le 1er déc.
    ('Bienvenue chez les <span class="edo rv">Bordeaux</span>', 'Welcome to the home of <span class="edo rv">Bordeaux</span>'),
    ('Planète Bordeaux, c’est la maison des producteurs de vin en AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux. Vous y trouverez leur Cave au prix producteur ouverte au public, 6\u00a0salles à louer pour vos événements privés ou professionnels, leur Syndicat professionnel\u00a0: tout est sous le même toit, à Beychac-et-Caillau.',
     'Planète Bordeaux is the home of the wine producers of the Bordeaux, Bordeaux Supérieur and Crémant de Bordeaux appellations. Here you will find their Wine Shop, open to the public at producer prices, 6 rooms to hire for your private or business events, and their professional Syndicate: all under one roof, in Beychac-et-Caillau.'),
    ('4 100 producteurs adhérents', '4,100 member producers'),
    ('Des vendangeurs rient autour des caisses de raisin noir, dans les rangs de vigne', 'Grape pickers laughing around crates of black grapes, between the rows of vines'),
    ('RN 89, sortie 5, Beychac-et-Caillau · à 20 minutes de Bordeaux', 'RN 89, exit 5, Beychac-et-Caillau · 20 minutes from Bordeaux'),
    ('À la une cette <span class="edo rv">semaine</span>', 'Featured this <span class="edo rv">week</span>'),
    ('Plus de 500 vins produits en AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux, vendus au prix du domaine. <b>Dégustation offerte avant achat</b> pour rentrer avec les bons conseils.',
     'More than 500 wines from the Bordeaux, Bordeaux Supérieur and Crémant de Bordeaux appellations, sold at estate prices. <b>Free tasting before you buy</b>, so you go home with the right advice.'),
    ('<b>Événements privés</b> sur rendez-vous · 05 57 97 19 20', '<b>Private events</b> by appointment · 05 57 97 19 20'),
    ('En savoir plus', 'Find out more'),
    ('Entre Bordeaux et Libourne, au bord de la RN 89. Grand parking gratuit.', 'Between Bordeaux and Libourne, on the RN 89. Large free car park.'),
]

def _vin_cave(node):
    """« Mettre son vin à la Cave » est rangé dans l'espace adhérent (arborescence) : le bouton y mène."""
    for a in node.select('a[href]'):
        if 'Mettre son vin' in a.get_text(): a['href'] = B + '/pro#cave'

def _cave(node):
    """Bloc Cave de l'accueil (remarques du 1er déc.)."""
    lead = node.select_one('p.lead')
    if lead:
        lead.clear()
        lead.append(_s('Plus de 500 vins produits en AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux, vendus au prix du domaine. '
                       '<b>Dégustation offerte avant achat</b> pour rentrer avec les bons conseils.'))
    for sp in node.select('.facts li span'):
        for t in sp.find_all(string=True):
            if '05 57 97 19 35' in t: t.replace_with(t.replace('05 57 97 19 35', '05 57 97 19 20'))
    btns = node.select_one('.btns')
    if btns:
        btns.clear()
        btns.append(_s('<a class="btn white" href="%s/la-cave-des-bordeaux">En savoir plus <svg class="ico"><use href="#i-arrow"/></svg></a>' % B).find('a'))

# ------------------------------------------------------------------ pages de la recopie
SYN = ('/pro/syndicat/', '/syndicat/', '/en/who-are-we/')

def apres_page(p, cls, main, lang='fr'):
    path = p.get('path') or ''
    if '<aside' in main or 'lnav' in main:
        s = _s(main)
        ch = False
        for a in s.select('.lnav a[href]'):
            if a.attrs is None or getattr(a, 'decomposed', False): continue
            if _arch(a.get('href')):
                li = a.find_parent('li')
                (li or a).decompose(); ch = True
        if ch: main = str(s)
    if path.startswith(SYN):
        cls = (cls + ' arbo54-syn').strip()
    return cls, main

# ------------------------------------------------------------------ pages propres à la DA
def _salles(main):
    rep = [
        ('choisissez votre espace, on vous envoie un devis.', 'choisissez votre espace, l’équipe répond à votre demande.'),
        ('Dites-nous ce dont vous avez besoin dans votre demande de devis.', 'Dites-nous ce dont vous avez besoin dans votre demande.'),
        ('L’équipe des salles vous rappelle pour préparer votre devis.', 'L’équipe des salles vous rappelle pour répondre à votre demande.'),
    ]
    for a, b in rep: main = main.replace(a, b)
    s = _s(main)
    for c in s.select('.s53-key .chips4 > div'):
        if '€' in c.get_text(): c.decompose()          # pas de tarif « à partir de »
    for a in s.select('a.btn[href="#devis"]'):
        if 'devis' in a.get_text():
            for t in a.find_all(string=True):
                if 'Demander un devis' in t: t.replace_with(t.replace('Demander un devis', 'Demande de renseignements'))
    ev = s.select_one('#evenements')                    # « Pour quel moment ? » retiré
    if ev: ev.decompose()
    t = s.select_one('#dvT')
    if t:
        t.clear(); t.append(_s('Demande de <span class="edo rv">renseignements</span>'))
    im = s.select_one('#devis .dv-ph img')              # loi Evin : pas de verre servi
    if im:
        im['src'] = IM('c_salle_01_salle'); im['alt'] = 'Une salle de Planète Bordeaux prête à recevoir'
        for a in ('width', 'height', 'style'):
            if im.has_attr(a): del im[a]
        for c in s.select('#devis .dv-ph .cr'): c.decompose()
    for n in s.select('#devis .note'):
        if n.get_text(strip=True) == 'Sans engagement.': n.decompose()
    return str(s)

def _syndicat(main):
    cartes = [('Le Syndicat', 'Présentation', '/pro/syndicat/presentation', 'c_inst_planete_bordeaux', '50% 50%'),
              ('Le Syndicat', 'Rôles et missions', '/pro/syndicat/presentation/roles-missions', 'c_inst_batimentplanetebordeaux', '50% 50%'),
              ('Les élus', 'Organigramme des élus', '/pro/syndicat/services/organigramme', 'c_confrerie_22_gaye', '38% 50%'),
              ('Les élus', 'Le mot du président', '/pro/info-speciale-le-mot-du-president', 'c_inst_president_3', '50% 30%'),
              ('Les appellations', 'Nos AOP', '/syndicat/nos-appellations', 'c_vignoble_recolte_main_12_favoreat', '50% 50%'),
              ('La Confrérie', 'L’Ordre des Vignerons', '/30-ans-de-lordre-des-vignerons-des-bordeaux-et-bordeaux-superieur', 'c_confrerie_1170_gaye', '50% 30%')]
    c = ''.join(('<a class="ls53-c" href="%s%s" style="--c:var(--sup)"><span class="ph"><img src="%s" alt="" loading="lazy" style="object-position:%s">%s</span>'
                 '<span class="tx"><small>%s</small><span class="h">%s</span></span><svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>') % (
        B, h, IM(k), pos, ('<span class="cr">%s</span>' % esc(_cr(k))) if _cr(k) else '', esc(k2), esc(t)) for k2, t, h, k, pos in cartes)
    main = re.sub(r'<div class="ls53-cards">.*?</div>\s*(?=<nav class="ls53-m")', '<div class="ls53-cards">%s</div>' % c, main, count=1, flags=re.S)
    main = re.sub(r'<nav class="ls53-m".*?</nav>', '<p class="ls54-l"><a class="btn line" href="%s/#couleurs">Les couleurs</a><a class="btn line" href="%s/pro">Espace adhérent</a><a class="btn line" href="%s/contact">Nous contacter</a></p>' % (B, B, B), main, count=1, flags=re.S)
    return main

def apres_da(path, main, lang='fr'):
    if path == '/location-de-salles':
        import fusion54_salles
        return fusion54_salles.salles(_salles(main))
    if path == '/le-syndicat': return _syndicat(main)
    if path == '/la-confrerie':
        import fusion54_en, fusion54_confrerie
        fusion54_en.inscrire(main, fusion54_confrerie.EN)
        return main
    if path == '/la-cave-des-bordeaux':
        s = _s(main); _vin_cave(s); return str(s)
    return main
