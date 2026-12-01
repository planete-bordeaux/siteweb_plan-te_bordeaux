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
