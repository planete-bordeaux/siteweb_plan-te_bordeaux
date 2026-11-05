# DA 53 · pages /location-de-salles et /vous-etes selon les remarques d'Annabelle (5 nov. 2026).
# Location de salles (part de la page DA 40) :
#  - hero DA 40 (mosaïque, titre) ; les chiffres clés passent sur un fond gris clair, au-dessus de deux boutons
#    « Demander un devis » / « Voir les espaces » (DA 46) ;
#  - plus de curseur « Vous serez combien ? » : les six espaces en grille compacte façon DA 46 (on voit presque tout
#    sans défiler), avec le détail des configurations de la DA 40 (pictos théâtre, classe, banquet, cocktail, en U) ;
#  - matériel, « Pour quel moment ? » et formulaire : DA 40.
# Vous êtes… ? : la logique DA 46 (trois profils côte à côte, chacun avec ses liens directs) dans le style DA 40/53,
#  avec des boutons d'accès rapide par profil sur mobile et tablette.
# Le script commun (da40.js) remplit #espList et pilote le curseur : on lui laisse des éléments inertes et masqués
# (#espList dans un <template>, #ppl, #pplOut, #fit, #cbSum) pour que le formulaire de devis reste branché.
import re, html
import chrome_da40 as K

B = K.B
esc = lambda s: html.escape(s or '', quote=True)
IM = K.img_url
ARR = '<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg>'

# ------------------------------------------------------------------ location de salles
# capacités, descriptions et matériel : ceux de la DA 40 (script_da40.js) ; « En U » de la Marinier : DA 46
CFG = [('theatre', 'Théâtre', 'l-theatre'), ('classe', 'Classe', 'l-classe'), ('u', 'En U', 'l-u'),
       ('banquet', 'Banquet', 'l-banquet'), ('cocktail', 'Cocktail', 'l-cocktail')]
ROOMS = [
    dict(id='espace', name='Espace Bordeaux', m2='385', mod=True, soon=True, img='c_salle_03_salle', h=1067,
         alt='Une grande salle lumineuse au carrelage clair, en attendant la photo de l’Espace Bordeaux',
         cap=dict(theatre=250, classe=120, banquet=200, cocktail=250),
         desc='Le plus grand espace de Planète Bordeaux : 385 m² d’un seul tenant, que l’on cloisonne à la demande. Pour les assemblées générales, les salons de vignerons et les grandes réceptions.',
         mat=[('i-sound', 'Sonorisation'), ('i-wifi', 'Wi-Fi fibre'), ('i-access', 'Accès de plain-pied')]),
    dict(id='merlot', name='Merlot', m2='217', img='c_salle_04_salle', h=1067,
         alt='La salle Merlot vue depuis le fond, ses baies vitrées et son carrelage clair',
         cap=dict(theatre=100, classe=50, banquet=80, cocktail=100),
         desc='Lumineuse, ouverte sur les vignes par de grandes baies, avec son local traiteur et sa terrasse. La salle des repas d’entreprise et des réceptions qui débordent dehors.',
         mat=[('i-proj', 'Vidéoprojecteur'), ('i-sound', 'Sonorisation'), ('i-kitchen', 'Local traiteur'), ('i-sun', 'Terrasse'), ('i-wifi', 'Wi-Fi fibre')]),
    dict(id='sauvignon', name='Sauvignon', m2='92', soon=True, img='c_salle_02_salle', h=1067, pos='20% 50%',
         alt='Une salle lumineuse aux baies vitrées, en attendant la photo de la salle Sauvignon',
         cap=dict(theatre=80, classe=40, banquet=60, cocktail=80),
         desc='Une salle à taille humaine pour une journée de séminaire, avec la lumière du jour et un accès direct au parking.',
         mat=[('i-proj', 'Écran mural'), ('i-wifi', 'Wi-Fi fibre'), ('i-board', 'Paperboards')]),
    dict(id='cabernet', name='Cabernet', m2='76', img='c_salle_01_salle', h=1067,
         alt='La salle Cabernet installée en rangées de chaises face à l’écran',
         cap=dict(theatre=60, classe=30, banquet=40, cocktail=60),
         desc='Rangées de chaises face à l’écran, parquet et grandes fenêtres : la salle des formations, des comités et des conférences de presse.',
         mat=[('i-proj', 'Vidéoprojecteur'), ('i-wifi', 'Wi-Fi fibre')]),
    dict(id='marinier', name='Marinier', m2='76', img='c_salle_05_salle', h=1067,
         alt='La salle Marinier et ses grandes tables de travail',
         cap=dict(theatre=60, classe=30, u=40, banquet=40, cocktail=60),
         desc='Grandes tables de travail et beaucoup de lumière : idéale pour un atelier, un jury ou une commission en parallèle d’une plénière.',
         mat=[('i-proj', 'Vidéoprojecteur'), ('i-board', 'Paperboards')]),
    dict(id='degustation', name='Salle de dégustation', m2='120', img='c_salle_salle_degustation', h=1200,
         alt='La salle de dégustation et ses postes alignés',
         cap=dict(classe=40, cocktail=50),
         desc='Quarante postes de dégustation, avec éviers et lumière neutre, au cœur de la Cave. Pour un atelier commenté, un jury de concours ou une formation à la dégustation.',
         mat=[('i-glass', '40 postes équipés'), ('i-proj', 'Écran')]),
]

def _room(r):
    rows = []
    for k, lab, ic in CFG:
        n = r['cap'].get(k)
        if not n: continue
        if r['id'] == 'degustation' and k == 'classe': lab, ic = 'Postes de dégustation', 'l-degust'
        rows.append('<tr><th scope="row"><span class="lay"><svg aria-hidden="true"><use href="#%s"/></svg>%s</span></th><td><b class="tab">%d</b></td></tr>' % (ic, lab, n))
    pos = ' style="object-position:%s"' % r['pos'] if r.get('pos') else ''
    soon = '<span class="soon">Photo à venir</span>' if r.get('soon') else ''
    mat = ''.join('<span><svg class="ico" aria-hidden="true"><use href="#%s"/></svg>%s</span>' % m for m in r['mat'])
    nom = 'de dégustation' if r['id'] == 'degustation' else r['name']
    return f'''
   <article class="r53{' r53-xl' if r['id'] == 'espace' else ''}" id="esp-{r['id']}" aria-labelledby="rt-{r['id']}">
    <div class="ph"><img src="{IM(r['img'])}" alt="{esc(r['alt'])}" width="1600" height="{r['h']}" loading="lazy"{pos}>{soon}</div>
    <div class="tx">
     <h3 id="rt-{r['id']}">{r['name']} <small class="tab">{r['m2']}&nbsp;m²{' · modulable' if r.get('mod') else ''}</small></h3>
     <p class="desc">{r['desc']}</p>
     <table class="cfg"><caption>Capacités selon la configuration</caption><thead class="sr"><tr><th scope="col">Configuration</th><th scope="col">Personnes</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
     <div class="mat" aria-label="Matériel disponible">{mat}</div>
     <div class="btns"><a class="btn line" href="#devis" data-salle="{r['id']}">Demander la salle {nom}</a></div>
    </div>
   </article>'''

def espaces():
    nav = ''.join('<a href="#esp-%s">%s</a>' % (r['id'], r['name']) for r in ROOMS)
    return f'''
 <section class="esp esp53" id="espaces" aria-labelledby="espT">
  <div class="wrap">
   <div class="sh"><h2 class="t2" id="espT">Les espaces, un par un</h2></div>
   <nav class="r53-nav" aria-label="Les espaces">{nav}</nav>
   <div class="r53-g">{''.join(_room(r) for r in ROOMS)}
   <aside class="r53 help" aria-labelledby="rt-help">
    <div class="tx">
     <h3 id="rt-help">Pas sûr de l’espace&nbsp;?</h3>
     <p class="desc">Dites-nous combien vous serez et ce que vous préparez&nbsp;: l’équipe vous conseille, et vous pouvez visiter les salles sur rendez-vous, du lundi au vendredi.</p>
     <div class="btns"><a class="btn red" href="#devis">Demander conseil {ARR}</a><a class="btn line" href="tel:+33557971920"><svg class="ico" aria-hidden="true"><use href="#i-phone"/></svg>05 57 97 19 20</a></div>
    </div>
   </aside>
   </div>
  </div>
  <div class="r53-js" hidden><template id="espList"></template><input type="range" id="ppl" min="10" max="250" step="5" value="40" tabindex="-1" aria-hidden="true"><output id="pplOut">40</output><ul id="fit"></ul><p id="cbSum"></p></div>
 </section>
'''

def salles(main):
    # hero : ids d'images lus par le script (le curseur n'existe plus) retirés
    main = main.replace(' id="im-merlot"', '').replace(' id="im-degust"', '')
    # chiffres clés sur fond gris clair, puis les deux boutons d'action
    main = re.sub(r'(<div class="chips4">.*?</div></div>)',
                  lambda m: '<div class="s53-key">' + m.group(1) + '<div class="btns"><a class="btn red" href="#devis">Demander un devis ' + ARR +
                  '</a><a class="btn line" href="#espaces">Voir les espaces</a></div></div>', main, count=1, flags=re.S)
    # « Vous serez combien ? » et la liste des espaces DA 40 -> grille compacte
    main = re.sub(r'\n <section class="combien".*?</section>\n\n <section class="esp" id="espaces".*?</section>\n', espaces(), main, count=1, flags=re.S)
    # pas de beige : le Syndicat passe au bordeaux
    main = main.replace('--c:var(--beige)', '--c:var(--sup)')
    return main

# ------------------------------------------------------------------ vous êtes… ?
# liens et sous-titres : DA 46 (pages /vous-etes), complétés par ceux de la DA 40 (PF_LINKS)
PROF = [
    ('particulier', 'var(--rouge)', 'c_cave_08_cave', 'Le caveau de dégustation de la Cave, avec ses barriques blanches', [
        ('Venir à la Cave', 'Dégustation gratuite, prix producteur', '/la-cave-des-bordeaux'),
        ('Ateliers et dégustations', '8 € par personne, offerts dès 150 € d’achat', '/actualites'),
        ('Louer une salle pour une fête de famille', 'Jusqu’à 250 personnes', '/location-de-salles'),
        ('L’agenda de la maison', 'Ateliers, marchés, portes ouvertes', '/agenda'),
        ('Accords mets et vins', '', '/accords-mets-vins'),
        ('Nos vies de vignerons', '', '/vies-vignerons'),
        ('Les mots du vin', '', '/lexique-mots-vin')]),
    ('professionnel', 'var(--rose)', 'c_salle_03_salle', 'La salle Merlot, vaste et lumineuse, ouverte sur les vignes par de grandes baies', [
        ('Organiser un séminaire', '', '/location-de-salles'),
        ('Demander un devis de salle', '', '/location-de-salles#devis'),
        ('Accès et parking', '', '/#venir'),
        ('Les appellations et leurs couleurs', 'Bordeaux, Bordeaux Supérieur, Crémant', '/syndicat/nos-appellations'),
        ('Contacter la promotion', 'Presse, œnotourisme, salons', '/contact'),
        ('Actualités', '', '/actualites'),
        ('Nos partenaires', '', '/syndicat/partenaires')]),
    ('producteur', 'var(--sup)', 'c_vignoble_recolte_main_12_favoreat', 'Deux mains déposent des grappes de raisin noir dans une caisse de vendange', [
        ('Espace adhérent', '', '/pro'),
        ('Services du Syndicat', 'Habilitations, juridique, formations', '/pro/syndicat/services/les-services'),
        ('Délégués de secteur', '', '/pro/syndicat/delegues-cantonaux'),
        ('Commander ses capsules', 'Toutes AOP, n° d’accises obligatoire', '/pro/services/service-capsules'),
        ('Mettre son vin à la Cave', 'Dépôt-vente, 36 bouteilles minimum', '/la-cave-des-bordeaux'),
        ('L’Info des Bordeaux 2026', '', '/pro/actus/bordeaux-info/linfo-des-bordeaux-2026'),
        ('Règlements et formulaires', '', '/pro/services/reglement-et-formulaires/reglement-et-formulaires')]),
]

def vous(main):
    pf = {k: (t, d, s) for k, _c, t, d, s in K.PROFILS[K.FR]}
    quick, cols = [], []
    for k, c, im, alt, links in PROF:
        t, d, s = pf[k]
        quick.append('<a href="#%s" style="--c:%s"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg><span><b>%s</b><span>%s</span></span>%s</a>'
                     % (k, c, esc(t), esc(s), '<svg class="ico" aria-hidden="true"><use href="#i-down"/></svg>'))
        li = ''.join('<li><a href="%s%s"><span>%s%s</span>%s</a></li>' % (B, h, esc(l), '<small>%s</small>' % esc(sub) if sub else '', ARR)
                     for l, sub, h in links)
        cols.append(f'''
   <section class="v53-p" id="{k}" aria-labelledby="vp-{k}" style="--c:{c}">
    <div class="ph"><img src="{IM(im)}" alt="{esc(alt)}" width="1600" height="1067" loading="lazy"></div>
    <div class="tx"><h2 id="vp-{k}"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>{esc(t)}</h2><p>{esc(d)}</p><ul>{li}</ul></div>
   </section>''')
    m = re.search(r'\n <section class="art-h vous-h".*?</section>', main, re.S)
    hero = m.group(0) if m else ''
    return hero + f'''
 <nav class="v53-q" aria-label="Accès rapide par profil"><div class="wrap"><div class="v53-qg">{''.join(quick)}</div></div></nav>
 <section class="v53" aria-label="Les liens utiles de chaque profil"><div class="wrap">
  <div class="v53-g">{''.join(cols)}
  </div>
  <div class="v53-help"><p><b>Vous ne trouvez pas&nbsp;?</b> <span>L’accueil vous oriente du lundi au vendredi.</span></p><a class="btn line" href="tel:+33557971920"><svg class="ico" aria-hidden="true"><use href="#i-phone"/></svg>05 57 97 19 20</a></div>
 </div></section>'''

# ------------------------------------------------------------------ version anglaise
# La page anglaise est la traduction du HTML français par le dictionnaire commun (traductions_en/en.json, D_EN de
# build_da40). Les textes nouveaux de ces deux pages n'y sont pas : on ajoute leur traduction au dictionnaire chargé
# (en mémoire seulement, sans toucher aux clés existantes).
EN = [  # (français, anglais) : phrases entières d'abord, puis libellés
    ('Le plus grand espace de Planète Bordeaux : 385 m² d’un seul tenant, que l’on cloisonne à la demande. Pour les assemblées générales, les salons de vignerons et les grandes réceptions.',
     'The largest space at Planète Bordeaux: 385 m² in one piece, which can be partitioned on request. For general meetings, winegrowers’ fairs and large receptions.'),
    ('Lumineuse, ouverte sur les vignes par de grandes baies, avec son local traiteur et sa terrasse. La salle des repas d’entreprise et des réceptions qui débordent dehors.',
     'Bright and open onto the vines through large picture windows, with its catering kitchen and terrace. The room for company meals and receptions that spill outdoors.'),
    ('Une salle à taille humaine pour une journée de séminaire, avec la lumière du jour et un accès direct au parking.',
     'A human-sized room for a day-long seminar, with daylight and direct access to the car park.'),
    ('Rangées de chaises face à l’écran, parquet et grandes fenêtres : la salle des formations, des comités et des conférences de presse.',
     'Rows of chairs facing the screen, parquet floor and large windows: the room for training sessions, committees and press conferences.'),
    ('Grandes tables de travail et beaucoup de lumière : idéale pour un atelier, un jury ou une commission en parallèle d’une plénière.',
     'Large work tables and plenty of light: ideal for a workshop, a jury or a committee alongside a plenary session.'),
    ('Quarante postes de dégustation, avec éviers et lumière neutre, au cœur de la Cave. Pour un atelier commenté, un jury de concours ou une formation à la dégustation.',
     'Forty tasting stations, with sinks and neutral lighting, at the heart of the Cave. For a guided workshop, a competition jury or a tasting course.'),
    ('Une grande salle lumineuse au carrelage clair, en attendant la photo de l’Espace Bordeaux', 'A large, bright room with a pale tiled floor, until the photo of the Espace Bordeaux is ready'),
    ('Une salle lumineuse aux baies vitrées, en attendant la photo de la salle Sauvignon', 'A bright room with picture windows, until the photo of the Sauvignon room is ready'),
    ('Demander la salle Espace Bordeaux', 'Request the Espace Bordeaux'), ('Demander la salle de dégustation', 'Request the tasting room'),
    ('Accès rapide par profil', 'Quick access by profile'), ('Les liens utiles de chaque profil', 'Useful links for each profile'),
    ('Matériel disponible', 'Equipment available'), ('Accès de plain-pied', 'Step-free access'), ('Postes de dégustation', 'Tasting stations'),
    ('40 postes équipés', '40 equipped stations'), ('Salle de dégustation', 'Tasting room'), ('Demander conseil', 'Ask for advice'),
    ('Vidéoprojecteur', 'Video projector'), ('Sonorisation', 'Sound system'), ('Wi-Fi fibre', 'Fibre Wi-Fi'), ('Écran mural', 'Wall screen'),
    ('Écran', 'Screen'), ('En U', 'U-shape'), ('modulable', 'modular'), ('Les espaces', 'The spaces'), ('Photo à venir', 'Photo coming soon'),
    ('<b>Vous ne trouvez pas ?</b> <span>L’accueil vous oriente du lundi au vendredi.</span>', '<b>Can’t find what you need?</b> <span>Reception will guide you from Monday to Friday.</span>'),
]
# le dictionnaire commun traduit « Classe » par « Classy » : pour une disposition de salle, c'est « Classroom »
FORCE = [('Classe', 'Classroom')]
def _en(t):
    for fr, en in EN:
        if t == fr: return en
    for k in ('Merlot', 'Sauvignon', 'Cabernet', 'Marinier'):
        if t == 'Demander la salle ' + k: return 'Request the %s room' % k
    out = t
    for fr, en in sorted(EN, key=lambda x: -len(x[0])):
        out = out.replace(fr, en)
    return out

def _inscrire_en(main):
    import sys
    D = getattr(sys.modules.get('__main__'), 'D_EN', None)
    if not isinstance(D, dict): return
    import traduction_en as T
    manque = {}
    T.traduire_html(main, D, manque)
    for k, t in manque.items():
        en = _en(t)
        if en != t: D.setdefault(k, en)
    for fr, en in FORCE: D[T.cle(T.norm(fr))] = en

def apres_da(path, main, lang='fr'):
    if path == '/location-de-salles':
        main = salles(main)
        # le curseur « combien serez-vous ? » n'existe plus : le chapô renvoie aux espaces
        main = main.replace('dites-nous combien vous serez, on vous montre la bonne salle et on vous envoie un devis.', 'choisissez votre espace, on vous envoie un devis.')
    elif path == '/vous-etes': main = vous(main)
    else: return main
    _inscrire_en(main)
    return main
