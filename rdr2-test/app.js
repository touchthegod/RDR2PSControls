const preferencePrefix = document.documentElement.dataset.storagePrefix ?? 'rdr2-test';
function readPreference(name) {
  const value = localStorage.getItem(`${preferencePrefix}-${name}-v1`);
  if (value === null && preferencePrefix === 'rdr2') {
    return localStorage.getItem(`rdr2-test-${name}-v1`);
  }
  return value;
}
function savePreference(name, value) {
  localStorage.setItem(`${preferencePrefix}-${name}-v1`, value);
}

(()=>{const q=document.querySelector('#q');q.hidden=false;const panels=[...document.querySelectorAll('.panel')];const norm=s=>s.toLowerCase().replace(/ё/g,'е');const alias={'□':' квадрат','×':' крестик','○':' круг','△':' треугольник','↑':' вверх','↓':' вниз','←':' влево','→':' вправо'};const tab=p=>document.getElementById(p.id==='favorites'?'fav-mode':'tab-'+p.id);const active=()=>{const c=document.querySelector('input[name="view"]:checked');return c?.closest('.panel')||panels.find(p=>tab(p)===c)||panels[0]};function open(p){tab(p).checked=true;p.querySelector('.list').scrollTop=0}function filter(){let terms=norm(q.value).trim().split(/\s+/).filter(Boolean),first=null,activeHas=false;let current=active(),inFav=current.id==='favorites';panels.forEach(p=>{let count=0;p.querySelectorAll('article').forEach(a=>{let e=p.querySelector('.explain[data-id="'+(p.id==='favorites'?'fav-':'')+a.dataset.action+'"]');let t=norm(a.textContent+' '+e.textContent);for(const [k,v] of Object.entries(alias))if(t.includes(k))t+=v;let match=terms.every(x=>t.includes(x));a.hidden=!match;if(match&&(p.id!=='favorites'||document.getElementById(a.dataset.favorite).checked))count++});p.querySelector('.search-empty').hidden=!!count||!terms.length;if(count&&!first&&p.id!=='favorites')first=p;if(count&&p===current)activeHas=true;let label=document.querySelector('[data-tab="'+p.id+'"]');if(label)label.style.opacity=count||!terms.length?'1':'.45';if(p.querySelector('.choice:checked')?.closest('article')?.hidden)open(p)});if(terms.length&&first&&!activeHas&&!inFav)open(first)}q.addEventListener('input',filter);let favs=[...document.querySelectorAll('.fav')];try{let stored=JSON.parse(readPreference('favs')||'[]');favs.forEach(f=>f.checked=stored.includes(f.id))}catch(e){}favs.forEach(f=>f.addEventListener('change',()=>{try{savePreference('favs',JSON.stringify(favs.filter(x=>x.checked).map(x=>x.id)))}catch(e){}if(!f.checked){let selected=document.getElementById('fav-a'+f.id.slice(1));if(selected?.checked)document.getElementById('fav-mode').checked=true}if(q.value)filter()}));document.querySelectorAll('header [data-tab]').forEach(l=>l.addEventListener('click',()=>{let p=panels.find(p=>p.id===l.dataset.tab);if(p){p.querySelector('.list').scrollTop=0;requestAnimationFrame(()=>p.querySelector('.list').scrollTop=0)}}));})();
;

(()=>{const root=document.documentElement;
function resetOuter(){if(window.scrollX||window.scrollY)window.scrollTo(0,0);root.scrollTop=0;document.body.scrollTop=0;}
window.addEventListener('scroll',resetOuter,{passive:true});window.addEventListener('pageshow',resetOuter);resetOuter();
// Older iOS builds can rubber-band through scroll boundaries despite CSS overscroll-behavior.
let lastY=0,lastX=0,list=null;document.addEventListener('touchstart',e=>{if(e.touches.length!==1){list=null;return}lastY=e.touches[0].clientY;lastX=e.touches[0].clientX;list=e.target.closest('.combo-scroll,.list,.description')},{passive:true});
document.addEventListener('touchmove',e=>{if(e.touches.length!==1)return;const y=e.touches[0].clientY,x=e.touches[0].clientX,dy=y-lastY,dx=x-lastX;lastY=y;lastX=x;if(list?.classList.contains('combo-scroll')){const horizontal=Math.abs(dx)>=Math.abs(dy);if(!horizontal&&e.cancelable)e.preventDefault();return;}const edge=!list||list.scrollHeight<=list.clientHeight+1||(dy>0&&list.scrollTop<=0)||(dy<0&&list.scrollTop+list.clientHeight>=list.scrollHeight-1);if(edge||Math.abs(dx)>Math.abs(dy)){if(e.cancelable)e.preventDefault()}},{passive:false});document.addEventListener('touchend',()=>{list=null},{passive:true});
// Prevent implicit scrolling to hidden form controls on touch activation.
document.querySelectorAll('label[for]').forEach(label=>{const control=document.getElementById(label.htmlFor);if(control?.classList.contains('native'))label.addEventListener('mousedown',e=>e.preventDefault())});
})();

;
document.querySelectorAll('.combo-radio').forEach(r=>r.addEventListener('change',()=>{const row=r.nextElementSibling?.querySelector('.combo-scroll');if(row)row.scrollLeft=0;}));
;
(()=>{const t=document.getElementById('night-theme');const l=document.querySelector('.theme-tab');const sync=()=>{l.title=t.checked?'Закатная тема':'Ночная тема';l.setAttribute('aria-label',l.title)};try{t.checked=readPreference('theme')==='night'}catch(e){}sync();t.addEventListener('change',()=>{sync();try{savePreference('theme',t.checked?'night':'sunset')}catch(e){}});})();
