"""Construit le hub des directions artistiques (pistes retenues + nouvelles + retours client).

usage : python3 build_hub.py [dossier_publication]
- écrit ../maquettes/index.html (version locale, document complet) ;
- si un dossier est donné, y écrit aussi index.html sans squelette, prêt à publier comme Artifact.
Entrées : hub20_src.html (gabarit), hub_retours.html (module de retours),
hub_nouvelles.json (fiches des nouvelles DA, aperçus en data URI), images.json (aperçus des pistes retenues).
"""
import json, os, re, sys

SP = os.path.dirname(os.path.abspath(__file__))
GARDEES = [40, 46, 53, 54]  # 7 déc. : seules les DA 40, 46, 53 et 54 restent sur la plateforme (33 à 52 : archives/da-33-52-retirees/)
PARTAGE = GARDEES  # lien /avis/ (sélection de 40, 44, 46, 47, 48, 50 jusqu'au 7 déc.)
RETENUES = []  # 20, 07, 16 et 15 (présentées le 23 sept.) archivées le 19 oct., à la demande de Lucas
PDF = 'Triaina-Planete-Bordeaux-quatre-pistes.pdf'
SERIES_NOUVELLES = {
    'octobre': {'label': 'Nouvelles pistes', 'date': '16 oct.'},
    'annabelle': {'label': 'D’après vos retours', 'date': '17 oct.'},
    'archi': {'label': 'Trois architectures', 'date': '17 oct.'},
    'drive': {'label': 'Avec vos contenus', 'date': '19 oct.'},
    'fusions': {'label': 'Vos fusions', 'date': '20 oct.'},
    'retours20': {'label': 'Trois nouvelles pistes', 'date': '20 oct.'},
    'cecile': {'label': 'Pour Cécile', 'date': '26 oct.'},
    'annabelle2': {'label': 'Pour Annabelle', 'date': '26 oct.'},
    'michemin': {'label': 'À mi-chemin', 'date': '26 oct.'},
    'remarques': {'label': 'D’après les remarques d’Annabelle', 'date': '5 nov.'},
    'arbo': {'label': 'Votre arborescence', 'date': '27 nov.'},
}
NOMBRES = {2: 'Deux', 3: 'Trois', 4: 'Quatre', 5: 'Cinq', 6: 'Six', 7: 'Sept', 8: 'Huit', 9: 'Neuf', 10: 'Dix', 11: 'Onze', 12: 'Douze', 13: 'Treize', 14: 'Quatorze', 15: 'Quinze', 16: 'Seize', 17: 'Dix-sept', 18: 'Dix-huit', 19: 'Dix-neuf', 20: 'Vingt'}


def rd(name):
    return open(os.path.join(SP, name), encoding='utf-8').read()


def sub1(s, old, new):
    assert s.count(old) == 1, ('motif introuvable ou multiple', old[:80], s.count(old))
    return s.replace(old, new)


def build(local, share=False):
    src = rd('hub20_src.html')
    images = json.load(open(os.path.join(SP, 'images.json')))
    m = re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)', src, re.S)
    data = json.loads(m.group(2))

    retenues = []
    for it in data['items']:
        if it['n'] in RETENUES:
            it = dict(it, serie='retenues', status='', local=it['local'])
            key = re.match(r'\{\{IMG:(\w+)\}\}', it.get('preview', ''))
            if key:
                it['preview'] = images[key.group(1)]['uri']
            retenues.append(it)
    nouvelles = json.load(open(os.path.join(SP, 'hub_nouvelles.json'), encoding='utf-8'))
    for it in nouvelles:
        it.setdefault('serie', 'octobre')
        it.setdefault('status', 'nouvelle')
        it.setdefault('gabarits', True)
    nouvelles = [it for it in nouvelles if int(it['n']) in GARDEES]
    if share:  # lien de partage : la sélection seule, dans l'ordre choisi, liens vers les maquettes du dossier parent
        par_n = {int(it['n']): it for it in nouvelles}
        nouvelles = [dict(par_n[n], serie='partage', status='', local='../' + par_n[n]['local'] + '?avis') for n in PARTAGE if n in par_n]
        retenues = []
    items = retenues + nouvelles
    total = len(items)

    def rng(ns):
        ns = sorted(ns)
        return ', '.join('%02d' % n for n in ns) if len(ns) <= 4 else '%02d–%02d' % (ns[0], ns[-1])

    data = {
        'updated': '7 décembre 2026',
        'synthese': {'url': '', 'local': 'presentation/' + PDF},
        'series': [{'id': 'partage', 'label': 'La sélection finale', 'range': rng(PARTAGE), 'date': ''}] if share else ([
            {'id': 'retenues', 'label': 'Pistes présentées', 'range': rng(RETENUES), 'date': '23 sept.'},
        ] if RETENUES else []) + [dict(SERIES_NOUVELLES[sid], id=sid, range=rng([i['n'] for i in nouvelles if i['serie'] == sid]))
             for sid in SERIES_NOUVELLES if any(i['serie'] == sid for i in nouvelles)],
        'selection': [],
        'items': items,
    }
    s = src[:m.start(2)] + json.dumps(data, ensure_ascii=False, indent=1) + src[m.end(2):]

    # Mode local : liens relatifs vers les maquettes publiées à côté du hub
    s = sub1(s, "const MODE='online';", "const MODE='local';")
    s = sub1(s, '  if (LOCAL) $("#local-note").hidden = false;\n', '')
    # Puce « Notre sélection » seulement si une sélection existe
    s = sub1(s, '{ id: "selection", html: \'Notre sélection <span class="n">(\' + SEL.length + ")</span>" }\n  ].concat(',
             '{ id: "selection", html: \'Notre sélection <span class="n">(\' + SEL.length + ")</span>" }\n  ].filter(function (v) { return v.id !== "selection" || SEL.length; }).concat(')
    # Carte : rangée « avis » et liens directs vers les gabarits
    s = sub1(s, "      '<div class=\"acts\">' + openBtnHTML(it) +",
             "      '<div class=\"avis\" data-n=\"' + it.n + '\"></div>' +\n      '<div class=\"acts\">' + openBtnHTML(it) + gabHTML(it) +")
    s = sub1(s, '  /* ---- En-tête, pied de page ---- */',
             '  const gabHTML = function (it) {\n'
             '    if (!it.gabarits || !it.local) return "";\n'
             '    return \'<span class="gab">Aller à <a href="\' + esc(it.local) + \'#salles">Salles</a><a href="\' + esc(it.local) + \'#article">Article</a></span>\';\n'
             '  };\n\n  /* ---- En-tête, pied de page ---- */')
    # Fiche : section retours + signal d'ouverture
    s = sub1(s, '<p class="dr-desc" id="dr-desc"></p>',
             '<p class="dr-desc" id="dr-desc"></p>\n        <div class="dr-sec" id="dr-avis"></div>')
    s = sub1(s, '    if (announce) $("#dr-live")',
             '    document.dispatchEvent(new CustomEvent("hub:drawer", { detail: it.n }));\n    if (announce) $("#dr-live")')
    # Textes
    if share:
        s = sub1(s, '<h1>Vingt pistes pour Planète Bordeaux.</h1>', '<h1>%s pistes, <em>votre avis.</em></h1>' % NOMBRES.get(total, str(total)))
    else:
        s = sub1(s, '<h1>Vingt pistes pour Planète Bordeaux.</h1>', '<h1>%s pistes pour Planète Bordeaux.</h1>' % NOMBRES.get(total, str(total)))
    n_oct = sum(1 for i in nouvelles if i['serie'] == 'octobre')
    n_ann = sum(1 for i in nouvelles if i['serie'] == 'annabelle')
    n_arc = sum(1 for i in nouvelles if i['serie'] == 'archi')
    n_drv = sum(1 for i in nouvelles if i['serie'] == 'drive')
    n_fus = sum(1 for i in nouvelles if i['serie'] == 'fusions')
    n_syn = sum(1 for i in nouvelles if i['serie'] == 'retours20')
    n_cec = sum(1 for i in nouvelles if i['serie'] == 'cecile')
    n_an2 = sum(1 for i in nouvelles if i['serie'] == 'annabelle2')
    n_mic = sum(1 for i in nouvelles if i['serie'] == 'michemin')
    morceaux = ['les quatre pistes présentées le 23&nbsp;septembre'] if RETENUES else []
    if n_oct:
        morceaux.append('%s pistes nées des retours de Cécile du 15&nbsp;octobre' % NOMBRES.get(n_oct, str(n_oct)).lower())
    if n_ann:
        morceaux.append('%s pistes qui assemblent, dans la charte, ce qu’Annabelle a aimé' % NOMBRES.get(n_ann, str(n_ann)).lower())
    if n_arc:
        morceaux.append('%s pistes qui proposent chacune une autre façon d’organiser le site' % NOMBRES.get(n_arc, str(n_arc)).lower())
    if n_drv:
        morceaux.append('%s pistes construites avec votre charte officielle, vos logos et vos photos' % NOMBRES.get(n_drv, str(n_drv)).lower())
    if n_fus:
        morceaux.append('une fusion demandée dans le journal' if n_fus == 1 else '%s fusions demandées dans le journal' % NOMBRES.get(n_fus, str(n_fus)).lower())
    if n_syn:
        morceaux.append('%s nouvelles pistes qui reprennent l’ensemble de vos retours du 20&nbsp;octobre' % NOMBRES.get(n_syn, str(n_syn)).lower())
    if n_cec or n_an2:
        morceaux.append('%s pistes pour Cécile et %s pour Annabelle, chacune selon ses goûts' % (NOMBRES.get(n_cec, str(n_cec)).lower(), NOMBRES.get(n_an2, str(n_an2)).lower()))
    if n_mic:
        morceaux.append('%s fusions à mi-chemin entre vos deux regards' % NOMBRES.get(n_mic, str(n_mic)).lower())
    intro = ((', '.join(morceaux[:-1]) + ' et ' + morceaux[-1] if len(morceaux) > 1 else morceaux[0]) + '. ') if morceaux else ''
    intro = intro[:1].upper() + intro[1:]
    if GARDEES:
        intro = ('Les quatre pistes encore en lice. La 40 et la 46 sont devenues des sites complets, avec les pages du site actuel et l’espace adhérent. '
                 'La 53 reprend les remarques d’Annabelle, et la 54 applique votre arborescence du 23&nbsp;novembre. '
                 'La page <a href="nouvelles-pages/">Votre site, dans les DA</a> montre vos remarques page par page et l’arborescence. ')
    if share:
        intro = ('Nous préparons le nouveau site de Planète Bordeaux, la maison des vins de Bordeaux, Bordeaux Supérieur et Crémant de Bordeaux, à Beychac-et-Caillau. '
                 'Voici les %s pistes de design encore en lice, et votre avis compte&nbsp;: ouvrez chacune, donnez-lui une note de 1 à 5 étoiles, dites si vous l’aimez ou pas, et laissez-nous un mot. ' % NOMBRES.get(total, str(total)).lower())
    if nouvelles and not GARDEES:
        intro += 'Chaque nouvelle piste montre trois pages&nbsp;: l’accueil, la location de salles avec sa demande de devis, et un article. '
    s = re.sub(r'<p class="intro">.*?</p>',
               '<p class="intro">' + intro +
               'Dans chaque maquette, le bouton «&nbsp;DA&nbsp;» en bas à gauche ouvre sa fiche. Les horaires y sont calculés en direct, à l’heure de Paris.</p>',
               s, count=1, flags=re.S)
    s = sub1(s, '<b>1</b><span>synthèse</span>', '<b>1</b><span>présentation</span>')
    s = sub1(s, '<p class="label">La synthèse</p>', '<p class="label">La présentation</p>')
    s = sub1(s, '<span>Synthèse, comparatifs et recommandation</span>', '<span>Les quatre pistes présentées aux élus (PDF)</span>')
    if not RETENUES:  # sans les pistes présentées, plus de lien vers leur présentation PDF
        s = re.sub(r'\s*<li><a class="js-syn".*?</li>', '', s, count=1, flags=re.S)
        s = re.sub(r'\s*<p class="label">La présentation</p>\s*<p class="ft-big">.*?</p>', '', s, count=1, flags=re.S)
    s = sub1(s, '<label class="switch" for="hide-out">', '<label class="switch" for="hide-out" hidden>')
    s = re.sub(r'(<p>Photographies&nbsp;:[^<]*?)&#8239;; images générées seulement dans la DA&nbsp;14\.', r'\1. Le client nous a confié tous les droits sur ses images pour ces maquettes.', s)
    s = re.sub(r'\s*<p id="local-note" hidden>.*?</p>', '', s, flags=re.S)
    s = s.replace('20 pistes affichées', '%d pistes affichées' % total).replace('1 sur 20', '1 sur %d' % total)

    # Module de retours : section sous le bandeau, style et script à la fin
    rt = rd('hub_retours.html')
    sec = re.search(r'<section class="rt".*?</section>', rt, re.S).group(0)
    rest = rt.replace(sec, '')
    dm = rd('hub_demandes.html')
    dm_sec = re.search(r'<section class="dm".*?</section>', dm, re.S).group(0)
    dm_rest = dm.replace(dm_sec, '')
    if share:  # en-tête : pas de compteur de séries, un libellé pour l'entourage
        s = re.sub(r'\s*<li><b id="f-se">.*?</li>', '', s, count=1, flags=re.S)
        s = sub1(s, '  $("#f-se").textContent = D.series.length;\n', '')
        s = sub1(s, '"Refonte planete-bordeaux.fr · directions artistiques · mise à jour du " + D.updated', '"Refonte planete-bordeaux.fr · votre avis sur la sélection finale"')
        s = sub1(s, '<span>maquettes</span>', '<span>pistes à noter</span>')
    if share:  # lien de partage : pas de journal des décisions, des textes pour l'entourage
        for a, b in [
            ('<p class="label">Vos retours</p>', '<p class="label">Votre avis</p>'),
            ('Dites-nous ce que vous gardez, fusionnez ou enlevez.', 'Dites-nous ce que vous en pensez.'),
            ('<h3 class="label" id="nb-title">Carnet de notes partagé</h3>', '<h3 class="label" id="nb-title">Vos remarques</h3>'),
            ('<legend>Qui êtes-vous&nbsp;?</legend>', '<legend>Votre prénom</legend>'),
            ('placeholder="Une fusion à tenter, un site qui vous plaît, une remarque pour l’équipe…"', 'placeholder="Ce que vous aimez, ce qui vous gêne, une idée…"'),
            ('<h3 class="label">Ce qu’en pense l’équipe</h3>', '<h3 class="label">Les avis déjà donnés</h3>'),
            ('Choisissez votre nom, ou ajoutez votre prénom, pour signer vos notes.', 'Écrivez votre prénom pour signer vos avis.'),
        ]:
            sec = sub1(sec, a, b)
        sec = re.sub(r'<p class="rt-how">.*?</p>',
                     '<p class="rt-how">Pour chaque piste&nbsp;: une note de 1 à 5 étoiles, «&nbsp;J’aime&nbsp;» ou «&nbsp;J’aime pas&nbsp;», et si vous voulez un commentaire dans sa fiche. '
                     'Écrivez aussi vos remarques générales à droite. Ne jugez que le design&nbsp;: les textes et les photos seront retravaillés. Vos avis sont enregistrés à votre prénom, et vous seul les voyez ici.</p>',
                     sec, count=1, flags=re.S)
        s = sub1(s, '<div class="band" aria-hidden="true"><i></i><i></i><i></i><i></i></div>\n',
                 '<div class="band" aria-hidden="true"><i></i><i></i><i></i><i></i></div>\n' + sec + '\n')
        s = s.rstrip() + '\n<script>window.PB_SHARE = true;</script>\n' + rest.strip() + '\n'
    else:
        s = sub1(s, '<div class="band" aria-hidden="true"><i></i><i></i><i></i><i></i></div>\n',
                 '<div class="band" aria-hidden="true"><i></i><i></i><i></i><i></i></div>\n' + dm_sec + '\n' + sec + '\n')
        s = s.rstrip() + '\n' + rest.strip() + '\n'
        s = s.rstrip() + '\n' + dm_rest.strip() + '\n'
    s = s.rstrip() + '\n' + rd('hub_triaina.html').strip() + '\n'
    # Aperçu de lien (WhatsApp, iMessage, LinkedIn…). __ORIGIN__ est remplacé par server.js par l'adresse du site.
    og = (
        '<title>Directions artistiques Planète Bordeaux</title>\n'
        '<meta name="description" content="Les pistes de design du nouveau site de Planète Bordeaux. Donnez votre avis sur chacune et partagez vos idées dans le carnet de l’équipe.">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:site_name" content="Triaina × Planète Bordeaux">\n'
        '<meta property="og:locale" content="fr_FR">\n'
        '<meta property="og:title" content="%s pistes pour Planète Bordeaux">\n'
        '<meta property="og:description" content="Donnez votre avis sur chaque piste et partagez vos idées dans le carnet de l’équipe.">\n'
        '<meta property="og:url" content="__ORIGIN__/">\n'
        '<meta property="og:image" content="__ORIGIN__/og-image.jpg">\n'
        '<meta property="og:image:secure_url" content="__ORIGIN__/og-image.jpg">\n'
        '<meta property="og:image:type" content="image/jpeg">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:image:alt" content="Aperçu de trois pistes de design pour le site de Planète Bordeaux">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:image" content="__ORIGIN__/og-image.jpg">'
    ) % NOMBRES.get(total, str(total))
    if share:
        og = (og.replace('<title>Directions artistiques Planète Bordeaux</title>', '<title>Votre avis · Planète Bordeaux</title>')
                .replace('Les pistes de design du nouveau site de Planète Bordeaux. Donnez votre avis sur chacune et partagez vos idées dans le carnet de l’équipe.',
                         NOMBRES.get(total, str(total)) + ' pistes de design pour le nouveau site de Planète Bordeaux : notez-les de 1 à 5 et dites-nous ce que vous en pensez.')
                .replace('<meta property="og:title" content="%s pistes pour Planète Bordeaux">' % NOMBRES.get(total, str(total)),
                         '<meta property="og:title" content="Votre avis sur %s pistes pour Planète Bordeaux">' % NOMBRES.get(total, str(total)).lower())
                .replace('Donnez votre avis sur chaque piste et partagez vos idées dans le carnet de l’équipe.', 'Notez chaque piste de 1 à 5, dites ce que vous aimez ou pas : deux minutes suffisent.')
                .replace('__ORIGIN__/"', '__ORIGIN__/avis/"').replace('__ORIGIN__/og-image.jpg', '__ORIGIN__/og-avis.jpg'))
    s = sub1(s, '<title>Hub Planète Bordeaux</title>', og)

    # Habillage Triaina (identité triaina.fr) : police, bandeau nuit avec marque et client, signature
    logo = rd('logo_svg.html').strip()
    mark = ('<svg class="lk-mark" viewBox="0 0 40 40" aria-hidden="true"><rect x="18" y="5" width="4" height="25" rx="1" fill="#2563EB"/>'
            '<rect x="10" y="12" width="3" height="15" rx="1" fill="#EAF2FF"/><rect x="27" y="12" width="3" height="15" rx="1" fill="#EAF2FF"/></svg>'
            '<span class="lk-txt"><span class="lk-name">TRIAINA</span><span class="lk-sub">SEO — GEO — MÉDIA</span></span>')
    s = sub1(s, 'family=Instrument+Sans:wght@400;500;600&family=Syne:wght@600;700;800',
             'family=Manrope:wght@400;500;600;700;800&family=Syne:wght@500;600;700;800')
    s = sub1(s, '<header class="hd wrap">',
             '<div class="tri-band">\n<div class="tri-top wrap"><a class="lockup" href="https://www.triaina.fr" target="_blank" rel="noopener" aria-label="Triaina, agence SEO, GEO et média">'
             + mark + '</a><div class="tri-client"><span>Pour</span>' + logo + '</div></div>\n<header class="hd wrap">')
    s = sub1(s, '</header>', '</header>\n</div>')
    s = re.sub(r'<h1>(\w+ pistes pour) Planète Bordeaux\.</h1>', r'<h1>\1 <em>Planète Bordeaux.</em></h1>', s, count=1)
    i = s.rindex('</footer>'); j = s.rindex('</div>', 0, i)
    s = s[:j] + '<a class="ft-sign" href="https://www.triaina.fr" target="_blank" rel="noopener">' + mark.replace('fill="#EAF2FF"', 'fill="#EAF2FF"') + '</a>\n  ' + s[j:]
    assert '{{' not in s
    return s


BOUTON_HUB = """<!-- bouton-hub -->
<a class="pb-hub" href="./" aria-label="Revenir à toutes les directions artistiques"><svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M10 3 5 8l5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>Toutes les pistes</span></a>
<style>
.pb-hub{position:fixed;left:0;top:50%;z-index:2147483000;display:flex;align-items:center;gap:6px;height:44px;padding:0 14px 0 8px;border-radius:0 999px 999px 0;background:#0B1428;color:#F1F6FF;font:600 14px/1 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;text-decoration:none;letter-spacing:0;box-shadow:0 6px 20px rgba(20,14,16,.28);transform:translateY(-50%);transition:padding .2s ease,background-color .2s ease}
.pb-hub svg{width:18px;height:18px;flex:none}
.pb-hub:hover{background:#2563EB;padding-left:12px}
.pb-hub:focus-visible{outline:3px solid #2563EB;outline-offset:3px}
@media (max-width:700px){.pb-hub{height:40px;padding:0 10px 0 6px}.pb-hub span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
.pb-hub.docked{top:auto;transform:none;border-radius:999px;height:38px;padding:0 14px 0 10px}
.pb-hub.docked:hover{padding-left:10px}
@media (prefers-reduced-motion:reduce){.pb-hub{transition:none}}
</style>
<script>
(function () {
  /* Se cale juste au-dessus du badge « DA » de la maquette (en bas à gauche) ; sinon reste au bord gauche. */
  var b = document.querySelector(".pb-hub");
  /* Venu du lien de partage (/avis/) : le bouton y ramène */
  try {
    if (/[?&]avis\b/.test(location.search)) sessionStorage.setItem("pb-retour", "avis/");
    var r = sessionStorage.getItem("pb-retour");
    if (r) { b.href = r; b.querySelector("span").textContent = "Les pistes à noter"; }
  } catch (e) { /* sans effet */ }
  function place() {
    var f = document.getElementById("ficheBtn");
    var r = f && f.getBoundingClientRect();
    if (!r || !r.width || getComputedStyle(f).visibility === "hidden") { b.classList.remove("docked"); b.style.left = b.style.bottom = ""; return; }
    b.classList.add("docked");
    b.style.left = Math.max(8, Math.round(r.left)) + "px";
    b.style.bottom = Math.round(window.innerHeight - r.top + 8) + "px";
  }
  place();
  window.addEventListener("resize", place);
  setInterval(place, 1000);
})();
</script>
<!-- /bouton-hub -->"""


def ajoute_bouton_hub():
    """Ajoute (ou met à jour) le bouton de retour au hub dans chaque maquette de maquettes/."""
    dossier = os.path.join(SP, '..', 'maquettes')
    n = 0
    for nom in sorted(os.listdir(dossier)):
        if not re.match(r'\d\d-.*\.html$', nom):
            continue
        f = os.path.join(dossier, nom)
        html = open(f, encoding='utf-8').read()
        html = re.sub(r'\n?<!-- bouton-hub -->.*?<!-- /bouton-hub -->', '', html, flags=re.S)
        i = html.rfind('</body>')
        html = (html[:i] + BOUTON_HUB + '\n' + html[i:]) if i >= 0 else (html + '\n' + BOUTON_HUB)
        open(f, 'w', encoding='utf-8').write(html)
        n += 1
    print('bouton « Toutes les pistes » :', n, 'maquettes')


if __name__ == '__main__':
    ajoute_bouton_hub()
    def document(loc):
        # Titre, balises meta et feuilles de style de tête vont dans <head> (indispensable pour les aperçus de lien)
        m = re.match(r'(?:\s*(?:<title>.*?</title>|<meta[^>]*>|<link[^>]*>))+', loc, re.S)
        top, rest = (m.group(0), loc[m.end():]) if m else ('', loc)
        top = re.sub(r'<meta charset="utf-8">|<meta name="viewport"[^>]*>', '', top)
        head = ('<!doctype html><html lang="fr"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">' + top + '\n</head><body>\n')
        return head + rest + '\n</body></html>'
    loc = build(True)
    open(os.path.join(SP, '..', 'maquettes', 'index.html'), 'w', encoding='utf-8').write(document(loc))
    print('maquettes/index.html', round(len(loc) / 1024), 'KB')
    # Lien de partage : /avis/ (sélection finale, données séparées)
    os.makedirs(os.path.join(SP, '..', 'maquettes', 'avis'), exist_ok=True)
    avis = build(True, share=True)
    open(os.path.join(SP, '..', 'maquettes', 'avis', 'index.html'), 'w', encoding='utf-8').write(document(avis))
    print('maquettes/avis/index.html', round(len(avis) / 1024), 'KB')
    if len(sys.argv) > 1:
        os.makedirs(sys.argv[1], exist_ok=True)
        pub = build(False)
        open(os.path.join(sys.argv[1], 'index.html'), 'w', encoding='utf-8').write(pub)
        print('publication', os.path.join(sys.argv[1], 'index.html'))
