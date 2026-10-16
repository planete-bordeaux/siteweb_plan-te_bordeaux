NB=' '
p='da20_body.html'; b=open(p,encoding='utf-8').read()
old1='elle garde l’air de famille'+NB+': Syne en capitales pour les titres, le rouge de la charte,'
if old1 in b:
    b=b.replace(old1,'elle garde l’air de famille'+NB+': le rouge de la charte,')
    b=b.replace('Elle n’en reprend ni la mise en page, ni la typographie au pinceau, ni les bandeaux.','Elle n’en reprend ni la mise en page, ni les typographies, ni les bandeaux.')
import re
m=re.search(r'<p><b>Syne 800 en capitales</b>.*?</p>',b)
if m:
    b=b.replace(m.group(0),'<p><b>Schibsted Grotesk</b> pour tout le site'+NB+': titres en 700, en minuscules, serrés'+NB+'; texte en 400, 17'+NB+'px minimum'+NB+'; capitales espacées réservées aux petites étiquettes. Une seule famille, sobre et éditoriale, pour un rendu plus institutionnel. Aucun caractère pinceau'+NB+': le pinceau est une forme, pas une police.</p>')
assert 'Syne' not in b and 'Onest' not in b, [l for l in b.split('\n') if 'Syne' in l or 'Onest' in l]
open(p,'w',encoding='utf-8').write(b); print('fiche ok')
