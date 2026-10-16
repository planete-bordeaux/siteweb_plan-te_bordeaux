// Captures via le protocole DevTools de Chrome headless.
// usage: node cap.mjs jobs.json   (voir les champs lus plus bas)
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
const CH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const cfg=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const outDir=cfg.out; fs.mkdirSync(outDir,{recursive:true});
const port=9300+Math.floor(Math.random()*600);
const prof=path.join(path.dirname(new URL(import.meta.url).pathname),'cdp-prof-'+port);
fs.rmSync(prof,{recursive:true,force:true});
const chrome=spawn(CH,['--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check','--disable-extensions','--mute-audio',`--remote-debugging-port=${port}`,`--user-data-dir=${prof}`,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let wsUrl;
for(let i=0;i<60&&!wsUrl;i++){await sleep(250);try{const l=await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();const p=l.find(t=>t.type==='page');if(p)wsUrl=p.webSocketDebuggerUrl;}catch{}}
if(!wsUrl){console.error('no chrome');chrome.kill();process.exit(1);}
const ws=new WebSocket(wsUrl);await new Promise(r=>ws.addEventListener('open',r));
let id=0;const pend=new Map();const waiters=[];
ws.addEventListener('message',ev=>{const m=JSON.parse(ev.data);if(m.id&&pend.has(m.id)){const {res,rej}=pend.get(m.id);pend.delete(m.id);m.error?rej(new Error(m.error.message)):res(m.result);}else if(m.method){for(const w of waiters.slice()){if(w.method===m.method){waiters.splice(waiters.indexOf(w),1);w.res(m.params);}}}});
const send=(method,params={})=>new Promise((res,rej)=>{const i=++id;pend.set(i,{res,rej});ws.send(JSON.stringify({id:i,method,params}));});
const once=(method,ms)=>new Promise(res=>{const w={method,res};waiters.push(w);setTimeout(()=>{const k=waiters.indexOf(w);if(k>=0){waiters.splice(k,1);res(null);}},ms);});
const ev=async(expr)=>{const r=await send('Runtime.evaluate',{expression:expr,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
await send('Page.enable');await send('Runtime.enable');
if(cfg.clock){await send('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const R=Date,off=R.parse(${JSON.stringify(cfg.clock)})-R.now();class D extends R{constructor(...a){if(a.length===0)super(R.now()+off);else super(...a);}static now(){return R.now()+off;}}D.parse=R.parse;D.UTC=R.UTC;window.Date=D;})();`});}
let lastKey='';
for(const j of cfg.jobs){
  const w=j.w||1440,h=j.h||900,dpr=j.dpr||1,mobile=!!j.mobile;
  const key=[j.url,w,h,dpr,mobile].join('|');
  if(key!==lastKey||j.reload){
    await send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:dpr,mobile});
    await send('Emulation.setTouchEmulationEnabled',{enabled:mobile});
    const ld=once('Page.loadEventFired',30000);await send('Page.navigate',{url:j.url});await ld;
    await sleep(j.wait??2500);lastKey=key;
    if(cfg.css||j.css)await ev(`(()=>{const s=document.createElement('style');s.textContent=${JSON.stringify((cfg.css||'')+(j.css||''))};document.head.appendChild(s);})()`);
  }
  if(j.eval)await ev(j.eval);
  if(j.scrollTo!==undefined){
    const y=await ev(`(()=>{const t=${JSON.stringify(j.scrollTo)};let y=typeof t==='number'?t:(document.querySelector(t).getBoundingClientRect().top+scrollY);y+=${j.offset||0};if(window.lenis&&lenis.scrollTo)lenis.scrollTo(y,{immediate:true});window.scrollTo(0,y);return Math.round(scrollY);})()`);
    await sleep(j.after??1400);
    if(j.log)console.log(j.name,'scrollY',y);
  }
  if(j.probe){console.log(j.name,'probe',JSON.stringify(await ev(j.probe)));}
  if(j.pdf){await ev('document.fonts.ready.then(()=>1)');const r=await send('Page.printToPDF',{printBackground:true,preferCSSPageSize:true,paperWidth:j.pw||20,paperHeight:j.ph||11.25,marginTop:0,marginBottom:0,marginLeft:0,marginRight:0,displayHeaderFooter:false});fs.writeFileSync(j.pdf,Buffer.from(r.data,'base64'));console.log('PDF',j.pdf,Math.round(fs.statSync(j.pdf).size/1024)+'KB');}
  if(j.name){
    const fmt=j.png?'png':'jpeg';const opt={format:fmt};if(fmt==='jpeg')opt.quality=j.q||90;
    if(j.clipSel){const r=await ev(`(()=>{const b=document.querySelector(${JSON.stringify(j.clipSel)}).getBoundingClientRect();return {x:b.left+scrollX,y:b.top+scrollY,width:b.width,height:b.height};})()`);opt.clip={...r,scale:1};opt.captureBeyondViewport=true;}
    if(j.full){const m=await send('Page.getLayoutMetrics');const cs=m.cssContentSize||m.contentSize;opt.clip={x:0,y:0,width:w,height:Math.min(cs.height,j.maxH||16000),scale:1};opt.captureBeyondViewport=true;}
    const shot=await send('Page.captureScreenshot',opt);
    const f=path.join(outDir,j.name+'.'+(fmt==='png'?'png':'jpg'));fs.writeFileSync(f,Buffer.from(shot.data,'base64'));console.log('OK',j.name,Math.round(fs.statSync(f).size/1024)+'KB');
  }
}
ws.close();chrome.kill();await sleep(400);fs.rmSync(prof,{recursive:true,force:true});
