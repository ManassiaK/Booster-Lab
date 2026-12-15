/* ---------- one card at a time (the stack) ----------
   A single pack's cards sit in one pile, as big as the screen allows, and are turned one by one (owner, 2026-12-04):
   a tap, click, sideways swipe, Enter, Space or the right arrow flips the top card; the next one sends it away and
   flips the card under it. After the last card the whole pack is laid out as the usual grid with its summary. It
   reuses the grid's .slot cards and flipSlot, so suspense, sounds, the rare tell, chase and god packs work the same.
   On by default for every game and pack size; Settings turns it off (prefs.stack = false) and the dev switch
   `grid` forces the grid (most tests). Open 10 and boxes are not affected. */
const STACK={max:400,min:120,wide:.8,tag:82,pad:16,swipe:28,next:170,pile:14,   /* pile: how many cards under the top one show an edge */
  turn:.85,over:96,rk:230,rd:23,quiet:0,last:0};   /* the slow roll (stackSwipe); rk, rd: the spring */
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
/* after the last card the pack spreads out into the grid: every card starts under the last one, where the pile was (from:
   its place on the screen), and slides to its own spot, the first cards first */
const FAN={ms:480,step:34,all:300};
function fanOut(from){
  const g=$('.grid',stage),L=$$('.grid .slot',stage);if(reduced||!from.width||!L.length)return;
  const step=Math.min(FAN.step,FAN.all/L.length),X=from.left+from.width/2,Y=from.top+from.height/2;
  g.classList.add('fan');S.riffle(.34);
  /* measure them all first, then move them all */
  L.map(s=>[s.getBoundingClientRect(),$('.inner',s).getBoundingClientRect()]).forEach(([a,b],i)=>{
    const k=from.width/b.width,ox=a.left+a.width/2,oy=a.top+a.height/2;   /* the slot scales about its own middle, not the card's */
    const x=X-ox-(b.left+b.width/2-ox)*k,y=Y-oy-(b.top+b.height/2-oy)*k,r=i===L.length-1?0:((i*37%7)-3)*1.1;
    L[i].animate([{transform:`translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${k.toFixed(3)}) rotate(${r.toFixed(1)}deg)`},{}],
      {duration:FAN.ms,delay:i*step,easing:'cubic-bezier(.3,.9,.25,1.03)',fill:'backwards'});
  });
  setTimeout(()=>g.classList.remove('fan'),FAN.ms+L.length*step);
}
/* a tap anywhere on the pile acts on its top card. True when the pile handled it (events.js then does nothing more) */
function stackTap(s){
  const now=Date.now(),fast=now-STACK.last<400;STACK.last=now;   /* fast: clicking in a hurry */
  if(now<STACK.quiet)return true;   /* fast clicks just laid the pack out: don't let the next one open a card */
  const g=s&&s.closest('.grid.stack');if(!g)return false;
  const c=$('.slot.cur',g);if(!c||!st.pack)return true;
  const i=+c.dataset.i,E=st.pack;
  if(c.dataset.state==='down'){S.init();flipSlot(c,E[i],false);return true}
  if(c.dataset.state!=='up'){   /* turning: a click now cuts the pause, and sends the card on once it has landed */
    if(c._skip)c._skip();if(i<E.length-1)c._on=true;return true}
  if(i>=E.length-1){
    if(fast)STACK.quiet=now+600;
    const from=$('.inner',c).getBoundingClientRect();renderReveal(true);fanOut(from);
    const f=$('.slot',stage);if(f)f.focus({preventScroll:true});
    return true;
  }
  const had=document.activeElement===c;
  c.classList.add('gone');S.swish();stackDraw(g);
  const n=$('.slot.cur',g);if(!n)return true;
  if(had)n.focus({preventScroll:true});
  setTimeout(()=>{if(n.isConnected&&n.classList.contains('cur')&&n.dataset.state==='down')flipSlot(n,E[+n.dataset.i],false)},reduced?0:STACK.next);
  return true;
}
/* A sideways swipe on a face-up card does what a tap does; the click that ends it is swallowed. (Dragging a face-up
   card and flicking it away was built and removed: owner, 2026-12-05.)
   A face-down top card can be turned by hand, the slow roll (physics; owner, 2026-12-05): drag sideways and the card
   turns with the drag, on a spring (STACK.turn of its width is a full turn). Let go past STACK.over degrees and it
   finishes turning and counts as revealed; before that it falls back. (Peek, hold to lift the card, was built with
   it and removed: owner, 2026-12-05.)
   A plain tap still flips the card with its usual pause. Not with reduced motion (a swipe is then a tap). */
function stackSwipe(g){
  let x=null,eat=false,R=null;
  const eatClick=()=>{eat=true;setTimeout(()=>{eat=false},350)};
  const pose=(c,a)=>{const n=$('.inner',c);n.style.transition='none';n.style.transform=`rotateY(${a.toFixed(1)}deg)`};
  const free=c=>{const n=$('.inner',c);n.style.transform='';c.classList.remove('rolling');requestAnimationFrame(()=>{n.style.transition=''})};
  const begin=r=>{if(r.on)return;r.on=true;r.c.classList.add('rolling');r.sp.snap({a:0})};
  const end=()=>{   /* let go: finish the turn, or fall back */
    const r=R;if(!r)return;
    if(!r.on){R=null;return}
    r.busy=true;eatClick();
    const over=r.moved&&r.a>=STACK.over&&r.c.isConnected&&r.c.dataset.state==='down';
    r.sp.done=()=>{if(over&&r.c.isConnected)flipSlot(r.c,st.pack[+r.c.dataset.i],'roll');free(r.c);if(R===r)R=null};
    r.sp.to({a:over?180:0});
  };
  g.addEventListener('dragstart',e=>e.preventDefault());
  g.addEventListener('pointerdown',e=>{
    x=e.isPrimary?e.clientX:null;
    if(R&&!R.busy){if(R.on)free(R.c);R=null}   /* the last press ended off the pile: forget it */
    if(x==null||R)return;
    const c=$('.slot.cur',g);if(!c||c.dataset.state!=='down'||reduced||!st.pack)return;
    S.init();
    R={c,a:0,on:false,moved:false,busy:false,sp:spring(p=>pose(c,p.a),STACK.rk,STACK.rd)};
  });
  g.addEventListener('pointermove',e=>{
    const r=R;if(!r||r.busy||x==null)return;
    const d=Math.abs(e.clientX-x);if(d<6&&!r.moved)return;
    r.moved=true;begin(r);r.a=Math.min(180,d/(r.c.offsetWidth*STACK.turn)*180);
    r.sp.to({a:r.a});
  });
  g.addEventListener('pointerup',e=>{
    if(x==null)return;const far=Math.abs(e.clientX-x)>STACK.swipe;x=null;
    if(R&&!R.busy){end();return}
    if(far){eatClick();stackTap(g.firstElementChild)}
  });
  g.addEventListener('pointercancel',()=>{x=null;if(R&&!R.busy){R.moved=false;end()}});
  g.addEventListener('click',e=>{if(eat){eat=false;e.stopPropagation();e.preventDefault()}},true);
}
on('card:revealed',s=>{const g=stackGrid();if(!g)return;stackDraw(g);if(s._on){s._on=false;stackTap(s)}});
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
