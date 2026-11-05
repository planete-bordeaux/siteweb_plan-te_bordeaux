# DA 53 · en-tête selon les remarques d'Annabelle :
#  - menu et animations de la DA 40, sans le menu « Vous êtes… » (il passe sous les boutons du hero : « ça désengorge le menu ») ;
#  - test du menu épuré DA 48 : les sous-menus montrent un aperçu illustré de la page survolée ;
#  - bandeau horaires sous l'en-tête, sur toutes les pages, comme la DA 46.
import re, html
import chrome_da40 as K

B = K.B
esc = lambda s: html.escape(s or '', quote=True)

# aperçu des sous-menus : photo cliente (conforme Loi Evin) par page
APERCU = {
    '/le-syndicat': 'c_inst_batimentplanetebordeaux', '/pro/syndicat/presentation': 'c_inst_planete_bordeaux',
    '/pro/syndicat/services': 'c_vin_010_cuve', '/pro/syndicat/delegues-cantonaux': 'c_vigneron_03_vigneron',
    '/pro/syndicat/chiffres-cles': 'c_vignoble_brouillard_paysage_13_favoreat', '/syndicat/histoire': 'c_confrerie_399_gaye',
    '/en/who-are-we/history': 'c_confrerie_399_gaye', '/syndicat/nos-appellations': 'c_vignoble_06_raisin',
    '/en/who-are-we/our-appellations': 'c_vignoble_06_raisin', '/syndicat/partenaires': 'c_salle_01_voile', '/en/who-are-we/partners': 'c_salle_01_voile',
    '/cepages': 'c_vignoble_01_raisin', '/en/cepages': 'c_vignoble_01_raisin', '/millesimes': 'c_vignoble_recolte_main_12_favoreat',
    '/en/millesimes': 'c_vignoble_recolte_main_12_favoreat', '/accords-mets-vins': 'c_cave_06_cave', '/en/accords-mets-vins': 'c_cave_06_cave',
    '/vies-vignerons': 'c_vigneron_tournier26_19', '/en/vies-vignerons': 'c_vigneron_tournier26_19', '/lexique-mots-vin': 'c_cave_02_cave',
    '/actualites': 'c_confrerie_22_gaye', '/en/actualites': 'c_confrerie_22_gaye', '/agenda': 'c_salle_02_salle', '/en/agenda': 'c_salle_02_salle',
    '/contact': 'c_salle_01_voile', '/en/contact': 'c_salle_01_voile',
}

def bandeau(lang):
    T = lambda fr, en: en if lang == 'en' else fr
    poles = [('cave', 'var(--rouge)', T('La Cave', 'The Wine Shop'), '/la-cave-des-bordeaux'), ('salles', 'var(--rose)', T('Les salles', 'Venue hire'), '/location-de-salles'),
             ('syndicat', 'var(--sup)', T('Le Syndicat', 'The Syndicate'), '/le-syndicat'), ('capsules', 'var(--jaune)', T('Capsules', 'Capsules'), '/pro/services/service-capsules')]
    it = ''.join('<a class="hb53-i" href="%s%s" style="--c:%s"><i aria-hidden="true"></i><b>%s</b><span class="st" data-st="%s"><span class="lab">—</span><span class="txt"></span></span></a>' % (
        B, h, c, esc(l), k) for k, c, l, h in poles)
    return '<div class="hb53" aria-label="%s"><div class="wrap hb53-in"><span class="hb53-d">%s · <b class="today53"></b></span>%s</div></div>' % (
        T('Horaires du jour', 'Today’s opening hours'), T('Aujourd’hui', 'Today'), it)

def header53(h, lang):
    # « Vous êtes… » retiré du menu principal (reste dans le menu mobile)
    h = re.sub(r'\s*<div class="vous dd vp3">.*?</div>\s*</div>\s*(?=</nav>)', '\n  ', h, count=1, flags=re.S)
    # sous-menus : aperçu illustré de la page survolée
    def panel(m):
        inner = m.group(1)
        def lien(a):
            href = a.group(1); path = href[len(B):] if href.startswith(B) else href
            k = APERCU.get(path.split('#')[0])
            extra = ' data-pv="%s"' % esc(K.img_url(k)) if k else ''
            return a.group(0).replace('<a href="%s"' % href, '<a href="%s"%s' % (href, extra), 1)
        inner = re.sub(r'<a href="([^"]+)"[^>]*>', lien, inner)
        first = re.search(r'data-pv="([^"]+)"', inner)
        pv = '<div class="pv53" aria-hidden="true"><img src="%s" alt="" loading="lazy"><span></span></div>' % (first.group(1) if first else '')
        return '<div class="vpanel pv">' + '<div class="pv53-l">' + inner + '</div>' + pv + '</div>'
    h = re.sub(r'<div class="vpanel">(.*?)</div>(?=</div>)', panel, h, flags=re.S)
    return h.replace('</header>', '</header>\n' + bandeau(lang), 1)
