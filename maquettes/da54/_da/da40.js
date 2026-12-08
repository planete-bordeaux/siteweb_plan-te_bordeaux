window.PB=(function(){
  const ACT={
    syndicat:{name:'Le Syndicat',long:'Services du Syndicat',who:'Producteurs adhérents',c:'#E0C18C',tel:'05 57 97 19 20',txt:'Lun–Ven 9h–12h30 · 14h–17h30',hours:{1:[[9,0,12,30],[14,0,17,30]],2:[[9,0,12,30],[14,0,17,30]],3:[[9,0,12,30],[14,0,17,30]],4:[[9,0,12,30],[14,0,17,30]],5:[[9,0,12,30],[14,0,17,30]]}},
    cave:{name:'La Cave des Bordeaux',long:'La Cave des Bordeaux',who:'Particuliers',c:'#C2382B',tel:'05 57 97 19 35',txt:'Lun–Ven 10h–12h30 · 14h–18h30',hours:{1:[[10,0,12,30],[14,0,18,30]],2:[[10,0,12,30],[14,0,18,30]],3:[[10,0,12,30],[14,0,18,30]],4:[[10,0,12,30],[14,0,18,30]],5:[[10,0,12,30],[14,0,18,30]]}},
    salles:{name:'Location de salles',long:'Location de salles',who:'Pros & particuliers',c:'#F2A2A8',tel:'05 57 97 19 20',txt:'Lun–Ven 9h–12h30 · 14h–18h30',hours:{1:[[9,0,12,30],[14,0,18,30]],2:[[9,0,12,30],[14,0,18,30]],3:[[9,0,12,30],[14,0,18,30]],4:[[9,0,12,30],[14,0,18,30]],5:[[9,0,12,30],[14,0,18,30]]}},
    capsules:{name:'Service capsules',long:'Service capsules',who:'Producteurs toutes AOP',c:'#F6D50D',tel:'05 57 97 19 20',txt:'Lun–Jeu 8h30–12h · 14h–16h30 · Ven 8h30–12h',hours:{1:[[8,30,12,0],[14,0,16,30]],2:[[8,30,12,0],[14,0,16,30]],3:[[8,30,12,0],[14,0,16,30]],4:[[8,30,12,0],[14,0,16,30]],5:[[8,30,12,0]]}}
  };
  const ORDER=['syndicat','cave','salles','capsules'];
  const EXC=[{act:'syndicat',date:'2026-11-11',why:'férié'},{act:'capsules',date:'2026-11-11',why:'férié'},{act:'salles',date:'2026-11-11',why:'férié'},{act:'cave',date:'2026-11-11',why:'férié'}];
  const DAYS=['dimanche','lundi','mardi','mercredi','jeudi','vendredi','samedi'];
  const MONTHS=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  function paris(){const s=new Date().toLocaleString('sv-SE',{timeZone:'Europe/Paris'});return new Date(s.replace(' ','T'));}
  function fmt(h,m){return h+'h'+(m?String(m).padStart(2,'0'):'');}
  function iso(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');}
  function status(id){const a=ACT[id],now=paris(),day=now.getDay(),min=now.getHours()*60+now.getMinutes();
    const exc=EXC.find(e=>e.act===id&&e.date===iso(now));if(exc)return{open:false,txt:'Fermé aujourd’hui · '+exc.why,short:'Fermé'};
    const slots=a.hours[day]||[];for(const [h1,m1,h2,m2] of slots){const s=h1*60+m1,e=h2*60+m2;if(min>=s&&min<e)return{open:true,txt:'Ouvert · ferme à '+fmt(h2,m2),short:'Ouvert',until:fmt(h2,m2)};if(min<s)return{open:false,txt:'Fermé · ouvre à '+fmt(h1,m1),short:'Fermé',next:fmt(h1,m1)};}
    for(let i=1;i<=7;i++){const d=(day+i)%7,s=a.hours[d];if(s&&s.length){const nd=new Date(now);nd.setDate(now.getDate()+i);if(EXC.find(e=>e.act===id&&e.date===iso(nd)))continue;return{open:false,txt:'Fermé · ouvre '+(i===1?'demain':DAYS[d])+' '+fmt(s[0][0],s[0][1]),short:'Fermé',next:(i===1?'demain':DAYS[d])+' '+fmt(s[0][0],s[0][1])};}}
    return{open:false,txt:'Fermé',short:'Fermé'};}
  function soon(days){const now=paris();const e=EXC.filter(e=>{const d=new Date(e.date+'T12:00:00');const diff=(d-now)/864e5;return diff>=0&&diff<=(days||21);}).sort((x,y)=>x.date<y.date?-1:1)[0];if(!e)return null;const d=new Date(e.date+'T12:00:00');return{act:e.act,name:ACT[e.act].name,why:e.why,dateTxt:DAYS[d.getDay()]+' '+d.getDate()+' '+MONTHS[d.getMonth()]};}
  function today(){const n=paris();return DAYS[n.getDay()]+' '+n.getDate()+' '+MONTHS[n.getMonth()];}
  function clock(){const n=paris();return String(n.getHours()).padStart(2,'0')+':'+String(n.getMinutes()).padStart(2,'0');}
  function reveal(sel){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}}),{threshold:.1,rootMargin:'0px 0px -6% 0px'});document.querySelectorAll(sel||'.rv').forEach(el=>{if(el.getBoundingClientRect().top<innerHeight)el.classList.add('in');else io.observe(el);});}
  function fiche(){const f=document.getElementById('fiche'),fb=document.getElementById('ficheBtn'),x=document.getElementById('ficheX');if(!f||!fb)return;function tog(o){f.classList.toggle('open',o);fb.setAttribute('aria-expanded',o);}fb.addEventListener('click',()=>tog(!f.classList.contains('open')));x&&x.addEventListener('click',()=>tog(false));addEventListener('keydown',e=>{if(e.key==='Escape')tog(false);if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();const s=document.querySelector('input[type=search]');s&&s.focus();}});}
  function counters(){const co=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;co.unobserve(e.target);const el=e.target,end=+el.dataset.count,suf=el.dataset.suffix||'',t0=performance.now(),dur=reduce?0:1500;(function step(t){const p=Math.min(1,(t-t0)/dur||1),v=Math.round(end*(1-Math.pow(1-p,3)));el.textContent=v.toLocaleString('fr-FR')+suf;if(p<1)requestAnimationFrame(step);})(t0);}),{threshold:.5});document.querySelectorAll('[data-count]').forEach(el=>co.observe(el));}
  return {ACT,ORDER,EXC,DAYS,MONTHS,reduce,paris,fmt,status,soon,today,clock,reveal,fiche,counters};
})();
/* DA 40 · Ensemble, tous singuliers — comportements partagés de la recopie iso.
   Porte d'âge, en-tête (menu, sous-menus, recherche), dévoilement des mots EDO, carrousels, filtres des listes,
   millésimes, lexique, formulaires de maquette (rien n'est envoyé). */
(function(){
'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const root=document.documentElement,body=document.body;
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const lang=body.dataset.lang||'fr',BASE=body.dataset.base||'';
const ss={get(k){try{return sessionStorage.getItem(k)}catch(e){return null}},set(k,v){try{sessionStorage.setItem(k,v)}catch(e){}}};
const PBX=window.PB;
const MQ=lang==='en'?'Mock-up: nothing is sent.':'Maquette : rien n’est envoyé.';

/* ---------- porte d'âge ---------- */
const gate=$('#gate');
if(gate){
 const yes=$('#ageYes'),no=$('#ageNo'),back=$('#ageBack');
 yes&&yes.addEventListener('click',()=>{ss.set('pb40-age','ok');root.classList.add('age-ok');reveal();});
 no&&no.addEventListener('click',()=>{gate.classList.add('no');back&&back.focus();});
 back&&back.addEventListener('click',()=>{gate.classList.remove('no');yes&&yes.focus();});
 if(!root.classList.contains('age-ok'))setTimeout(()=>{yes&&yes.focus();},60);
}

/* ---------- animations : le collage de l'accueil s'assemble à l'arrivée (CSS, sans masquer durablement) ---------- */
function reveal(){if(reduce)return;root.classList.remove('anim');void root.offsetWidth;root.classList.add('anim');}
if(root.classList.contains('age-ok'))reveal();

/* ---------- en-tête ---------- */
const hd=$('#hd');let sq=false;
if(hd)addEventListener('scroll',()=>{if(sq)return;sq=true;requestAnimationFrame(()=>{sq=false;hd.classList.toggle('sc',scrollY>8);});},{passive:true});
const menu=$('#menu'),burger=$('#burger');
function closeMenu(){if(!menu||!menu.classList.contains('open'))return;menu.classList.remove('open');burger.setAttribute('aria-expanded','false');burger.setAttribute('aria-label',burger.dataset.o);burger.querySelector('use').setAttribute('href','#i-menu');body.style.overflow='';}
burger&&burger.addEventListener('click',()=>{if(menu.classList.contains('open')){closeMenu();return;}closeSearch();menu.classList.add('open');burger.setAttribute('aria-expanded','true');burger.setAttribute('aria-label',burger.dataset.c);burger.querySelector('use').setAttribute('href','#i-x');body.style.overflow='hidden';});
/* sous-menus (panneaux « Vous êtes… » de la DA) */
const dds=$$('.nav .vous');
function closeDd(except){dds.forEach(d=>{if(d!==except){$('.vpanel',d).classList.remove('open');$('.vb',d).setAttribute('aria-expanded','false');}});}
dds.forEach(d=>{const b=$('.vb',d),p=$('.vpanel',d);b.addEventListener('click',e=>{e.stopPropagation();const o=!p.classList.contains('open');closeDd(d);p.classList.toggle('open',o);b.setAttribute('aria-expanded',o);});
 d.addEventListener('keydown',e=>{if(e.key==='Escape'){p.classList.remove('open');b.setAttribute('aria-expanded','false');b.focus();}});
 d.addEventListener('focusout',e=>{if(!d.contains(e.relatedTarget)){p.classList.remove('open');b.setAttribute('aria-expanded','false');}});});
document.addEventListener('click',e=>{if(!e.target.closest('.nav .vous'))closeDd();});

/* ---------- recherche (titres des pages, index chargé à la demande) ---------- */
const search=$('#search'),sbtn=$('#searchBtn'),q=$('#q'),sres=$('#sres');
let IDX=null,idxP=null;
function loadIdx(){if(IDX)return Promise.resolve(IDX);if(!idxP)idxP=fetch(BASE+'/_da/index-'+lang+'.json').then(r=>r.json()).then(d=>IDX=d).catch(()=>IDX=[]);return idxP;}
const norm=s=>String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function render(input,out){const v=norm(input.value.trim());if(!v){out.innerHTML='';return;}
 loadIdx().then(d=>{const w=v.split(/\s+/);
  /* [titre, page] ou rubrique [libellé, page#ancre, titre de la page] : libellé exact d'abord, puis titres de pages, puis rubriques */
  const sc=x=>{const l=norm(x[0]),t=l+' '+norm(x[1].split('#')[0])+' '+(x[2]?norm(x[2]):'');if(!w.every(k=>t.includes(k)))return -1;
   return (l===v?8:0)+(x[2]?0:4)+(w.every(k=>l.includes(k))?2:0)+(l.startsWith(v)?1:0);};
  const r=d.map((x,i)=>[sc(x),i,x]).filter(a=>a[0]>=0).sort((a,b)=>b[0]-a[0]||a[1]-b[1]).slice(0,12).map(a=>a[2]);
  out.innerHTML=r.length?r.map(x=>'<a href="'+esc(x[1])+'"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg><span><b>'+esc(x[0])+'</b><small>'+esc(x[2]?x[2]:x[1].replace(BASE,''))+'</small></span></a>').join(''):'<p class="empty">'+esc(out.dataset.empty||'')+'</p>';});}
function openSearch(){closeMenu();search.classList.add('open');sbtn.setAttribute('aria-expanded','true');loadIdx();setTimeout(()=>q.focus(),30);}
function closeSearch(){if(!search||!search.classList.contains('open'))return;search.classList.remove('open');sbtn.setAttribute('aria-expanded','false');}
if(search){
 sbtn.addEventListener('click',()=>search.classList.contains('open')?closeSearch():openSearch());
 q.addEventListener('input',()=>render(q,sres));
 document.addEventListener('click',e=>{if(search.classList.contains('open')&&!search.contains(e.target)&&!sbtn.contains(e.target))closeSearch();});
}
$$('form.sform').forEach(f=>{const inp=$('input[type=search]',f);const out=f.parentElement.querySelector('.sres')||sres;
 inp&&inp.addEventListener('input',()=>render(inp,out));
 f.addEventListener('submit',e=>{e.preventDefault();loadIdx().then(()=>{render(inp,out);const a=out.querySelector('a');if(a)a.click();});});});
addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'&&search){e.preventDefault();openSearch();}if(e.key==='Escape'){closeSearch();closeMenu();closeDd();}});

/* ---------- barre « Espace adhérent » (mobile : repliable) ---------- */
$$('.probar').forEach(n=>{const b=$('.pb-t',n);b&&b.addEventListener('click',()=>{const o=!n.classList.contains('open');n.classList.toggle('open',o);b.setAttribute('aria-expanded',o);});});

/* espace adhérent : la légende d'une tuile ouvre la page de la tuile */
$$('.pt-cap[data-go]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();if(a.dataset.go)location.href=a.dataset.go;}));

/* ---------- menu de gauche (mobile : repliable) ---------- */
$$('.lnav').forEach(n=>{const b=$('.lnav-t',n);b&&b.addEventListener('click',()=>{const o=!n.classList.contains('open');n.classList.toggle('open',o);b.setAttribute('aria-expanded',o);});});

/* ---------- carrousels « visages » (autres cépages) ---------- */
$$('.vis').forEach(sec=>{const tr=$('.vis-track',sec),pv=$('.vprev',sec),nx=$('.vnext',sec);if(!tr||!pv)return;
 const step=()=>{const f=tr.querySelector('.face');return f?f.getBoundingClientRect().width+24:300;};
 const upd=()=>{pv.disabled=tr.scrollLeft<4;nx.disabled=tr.scrollLeft+tr.clientWidth>=tr.scrollWidth-4;};
 pv.addEventListener('click',()=>tr.scrollBy({left:-step(),behavior:reduce?'auto':'smooth'}));
 nx.addEventListener('click',()=>tr.scrollBy({left:step(),behavior:reduce?'auto':'smooth'}));
 tr.addEventListener('scroll',()=>requestAnimationFrame(upd),{passive:true});addEventListener('resize',upd);upd();});

/* ---------- recette : carrousel photos ---------- */
$$('.rc-phw').forEach(w=>{const sl=$$('.rs',w),n=$('.rc-n b',w);if(sl.length<2)return;let c=0;
 const go=i=>{c=(i+sl.length)%sl.length;sl.forEach((s,k)=>s.classList.toggle('on',k===c));if(n)n.textContent=c+1;};
 $('.rprev',w).addEventListener('click',()=>go(c-1));$('.rnext',w).addEventListener('click',()=>go(c+1));});

/* ---------- accueil : diaporama ---------- */
const hs=$$('.hm-slides .hs'),ht=$$('.hm-tabs a');
if(hs.length){let cur=0,timer=null;
 const go=i=>{cur=(i+hs.length)%hs.length;hs.forEach((s,k)=>s.classList.toggle('on',k===cur));ht.forEach((a,k)=>{a.setAttribute('aria-selected',k===cur);a.classList.toggle('active',k===cur);});};
 const play=()=>{if(reduce||hs.length<2)return;clearInterval(timer);timer=setInterval(()=>go(cur+1),6000);};
 ht.forEach((a,k)=>a.addEventListener('click',e=>{e.preventDefault();go(k);play();}));
 const sl=$('.hm-slider');sl&&sl.addEventListener('mouseenter',()=>clearInterval(timer));sl&&sl.addEventListener('mouseleave',play);
 play();}

/* ---------- listes : filtres ---------- */
$$('form[data-filter]').forEach(f=>{
 let avail={};try{avail=JSON.parse(f.dataset.avail||'{}');}catch(e){}
 const note=f.closest('main').querySelector('.flt-note');
 const items=$$('.arch-g .card');
 const fs=$('.filter-search',f);
 const textFilter=()=>{if(!fs)return;const v=norm(fs.value.trim());let n=0;items.forEach(it=>{const ok=!v||norm(it.textContent).includes(v);it.classList.toggle('hide',!ok);if(ok)n++;});};
 fs&&fs.addEventListener('input',textFilter);
 $$('a[data-term-id]',f).forEach(a=>a.addEventListener('click',e=>{e.preventDefault();const grp=a.closest('ul');$$('a',grp).forEach(x=>{x.classList.toggle('active',x===a);x.setAttribute('aria-pressed',x===a);});
  const hid=$('input[type=hidden]',f);if(hid&&$$('.fgrp',f).length===1)hid.value=a.dataset.termId;}));
 f.addEventListener('submit',e=>{e.preventDefault();textFilter();
  const act=$$('.chips a.active,.chips a[aria-pressed=true]',f).map(a=>a.dataset.termId).filter(Boolean);
  if(!act.length){if(note)note.hidden=true;if(avail[''] && location.search)location.href=avail[''];return;}
  if(act.length===1&&avail[act[0]]){location.href=avail[act[0]];return;}
  if(note){note.hidden=false;}});
});

/* ---------- millésimes ---------- */
const yrs=$$('.yrs-in a[data-year]');
if(yrs.length){const show=y=>{yrs.forEach(a=>a.classList.toggle('active',a.dataset.year===y));$$('.vts-in .vt').forEach(v=>v.classList.toggle('active',v.id==='vintage-'+y));};
 yrs.forEach(a=>a.addEventListener('click',e=>{e.preventDefault();show(a.dataset.year);}));}

/* ---------- lexique ---------- */
const lets=$$('.lx-l a.letter');
if(lets.length){const show=L=>{lets.forEach(a=>a.classList.toggle('active',a.getAttribute('rel')===L));$$('.lx-w .word').forEach(w=>w.classList.toggle('active',w.classList.contains('letter-'+L)));};
 lets.forEach(a=>a.addEventListener('click',e=>{e.preventDefault();if(a.classList.contains('disabled'))return;show(a.getAttribute('rel'));history.replaceState(null,'','#'+a.getAttribute('rel'));}));
 const h=decodeURIComponent(location.hash.slice(1));if(/^[A-Z]$/.test(h))show(h);}

/* ---------- formulaires de maquette : rien n'est envoyé ---------- */
function mqMsg(f,txt){let m=f.querySelector('.mq-msg');if(!m){m=document.createElement('p');m.className='mq-msg';m.setAttribute('role','status');f.appendChild(m);}m.textContent=txt||MQ;}
$$('form[data-mq]').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();mqMsg(f);}));
const nl=$('#newsletter-form');
if(nl)nl.addEventListener('submit',e=>{e.preventDefault();const i=$('#newsletter_email',nl),ok=$('.msg.ok',nl),bad=$('.msg.bad',nl);
 const good=/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(i.value.trim());bad.hidden=good;ok.hidden=true;if(good)mqMsg(nl,nl.dataset.mq);else i.focus();});

/* liens « # » du contenu (onglets d'origine) : pas de saut en haut de page */
$$('main a[href="#"]').forEach(a=>{if(!a.dataset.termId&&!a.dataset.year&&!a.closest('.hm-tabs'))a.addEventListener('click',e=>e.preventDefault());});

/* images partagées : une clé, plusieurs usages (maquette) */
$$('img[data-from]').forEach(im=>{const x=document.getElementById(im.dataset.from);if(x)im.src=x.getAttribute('src');});
/* ================= pages de la maquette 40 (accueil, salles, Cave, Syndicat, capsules) ================= */
const nice=t=>String(t).replace(/(\d+)h(\d+)/g,'$1 h $2').replace(/(\d+)h\b/g,'$1 h');
function statuses(){if(!PBX)return;const tt=$('#todayTxt');if(tt)tt.textContent=PBX.today()+' · '+PBX.clock().replace(':',' h ');
 PBX.ORDER.forEach(id=>{const s=PBX.status(id);$$('[data-st="'+id+'"]').forEach(el=>{el.classList.toggle('off',!s.open);const lb=el.querySelector('.lab'),tx=el.querySelector('.txt');if(lb)lb.textContent=s.short;
  if(tx)tx.textContent=s.open?'ferme à '+nice(s.until):(s.next?'ouvre '+(/^\d/.test(s.next)?'à ':'')+nice(s.next):s.txt.replace(/^Fermé ?·? ?/,''));});});}
statuses();setInterval(statuses,60000);
/* carrousel des visages */
const tr=$('#visTrack'),pv=$('#visPrev'),nx=$('#visNext');
if(tr&&pv&&nx){const step=()=>{const f=tr.querySelector('.face');return f?f.getBoundingClientRect().width+parseFloat(getComputedStyle(tr).columnGap||24):300;};
 const upd=()=>{pv.disabled=tr.scrollLeft<4;nx.disabled=tr.scrollLeft+tr.clientWidth>=tr.scrollWidth-4;};
 pv.addEventListener('click',()=>tr.scrollBy({left:-step(),behavior:reduce?'auto':'smooth'}));nx.addEventListener('click',()=>tr.scrollBy({left:step(),behavior:reduce?'auto':'smooth'}));
 tr.addEventListener('scroll',()=>requestAnimationFrame(upd),{passive:true});addEventListener('resize',upd);upd();}
/* la Cave par couleur */
const tabs=$$('.btl');
function sel(b,focus){tabs.forEach(x=>{const on=x===b;x.setAttribute('aria-selected',on);x.tabIndex=on?0:-1;const p=document.getElementById(x.getAttribute('aria-controls'));if(p)p.hidden=!on;});if(focus)b.focus();}
tabs.forEach((b,i)=>{b.addEventListener('click',()=>sel(b));b.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();sel(tabs[(i+(e.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length],true);}});});
/* la lettre (accueil, pied) */
const nlf=$('#nlForm');if(nlf)nlf.addEventListener('submit',e=>{e.preventDefault();const m=$('#nlMail').value.trim(),err=$('#nlErr');
 if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(m)){err.textContent='Vérifiez l’adresse e-mail.';$('#nlMail').focus();return;}
 if(!$('#nlOk').checked){err.textContent='Cochez la case pour confirmer votre inscription.';return;}
 err.textContent='';$('#lettre').classList.add('done');});
/* salles */
const espList=$('#espList');
if(espList){
const ROOMS=[
 {id:'espace',name:'Espace Bordeaux',m2:385,from:'im-merlot2',soon:true,alt:'Une grande salle lumineuse au carrelage clair, en attendant la photo de l’Espace Bordeaux',cap:{theatre:250,classe:120,banquet:200,cocktail:250},
  desc:'Le plus grand espace de Planète Bordeaux : 385 m² d’un seul tenant, que l’on cloisonne à la demande. Pour les assemblées générales, les salons de vignerons et les grandes réceptions.',mat:[['i-sound','Sonorisation'],['i-wifi','Wi-Fi fibre'],['i-access','Accès de plain-pied']]},
 {id:'merlot',name:'Merlot',m2:217,img:'merlot',cap:{theatre:100,classe:50,banquet:80,cocktail:100},
  desc:'Lumineuse, ouverte sur les vignes par de grandes baies, avec son local traiteur et sa terrasse. La salle des repas d’entreprise et des réceptions qui débordent dehors.',mat:[['i-proj','Vidéoprojecteur'],['i-sound','Sonorisation'],['i-kitchen','Local traiteur'],['i-sun','Terrasse'],['i-wifi','Wi-Fi fibre']]},
 {id:'sauvignon',name:'Sauvignon',m2:92,from:'im-merlot',soon:true,alt:'Une salle lumineuse aux baies vitrées, en attendant la photo de la salle Sauvignon',cap:{theatre:80,classe:40,banquet:60,cocktail:80},
  desc:'Une salle à taille humaine pour une journée de séminaire, avec la lumière du jour et un accès direct au parking.',mat:[['i-proj','Écran mural'],['i-wifi','Wi-Fi fibre'],['i-board','Paperboards']]},
 {id:'cabernet',name:'Cabernet',m2:76,img:'cabernet',cap:{theatre:60,classe:30,banquet:40,cocktail:60},
  desc:'Rangées de chaises face à l’écran, parquet et grandes fenêtres : la salle des formations, des comités et des conférences de presse.',mat:[['i-proj','Vidéoprojecteur'],['i-wifi','Wi-Fi fibre']]},
 {id:'marinier',name:'Marinier',m2:76,img:'marinier',cap:{theatre:60,classe:30,banquet:40,cocktail:60},
  desc:'Grandes tables de travail et beaucoup de lumière : idéale pour un atelier, un jury ou une commission en parallèle d’une plénière.',mat:[['i-proj','Vidéoprojecteur'],['i-board','Paperboards']]},
 {id:'degustation',name:'Salle de dégustation',m2:120,from:'im-degust',alt:'La salle de dégustation et ses postes alignés',small:true,cap:{theatre:0,classe:40,banquet:0,cocktail:50},
  desc:'Quarante postes de dégustation, avec éviers et lumière neutre, au cœur de la Cave. Pour un atelier commenté, un jury de concours ou une formation à la dégustation.',mat:[['i-glass','40 postes équipés'],['i-proj','Écran']]}
];
const CFG=[['theatre','Théâtre','l-theatre'],['classe','Classe','l-classe'],['banquet','Banquet','l-banquet'],['cocktail','Cocktail','l-cocktail']];
const roomHTML=(r,i)=>{const rows=CFG.map(([k,l,ic])=>'<tr><th scope="row"><span class="lay"><svg aria-hidden="true"><use href="#'+(r.id==='degustation'&&k==='classe'?'l-degust':ic)+'"/></svg>'+(r.id==='degustation'&&k==='classe'?'Postes de dégustation':l)+'</span></th><td>'+(r.cap[k]?'<b class="tab">'+r.cap[k]+'</b>':'<span class="note">—</span>')+'</td></tr>').join('');
 return '<article class="room'+(i%2?' rev':'')+'" id="esp-'+r.id+'" aria-labelledby="rt-'+r.id+'"><div class="ph'+(r.small?' small':'')+'" data-room="'+r.id+'">'+(r.soon?'<span class="soon">Photo à venir</span>':'')+'</div>'+
 '<div><h3 id="rt-'+r.id+'">'+r.name+' <small class="tab">'+r.m2+' m²'+(r.id==='espace'?' · modulable':'')+'</small></h3><p class="desc">'+r.desc+'</p>'+
 '<table class="cfg"><caption>Capacités selon la configuration</caption><thead><tr><th scope="col">Configuration</th><th scope="col">Personnes</th></tr></thead><tbody>'+rows+'</tbody></table>'+
 '<div class="mat" aria-label="Matériel disponible">'+r.mat.map(([ic,l])=>'<span><svg class="ico" aria-hidden="true"><use href="#'+ic+'"/></svg>'+l+'</span>').join('')+'</div>'+
 '<div class="btns"><a class="btn red" href="#devis" data-salle="'+r.id+'">Demander la salle '+(r.id==='degustation'?'de dégustation':r.name)+'</a></div></div></article>';};
espList.innerHTML=ROOMS.map(roomHTML).join('');
ROOMS.forEach(r=>{const host=espList.querySelector('[data-room="'+r.id+'"]');let im;const src=r.from?document.getElementById(r.from):document.getElementById('rimg-'+r.id);
 if(r.from&&src){im=document.createElement('img');im.src=src.getAttribute('src');im.alt=r.alt;im.width=1600;im.height=1067;if(r.id==='sauvignon')im.style.objectPosition='20% 50%';}else if(src){im=src;im.hidden=false;}
 if(im)host.prepend(im);});
const ppl=$('#ppl'),out=$('#pplOut'),fit=$('#fit'),sum=$('#cbSum');let cfgK='theatre';
function renderFit(){const n=+ppl.value;out.firstChild.nodeValue=n;ppl.style.setProperty('--p',((n-10)/240*100)+'%');
 const list=ROOMS.map(r=>({r,c:r.cap[cfgK]||0}));const ok=list.filter(x=>x.c>=n).sort((a,b)=>a.c-b.c);const best=ok[0];
 fit.innerHTML=list.sort((a,b)=>b.c-a.c).map(({r,c})=>{const good=c>=n;const w=c?Math.min(100,n/c*100):0;
  return '<li class="'+(good?'ok':'no')+(best&&best.r===r?' best':'')+'"><b>'+r.name+'</b><span class="cp tab">'+(c?(good?'jusqu’à '+c:'trop petite · '+c+' max'):'non adaptée')+'</span><span class="bar" aria-hidden="true"><i style="--w:'+w.toFixed(0)+'%"></i></span><button class="pick" type="button" data-salle="'+r.id+'">Demander cette salle</button></li>';}).join('');
 const lab=CFG.find(c=>c[0]===cfgK)[1].toLowerCase();
 sum.textContent=best?(ok.length===1?'Une seule salle pour '+n+' personnes en '+lab+' : '+best.r.name+'.':ok.length+' salles possibles pour '+n+' personnes en '+lab+'. La plus juste : '+best.r.name+'.'):'Au-delà de 250 personnes en '+lab+', appelez-nous : on étudie une solution sur mesure.';
 const fp=$('#fPpl');if(fp&&document.activeElement!==fp)fp.value=n;}
ppl.addEventListener('input',renderFit);
const segB=$$('#seg button');
segB.forEach((b,i)=>{b.addEventListener('click',()=>{cfgK=b.dataset.k;segB.forEach(x=>{x.setAttribute('aria-checked',x===b);x.tabIndex=x===b?0:-1;});renderFit();});
 b.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();const n=segB[(i+(e.key==='ArrowRight'?1:-1)+segB.length)%segB.length];n.focus();n.click();}});});
renderFit();
document.addEventListener('click',e=>{const b=e.target.closest('[data-salle]');if(b){const s=$('#fSalle');s.value=b.dataset.salle;if(b.tagName==='BUTTON'){location.hash='#devis';}}
 const t=e.target.closest('[data-type]');if(t){$('#fType').value=t.dataset.type;}});
}
/* demande de renseignements des salles : aussi sans la liste des salles (DA 54, page servie par le CMS) */
if($('#quote')){
const form=$('#quote'),fsum=$('#fsum'),thx=$('#thanks');
{const ta=$('#fTelAide');if(ta&&!ta.textContent.trim())ta.textContent=lang==='en'?'Your number is only used to contact you about this request, never for advertising.':'Votre numéro sert uniquement à vous recontacter au sujet de cette demande, jamais à des fins publicitaires.';}
$('#fDate').min=new Date().toISOString().slice(0,10);
const setErr=(el,msg)=>{const fl=el.closest('.fl');if(!fl)return;fl.classList.toggle('bad',!!msg);const m=fl.querySelector('.msg');if(m)m.textContent=msg||'';el.setAttribute('aria-invalid',msg?'true':'false');};
form.addEventListener('submit',e=>{e.preventDefault();const errs=[];const chk=(id,cond,msg)=>{const el=$(id);const bad=!cond(el.value.trim());setErr(el,bad?msg:'');if(bad)errs.push([el,msg]);};
 chk('#fType',v=>!!v,'Choisissez un type d’événement.');chk('#fDate',v=>!!v,'Indiquez une date, même approximative.');chk('#fPpl',v=>+v>=1&&+v<=250,'Entre 1 et 250 personnes.');
 chk('#fName',v=>v.length>1,'Indiquez votre nom.');chk('#fMail',v=>/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v),'Vérifiez l’adresse e-mail (exemple : nom@domaine.fr).');
 if($('#fTel'))chk('#fTel',v=>v.replace(/\D/g,'').length>=9,lang==='en'?'Enter a phone number so we can call you back.':'Indiquez un numéro de téléphone pour que nous puissions vous rappeler.');
 if(!$('#fOk').checked)errs.push([$('#fOk'),'Cochez la case pour que nous puissions vous répondre.']);
 if(errs.length){fsum.innerHTML=(errs.length===1?'Une information manque : ':errs.length+' informations manquent : ')+errs.map(x=>x[1]).join(' ');fsum.classList.add('show');fsum.focus();return;}
 fsum.classList.remove('show');const salle=$('#fSalle');const d=new Date($('#fDate').value+'T12:00:00');
 const rows=[['Événement',$('#fType').value],['Date',d.toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long',year:'numeric'})],['Durée',$('input[name=dur]:checked').value],['Personnes',$('#fPpl').value],['Salle',salle.value?salle.options[salle.selectedIndex].text:'À conseiller'],['Contact',$('#fMail').value]].concat($('#fTel')&&$('#fTel').value.trim()?[[lang==='en'?'Phone':'Téléphone',$('#fTel').value.trim()]]:[]);
 $('#thxDl').innerHTML=rows.map(([k,v])=>'<dt>'+k+'</dt><dd>'+esc(v)+'</dd>').join('');$('#thxT').textContent='Merci '+$('#fName').value.trim().split(/\s+/)[0]+', c’est bien parti.';
 form.hidden=true;thx.classList.add('show');thx.focus();});
$('#again').addEventListener('click',()=>{thx.classList.remove('show');form.hidden=false;form.reset();if(typeof renderFit==='function')renderFit();$('#fType').focus();});
}

/* ================= médecin des images (contenu) =================
   - vignette en object-fit:cover qui couperait trop le visuel (> 20 %) ou l'agrandirait (> 1,3x) : présentée en entier, à sa taille, sur un fond de la DA ;
   - image affichée plus grande que son fichier : ramenée à sa taille ;
   - image seule, petite, dans un grand bloc sans texte : présentée en figure encadrée ;
   - infographie réduite (fichier bien plus grand que l'affichage) : agrandissement au clic. */
function doctor(im){
 if(!im.naturalWidth||im.dataset.dr)return; const src=im.currentSrc||im.src||'';
 if(/\/_da\/img\//.test(src)||/\.svg(\?|$)/i.test(src)||im.closest('header.hd,.ft,.gate,.probar,.hm-stamp'))return;
 const r=im.getBoundingClientRect(); if(!r.width||!r.height)return; im.dataset.dr='1';
 const nw=im.naturalWidth,nh=im.naturalHeight,cs=getComputedStyle(im);
 if(cs.objectFit==='cover'){const nr=nw/nh,br=r.width/r.height,crop=1-Math.min(nr,br)/Math.max(nr,br);
  if(crop>0.2||r.width>nw*1.3){im.classList.add('img-fit');const box=im.closest('.ph,.thumb,figure,.pt-a')||im.parentElement;box.classList.add('ph-fit');if(im.parentElement!==box)im.parentElement.classList.add('ph-fit');}
  return;}
 if(r.width>nw*1.3){im.style.maxWidth=nw+'px';im.style.width='auto';}
 if(!im.closest('.prose,.making,.ingr,.rw-ph,.lp-main,.art-vis'))return;
 const r2=im.getBoundingClientRect();
 if(nw>r2.width*1.5&&r2.width>300&&!im.closest('a')){im.classList.add('zoom-ok');}
 if(cs.float!=='none'){let pb=im.parentElement;while(pb&&!pb.matches('.prose,.lp-main,main')){if(!pb.matches('a,li,ul,ol,figure,table,tr,td')&&(pb.innerText||'').trim().length<40&&pb.querySelectorAll('img').length===1)pb.style.display='contents';else if(!pb.matches('a'))break;pb=pb.parentElement;}return;}
 if(im.closest('.art-vis,.kfig,.mbr,.partner,.gallery,.tl,.paragraph,.wp-caption,.fig-solo'))return;
 let b=im.parentElement; while(b&&b!==document.body&&b.getBoundingClientRect().width<r2.width*1.05)b=b.parentElement;
 if(!b||b.matches('main,.prose,.lp-main,.making,.wrap'))return;
 const br=b.getBoundingClientRect(); if(br.width>520&&r2.width<br.width*0.6&&(b.innerText||'').trim().length<40&&b.querySelectorAll('img').length===1)b.classList.add('fig-solo');
}
function ko(im){im.classList.add('img-ko');const f=im.closest('.fig-solo,.ph,.thumb');if(f&&!f.querySelector('img:not(.img-ko)'))f.classList.add('img-ko-box');}
function doctorAll(){$$('main img, .mail-frame img').forEach(im=>{if(im.complete){if(!im.naturalWidth&&im.getAttribute('src'))ko(im);else doctor(im);}else{im.addEventListener('load',()=>doctor(im),{once:true});im.addEventListener('error',()=>ko(im),{once:true});}});}
doctorAll(); addEventListener('load',doctorAll);
document.addEventListener('click',e=>{const im=e.target.closest('img.zoomable,img.zoom-ok');if(!im)return;e.preventDefault();
 const box=document.createElement('div');box.className='zoom-box';box.setAttribute('role','dialog');box.setAttribute('aria-label','Image agrandie');
 box.innerHTML='<img alt=""><button type="button" aria-label="Fermer">×</button>';box.querySelector('img').src=im.currentSrc||im.src;box.querySelector('img').alt=im.alt||'';
 const close=()=>{box.remove();document.removeEventListener('keydown',k);};const k=ev=>{if(ev.key==='Escape')close();};
 box.addEventListener('click',close);document.addEventListener('keydown',k);document.body.appendChild(box);box.querySelector('button').focus();});

/* retour vers les pistes */
const hub=$('.pb-hub');if(hub){try{if(/[?&]avis/.test(location.search))sessionStorage.setItem('pb-retour','/avis/');const r=sessionStorage.getItem('pb-retour');if(r){hub.href=/^\//.test(r)?r:'/'+r;hub.querySelector('span').textContent='Les pistes à noter';}}catch(e){}}
})();

/* DA 53 · selon les remarques d’Annabelle : date du bandeau horaires, aperçu illustré des sous-menus. */
(function(){
'use strict';
const PBX=window.PB;
function today(){if(!PBX)return;document.querySelectorAll('.today53').forEach(el=>{el.textContent=PBX.today();});}
today();setInterval(today,60000);
/* sous-menus : l'aperçu suit le lien survolé ou atteint au clavier */
document.querySelectorAll('.vpanel.pv').forEach(p=>{
  const img=p.querySelector('.pv53 img'),cap=p.querySelector('.pv53 span');
  const show=a=>{if(!a||!a.dataset.pv)return;if(img.getAttribute('src')!==a.dataset.pv)img.src=a.dataset.pv;if(cap)cap.textContent=a.textContent.trim();};
  show(p.querySelector('a[data-pv]'));
  p.querySelectorAll('a').forEach(a=>{a.addEventListener('mouseenter',()=>show(a));a.addEventListener('focus',()=>show(a));});
});
})();
/* agenda (DA 34) : « Aujourd’hui », « Demain », « Dans N jours » selon la date de l’événement */
(function(){const PBX=window.PB;const n=PBX&&PBX.paris?PBX.paris():new Date();n.setHours(0,0,0,0);
 const en=document.body.dataset.lang==='en';
 document.querySelectorAll('#ag53 a[data-date]').forEach(a=>{const d=new Date(a.dataset.date+'T00:00:00'),k=Math.round((d-n)/864e5),cs=a.querySelector('.cs');if(!cs)return;
  let t=null;if(k===0)t=en?'Today':'Aujourd’hui';else if(k===1)t=en?'Tomorrow':'Demain';else if(k>1&&k<=14)t=(en?'In ':'Dans ')+k+(en?' days':' jours');
  if(t)cs.insertAdjacentHTML('afterbegin','<span class="chip53 ev">'+t+'</span>');});})();

/* DA 54 · corrections du 1er déc. 2026 */
(function(){
 /* salles : la « Durée » a laissé place au profil (même groupe de boutons) ; le récapitulatif suit */
 var q=document.getElementById('quote');
 if(q){q.addEventListener('submit',function(){setTimeout(function(){document.querySelectorAll('#thxDl dt').forEach(function(d){if(d.textContent==='Durée')d.textContent='Profil';});},0);});}
 /* le flyer des salles n'est pas encore fourni */
 document.querySelectorAll('.sa54-fl[aria-disabled]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();});});
})();
/* agenda : événements passés en noir et blanc (date du jour), recherche et filtre par mois */
(function(){
 var l=document.querySelector('.ag54-l');if(!l)return;
 var today=new Date().toISOString().slice(0,10),cs=[].slice.call(l.querySelectorAll('.ag54-c'));
 cs.forEach(function(c){if(c.dataset.date&&c.dataset.date<today)c.classList.add('past');});
 var q=document.getElementById('ag54q'),m='',z=document.querySelector('.ag54-0');
 function go(){var t=(q&&q.value||'').trim().toLowerCase(),n=0;cs.forEach(function(c){var ok=(!m||c.dataset.m===m)&&(!t||c.textContent.toLowerCase().indexOf(t)>=0);c.hidden=!ok;if(ok)n++;});if(z)z.hidden=n>0;}
 if(q)q.addEventListener('input',go);
 document.querySelectorAll('.ag54-m button').forEach(function(b){b.addEventListener('click',function(){m=b.dataset.m;document.querySelectorAll('.ag54-m button').forEach(function(x){x.classList.toggle('on',x===b);});go();});});
 var f=document.querySelector('form.ag54-f');if(f)f.addEventListener('submit',function(e){e.preventDefault();});
})();
