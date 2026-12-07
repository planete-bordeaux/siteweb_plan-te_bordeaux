// « Boîtes » réglables des pages DA 54 : titres, paragraphes, citations, images et boutons hors listes.
// Chacune reçoit une position libre (champ voisin <champ>_decalage = { x, y }) et un style réglable
// (<champ>_apparence = { taille, largeur, hauteur }), comme les éléments de liste (data-triaina-offset / -style).
// Règle unique, utilisée par site/construire.mjs (repères dans la page) et site/outils/boites.py (champs de la config).
//   node site/boites.mjs --liste   → { "<gabarit relatif à site/gabarits>": ["hero.titre", …] }

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const TEXTE = /^(h[1-6]|p|blockquote)$/;
const BALISE = /<(h[1-6]|p|blockquote|img|a)\b([^>]*?)(\/?)>/g;

/** Chemin du champ porté par la balise, ou null si elle n'est pas une boîte réglable. */
function champDe(nom, attrs) {
  if (/\sdata-triaina-(offset|item|list)=/.test(attrs)) return null;
  const rep = (attrs.match(/\sdata-triaina="([^"]*)"/) || [])[1];
  if (!rep) return null;
  const m = rep.match(/^⟦p:([a-z0-9_.]+)⟧(@[a-z]+)?/i);
  if (!m) return null;
  const [, chemin, attr] = m;
  if (TEXTE.test(nom)) return attr ? null : chemin;
  if (nom === 'img') return attr === '@src' ? chemin : null;
  if (nom === 'a') return attr === '@href' && /\sclass="[^"]*\bbtn\b/.test(attrs) ? chemin : null;
  return null;
}

/** Chemins des boîtes d'un gabarit (sans doublon, dans l'ordre de la page). */
export function boites(tpl) {
  const out = [];
  for (const m of tpl.matchAll(BALISE)) {
    const c = champDe(m[1], m[2]);
    if (c && !out.includes(c)) out.push(c);
  }
  return out;
}

/** Ajoute aux boîtes leurs repères de position et de style (⟦Y:…⟧ variables, ⟦Z:…⟧ attributs du style). */
export function marqueBoites(tpl) {
  return tpl.replace(BALISE, (tout, nom, attrs, ferme) => {
    const c = champDe(nom, attrs);
    if (!c) return tout;
    const style = /\sstyle="/.test(attrs) ? attrs.replace(/(\sstyle="[^"]*)"/, `$1⟦Y:${c}⟧"`) : `${attrs} style="⟦Y:${c}⟧"`;
    return `<${nom}${style} data-triaina-offset="⟦p:${c}_decalage⟧" data-triaina-style="⟦p:${c}_apparence⟧" data-triaina-vars="⟦Z:${c}⟧"${ferme}>`;
  });
}

if (process.argv[1] === fileURLToPath(import.meta.url) && process.argv.includes('--liste')) {
  const racine = path.join(path.dirname(fileURLToPath(import.meta.url)), 'gabarits');
  const communs = JSON.parse(fs.readFileSync(path.join(racine, '_communs.json'), 'utf8'));
  const out = {};
  const parcourt = (d) => {
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
      const f = path.join(d, e.name);
      if (e.isDirectory()) parcourt(f);
      else if (e.name.endsWith('.html')) {
        const tpl = fs.readFileSync(f, 'utf8').replace(/⟦I:(\w+)⟧/g, (_, k) => communs[k] ?? '');
        out[path.relative(racine, f)] = boites(tpl);
      }
    }
  };
  parcourt(racine);
  process.stdout.write(JSON.stringify(out));
}
