# DA 53 « selon les remarques d'Annabelle » : retouches page par page, branchées sur la construction de la DA 40.
# Chaque module fusion53_<partie>.py peut définir :
#   apres_page(p, cls, main, lang) -> (cls, main)   pour les pages de la recopie (p : la page de pages.json)
#   apres_da(path, main, lang)     -> main          pour les pages propres à la DA (/la-cave-des-bordeaux, /location-de-salles…)
# Les styles vont dans css53/<partie>.css (chargés après style_da40.css et style_da53.css).
import importlib, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))
PARTIES = ['fusion53_salles', 'fusion53_cave', 'fusion53_syndicat', 'fusion53_listes', 'fusion53_photos']
if os.environ.get('PB_DA') == 'da54': PARTIES.append('fusion54_arbo')   # DA 54 : l'arborescence du 23 nov., en dernier
_mods = None
def mods():
    global _mods
    if _mods is None:
        _mods = []
        for n in PARTIES:
            if os.path.exists(os.path.join(HERE, n + '.py')):
                _mods.append(importlib.import_module(n))
    return _mods

def apres_page(p, cls, main, lang='fr'):
    for m in mods():
        f = getattr(m, 'apres_page', None)
        if f: cls, main = f(p, cls, main, lang)
    return cls, main

def apres_da(path, main, lang='fr'):
    for m in mods():
        f = getattr(m, 'apres_da', None)
        if f: main = f(path, main, lang)
    return main

def css():
    return '\n'.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(os.path.join(HERE, 'css53', '*.css'))))
