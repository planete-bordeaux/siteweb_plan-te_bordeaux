// Serveur des maquettes Planète Bordeaux (Railway).
// - Sert le dossier maquettes/ (le hub à la racine du site).
// - Enregistre les avis et le carnet de notes de l'équipe dans un fichier JSON.
// - Sert aussi le lien de partage /avis/ (sélection finale soumise à l'entourage), avec ses propres données (avis.json).
// - Pas de mot de passe : chacun choisit son nom dans le hub (Cécile, Annabelle, Lucas, Swann)
//   ou écrit son prénom : toute personne à qui l'on partage le lien peut donner son avis.
// Aucune dépendance : Node 18 ou plus.
//
// Variables d'environnement :
//   PORT            fourni par Railway
//   DATA_DIR        dossier des données ; par défaut le volume Railway monté, sinon ./data

'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const ROOT = path.join(__dirname, 'maquettes');
const DATA_DIR = process.env.DATA_DIR || process.env.RAILWAY_VOLUME_MOUNT_PATH || path.join(__dirname, 'data');
const PEOPLE = ['Cécile', 'Annabelle', 'Lucas', 'Swann']; // proposés d'office ; d'autres prénoms sont acceptés
const MAX_PEOPLE = 300;
const TEAM = ['Lucas', 'Swann']; // Triaina : peut changer le statut des demandes et y répondre
const TYPES_DEMANDE = ['fusion', 'garder', 'retravailler', 'enlever', 'autre'];
const STATUTS = ['a-traiter', 'en-cours', 'faite', 'ecartee'];
const MAX_BODY = 256 * 1024;

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.txt': 'text/plain; charset=utf-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.pdf': 'application/pdf',
  '.ico': 'image/x-icon', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf'
};

/* ---------- Données ---------- */
fs.mkdirSync(DATA_DIR, { recursive: true });
const PERSISTENT = !!(process.env.RAILWAY_VOLUME_MOUNT_PATH || process.env.DATA_DIR);
// Deux jeux de données séparés :
// - « main » : le hub de travail avec le client (/), avis, carnet et journal des demandes ;
// - « avis » : le lien de partage (/avis/), où l'entourage donne son avis sur la sélection finale.
// Sans volume Railway, le dossier de données est effacé à chaque déploiement : on repart alors
// de la dernière sauvegarde versionnée (sauvegardes/…), et les navigateurs renvoient le reste.
function ouvrir(fichier, people) {
  const file = path.join(DATA_DIR, fichier), seedFile = path.join(__dirname, 'sauvegardes', fichier);
  let data = { retours: {}, carnet: {}, demandes: [], remarques: [], supprimes: [] };
  try { data = Object.assign(data, JSON.parse(fs.readFileSync(file, 'utf8'))); }
  catch (e) {
    if (e.code !== 'ENOENT') console.error('Lecture des données impossible :', e.message);
    try {
      data = Object.assign(data, JSON.parse(fs.readFileSync(seedFile, 'utf8')));
      fs.writeFileSync(file, JSON.stringify(data));
      console.log('Données reprises de la sauvegarde ' + seedFile);
    } catch (e2) { if (e2.code !== 'ENOENT') console.error('Sauvegarde illisible :', e2.message); }
  }
  if (!Array.isArray(data.demandes)) data.demandes = [];
  if (!Array.isArray(data.remarques)) data.remarques = []; // remarques page par page sur les sites DA 46 / DA 40 (/nouvelles-pages/ et bouton sur chaque page)
  if (!Array.isArray(data.supprimes)) data.supprimes = []; // identifiants supprimés : jamais réintroduits par une copie
  if (!data.vides || typeof data.vides !== 'object') data.vides = {}; // fiches d'avis vidées (prénom → date) : pas ressuscitées par une copie plus ancienne
  return { file, people, data, saving: Promise.resolve() };
}
const STORES = { main: ouvrir('retours.json', PEOPLE), avis: ouvrir('avis.json', []) };
const supprime = (S, id) => { if (id && !S.data.supprimes.includes(id)) { S.data.supprimes.push(id); if (S.data.supprimes.length > 5000) S.data.supprimes = S.data.supprimes.slice(-5000); } };

function save(S) {
  // Écritures en série, fichier remplacé d'un coup (pas de fichier à moitié écrit).
  S.saving = S.saving.then(() => new Promise((resolve) => {
    const tmp = S.file + '.tmp';
    fs.writeFile(tmp, JSON.stringify(S.data), (err) => {
      if (err) { console.error('Écriture impossible :', err.message); return resolve(); }
      fs.rename(tmp, S.file, (err2) => { if (err2) console.error('Écriture impossible :', err2.message); resolve(); });
    });
  }));
  return S.saving;
}

const str = (v, max) => (typeof v === 'string' ? v.slice(0, max) : '');
// Prénoms : les noms d'office du jeu de données (aucun pour le lien de partage), plus tous ceux déjà utilisés dans les données
function connus(S) {
  const set = new Set(S.people);
  Object.keys(S.data.retours || {}).forEach((n) => set.add(n));
  Object.keys(S.data.carnet || {}).forEach((n) => set.add(n));
  (S.data.demandes || []).forEach((d) => d.by && set.add(d.by));
  (S.data.remarques || []).forEach((d) => d.by && set.add(d.by));
  return Array.from(set);
}
// Un prénom valide (lettres, espaces, tirets, apostrophes ; 2 à 30 caractères), ramené à l'orthographe
// déjà connue (« lucas » devient « Lucas »). Renvoie '' si le nom est refusé.
function nom(S, v) {
  if (typeof v !== 'string') return '';
  const n = v.normalize('NFC').replace(/\s+/g, ' ').trim();
  if (n.length < 2 || n.length > 30 || !/^\p{L}[\p{L}\p{M} '’.-]*$/u.test(n)) return '';
  const tous = connus(S);
  const deja = tous.find((x) => x.toLocaleLowerCase('fr') === n.toLocaleLowerCase('fr'));
  if (deja) return deja;
  return tous.length < MAX_PEOPLE ? n.charAt(0).toLocaleUpperCase('fr') + n.slice(1) : '';
}
function cleanVerdicts(notes) {
  const out = {};
  if (!notes || typeof notes !== 'object') return out;
  for (const k of Object.keys(notes).slice(0, 100)) {
    if (!/^\d{1,3}$/.test(k)) continue;
    const o = notes[k] || {};
    const v = ['aime', 'fusion', 'enleve'].includes(o.v) ? o.v : '';
    const t = str(o.t, 4000);
    const r = parseInt(o.r, 10);
    const note = r >= 1 && r <= 5 ? r : 0; // note de 1 à 5
    if (v || t || note) out[k] = note ? { v, t, r: note } : { v, t };
  }
  return out;
}
const cleanDas = (das) => Array.from(new Set((Array.isArray(das) ? das : []).map(String).filter((d) => /^\d{1,3}$/.test(d)))).slice(0, 20);
const cleanLog = (log) => (Array.isArray(log) ? log : []).slice(-50).map((l) => ({ at: str(l && l.at, 40), by: str(l && l.by, 40), action: str(l && l.action, 200) })).filter((l) => l.at && l.action);
function cleanDemande(S, x) {
  if (!x || typeof x !== 'object') return null;
  const d = {
    id: str(x.id, 40), num: Math.max(0, Math.min(99999, parseInt(x.num, 10) || 0)), at: str(x.at, 40), maj: str(x.maj, 40) || str(x.at, 40),
    by: nom(S, x.by), type: TYPES_DEMANDE.includes(x.type) ? x.type : 'autre', das: cleanDas(x.das),
    t: str(x.t, 4000), statut: STATUTS.includes(x.statut) ? x.statut : 'a-traiter', reponse: str(x.reponse, 4000), log: cleanLog(x.log)
  };
  return d.id && d.by && d.at ? d : null;
}
// Remarque sur une page des sites DA 46 / DA 40.
// cle : un type de page de /nouvelles-pages/ (ex. « pro-chiffres ») ou une adresse vue sur le site (ex. « /pro/contact ») ;
// da : « 46 », « 40 » ou vide (les deux).
const cleanCle = (v) => { const c = str(v, 300).trim(); return /^[a-z0-9-]{2,40}$/.test(c) || /^\/[^\s<>"]{0,299}$/.test(c) ? c : ''; };
const cleanDa = (v) => (['46', '40', '53', '54'].includes(String(v)) ? String(v) : '');
function cleanRemarque(S, x) {
  if (!x || typeof x !== 'object') return null;
  const d = {
    id: str(x.id, 40), at: str(x.at, 40), maj: str(x.maj, 40) || str(x.at, 40), by: nom(S, x.by), cle: cleanCle(x.cle), da: cleanDa(x.da),
    titre: str(x.titre, 160), t: str(x.t, 4000), statut: STATUTS.includes(x.statut) ? x.statut : 'a-traiter', reponse: str(x.reponse, 4000), log: cleanLog(x.log)
  };
  return d.id && d.by && d.at && d.cle && d.t ? d : null;
}
const nextNum = (S) => S.data.demandes.reduce((m, d) => Math.max(m, d.num || 0), 0) + 1;
const etat = (S) => ({ ok: true, persistent: PERSISTENT, people: connus(S), team: TEAM, retours: S.data.retours, carnet: S.data.carnet, demandes: S.data.demandes, remarques: S.data.remarques, supprimes: S.data.supprimes, vides: S.data.vides });

// Fusion des copies gardées par les navigateurs : rien de ce que le serveur connaît n'est écrasé,
// ce qu'il a perdu revient (notes par identifiant, demandes par identifiant et date de mise à jour).
function fusionner(S, copie) {
  let change = false;
  const r = copie && copie.retours, c = copie && copie.carnet, dm = copie && copie.demandes;
  if (r && typeof r === 'object') for (const raw of Object.keys(r)) {
    const who = nom(S, raw);
    if (!who || S.data.retours[who]) continue;
    r[who] = r[who] || r[raw];
    const vide = S.data.vides[who];
    if (vide && !(str(r[who] && r[who].at, 40) > vide)) continue; // vidée depuis : la copie est périmée
    const notes = cleanVerdicts(r[who] && r[who].notes);
    if (Object.keys(notes).length) { S.data.retours[who] = { notes, general: str(r[who].general, 4000), at: str(r[who].at, 40) || new Date().toISOString() }; change = true; }
  }
  if (c && typeof c === 'object') for (const raw of Object.keys(c)) {
    const who = nom(S, raw);
    if (!who) continue;
    c[who] = c[who] || c[raw];
    const mine = (S.data.carnet[who] && S.data.carnet[who].notes) || [];
    const ids = new Set(mine.map((x) => x.id));
    const extra = cleanNotes(c[who] && c[who].notes).filter((x) => !ids.has(x.id) && !S.data.supprimes.includes(x.id)).map((x) => Object.assign(x, { by: who }));
    if (extra.length) { S.data.carnet[who] = { notes: mine.concat(extra), at: new Date().toISOString() }; change = true; }
  }
  if (Array.isArray(dm)) for (const raw of dm.slice(0, 1000)) {
    const d = cleanDemande(S, raw); if (!d || S.data.supprimes.includes(d.id)) continue;
    const i = S.data.demandes.findIndex((x) => x.id === d.id);
    if (i < 0) { S.data.demandes.push(d); change = true; }
    else if (d.maj > (S.data.demandes[i].maj || '')) { S.data.demandes[i] = d; change = true; }
  }
  const rq = copie && copie.remarques;
  if (Array.isArray(rq)) for (const raw of rq.slice(0, 3000)) {
    const d = cleanRemarque(S, raw); if (!d || S.data.supprimes.includes(d.id)) continue;
    const i = S.data.remarques.findIndex((x) => x.id === d.id);
    if (i < 0) { S.data.remarques.push(d); change = true; }
    else if (d.maj > (S.data.remarques[i].maj || '')) { S.data.remarques[i] = d; change = true; }
  }
  if (change) { S.data.demandes.sort((a, b) => (a.num || 0) - (b.num || 0)); S.data.remarques.sort((a, b) => (a.at < b.at ? -1 : a.at > b.at ? 1 : 0)); }
  return change;
}

function cleanNotes(list) {
  if (!Array.isArray(list)) return [];
  return list.slice(0, 500).map((x) => ({
    id: str(x && x.id, 40), t: str(x && x.t, 4000), da: /^\d{1,3}$/.test(String(x && x.da)) ? String(x.da) : '',
    by: str(x && x.by, 40), at: str(x && x.at, 40) || new Date().toISOString()
  })).filter((x) => x.id && x.t);
}

/* ---------- Outils HTTP ---------- */
function send(res, code, body, headers) {
  res.writeHead(code, Object.assign({ 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' }, headers || {}));
  res.end(body);
}
function json(res, code, obj) { send(res, code, JSON.stringify(obj), { 'Content-Type': 'application/json; charset=utf-8' }); }
function readBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0; const chunks = [];
    req.on('data', (c) => { size += c.length; if (size > MAX_BODY) { reject(new Error('trop gros')); req.destroy(); } else chunks.push(c); });
    req.on('end', () => { try { resolve(JSON.parse(Buffer.concat(chunks).toString('utf8') || '{}')); } catch (e) { reject(e); } });
    req.on('error', reject);
  });
}
/* Bouton « Remarque » sur chaque page des sites DA 46 / DA 40 : ajouté à l'envoi, les fichiers recopiés restent iso. */
const REMARQUES_JS = '<script src="/nouvelles-pages/remarques.js?v=2" defer></script>';
function avecRemarques(rel, html) {
  if (!/^\/da(46|40|53)\//.test(rel) || html.includes(REMARQUES_JS)) return html;
  const i = html.lastIndexOf('</body>');
  return i < 0 ? html + REMARQUES_JS : html.slice(0, i) + REMARQUES_JS + html.slice(i);
}
/* ---------- Fichiers statiques (HTML compressé gardé en mémoire) ---------- */
const gzCache = new Map();
function serveFile(req, res, urlPath) {
  let rel;
  try { rel = decodeURIComponent(urlPath.split('?')[0]); } catch (e) { return send(res, 400, 'Adresse invalide'); }
  if (rel.endsWith('/')) rel += 'index.html';
  const file = path.normalize(path.join(ROOT, rel));
  if (!file.startsWith(ROOT + path.sep)) return send(res, 403, 'Interdit');
  fs.stat(file, (err, st) => {
    if (err || !st.isFile()) return send(res, 404, 'Page introuvable', { 'Content-Type': 'text/plain; charset=utf-8' });
    const type = TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream';
    const headers = { 'Content-Type': type, 'Cache-Control': type.startsWith('text/html') ? 'no-cache' : 'public, max-age=3600', 'X-Robots-Tag': 'noindex, nofollow' };
    const isHtml = type.startsWith('text/html');
    const gzip = /\bgzip\b/.test(req.headers['accept-encoding'] || '') && /^(text\/|application\/json|image\/svg)/.test(type);
    if (!gzip && !isHtml) {
      res.writeHead(200, Object.assign(headers, { 'Content-Length': st.size }));
      if (req.method === 'HEAD') return res.end();
      return fs.createReadStream(file).pipe(res);
    }
    // Dans le HTML, __ORIGIN__ devient l'adresse du site : les aperçus de lien (WhatsApp…) exigent des URL absolues.
    const origin = (String(req.headers['x-forwarded-proto'] || 'http').split(',')[0].trim()) + '://' + (req.headers['x-forwarded-host'] || req.headers.host || 'localhost');
    const key = file + ':' + st.mtimeMs + ':' + (isHtml ? origin : '') + ':' + gzip;
    const done = (buf) => { res.writeHead(200, Object.assign(headers, { 'Content-Length': buf.length }, gzip ? { 'Content-Encoding': 'gzip', 'Vary': 'Accept-Encoding' } : {})); res.end(req.method === 'HEAD' ? undefined : buf); };
    if (gzCache.has(key)) return done(gzCache.get(key));
    fs.readFile(file, (e2, raw) => {
      if (e2) return send(res, 500, 'Erreur');
      const body = isHtml ? Buffer.from(avecRemarques(rel, raw.toString('utf8').split('__ORIGIN__').join(origin))) : raw;
      const buf = gzip ? zlib.gzipSync(body) : body;
      if (gzCache.size > 200) gzCache.clear();
      gzCache.set(key, buf); done(buf);
    });
  });
}

/* ---------- Recopies iso du site actuel (/da46/…, /da40/…) ----------
   Mêmes adresses que www.planete-bordeaux.fr, sous un préfixe par DA :
   - chemins sans extension ni barre finale : /da46/actualites/xxx sert da46/actualites/xxx/index.html ;
   - adresses avec paramètres (ex. /actualites?ft=98&fs=) : fichier index--<paramètres>.html à côté ;
   - redirections du site actuel reproduites (da46/_redirects.json) ;
   - médias (wp-content/…) : mêmes chemins, renvoyés vers les fichiers du site actuel. */
const ISO = /^\/(da46|da40|da53|da54)(?=[/?]|$)/;
const redirCache = new Map();
function redirections(site) {
  const f = path.join(ROOT, site, '_redirects.json');
  try {
    const st = fs.statSync(f), c = redirCache.get(site);
    if (c && c.mtime === st.mtimeMs) return c.map;
    const map = JSON.parse(fs.readFileSync(f, 'utf8'));
    redirCache.set(site, { mtime: st.mtimeMs, map }); return map;
  } catch (e) { return {}; }
}
function qslug(q) { return q.replace(/[^a-zA-Z0-9=&_-]/g, '').replace(/[=&]/g, '-'); }
function serveIso(req, res, urlPath) {
  const site = urlPath.match(ISO)[1];
  const i = urlPath.indexOf('?'); const p0 = i < 0 ? urlPath : urlPath.slice(0, i); const q = i < 0 ? '' : urlPath.slice(i + 1);
  let rest;
  try { rest = decodeURIComponent(p0.slice(site.length + 1)) || '/'; } catch (e) { return send(res, 400, 'Adresse invalide'); }
  if (p0 === '/' + site) { res.writeHead(301, { Location: '/' + site + '/' + (q ? '?' + q : '') }); return res.end(); }
  // Médias : mêmes chemins que le site actuel ; le fichier est servi par www.planete-bordeaux.fr (1 Go, trop lourd pour le dépôt)
  if (rest.startsWith('/wp-content/')) { res.writeHead(302, { Location: 'https://www.planete-bordeaux.fr' + encodeURI(rest) + (q ? '?' + q : ''), 'Cache-Control': 'public, max-age=86400' }); return res.end(); }
  // Espace pro / adhérents (pro.planete-bordeaux.fr), servi sous /daNN/pro/ : ses médias restent chez lui
  if (rest.startsWith('/pro/wp-content/')) { res.writeHead(302, { Location: 'https://pro.planete-bordeaux.fr' + encodeURI(rest.slice(4)) + (q ? '?' + q : ''), 'Cache-Control': 'public, max-age=86400' }); return res.end(); }
  const red = redirections(site);
  const key = rest.replace(/\/+$/, '') || '/';
  const r = red[key + (q ? '?' + q : '')] || red[key];
  if (r) {
    // r.to vide : le site actuel répond 302 sans destination (catégories vides) ; reproduit tel quel
    if (!r.to) { res.writeHead(r.status || 302, { 'Content-Length': 0 }); return res.end(); }
    res.writeHead(r.status || 301, { Location: /^https?:/.test(r.to) ? r.to : '/' + site + (r.to === '/' ? '/' : r.to) }); return res.end();
  }
  // barre finale : comme WordPress, on renvoie vers l'adresse sans barre
  if (rest !== '/' && rest.endsWith('/')) { res.writeHead(301, { Location: '/' + site + encodeURI(key) + (q ? '?' + q : '') }); return res.end(); }
  const base = path.join(ROOT, site);
  const dir = path.normalize(path.join(base, rest));
  if (dir !== base && !dir.startsWith(base + path.sep)) return send(res, 403, 'Interdit');
  const essais = [];
  if (q) essais.push(path.join(dir, 'index--' + qslug(q) + '.html'));
  if (path.extname(rest)) essais.push(dir);
  essais.push(path.join(dir, 'index.html'));
  const trouve = essais.find((f) => { try { return fs.statSync(f).isFile(); } catch (e) { return false; } });
  if (!trouve) {
    // version anglaise : page introuvable en anglais pour les adresses /en/… et /pro/en/…
    const en404 = /^\/(pro\/)?en(\/|$)/.test(rest) && path.join(base, 'en', '404', 'index.html');
    const f404 = en404 && fs.existsSync(en404) ? en404 : path.join(base, '404', 'index.html');
    if (fs.existsSync(f404)) { res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8', 'X-Robots-Tag': 'noindex, nofollow' }); return res.end(req.method === 'HEAD' ? undefined : avecRemarques('/' + site + '/' + path.relative(base, f404), fs.readFileSync(f404, 'utf8'))); }
    return send(res, 404, 'Page introuvable', { 'Content-Type': 'text/plain; charset=utf-8' });
  }
  serveFile(req, res, '/' + path.relative(ROOT, trouve).split(path.sep).map(encodeURIComponent).join('/'));
}

/* ---------- API ---------- */
async function handleApi(req, res, urlPath) {
  const mm = urlPath.match(/^\/(avis\/)?api\/(state|retours|carnet|demandes|remarques|sync)(?:\/([^/?]+))?/);
  if (!mm) return json(res, 404, { error: 'introuvable' });
  const S = STORES[mm[1] ? 'avis' : 'main'];
  const m = [mm[0], mm[2], mm[3]];
  if (m[1] === 'state' && req.method === 'GET') return json(res, 200, etat(S));
  let body;
  if (req.method !== 'GET') { try { body = await readBody(req); } catch (e) { return json(res, 400, { error: 'corps invalide' }); } }
  const at = new Date().toISOString();

  // Copies des navigateurs renvoyées après une perte de données
  if (m[1] === 'sync' && req.method === 'POST') { if (fusionner(S, body)) await save(S); return json(res, 200, etat(S)); }

  // Remarques page par page (sites DA 46 / DA 40) : même règles que le journal des demandes
  if (m[1] === 'remarques') {
    if (S !== STORES.main) return json(res, 404, { error: 'introuvable' });
    if (req.method === 'POST' && !m[2]) {
      const by = nom(S, body.by), cle = cleanCle(body.cle), t = str(body.t, 4000).trim();
      if (!by) return json(res, 400, { error: 'prénom invalide' });
      if (!cle) return json(res, 400, { error: 'page inconnue' });
      if (!t) return json(res, 400, { error: 'écrivez la remarque' });
      const id = str(body.id, 40) || ('r' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6));
      const deja = S.data.remarques.find((x) => x.id === id);
      if (deja) return json(res, 200, { ok: true, remarque: deja });
      if (S.data.remarques.length >= 5000) return json(res, 400, { error: 'trop de remarques' });
      const d = { id, at, maj: at, by, cle, da: cleanDa(body.da), titre: str(body.titre, 160), t, statut: 'a-traiter', reponse: '', log: [{ at, by, action: 'créée' }] };
      S.data.remarques.push(d); await save(S);
      return json(res, 200, { ok: true, remarque: d });
    }
    if (req.method === 'PATCH' && m[2]) {
      const d = S.data.remarques.find((x) => x.id === decodeURIComponent(m[2]));
      if (!d) return json(res, 404, { error: 'remarque introuvable' });
      const by = nom(S, body.by);
      if (!by) return json(res, 400, { error: 'prénom invalide' });
      const equipe = TEAM.includes(by), auteur = by === d.by;
      if (body.supprimer) {
        if (!(auteur && d.statut === 'a-traiter') && !equipe) return json(res, 403, { error: 'suppression réservée à l’auteur (tant que la remarque n’est pas traitée) ou à Triaina' });
        S.data.remarques = S.data.remarques.filter((x) => x !== d); supprime(S, d.id); await save(S);
        return json(res, 200, { ok: true });
      }
      if (body.statut !== undefined) {
        if (!STATUTS.includes(body.statut)) return json(res, 400, { error: 'statut inconnu' });
        if (!equipe) return json(res, 403, { error: 'seule l’équipe Triaina change le statut' });
        if (body.statut !== d.statut) { d.statut = body.statut; d.log.push({ at, by, action: 'statut : ' + body.statut }); }
      }
      if (body.reponse !== undefined) {
        if (!equipe) return json(res, 403, { error: 'seule l’équipe Triaina répond' });
        d.reponse = str(body.reponse, 4000); d.log.push({ at, by, action: 'réponse' });
      }
      if (body.t !== undefined && auteur && d.statut === 'a-traiter') { const t = str(body.t, 4000).trim(); if (t) { d.t = t; d.log.push({ at, by, action: 'modifiée' }); } }
      d.log = d.log.slice(-50); d.maj = at; await save(S);
      return json(res, 200, { ok: true, remarque: d });
    }
    return json(res, 405, { error: 'méthode non prise en charge' });
  }

  // Journal des demandes
  if (m[1] === 'demandes') {
    if (req.method === 'POST' && !m[2]) {
      const by = nom(S, body.by), type = body.type, das = cleanDas(body.das), t = str(body.t, 4000).trim();
      if (!by) return json(res, 400, { error: 'prénom invalide' });
      if (!TYPES_DEMANDE.includes(type)) return json(res, 400, { error: 'type inconnu' });
      if (type === 'fusion' && das.length < 2) return json(res, 400, { error: 'une fusion demande au moins deux pistes' });
      if (type !== 'autre' && !das.length) return json(res, 400, { error: 'choisissez au moins une piste' });
      if (type === 'autre' && !t) return json(res, 400, { error: 'écrivez la demande' });
      const d = { id: str(body.id, 40) || ('d' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6)), num: nextNum(S), at, maj: at, by, type, das, t,
        statut: 'a-traiter', reponse: '', log: [{ at, by, action: 'créée' }] };
      if (S.data.demandes.some((x) => x.id === d.id)) return json(res, 200, { ok: true, demande: S.data.demandes.find((x) => x.id === d.id) });
      S.data.demandes.push(d); await save(S);
      return json(res, 200, { ok: true, demande: d });
    }
    if (req.method === 'PATCH' && m[2]) {
      const d = S.data.demandes.find((x) => x.id === decodeURIComponent(m[2]));
      if (!d) return json(res, 404, { error: 'demande introuvable' });
      const by = nom(S, body.by);
      if (!by) return json(res, 400, { error: 'prénom invalide' });
      const equipe = TEAM.includes(by), auteur = by === d.by;
      if (body.supprimer) {
        if (!(auteur && d.statut === 'a-traiter') && !equipe) return json(res, 403, { error: 'suppression réservée à l’auteur (tant que la demande n’est pas traitée) ou à Triaina' });
        S.data.demandes = S.data.demandes.filter((x) => x !== d); supprime(S, d.id); await save(S);
        return json(res, 200, { ok: true });
      }
      if (body.statut !== undefined) {
        if (!STATUTS.includes(body.statut)) return json(res, 400, { error: 'statut inconnu' });
        if (!equipe) return json(res, 403, { error: 'seule l’équipe Triaina change le statut' });
        if (body.statut !== d.statut) { d.statut = body.statut; d.log.push({ at, by, action: 'statut : ' + body.statut }); }
      }
      if (body.reponse !== undefined) {
        if (!equipe) return json(res, 403, { error: 'seule l’équipe Triaina répond' });
        d.reponse = str(body.reponse, 4000); d.log.push({ at, by, action: 'réponse' });
      }
      if (body.t !== undefined && auteur && d.statut === 'a-traiter') { d.t = str(body.t, 4000); d.log.push({ at, by, action: 'modifiée' }); }
      d.log = d.log.slice(-50); d.maj = at; await save(S);
      return json(res, 200, { ok: true, demande: d });
    }
    return json(res, 405, { error: 'méthode non prise en charge' });
  }

  if (req.method !== 'PUT' || !m[2]) return json(res, 405, { error: 'méthode non prise en charge' });
  let who;
  try { who = nom(S, decodeURIComponent(m[2])); } catch (e) { who = ''; }
  if (!who) return json(res, 400, { error: 'prénom invalide' });
  if (m[1] === 'retours') {
    const notes = cleanVerdicts(body.notes), general = str(body.general, 4000);
    // Une personne qui a tout retiré ne garde pas de fiche vide
    if (Object.keys(notes).length || general.trim()) { S.data.retours[who] = { notes, general, at }; delete S.data.vides[who]; }
    else { delete S.data.retours[who]; S.data.vides[who] = at; }
  }
  else {
    const avant = ((S.data.carnet[who] && S.data.carnet[who].notes) || []).map((x) => x.id);
    const notes = cleanNotes(body.notes).filter((x) => !S.data.supprimes.includes(x.id)).map((x) => Object.assign(x, { by: who }));
    const garde = new Set(notes.map((x) => x.id));
    avant.filter((id) => !garde.has(id)).forEach((id) => supprime(S, id));
    if (notes.length) S.data.carnet[who] = { notes, at }; else delete S.data.carnet[who];
  }
  await save(S);
  return json(res, 200, { ok: true, at, who });
}

http.createServer((req, res) => {
  const urlPath = (req.url || '/').split('#')[0];
  if (urlPath === '/healthz') return send(res, 200, 'ok');
  if (urlPath === '/avis') { res.writeHead(301, { Location: '/avis/' }); return res.end(); }
  if (urlPath.startsWith('/api/') || urlPath.startsWith('/avis/api/')) return handleApi(req, res, urlPath).catch((e) => { console.error(e); json(res, 500, { error: 'erreur serveur' }); });
  if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'Méthode non prise en charge');
  if (ISO.test(urlPath)) return serveIso(req, res, urlPath);
  serveFile(req, res, urlPath);
}).listen(process.env.PORT || 3000, () => {
  console.log('Maquettes servies sur le port ' + (process.env.PORT || 3000) + ' · données : ' + STORES.main.file + ' et ' + STORES.avis.file + (PERSISTENT ? '' : ' · ATTENTION : pas de volume, les données repartent de la sauvegarde à chaque déploiement'));
});
