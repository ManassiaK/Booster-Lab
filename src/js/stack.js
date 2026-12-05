/* ---------- one card at a time (the stack) ----------
   A single pack's cards sit in one pile, as big as the screen allows, and are turned one by one (owner, 2026-12-04):
   a tap, click, sideways swipe, Enter, Space or the right arrow flips the top card; the next one sends it away and
   flips the card under it. After the last card the whole pack is laid out as the usual grid with its summary. It
   reuses the grid's .slot cards and flipSlot, so suspense, sounds, the rare tell, chase and god packs work the same.
   On by default for every game and pack size; Settings turns it off (prefs.stack = false) and the dev switch
   `grid` forces the grid (most tests). Open 10 and boxes are not affected. */
const STACK={max:400,min:120,wide:.8,tag:82,pad:16,swipe:28,next:170,pile:14,   /* pile: how many cards under the top one show an edge */
  far:.3,fast:520,lean:.06,k:260,d:19};   /* the flick: gone past `far` of the card's width or faster than `fast` px/s; lean: degrees per px dragged */
savedPref('stack',v=>v===false?false:undefined);
function stackOn(){return prefs.stack!==false&&!DEV.grid}
function stackGrid(){return $('.grid.stack',stage)}
function stackHTML(E){
  return html`<div class="stkbar"><div class="stkdots" aria-hidden="true">${E.map(()=>html`<i></i>`)}</div>
    <p class="hint" id="stkhint"></p></div>`;
}
/* the card is as wide as fits: most of the width on a phone, the height between the header and the buttons on a computer */
function fitStack(){
  const g=stackGrid();if(!g)return;
  const below=stage.getBoundingClientRect().bottom-g.getBoundingClientRect().bottom,sum=$('#summary',stage);
  const H=innerHeight-(g.getBoundingClientRect().top+scrollY)-(below-(sum?sum.offsetHeight:0))-STACK.tag-STACK.pad;
  const w=Math.round(Math.max(STACK.min,Math.min(STACK.max,stage.clientWidth*STACK.wide,H*arNum())));
  g.style.setProperty('--cw',w+'px');g.style.setProperty('--sh',Math.round(w/arNum()+STACK.tag)+'px');
}
function stackDraw(g){
  const L=$$('.slot',g),E=st.pack,cur=L.find(s=>!s.classList.contains('gone')),ci=cur?+cur.dataset.i:L.length;
  L.forEach((s,i)=>{s.classList.toggle('cur',s===cur);s.style.setProperty('--d',Math.max(0,Math.min(STACK.pile,i-ci)));s.tabIndex=s===cur?0:-1;
    /* the cards under the top one lie a little askew, each its own way (owner, 2026-12-04: "slightly angle/stagger them"),
       so the pile reads as separate cards; a card straightens as it becomes the top one */
    const k=s===cur||i<ci?0:1;
    s.style.setProperty('--sr',(k*((i*37%7)-3)*1.1).toFixed(1)+'deg');s.style.setProperty('--sx',k*((i*53%5)-2)*3+'px')});
  g.style.setProperty('--rem',Math.max(0,Math.min(STACK.pile,L.length-1-ci)));   /* the pile's height: it gets lower as cards leave */
  $$('.stkdots i',stage).forEach((d,i)=>{d.className=(E[i].up?'t'+E[i].t+' on':'')+(i===ci?' cur':'')});
  const h=$('#stkhint'),done=E.every(e=>e.up);
  if(h)h.textContent=done?'That was the last card. Tap it to see the whole pack':'Card '+Math.min(ci+1,L.length)+' of '+L.length;
}
function stackStart(restore){
  const g=stackGrid();if(!g)return;
  const L=$$('.slot',g),E=st.pack;
  /* coming back to a half-turned pack: the cards already seen are gone, but the last of them stays on top */
  let last=-1;E.forEach((e,i)=>{if(e.up)last=i});
  L.forEach((s,i)=>{if(i<last)s.classList.add('gone')});
  if(restore)g.classList.add('nodeal');
  fitStack();stackDraw(g);stackSwipe(g);
  const c=$('.slot.cur',g);if(c&&!restore)c.focus({preventScroll:true});
}
/* a tap anywhere on the pile acts on its top card. True when the pile handled it (events.js then does nothing more) */
function stackTap(s){
  const g=s&&s.closest('.grid.stack');if(!g)return false;
  const c=$('.slot.cur',g);if(!c||!st.pack)return true;
  const i=+c.dataset.i,E=st.pack;
  if(c.dataset.state==='down'){S.init();flipSlot(c,E[i],false);return true}
  if(c.dataset.state!=='up')return true;   /* turning */
  if(i>=E.length-1){renderReveal(true);const f=$('.slot',stage);if(f)f.focus({preventScroll:true});return true}
  stackAway(c,g,E,-1,0);
  return true;
}
/* the top card leaves to the left or right (dir), at speed v px/s when it was flicked, and the next one turns */
function stackAway(c,g,E,dir,v){
  const had=document.activeElement===c;
  c.style.setProperty('--gx',dir);c.style.setProperty('--gt',(v>900?.22:v>STACK.fast?.3:.38)+'s');
  c.classList.remove('drag');c.classList.add('gone');stackDraw(g);
  const n=$('.slot.cur',g);if(!n)return;
  if(n&&had)n.focus({preventScroll:true});
  setTimeout(()=>{if(n.isConnected&&n.classList.contains('cur')&&n.dataset.state==='down')flipSlot(n,E[+n.dataset.i],false)},reduced?0:STACK.next);
}
/* The top card can be picked up (physics, owner 2026-12-04). A face-up card follows the finger or mouse, leaning as it
   goes; let go past STACK.far of its width, or with a flick faster than STACK.fast, and it flies off that way and the
   next card turns; otherwise a spring brings it back. A face-down card is not dragged: a sideways swipe turns it, as
   a tap does. The click that ends a drag is swallowed. The last card stays on the pile (a tap lays out the pack). */
function stackSwipe(g){
  let x0=null,y0=0,c=null,eat=false,dx=0,lx=0,lt=0,vx=0,sp=null;
  const put=p=>{if(!c)return;c.style.setProperty('--dx',p.x.toFixed(1)+'px');c.style.setProperty('--dy',p.y.toFixed(1)+'px');
    c.style.setProperty('--dr',(p.x*STACK.lean).toFixed(2)+'deg')};
  const eatClick=()=>{eat=true;setTimeout(()=>{eat=false},350)};
  const back=()=>{   /* the spring takes the card home */
    const card=c;if(!card||!sp)return;
    sp.done=()=>{card.classList.remove('drag');for(const n of['--dx','--dy','--dr'])card.style.removeProperty(n)};
    if(reduced){sp.snap({x:0,y:0});sp.done()}else{sp.kick({x:vx*.4});sp.to({x:0,y:0})}
  };
  g.addEventListener('dragstart',e=>e.preventDefault());
  g.addEventListener('pointerdown',e=>{
    if(!e.isPrimary){x0=null;return}
    x0=lx=e.clientX;y0=e.clientY;lt=e.timeStamp;dx=vx=0;c=$('.slot.cur',g);
    if(sp)sp.stop();sp=null;
    if(c&&c.dataset.state==='up'&&+c.dataset.i<st.pack.length-1){sp=spring(put,STACK.k,STACK.d);sp.snap({x:0,y:0})}
  });
  g.addEventListener('pointermove',e=>{
    if(x0==null||!sp||!c)return;
    dx=e.clientX-x0;const dt=e.timeStamp-lt;
    if(dt>0){vx=vx*.5+(e.clientX-lx)/dt*500;lx=e.clientX;lt=e.timeStamp}   /* px/s, smoothed over the last moves */
    if(Math.abs(dx)<6&&!c.classList.contains('drag'))return;
    c.classList.add('drag');sp.snap({x:dx,y:(e.clientY-y0)*.25});
  });
  g.addEventListener('pointerup',e=>{
    if(x0==null)return;dx=e.clientX-x0;x0=null;
    if(e.timeStamp-lt>120)vx=0;   /* held still before letting go: not a flick */
    const far=Math.abs(dx)>STACK.swipe;
    if(!sp){if(far){eatClick();stackTap(g.firstElementChild)}return}   /* face-down or last: a swipe is a tap */
    const w=c.offsetWidth||200,thrown=Math.abs(dx)>w*STACK.far||(far&&Math.abs(vx)>STACK.fast&&vx*dx>0);
    if(far||c.classList.contains('drag'))eatClick();
    if(thrown&&c.dataset.state==='up'){sp.stop();stackAway(c,g,st.pack,dx<0?-1:1,Math.abs(vx));sp=null}else back();
  });
  g.addEventListener('pointercancel',()=>{x0=null;back()});
  g.addEventListener('click',e=>{if(eat){eat=false;e.stopPropagation();e.preventDefault()}},true);
}
on('card:revealed',()=>{const g=stackGrid();if(g)stackDraw(g)});
addEventListener('resize',fitStack);
addEventListener('keydown',e=>{
  if(e.key!=='ArrowRight'||topModal()||e.target.matches('input,select,textarea'))return;
  const c=$('.grid.stack .slot.cur',stage);if(c){e.preventDefault();stackTap(c)}
});
panel('settings',{order:25,html:()=>setRow('One card at a time',
  html`<input type="checkbox" data-stack aria-label="One card at a time" ${prefs.stack===false?'':'checked'}>`,
  'a single pack shows its cards one by one, as big as they fit; off lays them all out at once')});
onInput('[data-stack]',i=>{
  if(i.checked)delete prefs.stack;else prefs.stack=false;savePrefs();
  if(st.pack&&st.mode==='reveal')renderReveal(true);
});
