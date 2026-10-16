# Rend la bande de photos du héros DA 20 glissable. Repart toujours des .bak.
import re
NB=' '
h=open('da20_head.bak.html',encoding='utf-8').read()
b=open('da20_body.bak.html',encoding='utf-8').read()
t=open('da20_tail.bak.html',encoding='utf-8').read()
def sub(s,old,new,label):
    assert s.count(old)==1,('introuvable ou multiple: '+label,s.count(old))
    return s.replace(old,new)
# ---------- CSS
h=sub(h,""".ribbon{margin-top:clamp(44px,5.6vw,80px);padding-bottom:clamp(64px,7vw,110px);overflow:hidden}
.ribbon .track{display:flex;gap:18px;align-items:flex-start;padding-left:max(32px,calc((100vw - 1320px)/2));width:max-content;will-change:transform}""",
""".ribbon{margin-top:clamp(44px,5.6vw,80px);overflow-x:auto;overflow-y:hidden;overscroll-behavior-x:contain;scrollbar-width:none;cursor:grab;user-select:none;-webkit-user-select:none}
.ribbon::-webkit-scrollbar{display:none}
.ribbon.drag{cursor:grabbing}
.ribbon:focus-visible{outline:2px solid var(--red);outline-offset:-2px}
.ribbon .track{display:flex;gap:18px;align-items:flex-start;padding:0 max(32px,calc((100vw - 1320px)/2));width:max-content}""","ribbon css")
h=sub(h,".ribbon img{width:100%;height:100%;object-fit:cover;transition:transform .9s var(--e)}",
""".ribbon img{width:100%;height:100%;object-fit:cover;transition:transform .9s var(--e);-webkit-user-drag:none;pointer-events:none}
.rnav{display:flex;align-items:center;gap:20px;margin-top:26px;padding-bottom:clamp(56px,6vw,96px)}
.rnav .hint{display:inline-flex;align-items:center;gap:8px;font-family:"Syne",sans-serif;font-weight:600;font-size:.82rem;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);white-space:nowrap}
.rnav .hint svg{width:20px;height:20px;flex:none}
.rnav .bar{flex:1;min-width:40px;height:3px;background:var(--rule);position:relative;border-radius:3px;overflow:hidden}
.rnav .bar span{position:absolute;top:0;bottom:0;left:0;width:30%;background:var(--ink);border-radius:3px}
.rnav .arr{display:flex;gap:10px;flex:none}
.rnav button{width:48px;height:48px;border-radius:50%;background:var(--ink);color:#fff;display:grid;place-items:center;transition:opacity .25s,transform .3s var(--e)}
.rnav button:hover:not([disabled]){transform:scale(1.06)}
.rnav button[disabled]{opacity:.22;cursor:default}
.rnav button svg{width:18px;height:18px}""","ribbon img")
h=sub(h,"@media (max-width:700px){\n  .wrap{width:min(1320px,calc(100% - 32px))}",
"@media (max-width:700px){\n  .wrap{width:min(1320px,calc(100% - 32px))}\n  .ribbon .track{padding:0 16px;gap:12px}.rnav{gap:14px;margin-top:20px}.rnav .hint{display:none}","mobile")
# HERO_CLIP : pas de débord horizontal pendant l'entrée des autocollants
h=sub(h,'.ribbon::-webkit-scrollbar{display:none}','#hero{overflow-x:clip}\n.ribbon::-webkit-scrollbar{display:none}','hero clip')
# ---------- HTML
b=sub(b,'<div class="ribbon" aria-label="Planète Bordeaux en images"><div class="track" id="track">',
'<div class="ribbon" id="ribbon" tabindex="0" role="region" aria-label="Planète Bordeaux en images, à faire glisser"><div class="track" id="track">',"ribbon open")
L='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H6M11 6l-6 6 6 6"/></svg>'
R='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg>'
H='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M5 12l3-3M5 12l3 3M19 12l-3-3M19 12l-3 3"/></svg>'
nav=('\n  <div class="wrap rnav"><span class="hint">'+H+'Faites glisser</span>'
     '<div class="bar" aria-hidden="true"><span id="rbar"></span></div>'
     '<div class="arr"><button type="button" id="rPrev" aria-label="Photos précédentes" aria-controls="ribbon">'+L+'</button>'
     '<button type="button" id="rNext" aria-label="Photos suivantes" aria-controls="ribbon">'+R+'</button></div></div>')
i=b.index('id="track"'); j=b.index('</section>',i); k=b.rindex('</div></div>',i,j)+len('</div></div>')
b=b[:k]+nav+b[k:]
b,n=re.subn(r'<figure class="([psl])"><img ',r'<figure class="\1"><img draggable="false" ',b); assert n==12,n
b,n=re.subn(r'<li>Au défilement\s?:\s?la bande de photos glisse avec la page, (chaque titre[^<]*)</li>',
  lambda m:'<li>La bande de photos se fait glisser à la main'+NB+': souris, trackpad, doigt, flèches ou clavier, avec une jauge de position</li><li>Au défilement'+NB+': '+m.group(1)+'</li>',b); assert n==1,n
# ---------- JS
t=sub(t,"  const track=$('#track');\n  gsap.to(track,{x:()=>-Math.min(760,Math.max(0,track.scrollWidth-innerWidth)*.4),ease:'none',scrollTrigger:{trigger:'#hero',start:'top top',end:'bottom top',scrub:.6,invalidateOnRefresh:true}});\n","","drift")
JS='''/* ---- bande de photos glissable ---- */
function initRibbon(){const r=$('#ribbon'),bar=$('#rbar'),prev=$('#rPrev'),next=$('#rNext');if(!r||!bar)return;
  const upd=()=>{const max=r.scrollWidth-r.clientWidth,w=r.scrollWidth?Math.min(1,r.clientWidth/r.scrollWidth):1;bar.style.width=(w*100)+'%';bar.style.left=(max>0?r.scrollLeft/max*(1-w)*100:0)+'%';prev.disabled=r.scrollLeft<=2;next.disabled=r.scrollLeft>=max-2;};
  r.addEventListener('scroll',upd,{passive:true});addEventListener('resize',upd);addEventListener('load',upd);upd();
  const beh=()=>STATIC?'auto':'smooth',step=()=>Math.max(240,Math.round(r.clientWidth*.7));
  prev.addEventListener('click',()=>r.scrollBy({left:-step(),behavior:beh()}));
  next.addEventListener('click',()=>r.scrollBy({left:step(),behavior:beh()}));
  r.addEventListener('keydown',e=>{if(e.key!=='ArrowRight'&&e.key!=='ArrowLeft')return;e.preventDefault();r.scrollBy({left:(e.key==='ArrowRight'?1:-1)*Math.round(step()/2),behavior:beh()});});
  let down=false,moved=false,x0=0,s0=0,lx=0,lt=0,v=0,raf=0;
  r.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse'||e.button!==0)return;cancelAnimationFrame(raf);r.classList.remove('drag');down=true;moved=false;x0=lx=e.clientX;s0=r.scrollLeft;lt=performance.now();v=0;});
  r.addEventListener('pointermove',e=>{if(!down)return;if(!(e.buttons&1)){down=false;return;}const dx=e.clientX-x0;
    if(!moved){if(Math.abs(dx)<5)return;moved=true;r.classList.add('drag');try{r.setPointerCapture(e.pointerId);}catch(_){}}
    r.scrollLeft=s0-dx;const t=performance.now();if(t>lt){v=(e.clientX-lx)/(t-lt);lx=e.clientX;lt=t;}});
  const end=()=>{if(!down)return;down=false;if(!moved)return;if(performance.now()-lt>90)v=0;let vel=STATIC?0:v*16;
    const glide=()=>{if(Math.abs(vel)<.5){r.classList.remove('drag');return;}r.scrollLeft-=vel;vel*=.93;raf=requestAnimationFrame(glide);};glide();};
  r.addEventListener('pointerup',end);r.addEventListener('pointercancel',end);r.addEventListener('lostpointercapture',end);
  r.addEventListener('click',e=>{if(moved){e.preventDefault();e.stopPropagation();moved=false;}},true);}

/* ---- démarrage ---- */'''
t=sub(t,'/* ---- démarrage ---- */',JS,"start marker")
t=sub(t,'function start(){buildMaisons();','function start(){initRibbon();buildMaisons();',"start()")
open('da20_head.html','w',encoding='utf-8').write(h)
open('da20_body.html','w',encoding='utf-8').write(b)
open('da20_tail.html','w',encoding='utf-8').write(t)
print('patched OK')
