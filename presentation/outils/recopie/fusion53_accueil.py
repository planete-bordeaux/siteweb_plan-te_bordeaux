# DA 53 · accueil selon les remarques d'Annabelle (4 nov. 2026). Part de l'accueil DA 40 déjà construit (home_main) et :
#  - hero DA 40 sans tampon, « Vous êtes : particulier · professionnel · producteur » discret sous les boutons (DA 46) ;
#  - « Un lieu, quatre activités » façon DA 46, sans bouteilles en autocollant ;
#  - « Ce qui se passe à Beychac » façon DA 49 (3 temps forts, événements datés, actualités de l'espace adhérent), remonté ;
#  - bandeau Cave DA 40 (seul aplat gardé) ;
#  - « Toutes les couleurs sont dans notre nature » : titre et cartes DA 46 + aperçu rapide de la DA 40 au clic ;
#  - « Ceux qui font nos vins » : disposition DA 40, placé plus bas (comme la DA 46) ;
#  - le mot du président façon DA 48, avec une vraie citation (Info des Bordeaux n°29-2023) ;
#  - salles DA 40 ; le Syndicat DA 40 sans aplats : 4 grandes photos + accès rapide en texte (DA 46) ;
#  - bandeau capsules DA 46 ; Nous trouver (contenu DA 46, taille DA 40) ; lettre : disposition DA 40, style DA 46.
import re, html
from bs4 import BeautifulSoup
import chrome_da40 as K

B = K.B
esc = lambda s: html.escape(s or '', quote=True)
IM = K.img_url

def _s(h):
    return BeautifulSoup(h, 'html.parser')

MOIS = {'janvier': 'janv.', 'février': 'févr.', 'mars': 'mars', 'avril': 'avr.', 'mai': 'mai', 'juin': 'juin', 'juillet': 'juil.', 'août': 'août',
        'septembre': 'sept.', 'octobre': 'oct.', 'novembre': 'nov.', 'décembre': 'déc.'}
def _date(t):
    """« Samedi 13 et dimanche 14 décembre » -> ('13', 'déc.') ; rien si le texte ne donne pas de date."""
    m = re.search(r'\b(\d{1,2})(?:er)?(?:\s+(?:et|au|-)\s+(?:\w+\s+)?\d{1,2})?\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\b', t or '', re.I)
    return (m.group(1), MOIS[m.group(2).lower()]) if m else None

def _img(it, cls='', lazy=True):
    if not it.get('img'): return '<span class="ph0" aria-hidden="true"></span>'
    return '<img src="%s" alt="%s"%s>' % (esc(it['img']), esc(it.get('alt', '')), ' loading="lazy"' if lazy else '')

def _cut(t, n=150):
    t = (t or '').strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'

# ------------------------------------------------------------------ blocs nouveaux
def activites():
    cartes = [
        ('rouge', 'Pour tous', 'La Cave des Bordeaux', 'Plus de 500 vins des producteurs, au prix du domaine. On goûte avant de choisir.', 'Venir à la Cave', B + '/la-cave-des-bordeaux', 'c_cave_08_cave', 'Le caveau de la Cave des Bordeaux, ses barriques blanches'),
        ('rose', 'Entreprises et particuliers', 'Location de salles', 'Six espaces, de la réunion à 10 au mariage à 250, au milieu des vignes.', 'Voir les salles', B + '/location-de-salles', 'c_salle_03_salle', 'Une salle lumineuse ouverte sur les vignes'),
        ('sup', 'Producteurs adhérents', 'Le Syndicat', 'Il défend les AOP Bordeaux, Bordeaux Supérieur et Crémant, et accompagne 4 100 adhérents.', 'Le Syndicat', B + '/le-syndicat', 'n_v013', 'Une grappe de raisin noir tenue à la main au-dessus d’une caisse de vendange pleine'),
        ('jaune', 'Producteurs de toutes les AOP', 'Service capsules', 'Capsules, CRD, BIB et habillage, à retirer au comptoir.', 'Le service', B + '/pro/services/service-capsules', 'c_cave_05_cave', 'Les rayonnages de la Cave des Bordeaux'),
    ]
    li = ''.join('''<a class="ac53 a%d" href="%s" style="--c:var(--%s)"><span class="ph"><img src="%s" alt="%s" loading="lazy"></span>
<span class="k">%s</span><span class="t"><i aria-hidden="true"></i>%s</span><span class="d">%s</span><span class="lk">%s <svg class="ico"><use href="#i-arrow"/></svg></span></a>''' % (
        i, h, c, IM(img), esc(alt), esc(k), esc(t), esc(d), esc(l)) for i, (c, k, t, d, l, h, img, alt) in enumerate(cartes, 1))
    return '''<section class="sec act53" id="activites" aria-labelledby="actT">
 <div class="wrap">
  <div class="sh53"><div><p class="kick53">1 lieu · 4 activités</p><h2 class="t2" id="actT">Un lieu, quatre activités</h2></div>
  <p>Sous le même toit, la Cave des producteurs, les salles, le Syndicat des appellations et le service capsules. Chaque activité a sa couleur&nbsp;: suivez-la.</p></div>
  <div class="ac53-g">%s</div>
 </div>
</section>''' % li

MOIS_N = {'janvier': 1, 'février': 2, 'mars': 3, 'avril': 4, 'mai': 5, 'juin': 6, 'juillet': 7, 'août': 8, 'septembre': 9, 'octobre': 10, 'novembre': 11, 'décembre': 12}
def _quand(n):
    """Date d'un événement tirée de son texte réel : (jour, mois abrégé, phrase « Samedi 13 et dimanche 14 décembre 2025 », date ISO ou '')."""
    t = n.get('ex') or ''
    m = re.search(r'((?:(?:lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\s+)?(\d{1,2})(?:er)?(?:\s+(?:et|au|-)\s+(?:\w+\s+)?\d{1,2})?\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)(?:\s+(20\d\d))?)', t, re.I)
    if not m: return None
    ya = re.search(r'\b(20\d\d)\b', n.get('title') or '')
    an = m.group(4) or (ya.group(1) if ya else '')
    mois = m.group(3).lower()
    phrase = m.group(1)[0].upper() + m.group(1)[1:] + ('' if (m.group(4) or not an) else ' ' + an)
    iso = '%s-%02d-%02d' % (an, MOIS_N[mois], int(m.group(2))) if an else ''
    return m.group(2), MOIS[mois], phrase, iso

def agenda(news_www, news_pro):
    """« Ce qui se passe à Beychac » façon DA 34 (demande de Lucas, 8 nov.) : l'actualité à la une à gauche,
    à droite « À l'agenda » (vrais événements datés, pastille « Dans N jours » calculée à l'affichage) et « Actualités »."""
    if not news_www: return ''
    f = news_www[0]
    qf = _quand(f)
    une = ('<a class="une53" href="%s"><span class="ph">%s</span><span class="meta53"><span class="chip53 ev">À la une</span>'
           '<span class="chip53" style="--c:var(--rouge)">Actualité</span>%s</span><h3>%s</h3><p class="x">%s</p>'
           '<span class="lk">Lire l’article <svg class="ico"><use href="#i-arrow"/></svg></span></a>') % (
        esc(f['href']), _img(f, lazy=False), ('<span>%s</span>' % esc(qf[2])) if qf else '', esc(f['title']), esc(f['ex']))
    evs = []
    for n in news_www[1:]:
        q = _quand(n)
        if q: evs.append((n, q))
        if len(evs) == 4: break
    ag = ''.join(('<a href="%s"%s><span class="dt"><b>%s</b><span>%s</span></span><strong>%s</strong><em>%s</em>'
                  '<span class="cs"><span class="chip53" style="--c:var(--rose)">Planète Bordeaux</span></span></a>') % (
        esc(n['href']), (' data-date="%s"' % q[3]) if q[3] else '', esc(q[0]), esc(q[1]), esc(n['title']), esc(q[2])) for n, q in evs)
    nw = ''.join(('<a href="%s"><span class="th">%s</span><span class="meta53"><span class="chip53" style="--c:var(--sup)">Le Syndicat</span></span>'
                  '<strong>%s</strong></a>') % (esc(n['href']), _img(n), esc(n['title'])) for n in news_pro[:3])
    return '''<section class="sec ag53" id="une" aria-labelledby="agT53">
 <div class="wrap">
  <div class="sh53"><div><p class="kick53">À la une</p><h2 class="t2" id="agT53">Ce qui se passe à Beychac</h2></div>
  <p>À la une, les prochaines dates et les dernières nouvelles de la maison, pour le public comme pour les producteurs.</p></div>
  <div class="une53-g">%s
   <div class="side53">
    <h3 class="sub53">À l’agenda <a href="%s/actualites">Tout l’agenda</a></h3>
    <div class="ag53" id="ag53">%s</div>
    <div class="news53"><h3 class="sub53">Actualités <a href="%s/pro/news-pro">Tout voir</a></h3>%s</div>
   </div>
  </div>
 </div>
</section>''' % (une, B, ag, B, nw)

def president():
    return '''<section class="sec pr53" id="president" aria-labelledby="prT">
 <div class="wrap pr53-g">
  <figure class="ph"><img src="%s" alt="Stéphane Gabard, vigneron, président du Syndicat" loading="lazy"></figure>
  <div class="tx">
   <p class="kick53 sup">Le mot du président</p>
   <blockquote id="prT"><p>« Restons solidaires et travaillons ensemble pour que Bordeaux sorte de la crise. Croyons en Bordeaux&nbsp;! »</p></blockquote>
   <p class="who"><b>Stéphane Gabard</b><span>vigneron et président du Syndicat des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux · L’Info des Bordeaux n°29-2023</span></p>
   <p class="btns"><a class="btn line" href="%s/pro/lettre-dinformation-pro-15-2024">Lire le mot du président</a><a class="lk" href="%s/pro/syndicat/services/organigramme">Le Syndicat et ses élus <svg class="ico"><use href="#i-arrow"/></svg></a></p>
  </div>
 </div>
</section>''' % (IM('c_inst_president_1'), B, B)

def syndicat():
    tuiles = [('Rôles et missions', 'Défendre les appellations, accompagner les adhérents', B + '/pro/syndicat/presentation/roles-missions', 'c_inst_batimentplanetebordeaux', 'Le bâtiment de Planète Bordeaux à Beychac-et-Caillau'),
              ('Les services', 'Technique, juridique, économique : un service pour chaque question', B + '/pro/syndicat/services/les-services', 'n_e068', 'Une cuve inox numérotée, avec son ardoise de suivi'),
              ('Chiffres-clés', 'Tout savoir sur Bordeaux et Bordeaux Supérieur', B + '/pro/syndicat/chiffres-cles', 'c_vignoble_brouillard_paysage_13_favoreat', 'Vignoble dans la brume'),
              ('Espace adhérent', 'Règlements, formulaires, L’Info des Bordeaux', B + '/pro', 'n_v086', 'Un vigneron souriant vide une caisse de raisin dans la trémie, au chai')]
    t = ''.join('<a class="sy53-t" href="%s"><img src="%s" alt="%s" loading="lazy"><span><b>%s</b><span>%s</span></span></a>' % (h, IM(im), esc(alt), esc(l), esc(d)) for l, d, h, im, alt in tuiles)
    groupes = [('Le Syndicat', [('Historique', '/pro/syndicat/presentation/historique'), ('Délégués de secteur', '/pro/syndicat/delegues-cantonaux'), ('Organigramme', '/pro/syndicat/services/organigramme'), ('Nos appellations', '/syndicat/nos-appellations'), ('Nos partenaires', '/syndicat/partenaires')]),
               ('Services à l’adhérent', [('Service capsules', '/pro/services/service-capsules'), ('Règlements et formulaires', '/pro/services/reglement-et-formulaires'), ('GDON', '/pro/services/gdon'), ('Boîte à outils', '/pro/services/boite-a-outils')]),
               ('S’informer', [('L’Info des Bordeaux 2026', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026'), ('Actualités de l’espace adhérent', '/pro/news-pro'), ('Contacts du Syndicat', '/pro/contact')])]
    q = ''.join('<div><h3>%s</h3><ul>%s</ul></div>' % (esc(g), ''.join('<li><a href="%s%s">%s</a></li>' % (B, h, esc(l)) for l, h in ls)) for g, ls in groupes)
    return '''<section class="sec sy53" id="syndicat" aria-labelledby="synT53">
 <div class="wrap">
  <div class="sh53"><div><p class="kick53 sup">Le Syndicat</p><h2 class="t2" id="synT53">Au service des vignerons</h2></div>
  <p>Le Syndicat des AOP Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux défend les appellations, accompagne ses 4&nbsp;100 adhérents et fait connaître leurs vins. Trois AOP, une IG, quatre couleurs, onze produits.</p></div>
  <div class="sy53-g">%s</div>
  <nav class="sy53-q" aria-label="Accès rapide au Syndicat">%s</nav>
 </div>
</section>''' % (t, q)

def capsules():
    return '''<section class="cap53" id="capsules" aria-labelledby="capT53">
 <div class="wrap cap53-g">
  <div><h2 id="capT53"><i aria-hidden="true"></i>Le service capsules</h2>
  <p>Capsules, CRD, BIB, pions fiscaux et habillage pour les producteurs de toutes les AOP. Depuis 2026, le numéro d’accises est demandé à chaque commande.</p></div>
  <p class="lks"><a class="btn line" href="%s/pro/services/service-capsules/gammes-tarifs">Catalogue</a><a class="btn line" href="%s/pro/services/service-capsules/horaires">Magasin</a><a class="lk" href="tel:+33557971933">Comptoir · 05 57 97 19 33</a></p>
 </div>
</section>''' % (B, B)

def venir_lettre():
    return '''<section class="ve53" id="venir" aria-label="Nous trouver et la lettre">
 <div class="wrap ve53-g">
  <div class="tr53">
   <div class="ph"><img src="%s" alt="L’entrée de Planète Bordeaux, sous la voile" loading="lazy"></div>
   <div class="tx">
    <h2 class="t2">Nous trouver</h2>
    <p>Entre Bordeaux et Libourne, au bord de la RN&nbsp;89. Grand parking gratuit pour les voitures et les autocars.</p>
    <ul class="ve53-l">
     <li><svg class="ico"><use href="#i-road"/></svg><span><b>RN 89, sortie 5</b> · Beychac</span></li>
     <li><svg class="ico"><use href="#i-pin"/></svg><span>Planète Bordeaux · 1, route de Pasquina · 33750 Beychac-et-Caillau</span></li>
     <li><svg class="ico"><use href="#i-mail"/></svg><a href="mailto:accueil@planete-bordeaux.pro">accueil@planete-bordeaux.pro</a></li>
    </ul>
    <p class="btns"><a class="btn" href="https://goo.gl/maps/J8ZyMx7Dx7A2" target="_blank" rel="noopener"><svg class="ico"><use href="#i-pin"/></svg>Itinéraire</a><a class="btn line" href="tel:+33557971920">05 57 97 19 20</a></p>
   </div>
  </div>
  <div class="nl53" id="lettre">
   <h2 class="t2">Des nouvelles de Beychac</h2>
   <p>Choisissez votre lettre&nbsp;: les arrivages et les ateliers de la Cave pour tous, ou L’Info des Bordeaux pour les producteurs.</p>
   <form class="nl53-f" onsubmit="event.preventDefault();this.querySelector('.ok').hidden=false">
    <fieldset><legend class="sr">Votre lettre</legend>
     <label><input type="checkbox" name="l" value="cave" checked><span><b>Le mot de la Cave</b>Tout public · arrivages, coffrets, ateliers</span></label>
     <label><input type="checkbox" name="l" value="info"><span><b>L’Info des Bordeaux</b>Adhérents et filière · réglementation, aides</span></label>
    </fieldset>
    <div class="row"><label class="sr" for="nl53m">Votre adresse e-mail</label><input id="nl53m" type="email" placeholder="vous@exemple.fr" autocomplete="email"><button class="btn red" type="submit">Je m’inscris</button></div>
    <p class="ok" hidden>Maquette&nbsp;: rien n’est envoyé.</p>
   </form>
  </div>
 </div>
</section>''' % IM('c_salle_01_voile')


# ------------------------------------------------------------------ nouvelles photos (Drive client, Emma Tournier, 6 nov. 2026)
def _alt(k): return esc(K._images().get(k, {}).get('alt', ''))

def photos_hero(hero):
    """Collage du hero : le rang en perspective (au lieu du verre servi à la cuve), une grappe dans la lumière, un vigneron au rang."""
    for cls, k in (('t-c', 'n_v130'), ('t-e', 'n_v107'), ('t-f', 'n_v109')):
        fig = hero.select_one('figure.tile.' + cls)
        if not fig: continue
        im = fig.find('img')
        im['src'] = IM(k); im['alt'] = K._images()[k]['alt']
        for a in ('width', 'height', 'style', 'id'):
            if im.has_attr(a): del im[a]
        cr = fig.select_one('.cr')
        if cr: cr.string = 'Photo Emma Tournier'
        else: fig.append(_s('<span class="cr">Photo Emma Tournier</span>').find('span'))

VISAGES53 = [('n_v032', 'var(--rouge)', 'Vendanges', 'Les vendangeuses', 'Vendanges au Château Carsin'),
             ('n_v109', 'var(--sup)', 'Vignerons', 'Au rang, sécateur en main', 'Vendanges au Château de Piote'),
             ('n_v073', 'var(--rose)', 'Au chai', 'Le tri de la vendange', 'Table de tri au Château Carsin'),
             ('n_e062', 'var(--jaune)', 'Au chai', 'L’élevage en jarres', 'Au Château de Piote')]
def photos_visages(vis):
    track = vis.select_one('.vis-track')
    if not track: return
    faces = track.select('figure.face')
    ref = faces[1] if len(faces) > 1 else None
    for k, c, tag, t, role in VISAGES53:
        f = _s('<figure class="face" style="--c:%s"><div class="ph"><img alt="%s" src="%s" loading="lazy"><span class="tag" style="--c:%s;--tc:#fff">%s</span><span class="cr">Photo Emma Tournier</span></div>'
               '<figcaption><h3><svg class="rd"><use href="#raisin"></use></svg>%s</h3><p class="role">%s</p></figcaption></figure>' % (c, _alt(k), IM(k), c, esc(tag), esc(t), esc(role))).find('figure')
        if ref is not None: ref.insert_after(f); ref = f
        else: track.append(f)

# ------------------------------------------------------------------ assemblage
def home53(h, news_www, news_pro):
    s = _s(h)
    acc = s.select_one('#accueil')
    secs = {}
    for sec in acc.find_all('section', recursive=False):
        secs[sec.get('id') or ' '.join(sec.get('class') or [])] = sec
    hero = secs.get('hero')
    # hero : sans tampon ni bandeau horaires (il passe sous l'en-tête), « Vous êtes » discret sous les boutons
    for x in hero.select('.stamp, .hours'): x.decompose()
    photos_hero(hero)
    btns = hero.select_one('.hl .btns')
    if btns:
        ve = _s('<p class="ve53q">Vous êtes&nbsp;<a href="%s/vous-etes#particulier">particulier</a><a href="%s/vous-etes#professionnel">professionnel</a><a href="%s/vous-etes#producteur">producteur</a></p>' % (B, B, B))
        btns.insert_after(ve)
    cave = secs.get('cave')
    shelf = cave.select_one('.shelf') if cave else None
    if shelf: shelf.extract()
    # couleurs : titre DA 46 au-dessus du sélecteur de la DA 40 (aperçu rapide)
    coul = ''
    if shelf:
        top = shelf.select_one('.shelf-top h2, .shelf-top .t2')
        if top:
            top.clear(); top.append(_s('Toutes les <span class="edo53">couleurs</span> sont dans notre nature'))
        LISTES = {'rouges': ['Bordeaux rouge', 'Bordeaux Supérieur rouge', 'Bordeaux claret'], 'roses': ['Bordeaux rosé', 'Bordeaux clairet'],
                  'blancs': ['Bordeaux blanc sec', 'Bordeaux blanc doux', 'Bordeaux Supérieur blanc'], 'cremants': ['Crémant de Bordeaux blanc', 'Crémant de Bordeaux rosé']}
        for b in shelf.select('.btl'):
            ls = LISTES.get(b.get('data-c'))
            if ls: b.append(_s('<ul>' + ''.join('<li>%s</li>' % esc(x) for x in ls) + '</ul>'))
        sp = shelf.select_one('.shelf-top .sh p')
        if sp: sp.string = 'Trois appellations, une indication géographique, quatre couleurs et onze vins. Choisissez une couleur pour en voir le détail.'
        coul = '<section class="sec cl53" id="couleurs">' + str(shelf) + '</section>'
    visages = secs.get('visages')
    if visages: photos_visages(visages)
    salles = secs.get('salles-home')
    profils = secs.get('profils')
    out = [str(hero), activites(), agenda(news_www, news_pro), str(cave) if cave else '', coul, str(visages) if visages else '',
           president(), str(salles) if salles else '', syndicat(), capsules(), str(profils) if profils else '', venir_lettre()]
    return '<div class="tpl" id="accueil">' + '\n'.join(out) + '\n</div>'
