#!/usr/bin/env node
// Construit le site Planète Bordeaux à partir de la DA 54 et des contenus modifiables dans le CMS Triaina.
//   node site/construire.mjs                 → site/sortie.nosync/
//   SORTIE=/chemin node site/construire.mjs  → ailleurs
// Node 18+, sans dépendance : tourne tel quel sur Railway à chaque enregistrement dans le CMS.
//
// 1. Chaque page de maquettes/da54 est transformée comme production/build_production.py (préfixe /da54 retiré,
//    adresses de l'ancien site réécrites, éléments de maquette retirés).
// 2. Les pages modifiables (site/contenu/**.json) sont rendues depuis leur gabarit (site/gabarits/**.html,
//    écrits par site/outils/extraire.py) : ⟦s:…⟧ texte, ⟦h:…⟧ texte riche, ⟦a:…⟧ attribut, ⟦p:…⟧ chemin du
//    champ (repères data-triaina du CMS), ⟦L:liste|modèle|séparateur⟧ liste d'éléments (site/gabarits/_modeles.json),
//    ⟦V:.⟧ et ⟦W:.⟧ position libre et style réglable de l'élément.
// 3. Sur toutes les pages, le menu et le pied de page sont refaits depuis site/contenu/commun/{fr,en}.json.
// 4. Médias du CMS (site/medias → /medias), robots.txt, sitemap.xml.
import fs from 'node:fs';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { marqueBoites } from './boites.mjs';
import { construitIndex } from './recherche.mjs';

const SITE = path.dirname(fileURLToPath(import.meta.url));
const PROJ = path.dirname(SITE);
const SRC = path.join(PROJ, 'maquettes', 'da54');
const OUT = path.resolve(process.env.SORTIE || path.join(SITE, 'sortie.nosync'));
const ORIGIN = 'https://www.planete-bordeaux.fr';
const TEXTE = ['.html', '.css', '.js', '.json', '.xml', '.txt', '.webmanifest', '.svg'];
const EXCLUS = new Set(['moderation-agenda', 'suivi-de-mes-propositions', 'en/moderation-agenda', 'en/suivi-de-mes-propositions']);
const ICLOUD = / \d+(\.\w+)?$/;   // doublons iCloud « index 2.html », « dossier 2 »

// ------------------------------------------------------------------ transformation (build_production.py)
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const HUB = /<a\b[^>]*\bclass="pb-hub"[^>]*>[\s\S]*?<\/a>/g; // l'ordre des attributs change sur les pages anglaises
const NOTE = /<p class="mq-note">[\s\S]*?<\/p>/g;
const LIEN_EXCLU = /<a [^>]*href="\/(?:en\/)?(?:moderation-agenda|suivi-de-mes-propositions)"[^>]*>[\s\S]*?<\/a>/g;
const PRO_ABS = /https?:\/\/pro\.planete-bordeaux\.fr(?=[/"'\s<?#]|$)/g;
const WWW_ABS = /https?:\/\/(?:www\.)?planete-bordeaux\.fr(?=[/"'\s<?#]|$)/g;
const TAG = /<(?:a|img|source|iframe|form|video|audio|embed|object|track|area)\b[^>]*>/gi;
const ATTR = new RegExp(`((?:href|src|srcset|data-src|data-srcset|poster|action|data-href)=["'])${esc(ORIGIN)}(?=/)`, 'g');
const CSSURL = new RegExp(`(url\\(["']?)${esc(ORIGIN)}(?=/)`, 'g');

function transforme(s, rel) {
  s = s.replaceAll('__ORIGIN__/da54', ORIGIN).replaceAll('__ORIGIN__', ORIGIN);
  s = s.replaceAll('data-base="/da54"', 'data-base=""').replaceAll("'/da54'", "''");
  s = s.replaceAll('/da54/', '/');
  s = s.replace(/(["'])\/da54(?=["'?#])/g, '$1/');
  s = s.replaceAll('pro.planete-bordeaux.frjet-', 'www.planete-bordeaux.fr/projet-');
  s = s.replace(PRO_ABS, ORIGIN + '/pro');
  s = s.replace(WWW_ABS, ORIGIN);
  if (rel.endsWith('.html')) {
    s = s.replace(HUB, '').replace(NOTE, '').replace(LIEN_EXCLU, '');
    s = s.replace(TAG, (t) => t.replace(ATTR, '$1'));
    s = s.replace(CSSURL, '$1');
  } else if (rel.endsWith('.css')) {
    s = s.replace(CSSURL, '$1');
  }
  return s;
}

// Position libre et style réglable (contrat du CMS, docs/EDITION-VISUELLE.md) : ajouté à la feuille de la DA.
const CSS_TRIAINA = `
/* CMS Triaina : taille réglable (zoom) et position libre (ordinateur seulement), voir site/LISEZMOI.md.
   Décalage non hérité : un élément dans un bloc décalé ne se décale pas deux fois. */
@property --triaina-x{syntax:'<length>';inherits:false;initial-value:0px}
@property --triaina-y{syntax:'<length>';inherits:false;initial-value:0px}
[data-triaina-taille]{zoom:calc(var(--triaina-taille,100) / 100)}
[data-triaina-largeur]{width:calc(var(--triaina-largeur) * 1px);max-width:none;box-sizing:border-box}
[data-triaina-hauteur]{min-height:calc(var(--triaina-hauteur) * 1px)}
@media (min-width:992px){[data-triaina-offset][style*="--triaina-"]{translate:calc(var(--triaina-x,0px) * 100 / var(--triaina-taille,100)) calc(var(--triaina-y,0px) * 100 / var(--triaina-taille,100))}}
/* Lettres d'information : le cadre prend la largeur de la lettre (tableaux de 810 px, comme sur pro.planete-bordeaux.fr) ;
   à 860 px, la lettre restait collée à gauche avec une bande blanche à droite. */
.mail-frame{max-width:810px}
.mail-frame table[width="810"]{margin-left:auto;margin-right:auto}
/* Titres : noir (et rouge pour les mots en accent), jamais le gris des paragraphes d'introduction. */
:is(.sh,.sh53,.pro54-h) p.t2{color:var(--ink)}
/* Salles : mention sous le téléphone (obligatoire, jamais utilisé pour de la publicité). */
.aide54{display:block;margin-top:6px;font-size:.8rem;line-height:1.4;color:var(--ink2)}
/* Sous-menus : --pb-dx (calculé par SOUS_MENUS) ramène vers la gauche ceux qui dépasseraient de l'en-tête (Les salles, Agenda). */
.nav .vous>.vpanel.pv{left:calc(-8px + var(--pb-dx,0px))}
@media (hover:hover) and (pointer:fine) and (min-width:1280px){.nav .vous:hover:has(>.vpanel.pv)::before{left:calc(-8px + var(--pb-dx,0px))}}
/* Recette responsive du 31 décembre 2026 */
.gal{grid-template-columns:minmax(0,1fr)}.art-g>*{min-width:0}
.gal img{max-width:100%!important}
.pp-tx,.pp-t{grid-template-columns:minmax(0,1fr)}.pp-t>*{min-width:0}
.mail-frame{overflow-x:auto}.mail-frame a[href^="mailto:"],.rw-tx a{overflow-wrap:anywhere}
img.nosrc,img[src=""]{display:none!important}
.art-vis:has(img[src=""]){display:none}
@media (max-width:767px){
 .mail-frame li>ul{padding-left:12px}
 input:not([type=checkbox]):not([type=radio]):not([type=submit]):not([type=button]),select,textarea{font-size:max(16px,1em)!important}
}
`;

// Sous-menus de l'en-tête : aucun panneau ne sort de l'écran, il s'aligne au plus sur le bord droit de l'en-tête.
const SOUS_MENUS = `
/* sous-menus : le panneau reste dans l'en-tête, quelle que soit la largeur de la fenêtre */
(function(){
 const ps=[...document.querySelectorAll('.nav .vous>.vpanel.pv')],act=document.querySelector('.hd-act');if(!ps.length||!act)return;
 const cale=()=>{const W=document.documentElement.clientWidth;if(W<1280)return;const max=Math.min(act.getBoundingClientRect().right,W-16);
  ps.forEach(p=>{const d=p.parentElement,l=Math.min(640,W*.92),x=d.getBoundingClientRect().left-8;d.style.setProperty('--pb-dx',Math.round(Math.min(0,Math.max(max-x-l,16-x)))+'px');});};
 cale();addEventListener('resize',cale);addEventListener('load',cale);document.fonts&&document.fonts.ready.then(cale);
})();
`;

// Cartes d'aperçu des articles et actus (listes, « actus de l'espace ») : titre et chapô limités à 120 caractères,
// coupés au mot, pour des blocs de même taille. Le CMS impose la même limite aux champs de ces cartes.
const LIMITE_CARTE = 120;
function coupeHtml(h, max = LIMITE_CARTE) {
  const toks = [...h.matchAll(/<[^>]+>|&[#\w]+;|[^<&]+/g)].map((m) => m[0]);
  const unites = []; // [indice du morceau, caractère ou entité]
  let avantEspace = true;
  toks.forEach((t, i) => {
    if (t[0] === '<') return;
    if (t[0] === '&') {
      const esp = t === '&nbsp;' || t === '&#160;';
      if (esp && avantEspace) return;
      unites.push([i, t]); avantEspace = esp; return;
    }
    for (const c of t.replace(/\s+/g, ' ')) {
      if (c === ' ' && avantEspace) continue;
      unites.push([i, c]); avantEspace = c === ' ';
    }
  });
  while (unites.length && (unites.at(-1)[1] === ' ' || unites.at(-1)[1] === '&nbsp;')) unites.pop();
  if (unites.length <= max) return h;
  const espace = (u) => u === ' ' || u === '&nbsp;' || u === '&#160;';
  let fin = max - 1;
  while (fin > max * 0.6 && !espace(unites[fin][1])) fin--;
  if (fin <= max * 0.6) fin = max - 1;
  while (fin > 0 && (espace(unites[fin - 1][1]) || /^[,;:.\-–—(«\[]$/.test(unites[fin - 1][1]))) fin--;
  const garde = new Map();
  for (let j = 0; j < fin; j++) garde.set(unites[j][0], (garde.get(unites[j][0]) ?? '') + unites[j][1]);
  const dernier = unites[fin - 1][0];
  return toks.map((t, i) => (t[0] === '<' ? t : (garde.get(i) ?? '') + (i === dernier ? '…' : ''))).join('');
}
const coupeTitreEtTexte = (bloc) => bloc
  .replace(/(<(h[2-4])\b[^>]*>)([\s\S]*?)(<\/\2>)/, (_, o, _b, inner, c) => o + coupeHtml(inner) + c)
  .replace(/(<p\b[^>]*>)([\s\S]*?)(<\/p>)/, (_, o, inner, c) => o + coupeHtml(inner) + c);
function limiteCartes(h) {
  return h
    .replace(/<div class="item [^"]*\bcard\b[^"]*"[^>]*>(?:(?!<div class="item )[\s\S])*?<div class="content">[\s\S]*?<\/div>/g, coupeTitreEtTexte)
    .replace(/<a class="rc"[^>]*>[\s\S]*?<\/a>/g, coupeTitreEtTexte);
}

// Contrôle d'âge : passé d'office dans l'aperçu du CMS (pages servies sous /apercu/<jeton>/), jamais sur le site.
const AGE = "if(sessionStorage.getItem('pb40-age')==='ok')";
const AGE_APERCU = "if(sessionStorage.getItem('pb40-age')==='ok'||/^\\/apercu\\//.test(location.pathname))";

// ------------------------------------------------------------------ rendu des gabarits
const lireJSON = (f, d = null) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return d; } };
const MODELES = lireJSON(path.join(SITE, 'gabarits', '_modeles.json'), {});
const COMMUNS = lireJSON(path.join(SITE, 'gabarits', '_communs.json'), {});   // blocs partagés : ⟦I:clé⟧
const e = (v) => String(v ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const ea = (v) => e(v).replace(/"/g, '&quot;');
const vide = (v) => v === undefined || v === null || v === '' || (Array.isArray(v) && !v.length);
const lit = (o, p) => (p === '.' || p === '' ? o : p.split('.').reduce((a, k) => (a == null ? undefined : a[k]), o));
const abs = (base, p) => (p === '.' ? base : base ? base + '.' + p : p);
const TOKEN = /⟦([shapLVWY]):([^⟧|]*)(?:\|([^⟧|]*))?(?:\|([^⟧]*))?⟧/g;

// champs de premier niveau d'un modèle (pour choisir le modèle d'un élément ajouté sans « modele »)
const CHAMPS_MODELE = {};
function champsModele(id) {
  if (!CHAMPS_MODELE[id]) {
    const s = new Set();
    for (const m of (MODELES[id] || '').matchAll(TOKEN)) if ('shaL'.includes(m[1]) && m[2] !== '.') s.add(m[2].split('.')[0]);
    CHAMPS_MODELE[id] = s;
  }
  return CHAMPS_MODELE[id];
}

// modèles déjà vus pour chaque liste (« groupe|chemin.*.liste »), relevés dans tous les contenus
const VUS = new Map();
function releve(groupe, o, p = '') {
  if (Array.isArray(o)) {
    const cle = groupe + '|' + p.replace(/\.\d+(?=\.|$)/g, '.*');
    for (const it of o) if (it && typeof it === 'object' && it.modele && MODELES[it.modele]) {
      if (!VUS.has(cle)) VUS.set(cle, new Set());
      VUS.get(cle).add(it.modele);
    }
    o.forEach((it, i) => releve(groupe, it, p ? p + '.' + i : String(i)));
  } else if (o && typeof o === 'object') {
    for (const [k, v] of Object.entries(o)) releve(groupe, v, p ? p + '.' + k : k);
  }
}

function modeleDe(item, defaut, groupe, chemin) {
  if (item && item.modele && MODELES[item.modele]) return item.modele;
  // élément ajouté dans le CMS : le modèle de cette liste qui couvre le mieux les champs remplis
  const remplis = Object.keys(item || {}).filter((k) => k !== 'modele' && !vide(item[k]));
  if (!remplis.length) return defaut;
  const cands = new Set([defaut, ...(VUS.get(groupe + '|' + chemin.replace(/\.\d+(?=\.|$)/g, '.*')) || [])]);
  let best = defaut, score = -Infinity;
  for (const id of cands) {
    if (!MODELES[id]) continue;
    const ch = champsModele(id);
    const s = remplis.filter((k) => ch.has(k)).length - 0.01 * [...ch].filter((k) => !remplis.includes(k)).length;
    if (s > score + 1e-9) { best = id; score = s; }
  }
  return best;
}

function variables(item) {
  const v = [];
  const d = item && item.decalage;
  if (d && (Number(d.x) || Number(d.y))) v.push(`--triaina-x:${Number(d.x) || 0}px`, `--triaina-y:${Number(d.y) || 0}px`);
  const a = item && item.apparence;
  if (a && typeof a === 'object') for (const [k, x] of Object.entries(a)) if (!vide(x) && /^[a-z][a-z0-9_-]*$/i.test(k)) v.push(`--triaina-${k}:${ea(x)}`);
  return v;
}

function rend(tpl, scope, base, groupe) {
  // attributs data-triaina-<réglage> du style réglable
  tpl = tpl.replace(/ data-triaina-vars="⟦W:([^⟧]*)⟧"/g, (_, p) => {
    const a = lit(scope, p)?.apparence;
    if (!a || typeof a !== 'object') return '';
    return Object.entries(a).filter(([k, x]) => !vide(x) && /^[a-z][a-z0-9_-]*$/i.test(k)).map(([k, x]) => ` data-triaina-${k}="${ea(x)}"`).join('');
  });
  // boîtes réglables hors listes (site/boites.mjs) : position et style dans les champs voisins <champ>_decalage / _apparence
  const boite = (p) => ({ decalage: lit(scope, p + '_decalage'), apparence: lit(scope, p + '_apparence') });
  tpl = tpl.replace(/ data-triaina-vars="⟦Z:([^⟧]*)⟧"/g, (_, p) => {
    const a = boite(p).apparence;
    if (!a || typeof a !== 'object') return '';
    return Object.entries(a).filter(([k, x]) => !vide(x) && /^[a-z][a-z0-9_-]*$/i.test(k)).map(([k, x]) => ` data-triaina-${k}="${ea(x)}"`).join('');
  });
  tpl = tpl.replace(TOKEN, (_, t, p, x, sep) => {
    switch (t) {
      case 's': return e(lit(scope, p));
      case 'a': return ea(lit(scope, p));
      case 'h': return String(lit(scope, p) ?? '');
      case 'p': return abs(base, p);
      case 'V': { const v = variables(lit(scope, p)); return v.length ? ';' + v.join(';') : ''; }
      case 'Y': { const v = variables(boite(p)); return v.length ? ';' + v.join(';') : ''; }
      case 'L': {
        const items = lit(scope, p);
        if (!Array.isArray(items)) return '';
        const chemin = abs(base, p);
        // séparateurs d'origine, position par position (le plus fréquent pour les éléments ajoutés)
        const seps = (sep || '').split('¦');
        const freq = {};
        for (const s of seps) freq[s] = (freq[s] || 0) + 1;
        const courant = Object.keys(freq).sort((m, n) => freq[n] - freq[m])[0] || '';
        return items.map((it, i) => (i ? seps[i - 1] ?? courant : '') + rend(MODELES[modeleDe(it, x, groupe, chemin)] || '', it || {}, chemin + '.' + i, groupe)).join('');
      }
      default: return '';
    }
  });
  return tpl;
}

const nettoie = (h) => h.replace(/ style=";/g, ' style="').replace(/ style=""/g, '')
  // photo remplacée dans le CMS : les variantes (srcset, sizes) de l'ancienne photo ne valent plus
  .replace(/<img\b[^>]*\sdata-triaina-src0="[^"]*"[^>]*>/g, (t) => {
    const src0 = t.match(/\sdata-triaina-src0="([^"]*)"/)[1];
    const src = (t.match(/\ssrc="([^"]*)"/) || [])[1];
    t = t.replace(/\sdata-triaina-src0="[^"]*"/, '');
    return src === src0 ? t : t.replace(/\s(?:srcset|sizes)="[^"]*"/g, '');
  })
  // encadré latéral d'un article resté vide (nouvel article) : pas de boîte vide
  .replace(/<aside class="prat art-side"[^>]*>[\s\S]*?<\/aside>/g, (a) => (/<(?:img|a)\b/.test(a) || a.replace(/<[^>]*>/g, '').trim() ? a : ''));

// ------------------------------------------------------------------ menu et pied de page
const SOUS_MENU = { fr: 'Sous-menu ', en: 'Submenu ' };
const COMMUN = { fr: lireJSON(path.join(SITE, 'contenu', 'commun', 'fr.json')), en: lireJSON(path.join(SITE, 'contenu', 'commun', 'en.json')) };
const couleur = (c) => `var(--${/^[a-z0-9-]+$/i.test(c || '') ? c : 'sup'})`;
const cible = (h) => (/^https?:/.test(h || '') ? ' target="_blank" rel="noopener"' : '');
const telHref = (t) => { const d = String(t || '').replace(/[^\d+]/g, ''); return d.startsWith('0') ? '+33' + d.slice(1) : d; };

// Repères du CMS sur le menu et le pied de page (chemins du contenu « commun ») : textes, liens, éléments de liste,
// position libre et style réglable (champs decalage / apparence des rubriques, <champ>_decalage / _apparence du pied).
const stylesAttrs = (a) => (a && typeof a === 'object' ? Object.entries(a).filter(([k, x]) => !vide(x) && /^[a-z][a-z0-9_-]*$/i.test(k)).map(([k, x]) => ` data-triaina-${k}="${ea(x)}"`).join('') : '');
function reglable(off, sty, decalage, apparence, style = '') {
  const v = variables({ decalage, apparence });
  const css = [style, ...v].filter(Boolean).join(';');
  return `${css ? ` style="${css}"` : ''} data-triaina-offset="${off}" data-triaina-style="${sty}"${stylesAttrs(apparence)}`;
}
const boiteCommune = (p, nom) => reglable(`pied.${nom}_decalage`, `pied.${nom}_apparence`, p[nom + '_decalage'], p[nom + '_apparence']);

function chrome(h, cur, lang) {
  const c = COMMUN[lang];
  if (!c) return h;
  const on = (x) => x === cur;
  const menu = Array.isArray(c.menu) ? c.menu : [];
  const fn = (s, re, f) => s.replace(re, f);
  const lien = (chemin) => `${chemin}.texte ${chemin}.lien@href`;
  // menu ordinateur
  h = fn(h, /(<nav\b[^>]*\bclass="nav"[^>]*)(>)(\s*)([\s\S]*?)(\s*)(<\/nav>)/, (_, o, gt, s1, __, s2, f) => o + ' data-triaina-list="menu"' + gt + s1 + menu.map((it, i) => {
    const m = `menu.${i}`;
    const kids = Array.isArray(it.sous_menu) ? it.sous_menu : [];
    const ac = on(it.lien) ? ' aria-current="page"' : '';
    const item = ` data-triaina-item="${m}"` + reglable(`${m}.decalage`, `${m}.apparence`, it.decalage, it.apparence);
    if (!kids.length) return `<a href="${ea(it.lien)}"${item} data-triaina="${lien(m)}"${ac}>${e(it.texte)}</a>`;
    const sub = kids.map((k, j) => `<a href="${ea(k.lien)}"${k.apercu ? ` data-pv="${ea(k.apercu)}"` : ''}${on(k.lien) ? ' aria-current="page"' : ''} style="--c:${couleur(it.couleur)}" data-triaina-item="${m}.sous_menu.${j}" data-triaina="${m}.sous_menu.${j}.lien@href"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg><span data-triaina="${m}.sous_menu.${j}.texte">${e(k.texte)}</span></a>`).join('');
    const pv = (kids.find((k) => k.apercu) || {}).apercu || '';
    return `<div class="vous dd${kids.some((k) => on(k.lien)) ? ' on' : ''}"${item}><a href="${ea(it.lien)}" data-triaina="${lien(m)}"${ac}>${e(it.texte)}</a><button class="vb" type="button" aria-expanded="false" aria-label="${ea(SOUS_MENU[lang] + (it.texte || ''))}"><svg class="ico"><use href="#i-down"/></svg></button><div class="vpanel pv"><div class="pv53-l" data-triaina-list="${m}.sous_menu">${sub}</div><div class="pv53" aria-hidden="true"><img src="${ea(pv)}" alt="" loading="lazy"><span></span></div></div></div>`;
  }).join('') + s2 + f);
  // menu mobile (textes et liens seulement : la position libre ne vaut que sur ordinateur)
  h = fn(h, /(<nav\b[^>]*aria-label="(?:Navigation mobile|Mobile navigation)"[^>]*>)([\s\S]*?)(<\/nav>)/, (_, o, __, f) => o + menu.map((it, i) => {
    const m = `menu.${i}`;
    const kids = Array.isArray(it.sous_menu) ? it.sous_menu : [];
    if (!kids.length) return `<a href="${ea(it.lien)}" data-triaina="${m}.lien@href"><span data-triaina="${m}.texte">${e(it.texte)}</span><svg class="ico"><use href="#i-arrow"/></svg></a>`;
    const m2 = kids.map((k, j) => [k, j]).filter(([k]) => !(k.lien === it.lien && [it.texte, 'Toutes les actualités', 'All the news'].includes(k.texte)))
      .map(([k, j]) => `<a href="${ea(k.lien)}" data-triaina="${lien(`${m}.sous_menu.${j}`)}">${e(k.texte)}</a>`).join('');
    return `<a class="has-sub" href="${ea(it.lien)}" data-triaina="${m}.lien@href"><span data-triaina="${m}.texte">${e(it.texte)}</span><svg class="ico"><use href="#i-arrow"/></svg></a><div class="m2">${m2}</div>`;
  }).join('') + f);
  // pied de page
  const p = c.pied || {};
  h = fn(h, /<footer class="ft54"[^>]*>[\s\S]*?<\/footer>/, (ft) => {
    ft = fn(ft, /(<a\b[^>]*class="ft54-brand"[^>]*)(>[\s\S]*?<span>)<b>[\s\S]*?<\/b><small>[\s\S]*?<\/small>/, (_, a, b) =>
      a + boiteCommune(p, 'marque') + b + `<b data-triaina="pied.nom">${e(p.nom)}</b><small data-triaina="pied.lieu">${e(p.lieu)}</small>`);
    ft = fn(ft, /<address>[\s\S]*?<\/address>/, () => `<address data-triaina="pied.adresse"${boiteCommune(p, 'adresse')}>${p.adresse || ''}</address>`);
    ft = fn(ft, /<p class="tel">[\s\S]*?<\/p>/, () => `<p class="tel"${boiteCommune(p, 'telephone')}><span>${p.accueil ? `<b data-triaina="pied.accueil">${e(p.accueil)}</b> · ` : ''}<a href="tel:${ea(telHref(p.telephone))}" data-triaina="pied.telephone">${e(p.telephone)}</a></span>${p.email ? `<span><a href="mailto:${ea(p.email)}" data-triaina="pied.email">${e(p.email)}</a></span>` : ''}</p>`);
    ft = fn(ft, /<p class="soc54">[\s\S]*?<\/p>/, () => `<p class="soc54" data-triaina-list="pied.reseaux"${boiteCommune(p, 'reseaux')}>${(p.reseaux || []).map((r, k) => `<a href="${ea(r.lien)}" target="_blank" rel="noopener" data-triaina-item="pied.reseaux.${k}" data-triaina="${lien(`pied.reseaux.${k}`)}">${e(r.texte)}</a>`).join('')}</p>`);
    ft = fn(ft, /(<div class="ft54-cols ft54-m">)[\s\S]*?(<\/div>)(?=\s*<\/div>\s*<p class="evin")/, (_, a, b) => a + menu.map((m, i) =>
      `<div${reglable(`menu.${i}.colonne_decalage`, `menu.${i}.colonne_apparence`, m.colonne_decalage, m.colonne_apparence)}><h3><a href="${ea(m.lien)}" data-triaina="${lien(`menu.${i}`)}">${e(m.texte)}</a></h3><ul>${(m.sous_menu || []).map((k, j) => `<li><a href="${ea(k.lien)}"${cible(k.lien)} data-triaina="${lien(`menu.${i}.sous_menu.${j}`)}">${e(k.texte)}</a></li>`).join('')}</ul></div>`).join('') + b);
    ft = fn(ft, /<p class="evin">[\s\S]*?<\/p>/, () => `<p class="evin" data-triaina="pied.mention"${boiteCommune(p, 'mention')}>${e(p.mention)}</p>`);
    ft = fn(ft, /(<div class="wrap ft54-legal">)<span>[\s\S]*?<\/span>/, (_, a) => `${a}<span data-triaina="pied.copyright"${boiteCommune(p, 'copyright')}>${e(p.copyright)}</span>`);
    ft = fn(ft, /(<div class="wrap ft54-legal">[\s\S]*?<nav\b[^>]*)(>)[\s\S]*?(<\/nav>)/, (_, a, gt, b) => a + ' data-triaina-list="pied.liens_legaux"' + boiteCommune(p, 'liens_legaux') + gt + (p.liens_legaux || []).map((l, k) => `<a href="${ea(l.lien)}" data-triaina-item="pied.liens_legaux.${k}" data-triaina="${lien(`pied.liens_legaux.${k}`)}">${e(l.texte)}</a>`).join('') + b);
    ft = fn(ft, /(<p class="ft54-bt"><a\b[^>]*)(>\s*<svg[\s\S]*?<\/svg>)[^<]*(<\/a>)/, (_, a, b, d) => a + boiteCommune(p, 'espace_adherent') + b + `<span data-triaina="pied.espace_adherent">${e(p.espace_adherent)}</span>` + d);
    return ft;
  });
  return h;
}

// ------------------------------------------------------------------ pages modifiables
function pagesModifiables() {
  const pages = new Map();   // dossier de la page (rel) → { doc, gabarit, groupe }
  const ajoute = (fichier, groupe, gabDefaut, urlDefaut) => {
    const doc = lireJSON(fichier);
    if (!doc || typeof doc !== 'object') { console.warn('  contenu illisible :', path.relative(PROJ, fichier)); return; }
    let url = typeof doc.url === 'string' && doc.url.trim() ? doc.url.trim() : urlDefaut;
    if (!url) return;
    const rel = url.split(/[?#]/)[0].replace(/^\/+|\/+$/g, '');
    if (rel.split('/').some((s) => s === '..' || s === '.') || rel.includes('\\')) { console.warn('  adresse refusée :', url); return; }
    let gab = fichier.replace(path.join(SITE, 'contenu'), path.join(SITE, 'gabarits')).replace(/\.json$/, '.html');
    let nouveau = false;
    if (!fs.existsSync(gab)) { if (!gabDefaut || !fs.existsSync(gabDefaut)) return; gab = gabDefaut; nouveau = true; }
    releve(groupe, doc);
    pages.set(rel, { doc, gab, groupe, nouveau, url: '/' + rel });
  };
  const dir = (d) => (fs.existsSync(d) ? fs.readdirSync(d).filter((f) => f.endsWith('.json') && !ICLOUD.test(f.replace(/\.json$/, ''))) : []);
  for (const lang of ['fr', 'en']) {
    const d = path.join(SITE, 'contenu', 'pages', lang);
    for (const f of dir(d)) ajoute(path.join(d, f), 'pages/' + lang + '/' + f);
  }
  for (const coll of ['articles', 'flashs', 'lettres_pro', 'pages_recentes']) for (const lang of ['fr', 'en']) {
    const d = path.join(SITE, 'contenu', coll, lang);
    const defaut = path.join(SITE, 'gabarits', coll, lang, '_modele.html');
    for (const f of dir(d)) {
      const slug = f.replace(/\.json$/, '');
      ajoute(path.join(d, f), coll, defaut, (lang === 'en' ? '/en' : '') + '/actualites/' + slug.replace(/--/g, '-'));
    }
  }
  return pages;
}

function rendPage(pg) {
  // titre d'onglet laissé vide (nouvel article) : le titre du contenu
  const doc = vide(pg.doc.seo?.title) && !vide(pg.doc.titre) ? { ...pg.doc, seo: { ...(pg.doc.seo || {}), title: pg.doc.titre } } : pg.doc;
  let h = rend(marqueBoites(fs.readFileSync(pg.gab, 'utf8').replace(/⟦I:(\w+)⟧/g, (_, k) => COMMUNS[k] ?? '')), doc, '', pg.groupe);
  if (pg.nouveau) {
    // gabarit d'un autre article : adresse canonique de celui-ci, sans versions dans d'autres langues
    h = h.replace(/<link href="[^"]*" rel="canonical"\/>/, `<link href="${ea(ORIGIN + pg.url)}" rel="canonical"/>`)
      .replace(/<link href="[^"]*" hreflang="[^"]*" rel="alternate"\/>\n?/g, '')
      .replace(/(<meta content=")[^"]*(" property="og:url"\/>)/, `$1${ea(ORIGIN + pg.url)}$2`);
  }
  return nettoie(h);
}

// ------------------------------------------------------------------ balises de partage et données structurées
// Complète le <head>, jamais le texte des pages : adresse canonique et Open Graph là où ils manquent ; sur l'accueil (FR, EN),
// l'image de partage et le JSON-LD. Ce n'est pas un média : une organisation et son site, avec les coordonnées du pied de page.
const PARTAGE = ORIGIN + '/medias/partage/accueil.jpg';
// Image de partage (WhatsApp, Facebook…) : la photo de l'article (site/donnees/partage.json), sinon la carte de la rubrique
// (site/partage/cartes.mjs), 1200 x 630.
const IMAGES = lireJSON(path.join(SITE, 'donnees', 'partage.json'), {});
const RUBRIQUES = [[/^(\/accueil)?\/?$/, 'accueil'], [/^\/la-cave|^\/cave-|calendrier-de-lavent|noel-avant-lheure|coffret/, 'cave'], [/^\/location-de-salles/, 'salles'],
  [/^\/la-confrerie|ordre-des-vignerons/, 'confrerie'], [/^\/(agenda|diarycategory|proposer-un-evenement)/, 'agenda'], [/^\/(accords-mets-vins|recipe\w+)/, 'accords'],
  [/nos-appellations|^\/(cepages|grapecolor|syndicat\/nos-)|our-appellations/, 'appellations'], [/^\/pro(\/|$)/, 'pro'], [/^\/contact/, 'contact'],
  [/^\/(le-syndicat|syndicat|who-are-we|reunion|transactions|arrete|convocation|charte|cadeau-capsules)/, 'syndicat'], [/^\/(actualites|category|newscategory|vies-vignerons|ambassadeurs|author|tag)/, 'articles']];
function imagePartage(url, lang) {
  const a = IMAGES[url];
  if (a) return { src: ORIGIN + encodeURI(a[0]), l: a[1], h: a[2] };
  const u = url.replace(/^\/en(?=\/|$)/, '') || '/', r = RUBRIQUES.find(([x]) => x.test(u));
  return { src: ORIGIN + '/medias/partage/' + (r ? r[1] : 'accueil') + (lang === 'en' ? '-en' : '') + '.jpg', l: 1200, h: 630 };
}
// Favicon : le « B » officiel dans l'anneau quatre couleurs (mêmes fichiers pour l'écran d'accueil du téléphone)
const ICONES = '<link href="/favicon.ico" rel="icon" sizes="48x48"/><link href="/medias/icones/favicon.svg" rel="icon" type="image/svg+xml"/><link href="/medias/icones/apple-touch-icon.png" rel="apple-touch-icon"/><link href="/manifest.json" rel="manifest"/>';
const icones = (h) => h.replace(/<link\b[^>]*\brel="(?:shortcut )?icon"[^>]*>|<link\b[^>]*\brel="apple-touch-icon[^"]*"[^>]*>/g, '').replace('</head>', ICONES + '\n</head>');
function balises(h, url, lang) {
  const i = h.indexOf('</head>');
  if (i < 0 || /^\/(en\/)?404$/.test(url) || /name="robots"[^>]*noindex|content="[^"]*noindex/.test(h.slice(0, i))) return h;
  let tete = h.slice(0, i);
  const titre = ((tete.match(/<title>([^<]*)<\/title>/) || [])[1] || '').trim();
  if (!titre) return h;
  const attr = (s) => s.replace(/"/g, '&quot;');
  const metas = tete.match(/<meta\b[^>]*>/g) || [];
  const meta = (n) => { const m = metas.find((x) => x.includes('="' + n + '"')); return m ? (m.match(/content="([^"]*)"/) || [])[1] || '' : ''; };
  const accueil = url === '/' || url === '/en', adresse = ORIGIN + url, plus = [];
  if (!/rel="canonical"/.test(tete)) plus.push(`<link href="${ea(adresse)}" rel="canonical"/>`);
  const og = (n, v) => { if (v && !meta('og:' + n)) plus.push(`<meta content="${attr(v)}" property="og:${n}"/>`); };
  const desc = meta('description');
  og('type', 'website'); og('site_name', 'Planète Bordeaux'); og('locale', lang === 'en' ? 'en_GB' : 'fr_FR');
  og('title', titre); og('description', desc); og('url', ea(adresse));
  if (!meta('og:image')) {
    const im = imagePartage(url, lang);
    og('image', ea(im.src)); og('image:width', String(im.l)); og('image:height', String(im.h)); og('image:alt', titre);
  }
  if (!meta('twitter:card')) plus.push('<meta content="summary_large_image" name="twitter:card"/>');
  if (accueil) {
    const clair = (s) => s.replace(/&quot;/g, '"').replace(/&#39;|&#x27;/g, "'").replace(/&amp;/g, '&');
    const orga = ORIGIN + '/#organisation', site = ORIGIN + '/#site', langue = lang === 'en' ? 'en' : 'fr-FR';
    const ld = { '@context': 'https://schema.org', '@graph': [
      { '@type': 'Organization', '@id': orga, name: 'Planète Bordeaux', url: ORIGIN + '/', logo: ORIGIN + '/_da/img/logo-bbs.svg', image: PARTAGE,
        telephone: '+33557971920', email: 'accueil@planete-bordeaux.pro',
        address: { '@type': 'PostalAddress', streetAddress: '1, route de Pasquina', postalCode: '33750', addressLocality: 'Beychac-et-Caillau', addressCountry: 'FR' },
        sameAs: ['https://www.instagram.com/planeteBordeaux/', 'https://www.facebook.com/planetebordeaux/'] },
      { '@type': 'WebSite', '@id': site, url: ORIGIN + '/', name: 'Planète Bordeaux', publisher: { '@id': orga }, inLanguage: ['fr-FR', 'en'] },
      { '@type': 'WebPage', '@id': adresse + '#page', url: adresse, name: clair(titre), ...(desc ? { description: clair(desc) } : {}), isPartOf: { '@id': site }, about: { '@id': orga }, inLanguage: langue },
    ] };
    plus.push('<script type="application/ld+json">' + JSON.stringify(ld).replace(/</g, '\\u003c') + '</script>');
  }
  return tete + plus.join('\n') + '\n' + h.slice(i);
}

// ------------------------------------------------------------------ construction
function copie(a, b) {
  try { fs.linkSync(a, b); } catch { fs.copyFileSync(a, b); }
}

// Horaires (« Ouvert · ferme à… », « Fermé · ouvre… ») : tout Planète Bordeaux est fermé chaque jour férié français.
// Les 11 jours fériés sont calculés dans la page, chaque année, à la place de la liste de dates de la maquette.
const FERIES = `const EXC=(()=>{const p=n=>String(n).padStart(2,'0'),r=[],y0=new Date().getFullYear();
    for(let y=y0-1;y<=y0+1;y++){const a=y%19,b=Math.floor(y/100),c=y%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-d-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),q=h+l-7*m+114;
      const j=n=>{const t=new Date(y,Math.floor(q/31)-1,q%31+1+n);return p(t.getMonth()+1)+'-'+p(t.getDate());};
      for(const x of ['01-01',j(1),'05-01','05-08',j(39),j(50),'07-14','08-15','11-01','11-11','12-25'])for(const act of ORDER)r.push({act,date:y+'-'+x,why:'férié'});}
    return r;})();`;
// Formulaires de la maquette (lettre, demande pour une salle) : ils envoient vraiment au serveur (production/server.js),
// et le merci ne s'affiche qu'une fois la demande enregistrée.
const ENVOI = `window.pbEnvoi=(u,o)=>fetch(u,{method:'POST',headers:{'Content-Type':'application/json','X-Envoi':'1'},body:JSON.stringify(o)}).then(r=>{if(!r.ok)throw new Error(r.status);});
window.pbErreur=/^en/.test(document.documentElement.lang)?'Your message could not be sent. Please try again or call us on +33 5 57 97 19 20.':'L’envoi n’a pas abouti. Réessayez, ou appelez-nous au 05 57 97 19 20.';
document.querySelectorAll('form.nl54-f').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();const c=f.querySelector('input[type=email]'),b=f.querySelector('button'),ok=f.querySelector('.ok'),v=c.value.trim();
 let er=f.querySelector('.nl-err');if(!er){er=document.createElement('p');er.className='nl-err';er.setAttribute('role','alert');f.append(er);}er.textContent='';
 if(!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(v)){er.textContent=/^en/.test(document.documentElement.lang)?'Please check the e-mail address.':'Vérifiez l’adresse e-mail.';c.focus();return;}
 b.disabled=true;pbEnvoi('/_lettre',{email:v,page:location.pathname}).then(()=>{ok.hidden=false;c.value='';},()=>{er.textContent=pbErreur;}).finally(()=>{b.disabled=false;});}));
`;
// Filtres des listes (recettes, vignerons, cépages, news pro) : site/donnees/filtres.json donne les pages de chaque choix
// (relevées sur l'ancien site le 31 décembre 2026) ; la page rassemble les cartes de toute la liste et garde les bonnes.
// Un choix sans aucune page est retiré, ainsi que la mention « Maquette » de la DA.
const FILTRES = lireJSON(path.join(SITE, 'donnees', 'filtres.json'), {});
function filtres(h, rel) {
  h = h.replace(/<p class="flt-note"[^>]*>[\s\S]*?<\/p>/g, '');
  const base = rel.replace(/\/page\/\d+$/, ''), termes = FILTRES[base];
  if (!termes) return h;
  let n = 1; while (fs.existsSync(path.join(SRC, base, 'page', String(n + 1), 'index.html'))) n++;
  return h.replace(/<form\b[^>]*\bdata-filter=[^>]*>[\s\S]*?<\/form>/g, (form) => form
    .replace(/<li\b[^>]*>\s*<a\b[^>]*data-term-id="(\d+)"[^>]*>[^<]*<\/a>\s*<\/li>/g, (li, id) => (termes[id] ? li : ''))
    .replace('<form', () => `<form data-liste="${base}" data-pages="${n}"`));
}
const FILTRE_JS = `if(f.dataset.liste&&act.length)pbFiltre(f,act);});
});
let FT=null;const CARTES={};
async function pbFiltre(f,act){const l=f.dataset.liste,g=$('.arch-g'),b=f.querySelector('[type=submit]');if(!g)return;if(b)b.disabled=true;
 try{FT=FT||await fetch('/_da/filtres.json').then(r=>r.json());
  if(!CARTES[l]){const ps=await Promise.all([...Array(+f.dataset.pages)].map((_,i)=>fetch('/'+l+(i?'/page/'+(i+1):'')).then(r=>r.text())));const vus=new Set();
   CARTES[l]=ps.flatMap(h=>[...new DOMParser().parseFromString(h,'text/html').querySelectorAll('.arch-g .card')]).map(c=>[c.querySelector('a[href]').getAttribute('href').split(/[?#]/)[0].replace(/\\/$/,'').split('/').pop(),document.importNode(c,true)]).filter(x=>!vus.has(x[0])&&vus.add(x[0]));}
  const t=FT[l],ok=CARTES[l].filter(x=>act.every(a=>t[a]&&t[a].includes(x[0]))).map(x=>x[1]);
  if(ok.length)g.replaceChildren(...ok);else{const p=document.createElement('p');p.className='no-res';p.setAttribute('role','status');p.textContent=lang==='en'?'No results.':'Aucun résultat.';g.replaceChildren(p);}
  $$('.l53-m .more-w').forEach(x=>{x.hidden=true;x.style.display='none';});
  g.closest('.l53-m,.arch-in').scrollIntoView({block:'start',behavior:reduce?'auto':'smooth'});
 }finally{if(b)b.disabled=false;}
}`;
const FORMULAIRES = `$$('form[data-mq]').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();const en=lang==='en';
 const objet=f.id==='gdrf-form'?'demande sur les données personnelles':/^(form_dymlu|CF5b1eb0467c36d_1)$/.test(f.id)?'message de la page Contact':'';
 if(!objet){mqMsg(f,en?'This form is no longer active.':'Ce formulaire n’est plus actif.');return;}
 const o={_objet:objet};new FormData(f).forEach((v,k)=>{if(typeof v!=='string')return;o[k]=o[k]===undefined?v:[].concat(o[k],v);});
 const b=f.querySelector('[type=submit]');if(b)b.disabled=true;
 pbEnvoi(location.pathname,o).then(()=>{f.reset();mqMsg(f,en?'Thank you. Your message has been sent.':'Merci. Votre message a bien été envoyé.');},()=>mqMsg(f,pbErreur)).finally(()=>{if(b)b.disabled=false;});}));`;

function scriptDA(s) {
  const rempl = (t, a, b, quoi) => { const n = t.replace(a, () => b); if (n === t) throw new Error('da40.js : ' + quoi + ' introuvable'); return n; };
  s = rempl(s, /const EXC=\[[^\]]*\];/, FERIES, 'liste EXC (jours fériés)');
  s = rempl(s, "err.textContent='';$('#lettre').classList.add('done');", "err.textContent='';pbEnvoi('/_lettre',{email:m,page:location.pathname}).then(()=>$('#lettre').classList.add('done'),()=>{err.textContent=pbErreur;});", 'formulaire de la lettre');
  s = rempl(s, "form.hidden=true;thx.classList.add('show');thx.focus();});", `const bt=form.querySelector('[type=submit]');if(bt)bt.disabled=true;
 const env={_objet:'demande pour une salle, '+$('#fName').value.trim()};rows.forEach(([k,v])=>{if(k!=='Contact')env[k==='Durée'?'Profil':k]=v;});Object.assign(env,{Nom:$('#fName').value.trim(),Organisation:$('#fOrg')?$('#fOrg').value.trim():'','E-mail':$('#fMail').value.trim(),Message:$('#fMsg')?$('#fMsg').value.trim():''});
 pbEnvoi(location.pathname,env).then(()=>{form.hidden=true;thx.classList.add('show');thx.focus();},()=>{fsum.textContent=pbErreur;fsum.classList.add('show');fsum.focus();}).finally(()=>{if(bt)bt.disabled=false;});});`, 'demande pour une salle');
  s = rempl(s, " if(note){note.hidden=false;}});\n});", FILTRE_JS, 'filtres des listes');
  s = rempl(s, "if(avail[''] && location.search)location.href=avail[''];return;", "if(f.dataset.liste&&(Object.keys(CARTES).length||location.search))location.href='/'+f.dataset.liste;return;", 'filtres : tous');
  // formulaires de contact et de données personnelles : vraiment envoyés ; concours et votes passés : plus actifs
  s = rempl(s, "$$('form[data-mq]').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();mqMsg(f);}));", FORMULAIRES, 'formulaires des pages reprises');
  // horaires et date du jour en anglais sur les pages anglaises
  s = rempl(s, "const DAYS=['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'];", "const EN=/^en/.test(document.documentElement.lang);const DAYS=EN?['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']:['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'];", 'jours');
  s = rempl(s, "const MONTHS=['janvier',", "const MONTHS=EN?['January','February','March','April','May','June','July','August','September','October','November','December']:['janvier',", 'mois');
  s = rempl(s, "function fmt(h,m){return ", "function fmt(h,m){if(EN)return h+':'+String(m||0).padStart(2,'0');return ", 'heures');
  s = s.replaceAll("short:'Fermé'", "short:EN?'Closed':'Fermé'").replaceAll("short:'Ouvert'", "short:EN?'Open':'Ouvert'").replaceAll("(i===1?'demain':DAYS[d])", "(i===1?(EN?'tomorrow':'demain'):DAYS[d])");
  s = rempl(s, "txt:'Fermé aujourd’hui · '+exc.why", "txt:EN?'today · public holiday':'Fermé aujourd’hui · '+exc.why", 'jour férié');
  s = rempl(s, "tx.textContent=s.open?'ferme à '+nice(s.until):(s.next?'ouvre '+(/^\\d/.test(s.next)?'à ':'')", "tx.textContent=s.open?(lang==='en'?'closes at ':'ferme à ')+nice(s.until):(s.next?(lang==='en'?'opens ':'ouvre ')+(/^\\d/.test(s.next)?(lang==='en'?'at ':'à '):'')", 'statuts');
  return ENVOI + s + SOUS_MENUS;
}

function main() {
  const t0 = Date.now();
  if (!fs.existsSync(SRC)) { console.error('Introuvable : ' + SRC); process.exit(1); }
  fs.rmSync(OUT, { recursive: true, force: true });
  const modifiables = pagesModifiables();
  const faites = new Set();
  const pages = [];
  let rendues = 0;
  const pourIndex = { fr: [], en: [] };

  // liens de suivi des vieilles lettres (newsletterpro.planete-bordeaux.fr/lt.php…) : remplacés par leur vraie destination
  const LIENS = lireJSON(path.join(SITE, 'donnees', 'liens-remplaces.json'), {});
  const direct = (h) => h.replace(/href="(https?:\/\/newsletter(?:pro)?\.planete-bordeaux\.fr\/[^"]*)"/g, (t, l) => {
    const v = LIENS[l.replaceAll('&amp;', '&')];
    return v ? `href="${ea(v)}"` : t;
  });

  // numéro de version du script de la DA d'après son contenu : les navigateurs reprennent le fichier dès qu'il change
  const vjs = createHash('md5').update(scriptDA(fs.readFileSync(path.join(SRC, '_da', 'da40.js'), 'utf8'))).digest('hex').slice(0, 10);

  const vcss = createHash('md5').update(fs.readFileSync(path.join(SRC, '_da', 'da40.css'), 'utf8') + CSS_TRIAINA).digest('hex').slice(0, 10);

  const ecritPage = (rel, h) => {
    // image laissée vide dans un ancien flash : pas de cadre cassé
    h = h.replace(/<img\b(?=[^>]*\ssrc="")(?![^>]*\sstyle=)/g, '<img style="display:none"');
    h = direct(h).replace(HUB, '').replace(/da40\.js\?v=\w+/g, 'da40.js?v=' + vjs).replace(/da40\.css\?v=\w+/g, 'da40.css?v=' + vcss);
    const lang = /<html\b[^>]*\blang="en/.test(h.slice(0, 600)) ? 'en' : 'fr';
    h = chrome(h, rel ? '/' + rel : '/', lang);
    h = h.replace(AGE, AGE_APERCU);
    h = icones(balises(limiteCartes(filtres(h, rel)), rel ? '/' + rel : '/', lang));
    const f = path.join(OUT, rel, 'index.html');
    fs.mkdirSync(path.dirname(f), { recursive: true });
    fs.writeFileSync(f, h);
    pages.push(rel);
    const titre = (h.match(/<title>([^<]*)<\/title>/) || [])[1];
    pourIndex[lang].push({ adresse: '/' + rel, titre: titre ? titre.replace(/&amp;/g, '&').split(' – ')[0].trim() : '', html: h, nouvelle: false });
  };

  const parcours = (d, reld) => {
    for (const ent of fs.readdirSync(d, { withFileTypes: true })) {
      if (ICLOUD.test(ent.name) || ent.name === '.DS_Store') continue;
      const rel = reld ? reld + '/' + ent.name : ent.name;
      const a = path.join(d, ent.name);
      if (ent.isDirectory()) {
        if (EXCLUS.has(rel)) continue;
        parcours(a, rel);
        continue;
      }
      if (rel === '_redirects.json' || rel.endsWith('/_redirects.json')) {
        const b = path.join(OUT, rel);
        fs.mkdirSync(path.dirname(b), { recursive: true });
        const red = JSON.parse(transforme(fs.readFileSync(a, 'utf8'), rel).replaceAll('"' + ORIGIN + '/', '"/'));
        // redirections ajoutées depuis la recopie (pages vides ou retirées de l'ancien site)
        fs.writeFileSync(b, JSON.stringify(rel === '_redirects.json' ? { ...red, ...(lireJSON(path.join(SITE, 'donnees', 'redirections.json')) || {}) } : red));
        continue;
      }
      if (ent.name === 'index.html') {
        if (modifiables.has(reld)) {
          ecritPage(reld, rendPage(modifiables.get(reld)));
          faites.add(reld); rendues++;
        } else {
          ecritPage(reld, transforme(fs.readFileSync(a, 'utf8'), rel));
        }
        continue;
      }
      const b = path.join(OUT, rel);
      fs.mkdirSync(path.dirname(b), { recursive: true });
      if (TEXTE.includes(path.extname(ent.name))) {
        let s = transforme(fs.readFileSync(a, 'utf8'), rel);
        if (rel === '_da/da40.css') s += CSS_TRIAINA;
        if (rel === '_da/da40.js') s = scriptDA(s);
        fs.writeFileSync(b, s);
      } else {
        copie(a, b);
      }
    }
  };
  parcours(SRC, '');

  // pages créées dans le CMS (nouveaux articles) : pas de maquette d'origine
  for (const [rel, pg] of modifiables) {
    if (faites.has(rel)) continue;
    ecritPage(rel, rendPage(pg));
    for (const l of ['fr', 'en']) { const d = pourIndex[l][pourIndex[l].length - 1]; if (d && d.adresse === '/' + rel) d.nouvelle = true; }
    rendues++;
  }

  fs.writeFileSync(path.join(OUT, '_da', 'filtres.json'), JSON.stringify(FILTRES));

  // index de la recherche : titres des pages + rubriques (intertitres, surtitres, cartes vers une section)
  let rubriquesIndexees = 0;
  for (const l of ['fr', 'en']) {
    const f = path.join(OUT, '_da', 'index-' + l + '.json');
    if (!fs.existsSync(f)) continue;
    const base = JSON.parse(fs.readFileSync(f, 'utf8'));
    const idx = construitIndex(base, pourIndex[l]);
    rubriquesIndexees += idx.filter((x) => x.length > 2).length;
    fs.writeFileSync(f, JSON.stringify(idx));
  }

  // médias déposés depuis le CMS
  const med = path.join(SITE, 'medias');
  if (fs.existsSync(med)) fs.cpSync(med, path.join(OUT, 'medias'), { recursive: true, filter: (s) => !ICLOUD.test(path.basename(s)) && path.basename(s) !== '.DS_Store' });

  // favicon à la racine (Google et les navigateurs l'y cherchent) et nom du site sur l'écran d'accueil du téléphone
  fs.copyFileSync(path.join(SITE, 'medias', 'icones', 'favicon.ico'), path.join(OUT, 'favicon.ico'));
  fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify({ name: 'Planète Bordeaux', short_name: 'Planète Bordeaux', start_url: '/', display: 'browser', background_color: '#ffffff', theme_color: '#ffffff',
    icons: [192, 512].map((n) => ({ src: `/medias/icones/icone-${n}.png`, sizes: `${n}x${n}`, type: 'image/png' })).concat({ src: '/medias/icones/icone-512-pleine.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' }) }));

  // robots.txt et sitemap.xml
  fs.writeFileSync(path.join(OUT, 'robots.txt'),
    'User-agent: *\nDisallow: /proposer-un-evenement\nDisallow: /en/proposer-un-evenement\n\nSitemap: ' + ORIGIN + '/sitemap.xml\n');
  const urls = [];
  for (const p of pages.sort()) {
    if (p === '404' || p === 'en/404' || /^(page-test|test|brouillon|proposer-un-evenement|en\/proposer-un-evenement)/.test(p)) continue;
    const fd = fs.openSync(path.join(OUT, p, 'index.html'), 'r');
    const buf = Buffer.alloc(4000);
    const n = fs.readSync(fd, buf, 0, 4000, 0); fs.closeSync(fd);
    if (/<meta\b(?=[^>]*name="robots")(?=[^>]*content="[^"]*noindex)[^>]*>/.test(buf.toString('utf8', 0, n))) continue;
    urls.push('<url><loc>' + e(ORIGIN + '/' + p) + '</loc></url>');
  }
  fs.writeFileSync(path.join(OUT, 'sitemap.xml'),
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls.join('\n') + '\n</urlset>\n');
  console.log(`${pages.length} pages (${rendues} depuis le CMS), ${rubriquesIndexees} rubriques dans la recherche, ${urls.length} dans le sitemap -> ${OUT} (${((Date.now() - t0) / 1000).toFixed(1)} s)`);
}

main();
