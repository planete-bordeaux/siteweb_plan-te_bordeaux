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
