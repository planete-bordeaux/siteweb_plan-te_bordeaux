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
