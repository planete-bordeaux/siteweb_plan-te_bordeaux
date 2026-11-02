// Contrôle visuel automatique des recopies (DA 46, DA 40) : repère ce que l'œil de Lucas a repéré.
//   node lint_visuel.mjs <base-url> <fichier-de-chemins|-> [--w 1440,390] [--par 4] [--shots dossier] [--out rapport.json]
//   ex. : node lint_visuel.mjs http://127.0.0.1:3140/da40 chemins.txt --shots /tmp/caps
// Le fichier de chemins contient un chemin par ligne (/, /pro/syndicat/chiffres-cles…) ; « - » lit l'entrée standard.
// Pour chaque page et chaque largeur, signale :
//   AGRANDIE   image affichée plus grande que son fichier (floue, pixelisée)
//   PICTO      pictogramme (fichier de moins de 260 px) affiché en très grand
//   RECADREE   image coupée par object-fit:cover de plus de 22 % (texte ou visuel tronqué)
//   ETROITE    image seule et petite au milieu d'un grand bloc vide (moins de 55 % de la largeur, sans texte à côté)
//   CASSEE     image qui ne charge pas
//   COLONNE    texte serré dans une colonne trop étroite (moins de 250 px pour 3 lignes ou plus)
//   TITRE      un titre h2-h6 plus gros que le h1, ou un h2 presque aussi gros (plus de 72 % du h1)
//   LIGNES     paragraphe trop long à lire (plus de 95 caractères par ligne)
//   DEBORDE    débordement horizontal de la page
//   VIDE       grand vide vertical (plus de 420 px sans rien) dans le contenu
import fs from 'node:fs'; import path from 'node:path'; import {launch} from '../cdp/cdp.mjs';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const base = args[0].replace(/\/$/, ''); const src = args[1];
const widths = opt('--w', '1440,390').split(',').map(Number);
const par = +opt('--par', '4'); const shots = opt('--shots', ''); const out = opt('--out', '');
const paths = (src === '-' ? fs.readFileSync(0, 'utf8') : fs.readFileSync(src, 'utf8')).split('\n').map(s => s.trim()).filter(Boolean);
if (shots) fs.mkdirSync(shots, {recursive: true});

const probe = `(async()=>{
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 // fait défiler pour déclencher les chargements différés, puis attend les images
 const H=()=>document.documentElement.scrollHeight;
 for(let y=0;y<H();y+=700){window.scrollTo(0,y);await sleep(40);} window.scrollTo(0,0);
 const t0=Date.now(); while(Date.now()-t0<9000 && [...document.images].some(i=>!i.complete)) await sleep(150);
 await sleep(300);
 const out=[]; const vw=document.documentElement.clientWidth;
 const main=document.querySelector('main')||document.body;
 const vis=e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.display!=='none'&&+cs.opacity>0.05;};
 const lab=e=>{let s=e.tagName.toLowerCase();if(e.id)s+='#'+e.id;const c=(typeof e.className==='string'?e.className:'').trim().split(/\\s+/).slice(0,2).join('.');if(c)s+='.'+c;const a=e.getAttribute&&(e.getAttribute('src')||'');return (s+(a?' '+a.split('/').pop().slice(0,50):'')).slice(0,110);};
 if(document.documentElement.scrollWidth>vw+1) out.push(['DEBORDE',document.documentElement.scrollWidth+'px pour '+vw]);
 for(const i of document.images){ if(!vis(i)) continue; const r=i.getBoundingClientRect();
   if(i.complete&&i.naturalWidth===0&&i.getAttribute('src')){out.push(['CASSEE',lab(i)]);continue;}
   if(!i.naturalWidth) continue;
   const cs=getComputedStyle(i); const fit=cs.objectFit; const svg=/\\.svg(\\?|$)/i.test(i.currentSrc||i.src);
   const dpr=1; // captures à 1x : au-delà de 1,35x on voit le flou
   if(!svg && r.width>90 && r.width > i.naturalWidth*1.35*dpr) out.push(['AGRANDIE',lab(i)+' '+i.naturalWidth+'px affichée '+Math.round(r.width)+'px']);
   // Précision (DA 40, 2 nov.) : un pictogramme est signalé s'il est agrandi, ou s'il est isolé (sans texte à côté, comme les pictos
   // empilés des chiffres-clés). Une illustration de 200-260 px flottée à côté d'un paragraphe, à sa taille réelle, est une mise en page éditoriale.
   const pblk=i.closest('p,li,div,figure,td'); const seul=getComputedStyle(i).float==='none'&&(!pblk||(pblk.innerText||'').trim().length<40);
   if(!svg && i.naturalWidth<=260 && i.naturalHeight<=260 && r.width>=160 && r.height>=160 && main.contains(i) && (r.width>i.naturalWidth*1.05||seul)) out.push(['PICTO',lab(i)+' picto de '+i.naturalWidth+'px affiché en '+Math.round(r.width)+'px : trop gros pour un pictogramme']);
   // Exception (DA 40, 2 nov.) : les photos de la DA (/_da/img/, photos client sans texte) sont recadrées volontairement
   // comme dans le collage de la maquette ; la règle reste entière pour les visuels du site actuel (affiches, vignettes texte).
   const daPhoto=(i.currentSrc||i.src).includes('/_da/img/');
   if(fit==='cover'&&r.width>60&&r.height>60&&!daPhoto){const nr=i.naturalWidth/i.naturalHeight, br=r.width/r.height; const crop=1-Math.min(nr,br)/Math.max(nr,br); if(crop>0.22) out.push(['RECADREE',lab(i)+' coupée à '+Math.round(crop*100)+' %']);}
   if(main.contains(i) && vw>=900){ let p=i.parentElement; while(p&&p!==main&&p.getBoundingClientRect().width<r.width*1.05) p=p.parentElement;
     if(p&&p!==main){const pr=p.getBoundingClientRect(); const txt=(p.innerText||'').trim().length;
       // une planche de plusieurs images (galerie) n'est pas une image « seule » : la règle ne vise que l'image isolée
       const nimg=[...p.querySelectorAll('img')].filter(vis).length;
       if(pr.width>600 && r.width<pr.width*0.55 && txt<40 && r.width>60 && nimg<2) out.push(['ETROITE',lab(i)+' '+Math.round(r.width)+'px dans un bloc de '+Math.round(pr.width)+'px']);}}
 }
 const h1=document.querySelector('h1'); const h1s=h1&&vis(h1)?parseFloat(getComputedStyle(h1).fontSize):0;
 if(h1s) for(const h of main.querySelectorAll('h2,h3,h4,h5,h6')){ if(!vis(h)) continue; const s=parseFloat(getComputedStyle(h).fontSize); if(s>h1s+0.5||(h.tagName==='H2'&&s>h1s*0.72&&s>40)) out.push(['TITRE',h.tagName+' '+Math.round(s)+'px ≥ h1 '+Math.round(h1s)+'px : '+(h.innerText||'').slice(0,60)]); }
 for(const e of main.querySelectorAll('p,li,dd,td,div,span')){ if(!vis(e)) continue; if(e.children.length>2&&e.tagName==='DIV') continue;
   const t=(e.innerText||'').trim(); if(t.length<28) continue; const r=e.getBoundingClientRect(); const lh=parseFloat(getComputedStyle(e).lineHeight)||parseFloat(getComputedStyle(e).fontSize)*1.4;
   // Précision (DA 40, 2 nov.) : des lignes courtes séparées par des <br> voulus (adresse, liste de noms) ne sont pas une colonne étroite.
   const brs=e.querySelectorAll('br').length;
   if(r.width<250 && vw>=900 && r.height>lh*2.6 && brs<Math.round(r.height/lh)-1 && !e.closest('nav,aside,header,footer,.crumb')) out.push(['COLONNE',lab(e)+' '+Math.round(r.width)+'px, '+Math.round(r.height/lh)+' lignes : '+t.slice(0,50)]);
   if(e.tagName==='P'){const fs=parseFloat(getComputedStyle(e).fontSize); if(r.width/fs>52 && t.length>160) out.push(['LIGNES',lab(e)+' '+Math.round(r.width/(fs*0.52))+' car./ligne']);}
 }
 // grands vides : on balaie la hauteur du contenu par bandes de 20 px
 const mr=main.getBoundingClientRect(); const top=mr.top+scrollY, bot=top+mr.height; const occ=[];
 for(const e of main.querySelectorAll('*')){ if(!vis(e)) continue; if(e.children.length&&!(e.tagName==='IMG'||e.tagName==='IFRAME'||(e.innerText||'').trim())) continue; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); const paint=e.tagName==='IMG'||e.tagName==='IFRAME'||e.tagName==='svg'||cs.backgroundImage!=='none'||(cs.backgroundColor&&cs.backgroundColor!=='rgba(0, 0, 0, 0)')||(e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())); if(paint) occ.push([r.top+scrollY,r.bottom+scrollY]); }
 occ.sort((a,b)=>a[0]-b[0]); let cur=top; for(const [a,b] of occ){ if(a-cur>420 && a<bot) out.push(['VIDE',Math.round(a-cur)+'px vides vers y='+Math.round(cur)]); cur=Math.max(cur,b); }
 // dédoublonnage
 const seen=new Set(); return out.filter(x=>{const k=x[0]+x[1];if(seen.has(k))return false;seen.add(k);return true;}).slice(0,40);
})()`;

async function worker(list, res) {
  const c = await launch();
  for (const {p, w} of list) {
    try {
      await c.send('Emulation.setDeviceMetricsOverride', {width: w, height: 900, deviceScaleFactor: 1, mobile: w < 600});
      const ld = c.once('Page.loadEventFired', 25000);
      await c.send('Page.navigate', {url: base + p}); await ld; await c.sleep(600);
      const r = await c.send('Runtime.evaluate', {expression: probe, awaitPromise: true, returnByValue: true, timeout: 40000});
      const issues = (r.result && r.result.value) || [['ERREUR', JSON.stringify(r.exceptionDetails || r.result).slice(0, 200)]];
      res.push({p, w, issues});
      console.log((issues.length ? '✗' : '✓'), w, p, issues.map(x => x[0]).join(' '));
      if (shots && (issues.length || process.env.TOUTES)) {
        const H = (await c.send('Runtime.evaluate', {expression: 'document.documentElement.scrollHeight', returnByValue: true})).result.value;
        await c.send('Emulation.setDeviceMetricsOverride', {width: w, height: Math.min(H, 14000), deviceScaleFactor: 1, mobile: w < 600});
        await c.sleep(400);
        const s = await c.send('Page.captureScreenshot', {format: 'jpeg', quality: 60, captureBeyondViewport: true});
        fs.writeFileSync(path.join(shots, (p.replace(/[^\w]+/g, '_') || 'accueil') + '_' + w + '.jpg'), Buffer.from(s.data, 'base64'));
      }
    } catch (e) { res.push({p, w, issues: [['ERREUR', String(e).slice(0, 200)]]}); console.log('!', w, p, String(e).slice(0, 120)); }
  }
  await c.close();
}
const jobs = []; for (const p of paths) for (const w of widths) jobs.push({p, w});
const res = []; const chunks = Array.from({length: par}, (_, i) => jobs.filter((_, k) => k % par === i));
await Promise.all(chunks.map(ch => worker(ch, res)));
const bad = res.filter(r => r.issues.length);
const tally = {}; for (const r of bad) for (const [k] of r.issues) tally[k] = (tally[k] || 0) + 1;
console.log(`\n${res.length - bad.length}/${res.length} vues sans défaut ·`, JSON.stringify(tally));
if (out) fs.writeFileSync(out, JSON.stringify(res.sort((a, b) => a.p.localeCompare(b.p) || a.w - b.w), null, 1));
