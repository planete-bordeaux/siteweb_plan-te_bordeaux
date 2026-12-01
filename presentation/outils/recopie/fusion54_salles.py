# DA 54 · page /location-de-salles selon les corrections d'Annabelle du 1er décembre 2026
# (« Correction sur DA54_Au 30112026.pdf »), dans l'ordre qu'elle a dessiné :
#   hero « Louer une salle chez Planète Bordeaux » ; titre « Six espaces pour recevoir… » avec « Dès 300 € / journée » ;
#   le matériel juste sous le titre ; les six salles en portrait, 2 lignes de 3 (photo, nom, m² et modulable, une phrase,
#   le reste dans « En savoir plus ↓ » : capacités et étiquettes contour noir) ; un bandeau fin rouge pour la Cave ;
#   la demande de renseignement (sans durée, type d'événement et profil revus, bouton « Télécharger le flyer »).
# Textes des salles : ceux d'Annabelle. Capacités : celles déjà publiées dans la DA (fusion53_salles.ROOMS).
import re, html
from bs4 import BeautifulSoup
import chrome_da40 as K
import fusion53_salles as S53

B = K.B
esc = lambda s: html.escape(s or '', quote=True)
IM = K.img_url
ARR = '<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg>'
CAP = {r['id']: r['cap'] for r in S53.ROOMS}
MAIL = 'accueil@planete-bordeaux.pro'

SALLES = [   # id, nom, m², modulable, phrase, étiquettes, photo (None : photo à venir), alt
    ('espace', 'Espace Bordeaux', '385', True,
     'Le plus grand espace de Planète Bordeaux : 385 m² d’un seul tenant, que l’on cloisonne à la demande. Pour les assemblées générales, les salons de vignerons et les grandes réceptions.',
     ['Accès de plain-pied', 'Accès terrasse', 'Local traiteur', 'Terrasse'], None, ''),
    ('merlot', 'Merlot', '217', True,
     'Lumineuse, ouverte sur l’extérieur, avec son local traiteur et sa terrasse. La salle des repas d’entreprise et des réceptions qui débordent dehors.',
     ['Accès de plain-pied', 'Accès terrasse', 'Local traiteur', 'Terrasse', 'Modulable avec Sauvignon'], 'c_salle_03_salle',
     'La salle Merlot, ses baies vitrées ouvertes sur les vignes et son carrelage clair'),
    ('sauvignon', 'Sauvignon', '92', True,
     'Une salle à taille humaine pour une journée de réunion ou de formation, avec la lumière du jour. Entre la salle Cabernet et la salle Merlot.',
     ['Accès de plain-pied', 'Modulable avec Cabernet et Merlot'], None, ''),
    ('cabernet', 'Cabernet', '76', True,
     'Une salle à taille humaine pour une journée de réunion ou de formation, avec la lumière du jour. Collée à la salle Sauvignon.',
     ['Accès de plain-pied', 'Modulable avec Sauvignon'], 'c_salle_01_salle', 'La salle Cabernet installée en rangées de chaises face à l’écran'),
    ('marinier', 'Louis Marinier', '76', False,
     'Pour les grandes réunions de travail, de 40 à 60 places assises.',
     ['À l’étage'], 'c_salle_05_salle', 'La salle Louis Marinier et ses grandes tables de travail'),
    ('degustation', 'Salle de dégustation', '120', False,
     'Quarante postes de dégustation, avec éviers et lumière neutre, au cœur de Planète Bordeaux. Pour un atelier commenté, un jury de concours ou une formation à la dégustation.',
     ['40 postes équipés', 'Accès de plain-pied'], 'c_salle_salle_degustation', 'La salle de dégustation et ses postes alignés'),
]
TOUS = ['Sonorisation', 'Accès Wi-Fi', 'Vidéoprojecteur', 'Paperboards', 'Micro']
CFG = [('theatre', 'Théâtre'), ('classe', 'Classe'), ('u', 'En U'), ('banquet', 'Banquet'), ('cocktail', 'Cocktail')]

def _carte(sid, nom, m2, mod, phrase, tags, img, alt):
    cap = CAP.get(sid, {})
    rows = ''.join('<tr><th scope="row">%s</th><td>%d</td></tr>' % ('Postes de dégustation' if (sid == 'degustation' and k == 'classe') else lab, cap[k])
                   for k, lab in CFG if cap.get(k))
    ph = ('<img src="%s" alt="%s" loading="lazy">' % (IM(img), esc(alt))) if img else \
         '<span class="sa54-soon"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg>Photo à venir</span>'
    et = ''.join('<li>%s</li>' % esc(t) for t in tags)
    return f'''
   <article class="sa54-c" id="esp-{sid}" aria-labelledby="sa54-{sid}">
    <div class="ph">{ph}</div>
    <h3 id="sa54-{sid}">{esc(nom)}</h3>
    <p class="m2">{m2}&nbsp;m²{' · modulable' if mod else ''}</p>
    <p class="tx">{esc(phrase)}</p>
    <details class="sa54-d"><summary>En savoir plus <span aria-hidden="true">↓</span></summary>
     <table><caption>Capacités selon la configuration</caption><thead><tr><th scope="col">Configuration</th><th scope="col">Personnes</th></tr></thead><tbody>{rows}</tbody></table>
     <ul class="sa54-t" aria-label="Équipements">{et}</ul>
     <a class="lk54" href="#devis" data-salle="{sid}">Demander cette salle {ARR}</a>
    </details>
   </article>'''

def _intro():
    return f'''
 <section class="sa54-in" aria-labelledby="h1s"><div class="wrap sa54-ig">
  <div><nav aria-label="Fil d’Ariane" class="crumb"><a href="{B}/">Accueil</a><span aria-hidden="true">/</span><span>Location de salles</span></nav>
   <h1 class="t1" id="h1s">Six espaces pour <span class="edo rv">recevoir</span> jusqu’à 250 personnes</h1>
   <p class="lead">Une assemblée de 200 vignerons, un séminaire de 15, un repas d’entreprise sur la terrasse&nbsp;: choisissez votre espace, l’équipe répond à votre demande.</p></div>
  <p class="sa54-px"><span>Dès</span><b>300&nbsp;€</b><span>/ journée</span></p>
 </div></section>'''

def _equip(eq):
    """Le matériel (bloc existant), avec ce qui est disponible dans toutes les salles."""
    s = BeautifulSoup(eq, 'html.parser')
    sec = s.find('section')
    sec['class'] = ['equip', 'sa54-eq']
    g = sec.select_one('.eq-g')
    if g:
        g.insert_after(BeautifulSoup('<p class="sa54-all"><b>Dans toutes les salles</b>%s</p>' % ''.join('<span>%s</span>' % esc(t) for t in TOUS), 'html.parser'))
    return str(sec)

def _bandeau():
    return f'''
 <section class="sa54-cave" aria-label="La Cave des Bordeaux"><div class="wrap sa54-cg">
  <p>La Cave des Bordeaux est à votre disposition pour les vins de vos événements.</p>
  <p class="btns"><a class="btn white" href="{B}/la-cave-des-bordeaux">En savoir plus sur la Cave {ARR}</a><a class="btn wline" href="mailto:{MAIL}">Contacter la Cave</a></p>
 </div></section>'''

def _devis(dv):
    s = BeautifulSoup(dv, 'html.parser')
    t = s.select_one('#dvT')
    if t:
        t.clear(); t.append(BeautifulSoup('Demande de <span class="edo rv">renseignement</span>', 'html.parser'))
    sel = s.select_one('#fType')
    if sel:
        sel.clear()
        sel.append(BeautifulSoup('<option value="">Choisir…</option>' + ''.join('<option>%s</option>' % o for o in
                   ('Réunion d’équipe', 'Conférence', 'Séminaire', 'Cocktail', 'Autre')), 'html.parser'))
    # « Durée » retirée ; à sa place, le profil (le script commun lit le groupe de boutons « dur » : on garde ce nom)
    fs = s.select_one('fieldset.fl')
    if fs:
        fs.replace_with(BeautifulSoup('<fieldset class="fl"><legend>Vous êtes</legend><div class="radios">' + ''.join(
            '<label><input type="radio" name="dur" value="%s"%s><span>%s</span></label>' % (v, ' checked' if i == 0 else '', v)
            for i, v in enumerate(('Particulier', 'Entreprise', 'Professionnel du vin'))) + '</div></fieldset>', 'html.parser'))
    o = s.select_one('#fSalle option[value="marinier"]')
    if o: o.string = 'Louis Marinier'
    b = s.select_one('#quote .btns')
    if b:
        b.append(BeautifulSoup('<a class="btn sa54-fl" href="#devis" aria-disabled="true" title="Flyer à transmettre par Planète Bordeaux">Télécharger le flyer '
                               '<svg class="ico" aria-hidden="true"><use href="#i-down"/></svg></a>', 'html.parser'))
    return str(s)

def salles(main):
    hero = re.search(r'<section[^>]*class="s-hero"[^>]*>.*?</section>', main, re.S)
    eq = re.search(r'<section[^>]*class="equip"[^>]*>.*?</section>', main, re.S)
    dv = re.search(r'<section[^>]*id="devis"[^>]*>.*?</section>', main, re.S)
    if not (hero and eq and dv): return main
    h = BeautifulSoup(hero.group(0), 'html.parser')
    for x in h.select('.s-intro'): x.decompose()
    c = h.select_one('.carts')
    if c:
        c.clear(); c.append(BeautifulSoup('<span>Louer une salle</span><span>chez <span class="edo">Planète Bordeaux</span></span>', 'html.parser'))
    cartes = ''.join(_carte(*x) for x in SALLES)
    esp = f'''
 <section class="sa54" id="espaces" aria-label="Les six salles"><div class="wrap"><div class="sa54-g">{cartes}
 </div></div></section>'''
    rest = main[:hero.start()]
    out = rest + str(h) + _intro() + _equip(eq.group(0)) + esp + _bandeau() + _devis(dv.group(0)) + main[dv.end():]
    import fusion54_en; fusion54_en.inscrire(out, EN)
    return out

EN = [
    ('Louer une salle', 'Hire a room'), ('Six espaces pour', 'Six spaces to'), ('jusqu’à 250 personnes', 'up to 250 guests'),
    ('Dès', 'From'), ('/ journée', '/ day'), ('Photo à venir', 'Photo coming soon'), ('En savoir plus', 'Find out more'),
    ('Capacités selon la configuration', 'Capacity by layout'), ('Configuration', 'Layout'), ('Personnes', 'Guests'),
    ('Équipements', 'Facilities'), ('Demander cette salle', 'Request this room'), ('Dans toutes les salles', 'In every room'),
    ('Les six salles', 'The six rooms'), ('Accès de plain-pied', 'Step-free access'), ('Accès terrasse', 'Terrace access'),
    ('Local traiteur', 'Catering kitchen'), ('Terrasse', 'Terrace'), ('Modulable avec Sauvignon', 'Can be combined with Sauvignon'),
    ('Modulable avec Cabernet et Merlot', 'Can be combined with Cabernet and Merlot'), ('À l’étage', 'Upstairs'),
    ('40 postes équipés', '40 equipped stations'), ('Sonorisation', 'Sound system'), ('Accès Wi-Fi', 'Wi-Fi access'),
    ('Vidéoprojecteur', 'Video projector'), ('Paperboards', 'Flip charts'), ('Micro', 'Microphone'), ('Postes de dégustation', 'Tasting stations'),
    ('Théâtre', 'Theatre'), ('Classe', 'Classroom'), ('En U', 'U-shape'), ('Banquet', 'Banquet'), ('Cocktail', 'Cocktail'),
    ('La Cave des Bordeaux est à votre disposition pour les vins de vos événements.', 'La Cave des Bordeaux can supply the wines for your events.'),
    ('En savoir plus sur la Cave', 'More about the Cave'), ('Contacter la Cave', 'Contact the Cave'), ('Vous êtes', 'You are'),
    ('Particulier', 'An individual'), ('Entreprise', 'A company'), ('Professionnel du vin', 'A wine professional'),
    ('Réunion d’équipe', 'Team meeting'), ('Conférence', 'Conference'), ('Séminaire', 'Seminar'), ('Autre', 'Other'),
    ('Télécharger le flyer', 'Download the flyer'), ('Flyer à transmettre par Planète Bordeaux', 'Flyer to be supplied by Planète Bordeaux'),
    ('Demande de <span class="edo rv">renseignement</span>', 'Make an <span class="edo rv">enquiry</span>'),
    ('<span>Louer une salle</span><span>chez <span class="edo">Planète Bordeaux</span></span>', '<span>Hire a room</span><span>at <span class="edo">Planète Bordeaux</span></span>'),
    ('chez <span class="edo">Planète Bordeaux</span>', 'at <span class="edo">Planète Bordeaux</span>'),
    ('Le plus grand espace de Planète Bordeaux : 385 m² d’un seul tenant, que l’on cloisonne à la demande. Pour les assemblées générales, les salons de vignerons et les grandes réceptions.',
     'The largest space at Planète Bordeaux: 385 m² in one piece, which can be partitioned on request. For general meetings, winegrowers’ fairs and large receptions.'),
    ('Lumineuse, ouverte sur l’extérieur, avec son local traiteur et sa terrasse. La salle des repas d’entreprise et des réceptions qui débordent dehors.',
     'Bright and open to the outside, with its catering kitchen and terrace. The room for company meals and receptions that spill outdoors.'),
    ('Une salle à taille humaine pour une journée de réunion ou de formation, avec la lumière du jour. Entre la salle Cabernet et la salle Merlot.',
     'A human-sized room for a day of meetings or training, with daylight. Between the Cabernet and Merlot rooms.'),
    ('Une salle à taille humaine pour une journée de réunion ou de formation, avec la lumière du jour. Collée à la salle Sauvignon.',
     'A human-sized room for a day of meetings or training, with daylight. Next to the Sauvignon room.'),
    ('Pour les grandes réunions de travail, de 40 à 60 places assises.', 'For large working meetings, seating 40 to 60.'),
    ('Quarante postes de dégustation, avec éviers et lumière neutre, au cœur de Planète Bordeaux. Pour un atelier commenté, un jury de concours ou une formation à la dégustation.',
     'Forty tasting stations, with sinks and neutral lighting, at the heart of Planète Bordeaux. For a guided workshop, a competition jury or a tasting course.'),
    ('La salle Merlot, ses baies vitrées ouvertes sur les vignes et son carrelage clair', 'The Merlot room, its picture windows open onto the vines and its pale tiled floor'),
    ('La salle Louis Marinier et ses grandes tables de travail', 'The Louis Marinier room and its large work tables'),
]
