// Serveur de production du site Planète Bordeaux (Node 18+, sans dépendance).
//   SITE_DIR=production/site.nosync PORT=8080 node production/server.js
//
// Deux façons de servir, selon le contenu de SITE_DIR :
// - un fichier _hotes.json (recopie de l'ancien site, ancien-site/recopie.py) : un dossier par domaine,
//   ex. { "www.planete-bordeaux.fr": "www", "pro.planete-bordeaux.fr": "pro", "planete-bordeaux.fr": "=https://www.planete-bordeaux.fr", "*": "www" } ;
//   sur une autre adresse (Railway, localhost), ?_hote=pro bascule ce navigateur sur le site pro (cookie) ;
// - sinon (DA 54, production/build_production.py) : un seul site à la racine,
//   planete-bordeaux.fr → https://www.planete-bordeaux.fr, pro.planete-bordeaux.fr/x → https://www.planete-bordeaux.fr/pro/x.
// Dans les deux cas : redirections de l'ancien site (_redirects.json), adresses sans barre finale comme WordPress,
// adresses à paramètres (/actualites?ft=…) servies par index--<paramètres>.html, 404 du site.
//
// Formulaires (rien n'est perdu) : chaque envoi est ajouté à DATA_DIR/formulaires.jsonl, chaque inscription
// à la lettre d'information à DATA_DIR/newsletter.jsonl. Si ENVOI_API (brevo ou resend), ENVOI_CLE, ENVOI_DE et
// ENVOI_A sont définis, un e-mail part aussi à chaque message ; BREVO_LISTE (numéro de liste) : les inscriptions à la lettre vont dans Brevo.
// Dépôt des fichiers (DEPOT_TOKEN défini) : curl -T site.tar -H "Authorization: Bearer $DEPOT_TOKEN" https://…/_depot
// ajoute ou remplace les fichiers de l'archive tar (ou tar.gz) dans SITE_DIR. GET /_admin/formulaires.jsonl et
// /_admin/newsletter.csv (même en-tête) donnent les envois.
// Site modifiable dans le CMS (site/construire.mjs) : PAGES_DIR=site/sortie.nosync sert les pages construites ;
// ce qui n'y est pas (médias de l'ancien site, 2,9 Go) est cherché dans SITE_DIR (volume), y compris dans une
// recopie de l'ancien site (www/…, pro/…). _hotes.json est alors ignoré : un seul site, celui de PAGES_DIR.
'use strict';
const http = require('http'), https = require('https'), fs = require('fs'), path = require('path'), zlib = require('zlib'), crypto = require('crypto');
const { spawn } = require('child_process');
// Site du CMS (PAGES_DIR) avec un volume Railway : les médias vont toujours sur le volume, même si SITE_DIR est oublié
const VOLUME = process.env.RAILWAY_VOLUME_MOUNT_PATH ? path.resolve(process.env.RAILWAY_VOLUME_MOUNT_PATH) : '';
const surVolume = (d) => !!VOLUME && (d === VOLUME || d.startsWith(VOLUME + path.sep));
const ROOT = (() => {
  const d = path.resolve(process.env.SITE_DIR || path.join(__dirname, 'site.nosync'));
  return process.env.PAGES_DIR && VOLUME && !surVolume(d) ? path.join(VOLUME, 'site') : d;
})();
const DATA = path.resolve(process.env.DATA_DIR || process.env.RAILWAY_VOLUME_MOUNT_PATH || path.join(path.dirname(ROOT), 'donnees'));
const PORT = +process.env.PORT || 8080;
const CANON = process.env.CANON_HOST || 'www.planete-bordeaux.fr';
const TOKEN = process.env.DEPOT_TOKEN || '';
const PAGES = process.env.PAGES_DIR ? path.resolve(process.env.PAGES_DIR) : null;
const NOS_DOMAINES = /(^|\.)planete-bordeaux\.fr$/;
const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.xml': 'application/xml; charset=utf-8', '.xsl': 'application/xml; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.gif': 'image/gif', '.webp': 'image/webp', '.avif': 'image/avif', '.ico': 'image/x-icon', '.pdf': 'application/pdf',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf', '.eot': 'application/vnd.ms-fontobject',
  '.mp4': 'video/mp4', '.webm': 'video/webm', '.mp3': 'audio/mpeg', '.doc': 'application/msword', '.xls': 'application/vnd.ms-excel',
  '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation', '.zip': 'application/zip' };
const SEC = { 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'strict-origin-when-cross-origin',
  'X-Frame-Options': 'SAMEORIGIN', 'Strict-Transport-Security': 'max-age=31536000' };

const isFile = (f) => { try { return fs.statSync(f).isFile(); } catch (e) { return false; } };
const lireJSON = (f, d) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { return d; } };
const qslug = (q) => q.replace(/[^a-zA-Z0-9=&_-]/g, '').replace(/[=&]/g, '-');

// sites : relus après chaque dépôt
let HOTES = null, SITES = {};
function charge() {
  HOTES = PAGES ? null : lireJSON(path.join(ROOT, '_hotes.json'), null);
  SITES = {};
  if (PAGES) { SITES[''] = { root: PAGES, redir: lireJSON(path.join(PAGES, '_redirects.json'), {}) }; return; }
  const dossiers = HOTES ? [...new Set(Object.values(HOTES).filter((v) => !v.startsWith('=')))] : [''];
  for (const d of dossiers) {
    const r = path.join(ROOT, d);
    SITES[d] = { root: r, redir: lireJSON(path.join(r, '_redirects.json'), {}) };
  }
}
charge();

function cookies(req) {
  const o = {};
  for (const p of (req.headers.cookie || '').split(';')) { const i = p.indexOf('='); if (i > 0) o[p.slice(0, i).trim()] = p.slice(i + 1).trim(); }
  return o;
}
function moved(res, code, loc, extra) { res.writeHead(code, { Location: loc, 'Cache-Control': 'public, max-age=3600', ...SEC, ...(extra || {}) }); res.end(); }
function texte(res, code, t, type) { res.writeHead(code, { 'Content-Type': (type || 'text/plain') + '; charset=utf-8', ...SEC }); res.end(t); }
const autorise = (req) => TOKEN && (req.headers.authorization || '') === 'Bearer ' + TOKEN;

function sendFile(req, res, f, status, extra) {
  const ext = path.extname(f).toLowerCase(), type = MIME[ext] || 'application/octet-stream';
  const st = fs.statSync(f);
  const cache = ext === '.html' ? 'public, max-age=300' : (/\/_da\//.test(f) ? 'public, max-age=86400' : 'public, max-age=604800');
  const h = { 'Content-Type': type, 'Cache-Control': cache, 'Last-Modified': st.mtime.toUTCString(), ...SEC, ...(extra || {}) };
  if (status === 404) h['X-Robots-Tag'] = 'noindex';
  if (status === 200 && req.headers['if-modified-since'] && new Date(req.headers['if-modified-since']) >= new Date(st.mtime.toUTCString())) {
    res.writeHead(304, h); return res.end();
  }
  const gz = /gzip/.test(req.headers['accept-encoding'] || '') && /^(text|application\/(json|xml|javascript)|image\/svg)/.test(type);
  if (gz) { h['Content-Encoding'] = 'gzip'; h['Vary'] = 'Accept-Encoding'; res.writeHead(status, h);
    if (req.method === 'HEAD') return res.end(); return fs.createReadStream(f).pipe(zlib.createGzip()).pipe(res); }
  h['Content-Length'] = st.size; res.writeHead(status, h);
  if (req.method === 'HEAD') return res.end();
  fs.createReadStream(f).pipe(res);
}

// ---------- formulaires et lettre d'information
const limite = new Map();
function tropDEnvois(ip) {
  const t = Date.now(), l = (limite.get(ip) || []).filter((x) => t - x < 10 * 60e3);
  l.push(t); limite.set(ip, l); return l.length > 12;
}
function lireCorps(req, max) {
  return new Promise((ok, ko) => {
    const parts = []; let n = 0;
    req.on('data', (c) => { n += c.length; if (n > max) { ko(new Error('trop gros')); req.destroy(); } else parts.push(c); });
    req.on('end', () => ok(Buffer.concat(parts))); req.on('error', ko);
  });
}
function champs(req, buf) {
  const type = req.headers['content-type'] || '', o = {};
  const m = type.match(/boundary=(?:"([^"]+)"|([^;]+))/);
  if (/multipart\/form-data/.test(type) && m) {
    const b = '--' + (m[1] || m[2]), s = buf.toString('latin1');
    for (const part of s.split(b)) {
      const i = part.indexOf('\r\n\r\n'); if (i < 0) continue;
      const head = part.slice(0, i), nom = (head.match(/name="([^"]*)"/) || [])[1];
      if (!nom) continue;
      const fichier = (head.match(/filename="([^"]*)"/) || [])[1];
      let val = part.slice(i + 4).replace(/\r\n$/, '');
      val = fichier !== undefined ? (fichier ? '[fichier joint non conservé : ' + Buffer.from(fichier, 'latin1').toString('utf8') + ']' : '') : Buffer.from(val, 'latin1').toString('utf8');
      if (val !== '') o[nom] = o[nom] !== undefined ? [].concat(o[nom], val) : val;
    }
  } else if (/json/.test(type)) {
    try { Object.assign(o, JSON.parse(buf.toString('utf8'))); } catch (e) { /* ignoré */ }
  } else {
    for (const [k, v] of new URLSearchParams(buf.toString('utf8'))) o[k] = o[k] !== undefined ? [].concat(o[k], v) : v;
  }
  return o;
}
function ajoute(fichier, rec) {
  fs.mkdirSync(DATA, { recursive: true });
  fs.appendFileSync(path.join(DATA, fichier), JSON.stringify(rec) + '\n');
}
async function envoieMail(sujet, corps, pro, pieces, repondre) {
  const api = process.env.ENVOI_API, cle = process.env.ENVOI_CLE, de = process.env.ENVOI_DE, a = (pro && process.env.ENVOI_A_PRO) || process.env.ENVOI_A;
  if (!api || !cle || !de || !a) return 'non configuré';
  const dest = a.split(',').map((x) => x.trim()).filter(Boolean);
  try {
    let r;
    if (api === 'brevo') {
      r = await fetch('https://api.brevo.com/v3/smtp/email', { method: 'POST', headers: { 'api-key': cle, 'content-type': 'application/json' },
        body: JSON.stringify({ sender: { email: de, name: 'Site Planète Bordeaux' }, to: dest.map((email) => ({ email })), subject: sujet, textContent: corps, ...(repondre ? { replyTo: { email: repondre } } : {}), ...(pieces && pieces.length ? { attachment: pieces.map((x) => ({ name: x.nom, content: x.data })) } : {}) }) });
    } else if (api === 'resend') {
      r = await fetch('https://api.resend.com/emails', { method: 'POST', headers: { Authorization: 'Bearer ' + cle, 'content-type': 'application/json' },
        body: JSON.stringify({ from: 'Site Planète Bordeaux <' + de + '>', to: dest, subject: sujet, text: corps, ...(repondre ? { reply_to: repondre } : {}) }) });
    } else return 'ENVOI_API inconnu';
    return r.ok ? 'envoyé' : 'erreur ' + r.status;
  } catch (e) { return 'erreur ' + e.message; }
}
const CACHES = /^(planete_newsletter_form_submit_nonce|_wpnonce|_wp_http_referer|frm_action|form_id|form_key|item_key|frm_submit_entry_\w+|_wp_http_referer|item_meta\[0\]|frm_state|antispam_token|cf_\w+|_cf_\w+|formId|_cf_frm_id|_cf_frm_ct|cfajax|_cf_cr_pst|_cf_verify)$/;
// les deux formulaires de contact repris de WordPress ont des champs numérotés : leur nom, tel qu'écrit sur la page
const NOMS = { 'item_meta[8]': 'Nom', 'item_meta[9]': 'Prénom', 'item_meta[14]': 'Raison sociale', 'item_meta[13]': 'Adresse', 'item_meta[15]': 'Code postal', 'item_meta[16]': 'Ville', 'item_meta[10]': 'E-mail', 'item_meta[18]': 'Vous êtes', 'item_meta[19]': 'Message', 'item_meta[20]': 'Réponse oui / non', 'item_meta[21]': 'Accord données personnelles',
  fld_6011642: 'Nom', fld_7484203: 'Prénom', fld_4479102: 'Raison sociale', fld_5165458: 'Adresse', fld_5506666: 'Code postal', fld_6161172: 'Ville', fld_2411064: 'E-mail', fld_1047974: 'Vous êtes', fld_4131431: 'Message', fld_6883925: 'Réponse oui / non', fld_5129490: 'Accord données personnelles' };
const nomChamp = (k) => NOMS[k] || NOMS[k.replace(/\[\w*\]$/, '')] || k;
const lisible = (o) => Object.entries(o).filter(([k, v]) => !CACHES.test(k) && [].concat(v).join('').trim()).map(([k, v]) => nomChamp(k) + ' : ' + [].concat(v).join(', ')).join('\n');
// adresse du visiteur : « Répondre » dans la messagerie lui écrit directement
const visiteur = (o) => { const e = Object.entries(o).find(([k, v]) => /^(e-?mail|adresse e-mail|mel|mail|responsable_email)$/i.test(nomChamp(k)) && /^[^\s@,;<>]+@[^\s@,;<>]+\.[^\s@,;<>]{2,}$/.test(String(v).trim())); return e ? String(e[1]).trim() : ''; };

// Lettre d'information : chaque inscription va dans une liste Brevo (BREVO_LISTE, et BREVO_LISTE_PRO pour l'espace pro),
// pas dans la boîte de l'accueil. Messages (contact, devis, événements) : un e-mail à ENVOI_A (ENVOI_A_PRO pour l'espace pro).
// Ce qui n'a pas pu partir (clé pas encore posée, panne) est repris au démarrage puis toutes les 30 minutes : ENVOYES liste ce qui est parti.
const ENVOYES = 'envoyes.txt';
const marque = (id) => { fs.mkdirSync(DATA, { recursive: true }); fs.appendFileSync(path.join(DATA, ENVOYES), id + '\n'); };
const lignes = (f) => { try { return fs.readFileSync(path.join(DATA, f), 'utf8').split('\n').filter(Boolean); } catch (e) { return []; } };
async function inscrit(rec) {
  const cle = process.env.ENVOI_CLE, liste = Number((rec.pro && process.env.BREVO_LISTE_PRO) || process.env.BREVO_LISTE);
  if (process.env.ENVOI_API !== 'brevo' || !cle || !liste) return 'non configuré';
  try {
    const r = await fetch('https://api.brevo.com/v3/contacts', { method: 'POST', headers: { 'api-key': cle, 'content-type': 'application/json' }, body: JSON.stringify({ email: rec.email, listIds: [liste], updateEnabled: true }) });
    if (!r.ok) return 'erreur ' + r.status;
    marque('L' + rec.quand + rec.email); return 'inscrit';
  } catch (e) { return 'erreur ' + e.message; }
}
async function transmet(rec) {
  const pieces = [];
  for (const x of rec.pieces || []) { try { pieces.push({ nom: x.nom, data: fs.readFileSync(path.join(DATA, 'pieces', x.fichier)).toString('base64') }); } catch (e) { /* pièce absente */ } }
  const r = await envoieMail('Site : ' + (rec.objet || 'message depuis ' + rec.page), 'Page : https://' + CANON + rec.page + '\nReçu le ' + rec.quand + '\n\n' + lisible(rec.champs), /^\/pro(\/|$)/.test(rec.page), pieces, visiteur(rec.champs));
  if (r === 'envoyé') marque('F' + (rec.id || rec.quand));
  return r;
}
// au démarrage, journal Railway : listes et expéditeurs du compte Brevo (noms et numéros, jamais la clé), pour choisir BREVO_LISTE et vérifier ENVOI_DE
async function etatBrevo() {
  const cle = process.env.ENVOI_CLE; if (process.env.ENVOI_API !== 'brevo' || !cle) return console.log('Brevo : clé absente, messages gardés dans ' + DATA);
  const lit = async (u) => { const r = await fetch('https://api.brevo.com/v3/' + u, { headers: { 'api-key': cle } }); if (!r.ok) throw new Error(u.split('?')[0] + ' ' + r.status); return r.json(); };
  try { console.log('Brevo listes :', ((await lit('contacts/lists?limit=50')).lists || []).map((l) => l.id + ' = ' + l.name).join(' | '), '; BREVO_LISTE =', process.env.BREVO_LISTE || 'à définir'); } catch (e) { console.log('Brevo : erreur', e.message); }
  try { console.log('Brevo expéditeurs :', ((await lit('senders')).senders || []).map((x) => x.email + (x.active ? ' (actif)' : ' (inactif)')).join(' | ')); } catch (e) { console.log('Brevo : erreur', e.message); }
}
let enCours = false;
async function rattrape() {
  if (enCours || !process.env.ENVOI_CLE) return; enCours = true;
  try {
    const faits = new Set(lignes(ENVOYES)), lis = (f) => lignes(f).map((l) => { try { return JSON.parse(l); } catch (e) { return null; } }).filter(Boolean);
    for (const x of lis('newsletter.jsonl')) if (!faits.has('L' + x.quand + x.email)) console.log('reprise lettre', await inscrit(x));
    for (const x of lis('formulaires.jsonl')) if (!faits.has('F' + (x.id || x.quand)) && !/TEST TRIAINA/.test(JSON.stringify(x.champs))) console.log('reprise formulaire', x.page, await transmet(x));
  } finally { enCours = false; }
}
// Photos et PDF joints à une proposition d'événement : gardés dans DATA/pieces (500 Mo au plus) et joints à l'e-mail
function gardePieces(id, l) {
  const dir = path.join(DATA, 'pieces'), out = []; let total = 0;
  fs.mkdirSync(dir, { recursive: true });
  let pris = fs.readdirSync(dir).reduce((n, f) => n + fs.statSync(path.join(dir, f)).size, 0);
  for (const x of (Array.isArray(l) ? l : []).slice(0, 8)) {
    const m = /^data:(image\/jpeg|image\/png|image\/webp|application\/pdf);base64,([A-Za-z0-9+/=]+)$/.exec(String((x && x.data) || '')); if (!m) continue;
    const b = Buffer.from(m[2], 'base64'), ext = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp', 'application/pdf': 'pdf' }[m[1]];
    if ((total += b.length) > 12e6 || (pris += b.length) > 500e6) break;
    const nom = (String(x.nom || 'piece').replace(/\.\w+$/, '').normalize('NFD').replace(/[^\w -]/g, '').trim().slice(0, 60) || 'piece') + '.' + ext, fichier = id + '-' + (out.length + 1) + '.' + ext;
    fs.writeFileSync(path.join(dir, fichier), b); out.push({ nom, fichier });
  }
  return out;
}

async function formulaire(req, res, site, rest) {
  const ip = String(req.headers['x-forwarded-for'] || req.socket.remoteAddress || '').split(',')[0].trim();
  // envoi fait par le script de la page (da40.js) : réponse courte, la page affiche elle-même le merci ou l'erreur
  const page = !!req.headers['x-envoi'], repond = (code) => texte(res, code, JSON.stringify({ ok: code === 200 }), 'application/json');
  let o;
  try { o = champs(req, await lireCorps(req, page ? 20e6 : 2e6)); } catch (e) { return texte(res, 413, 'Envoi trop volumineux'); }
  const quand = new Date().toISOString(), hote = req.headers.host || '';
  // lettre d'information (script de la page, ou extension planete-newsletter de l'ancien WordPress)
  const lettre = rest === '/_lettre';
  if (lettre || (/\/admin-ajax\.php$/.test(rest) && o.action === 'planete_newsletter_ajax')) {
    const email = String(o.email || '').trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || email.length > 200 || tropDEnvois(ip)) return lettre ? repond(400) : texte(res, 200, JSON.stringify({ error: true }), 'application/json');
    const rec = { quand, email, site, ip, page: String(o.page || rest).slice(0, 200), pro: /^\/pro(\/|$)/.test(o.page || rest) };
    ajoute('newsletter.jsonl', rec);
    inscrit(rec).then((r) => console.log('lettre', r));
    return lettre ? repond(200) : texte(res, 200, JSON.stringify({ error: false }), 'application/json');
  }
  if (/\/admin-ajax\.php$/.test(rest) || /^\/(wp-json|xmlrpc\.php|wp-login\.php|wp-admin|jeuvideo)/.test(rest)) {
    return texte(res, 200, JSON.stringify({ error: true, success: false }), 'application/json');
  }
  // autres formulaires (contact, devis, événements…) : champ piège, limite par adresse IP
  const piege = Object.keys(o).some((k) => /(^|_)(honeypot|hp|url_confirm|website)$|^item_meta\[22\]$/i.test(k) && o[k]);
  if (piege || !Object.keys(o).length) return page ? repond(200) : merci(res, rest);
  if (tropDEnvois(ip)) return page ? repond(429) : merci(res, rest);
  const id = quand.replace(/\D/g, '') + crypto.randomBytes(3).toString('hex'), rec = { id, quand, site, page: rest, ip, champs: o };
  if (page) {
    if (o._objet) rec.objet = String(o._objet).replace(/\s+/g, ' ').slice(0, 150);
    if (o._pieces) rec.pieces = gardePieces(id, o._pieces);
    delete o._objet; delete o._pieces;
  }
  ajoute('formulaires.jsonl', rec);
  transmet(rec).then((r) => console.log('formulaire', rest, r));
  return page ? repond(200) : merci(res, rest);
}
function merci(res, rest) {
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const en = /^\/en(\/|$)/.test(rest);
  texte(res, 200, '<!doctype html><html lang="' + (en ? 'en' : 'fr') + '"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Planète Bordeaux</title>'
    + '<style>body{font:18px/1.5 system-ui,sans-serif;margin:0;display:grid;place-items:center;min-height:100vh;background:#f7f3ee;color:#3a1d2c}main{max-width:32rem;padding:2rem;text-align:center}a{color:#8b1538}</style></head>'
    + '<body><main><h1>' + (en ? 'Thank you' : 'Merci') + '</h1><p>' + (en ? 'Your message has been sent.' : 'Votre message a bien été envoyé.') + '</p><p><a href="' + esc(rest) + '">'
    + (en ? 'Back to the page' : 'Revenir à la page') + '</a></p></main></body></html>', 'text/html');
}

// ---------- dépôt des fichiers et lecture des envois
function depot(req, res) {
  if (!autorise(req)) return texte(res, 401, 'Non autorisé');
  fs.mkdirSync(ROOT, { recursive: true });
  const gz = /gzip/.test(req.headers['content-type'] || '') || /\.gz$/.test(req.url.split('?')[0]);
  const tar = spawn('tar', ['-x' + (gz ? 'z' : '') + 'f', '-', '-C', ROOT, '--no-same-owner'], { stdio: ['pipe', 'ignore', 'pipe'] });
  let err = '', n = 0;
  tar.stderr.on('data', (d) => { err += d; });
  req.on('data', (c) => { n += c.length; });
  req.pipe(tar.stdin);
  tar.on('close', (code) => {
    charge();
    console.log('dépôt', n, 'octets, tar', code, err.slice(0, 500));
    texte(res, code === 0 ? 200 : 500, (code === 0 ? 'ok ' : 'erreur tar ' + code + ' ') + n + ' octets reçus\n' + err.slice(0, 2000));
  });
}
function admin(req, res, rest) {
  if (!autorise(req)) return texte(res, 401, 'Non autorisé');
  if (rest === '/_admin/formulaires.jsonl') {
    const f = path.join(DATA, 'formulaires.jsonl'); return isFile(f) ? sendFile(req, res, f, 200) : texte(res, 200, '');
  }
  if (rest === '/_admin/newsletter.csv') {
    const f = path.join(DATA, 'newsletter.jsonl');
    const lignes = isFile(f) ? fs.readFileSync(f, 'utf8').split('\n').filter(Boolean).map((l) => { try { return JSON.parse(l); } catch (e) { return null; } }).filter(Boolean) : [];
    return texte(res, 200, 'email,date\n' + lignes.map((r) => r.email + ',' + r.quand).join('\n') + '\n', 'text/csv');
  }
  texte(res, 404, 'Introuvable');
}

// ---------- copie des médias de l'ancien site sur le volume (une fois, avant la bascule DNS)
// production/medias.tsv liste tous les fichiers appelés par le site. Au démarrage sur Railway, ceux qui manquent sur
// le volume sont copiés depuis l'ancien site vers SITE_DIR/www/… et SITE_DIR/pro/… ; ensuite, plus rien n'en dépend.
// Quand il ne manque rien, la copie ne se lance pas ; MEDIAS_COPIE=non la désactive. État public, sans détail sensible : /sante/medias
// L'ancien serveur est appelé par son adresse IP (ANCIEN_SITE_IP) : copie et relais marchent donc aussi après la bascule,
// tant qu'il reste allumé. Jamais par le nom de domaine : une fois basculé, le site s'appellerait lui-même.
const ANCIEN_IP = process.env.ANCIEN_SITE_IP || '149.202.178.76';
function ancien(h, p, ua, delai) {
  const nom = h + '.planete-bordeaux.fr';
  return new Promise((ok, ko) => {
    const rq = https.request({ host: ANCIEN_IP, servername: nom, path: encodeURI(p).replace(/[?#]/g, encodeURIComponent), headers: { host: nom, 'user-agent': ua },
      signal: AbortSignal.timeout(delai) }, (r) => {
      const bouts = [];
      r.on('data', (c) => bouts.push(c));
      r.on('error', ko);
      r.on('end', () => r.complete ? ok({ status: r.statusCode, type: r.headers['content-type'] || '', attendu: +r.headers['content-length'] || 0, corps: Buffer.concat(bouts) }) : ko(new Error('réponse coupée')));
    });
    rq.on('error', ko); rq.end();
  });
}
const COPIE = { etat: 'inactive', total: 0, presents: 0, copies: 0, octets: 0, echecs: [] };
const enPlace = (h, p) => path.join(ROOT, h, p);
function dejaLa(h, p) {
  const essais = [enPlace(h, p), path.join(ROOT, h === 'pro' ? 'pro' : '', p)];
  return essais.some((f) => { try { const st = fs.statSync(f); return st.isFile() && st.size > 0; } catch (e) { return false; } });
}
async function copieMedias() {
  if (!PAGES || process.env.MEDIAS_COPIE === 'non') return;
  let liste;
  try { liste = fs.readFileSync(path.join(__dirname, 'medias.tsv'), 'utf8').split('\n').filter(Boolean).map((l) => l.split('\t')); } catch (e) { return; }
  liste = liste.filter(([h, p]) => (h === 'www' || h === 'pro') && p && p.startsWith('/wp-content/') && !p.split('/').includes('..'));
  COPIE.total = liste.length;
  const manque = liste.filter(([h, p]) => !dejaLa(h, p));
  COPIE.presents = liste.length - manque.length;
  if (!manque.length) { COPIE.etat = 'terminée'; return; }
  // jamais hors d'un volume : le disque d'un conteneur est effacé à chaque déploiement
  if (process.env.MEDIAS_COPIE !== 'oui' && !surVolume(ROOT)) { COPIE.etat = 'aucun volume attaché au service'; return; }
  COPIE.etat = 'en cours';
  console.log('médias : ' + manque.length + ' à copier sur le volume');
  let i = 0;
  const un = async ([h, p]) => {
    const f = enPlace(h, p), tmp = f + '.part';
    for (let essai = 1; ; essai++) {
      try {
        const st = fs.statfsSync(ROOT);
        if (st.bavail * st.bsize < 100e6) { COPIE.etat = 'volume plein'; return; }
        const r = await ancien(h, p, 'PlaneteBordeaux-Copie/1.0', 180000);
        if (r.status !== 200 || r.type.startsWith('text/html')) {
          if (r.status >= 500 || r.status === 429) throw new Error('statut ' + r.status);
          COPIE.echecs.push(h + p); return;
        }
        const b = r.corps;
        if (!b.length || (r.attendu && r.attendu !== b.length)) throw new Error('fichier incomplet');
        await fs.promises.mkdir(path.dirname(f), { recursive: true });
        await fs.promises.writeFile(tmp, b); await fs.promises.rename(tmp, f);
        COPIE.copies++; COPIE.octets += b.length; return;
      } catch (e) {
        if (essai >= 4) { COPIE.echecs.push(h + p); return; }
        await new Promise((ok) => setTimeout(ok, 2000 * essai));
      }
    }
  };
  fs.mkdirSync(ROOT, { recursive: true });
  const ouvrier = async () => { while (i < manque.length && COPIE.etat === 'en cours') await un(manque[i++]); };
  await Promise.all(Array.from({ length: 6 }, ouvrier));
  if (COPIE.etat === 'en cours') COPIE.etat = 'terminée';
  console.log('médias : ' + COPIE.etat + ', ' + COPIE.copies + ' copiés, ' + COPIE.echecs.length + ' échecs');
}

// médias de l'ancien site (www ou pro), relayés tels quels ; mis en cache une journée par le navigateur
function relaie(req, res, rest, extra) {
  const pro = rest.startsWith('/pro/');
  ancien(pro ? 'pro' : 'www', pro ? rest.slice(4) : rest, 'PlaneteBordeaux-Relais/1.0', 60000).then((r) => {
    if (r.status !== 200 || r.type.startsWith('text/html')) return texte(res, 404, 'Introuvable');
    res.writeHead(200, { 'Content-Type': r.type || 'application/octet-stream', 'Content-Length': r.corps.length, 'Cache-Control': 'public, max-age=86400', ...SEC, ...(extra || {}) });
    res.end(req.method === 'HEAD' ? undefined : r.corps);
  }).catch(() => texte(res, 502, 'Média indisponible'));
}

// fichiers absents des pages construites (PAGES_DIR) : médias du volume, à plat ou dans une recopie www/ et pro/
function secours(rest) {
  const essais = [path.join(ROOT, rest)];
  if (rest.startsWith('/pro/')) essais.push(path.join(ROOT, 'pro', rest.slice(4)));
  else essais.push(path.join(ROOT, 'www', rest));
  return essais.find((f) => (f === ROOT || f.startsWith(ROOT + path.sep)) && isFile(f));
}

// ---------- requêtes
http.createServer((req, res) => {
  const host = (req.headers.host || '').toLowerCase().replace(/:\d+$/, '');
  const url = req.url || '/';
  const i = url.indexOf('?'), p0 = i < 0 ? url : url.slice(0, i), q = i < 0 ? '' : url.slice(i + 1);
  if (p0 === '/sante') return texte(res, 200, 'ok');
  if (p0 === '/sante/medias') return texte(res, 200, JSON.stringify({ ...COPIE, manquants: Math.max(0, COPIE.total - COPIE.presents - COPIE.copies) }), 'application/json');
  let rest;
  try { rest = decodeURIComponent(p0) || '/'; } catch (e) { return texte(res, 400, 'Adresse invalide'); }
  if (rest === '/_depot' && (req.method === 'PUT' || req.method === 'POST')) return depot(req, res);
  if (rest.startsWith('/_admin/') && req.method === 'GET') return admin(req, res, rest);

  // quel site ?
  let site = '', extra = {};
  const ailleurs = !NOS_DOMAINES.test(host);   // adresse Railway, localhost : jamais indexée
  if (ailleurs) extra['X-Robots-Tag'] = 'noindex';
  if (HOTES) {
    let d = HOTES[host];
    if (d === undefined) {
      const choix = (q.match(/(?:^|&)_hote=(\w+)/) || [])[1];
      if (ailleurs && choix && SITES[choix]) {
        return moved(res, 302, p0 || '/', { 'Set-Cookie': '_hote=' + choix + '; Path=/; SameSite=Lax', 'Cache-Control': 'no-store' });
      }
      const c = cookies(req)._hote;
      d = ailleurs && c && SITES[c] ? c : HOTES['*'];
    }
    if (typeof d === 'string' && d.startsWith('=')) return moved(res, 301, d.slice(1) + url);
    site = d || '';
  } else {
    if (host === 'pro.planete-bordeaux.fr') return moved(res, 301, 'https://' + CANON + '/pro' + (url === '/' ? '' : url));
    if (host === 'planete-bordeaux.fr') return moved(res, 301, 'https://' + CANON + url);
  }
  const S = SITES[site] || SITES[Object.keys(SITES)[0]];
  if (!S) return texte(res, 503, 'Site absent');

  if (req.method === 'POST') return formulaire(req, res, site, rest).catch((e) => { console.error(e); texte(res, 500, 'Erreur'); });
  if (req.method !== 'GET' && req.method !== 'HEAD') { res.writeHead(405, { Allow: 'GET, HEAD, POST' }); return res.end(); }

  // recherche WordPress (?s=) : plus de moteur sur un site statique, on passe par Google
  const s = new URLSearchParams(q).get('s');
  if (s !== null && (rest === '/' || rest === '/en' || rest === '/en/')) {
    return moved(res, 302, 'https://www.google.com/search?q=' + encodeURIComponent('site:' + (host && !ailleurs ? host : CANON) + ' ' + s));
  }

  const key = rest.replace(/\/+$/, '') || '/';
  const r = S.redir[key + (q ? '?' + q : '')] || S.redir[key];
  if (r && r.to !== key) {
    if (!r.to) { res.writeHead(r.status || 302, { 'Content-Length': 0 }); return res.end(); }
    return moved(res, r.status || 301, r.to, extra);
  }
  if (rest !== '/' && rest.endsWith('/')) return moved(res, 301, encodeURI(key) + (q ? '?' + q : ''), extra);
  const dir = path.normalize(path.join(S.root, rest));
  if (dir !== S.root && !dir.startsWith(S.root + path.sep)) { res.writeHead(403); return res.end(); }
  if (/(^|\/)(_redirects|_hotes)\.json$/.test(rest)) { res.writeHead(404); return res.end(); }
  const essais = [];
  if (q) essais.push(path.join(dir, 'index--' + qslug(q) + '.html'));
  if (path.extname(rest)) essais.push(dir);
  essais.push(path.join(dir, 'index.html'));
  let f = essais.find(isFile);
  if (!f && PAGES && path.extname(rest)) f = secours(rest);
  // adresses à emoji : la DA range ces pages sous leur nom encodé (« …-%f0%9f%93%a2 »)
  if (!f && /[^\x00-\x7f]/.test(rest)) {
    const enc = path.join(S.root, encodeURI(rest).toLowerCase(), 'index.html');
    if (enc.startsWith(S.root + path.sep) && isFile(enc)) f = enc;
  }
  // Tant que la copie n'est pas terminée (y compris sans volume, et après la bascule) : médias pas encore sur le volume → relayés depuis l'ancien site
  // (pas de redirection : l'aperçu du CMS ne suit pas une redirection vers un autre site). Copie finie : plus aucun appel.
  if (!f && PAGES && COPIE.etat !== 'terminée' && /^\/(pro\/)?wp-content\//.test(rest)) return relaie(req, res, rest, extra);
  if (f) return sendFile(req, res, f, 200, extra);
  const en = /^\/(pro\/)?en(\/|$)/.test(rest) && path.join(S.root, 'en', '404', 'index.html');
  const f404 = en && isFile(en) ? en : path.join(S.root, '404', 'index.html');
  if (isFile(f404)) return sendFile(req, res, f404, 404, extra);
  res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }); res.end('Page introuvable');
}).listen(PORT, () => { etatBrevo(); rattrape().catch((e) => console.error('reprise :', e)); setInterval(() => rattrape().catch((e) => console.error('reprise :', e)), 30 * 60e3).unref(); copieMedias().catch((e) => console.error('médias :', e)); console.log('Planète Bordeaux en ligne sur le port ' + PORT + ' (' + (PAGES ? PAGES + ' puis ' : '') + ROOT + (HOTES ? ', ' + Object.keys(SITES).join(' + ') : '') + ')'); });
