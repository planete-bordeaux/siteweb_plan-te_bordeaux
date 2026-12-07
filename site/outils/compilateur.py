import copy
# Compilateur « page DA 54 → gabarit + contenu + schéma » pour le CMS (triaina.config.yml).
#
# On part du HTML déjà produit par la DA 54 (maquettes/da54, transformé comme en production) et on en tire :
#   - un contenu JSON (les textes, liens et images de la page, rangés par section et par liste) ;
#   - un gabarit : le même HTML où chaque valeur est remplacée par un repère ⟦…⟧, avec les repères d'édition
#     visuelle du CMS (data-triaina, data-triaina-item, data-triaina-list, data-triaina-offset, data-triaina-style) ;
#   - le schéma des champs (écrit ensuite dans triaina.config.yml).
# site/construire.mjs rend le gabarit avec le contenu : rendu avec le contenu d'origine, la page est identique
# à celle de la DA 54 (contrôle : site/outils/controle_iso.mjs).
#
# Repères du gabarit (chemins relatifs à l'élément de liste en cours, « . » = l'élément lui-même) :
#   ⟦s:chemin⟧ texte simple (échappé)      ⟦h:chemin⟧ texte riche (HTML tel quel)     ⟦a:chemin⟧ valeur d'attribut
#   ⟦p:chemin⟧ chemin complet (repères)     ⟦L:chemin|modèle⟧ liste : chaque élément rendu par son modèle
#   ⟦V:chemin⟧ variables de position et de style d'un élément de liste (dans l'attribut style)
#   ⟦W:chemin⟧ attributs data-triaina-<réglage> (posé dans data-triaina-vars, remplacé au rendu)
import re, html, copy, hashlib
from bs4 import BeautifulSoup, NavigableString, Tag, Comment

BLOCS = {'address', 'article', 'aside', 'blockquote', 'details', 'dialog', 'dd', 'div', 'dl', 'dt', 'fieldset', 'figcaption',
         'figure', 'footer', 'form', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'header', 'hr', 'li', 'main', 'nav', 'ol', 'p', 'pre',
         'section', 'table', 'tbody', 'thead', 'tfoot', 'tr', 'td', 'th', 'ul', 'summary', 'picture', 'video', 'audio', 'iframe',
         'select', 'textarea', 'input', 'button', 'label', 'caption', 'colgroup'}
CONTENUS = {'img', 'iframe', 'video', 'audio', 'picture', 'input', 'select', 'textarea', 'object', 'embed', 'canvas'}
IGNORES = {'script', 'style', 'svg', 'noscript', 'template', 'input', 'select', 'textarea', 'option', 'canvas', 'map'}
# texte riche du CMS : balises gardées par le nettoyage (src/lib/security/sanitize-html.ts)
RICHE_OK = {'br', 'strong', 'b', 'em', 'i', 'u', 's', 'a', 'span', 'small'}

NOMS = {'h1': ('titre', 'Titre'), 'h2': ('titre', 'Titre'), 'h3': ('sous_titre', 'Sous-titre'), 'h4': ('intertitre', 'Intertitre'),
        'h5': ('intertitre', 'Intertitre'), 'h6': ('intertitre', 'Intertitre'), 'p': ('texte', 'Texte'), 'li': ('element', 'Élément'),
        'figcaption': ('legende', 'Légende'), 'blockquote': ('citation', 'Citation'), 'a': ('lien', 'Lien'), 'button': ('bouton', 'Bouton'),
        'label': ('etiquette', 'Étiquette'), 'small': ('mention', 'Mention'), 'td': ('cellule', 'Cellule'), 'th': ('entete', 'En-tête'),
        'dt': ('terme', 'Terme'), 'dd': ('definition', 'Définition'), 'address': ('adresse', 'Adresse'), 'caption': ('legende', 'Légende'),
        'summary': ('resume', 'Résumé'), 'strong': ('texte', 'Texte'), 'b': ('texte', 'Texte'), 'em': ('texte', 'Texte'),
        'span': ('texte', 'Texte'), 'time': ('date', 'Date'), 'figure': ('figure', 'Figure'), 'legend': ('legende', 'Légende'),
        'option': ('option', 'Option')}
CLASSES_NOMS = {'lead': ('chapo', 'Chapô'), 'kick53': ('surtitre', 'Surtitre'), 'eyebrow': ('surtitre', 'Surtitre'), 'kicker': ('surtitre', 'Surtitre'),
                'sub': ('mention', 'Mention'), 'cr': ('credit', 'Crédit photo'), 'cr-m': ('credits', 'Crédits photo'), 'tag': ('etiquette', 'Étiquette'),
                'mt': ('meta', 'Information'), 'btn': ('bouton', 'Bouton'), 'crumb': ('fil', 'Fil d’Ariane')}
POSITION = {'name': 'decalage', 'label': 'Position (ordinateur)', 'type': 'object', 'collapsed': True,
            'description': "Glissez l'élément dans l'aperçu pour le placer ; 0, 0 = place normale.",
            'fields': [{'name': 'x', 'label': 'Horizontal (px)', 'type': 'number'}, {'name': 'y', 'label': 'Vertical (px)', 'type': 'number'}]}
STYLE = {'name': 'apparence', 'label': 'Style', 'type': 'object', 'collapsed': True,
         'fields': [{'name': 'taille', 'label': 'Taille', 'type': 'number', 'min': 60, 'max': 160, 'step': 5, 'unit': '%', 'slider': True},
                    {'name': 'largeur', 'label': 'Largeur du bloc', 'type': 'number', 'min': 120, 'max': 1400, 'step': 10, 'unit': 'px', 'slider': True},
                    {'name': 'hauteur', 'label': 'Hauteur minimale', 'type': 'number', 'min': 0, 'max': 1200, 'step': 10, 'unit': 'px', 'slider': True}]}


def _classes(t):
    c = t.get('class') or []
    return c if isinstance(c, list) else c.split()


def _ident(s, defaut='bloc'):
    s = html.unescape(s or '').lower()
    s = re.sub(r'[àâä]', 'a', s); s = re.sub(r'[éèêë]', 'e', s); s = re.sub(r'[îï]', 'i', s); s = re.sub(r'[ôö]', 'o', s)
    s = re.sub(r'[ùûü]', 'u', s); s = s.replace('ç', 'c').replace('œ', 'oe')
    s = re.sub(r'[^a-z0-9]+', '_', s).strip('_')
    if not s: s = defaut
    if s[0].isdigit(): s = 'b_' + s
    return s[:40]


def _texte(t):
    return re.sub(r'\s+', ' ', t.get_text(' ')).strip()


MAX_NIVEAUX = 8   # comme le CMS (src/lib/config/parse.ts, MAX_DEPTH)


class Portee:
    """Un objet du contenu (page, section, élément de liste) : ses champs, ses valeurs, ses noms déjà pris."""
    def __init__(self, niveau=1):
        self.champs, self.valeurs, self.pris = [], {}, {}
        self.niveau = niveau   # profondeur de ses champs dans le schéma (le CMS en accepte 8)

    def nom(self, base):
        n = self.pris.get(base, 0) + 1
        self.pris[base] = n
        return base if n == 1 else '%s_%d' % (base, n)

    def ajoute(self, base, label, champ, valeur):
        nom = self.nom(base)
        champ = dict(champ, name=nom, label=label if nom == base else '%s %s' % (label, nom.rsplit('_', 1)[1]))
        self.champs.append(champ)
        if valeur is not None: self.valeurs[nom] = valeur
        return nom


class Compilateur:
    def __init__(self, modeles=None, prefixe_modele='m', ignorer=None, attributs_images=('data-pv',)):
        self.modeles = modeles if modeles is not None else {}
        self.prefixe = prefixe_modele
        self.ignorer = ignorer or (lambda t: False)
        self.attr_images = attributs_images

    # ------------------------------------------------------------------ outils
    def _modele(self, html_modele):
        h = hashlib.sha1(html_modele.encode('utf-8')).hexdigest()[:8]
        mid = self.prefixe + h
        self.modeles[mid] = html_modele
        return mid

    @staticmethod
    def _signature(t):
        return (t.name, tuple(sorted(c for c in _classes(t) if not re.match(r'^(t-[a-z]|act54|is-|on-|c-|ic-)', c))))

    FEUILLES = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'figcaption', 'blockquote', 'a', 'button', 'label', 'span', 'b',
                'strong', 'em', 'i', 'small', 'td', 'th', 'dt', 'dd', 'address', 'caption', 'summary', 'time', 'legend', 'cite',
                'q', 'u', 's', 'sup', 'sub', 'abbr', 'mark', 'del', 'ins', 'code', 'div', 'font', 'center'}

    @staticmethod
    def _visible(t):
        """Texte visible : sans les textes pour lecteurs d'écran, les icônes ni les éléments masqués."""
        out = []
        for d in t.descendants:
            if isinstance(d, NavigableString) and not isinstance(d, Comment):
                ok = True
                for p in d.parents:
                    if p is t: break
                    if p.name in ('svg', 'script', 'style') or 'sr' in _classes(p) or p.get('aria-hidden') == 'true':
                        ok = False; break
                if ok: out.append(str(d))
        return re.sub(r'\s+', ' ', ''.join(out)).strip()

    def _est_feuille(self, t):
        """Élément de texte : du texte visible, aucun bloc ni média à l'intérieur, icônes seulement en bord."""
        if t.name not in self.FEUILLES: return False
        if t.name in ('div', 'center') and any(isinstance(c, Tag) and c.name != 'br' for c in t.children): return False
        if not self._visible(t): return False
        # carte en ligne (lien ou élément fait de plusieurs morceaux mis en forme) : on descend dans les morceaux
        morceaux = [c for c in t.children if isinstance(c, Tag) and c.name not in ('br', 'svg')
                    and (_classes(c) or any(isinstance(x, Tag) and x.name not in ('br',) for x in c.children))]
        if len(morceaux) >= 2 and not any(isinstance(c, NavigableString) and str(c).strip() for c in t.children): return False
        for d in t.descendants:
            if not isinstance(d, Tag): continue
            if (d.name in BLOCS or d.name in CONTENUS) and d.name not in ('button', 'label'): return False
            if d.name == 'svg' and d.parent is not t: return False
            if d.name in ('a', 'button') and t.name in ('a', 'button'): return False
        return True

    def _ignore(self, t):
        if t.name in IGNORES: return True
        c = _classes(t)
        if 'sr' in c or 'st' in c or 'today53' in c or t.has_attr('data-st') or t.get('aria-hidden') == 'true' and t.name != 'p':
            return True
        if t.name == 'form': return False
        return self.ignorer(t)

    def _nom(self, t):
        for c in _classes(t):
            if c in CLASSES_NOMS: return CLASSES_NOMS[c]
        return NOMS.get(t.name, ('texte', 'Texte'))

    # ------------------------------------------------------------------ feuilles
    def _feuille(self, t, portee, base=None):
        """Remplace le contenu de t par un repère ; renvoie le nom du champ."""
        nom_base, label = base or self._nom(t)
        enfants = [c for c in t.contents if not isinstance(c, Comment)]
        deco = [c for c in enfants if isinstance(c, Tag) and c.name in ('svg', 'i') and not _texte(c)]
        cible = t
        if deco:
            # texte mêlé à des icônes : on enveloppe la partie texte dans un <span> repéré
            idx = [i for i, c in enumerate(enfants) if c not in deco and (isinstance(c, Tag) or str(c).strip())]
            if not idx: return None
            a, b = idx[0], idx[-1]
            if any(c in deco for c in enfants[a:b + 1]): return None   # icône au milieu : on laisse tel quel
            run = enfants[a:b + 1]
            span = BeautifulSoup('<span></span>', 'html.parser').span
            run[0].insert_before(span)
            for c in run: span.append(c.extract())
            # espaces de bord : hors du champ
            if span.contents and isinstance(span.contents[0], NavigableString):
                s = str(span.contents[0]); st = s.lstrip()
                if st != s: span.insert_before(s[:len(s) - len(st)]); span.contents[0].replace_with(st)
            if span.contents and isinstance(span.contents[-1], NavigableString):
                s = str(span.contents[-1]); st = s.rstrip()
                if st != s: span.insert_after(s[len(st):]); span.contents[-1].replace_with(st)
            cible = span
        # tous les textes en texte riche (HTML) : un mot passé en gras reste du HTML au rendu
        valeur = ''.join(str(c) for c in cible.contents)
        champ = {'type': 'richtext', 'format': 'html', 'inline': True}
        marque = 'h'
        g, d = '', ''
        st = valeur.strip()
        if st != valeur and '<' not in valeur[:1] + valeur[-1:]:
            g = valeur[:len(valeur) - len(valeur.lstrip())]; d = valeur[len(valeur.rstrip()):]
            valeur = st
        nom = portee.ajoute(nom_base, label, champ, valeur)
        cible.clear()
        cible.append(NavigableString(g + '⟦%s:%s⟧' % (marque, nom) + d))
        self._marque(cible, nom)
        return nom

    @staticmethod
    def _marque(t, rep):
        nom, _, attr = rep.partition('@')
        tok = '⟦p:%s⟧' % nom + ('@' + attr if attr else '')
        old = t.get('data-triaina', '')
        t['data-triaina'] = (old + ' ' if old else '') + tok

    def _attribut(self, t, attr, portee, base, label, type_='string'):
        v = t.get(attr)
        if v is None: return None
        champ = {'type': type_}
        nom = portee.ajoute(base, label, champ, v)
        t[attr] = '⟦a:%s⟧' % nom
        self._marque(t, '%s@%s' % (nom, attr))
        return nom

    # ------------------------------------------------------------------ parcours
    def parcourt(self, t, portee):
        if not isinstance(t, Tag) or self._ignore(t): return
        nom_base = self._nom(t)
        if t.name == 'img':
            # srcset gardé tant que la photo ne change pas (site/construire.mjs compare à data-triaina-src0)
            if t.has_attr('srcset') and t.get('src'): t['data-triaina-src0'] = t['src']
            n = self._attribut(t, 'src', portee, 'image', 'Photo', 'image')
            if n and t.has_attr('alt'):
                self._attribut(t, 'alt', portee, n + '_alt', 'Texte alternatif')
            return
        if t.name == 'iframe':
            self._attribut(t, 'src', portee, 'video', 'Adresse de la vidéo ou de la carte', 'url')
            return
        for a in self.attr_images:
            if t.has_attr(a): self._attribut(t, a, portee, 'apercu', 'Photo d’aperçu', 'image')
        if self._est_feuille(t):
            if t.name == 'a' and t.has_attr('href'):
                n = self._feuille(t, portee, nom_base if nom_base[0] != 'texte' else ('lien', 'Lien'))
                if n: self._attribut(t, 'href', portee, n + '_adresse', 'Adresse du lien')
                return
            self._feuille(t, portee)
            return
        if t.name == 'a' and t.has_attr('href'):
            self._attribut(t, 'href', portee, 'lien', 'Adresse du lien')
        self._enfants(t, portee)

    BLOCS_CLASSES = {'prose', 'pp-prose', 'lp-main'}

    def _est_conteneur_blocs(self, t):
        return bool(self.BLOCS_CLASSES & set(_classes(t)))

    def _enfants(self, parent, portee):
        enfants = [c for c in parent.children if isinstance(c, Tag)]
        profond = portee.niveau + 2 > MAX_NIVEAUX   # trop profond pour une liste de plus : éléments un par un
        if not profond and self._est_conteneur_blocs(parent) and len(enfants) >= 1 and self._contigus(parent, enfants):
            # corps d'article : chaque élément est un bloc (paragraphe, image, encart…) d'une seule liste
            self._liste(parent, enfants, portee, nom='corps', label='Corps de la page (blocs)')
            return
        i = 0
        while i < len(enfants):
            c = enfants[i]
            if self._ignore(c): i += 1; continue
            # suite d'éléments de même forme : une liste
            j = i + 1
            sig = self._signature(c)
            while j < len(enfants) and self._signature(enfants[j]) == sig and not self._ignore(enfants[j]): j += 1
            run = enfants[i:j]
            if not profond and len(run) >= 2 and self._contigus(parent, run) and c.name not in ('br', 'hr', 'source', 'option', 'col', 'tr', 'td', 'th'):
                self._liste(parent, run, portee)
            else:
                for x in run: self.parcourt(x, portee)
            i = j

    @staticmethod
    def _contigus(parent, run):
        """Les éléments se suivent (seuls des espaces entre eux)."""
        a = run[0]
        n = a
        for b in run[1:]:
            n = n.next_sibling
            while n is not None and n is not b:
                if isinstance(n, Tag) or (isinstance(n, NavigableString) and str(n).strip() and not isinstance(n, Comment)):
                    return False
                n = n.next_sibling
            if n is None: return False
        return True

    def _nom_liste(self, run):
        c = _classes(run[0])
        base = None
        for x in c:
            if not re.match(r'^(t-[a-z]|act54|is-|on-)', x): base = x; break
        if not base: base = run[0].name
        nom = _ident(base)
        return 'liste_' + nom if nom in ('a', 'li', 'p', 'div', 'span', 'figure', 'article', 'section') else nom + 's' if not nom.endswith('s') else nom

    def _liste(self, parent, run, portee, nom=None, label=None):
        nom = portee.nom(nom or self._nom_liste(run))
        premier = _texte(run[0])[:40]
        items, schemas_items, mids = [], [], []
        for k, item in enumerate(run):
            sous = Portee(portee.niveau + 2)
            self.parcourt(item, sous)
            if item.name in ('a',) and False: pass
            item['data-triaina-item'] = '⟦p:.⟧'
            item['data-triaina-offset'] = '⟦p:decalage⟧'
            item['data-triaina-style'] = '⟦p:apparence⟧'
            item['data-triaina-vars'] = '⟦W:.⟧'
            item['style'] = (item.get('style', '') or '') + '⟦V:.⟧'
            mid = self._modele(str(item))
            mids.append(mid)
            v = dict(sous.valeurs); v['modele'] = mid
            items.append(v)
            schemas_items.append(sous.champs)
        # schéma de l'élément : union des champs de tous les éléments (le plus complet d'abord)
        schemas_items.sort(key=len, reverse=True)
        champs = []
        for sc in schemas_items: champs = fusionne(champs, sc)
        champs = [{'name': 'modele', 'label': 'Modèle', 'type': 'string', 'hidden': True}] + champs + [POSITION, STYLE]
        textes = [f['name'] for f in champs if f['type'] in ('string', 'richtext') and not f.get('hidden') and not f['name'].endswith(('_adresse', '_alt'))]
        # résumé d'un élément dans le formulaire : un titre ou un texte plutôt qu'un crédit photo
        resume = next((n for n in textes if re.match(r'(titre|texte|sous_titre|surtitre|chapo|element|lien)(_\d+)?$', n)), textes[0] if textes else None)
        champ = {'type': 'list', 'collapsed': True, 'item': {'type': 'object', 'fields': champs}}
        if resume: champ['summary'] = '{%s}' % resume
        portee.champs.append(dict(champ, name=nom, label=label or ('Liste « %s… »' % premier[:30] if premier else 'Liste')))
        portee.valeurs[nom] = items
        # dans le parent : un seul repère de liste à la place des éléments
        # séparateur entre éléments (espaces d'origine : ils comptent entre éléments en ligne)
        seps = []
        for x, y in zip(run, run[1:]):
            sep, n = '', x.next_sibling
            while n is not None and n is not y:
                if isinstance(n, NavigableString) and not isinstance(n, Comment): sep += str(n)
                n = n.next_sibling
            seps.append(sep)
        run[0].insert_before(NavigableString('⟦L:%s|%s|%s⟧' % (nom, mids[0], '¦'.join(seps))))
        # espaces entre éléments : gardés dans le modèle de séparation (on retire tout)
        n = run[0]
        fin = run[-1]
        while True:
            suivant = n.next_sibling
            n.extract()
            if n is fin: break
            n = suivant
        parent['data-triaina-list'] = '⟦p:%s⟧' % nom

    # ------------------------------------------------------------------ section racine
    def section(self, t, portee, nom=None, label=None):
        """Une section de premier niveau : un objet du contenu."""
        nom = portee.nom(nom or _ident(t.get('id') or (_classes(t) or [t.name])[0], 'section'))
        titre = t.find(['h1', 'h2'])
        titre = _texte(titre) if titre else ''   # lu avant que le texte ne soit remplacé par son repère
        sous = Portee(portee.niveau + 1)
        self.parcourt(t, sous)
        if not sous.champs:
            portee.pris[nom] -= 1
            return None
        lab = label or ('Section « %s »' % titre[:50] if titre else 'Section ' + nom)
        portee.champs.append({'name': nom, 'label': lab, 'type': 'object', 'collapsed': False, 'fields': sous.champs})
        portee.valeurs[nom] = sous.valeurs
        # préfixe des repères : les chemins de la section deviennent « nom.… »
        _prefixe(t, nom)
        return nom


def fusionne(a, b):
    """Union de deux listes de champs (même nom : objets et listes fusionnés, texte riche l'emporte)."""
    out = [copy.deepcopy(f) for f in a]
    idx = {f['name']: f for f in out}
    for f in b:
        g = idx.get(f['name'])
        if g is None:
            g = copy.deepcopy(f); out.append(g); idx[f['name']] = g; continue
        if g['type'] == 'object' and f['type'] == 'object':
            g['fields'] = fusionne(g['fields'], f['fields'])
        elif g['type'] == 'list' and f['type'] == 'list':
            g['item']['fields'] = fusionne(g['item']['fields'], f['item']['fields'])
        elif g['type'] != f['type'] and f['type'] in ('list', 'object'):
            garde = {k: g[k] for k in ('name', 'label')}     # une structure l'emporte sur un texte
            g.clear(); g.update(copy.deepcopy(f)); g.update(garde)
        elif g['type'] != f['type'] and g['type'] not in ('list', 'object'):
            ordre = ['richtext', 'text', 'image', 'url', 'string', 'seo_title', 'seo_description']
            if g['type'] in ordre and f['type'] in ordre and ordre.index(f['type']) < ordre.index(g['type']):
                garde = {k: g[k] for k in ('name', 'label')}
                g.clear(); g.update(copy.deepcopy(f)); g.update(garde)
    return out


def _prefixe(t, nom):
    """Préfixe les chemins des repères d'une section (hors modèles de liste, relatifs à leur élément)."""
    def fix(s):
        return re.sub(r'⟦([shapLVW]):([^⟧|]+)', lambda m: '⟦%s:%s' % (m.group(1), nom + '.' + m.group(2) if m.group(2) != '.' else nom), s)
    for d in [t] + list(t.descendants):
        if isinstance(d, NavigableString) and '⟦' in d:
            d.replace_with(fix(str(d)))
        elif isinstance(d, Tag):
            for k, v in list(d.attrs.items()):
                if isinstance(v, str) and '⟦' in v: d[k] = fix(v)
