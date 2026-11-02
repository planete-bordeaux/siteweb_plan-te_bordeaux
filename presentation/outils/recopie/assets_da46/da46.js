/* DA 46 · script partagé de la recopie iso : vérification d'âge, en-tête et menus, recherche,
   photos qui glissent, filtres des listes, millésimes, lexique, formulaires « maquette ». Aucun envoi vers le site actuel. */
(function(){
'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const root=document.documentElement,body=document.body;
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const L=body.dataset.lang==='en'?'en':'fr',BASE=body.dataset.base||'';
const T={fr:{mq:'Maquette : ce formulaire n’envoie rien.',fnok:'Maquette : cette combinaison de filtres n’a pas de page enregistrée. Seuls les filtres déjà publiés sur le site actuel sont repris.',none:'Aucun résultat dans cette page.',empty:'Aucun résultat pour « {q} ».',open:'Ouvrir le menu',close:'Fermer le menu'},
 en:{mq:'Mock-up: this form sends nothing.',fnok:'Mock-up: no saved page for this filter combination. Only the filters already published on the current site are available.',none:'No result on this page.',empty:'No result for “{q}”.',open:'Open the menu',close:'Close the menu'}}[L];

/* ---- surlignage et pinceau : une fois, à l'entrée ---- */
let hio=null;
function armHL(){
 const els=$$('.hl:not(.in),.pz:not(.in)');
 if(RM||!('IntersectionObserver' in window)){els.forEach(e=>e.classList.add('in'));return;}
 if(root.classList.contains('agegate'))return;
 if(!hio)hio=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const el=e.target;hio.unobserve(el);setTimeout(()=>el.classList.add('in'),el.classList.contains('pz')?260:160);}}),{threshold:.6,rootMargin:'0px 0px -6% 0px'});
 els.forEach(e=>hio.observe(e));
}

/* ---- en-tête ---- */
const hdr=$('#hdr');
if(hdr){const onScroll=()=>hdr.classList.toggle('scrolled',scrollY>8);addEventListener('scroll',onScroll,{passive:true});onScroll();}
const burger=$('#burger'),mnav=$('#mnav'),srch=$('#srch'),sb=$('#srchBtn');
function closeMenus(){
 if(mnav){mnav.classList.remove('open');}
 if(burger){burger.setAttribute('aria-expanded','false');burger.setAttribute('aria-label',burger.dataset.open||T.open);burger.innerHTML='<svg class="ico" aria-hidden="true"><use href="#i-menu"/></svg>';}
 if(srch){srch.classList.remove('open');sb&&sb.setAttribute('aria-expanded','false');}
 $$('.nv.open').forEach(n=>{n.classList.remove('open');const b=$('.dd',n);b&&b.setAttribute('aria-expanded','false');});
 body.classList.remove('locked');
}
if(burger)burger.addEventListener('click',()=>{if(mnav.classList.contains('open')){closeMenus();return;}closeMenus();mnav.classList.add('open');burger.setAttribute('aria-expanded','true');burger.setAttribute('aria-label',burger.dataset.close||T.close);burger.innerHTML='<svg class="ico" aria-hidden="true"><use href="#i-close"/></svg>';body.classList.add('locked');});
$$('#mnav a').forEach(a=>a.addEventListener('click',closeMenus));
/* sous-menus : survol à la souris, clic sur le chevron, clavier */
$$('.nv.has-sub').forEach(n=>{const b=$('.dd',n);b.addEventListener('click',e=>{e.stopPropagation();const o=!n.classList.contains('open');$$('.nv.open').forEach(x=>{if(x!==n){x.classList.remove('open');$('.dd',x).setAttribute('aria-expanded','false');}});n.classList.toggle('open',o);b.setAttribute('aria-expanded',o);});
 n.addEventListener('focusout',e=>{if(!n.contains(e.relatedTarget)){n.classList.remove('open');b.setAttribute('aria-expanded','false');}});});
document.addEventListener('click',e=>{if(!e.target.closest('.nv'))$$('.nv.open').forEach(n=>{n.classList.remove('open');$('.dd',n).setAttribute('aria-expanded','false');});});
addEventListener('keydown',e=>{if(e.key==='Escape')closeMenus();});

/* ---- recherche : titres des pages du site, sans quitter la maquette ---- */
let IX=null;
const q=$('#q'),res=$('#res');
const norm=s=>(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const LBL={actualite:{fr:'Actualité',en:'News'},recette:{fr:'Accord mets et vins',en:'Food pairing'},cepage:{fr:'Cépage',en:'Grape'},vigneron:{fr:'Vie de vigneron',en:'Winegrower'},liste:{fr:'Rubrique',en:'Section'},page:{fr:'Page',en:'Page'},'page-titre':{fr:'Page',en:'Page'}};
function loadIx(){if(IX)return Promise.resolve(IX);return fetch(BASE+'/_da/search-'+L+'.json').then(r=>r.json()).then(j=>(IX=j)).catch(()=>(IX={pages:[],q:[]}));}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function renderRes(){if(!res)return;const v=norm(q.value.trim());if(!IX){res.innerHTML='';return;}
 if(!v){res.innerHTML='';return;}
 const ws=v.split(/\s+/);const r=IX.pages.filter(x=>{const t=norm(x[0]);return ws.every(w=>t.includes(w));}).slice(0,12);
 res.innerHTML=r.length?r.map(x=>'<a href="'+esc(x[1])+'"><b>'+esc(x[0])+'</b><span>'+esc((LBL[x[2]]||{})[L]||'')+'</span></a>').join(''):'<p class="empty">'+esc(T.empty.replace('{q}',q.value.trim()))+'</p>';}
if(q){q.addEventListener('input',()=>loadIx().then(renderRes));q.form.addEventListener('submit',e=>{e.preventDefault();loadIx().then(()=>{renderRes();const a=$('a',res);if(a)location.href=a.href;});});}
if(res)res.addEventListener('click',e=>{if(e.target.closest('a'))closeMenus();});
const ms=$('#mSearch');if(ms&&sb)ms.addEventListener('click',()=>sb.click());
if(sb)sb.addEventListener('click',()=>{const o=!srch.classList.contains('open');closeMenus();if(o){srch.classList.add('open');sb.setAttribute('aria-expanded','true');loadIx();setTimeout(()=>q.focus(),30);}});
/* formulaire de recherche de la page 404 */
$$('form[data-search]').forEach(f=>{if(f.closest('#srch'))return;f.addEventListener('submit',e=>{e.preventDefault();const v=$('input[type=search]',f).value;if(sb&&q){sb.click();q.value=v;loadIx().then(renderRes);}});});

/* ---- photos qui glissent : flèches et compteur, aucun défilement automatique ---- */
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

/* ---- listes : recherche dans la page, étiquettes de filtre, pages de filtres déjà publiées ---- */
$$('form[data-filter]').forEach(f=>{
 const path=f.dataset.filter,sec=f.closest('.filters'),msg=sec&&$('.f-msg',sec);
 const arch=$('.arch'),cards=arch?$$('.card',arch):[],none=$('.l-none');
 const fs=$('input.filter-search',f);
 const say=t=>{if(!msg)return;msg.textContent=t||'';msg.hidden=!t;};
 if(fs)fs.addEventListener('input',()=>{const v=norm(fs.value.trim());let n=0;cards.forEach(c=>{const ok=!v||norm(c.textContent).includes(v);c.hidden=!ok;if(ok)n++;});if(arch)arch.classList.toggle('filtering',!!v);if(none)none.hidden=!(v&&!n);});
 $$('.chips',f).forEach(ul=>{const as=$$('a',ul);as.forEach(a=>a.addEventListener('click',e=>{e.preventDefault();as.forEach(x=>{const on=x===a;x.setAttribute('aria-pressed',on);x.classList.toggle('active',on);});say('');}));});
 /* état initial depuis l'adresse (?ft=…) */
 const sp=new URLSearchParams(location.search);
 $$('.fgp',f).forEach((g,k)=>{const key=k===0?'ft':'ft'+(k+1);const v=sp.get(key);if(v==null)return;$$('.chips a',g).forEach(x=>{const on=(x.dataset.termId||'')===v;x.setAttribute('aria-pressed',on);x.classList.toggle('active',on);});});
 f.addEventListener('submit',e=>{e.preventDefault();
  const groups=$$('.fgp',f).filter(g=>$('.chips',g));const vals=groups.map(g=>{const a=$('.chips a[aria-pressed="true"]',g);return a?(a.dataset.termId||''):'';});
  if(vals.every(v=>!v)){location.href=BASE+path;return;}
  const cands=[];const p1=vals.map((v,k)=>(k===0?'ft':'ft'+(k+1))+'='+v).join('&');cands.push(path+'?'+p1);
  if(vals.length===1)cands.push(path+'?ft='+vals[0]+'&fs=');
  const trimmed=vals.map((v,k)=>v?((k===0?'ft':'ft'+(k+1))+'='+v):'').filter(Boolean).join('&');cands.push(path+'?'+trimmed);
  loadIx().then(ix=>{const hit=cands.find(c=>ix.q.includes(c));if(hit)location.href=BASE+hit;else say(T.fnok);});
 });
});

/* ---- millésimes : une année à la fois ---- */
const yrs=$$('.years a[data-year]');
if(yrs.length){const show=y=>{yrs.forEach(a=>{const on=a.dataset.year===y;a.setAttribute('aria-pressed',on);a.classList.toggle('active',on);});$$('.vtg').forEach(v=>v.classList.toggle('active',v.id==='vintage-'+y));};
 yrs.forEach(a=>a.addEventListener('click',e=>{e.preventDefault();show(a.dataset.year);const v=document.getElementById('vintage-'+a.dataset.year);if(v&&v.getBoundingClientRect().top<0)v.scrollIntoView({behavior:RM?'auto':'smooth'});}));
 const cur=yrs.find(a=>a.getAttribute('aria-pressed')==='true')||yrs[0];show(cur.dataset.year);}

/* ---- lexique : la lettre choisie amène au premier mot ---- */
const abc=$$('.abc a');
if(abc.length){$$('.wd').forEach(w=>{const m=[...w.classList].find(c=>c.startsWith('letter-'));w.dataset.l=m?m.slice(7):'';});
 const firsts={};$$('.wd').forEach(w=>{if(w.dataset.l&&!firsts[w.dataset.l]){firsts[w.dataset.l]=w;w.classList.add('first');}});
 abc.forEach(a=>{const l=(a.getAttribute('href')||'').replace('#','');if(!firsts[l]){a.setAttribute('aria-disabled','true');a.style.opacity='.35';}
  a.addEventListener('click',e=>{e.preventDefault();abc.forEach(x=>x.classList.toggle('active',x===a));const w=firsts[l];if(w)w.scrollIntoView({behavior:RM?'auto':'smooth',block:'start'});});});}

/* ---- formulaires du contenu (contact, vote, quiz…) : rien n'est envoyé ---- */
$$('main form').forEach(f=>{if(f.dataset.filter!==undefined||f.dataset.search!==undefined)return;f.setAttribute('novalidate','');
 f.addEventListener('submit',e=>{e.preventDefault();let m=f.querySelector('.frm-msg');if(!m){m=document.createElement('p');m.className='frm-msg';m.setAttribute('role','status');f.appendChild(m);}m.textContent=T.mq;});});
$$('a[href^="javascript:"]').forEach(a=>a.addEventListener('click',e=>e.preventDefault()));
$$('.hs-tabs a[href="#"], .chips a[href="#"], .years a[href="#"]').forEach(a=>a.addEventListener('click',e=>e.preventDefault()));

/* ---- lettre d'information du pied de page ---- */
$$('form[data-nl]').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();const m=$('input[type=email]',f),ok=$('.ok',f),bad=$('.bad',f),mq=$('.mq',f);
 const good=m.value&&/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(m.value.trim());m.setAttribute('aria-invalid',!good);ok.hidden=!good;mq.hidden=!good;bad.hidden=good;if(!good)m.focus();}));

/* ---- vérification d'âge : vignette ---- */
const gate=$('#gate');
function gateOn(){root.classList.add('agegate');gate.classList.remove('refused');closeMenus();body.classList.add('locked');setTimeout(()=>{const y=$('#ageYes');y&&y.focus({preventScroll:true});},60);}
function gateOff(){root.classList.remove('agegate');body.classList.remove('locked');armHL();}
if(gate){
 $('#ageYes').addEventListener('click',()=>{try{sessionStorage.setItem('pb46-age','ok');}catch(e){}gateOff();});
 $('#ageNo').addEventListener('click',()=>{gate.classList.add('refused');setTimeout(()=>$('#ageBack').focus(),30);});
 $('#ageBack').addEventListener('click',()=>{gate.classList.remove('refused');$('#ageYes').focus();});
 gate.addEventListener('keydown',e=>{if(e.key!=='Tab')return;const f=$$('button',gate).filter(b=>b.offsetParent);const i=f.indexOf(document.activeElement);if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus();}else if(!e.shiftKey&&i===f.length-1){e.preventDefault();f[0].focus();}});
}
if(root.classList.contains('agegate')&&gate)gateOn();else armHL();
})();
