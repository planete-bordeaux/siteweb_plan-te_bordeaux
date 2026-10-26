// Aperçu de l'accueil en 1440×900 : node prev.mjs <dossier> <page.html>...  (serveur 8790, racine du projet)
import fs from 'node:fs';import path from 'node:path';import {launch} from './cdp.mjs';
const [out,...pages]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const c=await launch();
await c.send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
for(const p of pages){const ld=c.once('Page.loadEventFired',45000);await c.send('Page.navigate',{url:'http://127.0.0.1:8790/maquettes/'+p+'?gl=force'});await ld;await c.sleep(5000);
 const s=await c.send('Page.captureScreenshot',{format:'png'});const f=path.join(out,p.replace('.html','.png'));fs.writeFileSync(f,Buffer.from(s.data,'base64'));console.log('OK',f);}
await c.close();
