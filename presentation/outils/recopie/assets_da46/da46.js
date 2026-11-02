/* DA 46 · script partagé (V2) : celui de la maquette 46 (en-tête, horaires en direct, bande de photos, carte des adhérents,
   salles et devis, « Vous êtes… ? », porte d'âge), sans routage par #gabarit, plus les comportements des pages du site actuel
   (recherche, menus déroulants, photos qui glissent, filtres des listes, millésimes, lexique, formulaires « maquette »).
   Rien n'est envoyé nulle part. Aucune animation ne cache de contenu : le surlignage et le pinceau ne font que décorer. */
(function(){
'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const root=document.documentElement,body=document.body;
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const L=body.dataset.lang==='en'?'en':'fr',BASE=body.dataset.base||'';
const T={fr:{mq:'Maquette : ce formulaire n’envoie rien.',fnok:'Maquette : cette combinaison de filtres n’a pas de page enregistrée. Seuls les filtres déjà publiés sur le site actuel sont repris.',empty:'Aucun résultat pour « {q} ».',open:'Ouvrir le menu',close:'Fermer le menu',until:'ouvert jusqu’à ',closed:'fermé · ',reopen:'rouvre à '},
 en:{mq:'Mock-up: this form sends nothing.',fnok:'Mock-up: no saved page for this filter combination.',empty:'No result for “{q}”.',open:'Open the menu',close:'Close the menu',until:'open until ',closed:'closed · ',reopen:'reopens at '}}[L];
const IMGP=k=>BASE+'/_da/img/'+k+'.webp';
const nb=s=>s.replace(/ ([:;?!»])/g,' $1').replace(/« /g,'« ');

/* ---- horaires en direct (bandeau de la DA) ---- */
const fmtT=s=>s.replace(/(\d{1,2})h(\d{2})?/g,(m,h,mm)=>h+' h'+(mm?' '+mm:''));
function stTxt(s){if(s.open)return T.until+fmtT(s.until||'');if(s.next)return T.closed+(/^\d/.test(s.next)?T.reopen:'')+fmtT(s.next);return fmtT(s.txt).toLowerCase();}
function paint(){if(!window.PB)return;
 $$('[data-status]').forEach(el=>{const s=PB.status(el.dataset.status);const t=stTxt(s);el.classList.toggle('open',s.open);el.innerHTML='<span class="lo">'+t+'</span>';el.title=t;});
 const n=PB.paris(),td=$('#today'),ts=$('#todayS');
 if(L==='en'){const D=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],M=['January','February','March','April','May','June','July','August','September','October','November','December'];if(td)td.textContent=D[n.getDay()]+' '+n.getDate()+' '+M[n.getMonth()];if(ts)ts.textContent=D[n.getDay()].slice(0,3)+' '+n.getDate()+' '+M[n.getMonth()].slice(0,3);}
 else{if(td)td.textContent=PB.today();if(ts)ts.textContent=PB.DAYS[n.getDay()].slice(0,3)+'. '+n.getDate()+' '+['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'][n.getMonth()];}
}

/* ---- surlignage et pinceau : décor seulement, le texte est toujours visible ---- */
function armHL(){
 const els=$$('.hl:not(.in),.mk:not(.in),.pz:not(.in)');
 if(RM||!('IntersectionObserver' in window)){els.forEach(e=>e.classList.add('in'));return;}
 const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const el=e.target;io.unobserve(el);setTimeout(()=>el.classList.add('in'),el.classList.contains('pz')?260:160);}}),{threshold:.5});
 els.forEach(e=>io.observe(e));
 /* filet de sécurité : tout est posé après 2,5 s, même sans défilement (captures pleine page) */
 setTimeout(()=>els.forEach(e=>e.classList.add('in')),2500);
}

/* ---- en-tête, menus ---- */
const hdr=$('#hdr');
if(hdr){const onScroll=()=>hdr.classList.toggle('scrolled',scrollY>8);addEventListener('scroll',onScroll,{passive:true});onScroll();}
const burger=$('#burger'),mnav=$('#mnav'),srch=$('#srch'),sb=$('#srchBtn');
function closeMenus(){
 if(mnav)mnav.classList.remove('open');
 if(burger){burger.setAttribute('aria-expanded','false');burger.setAttribute('aria-label',burger.dataset.open||T.open);burger.innerHTML='<svg class="ico" aria-hidden="true"><use href="#i-menu"/></svg>';}
 if(srch){srch.classList.remove('open');sb&&sb.setAttribute('aria-expanded','false');}
 $$('.nv.open').forEach(n=>{n.classList.remove('open');const b=$('.dd',n);b&&b.setAttribute('aria-expanded','false');});
 body.classList.remove('locked');
}
if(burger)burger.addEventListener('click',()=>{if(mnav.classList.contains('open')){closeMenus();return;}closeMenus();mnav.classList.add('open');burger.setAttribute('aria-expanded','true');burger.setAttribute('aria-label',burger.dataset.close||T.close);burger.innerHTML='<svg class="ico" aria-hidden="true"><use href="#i-close"/></svg>';body.classList.add('locked');});
$$('#mnav a').forEach(a=>a.addEventListener('click',closeMenus));
$$('.nv.has-sub').forEach(n=>{const b=$('.dd',n);b.addEventListener('click',e=>{e.stopPropagation();const o=!n.classList.contains('open');$$('.nv.open').forEach(x=>{if(x!==n){x.classList.remove('open');$('.dd',x).setAttribute('aria-expanded','false');}});n.classList.toggle('open',o);b.setAttribute('aria-expanded',o);});
 n.addEventListener('focusout',e=>{if(!n.contains(e.relatedTarget)){n.classList.remove('open');b.setAttribute('aria-expanded','false');}});});
document.addEventListener('click',e=>{if(!e.target.closest('.nv'))$$('.nv.open').forEach(n=>{n.classList.remove('open');$('.dd',n).setAttribute('aria-expanded','false');});});
addEventListener('keydown',e=>{if(e.key==='Escape')closeMenus();});

/* ---- recherche : toutes les pages (maquette et site actuel), sans quitter la maquette ---- */
let IX=null;
const q=$('#q'),res=$('#res');
const norm=s=>(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const LBL={da:{fr:'Planète Bordeaux',en:'Planète Bordeaux'},actualite:{fr:'Actualité',en:'News'},recette:{fr:'Accord mets et vins',en:'Food pairing'},cepage:{fr:'Cépage',en:'Grape'},vigneron:{fr:'Vie de vigneron',en:'Winegrower'},liste:{fr:'Rubrique',en:'Section'},page:{fr:'Page',en:'Page'},'page-titre':{fr:'Page',en:'Page'}};
function loadIx(){if(IX)return Promise.resolve(IX);return fetch(BASE+'/_da/search-'+L+'.json').then(r=>r.json()).then(j=>(IX=j)).catch(()=>(IX={pages:[],q:[]}));}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function renderRes(){if(!res||!q)return;const v=norm(q.value.trim());
 const list=v?(IX?IX.pages.filter(x=>{const t=norm(x[0]);return v.split(/\s+/).every(w=>t.includes(w));}):[]):(IX?IX.pages.filter(x=>x[2]==='da'):[]);
 res.innerHTML=list.length?list.slice(0,12).map(x=>'<a href="'+esc(x[1])+'"><b>'+esc(x[0])+'</b><span>'+esc((LBL[x[2]]||{})[L]||'')+'</span></a>').join(''):(v?'<p class="empty">'+esc(T.empty.replace('{q}',q.value.trim()))+'</p>':'');}
if(q){q.addEventListener('input',()=>loadIx().then(renderRes));q.form&&q.form.addEventListener('submit',e=>{e.preventDefault();loadIx().then(()=>{renderRes();const a=$('a',res);if(a)location.href=a.href;});});}
if(res)res.addEventListener('click',e=>{if(e.target.closest('a'))closeMenus();});
const ms=$('#mSearch');if(ms&&sb)ms.addEventListener('click',()=>sb.click());
if(sb)sb.addEventListener('click',()=>{const o=!srch.classList.contains('open');closeMenus();if(o){srch.classList.add('open');sb.setAttribute('aria-expanded','true');loadIx().then(renderRes);setTimeout(()=>q.focus(),30);}});
$$('form[data-search]').forEach(f=>{if(f.closest('#srch'))return;f.addEventListener('submit',e=>{e.preventDefault();const v=$('input[type=search]',f).value;if(sb&&q){sb.click();q.value=v;loadIx().then(renderRes);}});});

/* ---- bande de photos de l'accueil (DA 34) : au doigt et aux flèches, jamais automatique ---- */
const rb=$('#ribbon'),rbar=$('#rbar'),rPrev=$('#rPrev'),rNext=$('#rNext');
function rUpd(){if(!rb)return;const max=rb.scrollWidth-rb.clientWidth,w=rb.scrollWidth?Math.min(1,rb.clientWidth/rb.scrollWidth):1;rbar.style.width=(w*100)+'%';rbar.style.left=(max>0?rb.scrollLeft/max*(1-w)*100:0)+'%';rPrev.disabled=rb.scrollLeft<=2;rNext.disabled=rb.scrollLeft>=max-2;}
if(rb){const r=rb;
 r.addEventListener('scroll',rUpd,{passive:true});addEventListener('resize',rUpd);addEventListener('load',rUpd);
 const beh=()=>RM?'auto':'smooth',step=()=>Math.max(240,Math.round(r.clientWidth*.7));
 rPrev.addEventListener('click',()=>r.scrollBy({left:-step(),behavior:beh()}));
 rNext.addEventListener('click',()=>r.scrollBy({left:step(),behavior:beh()}));
 r.addEventListener('keydown',e=>{if(e.key!=='ArrowRight'&&e.key!=='ArrowLeft')return;e.preventDefault();r.scrollBy({left:(e.key==='ArrowRight'?1:-1)*Math.round(step()/2),behavior:beh()});});
 let down=false,moved=false,x0=0,s0=0,lx=0,lt=0,v=0,raf=0;
 r.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse'||e.button!==0)return;cancelAnimationFrame(raf);down=true;moved=false;x0=lx=e.clientX;s0=r.scrollLeft;lt=performance.now();v=0;});
 r.addEventListener('pointermove',e=>{if(!down)return;if(!(e.buttons&1)){down=false;return;}const dx=e.clientX-x0;
  if(!moved){if(Math.abs(dx)<5)return;moved=true;r.classList.add('drag');try{r.setPointerCapture(e.pointerId);}catch(_){}}
  r.scrollLeft=s0-dx;const t=performance.now();if(t>lt){v=(e.clientX-lx)/(t-lt);lx=e.clientX;lt=t;}});
 const end=()=>{if(!down)return;down=false;if(!moved)return;if(performance.now()-lt>90)v=0;let vel=RM?0:v*16;
  const glide=()=>{if(Math.abs(vel)<.5){r.classList.remove('drag');return;}r.scrollLeft-=vel;vel*=.92;raf=requestAnimationFrame(glide);};glide();};
 r.addEventListener('pointerup',end);r.addEventListener('pointercancel',end);r.addEventListener('lostpointercapture',end);
 r.addEventListener('click',e=>{if(moved){e.preventDefault();e.stopPropagation();moved=false;}},true);
 rUpd();}

/* ---- carte des adhérents (maquette, positions fictives) ---- */
const COLS={r:['Rouges','var(--rouge)'],p:['Rosés','var(--rose)'],w:['Blancs','var(--supblanc)'],c:['Crémants','var(--creme)']};
const AOPN={b:'Bordeaux',s:'Bordeaux Supérieur',c:'Crémant de Bordeaux'};
const FAM=['Dufau','Lestage','Ferrand','Arnaud','Martin','Bouyer','Marchal','Deyres','Lacoste','Garrigue','Peyrou','Bernadet','Castaing','Labat','Moreau','Sabourin','Teyssier','Videau','Lafon','Brunet','Darriet','Estève','Faure','Gaillard','Hostein','Jolivet','Laborde','Mouret','Naudin','Pujol','Roussel','Sarrazin'];
const KIND=['Vignobles','Domaine','Famille'];
const slug=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[^a-z]+/g,'-').replace(/^-|-$/g,'');
function initAdh(){if(!$('#adots'))return;let ADH=[],pinned=-1;
 const Cc={"Bordeaux":[259.8,395.7,'l',0],"Libourne":[388.1,344.1,'r',-4],"Langon":[385.1,547.8,'r',6],"Blaye":[228.4,239.6,'l',0]};
 $('#cities').innerHTML=Object.entries(Cc).map(([n,[x,y,a,dy]])=>{const l=a==='l';return '<g class="city"><circle cx="'+x+'" cy="'+y+'" r="3.2"/><text x="'+(l?x-10:x+10)+'" y="'+(y+5+dy)+'"'+(l?' text-anchor="end"':'')+'>'+n+'</text></g>';}).join('');
 const LBL=Object.entries(Cc).map(([n,[x,y,a]])=>{const w=n.length*10;return a==='l'?[x-10-w,y-8,x-10,y+8]:[x+10,y-8,x+10+w,y+8];});LBL.push([150,340,320,364]);
 const lands=$$('#lands path');let s=46;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;const pts=[];let guard=0;
 while(pts.length<FAM.length&&guard<6000){guard++;const x=150+rnd()*410,y=160+rnd()*440;if(x<215&&y>290)continue;const pt=new DOMPoint(x,y);let ok=false;for(const l of lands){try{if(l.isPointInFill(pt)){ok=true;break;}}catch(e){ok=true;break;}}if(!ok)continue;if(pts.some(([a,b])=>Math.hypot(a-x,b-y)<30))continue;if(Math.hypot(332-x,373-y)<30||Object.values(Cc).some(([a,b])=>Math.hypot(a-x,b-y)<22))continue;if(LBL.some(([x0,y0,x1,y1])=>x>x0-12&&x<x1+12&&y>y0-12&&y<y1+12))continue;pts.push([x,y]);}
 ADH=pts.map(([x,y],i)=>{const a=['b'];if(rnd()<.55)a.push('s');if(rnd()<.3)a.push('c');const cl=['r'];if(rnd()<.45)cl.push('p');if(rnd()<.5)cl.push('w');if(a.includes('c'))cl.push('c');const k=KIND[Math.floor(rnd()*KIND.length)];const n=k+' '+FAM[i];return {x,y,n,a,cl,w:slug(n)+'.fr'};});
 $('#adots').innerHTML=ADH.map((d,i)=>'<g class="ad" role="button" tabindex="0" aria-label="'+d.n+' : '+d.cl.map(c=>COLS[c][0].toLowerCase()).join(', ')+', '+d.w+'" data-i="'+i+'"><circle class="h" cx="'+d.x.toFixed(1)+'" cy="'+d.y.toFixed(1)+'" r="15"/><circle class="d" cx="'+d.x.toFixed(1)+'" cy="'+d.y.toFixed(1)+'" r="5.5"/></g>').join('');
 const fig=$('#amap'),tip=$('#atip');
 function tipOn(i,pin){const d=ADH[i],g=$('.ad[data-i="'+i+'"]');if(!g)return;$$('.ad.on').forEach(e=>e.classList.remove('on'));g.classList.add('on');
  tip.innerHTML='<b>'+d.n+'*</b><span class="cl">'+d.cl.map(c=>'<span><i style="--c:'+COLS[c][1]+'"></i>'+COLS[c][0]+'</span>').join('')+'</span><a href="#adherents" tabindex="-1">'+d.w+'*</a>';
  const f=fig.getBoundingClientRect(),r=g.querySelector('.d').getBoundingClientRect();const cx=r.left+r.width/2-f.left,cy=r.top+r.height/2-f.top;
  tip.style.left=Math.max(118,Math.min(f.width-118,cx))+'px';tip.style.top=cy+'px';tip.classList.toggle('below',cy<130);tip.classList.add('on');tip.classList.toggle('pin',!!pin);pinned=pin?i:-1;}
 function tipOff(force){if(pinned>=0&&!force)return;tip.classList.remove('on','pin');pinned=-1;$$('.ad.on').forEach(e=>e.classList.remove('on'));}
 $$('#adots .ad').forEach(g=>{const i=+g.dataset.i;
  g.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'&&pinned<0)tipOn(i);});
  g.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse')tipOff();});
  g.addEventListener('focus',()=>tipOn(i));g.addEventListener('blur',()=>tipOff(true));
  g.addEventListener('click',e=>{e.stopPropagation();if(pinned===i)tipOff(true);else tipOn(i,true);});
  g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();tipOn(i,true);}if(e.key==='Escape')tipOff(true);});});
 document.addEventListener('click',e=>{if(!e.target.closest('#atip'))tipOff(true);});
 $$('.afilt button').forEach(b=>b.addEventListener('click',()=>{const k=b.dataset.aop;$$('.afilt button').forEach(x=>x.setAttribute('aria-pressed',x===b));tipOff(true);let n=0;
  $$('#adots .ad').forEach(g=>{const ok=!k||ADH[+g.dataset.i].a.includes(k);g.classList.toggle('off',!ok);g.setAttribute('tabindex',ok?'0':'-1');if(ok)n++;});
  $('#adhN').textContent=n+' adhérents'+(k?' en AOP '+AOPN[k]:'')+' sur la carte*';}));
 $('#adhN').textContent=ADH.length+' adhérents sur la carte*';
}

/* ---- lettre d'information de l'accueil (maquette) ---- */
$$('form[data-form="nl"]').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();const m=f.querySelector('input[type=email]');if(!m.value||!m.checkValidity()){m.setAttribute('aria-invalid','true');m.focus();const n=$('#nlMsg');if(n)n.textContent='Indiquez une adresse e-mail valide, par exemple prenom@exemple.fr.';return;}f.closest('.nl').classList.add('done');}));

/* ---- location de salles : filtre par capacité, devis en trois étapes (rien n'est envoyé) ---- */
const F=$('#devisForm');
if(F){
 const ROOMS=[['Espace Bordeaux',250,385,'salle-espace','c_salle_04_salle',1],['Merlot',100,217,'salle-merlot','c_salle_02_salle'],['Sauvignon',80,92,'salle-sauvignon','c_salle_03_salle',1],['Cabernet',60,76,'salle-cabernet','c_salle_01_salle'],['Marinier',60,76,'salle-marinier','c_salle_05_salle'],['Salle de dégustation',40,120,'salle-degustation','c_salle_salle_degustation']];
 const fnb=$('#fnb'),fd=$('#fdate'),hint=$('#hint');
 function applyFilter(min,sync){$$('.filt button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.min===min));
  let n=0;$$('#rooms .room[data-cap]').forEach(r=>{const ok=+r.dataset.cap>=min;r.classList.toggle('no',!ok);if(ok)n++;});
  $('#filtRes').textContent=min?(n+(n>1?' espaces conviennent':' espace convient')+(min>100?' à plus de 100 personnes':' jusqu’à '+min+' personnes')+'. Les autres sont grisés.'):'Six espaces, de 40 à 250 personnes.';
  if(sync&&min){fnb.value=min>100?150:min;suggest();}}
 $$('.filt button').forEach(b=>b.addEventListener('click',()=>applyFilter(+b.dataset.min,true)));
 const nameOf=r=>r[0].startsWith('Salle')||r[0].startsWith('Espace')?(r[0].startsWith('Espace')?'l’'+r[0]:'la '+r[0].toLowerCase()):'la salle '+r[0];
 $('#rsalle').innerHTML='<label data-cap="999"><input type="radio" name="salle" value="Conseillez-moi" checked><span class="cd"><span class="ph"><svg class="ico"><use href="#i-help"/></svg></span><b>Conseillez-moi</b><small>On choisit avec vous</small></span></label>'+ROOMS.map(r=>'<label data-cap="'+r[1]+'"><input type="radio" name="salle" value="'+r[0]+'"><span class="cd"><span class="ph"><img src="'+IMGP(r[4])+'" alt=""></span><b>'+r[0]+'</b><small>'+(r[0].startsWith('Salle de')?r[1]+' postes':(r[1]===250?'jusqu’à 250':r[1]+' pers.'))+' · '+r[2]+' m²</small></span></label>').join('');
 function best(n,t){if(t==='Dégustation de groupe'&&n<=40)return ROOMS[5];const c=ROOMS.filter(r=>r[1]>=n&&r[0]!=='Salle de dégustation').sort((a,b)=>a[1]-b[1]);return c[0]||null;}
 (function(){const t=window.PB?PB.paris():new Date();t.setDate(t.getDate()+1);fd.min=t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0');})();
 const ftype=()=>((F.querySelector('input[name=type]:checked')||{}).value)||'';
 const fsalle=()=>((F.querySelector('input[name=salle]:checked')||{}).value)||'Conseillez-moi';
 function suggest(){const n=+fnb.value||0,s=fsalle();const r=ROOMS.find(x=>x[0]===s);
  $$('#rsalle label').forEach(l=>l.classList.toggle('small',+l.dataset.cap<n));
  if(n<10){hint.textContent='Nos espaces accueillent des groupes à partir de 10 personnes.';return;}
  if(n>250){hint.textContent=nb('Au-delà de 250 personnes, appelez-nous au 05 57 97 19 20 : on étudie votre projet ensemble.');return;}
  const b=best(n,ftype()||'Séminaire');
  if(r&&n>r[1]){hint.textContent=nb(r[0]+' reçoit '+r[1]+' personnes : nous vous proposerons plutôt '+(b?nameOf(b)+'.':'un autre espace.'));return;}
  if(s==='Conseillez-moi'&&b){hint.textContent=nb('Pour '+n+' personnes, '+nameOf(b)+' ('+(b[1]===250?'jusqu’à 250':b[1])+' places) est la plus adaptée.');return;}
  hint.textContent='';}
 function setNb(v){v=Math.max(10,Math.min(250,v));fnb.value=v;suggest();}
 $('#minus').addEventListener('click',()=>setNb((+fnb.value||10)-10));$('#plus').addEventListener('click',()=>setNb((+fnb.value||10)+10));
 fnb.addEventListener('input',suggest);
 F.addEventListener('change',e=>{if(e.target.name==='type'){$('#fg-type').classList.remove('bad');suggest();}if(e.target.name==='salle')suggest();if(e.target.id==='frgpd'&&e.target.checked)$('#fg-rgpd').classList.remove('bad');});
 let step=1;
 function goStep(n,focus){step=n;$$('.fstep',F).forEach(f=>f.classList.toggle('cur',+f.dataset.step===n));
  $$('#steps li').forEach(li=>{const s=+li.dataset.s;li.classList.toggle('cur',s===n);li.classList.toggle('done',s<n);if(s===n)li.setAttribute('aria-current','step');else li.removeAttribute('aria-current');});
  if(n===3)recap();
  if(focus){const lg=$('.fstep.cur legend',F);lg&&lg.focus({preventScroll:true});F.scrollIntoView({block:'start',behavior:RM?'auto':'smooth'});}}
 function bad(id,on){const g=$(id);g.classList.toggle('bad',on);const i=g.querySelector('input.inp,textarea');if(i)i.setAttribute('aria-invalid',on?'true':'false');return on;}
 function check(n){let first=null;const mark=(id,c)=>{if(bad(id,c)&&!first)first=$(id);};
  if(n===1){mark('#fg-type',!ftype());const v=+fnb.value;if(v<10)fnb.value=10;if(v>250)fnb.value=250;}
  if(n===2){mark('#fg-date',!fd.value||fd.value<fd.min);}
  if(n===3){mark('#fg-nom',!$('#fnom').value.trim());mark('#fg-mail',!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test($('#fmail').value.trim()));mark('#fg-tel',$('#ftel').value.replace(/\D/g,'').length<9);mark('#fg-rgpd',!$('#frgpd').checked);}
  if(first){const f=first.querySelector('input,textarea');(f||first).focus({preventScroll:true});first.scrollIntoView({block:'center',behavior:RM?'auto':'smooth'});}
  return !first;}
 const DAYS=['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'],MONTHS=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
 function dateTxt(v){const d=new Date(v+'T12:00:00');return DAYS[d.getDay()]+' '+d.getDate()+' '+MONTHS[d.getMonth()]+' '+d.getFullYear();}
 function opts(){return $$('input[name=o]:checked',F).map(o=>o.value);}
 function recap(){const s=fsalle();$('#recap').innerHTML='<b>Votre demande&nbsp;:</b> '+ftype().toLowerCase()+' · '+fnb.value+' personnes · '+(fd.value?dateTxt(fd.value):'date à préciser')+' · '+(s==='Conseillez-moi'?'salle à conseiller':s)+(opts().length?' · '+opts().join(', ').toLowerCase():'')+'.';}
 $$('[data-next]',F).forEach(b=>b.addEventListener('click',()=>{if(check(step))goStep(+b.dataset.next,true);}));
 $$('[data-prev]',F).forEach(b=>b.addEventListener('click',()=>goStep(+b.dataset.prev,true)));
 F.addEventListener('submit',e=>{e.preventDefault();if(step<3){if(check(step))goStep(step+1,true);return;}if(!check(3))return;
  const s=fsalle();$('#doneTxt').textContent='L’équipe des salles vous rappelle sous 48 h ouvrées et vous envoie votre devis à '+$('#fmail').value.trim()+'.';
  $('#doneDl').innerHTML='<dt>Événement</dt><dd>'+ftype()+'</dd><dt>Date</dt><dd>'+dateTxt(fd.value)+'</dd><dt>Personnes</dt><dd>'+fnb.value+'</dd><dt>Salle</dt><dd>'+(s==='Conseillez-moi'?'À conseiller':s)+'</dd>'+(opts().length?'<dt>Options</dt><dd>'+opts().join(', ')+'*</dd>':'');
  $('#devis').classList.add('sent');const db=$('#doneBox');db.focus({preventScroll:true});db.scrollIntoView({block:'center',behavior:RM?'auto':'smooth'});});
 $('#again').addEventListener('click',()=>{F.reset();$$('.fg.bad',F).forEach(g=>g.classList.remove('bad'));suggest();goStep(1);$('#devis').classList.remove('sent');});
 ['#fnom','#fmail','#ftel','#fdate'].forEach(s=>$(s).addEventListener('input',()=>bad('#'+$(s).closest('.fg').id,false)));
 $$('[data-room]').forEach(b=>b.addEventListener('click',()=>{const r=$('#rsalle input[value="'+b.dataset.room+'"]');if(r)r.checked=true;suggest();goStep(1);$('#devis').scrollIntoView({behavior:RM?'auto':'smooth'});}));
 suggest();
}

/* ---- « Vous êtes… ? » : le profil demandé (#pf-…) est mis en avant ---- */
function markVous(){const h=location.hash.slice(1);$$('.pf').forEach(c=>c.classList.toggle('hi',c.id===h));}
if($('.pf')){markVous();addEventListener('hashchange',markVous);}

/* ---- photos qui glissent (pages du site actuel) ---- */
$$('[data-gal]').forEach(g=>{const tr=$('.g-tr',g),its=[...tr.children];if(!its.length)return;
 const host=g.closest('.hero')||g,pv=$('.g-p',host),nx=$('.g-n',host),ct=$('.g-ct b',host),tabs=$$('.hs-tabs a',host);
 const idx=()=>Math.round(tr.scrollLeft/Math.max(1,its[0].getBoundingClientRect().width+12));
 const go=i=>{i=Math.max(0,Math.min(its.length-1,i));tr.scrollTo({left:its[i].offsetLeft-tr.offsetLeft,behavior:RM?'auto':'smooth'});};
 const upd=()=>{const max=tr.scrollWidth-tr.clientWidth,i=max<=2?0:Math.min(its.length-1,Math.round(tr.scrollLeft/max*(its.length-1)));if(pv)pv.disabled=tr.scrollLeft<=2;if(nx)nx.disabled=tr.scrollLeft>=max-2;if(ct)ct.textContent=i+1;tabs.forEach((t,k)=>t.setAttribute('aria-pressed',k===i));};
 if(pv)pv.addEventListener('click',()=>go(idx()-1));if(nx)nx.addEventListener('click',()=>go(idx()+1));
 tabs.forEach((t,k)=>t.addEventListener('click',e=>{e.preventDefault();go(k);}));
 tr.addEventListener('scroll',()=>requestAnimationFrame(upd),{passive:true});addEventListener('resize',upd);
 tr.addEventListener('keydown',e=>{if(e.key==='ArrowRight'){e.preventDefault();go(idx()+1);}if(e.key==='ArrowLeft'){e.preventDefault();go(idx()-1);}});
 upd();});

/* ---- menu de gauche : replié sur mobile ---- */
$$('.lnav').forEach(n=>{const b=$('.ln-tog',n);if(b)b.addEventListener('click',()=>{const o=!n.classList.contains('open');n.classList.toggle('open',o);b.setAttribute('aria-expanded',o);});});

/* ---- listes : recherche dans la page, étiquettes, pages de filtres déjà publiées ---- */
$$('form[data-filter]').forEach(f=>{
 const path=f.dataset.filter,sec=f.closest('.filters'),msg=sec&&$('.f-msg',sec);
 const arch=$('.arch'),cards=arch?$$('.card',arch):[],none=$('.l-none');
 const fs=$('input.filter-search',f);
 const say=t=>{if(!msg)return;msg.textContent=t||'';msg.hidden=!t;};
 if(fs)fs.addEventListener('input',()=>{const v=norm(fs.value.trim());let n=0;cards.forEach(c=>{const ok=!v||norm(c.textContent).includes(v);c.hidden=!ok;if(ok)n++;});if(arch)arch.classList.toggle('filtering',!!v);if(none)none.hidden=!(v&&!n);});
 $$('.chips',f).forEach(ul=>{const as=$$('a',ul);as.forEach(a=>a.addEventListener('click',e=>{e.preventDefault();as.forEach(x=>{const on=x===a;x.setAttribute('aria-pressed',on);x.classList.toggle('active',on);});say('');}));});
 const sp=new URLSearchParams(location.search);
 $$('.fgp',f).forEach((g,k)=>{const key=k===0?'ft':'ft'+(k+1);const v=sp.get(key);if(v==null)return;$$('.chips a',g).forEach(x=>{const on=(x.dataset.termId||'')===v;x.setAttribute('aria-pressed',on);x.classList.toggle('active',on);});});
 f.addEventListener('submit',e=>{e.preventDefault();
  const groups=$$('.fgp',f).filter(g=>$('.chips',g));const vals=groups.map(g=>{const a=$('.chips a[aria-pressed="true"]',g);return a?(a.dataset.termId||''):'';});
  if(vals.every(v=>!v)){location.href=BASE+path;return;}
  const cands=[];cands.push(path+'?'+vals.map((v,k)=>(k===0?'ft':'ft'+(k+1))+'='+v).join('&'));
  if(vals.length===1)cands.push(path+'?ft='+vals[0]+'&fs=');
  cands.push(path+'?'+vals.map((v,k)=>v?((k===0?'ft':'ft'+(k+1))+'='+v):'').filter(Boolean).join('&'));
  loadIx().then(ix=>{const hit=cands.find(c=>ix.q.includes(c));if(hit)location.href=BASE+hit;else say(T.fnok);});
 });
});

/* ---- millésimes : une année à la fois ---- */
const yrs=$$('.years a[data-year]');
if(yrs.length){const show=y=>{yrs.forEach(a=>{const on=a.dataset.year===y;a.setAttribute('aria-pressed',on);a.classList.toggle('active',on);});$$('.vtg').forEach(v=>v.classList.toggle('active',v.id==='vintage-'+y));};
 yrs.forEach(a=>a.addEventListener('click',e=>{e.preventDefault();show(a.dataset.year);}));
 const cur=yrs.find(a=>a.getAttribute('aria-pressed')==='true')||yrs[0];show(cur.dataset.year);}

/* ---- lexique : la lettre choisie amène au premier mot ---- */
const abc=$$('.abc a');
if(abc.length){const firsts={};$$('.wd').forEach(w=>{const m=[...w.classList].find(c=>c.startsWith('letter-'));const l=m?m.slice(7):'';if(l&&!firsts[l]){firsts[l]=w;w.classList.add('first');}});
 abc.forEach(a=>{const l=(a.getAttribute('href')||'').replace('#','');if(!firsts[l]){a.setAttribute('aria-disabled','true');a.style.opacity='.35';}
  a.addEventListener('click',e=>{e.preventDefault();abc.forEach(x=>x.classList.toggle('active',x===a));const w=firsts[l];if(w)w.scrollIntoView({behavior:RM?'auto':'smooth',block:'start'});});});}

/* ---- formulaires du contenu (contact, vote, quiz…) : rien n'est envoyé ---- */
$$('main form').forEach(f=>{if(f.dataset.filter!==undefined||f.dataset.search!==undefined||f.dataset.form||f.id==='devisForm')return;f.setAttribute('novalidate','');
 f.addEventListener('submit',e=>{e.preventDefault();let m=f.querySelector('.frm-msg');if(!m){m=document.createElement('p');m.className='frm-msg';m.setAttribute('role','status');f.appendChild(m);}m.textContent=T.mq;});});
$$('a[href^="javascript:"]').forEach(a=>a.addEventListener('click',e=>e.preventDefault()));
$$('.hs-tabs a[href="#"], .chips a[href="#"], .years a[href="#"]').forEach(a=>a.addEventListener('click',e=>e.preventDefault()));

/* ---- vérification d'âge : vignette ---- */
const gate=$('#gate');
function gateOn(){root.classList.add('agegate');gate.classList.remove('refused');closeMenus();body.classList.add('locked');setTimeout(()=>{const y=$('#ageYes');y&&y.focus({preventScroll:true});},60);}
function gateOff(){root.classList.remove('agegate');body.classList.remove('locked');}
if(gate){
 $('#ageYes').addEventListener('click',()=>{try{sessionStorage.setItem('pb46-age','ok');}catch(e){}gateOff();});
 $('#ageNo').addEventListener('click',()=>{gate.classList.add('refused');setTimeout(()=>$('#ageBack').focus(),30);});
 $('#ageBack').addEventListener('click',()=>{gate.classList.remove('refused');$('#ageYes').focus();});
 gate.addEventListener('keydown',e=>{if(e.key!=='Tab')return;const f=$$('button',gate).filter(b=>b.offsetParent);const i=f.indexOf(document.activeElement);if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus();}else if(!e.shiftKey&&i===f.length-1){e.preventDefault();f[0].focus();}});
 if(root.classList.contains('agegate'))gateOn();
}

/* ---- retour vers les pistes (hub ou lien de partage /avis/) ---- */
const hub=$('.pb-hub');
if(hub){try{if(/[?&]avis/.test(location.search))sessionStorage.setItem('pb-retour','avis/');const r=sessionStorage.getItem('pb-retour');if(r){hub.href='/'+r.replace(/^\//,'');hub.querySelector('span').textContent='Les pistes à noter';}}catch(e){}}

/* ---- espace adhérent : étiquettes « à la une » et menu « Nos sites » ---- */
$$('a.une-t[href="#"]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();if(a.dataset.to)location.href=a.dataset.to;}));
$$('.dd2').forEach(b=>b.addEventListener('click',e=>{e.stopPropagation();const d=b.parentElement.querySelector('.dd');d&&d.click();}));

/* ---- images du contenu : jamais agrandies au-delà de 1,3 fois leur taille ; petites et seules, elles se posent à côté du texte ;
   trop grandes pour la colonne, elles s'ouvrent en grand au clic ---- */
function fitImg(i){
 if(!i.naturalWidth||/\.svg(\?|$)/i.test(i.currentSrc||i.src))return;
 const cs=getComputedStyle(i);if(cs.objectFit==='cover')return;
 const cap=Math.round(i.naturalWidth*1.3);
 if(i.getBoundingClientRect().width>cap+1)i.style.setProperty('max-width',cap+'px','important');
 const small=i.naturalWidth<=260&&i.naturalHeight<=260;
 if(small&&innerWidth<760&&!i.closest('.mail-in'))i.style.setProperty('max-width',Math.min(158,cap)+'px','important');
 const f=i.closest('.figp.one');
 if(f&&innerWidth>=760){const col=(f.parentElement||f).getBoundingClientRect().width;if(small||Math.min(cap,i.naturalWidth)<col*0.55)f.classList.add('fl');else f.classList.remove('fl');}
 const g=i.closest('.figf.c');
 if(g&&innerWidth>=760){const col=(g.parentElement||g).getBoundingClientRect().width;if(small||Math.min(cap,i.naturalWidth)<col*0.45)g.classList.add('r');}
 if(!i.closest('a')&&i.closest('.figp,.prose,.pg-c')&&i.naturalWidth>i.getBoundingClientRect().width*1.25)i.classList.add('zoomable');
}
function fitAll(){$$('main img').forEach(fitImg);}
$$('main img').forEach(i=>{if(i.complete)fitImg(i);else i.addEventListener('load',()=>fitImg(i),{once:true});});
addEventListener('load',fitAll);let rz=0;addEventListener('resize',()=>{clearTimeout(rz);rz=setTimeout(fitAll,150);});
document.addEventListener('click',e=>{const i=e.target.closest('img.zoomable');if(!i)return;
 const o=document.createElement('div');o.className='lb';o.setAttribute('role','dialog');o.setAttribute('aria-label',i.alt||'Image');
 o.innerHTML='<button type="button" class="lb-x" aria-label="'+(L==='en'?'Close':'Fermer')+'"><svg class="ico" aria-hidden="true"><use href="#i-close"/></svg></button><img alt="">';
 o.querySelector('img').src=i.currentSrc||i.src;o.querySelector('img').alt=i.alt||'';body.appendChild(o);body.classList.add('locked');
 const close=()=>{o.remove();body.classList.remove('locked');};o.addEventListener('click',close);addEventListener('keydown',function k(ev){if(ev.key==='Escape'){close();removeEventListener('keydown',k);}});o.querySelector('.lb-x').focus();});

/* ---- démarrage ---- */
initAdh();
armHL();
paint();setInterval(paint,30000);
})();
