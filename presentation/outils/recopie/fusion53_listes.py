# DA 53 · listes (actualités, agenda, accords mets et vins, news pro…), fiches cépages, millésimes.
# Remarques d'Annabelle :
#   « Actualités : je préfère DA40 mais intégrer les filtres de recherche à la verticale sur la droite ou gauche »
#   « Accords : DA40 plus facile à naviguer, mais ici aussi intégrer les filtres de recherche à la verticale… »
#   « Millésimes : DA46 très bien »  ·  « Cépages : … une autre mise en page encore plus simple »
# Pages iso : mise en page seulement. On garde l'ordre du DOM (suite des titres contrôlée par check_iso.py),
# on ne réécrit aucun texte ; seul ajout : l'intitulé du bouton qui replie les filtres sur mobile.
from bs4 import BeautifulSoup

LAB = {'fr': 'Rechercher et filtrer', 'en': 'Search and filter'}


def _s(h):
    return BeautifulSoup(h, 'html.parser')


def _addc(t, *c):
    if t is not None:
        t['class'] = list(dict.fromkeys((t.get('class') or []) + list(c)))


# ------------------------------------------------------------------ listes : filtres en colonne verticale
def _liste(main, lang):
    s = _s(main)
    flt = s.find('section', class_='flt')
    arch = s.find('section', class_='arch')
    if flt is None or arch is None:
        return main
    fin = flt.find(class_='flt-in')
    ain = arch.find(class_='arch-in')
    if fin is None or ain is None:
        return main
    note = arch.find(class_='flt-note')
    kind = [c for c in (arch.get('class') or []) if c != 'arch']
    lab = LAB.get(lang, LAB['fr'])
    multi = len(fin.select('.fgrp ul.chips')) > 1
    new = _s(
        '<section class="arch l53 %s"><div class="wrap l53-g">'
        '<aside class="lnav l53-f%s" aria-label="%s">'
        '<button class="lnav-t l53-t" type="button" aria-expanded="false" aria-controls="l53-fi">'
        '<svg class="ico" aria-hidden="true"><use href="#i-search"/></svg>%s'
        '<svg class="ico dn" aria-hidden="true"><use href="#i-down"/></svg></button>'
        '<div class="l53-fi" id="l53-fi"></div></aside>'
        '<div class="l53-m"></div></div></section>' % (' '.join(kind), ' multi' if multi else '', lab, lab))
    new.find(class_='l53-fi').append(fin.extract())
    m = new.find(class_='l53-m')
    m.append(ain.extract())
    if note is not None:
        m.append(note.extract())
    flt.replace_with(new)
    arch.decompose()
    return str(s)


# ------------------------------------------------------------------ fiche cépage, plus simple
def _cepage(main, lang):
    s = _s(main)
    hero = s.find('section', class_='cp-hero')
    if hero is not None:
        _addc(hero, 'cp53')
        st = hero.find(class_='cp-stamp')
        if st is not None:
            st.decompose()
        it = hero.find(class_='cp-intro')
        if it is not None:
            h1 = it.find('h1')
            if h1 is not None:
                # l'atout en Syne rouge (moins d'effets que le pinceau)
                for sp in h1.select('span.cp-edo'):
                    sp['class'] = ['cp53-at']
            # « Zone de production », « Description » : h4 + paragraphes regroupés en fiches côte à côte
            facts = []
            for h4 in it.find_all('h4', recursive=False):
                grp = [h4]
                n = h4.find_next_sibling()
                while n is not None and n.name not in ('h1', 'h2', 'h3', 'h4'):
                    grp.append(n)
                    n = n.find_next_sibling()
                facts.append(grp)
            if facts:
                box = s.new_tag('div')
                box['class'] = ['cp53-facts']
                facts[0][0].insert_before(box)
                for grp in facts:
                    d = s.new_tag('div')
                    d['class'] = ['cp53-fact']
                    for x in grp:
                        d.append(x.extract())
                    box.append(d)
    cross = s.find('section', class_='cp-cross')
    if cross is not None:
        # carrousel -> accès rapide en liste à petites vignettes (plus de flèches ni de défilement)
        cross['class'] = ['sec', 'cp-cross', 'cp53-x']
        ctr = cross.find(class_='ctr')
        if ctr is not None:
            ctr.decompose()
        tr = cross.find(class_='vis-track')
        if tr is not None:
            tr['class'] = ['cp53-xl']
            tr.attrs.pop('tabindex', None)
            w = s.new_tag('div')
            w['class'] = ['wrap']
            tr.wrap(w)
    return str(s)


def apres_page(p, cls, main, lang='fr'):
    tpl = p.get('tpl')
    if tpl == 'liste':
        main = _liste(main, lang)
        cls += ' l53-page'
    elif tpl == 'cepage':
        main = _cepage(main, lang)
        cls += ' cp53-page'
    elif tpl == 'millesimes':
        cls += ' ml53-page'
    return cls, main
