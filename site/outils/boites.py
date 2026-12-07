#!/usr/bin/env python3
# Ajoute à triaina.config.yml les champs de position et de style des « boîtes » réglables hors listes (titres,
# paragraphes, citations, images, boutons : règle dans site/boites.mjs). Pour chaque boîte <champ> d'un gabarit,
# deux champs voisins masqués du formulaire : <champ>_decalage { x, y } et <champ>_apparence { taille, largeur, hauteur }.
# Ils se règlent dans l'aperçu du CMS (glisser, poignées, réglages de l'élément sélectionné).
# Sans effet sur le contenu (site/contenu) : un champ absent = place et taille normales. Relançable sans risque.
#   python3 site/outils/boites.py
import copy, json, os, subprocess, sys

import yaml

sys.path.insert(0, os.path.dirname(__file__))
from compilateur import POSITION, STYLE  # mêmes champs que les éléments de liste

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG = os.path.join(PROJ, 'triaina.config.yml')


class SansAlias(yaml.SafeDumper):
    def ignore_aliases(self, data): return True


def champ_cache(modele, nom):
    c = copy.deepcopy(modele)
    c['name'] = nom
    c['hidden'] = True
    return c


def ajoute(champs, chemin):
    """Insère <dernier>_decalage et <dernier>_apparence après le champ désigné ; False si le champ est introuvable."""
    parties = chemin.split('.')
    for p in parties[:-1]:
        f = next((x for x in champs if x['name'] == p), None)
        if not f or f.get('type') != 'object': return False
        champs = f['fields']
    nom = parties[-1]
    i = next((k for k, x in enumerate(champs) if x['name'] == nom), None)
    if i is None: return False
    noms = {x['name'] for x in champs}
    nouveaux = [champ_cache(POSITION, nom + '_decalage'), champ_cache(STYLE, nom + '_apparence')]
    nouveaux = [c for c in nouveaux if c['name'] not in noms]
    champs[i + 1:i + 1] = nouveaux
    return True


# Menu et pied de page (rendus par construire.mjs, fonction chrome) : rubriques du menu = éléments de liste (decalage,
# apparence, comme les autres listes) + leur colonne du pied (colonne_decalage / _apparence) ; blocs du pied réglables.
BLOCS_PIED = [('marque', 'lieu'), ('adresse', 'adresse'), ('telephone', 'email'), ('reseaux', 'reseaux'), ('mention', 'mention'),
              ('copyright', 'copyright'), ('liens_legaux', 'liens_legaux'), ('espace_adherent', 'espace_adherent')]


def commun(champs):
    n = 0
    menu = next((f for f in champs if f['name'] == 'menu'), None)
    if menu:
        rubrique = menu['item']['fields']
        noms = {f['name'] for f in rubrique}
        for c in [dict(copy.deepcopy(POSITION)), dict(copy.deepcopy(STYLE)),
                  champ_cache(POSITION, 'colonne_decalage'), champ_cache(STYLE, 'colonne_apparence')]:
            if c['name'] not in noms: rubrique.append(c); n += 1
        for f in rubrique:
            if f['name'] == 'colonne_decalage': f['label'] = 'Position de la colonne du pied de page'
    pied = next((f for f in champs if f['name'] == 'pied'), None)
    if pied:
        for bloc, apres in BLOCS_PIED:
            noms = {f['name'] for f in pied['fields']}
            if bloc + '_decalage' in noms: continue
            i = next((k for k, f in enumerate(pied['fields']) if f['name'] == apres), len(pied['fields']) - 1)
            pied['fields'][i + 1:i + 1] = [champ_cache(POSITION, bloc + '_decalage'), champ_cache(STYLE, bloc + '_apparence')]
            n += 1
    return n


def main():
    texte = open(CONFIG, encoding='utf-8').read()
    lignes = texte.split('\n')
    n = 0
    while lignes[n].startswith('#'): n += 1
    entete = '\n'.join(lignes[:n]) + '\n'
    cfg = yaml.safe_load(texte)
    liste = json.loads(subprocess.check_output(['node', os.path.join(PROJ, 'site', 'boites.mjs'), '--liste']))

    ajoutees, introuvables = 0, []
    for entree in cfg['content']:
        base = entree['path'].replace('site/contenu/', '')
        if entree['name'] == 'commun':
            ajoutees += commun(entree['fields'])
            continue
        if entree['type'] == 'file':
            if '{locale}' in base: continue
            gabarits = [base.replace('.json', '.html')]
        else:
            dossier = base.replace('{locale}', '')
            gabarits = [g for g in liste if g.startswith(dossier)]
        chemins = []
        for g in gabarits:
            for c in liste.get(g, []):
                if c not in chemins: chemins.append(c)
        for c in chemins:
            if ajoute(entree['fields'], c): ajoutees += 1
            else: introuvables.append(entree['name'] + ' › ' + c)

    open(CONFIG, 'w', encoding='utf-8').write(
        entete + yaml.dump(cfg, Dumper=SansAlias, allow_unicode=True, sort_keys=False, width=140, default_flow_style=False))
    print(f'{ajoutees} boîtes réglables dans la config', f'· {len(introuvables)} introuvables' if introuvables else '')
    for x in introuvables[:20]: print('  introuvable :', x)


if __name__ == '__main__':
    main()
