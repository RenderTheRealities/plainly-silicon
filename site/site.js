(()=>{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion: reduce)');
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

/* ---------- dock ---------- */
const dock=$('.dock'),ind=$('.dock-ind');
if(dock){let off;
  const lit=b=>{const d=dock.getBoundingClientRect(),r=b.getBoundingClientRect(),on=ind.classList.contains('on');
    if(!on)ind.style.transition='opacity .25s';
    ind.style.width=r.width+'px';ind.style.transform=`translateX(${r.left-d.left-1}px)`;void ind.offsetWidth;ind.style.transition='';
    ind.classList.add('on');clearTimeout(off);off=setTimeout(()=>ind.classList.remove('on'),2000)};
  dock.addEventListener('click',e=>{const b=e.target.closest('a,button');if(b)lit(b)});
  let y=scrollY;addEventListener('scroll',()=>{const n=scrollY;if(n>y+4&&n>200)dock.classList.add('hide');else if(n<y-4)dock.classList.remove('hide');y=n},{passive:true});
  dock.addEventListener('focusin',()=>dock.classList.remove('hide'));
  $('#themeBtn').addEventListener('click',()=>{const r=document.documentElement,dark=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
    r.dataset.theme=dark?'light':'dark';try{localStorage.setItem('ps-theme',r.dataset.theme)}catch(e){}});
  const secs=$$('main section[id]'),links=$$('a[data-sec]',dock);
  if(links.length&&'IntersectionObserver'in window){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>a.dataset.sec===e.target.id?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'))}),{rootMargin:'-45% 0px -50% 0px'});secs.forEach(s=>io.observe(s))}
}
if(!window.PS_VIDEOS)return;

/* ---------- panels grow out of what was tapped, and shrink back into it ---------- */
const seen=x=>{if(!x||!x.isConnected)return null;const r=x.getBoundingClientRect();return r.width&&r.height&&r.right>0&&r.bottom>0&&r.left<innerWidth&&r.top<innerHeight?r:null};
function grow(el,from,open,then){
  const done=()=>{el._g=null;then&&then()};
  if(!el.animate||calm.matches)return done();
  const g=el._g;if(g){if(g.open!==open){g.open=open;g.then=done;g.a.forEach(a=>{a.reverse();a.updatePlaybackRate(a.playbackRate*(open?1:.85))})}return}
  const b=el.getBoundingClientRect(),r=seen(from),rad=parseFloat(getComputedStyle(el).borderTopLeftRadius)||0;
  const k=r?Math.min(1,Math.max(.1,r.width/b.width,r.height/b.height)):.5;
  const x=r?r.left+r.width/2-b.left-b.width/2:0,y=r?r.top+r.height/2-b.top-b.height/2:0;
  const iy=r?Math.max(0,(b.height-r.height/k)/2):0,ix=r?Math.max(0,(b.width-r.width/k)/2):0;
  const A={transform:`translate(${x}px,${y}px) scale(${k})`,clipPath:`inset(${iy}px ${ix}px round ${14/k}px)`},B={transform:'none',clipPath:`inset(0px 0px round ${rad}px)`};
  const o={duration:open?640:760,fill:'both',easing:open?'cubic-bezier(.4,.15,.1,1)':'cubic-bezier(.5,0,.2,1)'};
  const a=[el.animate(open?[A,B]:[B,A],o),el.animate(open?[{opacity:0},{opacity:1,offset:.16},{opacity:1}]:[{opacity:1},{opacity:1,offset:.8},{opacity:0}],{...o,easing:'linear'})];
  const me=el._g={a,open,then:done};
  Promise.all(a.map(z=>z.finished)).then(function end(){if(el._g!==me)return;if(a.some(z=>z.playState!=='finished'))return Promise.all(a.map(z=>z.finished)).then(end);me.then();a.forEach(z=>z.cancel())}).catch(()=>{})}

const stack=[];
function panel(cls,label,html,from,onOpen){
  const d=document.createElement('div');d.className='ov '+cls;d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.setAttribute('aria-label',label);
  d.innerHTML=`<div class="sheet" tabindex="-1"><div class="in">${html}</div><button type="button" class="x" aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button></div>`;
  const sheet=d.firstElementChild,ret=document.activeElement;document.body.appendChild(d);
  const bg=[...document.body.children].filter(c=>c!==d&&!c.inert&&c.tagName!=='SCRIPT');bg.forEach(c=>c.inert=true);
  document.documentElement.classList.add('locked');
  requestAnimationFrame(()=>{d.classList.add('on');grow(sheet,from,true,()=>onOpen&&d.isConnected&&!P.gone&&onOpen(sheet))});
  const P={gone:false,close(){if(P.gone)return;P.gone=true;stack.pop();d.classList.remove('on');const f=$('iframe',sheet);if(f)f.remove();
    bg.forEach(c=>c.inert=false);if(!stack.length)document.documentElement.classList.remove('locked');
    if(ret&&ret.isConnected)ret.focus({preventScroll:true});grow(sheet,from,false,()=>d.remove())}};
  d.addEventListener('click',e=>{if(e.target===d||e.target.closest('.x'))P.close()});
  stack.push(P);sheet.focus({preventScroll:true});return P}
addEventListener('keydown',e=>{if(e.key==='Escape'&&stack.length)stack[stack.length-1].close()});

/* ---------- videos ---------- */
const PARTS={
  cpu:['CPU','Runs every program you open. For games it sets how many frames your PC can prepare.',/\b(cpu|processor|intel|amd|ryzen|core)\b/i],
  gpu:['Graphics card','Draws every frame you see. Usually the part that decides how your games look and run.',/\b(gpu|graphics|vram|radeon|geforce|rtx|arc|dlss)\b/i],
  ram:['RAM','Holds whatever you have open right now, so the CPU can reach it fast.',/\b(ram|ddr\d|memory)\b/i],
  storage:['SSD and storage','Keeps your games and files when the PC is off, and decides how fast they load.',/\b(ssd|hdd|nvme|storage|drive)\b/i],
  motherboard:['Motherboard','Connects every other part, and decides what you can plug in later.',/\b(motherboard|chipset|pcie|bios|boot)\b/i],
  cooling:['Cooling','Moves heat out of the case, so parts can keep their speed.',/\b(cool\w*|fans?|temps?|thermal|aio|clean)\b/i],
  power:['Power supply','Feeds every part. Too weak or too cheap, and the whole PC can shut off.',/\b(power suppl\w*|psu|watts?|wattage)\b/i],
  monitor:['Monitor and cables','The part you actually look at. The panel and the cable both limit what you see.',/\b(monitor|oled|ips|hdmi|displayport|hz)\b/i],
  whole:['The whole PC','Choosing parts that fit together, setting them up, and keeping them running.',null]};
const partsOf=t=>{const p=Object.keys(PARTS).filter(k=>PARTS[k][2]&&PARTS[k][2].test(t));return p.length?p:['whole']};
let V=window.PS_VIDEOS.slice(),shown=6;
const url=v=>'https://www.youtube.com/watch?v='+v.id,th=(v,s)=>`https://i.ytimg.com/vi/${v.id}/${s||'hq720'}.jpg`;
const when=v=>new Date(v.date.length>10?v.date:v.date+'T12:00:00Z').toLocaleDateString('en-CA',{month:'short',day:'numeric',year:'numeric'});
const TRI='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>';
const pic=(v,eager)=>`<span class="th"><img src="${th(v)}" alt="" width="1280" height="720"${eager?' fetchpriority="high"':' loading="lazy"'} decoding="async"><span class="len">${TRI}${esc(v.length||'Play')}</span></span>`;
const card=v=>`<a class="video" data-v="${v.id}" href="${url(v)}" target="_blank" rel="noopener">${pic(v)}<b>${esc(v.title)}</b><small>${when(v)}</small></a>`;
/* some videos have no large picture: use the standard one */
document.addEventListener('error',e=>{const i=e.target;if(i.tagName==='IMG'&&/\/hq720\.jpg$/.test(i.src))i.src=i.src.replace('hq720','hqdefault')},true);

function draw(){
  const n=V[0],h=$('#newest');
  if(h&&h.dataset.k!==n.id+n.title){h.dataset.v=n.id;h.dataset.k=n.id+n.title;h.href=url(n);h.innerHTML=`${pic(n,true)}<span class="cap"><small>Newest video, ${when(n)}</small><b>${esc(n.title)}</b></span>`}
  const g=$('#grid'),list=V.slice(1,1+shown);if(g.dataset.k!==list.map(v=>v.id+v.title).join())g.innerHTML=list.map(card).join('');g.dataset.k=list.map(v=>v.id+v.title).join();
  const m=$('#more'),left=V.length-1-shown;m.hidden=left<=0;m.textContent=`Show ${left} more videos`;
  $$('#parts button').forEach(b=>{const c=V.filter(v=>v.parts.includes(b.dataset.part)).length;$('small',b).textContent=c+(c===1?' video':' videos')})}

function play(v,from){
  panel('player',v.title,`<div class="screen"><img src="${th(v)}" alt=""></div><div class="bar"><b>${esc(v.title)}</b><span><a class="btn" href="https://www.youtube.com/@plainlysilicon?sub_confirmation=1" target="_blank" rel="noopener">Subscribe</a><a class="txt" href="${url(v)}" target="_blank" rel="noopener">Open on YouTube</a></span></div>`,from,
    s=>{const f=document.createElement('iframe');f.src=`https://www.youtube-nocookie.com/embed/${v.id}?autoplay=1&rel=0&playsinline=1`;f.title=v.title;f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';$('.screen',s).appendChild(f)})}
function part(k,from){const p=PARTS[k],l=V.filter(v=>v.parts.includes(k));
  panel('partp',p[0],`<h2>${p[0]}</h2><p>${p[1]}</p><div class="rows">${l.map(v=>`<a class="row" data-v="${v.id}" href="${url(v)}" target="_blank" rel="noopener">${pic(v)}<span><b>${esc(v.title)}</b><small>${when(v)}</small></span></a>`).join('')}</div>`,from)}

document.addEventListener('click',e=>{
  const a=e.target.closest('[data-v]');
  if(a){if(e.metaKey||e.ctrlKey||e.shiftKey||e.button)return;const v=V.find(x=>x.id===a.dataset.v);if(v){e.preventDefault();play(v,$('.th',a)||a)}return}
  const b=e.target.closest('#parts button');if(b)return part(b.dataset.part,b);
  const s=e.target.closest('.pc [data-part]');if(s)part(s.dataset.part,$(`.pc .part[data-part="${s.dataset.part}"]`))});
/* the drawing and the buttons light up together */
const hot=(k,on)=>$$(`[data-part="${k}"]`).forEach(x=>x.classList.toggle('hot',on));
['pointerover','pointerout','focusin','focusout'].forEach(t=>$('#pick').addEventListener(t,e=>{const x=e.target.closest('[data-part]');if(x)hot(x.dataset.part,t==='pointerover'||t==='focusin')}));

$('#more').addEventListener('click',()=>{const g=$('#grid'),h=g.offsetHeight,n=g.children.length;shown=V.length;draw();
  if(!calm.matches&&g.animate){g.style.overflow='hidden';g.animate([{height:h+'px'},{height:g.offsetHeight+'px'}],{duration:700,easing:'cubic-bezier(.4,.15,.1,1)'}).onfinish=()=>g.style.overflow=''}
  const f=g.children[n];if(f)f.focus({preventScroll:true})});
draw();

/* newest videos and current titles, straight from the channel */
fetch('/api/videos').then(r=>r.ok?r.json():null).then(j=>{if(!j||!Array.isArray(j.videos))return;
  j.videos.forEach(n=>{if(!/^[\w-]{11}$/.test(n.id))return;const o=V.find(v=>v.id===n.id);
    if(o){if(n.live)o.title=n.title.replace(/ — /g,', ').replace(/ \(Animated\)$/,'')}
    else V.push({id:n.id,title:n.title.replace(/ — /g,', ').replace(/ \(Animated\)$/,''),date:n.date,length:n.length||'',parts:partsOf(n.title)})});
  V.sort((a,b)=>b.date.slice(0,10).localeCompare(a.date.slice(0,10)));draw()}).catch(()=>{});
})();
