# DA 53 · nouvelles photos du Drive client (Emma Tournier, vendanges et chai, 6 nov. 2026) dans les en-têtes des pages.
# Les photos de la DA utilisées par les gabarits sont remplacées par les nouvelles, avec leur texte alternatif.
import re, html
import chrome_da40 as K

REMPLACE = {   # photo de la DA -> nouvelle photo
    'c_vignoble_03_raisin': 'n_v107',                    # en-tête par défaut de l'espace adhérent
    'c_vignoble_recolte_main_12_favoreat': 'n_v013',     # actualités de l'espace adhérent
    'c_vin_010_cuve': 'n_e068',                          # boîte à outils
    'c_vignoble_02_raisin': 'n_v114',                    # règlements et formulaires
    'c_vignoble_06_raisin': 'n_v025',                    # GDON
    'c_vigneron_03_vigneron': 'n_v109',                  # délégués de secteur
    'c_vignoble_brouillard_crepuscule_01_favoreat': 'n_v130',   # L'Info des Bordeaux
}

def _img(m, lang='fr'):
    tag = m.group(0)
    k = re.search(r'/_da/img/([a-z0-9_]+)\.\w+"', tag)
    if not k or k.group(1) not in REMPLACE: return tag
    new = REMPLACE[k.group(1)]
    im = K._images().get(new, {})
    alt = im.get('alt_en' if lang == 'en' else 'alt') or im.get('alt', '')
    tag = re.sub(r'src="[^"]*"', 'src="%s"' % K.img_url(new), tag, count=1)
    tag = re.sub(r'\s(?:width|height)="\d+"', '', tag)
    return re.sub(r'alt="[^"]*"', 'alt="%s"' % html.escape(alt, quote=True), tag, count=1) if 'alt="' in tag else tag

def apres_page(p, cls, main, lang='fr'):
    return cls, re.sub(r'<img\b[^>]*>', lambda m: _img(m, lang), main)
