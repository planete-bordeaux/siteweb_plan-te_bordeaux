// Petit client CDP pour Chrome headless (partagé par check.mjs et prev.mjs)
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import os from 'node:os';import net from 'node:net';
// Port de débogage libre, demandé au système (plusieurs contrôles peuvent tourner en même temps)
const freePort=()=>new Promise((res,rej)=>{const s=net.createServer();s.unref();s.on('error',rej);s.listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>res(p));});});
const CH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
export const AGE_KEYS={};for(let n=21;n<=60;n++){AGE_KEYS['pb'+n+'-age']='ok';}Object.assign(AGE_KEYS,{'pb22-age':'oui','pb-da23-age':'yes'});
export async function launch(){
  const port=await freePort();const prof=fs.mkdtempSync(path.join(os.tmpdir(),'cdp-'));
  const chrome=spawn(CH,['--headless=new','--hide-scrollbars','--no-first-run','--disable-extensions','--mute-audio','--enable-unsafe-swiftshader','--use-angle=swiftshader',`--remote-debugging-port=${port}`,`--user-data-dir=${prof}`,'about:blank'],{stdio:'ignore'});
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));let wsUrl;
  for(let i=0;i<80&&!wsUrl;i++){await sleep(250);try{const l=await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();const p=l.find(t=>t.type==='page');if(p)wsUrl=p.webSocketDebuggerUrl;}catch{}}
  const ws=new WebSocket(wsUrl);await new Promise(r=>ws.addEventListener('open',r));
  let id=0;const pend=new Map();const waiters=[];const listeners=[];
  ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id&&pend.has(m.id)){const {res,rej}=pend.get(m.id);pend.delete(m.id);m.error?rej(new Error(m.error.message)):res(m.result);return;}for(const w of [...waiters])if(w.method===m.method){waiters.splice(waiters.indexOf(w),1);w.res(m.params);}for(const l of listeners)l(m);});
  const send=(method,params={})=>new Promise((res,rej)=>{const i=++id;pend.set(i,{res,rej});ws.send(JSON.stringify({id:i,method,params}));});
  const once=(method,ms)=>new Promise(res=>{const w={method,res};waiters.push(w);setTimeout(()=>{const k=waiters.indexOf(w);if(k>=0){waiters.splice(k,1);res(null);}},ms);});
  await send('Page.enable');await send('Runtime.enable');await send('Log.enable');
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`try{const v=${JSON.stringify(AGE_KEYS)};for(const k in v){sessionStorage.setItem(k,v[k]);localStorage.setItem(k,v[k]);}}catch(e){}`});
  const close=async()=>{ws.close();chrome.kill();await sleep(400);fs.rmSync(prof,{recursive:true,force:true});};
  return {send,once,sleep,close,onEvent:(f)=>listeners.push(f)};
}
