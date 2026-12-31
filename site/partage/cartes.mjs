// Images de partage (WhatsApp, iMessage, Facebook, LinkedIn…) et favicon, dessinés avec la charte : le « B » et ses quatre grains,
// l'anneau quatre couleurs du tampon, les photos du site. Textes repris des pages, rien d'inventé.
// node site/partage/cartes.mjs   (sur un Mac avec Google Chrome) → site/medias/partage/*.jpg et site/medias/icones/*
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { fileURLToPath, pathToFileURL } from 'node:url';
const run = promisify(execFile);
const ICI = path.dirname(fileURLToPath(import.meta.url)), SITE = path.dirname(ICI), DA = path.join(SITE, '..', 'maquettes', 'da54', '_da');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const logo = fs.readFileSync(path.join(DA, 'img', 'logo-bbs.svg'), 'utf8');
const B = logo.replace(/<path class="word"[^>]*\/>/g, '').replace(/<svg[^>]*>/, '').replace('</svg>', '');
const img = (n) => pathToFileURL(path.join(DA, 'img', n + '.webp')).href;

// nom : [photo, cadrage, [titre fr, sous-titre fr], [titre en, sous-titre en]]
export const CARTES = {
  accueil: ['c_inst_batimentplanetebordeaux', '100% 50%', ['Bienvenue à Planète Bordeaux', 'Cave, salles, Syndicat : tout est sous le même toit'], ['Welcome to Planète Bordeaux', 'Wine Shop, venue hire, Syndicate']],
  cave: ['c_cave_02_cave', '50% 50%', ['La Cave des Bordeaux', 'Plus de 500 vins au prix du domaine'], ['La Cave des Bordeaux', 'More than 500 wines at estate prices']],
  salles: ['c_salle_01_salle', '45% 50%', ['Location de salles', 'Six espaces, jusqu’à 250 personnes'], ['Room hire', 'Six spaces, up to 250 guests']],
  syndicat: ['c_vignoble_recolte_main_12_favoreat', '50% 50%', ['Le Syndicat', '4 100 producteurs adhérents'], ['The Syndicate', '4,100 member producers']],
  confrerie: ['c_confrerie_399_gaye', '38% 50%', ['L’Ordre des Vignerons', 'La Confrérie, depuis 1996'], ['L’Ordre des Vignerons', 'The Brotherhood, since 1996']],
  agenda: ['c_salle_01_voile', '100% 40%', ['Agenda', 'À 20 minutes de Bordeaux'], ['Events', '20 minutes from Bordeaux']],
  articles: ['c_vignoble_brouillard_crepuscule_01_favoreat', '60% 50%', ['Articles', 'Toutes les actualités'], ['Articles', 'All news']],
  accords: ['c_cave_05_cave', '45% 50%', ['Accords mets & vins', 'Bordeaux et Bordeaux Supérieur'], ['Wine and food pairing', 'Bordeaux and Bordeaux Supérieur']],
  appellations: ['c_vignoble_06_raisin', '85% 50%', ['Nos appellations', 'Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux'], ['Our appellations', 'Bordeaux, Bordeaux Supérieur, Crémant de Bordeaux']],
  contact: ['c_inst_planete_bordeaux', '45% 45%', ['Contact', 'RN 89, sortie 5, Beychac-et-Caillau'], ['Contact', 'RN 89, exit 5, Beychac-et-Caillau']],
  pro: ['c_vignoble_brouillard_paysage_13_favoreat', '40% 60%', ['Espace pro', 'Syndicat des vins AOC Bordeaux & Bordeaux Supérieur'], ['Pro area', 'Syndicat des vins AOC Bordeaux & Bordeaux Supérieur']],
};
const esc = (s) => s.replace(/&/g, '&amp;');
const carte = ([photo, pos], [titre, sous]) => `<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@500&family=Syne:wght@700&display=block" rel="stylesheet"><style>
*{box-sizing:border-box;margin:0}html,body{width:1200px;height:630px;overflow:hidden;background:#fff}
.a{position:absolute;left:560px;top:-75px;width:780px;height:780px;border-radius:50%;background:conic-gradient(#F6D522 0 90deg,#BF1818 0 180deg,#EF8B94 0 270deg,#E0BF8A 0)}
.p{position:absolute;left:584px;top:-51px;width:732px;height:732px;border-radius:50%;border:12px solid #fff;overflow:hidden}
.p img{width:100%;height:100%;object-fit:cover;object-position:${pos}}
.t{position:absolute;left:64px;top:0;height:630px;width:480px;display:flex;flex-direction:column;justify-content:center}
.t svg{width:176px;height:auto;margin:0 0 30px -4px}
h1{font:700 ${titre.length > 24 ? 58 : 66}px/1.04 Syne,sans-serif;letter-spacing:-.02em;color:#020203;text-wrap:balance}
p{font:500 27px/1.35 'Instrument Sans',sans-serif;color:#333;margin-top:22px;text-wrap:balance}
b{font:700 24px/1 Syne,sans-serif;color:#6D1924;margin-top:34px}
</style><div class="a"></div><div class="p"><img src="${img(photo)}"></div><div class="t"><svg viewBox="VBOX">${B}</svg><h1>${esc(titre)}</h1><p>${esc(sous)}</p>${/Planète Bordeaux/.test(titre) ? '' : '<b>Planète Bordeaux</b>'}</div>`;

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cartes-'));
async function capture(nom, html, l, h, transparent) {
  const f = path.join(tmp, nom + '.html'), png = path.join(tmp, nom + '.png');
  fs.writeFileSync(f, html);
  await run(CHROME, ['--headless=new', '--user-data-dir=' + path.join(tmp, 'p-' + nom), '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=1',
    ...(transparent ? ['--default-background-color=00000000'] : []), '--virtual-time-budget=8000', `--window-size=${l},${h}`, '--screenshot=' + png, pathToFileURL(f).href], { timeout: 60000 });
  return png;
}
const VBOX = '108 0 86 66';
const travaux = [];
for (const [nom, c] of Object.entries(CARTES)) for (const [i, lang] of ['fr', 'en'].entries()) travaux.push([nom + (lang === 'en' ? '-en' : ''), carte(c, c[2 + i]).replace('VBOX', VBOX)]);
const D = path.join(SITE, 'medias', 'partage'); fs.mkdirSync(D, { recursive: true });
const seul = process.argv[2];
const file = travaux.filter(([n]) => !seul || seul.split(',').includes(n));
await Promise.all(Array.from({ length: 4 }, async () => {
  for (let t; (t = file.shift());) {
    const png = await capture(t[0], t[1], 1200, 630);
    await run('sips', ['-s', 'format', 'jpeg', '-s', 'formatOptions', '82', png, '--out', path.join(D, t[0] + '.jpg')]);
  }
}));

// favicon : le « B » (un peu renforcé pour les petites tailles) dans l'anneau quatre couleurs du tampon
if (!seul || seul === 'icones') {
  const trace = B.replace(/ class="[^"]*"/g, '').replace(/^\s*<path d="([^"]+)" fill="#020203"\/>/, '<path d="$1" fill="#020203" stroke="#020203" stroke-width="1.8" stroke-linejoin="round"/>');
  const icone = (fond) => '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">' + (fond ? '<rect width="100" height="100" fill="#fff"/><g transform="translate(8 8) scale(.84)">' : '<g>')
    + '<circle cx="50" cy="50" r="50" fill="#fff"/><g fill="none" stroke-width="9"><path d="M50 4.5A45.5 45.5 0 0 1 95.5 50" stroke="#F6D522"/><path d="M95.5 50A45.5 45.5 0 0 1 50 95.5" stroke="#BF1818"/><path d="M50 95.5A45.5 45.5 0 0 1 4.5 50" stroke="#EF8B94"/><path d="M4.5 50A45.5 45.5 0 0 1 50 4.5" stroke="#E0BF8A"/></g><g transform="translate(-80.5 22) scale(.86)">' + trace + '</g></g></svg>';
  const I = path.join(SITE, 'medias', 'icones'); fs.mkdirSync(I, { recursive: true });
  fs.writeFileSync(path.join(I, 'favicon.svg'), icone(false));
  for (const [nom, fond] of [['rond', false], ['carre', true]]) {
    const png = await capture(nom, '<style>*{margin:0}svg{display:block;width:512px;height:512px}</style>' + icone(fond), 512, 512, !fond);
    for (const [f, n] of fond ? [['apple-touch-icon.png', 180], ['icone-512-pleine.png', 512]] : [['icone-48.png', 48], ['icone-96.png', 96], ['icone-192.png', 192], ['icone-512.png', 512]])
      await run('sips', ['-z', String(n), String(n), png, '--out', path.join(I, f)]);
  }
}
fs.rmSync(tmp, { recursive: true, force: true });
