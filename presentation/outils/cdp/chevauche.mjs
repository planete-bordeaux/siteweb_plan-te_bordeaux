// Contrôle des chevauchements aux largeurs intermédiaires (Mac en demi-écran, remarque de Cécile du 1er déc.)
//   node chevauche.mjs <base> <largeurs 700,820,…> <chemin>...   (SHOTS=dossier pour des captures)
// Signale : DEBORDE (scroll horizontal), CHEVAUCHE (deux textes qui se recouvrent),
// COUPE (texte rogné par overflow:hidden), MOT (mot d'un titre coupé sur deux lignes).
import fs from 'node:fs';import path from 'node:path';import {launch} from './cdp.mjs';
const [base,ws,...pages]=process.argv.slice(2);const widths=ws.split(',').map(Number);const shots=process.env.SHOTS||'';
if(shots)fs.mkdirSync(shots,{recursive:true});
const probe=`(()=>{const out=[];const vw=document.documentElement.clientWidth;
const vis=e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>1&&r.height>1&&cs.visibility!=='hidden'&&+cs.opacity>0.05;};
const lab=e=>{let s=e.tagName.toLowerCase();const c=(typeof e.className==='string'?e.className:'').trim().split(/\\s+/).slice(0,2).join('.');if(c)s+='.'+c;return s+' «'+(e.innerText||'').trim().slice(0,40).replace(/\\s+/g,' ')+'»';};
if(document.documentElement.scrollWidth>vw+1)out.push(['DEBORDE',document.documentElement.scrollWidth+' pour '+vw]);
const hidden=e=>{for(let p=e;p;p=p.parentElement){const cs=getComputedStyle(p);if(cs.display==='none'||cs.visibility==='hidden')return true;if(p.tagName==='DETAILS'&&!p.open&&p!==e&&!e.closest('summary'))return true;}return false;};
// feuilles de texte : éléments ayant du texte direct
const leaves=[];const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
while(n=tw.nextNode()){if(!n.data.trim())continue;const e=n.parentElement;if(!e||['SCRIPT','STYLE','NOSCRIPT','OPTION','TITLE'].includes(e.tagName))continue;
 if(hidden(e))continue;const rg=document.createRange();rg.selectNodeContents(n);for(const r of rg.getClientRects()){if(r.width<2||r.height<2)continue;leaves.push({e,r,t:n.data.trim().slice(0,30)});}}
// position fixe/sticky (en-tête) : ignorée pour les chevauchements
const fixed=e=>{for(let p=e;p;p=p.parentElement){const cs=getComputedStyle(p);if(cs.position==='fixed'||cs.position==='sticky')return true;}return false;};
const L=leaves.filter(x=>!fixed(x.e));const seen=new Set();
for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j];if(a.e===b.e||a.e.contains(b.e)||b.e.contains(a.e))continue;
 const ix=Math.min(a.r.right,b.r.right)-Math.max(a.r.left,b.r.left),iy=Math.min(a.r.bottom,b.r.bottom)-Math.max(a.r.top,b.r.top);
 if(ix>4&&iy>Math.min(a.r.height,b.r.height)*0.35){const k=a.t+'|'+b.t;if(seen.has(k))continue;seen.add(k);out.push(['CHEVAUCHE','«'+a.t+'» × «'+b.t+'» y='+Math.round(a.r.top+scrollY)]);}}
// texte rogné
for(const e of document.querySelectorAll('body *')){if(hidden(e)||!vis(e))continue;const cs=getComputedStyle(e);if(!/hidden|clip/.test(cs.overflowX+cs.overflow))continue;
 if(!(e.innerText||'').trim())continue;if(e.scrollWidth>e.clientWidth+3&&cs.textOverflow!=='ellipsis'&&!e.matches('[class*=marq],[class*=defil],[class*=track],[class*=slider],[class*=carou]'))out.push(['COUPE',lab(e)+' '+e.scrollWidth+'>'+e.clientWidth]);}
// mot coupé dans un titre
for(const h of document.querySelectorAll('h1,h2,h3,.edo')){if(hidden(h)||!vis(h))continue;const t=document.createTreeWalker(h,NodeFilter.SHOW_TEXT);let x;
 while(x=t.nextNode()){const re=/[^\\s]{4,}/g;let m;while(m=re.exec(x.data)){const rg=document.createRange();rg.setStart(x,m.index);rg.setEnd(x,m.index+m[0].length);const tops=new Set([...rg.getClientRects()].filter(r=>r.width>1).map(r=>Math.round(r.top)));if(tops.size>1)out.push(['MOT',h.tagName.toLowerCase()+' «'+m[0]+'»']);}}}
return out;})()`;
const c=await launch();
for(const W of widths){await c.send('Emulation.setDeviceMetricsOverride',{width:W,height:900,deviceScaleFactor:1,mobile:false});
 for(const p of pages){const ld=c.once('Page.loadEventFired',45000);await c.send('Page.navigate',{url:base+p});await ld;await c.sleep(1200);
  await c.send('Runtime.evaluate',{expression:"document.querySelectorAll('[loading=lazy]').forEach(i=>i.loading='eager');document.querySelectorAll('.rv,[class*=reveal]').forEach(e=>e.classList.add('in','is-in','vu'));window.scrollTo(0,document.body.scrollHeight)"});await c.sleep(700);
  await c.send('Runtime.evaluate',{expression:'window.scrollTo(0,0)'});await c.sleep(400);
  const {result}=await c.send('Runtime.evaluate',{expression:probe,returnByValue:true});const res=result.value||[];
  console.log(`${W} ${p} : ${res.length?res.length+' signalement(s)':'ok'}`);for(const r of res.slice(0,14))console.log('   ',r[0],r[1]);
  if(shots){const {result:h}=await c.send('Runtime.evaluate',{expression:'document.documentElement.scrollHeight',returnByValue:true});
   const s=await c.send('Page.captureScreenshot',{format:'jpeg',quality:65,captureBeyondViewport:true,clip:{x:0,y:0,width:W,height:Math.min(h.value,9000),scale:0.6}});
   fs.writeFileSync(path.join(shots,W+(p.replace(/[\/?=#]+/g,'_')||'_home')+'.jpg'),Buffer.from(s.data,'base64'));}}}
await c.close();
