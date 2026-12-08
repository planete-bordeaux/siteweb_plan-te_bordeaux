// Index de la recherche de l'en-tête (_da/index-fr.json, index-en.json), complété à la construction : en plus des
// titres des pages, les rubriques de chaque page (intertitres h2/h3, surtitres, cartes qui mènent à une section),
// pour qu'une recherche « base documentaire » ouvre la page Espace pro à l'endroit des documents.
// Entrée : [libellé, adresse, titre de la page] ; une rubrique a une adresse avec ancre :
//   - #id de la rubrique, de la carte (href="#…") ou de la section dont elle est le titre ;
//   - sinon un fragment de texte (#:~:text=…), compris par les navigateurs : la page défile jusqu'au texte.
// Aucun id n'est ajouté aux pages (le contrôle d'iso compare les attributs).

const VIDES = new Set(['area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr']);
const IGNORES = /<(script|style|svg|template|noscript)\b[^>]*>[\s\S]*?<\/\1\s*>|<!--[\s\S]*?-->/gi;
const BALISE = /<(\/?)([a-z][a-z0-9]*)\b([^>]*?)(\/?)>|([^<]+)/gi;
// Surtitres (« BASE DOCUMENTAIRE » au-dessus d'un titre) : classes kick53, kk54, ok54, eyebrow…
const SURTITRE = /(?:^|\s)(?:kick\w*|kk\w*|ok54|eyebrow\w*|surtitre\w*)(?:\s|$)/;
// Habillage commun (en-tête, menu, recherche, pied) : déjà dans toutes les pages, pas des rubriques.
const HABILLAGE = new Set(['header', 'nav', 'footer', 'aside', 'dialog', 'form']);
const IDS_HABILLAGE = new Set(['search', 'menu', 'fiche']);
// Conteneurs de toute la page : pas une ancre de rubrique.
const IDS_GENERIQUES = new Set(['contenu', 'main', 'top', 'page', 'app', 'content']);
// Libellé présent dans plus de pages que cela : formule du gabarit (« Partager », « À lire aussi »…).
const MAX_PAGES = 25;
// Pages de liste (archives paginées, auteurs, catégories) : leurs « rubriques » sont les titres des articles listés,
// déjà dans l'index avec leur propre page.
const LISTE = /\/(page\/\d+|author\/|category\/|tag\/)/;
// Titre de page en contexte, sans le nom du site.
const contexte = (t) => t.replace(/\s*[|–-]\s*Planète Bordeaux\s*$/i, '').trim();

const ENTITES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', rsquo: '’', lsquo: '‘', laquo: '«', raquo: '»', hellip: '…', ndash: '–', mdash: '—', eacute: 'é', egrave: 'è', agrave: 'à', ccedil: 'ç', ecirc: 'ê', ocirc: 'ô', icirc: 'î', ucirc: 'û' };
const texte = (s) => s.replace(/&(#x[0-9a-f]+|#\d+|\w+);/gi, (t, c) => {
  if (c[0] === '#') return String.fromCodePoint(c[1] === 'x' || c[1] === 'X' ? parseInt(c.slice(2), 16) : +c.slice(1));
  return ENTITES[c.toLowerCase()] ?? t;
});
const attr = (attrs, nom) => {
  const m = attrs.match(new RegExp('\\s' + nom + '\\s*=\\s*(?:"([^"]*)"|\'([^\']*)\')', 'i'));
  return m ? texte(m[1] ?? m[2] ?? '') : null;
};
const propre = (s) => s.replace(/\s+/g, ' ').trim();
export const norme = (s) => propre(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’']/g, "'");
const fragment = (s) => '#:~:text=' + encodeURIComponent(s).replace(/-/g, '%2D').replace(/'/g, '%27');

/** Rubriques d'une page : [{ libelle, ancre }], dans l'ordre, sans doublon. */
export function rubriques(html) {
  const body = html.slice(Math.max(0, html.search(/<body\b/i))).replace(IGNORES, ' ');
  const ids = new Set();
  for (const m of body.matchAll(/\sid\s*=\s*"([^"]+)"/gi)) ids.add(m[1]);
  const pile = []; // { nom, id, titre (la section a déjà son titre), habillage }
  const out = [];
  const vus = new Set();
  let cible = null; // élément dont on recueille le texte : { nom, profondeur, libelle, ancre, premier }
  const ajoute = (libelle, ancre) => {
    libelle = propre(libelle);
    if (libelle.length < 3 || libelle.length > 90 || !/\p{L}/u.test(libelle)) return;
    const k = norme(libelle);
    if (vus.has(k)) return;
    vus.add(k);
    out.push({ libelle, ancre: ancre || fragment(libelle) });
  };
  for (const m of body.matchAll(BALISE)) {
    const [, ferme, nomBrut, attrs = '', auto, txt] = m;
    if (txt !== undefined) {
      if (cible) {
        const t = texte(txt);
        if (cible.premier) {
          // Carte : le premier morceau de texte (« Base documentaire », pas « Les documents → »).
          if (propre(t)) { cible.libelle = t; cible.premier = false; cible.fini = true; }
        } else if (!cible.fini) cible.libelle += t;
      }
      continue;
    }
    const nom = nomBrut.toLowerCase();
    if (ferme) {
      const i = pile.map((p) => p.nom).lastIndexOf(nom);
      if (i === -1) continue;
      if (cible && pile.length - 1 >= cible.profondeur && i <= cible.profondeur) {
        ajoute(cible.libelle, cible.ancre);
        cible = null;
      }
      pile.length = i;
      continue;
    }
    if (VIDES.has(nom) || auto) continue;
    const id = attr(attrs, 'id');
    const parent = pile[pile.length - 1];
    const habillage = Boolean(parent?.habillage) || HABILLAGE.has(nom) || (id && IDS_HABILLAGE.has(id));
    pile.push({ nom, id, titre: false, habillage });
    if (cible || habillage) continue;
    const classe = attr(attrs, 'class') || '';
    const href = nom === 'a' ? attr(attrs, 'href') : null;
    const estTitre = nom === 'h2' || nom === 'h3';
    const estSurtitre = (nom === 'p' || nom === 'span' || nom === 'div') && SURTITRE.test(classe);
    const estCarte = href && /^#[\w-]+$/.test(href) && ids.has(href.slice(1));
    if (!estTitre && !estSurtitre && !estCarte) continue;
    let ancre = null;
    if (estCarte) ancre = href;
    else if (id) ancre = '#' + id;
    else {
      // Section qui a un id et dont c'est le premier titre (ou surtitre) : on vise la section.
      for (let k = pile.length - 2; k >= 0; k--) {
        const p = pile[k];
        if (p.id && !IDS_GENERIQUES.has(p.id)) {
          if (!p.titre) ancre = '#' + p.id;
          break;
        }
      }
    }
    for (let k = pile.length - 2; k >= 0; k--) if (pile[k].id && !IDS_GENERIQUES.has(pile[k].id)) { pile[k].titre = true; break; }
    cible = { nom, profondeur: pile.length - 1, libelle: '', ancre, premier: Boolean(estCarte), fini: false };
  }
  return out;
}

/**
 * Index complet d'une langue. `base` : index des titres de pages livré avec la maquette ([titre, adresse]) ;
 * `pages` : [{ adresse, titre, html }] des pages de cette langue. Les pages hors de l'index de base (gabarits de
 * lettres, 404, variantes à paramètres) ne sont pas fouillées, sauf les pages créées dans le CMS (`nouvelle`).
 */
export function construitIndex(base, pages) {
  base = base.map(([t, a]) => [contexte(t) || t, a]);
  const titres = new Map(base.map(([t, a]) => [a, t]));
  const titresNormes = new Set(base.map(([t]) => norme(t)));
  const idx = base.map(([t, a]) => [t, a]);
  const candidats = [];
  const compte = new Map();
  for (const p of pages) {
    if (!titres.has(p.adresse)) {
      if (!p.nouvelle || !p.titre) continue;
      titres.set(p.adresse, p.titre);
      idx.push([p.titre, p.adresse]);
    }
    if (LISTE.test(p.adresse)) continue;
    const titre = contexte(titres.get(p.adresse));
    for (const r of rubriques(p.html)) {
      const k = norme(r.libelle);
      // Rubrique qui porte le titre d'une page (la page elle-même, un article mis en avant) : la page suffit.
      if (titresNormes.has(k)) continue;
      compte.set(k, (compte.get(k) || 0) + 1);
      candidats.push([r.libelle, p.adresse + r.ancre, titre, k]);
    }
  }
  for (const [libelle, adresse, titre, k] of candidats) if (compte.get(k) <= MAX_PAGES) idx.push([libelle, adresse, titre]);
  return idx;
}
