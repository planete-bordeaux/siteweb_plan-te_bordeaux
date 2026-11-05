#!/usr/bin/env python3
# DA 53 « selon les remarques d'Annabelle » (4 nov. 2026) : une DA de plus, construite comme la DA 40
# (même recopie iso, FR et EN, espace adhérent, contenu amélioré) avec les changements demandés :
# feuille style_da53.css, script script_da53.js et blocs « if FUSION » dans chrome_da40.py / build_da40.py.
#   python3 presentation/outils/recopie/build_da53.py      ->   maquettes/da53/
import os, sys, runpy
os.environ['PB_DA'] = 'da53'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [os.path.join(HERE, 'build_da40.py')] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
