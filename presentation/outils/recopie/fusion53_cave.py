# DA 53 · pages propres à la DA : /la-cave-des-bordeaux et /le-syndicat (remarques d'Annabelle, 4 nov. 2026).
#  La Cave : hero de la DA 40 (même texte, même hiérarchie) sur fond blanc, le rouge en accent ; bloc des couleurs DA 40 gardé
#            (bouteille Crémant sans beige) ; accès rapide aux catégories gardé et soigné.
#  Le Syndicat : 6 grandes cartes photo vers les pages les plus utiles, puis un menu d'accès rapide en texte (le reste des pages),
#            sans aplat, surbrillance colorée au survol. Uniquement des pages réelles, avec les libellés du menu du site actuel.
# Styles : css53/cave.css.
import re, sys
import chrome_da40 as K

B = K.B
MAPS = 'https://goo.gl/maps/J8ZyMx7Dx7A2'   # lien réel « Itinéraire » de l'accueil DA 40


def _exists(path):
    """Vérifie que la page existe dans la recopie (pendant la construction, build_da40 est le module __main__)."""
    m = sys.modules.get('__main__')
    f = getattr(m, 'exists', None)
    try:
        return f(path) if f else True
    except Exception:
        return True


# ------------------------------------------------------------------ La Cave des Bordeaux
def cave(main):
    h = main
    # hero : fond blanc (plus d'aplat rouge), fil d'Ariane et boutons de la DA 40 en version claire
    h = h.replace('<div class="cave-head on-red">', '<div class="cave-head cv53">', 1)
    h = h.replace('class="crumb on-red-c"', 'class="crumb"', 1)
    h = h.replace('<a class="btn white" href="%s/#venir">' % B, '<a class="btn red" href="#venir">', 1)
    h = h.replace('<a class="btn wline" ', '<a class="btn line" ', 1)
    # guider vers le bas : lien vers le choix par couleur (libellé déjà présent sur la page)
    h = h.replace('<div class="shelf">', '<div class="shelf" id="couleurs">', 1)
    h = h.replace('<a class="btn line" href="%s/vous-etes">Mettre son vin à la Cave</a></div>' % B,
                  '<a class="btn line" href="%s/vous-etes">Mettre son vin à la Cave</a></div>\n'
                  '<a class="cv53-down" href="#couleurs"><span>Parcourir la Cave par couleur de vin</span>'
                  '<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>' % B, 1)
    # couleurs : le Crémant blanc était beige -> or du Crémant (comme sur l'accueil DA 53)
    h = h.replace('style="--bc:var(--beige);--bt:var(--noir)"', 'style="--bc:#C9A227;--bt:var(--noir)"')
    # accès rapide aux catégories : pastilles pleines -> étiquettes en teinte légère
    for old, new in (('<span class="tag cav" style="justify-self:start">', '<span class="tg53" style="--c:var(--rouge)">'),
                     ('<span class="tag syn" style="justify-self:start">', '<span class="tg53" style="--c:var(--sup)">'),
                     ('<span class="tag sal" style="justify-self:start">', '<span class="tg53" style="--c:#C24A55">')):
        h = h.replace(old, new)
    h = h.replace('<div class="rel-g rel3">', '<div class="rel-g rel3 pk53">', 1)
    h = h.replace('<p class="btns" style="margin-top:22px"><a class="lk" href="%s/accords-mets-vins">' % B,
                  '<p class="btns cv53-lk" style="margin-top:22px"><a class="lk" href="%s/accords-mets-vins">' % B, 1)
    # Nous trouver : « Itinéraire » ouvrait l'ancre de l'accueil -> le vrai lien de l'itinéraire
    h = h.replace('<a class="btn" href="%s/#venir"><svg class="ico"><use href="#i-pin"/></svg>Itinéraire</a>' % B,
                  '<a class="btn" href="%s" target="_blank" rel="noopener"><svg class="ico"><use href="#i-pin"/></svg>Itinéraire</a>' % MAPS, 1)
    return h


# ------------------------------------------------------------------ Le Syndicat
# (chemin, libellé du menu du site actuel, rubrique du menu, photo, recadrage, crédit)
CARTES = [
    ('/pro/syndicat/presentation/roles-missions', 'Rôles & Missions', 'Votre syndicat', 'c_vignoble_brouillard_paysage_13_favoreat', '50% 50%', '© Favoreat design · CIVB'),
    ('/pro/syndicat/services/les-services', 'Services', 'Votre syndicat', 'c_vigneron_tournier26_08', '50% 62%', 'Photo Emma Tournier'),
    ('/pro/syndicat/chiffres-cles', 'Chiffres-clés', 'Votre syndicat', 'c_vin_037_vin', '62% 50%', ''),
    ('/syndicat/histoire', 'Histoire', 'Qui sommes-nous', 'c_inst_batimentplanetebordeaux', '50% 50%', ''),
    ('/syndicat/nos-appellations', 'Nos appellations', 'Qui sommes-nous', 'c_vignoble_recolte_main_12_favoreat', '50% 50%', '© Favoreat design · CIVB'),
    ('/pro', 'Espace adhérent', 'Services à l’adhérent', 'c_vigneron_03_vigneron', '50% 30%', ''),
]
# menu d'accès rapide : le reste des pages, groupées comme dans le menu du site actuel
GROUPES = [
    ('Votre syndicat', 'var(--sup)', [('/pro/syndicat/presentation/historique', 'Historique'),
                                      ('/pro/syndicat/services/organigramme', 'Organigramme'),
                                      ('/pro/syndicat/delegues-cantonaux', 'Délégués de secteur'),
                                      ('/pro/actus/bordeaux-info/linfo-des-bordeaux-2026', 'L’Info des Bordeaux 2026')]),
    ('Services à l’adhérent', 'var(--rouge)', [('/pro/services/service-capsules/actualite', 'Service capsules'),
                                              ('/pro/services/reglement-et-formulaires/reglement-et-formulaires', 'Règlements et formulaires'),
                                              ('/pro/services/gdon/presentation', 'GDON'),
                                              ('/pro/services/boite-a-outils/vos-outils', 'Boîte à outils')]),
    ('Qui sommes-nous', 'var(--rose)', [('/syndicat/partenaires', 'Nos partenaires'),
                                        ('/pro/contact', 'Contacts')]),
]
COUL = {'Votre syndicat': 'var(--sup)', 'Qui sommes-nous': 'var(--rose)', 'Services à l’adhérent': 'var(--rouge)'}


def syndicat():
    im = K._images()
    cards = []
    for pth, lab, rub, key, pos, cr in CARTES:
        if not _exists(pth): continue
        meta = im.get(key, {})
        w, hh = meta.get('w', 1600), meta.get('h', 1067)
        crs = '<span class="cr">%s</span>' % cr if cr else ''
        cards.append(
            '<a class="ls53-c" href="%s%s" style="--c:%s"><span class="ph"><img src="%s" alt="" width="%d" height="%d" loading="lazy" style="object-position:%s">%s</span>'
            '<span class="tx"><small>%s</small><span class="h">%s</span></span><svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a>'
            % (B, pth, COUL[rub], K.img_url(key), w, hh, pos, crs, rub, lab))
    cols = []
    for g, c, links in GROUPES:
        li = ''.join('<li><a href="%s%s"><span>%s</span><svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a></li>' % (B, p, l)
                     for p, l in links if _exists(p))
        if li: cols.append('<div class="ls53-g" style="--c:%s"><h2>%s</h2><ul>%s</ul></div>' % (c, g, li))
    return f'''<section class="art-h ls53-h"><div class="wrap"><div class="in"><nav class="crumb" aria-label="Fil d’Ariane"><a href="{B}/">Accueil</a><span aria-hidden="true">/</span><span>Le Syndicat</span></nav>
<h1>Le <span class="edo rv">Syndicat</span></h1>
<p class="chapo">Au service des producteurs de Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux&nbsp;: défendre les appellations, accompagner chaque adhérent, faire vivre les quatre couleurs.</p>
<div class="btns"><a class="btn red" href="{B}/pro"><svg class="ico"><use href="#i-user"/></svg>Espace adhérent</a><a class="btn line" href="{B}/pro/contact">Contacts</a></div></div></div></section>
<section class="sec ls53" aria-label="Le Syndicat"><div class="wrap"><div class="ls53-cards">{''.join(cards)}</div>
<nav class="ls53-m" aria-label="Toutes les pages">{''.join(cols)}</nav></div></section>'''


def apres_da(path, main, lang='fr'):
    if path == '/la-cave-des-bordeaux':
        return cave(main)
    if path == '/le-syndicat':
        return syndicat()
    return main
