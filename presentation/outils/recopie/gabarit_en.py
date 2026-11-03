# Libellés de gabarit restés en français DANS le <main> des pages anglaises (titres de rubrique, boutons écrits par les DA).
# Ce sont des segments traduits (présents dans en.json) qui reviennent sur beaucoup de pages : on les liste dans
# traductions_en/gabarit.json, et traduction_en.finir() les traduit aussi dans le <main>.
import os, re, glob, json, collections
import traduction_en as T, iso_core as C
D = T.charger(); vu = collections.Counter(); txt = {}
for site in ('da46', 'da40'):
    root = C.site_dir(site)
    for f in glob.glob(os.path.join(root, 'en', '**', 'index*.html'), recursive=True) + glob.glob(os.path.join(root, 'pro', 'en', '**', 'index*.html'), recursive=True):
        h = open(f, encoding='utf-8').read(); m = re.search(r'<main\b.*?</main>', h, re.S)
        if not m: continue
        _, segs = T.segments_html(m.group(0))
        for k in {T.cle(t) for _, _, _, t in segs if T.cle(t) in D and D[T.cle(t)] != t}:
            vu[k] += 1
        for _, _, _, t in segs: txt[T.cle(t)] = t
G = sorted(k for k, n in vu.items() if n >= 20)
json.dump(G, open(os.path.join(T.TR, 'gabarit.json'), 'w'), indent=0)
for k in G: print(vu[k], '|', txt[k][:90], '=>', D[k][:60])
