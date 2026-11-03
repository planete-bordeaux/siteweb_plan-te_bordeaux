# Version anglaise complète des sites DA 46 et DA 40 (demande de Lucas, 3 nov. 2026) :
# le site anglais reprend toutes les pages du site français, traduites.
#
# - Une page française qui a déjà sa page anglaise sur le site actuel garde celle-ci (adresse et textes iso).
# - Une page française sans page anglaise reçoit une page traduite à l'adresse /en + chemin (www) ou /pro/en + chemin (pro),
#   comme le fait WordPress (WPML) quand l'adresse n'est pas traduite.
# - Une page « anglaise » du site actuel restée en français (repli WPML) est traduite à la même adresse.
#
# La traduction se fait par segments (un paragraphe, un titre, une cellule… avec ses balises en ligne), dédoublonnés :
#   traductions_en/fr.json   segments français à traduire   {clé: texte}
#   traductions_en/en.json   traductions                     {clé: texte}
#
#   python3 traduction_en.py collecte      -> met à jour fr.json (pages + pages propres aux DA déjà construites)
#   python3 traduction_en.py lots N        -> découpe les segments non traduits en N lots (traductions_en/lots/)
#   python3 traduction_en.py fusion        -> verse les lots traduits (lots/*.en.json) dans en.json
#   python3 traduction_en.py etat          -> combien de segments restent à traduire
import os, re, sys, json, copy, hashlib, glob
from bs4 import BeautifulSoup, NavigableString, Comment
import iso_core as C

HERE = os.path.dirname(os.path.abspath(__file__))
TR = os.path.join(HERE, 'traductions_en')
FR_F, EN_F = os.path.join(TR, 'fr.json'), os.path.join(TR, 'en.json')

INLINE = {'a', 'strong', 'b', 'em', 'i', 'span', 'br', 'sup', 'sub', 'small', 'u', 'mark', 'abbr', 'font', 'img', 's', 'del',
          'ins', 'q', 'cite', 'time', 'label', 'wbr', 'big', 'tt'}
SKIP = {'script', 'style', 'svg', 'noscript', 'code', 'pre', 'iframe', 'video', 'audio', 'source', 'template', 'math', 'select', 'textarea', 'head'}
ATTRS = ('alt', 'title', 'placeholder', 'aria-label', 'data-label')
META_TR = {'description', 'og:title', 'og:description', 'twitter:title', 'twitter:description', 'og:image:alt', 'twitter:image:alt'}
LETTRE = re.compile(r'[A-Za-zÀ-ÖØ-öø-ÿŒœ]{2,}')
FR_W = set('le la les des du de et est une un pour dans avec sur que qui vous nos notre au aux par ce cette sont plus ou à'.split())
EN_W = set('the and of to is a for in with on that you our are this by from be your as at'.split())

def norm(s):
    return re.sub(r'\s+', ' ', (s or '').replace('\xa0', ' ')).strip()

ATTR_LIEN = re.compile(r'((?:href|src)=")([^"]*)(")')

def cle(s):
    # les adresses (href, src) ne comptent pas : le même texte se retrouve sur les deux DA et en français comme en anglais
    return hashlib.sha1(ATTR_LIEN.sub(r'\1\3', s).encode('utf-8')).hexdigest()[:14]

def remettre_liens(en, fr_cur):
    """La traduction garde les adresses de la page où elle a été faite : on remet celles de la page en cours, dans l'ordre."""
    cur = [m.group(2) for m in ATTR_LIEN.finditer(fr_cur)]
    if not cur or len(cur) != len(ATTR_LIEN.findall(en)): return en
    it = iter(cur)
    return ATTR_LIEN.sub(lambda m: m.group(1) + next(it) + m.group(3), en)

def a_traduire(s):
    t = re.sub(r'<[^>]+>', ' ', s)
    t = re.sub(r'https?://\S+|\S+@\S+\.\w+', ' ', t)
    return bool(LETTRE.search(t))

def langue_fr(texte):
    w = re.findall(r"[a-zA-Zàâçéèêëîïôûùüÿœ']+", texte.lower())
    return sum(x in FR_W for x in w) > sum(x in EN_W for x in w)

# ---------------------------------------------------------------- segments d'un fragment HTML
def _inline_only(el):
    return all(d.name in INLINE for d in el.find_all(True))

def _segs(node, out, sauf=()):
    """Parcourt node ; out reçoit (type, noeud, attribut, texte) pour chaque segment à traduire.
    sauf : balises à ne pas parcourir (ex. ('main',) : contenu déjà traduit)."""
    for ch in list(node.children):
        if isinstance(ch, Comment):
            continue
        if isinstance(ch, NavigableString):
            t = norm(str(ch))
            if t and a_traduire(t): out.append(('t', ch, None, t))
            continue
        if ch.name in SKIP or ch.name in sauf:
            continue
        for a in ATTRS:
            v = ch.get(a)
            if isinstance(v, str) and a_traduire(norm(v)): out.append(('a', ch, a, norm(v)))
        if ch.name == 'input' and ch.get('type') in ('submit', 'button') and a_traduire(norm(ch.get('value', ''))):
            out.append(('a', ch, 'value', norm(ch['value'])))
        txt = norm(ch.get_text(' '))
        if ch.name not in INLINE and txt and a_traduire(txt) and _inline_only(ch) and ch.contents:
            # un seul élément en ligne qui ne contient que du texte (lien, gras…) : on traduit son texte seul,
            # ce qui le rapproche des mêmes libellés ailleurs (titres de pages, menus) et garde la balise intacte
            kids = [c for c in ch.contents if not (isinstance(c, NavigableString) and not str(c).strip())]
            if len(kids) == 1 and getattr(kids[0], 'name', None) and not kids[0].find(True):
                _segs(ch, out, sauf)
                continue
            out.append(('h', ch, None, norm(ch.decode_contents())))
            continue
        _segs(ch, out, sauf)

def segments_html(html, sauf=()):
    soup = BeautifulSoup(html, 'html.parser')
    out = []; _segs(soup, out, sauf)
    return soup, out

def traduire_html(html, D, manque=None, sauf=()):
    """Remplace chaque segment par sa traduction (D : {clé: anglais}). manque reçoit les segments sans traduction."""
    if not html: return html
    soup, segs = segments_html(html, sauf)
    for typ, n, attr, t in segs:
        k = cle(t); en = D.get(k)
        if en is None:
            if manque is not None: manque[k] = t
            continue
        if typ == 't':
            s = str(n); lead = s[:len(s) - len(s.lstrip())]; trail = s[len(s.rstrip()):]
            n.replace_with(NavigableString(lead + en + trail))
        elif typ == 'a':
            n[attr] = en
        else:
            n.clear()
            for c in list(BeautifulSoup(remettre_liens(en, t), 'html.parser').contents): n.append(c)
    return str(soup)

def collecter_html(html, acc):
    if not html: return
    _, segs = segments_html(html)
    for typ, n, attr, t in segs: acc[cle(t)] = t

# ---------------------------------------------------------------- pages
def _brut():
    pages, chrome = C.load()
    return pages, chrome

def plan(pages):
    """(nouvelles, en_place, carte) :
    nouvelles  : [(page FR, chemin EN)] pages françaises sans page anglaise ;
    en_place   : pages « anglaises » du site actuel dont le contenu est resté en français ;
    carte      : {chemin FR: chemin EN} pour tous les liens."""
    par = {p['path']: p for p in pages}
    carte, nouvelles, en_place = {}, [], []
    live = lambda u: C.abs_live_to_site(u, 'x').replace('__ORIGIN__/x', '') if u else u
    for p in pages:
        if p['status'] != 200 or p.get('lang') != 'fr': continue
        alt = [a['href'] for a in p['head'].get('alternates', []) if a['hreflang'].startswith('en')]
        if alt:
            carte[p['path']] = live(alt[0]) or '/en'
            continue
        path = p['path']
        q = ''
        if '?' in path: path, q = path.split('?', 1); q = '?' + q
        cible = ('/pro/en' + path[4:]) if (path == '/pro' or path.startswith('/pro/')) else '/en' + (path if path != '/' else '')
        cible += q
        carte[p['path']] = cible
        if cible in par and par[cible]['status'] == 200:
            continue                          # page anglaise existante (repli WPML) : traitée plus bas si restée en français
        nouvelles.append((p, cible))
    # pages anglaises du site actuel : leurs passages restés en français (repli WPML, blocs « Quel vin choisir ? »…)
    # sont traduits sur place ; les passages déjà anglais ne sont pas dans le dictionnaire et restent tels quels
    for p in pages:
        if p['status'] == 200 and p.get('lang') == 'en' and p['path'] != '/en':
            en_place.append(p)
    return nouvelles, en_place, carte

def charger():
    D = json.load(open(EN_F, encoding='utf-8')) if os.path.exists(EN_F) else {}
    return D

def _tr(s, D, manque):
    t = norm(s)
    if not t or not a_traduire(t): return s
    k = cle(t)
    if k in D: return D[k]
    if manque is not None: manque[k] = t
    return s

def lien_en(href, carte):
    """{{B}}/chemin?q#f -> chemin anglais s'il existe."""
    m = re.match(r'^(\{\{B\}\}|__ORIGIN__/da\d\d|/da\d\d)?(/[^#]*)?(#.*)?$', href or '')
    if not m or m.group(1) is None: return href
    pre, path, frag = m.group(1), m.group(2) or '/', m.group(3) or ''
    p0 = path.rstrip('/') or '/'
    en = carte.get(path) or carte.get(p0) or carte.get(p0.split('?')[0])
    return pre + en + frag if en else href

def liens_html(html, carte, base_re=r'\{\{B\}\}'):
    """Réécrit les liens internes vers les pages anglaises, sauf ceux qui mènent volontairement au français (hreflang="fr")."""
    def tag(m):
        t = m.group(0)
        if re.search(r'\bhreflang="fr"', t): return t
        return re.sub(r'(\shref=")(%s[^"]*)(")' % base_re, lambda h: h.group(1) + lien_en(h.group(2), carte) + h.group(3), t)
    return re.sub(r'<a\b[^>]*>', tag, html)

def page_en(p, cible, D, carte, manque=None, nouvelle=True):
    """Copie anglaise d'une page : textes traduits, liens vers les pages anglaises, head anglais."""
    q = copy.deepcopy(p)
    q['lang'] = 'en'; q['path'] = cible; q['traduite'] = True
    if nouvelle: q['url'] = None
    h = q['head']
    if h.get('title') is not None: h['title'] = _tr(h['title'], D, manque)
    for m in h.get('metas', []):
        if m['key'] in META_TR: m['content'] = _tr(m['content'], D, manque)
        elif m['key'] == 'og:locale': m['content'] = 'en_GB'
        elif m['key'] == 'og:url' and nouvelle: m['content'] = (C.LIVE_PRO + cible[4:]) if cible.startswith('/pro') else C.LIVE + cible
    if nouvelle:
        host = lambda path: (C.LIVE_PRO + (path[4:] or '/')) if path.startswith('/pro') else C.LIVE + path
        h['canonical'] = host(cible)
        h['alternates'] = [{'hreflang': 'en', 'href': host(cible)}, {'hreflang': 'fr', 'href': host(p['path'])}]
        h['jsonld'] = []
        h['html_lang'] = 'en-GB'
    for c in q.get('crumb') or []:
        c['label'] = _tr(c['label'], D, manque)
        c['href'] = lien_en(c['href'], carte)
    for b in q.get('blocks', []):
        b['html'] = liens_html(traduire_html(b.get('html', ''), D, manque), carte)
    if q.get('body_html'):   # lettres d'information (e-mail tel qu'envoyé)
        q['body_html'] = liens_html(traduire_html(q['body_html'], D, manque), carte)
    if isinstance(q.get('crumb_text'), str): q['crumb_text'] = _tr(q['crumb_text'], D, manque)
    return q

def pages_traduites(pages, D=None):
    """Pages anglaises à ajouter (nouvelles) et à remplacer (en place). Utilisé par iso_core.load(traduites=True)."""
    D = charger() if D is None else D
    nouvelles, en_place, carte = plan(pages)
    ajout = [page_en(p, c, D, carte) for p, c in nouvelles]
    remplace = {p['path']: page_en(p, p['path'], D, carte, nouvelle=False) for p in en_place}
    return ajout, remplace, carte



def _head_segs(head_html):
    """Textes d'un <head> de page propre à la DA : titre et descriptions."""
    out = []
    for m in re.finditer(r'<title>(.*?)</title>', head_html or '', re.S): out.append(('title', m))
    for m in re.finditer(r'<meta\s+(?:name|property)="(?:description|og:title|og:description)"\s+content="([^"]*)"', head_html or ''): out.append(('meta', m))
    return out

def traduire_head(head_html, D, manque=None):
    import html as H
    def tr(m):
        t = H.unescape(m.group(1)); en = _tr(t, D, manque)
        return m.group(0).replace(m.group(1), H.escape(en, quote=True) if en is not t else m.group(1))
    head_html = re.sub(r'<title>(.*?)</title>', tr, head_html or '', flags=re.S)
    return re.sub(r'(?<=<meta )(?:name|property)="(?:description|og:title|og:description)"\s+content="([^"]*)"', tr, head_html)

# ---------------------------------------------------------------- pages anglaises construites
_D = None
_G = {}
def finir(html, B):
    """Page anglaise écrite par une DA : les libellés français restants (habillage, gabarit) sont traduits
    et les liens internes mènent aux pages anglaises (sauf le lien de langue « FR »)."""
    global _D, _G
    if _D is None:
        _D = charger()
        g = os.path.join(TR, 'gabarit.json')
        _G = {k: _D[k] for k in (json.load(open(g)) if os.path.exists(g) else []) if k in _D}
    import iso_core as C
    m = re.search(r'(<body\b[^>]*>)(.*)(</body>)', html, re.S)
    if m:
        # le contenu (<main>) est déjà traduit, page par page : on ne traduit ici que l'habillage autour,
        # plus, dans le <main>, les libellés écrits par les gabarits des DA (traductions_en/gabarit.json)
        body = traduire_html(m.group(2), _D, sauf=('main',))
        if _G: body = traduire_html(body, _G)
        # derniers libellés fixes des gabarits (fil d'Ariane et barre de l'espace adhérent)
        for a, b in (('>Espace adhérent<', '>Members’ area<'), ('aria-label="Espace adhérent"', 'aria-label="Members’ area"'),
                     ('aria-label="Fil d’Ariane"', 'aria-label="Breadcrumb"'), ('>Partager<', '>Share<')):
            body = body.replace(a, b)
        html = html[:m.start(2)] + body + html[m.end(2):]
    return liens_html(html, C.EN_CARTE, re.escape(B))

# ---------------------------------------------------------------- commandes
def collecte():
    pages, _ = _brut()
    nouvelles, en_place, carte = plan(pages)
    acc = {}
    for p, c in nouvelles: page_en(p, c, {}, carte, acc)
    for p in en_place: page_en(p, p['path'], {}, carte, acc, nouvelle=False)
    n_pages = len(acc)
    # pages propres aux DA et habillage : textes du HTML construit (FR) — corps entier, hors scripts
    for site in ('da46', 'da40'):
        d = C.site_dir(site)
        for rel in DA_PAGES_FR:
            f = os.path.join(d, *[x for x in rel.strip('/').split('/') if x], 'index.html')
            if os.path.exists(f):
                doc = open(f, encoding='utf-8').read()
                body = re.search(r'<body[^>]*>(.*)</body>', doc, re.S)
                if body: collecter_html(body.group(1), acc)
                hd = re.search(r'<head>(.*)</head>', doc, re.S)
                if hd: traduire_head(hd.group(1), {}, acc)
        # habillage des pages de contenu (en-tête, pied, barre de l'espace adhérent) : un échantillon par gabarit
        for rel in ECHANTILLON_HABILLAGE:
            f = C.out_file(site, rel)
            if os.path.exists(f):
                html = open(f, encoding='utf-8').read()
                html = re.sub(r'<main\b.*?</main>', '', html, flags=re.S)
                body = re.search(r'<body[^>]*>(.*)</body>', html, re.S)
                if body: collecter_html(body.group(1), acc)
    old = json.load(open(FR_F, encoding='utf-8')) if os.path.exists(FR_F) else {}
    old.update(acc)
    os.makedirs(TR, exist_ok=True)
    json.dump(old, open(FR_F, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    D = charger()
    reste = {k: v for k, v in old.items() if k not in D}
    print('pages nouvelles %d · pages anglaises restées en français %d · segments %d (pages %d) · à traduire %d · mots ≈ %d' % (
        len(nouvelles), len(en_place), len(old), n_pages, len(reste), sum(len(LETTRE.findall(re.sub(r'<[^>]+>', ' ', v))) for v in reste.values())))

# pages construites en français par les DA (hors contenu iso), traduites à /en + chemin
DA_PAGES_FR = ['/', '/le-syndicat', '/la-cave-des-bordeaux', '/location-de-salles', '/vous-etes', '/toutes-les-pages', '/plan-site', '/404']
# pages propres aux DA (absentes du site actuel) : leur version anglaise est à /en + chemin
DA_SEULES = ['/le-syndicat', '/la-cave-des-bordeaux', '/location-de-salles', '/vous-etes', '/toutes-les-pages']
ECHANTILLON_HABILLAGE = ['/contact', '/cepages/malbec', '/pro', '/pro/contact', '/pro/syndicat/chiffres-cles', '/actualites', '/12243-2']

def lots(n):
    fr = json.load(open(FR_F, encoding='utf-8')); D = charger()
    reste = sorted(((k, v) for k, v in fr.items() if k not in D), key=lambda kv: kv[1])
    d = os.path.join(TR, 'lots'); os.makedirs(d, exist_ok=True)
    for f in glob.glob(os.path.join(d, '*.fr.json')): os.remove(f)
    poids = lambda v: len(v) + 40
    total = sum(poids(v) for _, v in reste); cible = total / n
    i, cur, buf = 1, 0, {}
    for k, v in reste:
        buf[k] = v; cur += poids(v)
        if cur >= cible and i < n:
            json.dump(buf, open(os.path.join(d, 'lot%02d.fr.json' % i), 'w', encoding='utf-8'), ensure_ascii=False, indent=0); i += 1; cur = 0; buf = {}
    if buf: json.dump(buf, open(os.path.join(d, 'lot%02d.fr.json' % i), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(reste), 'segments en', i, 'lots dans', d)

def fusion():
    D = charger(); d = os.path.join(TR, 'lots'); fr = json.load(open(FR_F, encoding='utf-8')); n = 0; bad = []
    for f in sorted(glob.glob(os.path.join(d, 'lot*.en*.json'))):
        try: lot = json.load(open(f, encoding='utf-8'))
        except ValueError as e: print('illisible :', f, e); continue
        for k, v in lot.items():
            if k not in fr or not isinstance(v, str) or not v.strip(): bad.append(k); continue
            # les balises doivent survivre à la traduction (mêmes balises, mêmes liens et images)
            tags = lambda s: (sorted(re.findall(r'<(/?[a-z0-9]+)', s)), sorted(re.findall(r'(?:href|src)="[^"]*"', s)))
            if tags(fr[k]) != tags(v): bad.append(k); continue
            D[k] = v; n += 1
    json.dump(D, open(EN_F, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    print('%d traductions versées · %d refusées (balises ou liens modifiés)' % (n, len(bad)))
    if bad: json.dump(bad, open(os.path.join(TR, 'refus.json'), 'w'), indent=0)

def etat():
    fr = json.load(open(FR_F, encoding='utf-8')); D = charger()
    print('segments %d · traduits %d · reste %d' % (len(fr), sum(1 for k in fr if k in D), sum(1 for k in fr if k not in D)))

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'etat'
    {'collecte': collecte, 'fusion': fusion, 'etat': etat}.get(cmd, lambda: lots(int(sys.argv[2])))()
