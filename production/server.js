// Serveur de production du site Planète Bordeaux (Node 18+, sans dépendance).
//   SITE_DIR=production/site.nosync PORT=8080 node production/server.js
// - sert le site généré par build_production.py à la racine ;
// - planete-bordeaux.fr → https://www.planete-bordeaux.fr (301), pro.planete-bordeaux.fr/x → https://www.planete-bordeaux.fr/pro/x (301) ;
// - redirections de l'ancien site (_redirects.json), adresses sans barre finale comme WordPress ;
// - adresses à paramètres (/actualites?ft=…) : fichier index--<paramètres>.html à côté ;
// - 404 en français ou en anglais selon l'adresse.
'use strict';
const http = require('http'), fs = require('fs'), path = require('path'), zlib = require('zlib');
const ROOT = path.resolve(process.env.SITE_DIR || path.join(__dirname, 'site.nosync'));
const PORT = +process.env.PORT || 8080;
const CANON = process.env.CANON_HOST || 'www.planete-bordeaux.fr';
const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.xml': 'application/xml; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp',
  '.avif': 'image/avif', '.ico': 'image/x-icon', '.pdf': 'application/pdf', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf',
  '.mp4': 'video/mp4', '.webm': 'video/webm', '.mp3': 'audio/mpeg', '.doc': 'application/msword', '.xls': 'application/vnd.ms-excel',
  '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation', '.zip': 'application/zip' };
const SEC = { 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'strict-origin-when-cross-origin',
  'X-Frame-Options': 'SAMEORIGIN', 'Strict-Transport-Security': 'max-age=31536000' };

let redir = {};
try { redir = JSON.parse(fs.readFileSync(path.join(ROOT, '_redirects.json'), 'utf8')); } catch (e) { /* aucune */ }
const qslug = (q) => q.replace(/[^a-zA-Z0-9=&_-]/g, '').replace(/[=&]/g, '-');
const isFile = (f) => { try { return fs.statSync(f).isFile(); } catch (e) { return false; } };

function moved(res, code, loc) { res.writeHead(code, { Location: loc, 'Cache-Control': 'public, max-age=3600', ...SEC }); res.end(); }

function sendFile(req, res, f, status = 200) {
  const ext = path.extname(f).toLowerCase(), type = MIME[ext] || 'application/octet-stream';
  const st = fs.statSync(f);
  const cache = ext === '.html' ? 'public, max-age=300' : (/\/_da\//.test(f) ? 'public, max-age=86400' : 'public, max-age=604800');
  const h = { 'Content-Type': type, 'Cache-Control': cache, 'Last-Modified': st.mtime.toUTCString(), ...SEC };
  if (status === 404) h['X-Robots-Tag'] = 'noindex';
  if (req.headers['if-modified-since'] && new Date(req.headers['if-modified-since']) >= new Date(st.mtime.toUTCString()) && status === 200) {
    res.writeHead(304, h); return res.end();
  }
  const gz = /gzip/.test(req.headers['accept-encoding'] || '') && /^(text|application\/(json|xml)|image\/svg)/.test(type);
  if (gz) { h['Content-Encoding'] = 'gzip'; h['Vary'] = 'Accept-Encoding'; res.writeHead(status, h);
    if (req.method === 'HEAD') return res.end(); return fs.createReadStream(f).pipe(zlib.createGzip()).pipe(res); }
  h['Content-Length'] = st.size; res.writeHead(status, h);
  if (req.method === 'HEAD') return res.end();
  fs.createReadStream(f).pipe(res);
}

http.createServer((req, res) => {
  if (req.method !== 'GET' && req.method !== 'HEAD') { res.writeHead(405, { Allow: 'GET, HEAD' }); return res.end(); }
  const host = (req.headers.host || '').toLowerCase().replace(/:\d+$/, '');
  const url = req.url || '/';
  if (url === '/sante') { res.writeHead(200, { 'Content-Type': 'text/plain' }); return res.end('ok'); }
  // ancien site pro et domaine sans www
  if (host === 'pro.planete-bordeaux.fr') return moved(res, 301, 'https://' + CANON + '/pro' + (url === '/' ? '' : url));
  if (host === 'planete-bordeaux.fr') return moved(res, 301, 'https://' + CANON + url);
  const i = url.indexOf('?'), p0 = i < 0 ? url : url.slice(0, i), q = i < 0 ? '' : url.slice(i + 1);
  let rest;
  try { rest = decodeURIComponent(p0) || '/'; } catch (e) { res.writeHead(400); return res.end('Adresse invalide'); }
  const key = rest.replace(/\/+$/, '') || '/';
  const r = redir[key + (q ? '?' + q : '')] || redir[key];
  if (r && r.to !== key) {
    if (!r.to) { res.writeHead(r.status || 302, { 'Content-Length': 0 }); return res.end(); }
    return moved(res, r.status || 301, r.to);
  }
  if (rest !== '/' && rest.endsWith('/')) return moved(res, 301, encodeURI(key) + (q ? '?' + q : ''));
  const dir = path.normalize(path.join(ROOT, rest));
  if (dir !== ROOT && !dir.startsWith(ROOT + path.sep)) { res.writeHead(403); return res.end(); }
  if (/(^|\/)_redirects\.json$/.test(rest)) { res.writeHead(404); return res.end(); }
  const essais = [];
  if (q) essais.push(path.join(dir, 'index--' + qslug(q) + '.html'));
  if (path.extname(rest)) essais.push(dir);
  essais.push(path.join(dir, 'index.html'));
  const f = essais.find(isFile);
  if (f) return sendFile(req, res, f);
  const en = /^\/(pro\/)?en(\/|$)/.test(rest) && path.join(ROOT, 'en', '404', 'index.html');
  const f404 = en && isFile(en) ? en : path.join(ROOT, '404', 'index.html');
  if (isFile(f404)) return sendFile(req, res, f404, 404);
  res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }); res.end('Page introuvable');
}).listen(PORT, () => console.log('Planète Bordeaux en ligne sur le port ' + PORT + ' (' + ROOT + ')'));
