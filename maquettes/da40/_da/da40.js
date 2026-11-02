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

/* ---------- mots EDO : dévoilement au pinceau ---------- */
function reveal(){
 const els=$$('.edo.rv:not(.in)');if(!els.length)return;
 if(!('IntersectionObserver' in window)||reduce){els.forEach(e=>e.classList.add('in'));return;}
 const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}}),{threshold:.1,rootMargin:'0px 0px -6% 0px'});
 els.forEach(el=>{if(el.getBoundingClientRect().top<innerHeight&&root.classList.contains('age-ok'))el.classList.add('in');else io.observe(el);});
}
reveal();

/* ---------- en-tête ---------- */
const hd=$('#hd');let sq=false;
if(hd)addEventListener('scroll',()=>{if(sq)return;sq=true;requestAnimationFrame(()=>{sq=false;hd.classList.toggle('sc',scrollY>8);});},{passive:true});
const menu=$('#menu'),burger=$('#burger');
function closeMenu(){if(!menu||!menu.classList.contains('open'))return;menu.classList.remove('open');burger.setAttribute('aria-expanded','false');burger.setAttribute('aria-label',burger.dataset.o);burger.querySelector('use').setAttribute('href','#i-menu');body.style.overflow='';}
burger&&burger.addEventListener('click',()=>{if(menu.classList.contains('open')){closeMenu();return;}closeSearch();menu.classList.add('open');burger.setAttribute('aria-expanded','true');burger.setAttribute('aria-label',burger.dataset.c);burger.querySelector('use').setAttribute('href','#i-x');body.style.overflow='hidden';});
/* sous-menus */
const dds=$$('.nav .dd');
function closeDd(except){dds.forEach(d=>{if(d!==except){d.classList.remove('open');const b=$('.ddb',d);b&&b.setAttribute('aria-expanded','false');}});}
dds.forEach(d=>{const b=$('.ddb',d);b.addEventListener('click',e=>{e.stopPropagation();const o=!d.classList.contains('open');closeDd(d);d.classList.toggle('open',o);b.setAttribute('aria-expanded',o);if(o){const f=$('.vpanel a',d);f&&f.focus();}});
 d.addEventListener('keydown',e=>{if(e.key==='Escape'){d.classList.remove('open');b.setAttribute('aria-expanded','false');b.focus();}});
 d.addEventListener('focusout',e=>{if(!d.contains(e.relatedTarget)){d.classList.remove('open');b.setAttribute('aria-expanded','false');}});});
document.addEventListener('click',e=>{if(!e.target.closest('.dd'))closeDd();});

/* ---------- recherche (titres des pages, index chargé à la demande) ---------- */
const search=$('#search'),sbtn=$('#searchBtn'),q=$('#q'),sres=$('#sres');
let IDX=null,idxP=null;
function loadIdx(){if(IDX)return Promise.resolve(IDX);if(!idxP)idxP=fetch(BASE+'/_da/index-'+lang+'.json').then(r=>r.json()).then(d=>IDX=d).catch(()=>IDX=[]);return idxP;}
const norm=s=>String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function render(input,out){const v=norm(input.value.trim());if(!v){out.innerHTML='';return;}
 loadIdx().then(d=>{const w=v.split(/\s+/);const r=d.filter(x=>{const t=norm(x[0]+' '+x[1]);return w.every(k=>t.includes(k));}).slice(0,12);
  out.innerHTML=r.length?r.map(x=>'<a href="'+esc(x[1])+'"><svg class="rd" aria-hidden="true"><use href="#raisin"/></svg><span><b>'+esc(x[0])+'</b><small>'+esc(x[1].replace(BASE,''))+'</small></span></a>').join(''):'<p class="empty">'+esc(out.dataset.empty||'')+'</p>';});}
function openSearch(){closeMenu();search.classList.add('open');sbtn.setAttribute('aria-expanded','true');loadIdx();setTimeout(()=>q.focus(),30);}
function closeSearch(){if(!search||!search.classList.contains('open'))return;search.classList.remove('open');sbtn.setAttribute('aria-expanded','false');}
if(search){
 sbtn.addEventListener('click',()=>search.classList.contains('open')?closeSearch():openSearch());
 q.addEventListener('input',()=>render(q,sres));
 document.addEventListener('click',e=>{if(search.classList.contains('open')&&!search.contains(e.target)&&!sbtn.contains(e.target))closeSearch();});
}
$$('form.sform').forEach(f=>{const inp=$('input[type=search]',f);const out=f.parentElement.querySelector('.sres')||sres;
 inp&&inp.addEventListener('input',()=>render(inp,out));
 f.addEventListener('submit',e=>{e.preventDefault();loadIdx().then(()=>{render(inp,out);const a=out.querySelector('a');if(a)location.href=a.getAttribute('href');});});});
addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'&&search){e.preventDefault();openSearch();}if(e.key==='Escape'){closeSearch();closeMenu();closeDd();}});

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
})();
