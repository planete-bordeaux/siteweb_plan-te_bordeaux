# DA 54 · page « La Confrérie » (/la-confrerie), demandée par la cliente : « Créer la page. Inspiration pour la
# composition à raccourcir de moitié et à adapter à la charte du site : La Confrérie des Chevaliers du Tastevin ».
# Composition reprise de leur page de présentation (en-tête avec l'année de création · histoire et chiffres clés ·
# Grand Conseil et fonctionnement · lieu · chapitres · esprit et intronisation · événement), raccourcie de moitié :
#   en-tête · histoire et chiffres clés (avec le lieu) · rôle et missions · chapitres et intronisations · rejoindre / 30 ans.
# Aucun texte inventé : chaque fait vient de nos sources (voir les commentaires « src » de chaque bloc).
#   PDF  = ressources-client/Données/Confrérie des BBS.pdf (pages 1 à 3 ; la page 4, nominative, n'est pas utilisée)
#   SV   = site pro, /pro/syndicat/services/les-services (bloc « Confrérie »)
#   A30  = article /30-ans-de-lordre-des-vignerons-des-bordeaux-et-bordeaux-superieur (site actuel)
#   L18, L23, L24, L26a, L26b, L26c = L'Info des Bordeaux : /pro/lettre-information-pro-32-2018, /pro/lettre-dinformation-pro-21-2023,
#        /pro/lettre-dinformation-pro-17-2024, /pro/newsletter/lettre-dinformation-pro-21-2026, -23-2026, -26-2026
#   C1001 = /actualites/cave-1001-chateaux, page du site actuel titrée « La Cave des Bordeaux »
# Photos : celles de la Confrérie (© Christophe Gaye) ; aucune où l'on trinque ou avec un verre servi (loi Evin).
import html
import chrome_da40 as K

B = K.B
esc = lambda s: html.escape(s or '', quote=True)
IM = K.img_url
ARR = '<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg>'
ART30 = '/30-ans-de-lordre-des-vignerons-des-bordeaux-et-bordeaux-superieur'
MAIL = 'confrerie@planete-bordeaux.fr'

def _cr(k):
    return '© Christophe Gaye' if 'gaye' in k else ''

def _ph(k, alt, w, h, pos='50% 50%', cls=''):
    return '<figure class="cf54-ph %s"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy" style="object-position:%s">%s</figure>' % (
        cls, IM(k), esc(alt), w, h, pos, ('<figcaption class="cr">%s</figcaption>' % esc(_cr(k))) if _cr(k) else '')

def page_confrerie():
    # en-tête — src : PDF p.2 (création 1996, émanation du Syndicat) · SV (défense, promotion, transmission)
    head = '''<section class="art-h ls53-h cf54-h"><div class="wrap"><div class="in"><nav class="crumb" aria-label="Fil d’Ariane"><a href="%(B)s/">Accueil</a><span aria-hidden="true">/</span><a href="%(B)s/le-syndicat">Le Syndicat</a><span aria-hidden="true">/</span><span>La Confrérie</span></nav>
<h1>La <span class="edo rv">Confrérie</span></h1>
<p class="chapo">L’Ordre des Vignerons des Bordeaux et Bordeaux Supérieur est la confrérie du Syndicat des Bordeaux. Depuis 1996, elle défend et promeut les appellations et transmet leurs traditions.</p>
<div class="btns"><a class="btn red" href="%(B)s%(A)s">Lire l’article des 30 ans %(ARR)s</a><a class="btn line" href="#cf54-rejoindre">Contacter la confrérie</a></div></div></div></section>''' % dict(B=B, A=ART30, ARR=ARR)

    # 1 · histoire et chiffres clés — src : PDF p.1 (adresse), p.2 (création, membres, financement), p.3 (Conseil privé,
    #     chapitre local tous les deux ans) · A30 / L26c (30 ans fêtés le 20 juin 2026)
    kpi = [('1996', 'Création de l’Ordre'), ('30 ans', 'Fêtés le 20 juin 2026 à Planète Bordeaux'),
           ('2', 'Membres au Conseil privé du Grand Conseil du Vin de Bordeaux'), ('2 ans', 'Entre deux chapitres locaux')]
    hist = '''<section class="sec cf54-hi" aria-labelledby="cf54-hiT"><div class="wrap">
 <div class="cf54-g">
  <div class="cf54-tx">
   <p class="kick53">Histoire</p>
   <h2 class="t2" id="cf54-hiT">Née du <span class="edo53">Syndicat</span></h2>
   <p>Créée en 1996, la confrérie est une émanation du Syndicat viticole des AOC Bordeaux et Bordeaux Supérieur. Chacun de ses membres est ou a été viticulteur adhérent du Syndicat.</p>
   <p>Elle est financée à 90&nbsp;%% par une subvention annuelle du Syndicat. Le reste vient des chapitres d’intronisation organisés au fil de l’année et de la cotisation annuelle de chaque confrère.</p>
   <p class="cf54-adr"><b>Son adresse</b><span>Planète Bordeaux, 1 route de Pasquina, 33750 Beychac-et-Caillau</span></p>
  </div>
  %s
 </div>
 <ul class="cf54-k">%s</ul>
</div></section>''' % (_ph('c_confrerie_22_gaye', 'Les membres de l’Ordre, en robe et béret, devant l’entrée de Planète Bordeaux', 1600, 1067, '50% 60%'),
                       ''.join('<li><b>%s</b><span>%s</span></li>' % (esc(n), esc(t)) for n, t in kpi))

    # 2 · rôle et missions — src : PDF p.3 (Grand Conseil, Commanderies, Service Promotion, bandeau « Défense et
    #     Promotion des AOC ») · SV (transmission des traditions et des valeurs) · L24 (Japon, novembre 2024)
    mis = '''<section class="sec cf54-mi" aria-labelledby="cf54-miT"><div class="wrap">
 <div class="cf54-mh">
  <p class="kick53">Rôle et missions</p>
  <h2 class="t2" id="cf54-miT">Défendre et promouvoir <span class="edo53">les appellations</span></h2>
  <p>La confrérie assure la défense et la promotion des AOC Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux, ainsi que la transmission de leurs traditions et de leurs valeurs.</p>
 </div>
 <div class="cf54-cards">
  <article class="cf54-c c0"><h3>Au Grand Conseil du Vin de Bordeaux</h3>
   <p>L’Ordre est l’une des confréries bachiques bordelaises adhérant au Grand Conseil du Vin de Bordeaux. Deux de ses membres siègent à son Conseil privé.</p>
   <p>Il participe ainsi à son activité avec les Commanderies de Bordeaux dans le monde, et peut organiser avec l’une d’elles, après accord du Grand Conseil, des opérations de promotion.</p></article>
  <article class="cf54-c c1"><h3>Aux côtés du Syndicat</h3>
   <p>Le Syndicat la missionne en soutien de son service Promotion&nbsp;: chapitres lors d’opérations en France et à l’étranger, présence de confrères lors de dégustations promotionnelles.</p>
   <p>En 2024, elle a proposé aux vignerons un déplacement dans cinq villes du Japon pour y présenter une sélection de vingt vins de Bordeaux et Bordeaux Supérieur.</p></article>
 </div>
</div></section>'''

    # 3 · chapitres et intronisations — src : PDF p.3 (chapitre local tous les deux ans, Cave des 1001 Châteaux ;
    #     chapitre d'intronisation à la demande) · C1001 (la Cave des 1001 Châteaux est devenue La Cave des Bordeaux) ·
    #     L18 (1er sept. 2018, CV d'impétrant) · L23 (24 juin 2023) · L26a, L26c, A30 (20 juin 2026)
    dates = [('1er septembre 2018', 'Chapitre de la confrérie à Planète Bordeaux, en journée et en soirée.'),
             ('24 juin 2023', 'Chapitre festif à l’occasion de Bordeaux Fête le Vin, avec un dîner de gala au château Leroy Beauval.'),
             ('20 juin 2026', 'Les 30 ans de l’Ordre à Planète Bordeaux, avec des confréries amies, viticoles et gastronomiques. Deux vignerons ont rejoint l’Ordre et huit personnalités ont été mises à l’honneur.')]
    chap = '''<section class="sec cf54-ch" aria-labelledby="cf54-chT"><div class="wrap">
 <div class="cf54-g cf54-g-r">
  %s
  <div class="cf54-tx">
   <p class="kick53">Chapitres et intronisations</p>
   <h2 class="t2" id="cf54-chT">Honorer ceux qui font <span class="edo53">rayonner</span> les Bordeaux</h2>
   <p>Tous les deux ans, la confrérie organise son chapitre local, autour des vins des viticulteurs adhérents à la Cave des 1001 Châteaux, aujourd’hui La Cave des Bordeaux.</p>
   <p>À la demande d’un viticulteur, d’un négociant ou de toute autre structure, elle peut aussi organiser un chapitre d’intronisation pour honorer une ou plusieurs personnes. Pour mettre à l’honneur un ami ou un client, on soumet son CV d’impétrant à la confrérie.</p>
   <h3 class="cf54-st">Quelques chapitres</h3>
   <ol class="cf54-tl">%s</ol>
  </div>
 </div>
</div></section>''' % (_ph('c_confrerie_399_gaye', 'Le cortège de l’Ordre des Vignerons derrière sa bannière, sur les quais', 1600, 1067, '40% 50%'),
                       ''.join('<li><time>%s</time><p>%s</p></li>' % (d, esc(t)) for d, t in dates))

    # 4 · rejoindre l'Ordre, les 30 ans — src : L26c (« la confrérie recrute », vignerons jeunes et moins jeunes,
    #     fiers de leur métier, patrimoine, moments conviviaux entre collègues) · L23b (faire connaître l'appellation
    #     dans la France entière et dans le monde) · PDF p.1 et SV (e-mail, téléphone, horaires)
    rej = '''<section class="sec cf54-jo" id="cf54-rejoindre" aria-labelledby="cf54-joT"><div class="wrap">
 <div class="cf54-g">
  <div class="cf54-tx">
   <p class="kick53">Rejoindre l’Ordre</p>
   <h2 class="t2" id="cf54-joT">La confrérie <span class="edo rv">recrute</span></h2>
   <p>Elle s’adresse aux vignerons, jeunes et moins jeunes, fiers de leur métier, attachés au patrimoine du vignoble et aux moments partagés entre collègues, qui veulent faire connaître l’appellation en France et dans le monde.</p>
   <div class="cf54-ct">
    <p><b>Contacter la confrérie</b><span>Du lundi au vendredi, 9&nbsp;h–12&nbsp;h&nbsp;30 et 14&nbsp;h–17&nbsp;h</span></p>
    <ul><li><a href="mailto:%(M)s">%(M)s</a></li><li><a href="tel:+33557971920">05 57 97 19 20</a></li></ul>
   </div>
   <div class="cf54-30"><p><b>30 ans de l’Ordre</b>Le 20 juin 2026, l’Ordre a fêté ses 30 ans à Planète Bordeaux&nbsp;: journée médiévale ouverte à tous, intronisations et banquet anniversaire.</p>
    <a class="btn red" href="%(B)s%(A)s">Lire l’article des 30 ans %(ARR)s</a></div>
  </div>
  %(PH)s
 </div>
</div></section>''' % dict(M=MAIL, B=B, A=ART30, ARR=ARR,
                           PH=_ph('c_confrerie_1170_gaye', 'Une membre de l’Ordre en robe de cérémonie, béret et médaille', 1067, 1600, '50% 30%', 'cf54-ph-v'))
    return '\n'.join([head, hist, mis, chap, rej])

PAGES = {
    '/la-confrerie': ('La Confrérie – Planète Bordeaux',
                      'L’Ordre des Vignerons des Bordeaux et Bordeaux Supérieur, confrérie du Syndicat depuis 1996 : missions, chapitres, intronisations, 30 ans de l’Ordre.',
                      page_confrerie, 'tpl-da tpl-cf54'),
}

# ------------------------------------------------------------------ version anglaise (phrases entières, puis libellés)
EN = [
    ('La Confrérie – Planète Bordeaux', 'The Brotherhood – Planète Bordeaux'),
    ('L’Ordre des Vignerons des Bordeaux et Bordeaux Supérieur, confrérie du Syndicat depuis 1996 : missions, chapitres, intronisations, 30 ans de l’Ordre.',
     'The Ordre des Vignerons des Bordeaux et Bordeaux Supérieur, the Syndicate’s wine brotherhood since 1996: missions, chapters, inductions, the Order’s 30th anniversary.'),
    ('L’Ordre des Vignerons des Bordeaux et Bordeaux Supérieur est la confrérie du Syndicat des Bordeaux. Depuis 1996, elle défend et promeut les appellations et transmet leurs traditions.',
     'The Ordre des Vignerons des Bordeaux et Bordeaux Supérieur is the wine brotherhood of the Syndicat des Bordeaux. Since 1996, it has defended and promoted the appellations and passed on their traditions.'),
    ('Créée en 1996, la confrérie est une émanation du Syndicat viticole des AOC Bordeaux et Bordeaux Supérieur. Chacun de ses membres est ou a été viticulteur adhérent du Syndicat.',
     'Founded in 1996, the brotherhood is an offshoot of the Syndicat viticole des AOC Bordeaux et Bordeaux Supérieur. Each of its members is or has been a winegrower and member of the Syndicate.'),
    ('Elle est financée à 90 % par une subvention annuelle du Syndicat. Le reste vient des chapitres d’intronisation organisés au fil de l’année et de la cotisation annuelle de chaque confrère.',
     'It is 90% funded by an annual grant from the Syndicate. The rest comes from the induction chapters held throughout the year and from each member’s annual subscription.'),
    ('La confrérie assure la défense et la promotion des AOC Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux, ainsi que la transmission de leurs traditions et de leurs valeurs.',
     'The brotherhood defends and promotes the Bordeaux, Bordeaux Supérieur and Crémant de Bordeaux appellations, and passes on their traditions and values.'),
    ('L’Ordre est l’une des confréries bachiques bordelaises adhérant au Grand Conseil du Vin de Bordeaux. Deux de ses membres siègent à son Conseil privé.',
     'The Order is one of the Bordeaux wine brotherhoods belonging to the Grand Conseil du Vin de Bordeaux. Two of its members sit on its Privy Council.'),
    ('Il participe ainsi à son activité avec les Commanderies de Bordeaux dans le monde, et peut organiser avec l’une d’elles, après accord du Grand Conseil, des opérations de promotion.',
     'It therefore takes part in its work with the Commanderies de Bordeaux around the world, and may organise promotional events with one of them, with the prior approval of the Grand Conseil.'),
    ('Le Syndicat la missionne en soutien de son service Promotion : chapitres lors d’opérations en France et à l’étranger, présence de confrères lors de dégustations promotionnelles.',
     'The Syndicate calls on it to support its Promotion department: chapters during events in France and abroad, and members attending promotional tastings.'),
    ('En 2024, elle a proposé aux vignerons un déplacement dans cinq villes du Japon pour y présenter une sélection de vingt vins de Bordeaux et Bordeaux Supérieur.',
     'In 2024, it offered winegrowers a trip to five cities in Japan to present a selection of twenty Bordeaux and Bordeaux Supérieur wines.'),
    ('Tous les deux ans, la confrérie organise son chapitre local, autour des vins des viticulteurs adhérents à la Cave des 1001 Châteaux, aujourd’hui La Cave des Bordeaux.',
     'Every two years, the brotherhood holds its local chapter, around the wines of the winegrowers who are members of the Cave des 1001 Châteaux, now La Cave des Bordeaux.'),
    ('À la demande d’un viticulteur, d’un négociant ou de toute autre structure, elle peut aussi organiser un chapitre d’intronisation pour honorer une ou plusieurs personnes. Pour mettre à l’honneur un ami ou un client, on soumet son CV d’impétrant à la confrérie.',
     'At the request of a winegrower, a merchant or any other organisation, it can also hold an induction chapter to honour one or more people. To put a friend or a client forward, you send the brotherhood their candidate’s CV.'),
    ('Chapitre de la confrérie à Planète Bordeaux, en journée et en soirée.', 'The brotherhood’s chapter at Planète Bordeaux, during the day and in the evening.'),
    ('Chapitre festif à l’occasion de Bordeaux Fête le Vin, avec un dîner de gala au château Leroy Beauval.',
     'A festive chapter during Bordeaux Fête le Vin, with a gala dinner at Château Leroy Beauval.'),
    ('Les 30 ans de l’Ordre à Planète Bordeaux, avec des confréries amies, viticoles et gastronomiques. Deux vignerons ont rejoint l’Ordre et huit personnalités ont été mises à l’honneur.',
     'The Order’s 30th anniversary at Planète Bordeaux, with friendly wine and food brotherhoods. Two winegrowers joined the Order and eight personalities were honoured.'),
    ('Elle s’adresse aux vignerons, jeunes et moins jeunes, fiers de leur métier, attachés au patrimoine du vignoble et aux moments partagés entre collègues, qui veulent faire connaître l’appellation en France et dans le monde.',
     'It is open to winegrowers, young and not so young, proud of their work, attached to the vineyard’s heritage and to time spent with colleagues, who want to make the appellation known in France and around the world.'),
    ('Le 20 juin 2026, l’Ordre a fêté ses 30 ans à Planète Bordeaux : journée médiévale ouverte à tous, intronisations et banquet anniversaire.',
     'On 20 June 2026, the Order celebrated its 30th anniversary at Planète Bordeaux: a medieval day open to all, inductions and an anniversary banquet.'),
    # segments tels que le traducteur commun les découpe (contenu HTML des titres et des blocs en ligne)
    ('Fil d’Ariane', 'Breadcrumb'),
    ('<a href="/da54/">Accueil</a><span aria-hidden="true">/</span><a href="/da54/le-syndicat">Le Syndicat</a><span aria-hidden="true">/</span><span>La Confrérie</span>',
     '<a href="/da54/">Home</a><span aria-hidden="true">/</span><a href="/da54/le-syndicat">The Syndicate</a><span aria-hidden="true">/</span><span>The Brotherhood</span>'),
    ('La <span class="edo rv">Confrérie</span>', 'The <span class="edo rv">Brotherhood</span>'),
    ('Née du <span class="edo53">Syndicat</span>', 'Born of the <span class="edo53">Syndicate</span>'),
    ('Défendre et promouvoir <span class="edo53">les appellations</span>', 'Defending and promoting <span class="edo53">the appellations</span>'),
    ('Honorer ceux qui font <span class="edo53">rayonner</span> les Bordeaux', 'Honouring those who make Bordeaux wines <span class="edo53">shine</span>'),
    ('La confrérie <span class="edo rv">recrute</span>', 'The brotherhood is <span class="edo rv">recruiting</span>'),
    ('<b>Son adresse</b><span>Planète Bordeaux, 1 route de Pasquina, 33750 Beychac-et-Caillau</span>',
     '<b>Address</b><span>Planète Bordeaux, 1 route de Pasquina, 33750 Beychac-et-Caillau, France</span>'),
    ('<b>1996</b><span>Création de l’Ordre</span>', '<b>1996</b><span>The Order is founded</span>'),
    ('<b>30 ans</b><span>Fêtés le 20 juin 2026 à Planète Bordeaux</span>', '<b>30 years</b><span>Celebrated on 20 June 2026 at Planète Bordeaux</span>'),
    ('<b>2</b><span>Membres au Conseil privé du Grand Conseil du Vin de Bordeaux</span>', '<b>2</b><span>Members on the Privy Council of the Grand Conseil du Vin de Bordeaux</span>'),
    ('<b>2 ans</b><span>Entre deux chapitres locaux</span>', '<b>2 years</b><span>Between two local chapters</span>'),
    ('<b>Contacter la confrérie</b><span>Du lundi au vendredi, 9 h–12 h 30 et 14 h–17 h</span>',
     '<b>Contact the brotherhood</b><span>Monday to Friday, 9 am–12.30 pm and 2–5 pm</span>'),
    ('<b>30 ans de l’Ordre</b>Le 20 juin 2026, l’Ordre a fêté ses 30 ans à Planète Bordeaux : journée médiévale ouverte à tous, intronisations et banquet anniversaire.',
     '<b>The Order’s 30 years</b>On 20 June 2026, the Order celebrated its 30th anniversary at Planète Bordeaux: a medieval day open to all, inductions and an anniversary banquet.'),
    # libellés seuls
    ('Les membres de l’Ordre, en robe et béret, devant l’entrée de Planète Bordeaux', 'Members of the Order, in robes and berets, outside the entrance to Planète Bordeaux'),
    ('Le cortège de l’Ordre des Vignerons derrière sa bannière, sur les quais', 'The Ordre des Vignerons procession behind its banner, on the quays'),
    ('Une membre de l’Ordre en robe de cérémonie, béret et médaille', 'A member of the Order in ceremonial robe, beret and medal'),
    ('Planète Bordeaux, 1 route de Pasquina, 33750 Beychac-et-Caillau', 'Planète Bordeaux, 1 route de Pasquina, 33750 Beychac-et-Caillau, France'),
    ('Du lundi au vendredi, 9 h–12 h 30 et 14 h–17 h', 'Monday to Friday, 9 am–12.30 pm and 2–5 pm'),
    ('Fêtés le 20 juin 2026 à Planète Bordeaux', 'Celebrated on 20 June 2026 at Planète Bordeaux'),
    ('Membres au Conseil privé du Grand Conseil du Vin de Bordeaux', 'Members on the Privy Council of the Grand Conseil du Vin de Bordeaux'),
    ('Honorer ceux qui font rayonner les Bordeaux', 'Honouring those who make Bordeaux wines shine'),
    ('Défendre et promouvoir les appellations', 'Defending and promoting the appellations'),
    ('Au Grand Conseil du Vin de Bordeaux', 'At the Grand Conseil du Vin de Bordeaux'),
    ('Lire l’article des 30 ans', 'Read the 30th anniversary article'),
    ('Contacter la confrérie', 'Contact the brotherhood'),
    ('Chapitres et intronisations', 'Chapters and inductions'),
    ('Création de l’Ordre', 'The Order is founded'),
    ('Aux côtés du Syndicat', 'Alongside the Syndicate'),
    ('Quelques chapitres', 'Some chapters'),
    ('Rejoindre l’Ordre', 'Join the Order'),
    ('La confrérie recrute', 'The brotherhood is recruiting'),
    ('30 ans de l’Ordre', 'The Order’s 30 years'),
    ('Rôle et missions', 'Role and missions'),
    ('Née du Syndicat', 'Born of the Syndicate'),
    ('Entre deux chapitres locaux', 'Between two local chapters'),
    ('2 ans', '2 years'),
    ('Son adresse', 'Address'),
    ('1er septembre 2018', '1 September 2018'), ('24 juin 2023', '24 June 2023'), ('20 juin 2026', '20 June 2026'),
    ('30 ans', '30 years'),
    ('Histoire', 'History'),
    ('La Confrérie', 'The Brotherhood'),
    ('Le Syndicat', 'The Syndicate'),
    ('Accueil', 'Home'),
]
