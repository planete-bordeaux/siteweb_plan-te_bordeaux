"""Construit le hub des directions artistiques (pistes retenues + nouvelles + retours client).

usage : python3 build_hub.py [dossier_publication]
- écrit ../maquettes/index.html (version locale, document complet) ;
- si un dossier est donné, y écrit aussi index.html sans squelette, prêt à publier comme Artifact.
Entrées : hub20_src.html (gabarit), hub_retours.html (module de retours),
hub_nouvelles.json (fiches des nouvelles DA, aperçus en data URI), images.json (aperçus des pistes retenues).
"""
import json, os, re, sys

SP = os.path.dirname(os.path.abspath(__file__))
RETENUES = [20, 7, 16, 15]
PDF = 'Triaina-Planete-Bordeaux-quatre-pistes.pdf'
NOMBRES = {4: 'Quatre', 5: 'Cinq', 6: 'Six', 7: 'Sept', 8: 'Huit', 9: 'Neuf', 10: 'Dix', 11: 'Onze', 12: 'Douze'}


def rd(name):
    return open(os.path.join(SP, name), encoding='utf-8').read()


def sub1(s, old, new):
    assert s.count(old) == 1, ('motif introuvable ou multiple', old[:80], s.count(old))
    return s.replace(old, new)


def build(local):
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
    items = retenues + nouvelles
    total = len(items)

    def rng(ns):
        ns = sorted(ns)
        return ', '.join('%02d' % n for n in ns) if len(ns) <= 4 else '%02d–%02d' % (ns[0], ns[-1])

    data = {
        'updated': '16 octobre 2026',
        'synthese': {'url': '', 'local': 'presentation/' + PDF},
        'series': [
            {'id': 'retenues', 'label': 'Pistes présentées', 'range': rng(RETENUES), 'date': '23 sept.'},
        ] + ([{'id': 'octobre', 'label': 'Nouvelles pistes', 'range': rng([i['n'] for i in nouvelles]), 'date': '16 oct.'}] if nouvelles else []),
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
    s = sub1(s, '<h1>Vingt pistes pour Planète Bordeaux.</h1>', '<h1>%s pistes pour Planète Bordeaux.</h1>' % NOMBRES.get(total, str(total)))
    intro = ('Les quatre pistes présentées le 23&nbsp;septembre, et six nouvelles pistes nées de vos retours du 15&nbsp;octobre&nbsp;: fond blanc, photos lumineuses, formes arrondies et couleur. '
             'Chaque nouvelle piste montre trois pages&nbsp;: l’accueil, la location de salles avec sa demande de devis, et un article. ') if nouvelles else \
            'Les quatre pistes présentées le 23&nbsp;septembre. '
    s = re.sub(r'<p class="intro">.*?</p>',
               '<p class="intro">' + intro +
               'Dans chaque maquette, le bouton «&nbsp;DA&nbsp;» en bas à gauche ouvre sa fiche. Les horaires y sont calculés en direct, à l’heure de Paris.</p>',
               s, count=1, flags=re.S)
    s = sub1(s, '<b>1</b><span>synthèse</span>', '<b>1</b><span>présentation</span>')
    s = sub1(s, '<p class="label">La synthèse</p>', '<p class="label">La présentation</p>')
    s = sub1(s, '<span>Synthèse, comparatifs et recommandation</span>', '<span>Les quatre pistes présentées aux élus (PDF)</span>')
    s = sub1(s, '<label class="switch" for="hide-out">', '<label class="switch" for="hide-out" hidden>')
    s = re.sub(r'(<p>Photographies&nbsp;:[^<]*?)&#8239;; images générées seulement dans la DA&nbsp;14\.', r'\1. Le client nous a confié tous les droits sur ses images pour ces maquettes.', s)
    s = re.sub(r'\s*<p id="local-note" hidden>.*?</p>', '', s, flags=re.S)
    s = s.replace('20 pistes affichées', '%d pistes affichées' % total).replace('1 sur 20', '1 sur %d' % total)

    # Module de retours : section sous le bandeau, style et script à la fin
    rt = rd('hub_retours.html')
    sec = re.search(r'<section class="rt".*?</section>', rt, re.S).group(0)
    rest = rt.replace(sec, '')
    s = sub1(s, '<div class="band" aria-hidden="true"><i></i><i></i><i></i><i></i></div>\n',
             '<div class="band" aria-hidden="true"><i></i><i></i><i></i><i></i></div>\n' + sec + '\n')
    s = s.rstrip() + '\n' + rest.strip() + '\n'
    # Aperçu de lien (WhatsApp, iMessage, LinkedIn…). __ORIGIN__ est remplacé par server.js par l'adresse du site.
    og = (
        '<title>Directions artistiques Planète Bordeaux</title>\n'
        '<meta name="description" content="Les pistes de design du nouveau site de Planète Bordeaux. Donnez votre avis sur chacune et partagez vos idées dans le carnet de l’équipe.">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:site_name" content="Planète Bordeaux × Triaina">\n'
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
    s = sub1(s, '<title>Hub Planète Bordeaux</title>', og)
    assert '{{' not in s
    return s


if __name__ == '__main__':
    loc = build(True)
    # Titre, balises meta et feuilles de style de tête vont dans <head> (indispensable pour les aperçus de lien)
    m = re.match(r'(?:\s*(?:<title>.*?</title>|<meta[^>]*>|<link[^>]*>))+', loc, re.S)
    top, rest = (m.group(0), loc[m.end():]) if m else ('', loc)
    top = re.sub(r'<meta charset="utf-8">|<meta name="viewport"[^>]*>', '', top)
    head = ('<!doctype html><html lang="fr"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">' + top + '\n</head><body>\n')
    out = os.path.join(SP, '..', 'maquettes', 'index.html')
    open(out, 'w', encoding='utf-8').write(head + rest + '\n</body></html>')
    print('maquettes/index.html', round(len(loc) / 1024), 'KB')
    if len(sys.argv) > 1:
        os.makedirs(sys.argv[1], exist_ok=True)
        pub = build(False)
        open(os.path.join(sys.argv[1], 'index.html'), 'w', encoding='utf-8').write(pub)
        print('publication', os.path.join(sys.argv[1], 'index.html'))
