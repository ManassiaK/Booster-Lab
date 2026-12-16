/* Brand-new sets can be published before their rarities: those cards count as Common, so packs feel wrong. */
function rarityNotice(set){
  const n=set.cards.filter(c=>c.nr).length;if(!n||n<set.cards.length*.1)return'';
  return html`
    <p class="notice">${n} of ${set.cards.length} cards in this set have no rarity data yet (the source hasn't published it),
      so they count as Common and packs won't have the usual hits. An older set will feel more like the real thing.</p>`;
}
/* Counts a pack into the collection and the pack counts. Features do their own bookkeeping on 'pack:recorded' (the chase
   count, spend and the Secret drought, the wallet, god packs, fun facts). later: the caller saves once (Open 10 records
   10 packs, then saves). cents: what this pack cost, when not its usual price (a booster box's packs). */
function record(entries,later,type=packType(st.set),cents){
  const set=st.set,sk=setKey(set),ss=STATS.sets[sk]||(STATS.sets[sk]={packs:0,cards:0,tiers:{},name:set.name,game:set.game});
  for(const e of entries){   /* a chaos card counts in its own set */
    const ck=e.c.sk||sk,col=COL[ck]||(COL[ck]={});
    e.isNew=!col[e.c.k];
    col[e.c.k]=(col[e.c.k]||0)+1;
    ss.tiers[e.t]=(ss.tiers[e.t]||0)+1
  }
  ss.packs++;ss.cards+=entries.length;STATS.packs++;STATS.cards+=entries.length;
  if(type.pick){const pt=ss.pt||(ss.pt={});pt[type.id]=(pt[type.id]||0)+1}   /* picked pack types per set, for expectedMix */
  emit('pack:recorded',entries,{set,sk,ss,type,cents:cents??priceC(set.game,sk,type)});
  if(!later)save();
}
/* The tear plays in phases (TEAR in config.js; TEAR_SWIPE after a swipe), each one telling the sound engine. */
function tearPack(pack,delay,sound,phases=TEAR){
  pack.classList.add('torn');
  for(const[name,t]of phases)setTimeout(()=>{if(!pack.isConnected)return;pack.classList.add(name);
    if(sound)S.tearStage(name,sound===true?1:sound);
    if(sound!==true)return;
    if(name==='rip')buzz('tear');if(name==='burst')buzz('burst');
    emit('pack:tear',name,pack);
  },delay+t);
}
/* Clicking again while something plays skips ahead (owner, 2026-12-05: "if i spam click the pack opens faster"): a
   second click during the tear shows the cards at once (st.skipTear), a click on a card that is building up to its
   turn cuts the pause (slot._skip), and on the pile a click during the turn itself sends the card on as soon as it
   has landed (stack.js). One click at a time, nothing changes.
   swiped: the pack was torn by hand (swipetear.js), so only the burst is left to play. */
function openPack(swiped=false){
  if(st.busy&&st.skipTear){st.skipTear();return}
  if(st.busy||!st.set||!allowed('pack:canOpen',1))return;S.init();
  const T=packType(st.set),E=buildPack(st.set,T);if(!E.length)return;record(E,false,T);st.pack=E;st.packId++;st.artN++;
  IMG.prefetch(E.map(e=>e.c.img).filter(Boolean));
  const pack=$('#pack'),anim=pack&&!reduced,id=st.packId;st.busy=id;if(pack&&pack._drop)pack._drop.finish();
  const pre=anim&&E.god?godPrelude(pack):0;   /* a god pack holds its breath first (extras.js) */
  if(anim){
    tearPack(pack,pre,true,swiped?TEAR_SWIPE:TEAR);
    if(!swiped||E.god)setTimeout(()=>{if(id===st.packId&&st.busy===id)flash(E.god)},pre+760);   /* a swipe had its flash */
  }else if(swiped){S.tearStage('burst');buzz('burst')}
  else S.tear();
  let shown=false;
  const show=()=>{if(shown)return;shown=true;clearTimeout(tm);st.skipTear=null;
    if(st.busy===id)st.busy=0;if(id!==st.packId||st.pack!==E)return;   /* something else started meanwhile */
    st.mode='reveal';if(st.tab==='open'){renderReveal(false);S.slide();emit('pack:shown',E)}};
  const tm=setTimeout(show,anim?pre+(swiped?TEAR_SWIPE_END:TEAR_END):60);
  if(anim)st.skipTear=show;
}
function slotHTML(e,i,restore){
  const up=e.up?' flipped up':'',ch=e.chase&&e.up?' chasehit':'';
  return html`
    <div class="slot t${e.t}${up}${ch}${e.foil?' curl':''}${restore?' nodeal':''}" data-i="${i}" data-state="${e.up?'up':'down'}" style="--i:${i}${arOf(e.c)}"
        tabindex="0" role="button"
        aria-label="${e.up?e.c.name:'Face-down card '+(i+1)}">${e.isNew?html`<span class="newb">NEW</span>`:''}
      ${e.t>=5?html`<i class="aura"></i>`:''}<div class="tilt"><div class="inner"><div class="back"><i class="lit"></i></div>
        <div class="front">${face(e.c,'grid')}${foilHTML(e.c,e.foil,e.t)}<i class="lit"></i></div>
      </div></div>
      <div class="tag">${e.c.rarity}${e.foil&&e.t<4?' · Foil':''}</div>
    </div>`;
}
/* Phones: size the dealt cards so the whole pack and its buttons fit on the screen with no scrolling (owner,
   2026-12-04). Tries each column count and keeps the widest card whose rows fit the height left under the header.
   Below FIT.min wide the cards would be too small to read, so a long pack on a short screen scrolls instead. */
const FIT={max:600,min:62,gx:8,gy:8,gyMax:26,below:110,tag:7.5};
function fitGrid(){
  const g=$('.grid',stage);if(!g||g.classList.contains('stack'))return;
  fitCards(g);fitTags(g);
}
/* a label under a card too long for it ("Uncommon · Foil", "Special Illustration Rare") is lettered smaller, down to
   FIT.tag px. Measured, not worked out in CSS: the fonts, and so the widths, differ from device to device. */
function fitTags(g){
  const L=$$('.tag',g);L.forEach(t=>t.style.fontSize='');
  L.map(t=>{
    if(t.scrollWidth<=t.clientWidth)return 0;
    const s=getComputedStyle(t),pad=parseFloat(s.paddingLeft)+parseFloat(s.paddingRight);
    return Math.max(FIT.tag,Math.floor(parseFloat(s.fontSize)*(t.clientWidth-pad)/(t.scrollWidth-pad+1)*10)/10);
  }).forEach((px,i)=>{if(px)L[i].style.fontSize=px+'px'});
}
function fitCards(g){
  if(innerWidth>FIT.max){
    if(g.dataset.cols){g.style.setProperty('--cols',g.dataset.cols);g.style.removeProperty('--cw');g.style.rowGap='';g.classList.remove('fit')}
    return;
  }
  const s=g.firstElementChild,inner=s&&$('.inner',s);if(!inner||!inner.offsetWidth)return;
  if(!g.dataset.cols)g.dataset.cols=g.style.getPropertyValue('--cols');
  g.classList.add('fit');
  const n=g.children.length,ar=inner.offsetHeight/inner.offsetWidth,ex=s.offsetHeight-inner.offsetHeight,W=g.parentElement.clientWidth;
  const top=g.getBoundingClientRect().top+scrollY,below=Math.min(FIT.below,stage.getBoundingClientRect().bottom-g.getBoundingClientRect().bottom);
  const H=(window.visualViewport?visualViewport.height:innerHeight)-top-below-parseFloat(getComputedStyle(g).paddingTop)-10;
  let best=null;
  for(let c=2;c<=6;c++){
    const rows=Math.ceil(n/c),w=Math.floor(Math.min((W-(c-1)*FIT.gx)/c,((H-(rows-1)*FIT.gy)/rows-ex)/ar,W*.34));
    if(!best||w>best.w)best={w,c,rows};
  }
  if(best.w<FIT.min){best.w=FIT.min;best.c=Math.max(2,Math.min(6,Math.floor((W+FIT.gx)/(FIT.min+FIT.gx))))}
  g.style.setProperty('--cw',best.w+'px');g.style.setProperty('--cols',best.c);
  /* a tall screen (an iPhone Pro Max, most of all as an installed app) has height to spare once the width limits the
     cards: spread the rows into it rather than leave it all empty at the bottom */
  const spare=H-best.rows*(best.w*ar+ex)-(best.rows-1)*FIT.gy;
  g.style.rowGap=Math.round(Math.max(FIT.gy,Math.min(FIT.gyMax,FIT.gy+spare/best.rows)))+'px';
}
addEventListener('resize',()=>{if(fitGrid.w!==innerWidth){fitGrid.w=innerWidth;fitGrid()}});
function renderReveal(restore){
  const E=st.pack,n=E.length,
    cols=n===8?4:n%5===0?5:n%6===0||n>10?6:5;   /* full rows where possible: 8 cards = 2 rows of 4, 15 = 3 rows of 5, 11 or 12 = rows of 6 */
  const all=E.every(e=>e.up),stk=!all&&stackOn();   /* stack.js: one card at a time */
  stage.innerHTML=html`
    ${E.god?godBanner():''}
    <div class="grid${cols===6?' six':''}${E.god?' godpack':''}${stk?' stack':''}" style="--cols:${cols}">${E.map((e,i)=>slotHTML(e,i,restore))}</div>
    ${all?'':stk?stackHTML(E):html`
      <p class="hint swipetip" id="swipetip">Tip: <span class="tm">hold and drag</span><span class="tt">swipe</span> across the cards to flip them</p>`}
    <div class="actions"><button class="btn primary" data-act="another">Open another</button><button class="btn" data-act="open10">Open 10</button></div>
    <div id="summary"></div>`;
  hydrate(stage);$$('.slot',stage).forEach(bindTilt);
  if(stk)stackStart(restore);else{fitGrid();bindSwipe($('.grid',stage))}
  emit('reveal:drawn',E,restore);   /* the rare tell marks its cards */
  if(all)renderSummary(true);
}
/* mode: false = a click, true = Reveal all, 'swipe' = drag-to-flip (shorter suspense that doesn't block the drag, throttled sound) */
async function flipSlot(s,e,mode){
  if(!s||s.dataset.state!=='down')return;s.dataset.state='busy';
  const t=e.t,sw=mode==='swipe',roll=mode==='roll';   /* roll: turned by hand on the pile (stack.js), so no pause */
  const pause=roll?0:(sw?SUSPENSE.swipe:mode?SUSPENSE.all:SUSPENSE.click)[t];
  if(pause&&!reduced){s.classList.add('charging');S.charge(t,pause);emit('card:charging',s,e,pause);
    await Promise.race([wait(pause),new Promise(r=>{s._skip=r})]);s._skip=null;s.classList.remove('charging')}
  if(!s.isConnected)return;
  s.classList.add('flipped');sw?S.flipT():S.flip();await wait(260);
  e.up=true;if(!s.isConnected)return;   /* re-rendered meanwhile: the new view already shows it face-up */
  s.classList.add('up');s.dataset.state='up';s.setAttribute('aria-label',pullText(e));
  if(t>=3){const r=$('.inner',s).getBoundingClientRect();FX.burst(r.left+r.width/2,r.top+r.height/2,t);sw?S.chimeQ(t):S.chime(t)}
  if(t>=6){shake();S.boom()}
  emit('card:revealed',s,e,sw?'swipe':mode&&!roll?'all':'click');
  if(st.pack&&st.pack.every(x=>x.up)){const tip=$('#swipetip');if(tip)tip.remove();renderSummary(false)}
}
/* Hold-and-drag to flip (single pack). Left mouse button or pen held on the grid: once the pointer has moved 6 px, every
   face-down card under it flips, turning in the drag direction. No pointer capture (it would stop hit-testing the other
   cards); each frame the path since the last point is sampled every 16 px, so a quick sweep can't skip a card. The click
   that ends a drag is swallowed so zoom doesn't open. Touch (owner, 2026-12-03): a swipe starts only from a face-down
   card, which has touch-action:none, so the page still scrolls from face-up cards and the gaps; a tap still flips one. */
const SW={on:false,drag:false,touch:false,x:0,y:0,lx:0,ly:0,cx:0,cy:0,flips:0,raf:0,trail:0,suppress:false};
function bindSwipe(g){
  if(!g)return;
  g.addEventListener('dragstart',e=>e.preventDefault());
  g.addEventListener('pointerdown',e=>{
    const touch=e.pointerType==='touch';
    if(touch?!(e.isPrimary&&e.target.closest('.slot[data-state=down]')):!(e.pointerType==='mouse'&&e.button===0)&&e.pointerType!=='pen')return;
    Object.assign(SW,{on:true,drag:false,touch,suppress:false,x:e.clientX,y:e.clientY,cx:e.clientX,cy:e.clientY,flips:0,trail:0});S.init();
  });
}
function swipeAt(x,y,dir){
  const el=document.elementFromPoint(x,y),s=el&&el.closest('.slot');
  if(!s||s.dataset.state!=='down'||!st.pack||!stage.contains(s))return;
  s.classList.remove('fl','fu','fd');if(dir!=='r')s.classList.add('f'+dir);
  SW.flips++;flipSlot(s,st.pack[+s.dataset.i],'swipe');
}
function swipeStep(){
  SW.raf=0;if(!SW.on)return;let first=false;
  if(!SW.drag){if(Math.hypot(SW.cx-SW.x,SW.cy-SW.y)<=6)return;   /* a drag starts after 6 px; the press point counts too */
    SW.drag=first=true;SW.lx=SW.x;SW.ly=SW.y;document.body.classList.add('swiping')}
  const dx=SW.cx-SW.lx,dy=SW.cy-SW.ly,d=Math.hypot(dx,dy);if(d<1)return;
  const dir=Math.abs(dx)>=Math.abs(dy)?(dx<0?'l':'r'):(dy<0?'u':'d'),n=Math.ceil(d/16);
  for(let i=first?0:1;i<=n;i++){const px=SW.lx+dx*i/n,py=SW.ly+dy*i/n;swipeAt(px,py,dir);
    if(i&&(SW.trail+=d/n)>28&&!reduced){SW.trail=0;FX.burst(px,py,3,.08)}}   /* a faint sparkle trail */
  SW.lx=SW.cx;SW.ly=SW.cy;
}
function swipeEnd(){if(!SW.on)return;if(SW.raf){cancelAnimationFrame(SW.raf);swipeStep()}SW.on=false;document.body.classList.remove('swiping');
  if(SW.drag||SW.flips){SW.suppress=true;setTimeout(()=>SW.suppress=false,SW.touch?400:0)}}   /* a touch's click can come late */
document.addEventListener('pointermove',e=>{
  if(!SW.on)return;
  if(!e.buttons)return swipeEnd();
  SW.cx=e.clientX;
  SW.cy=e.clientY;
  if(!SW.raf)SW.raf=requestAnimationFrame(swipeStep)
});
document.addEventListener('pointerup',swipeEnd);document.addEventListener('pointercancel',swipeEnd);
document.addEventListener('click',e=>{if(SW.suppress&&!e.target.closest('.hap')){SW.suppress=false;e.stopImmediatePropagation();e.preventDefault()}},true);
/* Flips every face-down card in turn. No button since the owner removed Reveal all (2026-12-03): the tests use it via window.__bps. */
async function revealAll(){
  if(st.revealing)return;st.revealing=true;const id=st.packId;S.init();
  for(const s of $$('.slot',stage)){
    if(id!==st.packId||st.tab!=='open')break;
    if(s.dataset.state!=='down')continue;
    await flipSlot(s,st.pack[+s.dataset.i],true);
    await wait(110)
  }
  st.revealing=false;
}
function renderSummary(quiet){
  const box=$('#summary');if(!box||box.dataset.done)return;box.dataset.done=1;
  const E=st.pack,n=E.filter(e=>e.isNew).length,best=E[E.length-1];
  box.innerHTML=html`
    <div class="sum"${quiet?raw(' style="animation:none"'):''}>
      <div><h3>Pack summary</h3>
        <p><b>${n}</b> new card${n===1?'':'s'} · best pull:
          <b class="t${best.t}" style="color:var(--tc)">${best.c.name}</b> (${best.c.rarity}${best.foil&&best.t<4?', foil':''})</p>
      </div>
      <div class="thumbs">${E.map(e=>html`
        <div class="th t${e.t}${e.chase?' chasehit':''}" data-k="${e.c.k}" data-foil="${e.foil?1:''}" title="${e.c.name}">
          <div class="tf">${face(e.c,'thumb')}</div>${e.isNew?html`<span class="newb">NEW</span>`:''}
        </div>`)}
      </div>
    </div>`;
  hydrate(box);
  emit('pack:done',E,quiet);
}
act({
  open(){openPack()},
  another(){st.mode='pack';st.pack=null;st.bulk=null;st.packId++;st.busy=0;renderStage();dropPack()},
});
panel('pack:above',{order:10,html:rarityNotice});
