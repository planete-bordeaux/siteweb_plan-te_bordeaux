# Page /nouvelles-pages/ : les types de pages créés pour les sites DA 46 et DA 40, à l'habillage Triaina du hub,
# avec une zone de remarques sous chaque type de page (Cécile, Annabelle, l'équipe…).
# Les remarques passent par l'API du hub (/api/remarques) ; le bouton « Remarque » des pages DA est remarques.js.
#   python3 build_nouvelles_pages.py   ->   maquettes/nouvelles-pages/index.html
import os, re, html, json

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HUB = open(os.path.join(PROJ, 'maquettes', 'index.html'), encoding='utf-8').read()
TRI_TOP = re.search(r'<div class="tri-top wrap">.*?</svg></div></div>', HUB, re.S).group(0)
FT_SIGN = re.search(r'<a class="ft-sign".*?</a>', HUB, re.S).group(0)

# (clé, titre, sous-titre, description, url DA 46, url DA 40)  — les adresses sont celles des sites, sans /daNN
SECTIONS = [
  ('menu', 'Les pages du menu',
   "Le menu des DA mène à de vraies pages. Celles-ci sont nouvelles : votre site actuel n'en a pas l'équivalent. Elles ne reprennent que des contenus réels (vos pages, votre Drive).", [
    ('menu-accueil', 'Accueil', '', "La page d'accueil de chaque maquette, avec les vraies dernières actualités du site et de l'espace adhérent. Celle de la DA 53 suit les remarques d'Annabelle, avec l'agenda de la DA 34 et les photos d'Emma Tournier ; celle de la DA 54 suit votre arborescence du 23 novembre.", '/', '/'),
    ('menu-syndicat', 'Le Syndicat', '', "Une page d'entrée qui mène aux vraies pages du Syndicat, avec leurs vrais titres : présentation, services, délégués, chiffres-clés, histoire, appellations, partenaires.", '/le-syndicat', '/le-syndicat'),
    ('menu-cave', 'La Cave des Bordeaux', '', "La Cave, le choix par couleur et l'accès, puis les renvois vers les recettes, les cépages et les millésimes.", '/la-cave-des-bordeaux', '/la-cave-des-bordeaux'),
    ('menu-salles', 'Location de salles', '', "Le gabarit salles de la maquette : « Vous serez combien ? », les six espaces, le matériel et la demande de devis.", '/location-de-salles', '/location-de-salles'),
    ('menu-vous-etes', 'Vous êtes… ?', '', "Trois profils (particulier, professionnel, producteur), chacun avec ses vrais raccourcis. Le profil producteur mène à l'espace adhérent.", '/vous-etes', '/vous-etes'),
    ('menu-plan', 'Toutes les pages', 'plan complet du site', "L'index de toutes les pages du site, pour n'en oublier aucune.", '/toutes-les-pages', '/plan-site'),
  ]),
  ('site', 'Le site grand public',
   "Les maquettes ne montraient que l'accueil, les salles et un article. Voici les autres types de pages de votre site, dessinés dans chaque DA.", [
    ('www-article', 'Article', 'actualités, agenda, vies de vignerons', "Le titre et le visuel d'ouverture côte à côte, les images du texte dans un cadre de la DA (jamais agrandies ni rognées) et les cartes <b>« Vous aimerez aussi »</b>.", '/actualites/bordeaux-claret', '/actualites/talents-des-bordeaux-2019'),
    ('www-recette', 'Recette', '176 accords mets et vins', "Les photos qui glissent, les ingrédients dans un encadré, les étapes numérotées et le bloc <b>« Quel vin choisir ? »</b>.", '/accords-mets-vins/acras-bordelais-et-bordeaux-blanc', '/accords-mets-vins/acras-bordelais-et-bordeaux-blanc'),
    ('www-cepage', 'Cépage', 'fiches cépages', "Le nom du cépage et son atout, l'encadré jaune <b>« Le saviez-vous ? »</b> et les autres cépages en cartes.", '/cepages/malbec', '/cepages/malbec'),
    ('www-portrait', 'Portrait de vigneron', '', "Le portrait, la vidéo et les questions-réponses mises en forme.", '/vies-vignerons/portrait-de-vigneron-remi-villeneuve', '/vies-vignerons/portrait-de-vigneron-regis-chaigne'),
    ('www-liste', 'Liste avec filtres', 'recettes, actualités, vignerons', "Un bandeau titre, les filtres en étiquettes et une grille de cartes où rien n'est rogné.", '/accords-mets-vins', '/actualites'),
    ('www-histoire', 'Histoire', '', "La frise historique sur un fil vertical, les années en grand et les photos en alternance.", '/syndicat/histoire', '/syndicat/histoire'),
    ('www-appellations', 'Nos appellations', '', "Les affiches et leurs textes en rangées, puis « L'art de la dégustation » en bandeau beige.", '/syndicat/nos-appellations', '/syndicat/nos-appellations'),
    ('www-rubrique', 'Page avec menu de rubrique', 'partenaires, pages légales…', "Un grand titre, le menu de la rubrique à gauche (replié sur mobile) et le texte au rythme de la DA.", '/syndicat/partenaires', '/mentions-legales'),
    ('www-millesimes', 'Millésimes', '', "Les années en étiquettes et une fiche par millésime, l'année en grand.", '/millesimes', '/millesimes'),
    ('www-lexique', 'Les mots du vin', 'lexique', "L'alphabet de A à Z qui reste à l'écran et les définitions bien lisibles.", '/lexique-mots-vin', '/lexique-mots-vin'),
    ('www-contact', 'Contact', '', "Le texte et les horaires à gauche, le formulaire dans le cadre de la DA à droite.", '/contact', '/contact'),
    ('www-concours', 'Concours', '', "Les vidéos des finalistes en cartes et le vote.", '/concoursbdxattitude', '/concoursbdxattitude'),
    ('www-newsletter', "Lettre d'information", 'vos newsletters publiées en page', "L'e-mail tel qu'il a été envoyé, dans un cadre léger aux couleurs de la DA.", '/12243-2', '/12243-2'),
    ('www-404', 'Page introuvable', '', "Le message d'erreur et la recherche de la DA.", '/nimporte-quoi', '/nimporte-quoi'),
  ]),
  ('pro', "L'espace adhérent",
   "Tout votre site pro, au design de chaque DA, avec des photos de votre photothèque.", [
    ('pro-barre', 'Barre « Espace adhérent »', 'sur toutes les pages pro', "Une barre blanche sous le menu principal, avec le menu de votre site pro : Votre syndicat, Services à l'adhérent, L'Info des Bordeaux, Contacts. Repliée sur mobile.", '', ''),
    ('pro-accueil', "Accueil de l'espace adhérent", '', "« Espace adhérent » en grand avec des photos, les services en cartes, le contact, les actualités pro et les dernières lettres.", '/pro', '/pro'),
    ('pro-rubrique', 'Page de rubrique', '', "L'en-tête de rubrique avec photo, le menu de la rubrique dans une carte et le texte.", '/pro/syndicat/presentation/historique', '/pro/syndicat/presentation/historique'),
    ('pro-chiffres', 'Chiffres-clés', '', "Les chiffres du Syndicat en grand, en colonnes, et la Fiche d'identité qui s'agrandit au clic.", '/pro/syndicat/chiffres-cles', '/pro/syndicat/chiffres-cles'),
    ('pro-services', 'Les services', '', "Une carte par service, avec les horaires et les contacts alignés.", '/pro/syndicat/services/les-services', '/pro/syndicat/services/les-services'),
    ('pro-organigramme', 'Organigramme', '', "Les membres du bureau en portraits, le nom et le rôle dessous.", '/pro/syndicat/services/organigramme', '/pro/syndicat/services/organigramme'),
    ('pro-documents', 'Documents à télécharger', 'règlements, formulaires, outils', "Les documents en liste claire, chacun avec son étiquette PDF, XLS ou DOC.", '/pro/services/reglement-et-formulaires/reglement-et-formulaires', '/pro/services/reglement-et-formulaires/reglement-et-formulaires'),
    ('pro-info', "L'Info des Bordeaux", 'par année', "Chaque lettre de l'année en carte, avec son numéro et sa date.", '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026'),
    ('pro-newsletter', "Lettre d'information pro", '', "Le numéro et la date au-dessus de la lettre telle qu'envoyée, et le retour à l'année.", '/pro/newsletter/lettre-dinformation-pro-44-2026', '/pro/newsletter/lettre-dinformation-pro-44-2026'),
    ('pro-actus', 'Actualités pro', 'liste', "La liste avec l'actualité « à la une » en grand.", '/pro/news-pro', '/pro/news-pro'),
    ('pro-article', 'Article pro', 'exemple : le Week-End Gourmand', "L'article avec son visuel encadré, la date et le retour aux actualités.", '/pro/news-pro/week-end-gourmand-2022', '/pro/news-pro/week-end-gourmand-2022'),
    ('pro-contact', "Contact de l'espace adhérent", '', "Les horaires et contacts, puis le formulaire.", '/pro/contact', '/pro/contact'),
  ]),
]
# La barre « Espace adhérent » se voit sur toutes les pages pro : on la montre sur la page de rubrique
BARRE_URL = '/pro/syndicat/presentation/historique'

e = lambda s: html.escape(s, quote=True)

# « Contenu amélioré » : pages d'exemple réécrites et étoffées (ameliore/pages/<clé>.json), servies à l'adresse + ?contenu=ameliore
import glob
AM = {}
for f in glob.glob(os.path.join(HERE, 'ameliore', 'pages', '*.json')):
    try: AM[os.path.basename(f)[:-5]] = json.load(open(f, encoding='utf-8'))['path']
    except Exception as ex: print('ignoré', f, ex)
Q_AM = '?contenu=ameliore'

def lien(da, u, cls):
    return '<a class="go go-%s" href="../da%s%s" target="_blank" rel="noopener">DA %s<span aria-hidden="true"> ↗</span></a>' % (cls, da, u if u != '/' else '/', da)

def row(cle, titre, sous, desc, u46, u40):
    l46, l40 = (u46 or BARRE_URL), (u40 or BARRE_URL)
    # Adresses rattachées à ce type de page : une remarque faite avec le bouton sur ces pages s'affiche aussi ici
    urls = '' if cle == 'pro-barre' else ' data-urls="%s"' % e(' '.join(sorted({u46, u40} | ({AM[cle] + Q_AM} if cle in AM else set()))))
    am = ''
    if cle in AM:
        am = ('<div class="am"><span class="am-k">✦ Contenu amélioré</span>'
              '<a class="go go-am" href="../da46%s%s" target="_blank" rel="noopener">DA 46<span aria-hidden="true"> ↗</span></a>'
              '<a class="go go-am" href="../da40%s%s" target="_blank" rel="noopener">DA 40<span aria-hidden="true"> ↗</span></a>'
              '<a class="go go-am" href="../da53%s%s" target="_blank" rel="noopener">DA 53<span aria-hidden="true"> ↗</span></a>'
              '<a class="go go-am" href="../da54%s%s" target="_blank" rel="noopener">DA 54<span aria-hidden="true"> ↗</span></a></div>') % (AM[cle], Q_AM, AM[cle], Q_AM, AM[cle], Q_AM, AM[cle], Q_AM)
    return ('<article class="row" id="%s" data-cle="%s" data-titre="%s"%s>\n'
            '  <div class="row-main"><h3>%s%s</h3><p>%s</p></div>\n'
            '  <div class="row-act"><div class="links">%s%s%s%s</div>' + am +
            '<button type="button" class="rq-toggle" aria-expanded="false" aria-controls="rq-%s"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-4.5 4v-4h0A1.5 1.5 0 0 1 4 14.5z"/></svg><span class="rq-lab">Remarque</span><span class="rq-n" hidden></span></button></div>\n'
            '  <div class="rq" id="rq-%s" hidden></div>\n'
            '</article>') % (cle, cle, e(titre), urls, e(titre), ('<small>%s</small>' % e(sous)) if sous else '', desc,
                             lien('46', l46, '46'), lien('40', l40, '40'), lien('53', l40, '53'), lien('54', l40, '54'), cle, cle)

body_sections = []
for sid, h2, intro, rows in SECTIONS:
    body_sections.append('<section class="sec" aria-labelledby="t-%s">\n<div class="sec-head"><h2 id="t-%s">%s</h2><p>%s</p></div>\n<div class="list">\n%s\n</div>\n</section>' % (
        sid, sid, e(h2), e(intro), '\n'.join(row(*r) for r in rows)))
NB = sum(len(r) for _, _, _, r in SECTIONS)

PAGE = open(os.path.join(HERE, 'nouvelles_pages.tpl.html'), encoding='utf-8').read()
json.dump(sorted(set(AM.values())), open(os.path.join(PROJ, 'maquettes', 'nouvelles-pages', 'ameliore.json'), 'w'), indent=0)
out = (PAGE.replace('{{TRI_TOP}}', TRI_TOP).replace('{{FT_SIGN}}', FT_SIGN)
           .replace('{{SECTIONS}}', '\n\n'.join(body_sections)).replace('{{NB}}', str(NB)).replace('{{NB_AM}}', str(len(AM))))
dst = os.path.join(PROJ, 'maquettes', 'nouvelles-pages', 'index.html')
open(dst, 'w', encoding='utf-8').write(out)
print('écrit', dst, '·', NB, 'types de pages ·', len(AM), 'avec contenu amélioré')
