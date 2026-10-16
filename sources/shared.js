window.PB=(function(){
  const ACT={
    syndicat:{name:'Le Syndicat',long:'Services du Syndicat',who:'Producteurs adhérents',c:'#E0C18C',tel:'05 57 97 19 20',txt:'Lun–Ven 9h–12h30 · 14h–17h30',hours:{1:[[9,0,12,30],[14,0,17,30]],2:[[9,0,12,30],[14,0,17,30]],3:[[9,0,12,30],[14,0,17,30]],4:[[9,0,12,30],[14,0,17,30]],5:[[9,0,12,30],[14,0,17,30]]}},
    cave:{name:'La Cave des Bordeaux',long:'La Cave des Bordeaux',who:'Particuliers',c:'#C2382B',tel:'05 57 97 19 35',txt:'Lun–Ven 10h–12h30 · 14h–18h30',hours:{1:[[10,0,12,30],[14,0,18,30]],2:[[10,0,12,30],[14,0,18,30]],3:[[10,0,12,30],[14,0,18,30]],4:[[10,0,12,30],[14,0,18,30]],5:[[10,0,12,30],[14,0,18,30]]}},
    salles:{name:'Location de salles',long:'Location de salles',who:'Pros & particuliers',c:'#F2A2A8',tel:'05 57 97 19 20',txt:'Lun–Ven 9h–12h30 · 14h–18h30',hours:{1:[[9,0,12,30],[14,0,18,30]],2:[[9,0,12,30],[14,0,18,30]],3:[[9,0,12,30],[14,0,18,30]],4:[[9,0,12,30],[14,0,18,30]],5:[[9,0,12,30],[14,0,18,30]]}},
    capsules:{name:'Service capsules',long:'Service capsules',who:'Producteurs toutes AOP',c:'#F6D50D',tel:'05 57 97 19 20',txt:'Lun–Jeu 8h30–12h · 14h–16h30 · Ven 8h30–12h',hours:{1:[[8,30,12,0],[14,0,16,30]],2:[[8,30,12,0],[14,0,16,30]],3:[[8,30,12,0],[14,0,16,30]],4:[[8,30,12,0],[14,0,16,30]],5:[[8,30,12,0]]}}
  };
  const ORDER=['syndicat','cave','salles','capsules'];
  const EXC=[{act:'cave',date:'2026-11-02',why:'inventaire'},{act:'syndicat',date:'2026-11-11',why:'férié'},{act:'capsules',date:'2026-11-11',why:'férié'},{act:'salles',date:'2026-11-11',why:'férié'},{act:'cave',date:'2026-11-11',why:'férié'}];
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