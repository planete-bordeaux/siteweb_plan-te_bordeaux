# DA 54 · traductions anglaises des textes ajoutés aux pages de la DA (corrections du 1er déc. 2026).
# Comme fusion53_salles._inscrire_en : les segments nouveaux reçoivent leur traduction dans le dictionnaire chargé
# par build_da40 (D_EN, en mémoire, sans toucher aux clés existantes) avant que la page anglaise soit produite.
import sys
import traduction_en as T

def inscrire(main, pairs):
    D = getattr(sys.modules.get('__main__'), 'D_EN', None)
    if not isinstance(D, dict): return
    ex = {T.norm(fr): en for fr, en in pairs}
    longs = sorted(((T.norm(fr), en) for fr, en in pairs if len(fr) >= 12), key=lambda x: -len(x[0]))
    manque = {}
    T.traduire_html(main, D, manque)
    for k, t in manque.items():
        n = T.norm(t)
        en = ex.get(n)
        if en is None:
            out = n
            for fr, e in longs:
                if fr in out: out = out.replace(fr, e)
            en = out if out != n else None
        if en: D.setdefault(k, en)
