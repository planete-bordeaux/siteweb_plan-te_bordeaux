// Contrôle d'une maquette : node check.mjs <base-url> <dossier-sortie> <page.html>...
// Pour chaque page : accueil, #salles, #article, en desktop 1440 et mobile 390.
// Affiche « page d|m {json} » : load, sw (largeur défilable) / cw (largeur visible), éléments qui débordent (wide),
// images cassées, images sans alt, ancres cassées, polices en erreur, h1, et les erreurs console (log, EXC/ERROR).
import fs from 'node:fs';import path from 'node:path';import {launch} from './cdp.mjs';
const [base,out,...pages]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const c=await launch();const results={};let log=[];
c.onEvent(m=>{if(m.method==='Runtime.exceptionThrown')log.push('EXC '+(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text).slice(0,300));
 if(m.method==='Log.entryAdded'&&m.params.entry.level==='error')log.push('ERROR '+m.params.entry.text.slice(0,300)+' '+(m.params.entry.url||''));
 if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')log.push('ERROR console '+m.params.args.map(a=>a.value||a.description||'').join(' ').slice(0,300));});
const probe=`(()=>{const d=document.documentElement,cw=d.clientWidth,sw=d.scrollWidth;const wide=[];
for(const e of document.querySelectorAll('body *')){const r=e.getBoundingClientRect();if(r.width&&r.right>cw+1&&getComputedStyle(e).position!=='fixed'){let p=e.parentElement,clip=false;while(p&&p!==document.body){const o=getComputedStyle(p).overflowX;if(o==='hidden'||o==='clip'||o==='auto'||o==='scroll'){clip=true;break}p=p.parentElement}if(!clip)wide.push((e.tagName.toLowerCase()+'.'+(e.className&&e.className.baseVal!==undefined?e.className.baseVal:e.className||'')).slice(0,60)+' r='+Math.round(r.right))}if(wide.length>15)break}
const imgs=[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.getAttribute('src')).map(i=>i.getAttribute('src').slice(0,60));
const noalt=[...document.images].filter(i=>!i.hasAttribute('alt')).length;
const brokenAnchors=[...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!/^#(accueil|salles|article|vous-etes|fiche|top)$/.test(h)&&!document.getElementById(decodeURIComponent(h.slice(1)))).slice(0,10);
const deadLinks=[...document.querySelectorAll('a[href=""],a:not([href])')].filter(a=>!a.getAttribute('role')&&a.offsetParent).length;
const fonts=[...document.fonts].filter(f=>f.status==='error').map(f=>f.family);
return {sw,cw,h:d.scrollHeight,wide,imgs,noalt,deadLinks,brokenAnchors,lorem:/lorem ipsum/i.test(document.body.innerText)||null,fonts,lang:d.lang,h1:document.querySelectorAll('h1').length}})()`;
for(const p of pages){for(const [k,w,h,mob] of [['d',1440,900,false],['m',390,844,true]]){
  await c.send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:mob});
  for(const hash of ['','#salles','#article']){
    log=[];const ld=c.once('Page.loadEventFired',20000);
    await c.send('Page.navigate',{url:base+p+(hash||'')});const loaded=await ld;await c.sleep(hash?1500:3500);
    const r=await c.send('Runtime.evaluate',{expression:probe,returnByValue:true});const pr=r.result.value;
    const name=p+(hash?' '+hash:'');const key=name+'|'+k;results[key]={load:!!loaded,probe:pr,log:[...log]};
    console.log(name,k,JSON.stringify(results[key]));
    const s=await c.send('Page.captureScreenshot',{format:'jpeg',quality:70});
    fs.writeFileSync(path.join(out,(p+(hash||'')+'_'+k).replace(/[^\w]+/g,'_')+'.jpg'),Buffer.from(s.data,'base64'));
  }}}
fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(results,null,1));
await c.close();
