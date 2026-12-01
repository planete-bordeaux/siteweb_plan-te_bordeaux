// Capture pleine page : node full.mjs <dossier> <base> <chemin>... (largeur 1440, ou W=390)
import fs from 'node:fs';import path from 'node:path';import {launch} from './cdp.mjs';
const [out,base,...pages]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const W=+(process.env.W||1440);const c=await launch();
await c.send('Emulation.setDeviceMetricsOverride',{width:W,height:900,deviceScaleFactor:1,mobile:W<700});
for(const p of pages){const ld=c.once('Page.loadEventFired',45000);await c.send('Page.navigate',{url:base+p});await ld;await c.sleep(2500);
 await c.send('Runtime.evaluate',{expression:"document.querySelectorAll('[loading=lazy]').forEach(i=>i.loading='eager');window.scrollTo(0,document.body.scrollHeight);"});await c.sleep(1500);
 await c.send('Runtime.evaluate',{expression:"window.scrollTo(0,0)"});await c.sleep(500);
 const {result}=await c.send('Runtime.evaluate',{expression:'document.documentElement.scrollHeight',returnByValue:true});const H=Math.min(result.value,14000);
 const s=await c.send('Page.captureScreenshot',{format:'jpeg',quality:70,captureBeyondViewport:true,clip:{x:0,y:0,width:W,height:H,scale:+(process.env.SC||0.5)}});
 const f=path.join(out,(p.replace(/[\/?=#]+/g,'_')||'home')+'.jpg');fs.writeFileSync(f,Buffer.from(s.data,'base64'));console.log('OK',f,H);}
await c.close();
