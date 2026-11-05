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
        ('sup', 'Producteurs adhérents', 'Le Syndicat', 'Il défend les AOP Bordeaux, Bordeaux Supérieur et Crémant, et accompagne 4 100 adhérents.', 'Le Syndicat', B + '/le-syndicat', 'c_vignoble_01_raisin', 'Grappe de raisin blanc doré sur un vieux cep'),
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

def agenda(news_www, news_pro):
    if not news_www: return ''
    f, side = news_www[0], news_www[1:3]
    feat = '''<a class="tf53-f" href="%s"><span class="ph">%s</span><span class="tags"><span class="tag53 rouge">Actualité</span></span><h3>%s</h3><p>%s</p></a>''' % (
        esc(f['href']), _img(f, lazy=False), esc(f['title']), esc(f['ex']))
    sides = ''.join('''<a class="tf53-s" href="%s"><span class="ph">%s</span><span><span class="tag53 rose">Actualité</span><h3>%s</h3><p>%s</p></span></a>''' % (
        esc(n['href']), _img(n), esc(n['title']), esc(n['ex'])) for n in side)
    # événements : les actualités suivantes qui donnent une date
    evs = []
    for n in news_www[3:]:
        d = _date(n['ex'])
        if d: evs.append((n, d))
        if len(evs) == 3: break
    if len(evs) < 3:
        evs += [(n, None) for n in news_www[3:] if n not in [e[0] for e in evs]][:3 - len(evs)]
    ev = ''.join('''<a class="ev53" href="%s"><span class="ph">%s%s</span><h4>%s</h4><p>%s</p></a>''' % (
        esc(n['href']), _img(n), ('<span class="dt"><b>%s</b>%s</span>' % d) if d else '', esc(n['title']), esc(n['ex'])) for n, d in evs)
    pro = ''.join('''<a class="ap53" href="%s"><span class="ph">%s</span><span><span class="tag53 sup">Espace adhérent</span><h4>%s</h4></span></a>''' % (
        esc(n['href']), _img(n), esc(n['title'])) for n in news_pro[:3])
    return '''<section class="sec ag53" id="une" aria-labelledby="agT53">
 <div class="wrap">
  <div class="sh53"><div><p class="kick53">À la une</p><h2 class="t2" id="agT53">Ce qui se passe à Beychac</h2></div>
  <a class="lk" href="%s/actualites">Toutes les actualités <svg class="ico"><use href="#i-arrow"/></svg></a></div>
  <div class="tf53">%s<div class="tf53-side">%s</div></div>
  <div class="ag53-g">
   <div class="ev53-c"><h3 class="k53">Événements <a href="%s/actualites">Tout voir</a></h3><div class="ev53-g">%s</div></div>
   <div class="ap53-c"><h3 class="k53">Espace adhérent <a href="%s/pro/news-pro">Toutes les actus</a></h3>%s</div>
  </div>
 </div>
</section>''' % (B, feat, sides, B, ev, B, pro)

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
              ('Les services', 'Technique, juridique, économique : un service pour chaque question', B + '/pro/syndicat/services/les-services', 'c_vin_010_cuve', 'Cuves dans un chai'),
              ('Chiffres-clés', 'Tout savoir sur Bordeaux et Bordeaux Supérieur', B + '/pro/syndicat/chiffres-cles', 'c_vignoble_brouillard_paysage_13_favoreat', 'Vignoble dans la brume'),
              ('Espace adhérent', 'Règlements, formulaires, L’Info des Bordeaux', B + '/pro', 'c_vignoble_06_raisin', 'Grappes de raisin noir')]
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
    salles = secs.get('salles-home')
    profils = secs.get('profils')
    out = [str(hero), activites(), agenda(news_www, news_pro), str(cave) if cave else '', coul, str(visages) if visages else '',
           president(), str(salles) if salles else '', syndicat(), capsules(), str(profils) if profils else '', venir_lettre()]
    return '<div class="tpl" id="accueil">' + '\n'.join(out) + '\n</div>'
