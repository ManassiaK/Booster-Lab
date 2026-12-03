/* Brand-new sets can be published before their rarities: those cards count as Common, so packs feel wrong. */
function rarityNotice(set){
  const n=set.cards.filter(c=>c.nr).length;if(!n||n<set.cards.length*.1)return'';
  return`<p class="notice">${n} of ${set.cards.length} cards in this set have no rarity data yet (the source hasn't published it), so they count as Common and packs won't have the usual hits. An older set will feel more like the real thing.</p>`;
}
function record(entries,later,type=packType(st.set)){   /* later: the caller saves once (Open 10 records 10 packs, then saves) */
  const sk=setKey(st.set),ss=STATS.sets[sk]||(STATS.sets[sk]={packs:0,cards:0,tiers:{},name:st.set.name,game:st.set.game});
  for(const e of entries){const ck=e.c.sk||sk,col=COL[ck]||(COL[ck]={});e.isNew=!col[e.c.k];col[e.c.k]=(col[e.c.k]||0)+1;ss.tiers[e.t]=(ss.tiers[e.t]||0)+1}   /* a chaos card counts in its own set */
  ss.packs++;ss.cards+=entries.length;STATS.packs++;STATS.cards+=entries.length;if(entries.god){STATS.god=(STATS.god||0)+1;ss.god=(ss.god||0)+1}
  if(type.pick){const pt=ss.pt||(ss.pt={});pt[type.id]=(pt[type.id]||0)+1}   /* picked pack types per set, for expectedMix */
  chaseCount(entries);
  const pc=priceC(st.set.game,sk,type),d=STATS.dry||(STATS.dry={packs:0,cents:0});ss.cents=(ss.cents||0)+pc;STATS.cents=(STATS.cents||0)+pc;if(prefs.wallet){prefs.wallet.bal=Math.max(0,prefs.wallet.bal-pc);savePrefs()}
  if(entries.some(e=>e.t>=6))STATS.dry={packs:0,cents:0};else{d.packs++;d.cents+=pc}
  /* fun-facts tracking (v2 QOL): per set (so Reset this set stays consistent) and per day */
  const today=localDate(),days=STATS.days||(STATS.days={});days[today]=(days[today]||0)+1;
  ss.trk=(ss.trk||0)+1;ss.trkCards=(ss.trkCards||0)+entries.length;ss.newC=(ss.newC||0)+entries.filter(e=>e.isNew).length;ss.foils=(ss.foils||0)+entries.filter(e=>e.foil).length;
  STATS.longest=Math.max(STATS.longest||0,(STATS.dry||{}).packs||0);
  const sc=entries.reduce((a,e)=>a+(e.t>=4?2**(e.t-3):0),0);   /* best pack: Epic 2, Ultra 4, Secret 8 points */
  if(sc&&(!STATS.bestPack||sc>STATS.bestPack.score))STATS.bestPack={score:sc,tiers:entries.filter(e=>e.t>=4).map(e=>e.t).sort((a,b)=>b-a),set:st.set.name,sk,date:today};
  const best=entries[entries.length-1];
  if(best&&(!STATS.best||best.t>STATS.best.t))STATS.best={t:best.t,name:best.c.name,rarity:best.c.rarity,set:best.c.sn||st.set.name,sk,k:best.c.k,img:best.c.img||'',imgL:best.c.imgL||'',orig:!!best.c.el};
  if(!later)save();
}
/* The tear, in phases (each one tells the sound engine): pinch 120 ms, rip 450 ms (a bright jagged line runs left to
   right while the strip lifts and curls off), peek 150 ms (card tops slide up), drop, then the deal. */
const TEAR=[['pinch',0],['rip',120],['peek',570],['drop',720]],TEAR_END=1020;
function tearPack(pack,delay,sound){
  pack.classList.add('torn');
  for(const[name,t]of TEAR)setTimeout(()=>{if(!pack.isConnected)return;pack.classList.add(name);if(sound)S.tearStage(name,sound===true?1:sound)},delay+t);
}
function openPack(){
  if(st.busy||!st.set||!canPay(1))return;S.init();
  const T=packType(st.set),E=buildPack(st.set,T);if(!E.length)return;record(E,false,T);st.pack=E;st.packId++;st.artN++;
  IMG.prefetch(E.map(e=>e.c.img).filter(Boolean));
  const pack=$('#pack'),anim=pack&&!reduced,id=st.packId;st.busy=id;
  if(anim){tearPack(pack,0,true);setTimeout(()=>{if(id===st.packId)flash(E.god)},760)}
  else S.tear();
  setTimeout(()=>{if(st.busy===id)st.busy=0;if(id!==st.packId||st.pack!==E)return;   /* something else started meanwhile */
    st.mode='reveal';if(st.tab==='open'){renderReveal(false);S.slide();if(E.god)godFanfare()}},anim?TEAR_END:60);
}
function slotHTML(e,i,restore){
  const up=e.up?' flipped up':'',ch=e.chase&&e.up?' chasehit':'';
  return `<div class="slot t${e.t}${up}${ch}${restore?' nodeal':''}" data-i="${i}" data-state="${e.up?'up':'down'}" style="--i:${i}" tabindex="0" role="button" aria-label="${e.up?esc(e.c.name):'Face-down card '+(i+1)}">${e.isNew?'<span class="newb">NEW</span>':''}<div class="tilt"><div class="inner"><div class="back"></div><div class="front">${face(e.c,'grid')}${e.foil?'<div class="holo"></div>':''}</div></div></div><div class="tag">${esc(e.c.rarity)}${e.foil&&e.t<4?' · Foil':''}</div></div>`;
}
function renderReveal(restore){
  const E=st.pack,n=E.length,cols=n%5===0?5:n%6===0||n>10?6:5;   /* full rows where possible: 15 cards = 3 rows of 5, 11 or 12 = rows of 6 */
  const all=E.every(e=>e.up);
  stage.innerHTML=`${E.god?godBanner():''}<div class="grid${cols===6?' six':''}${E.god?' godpack':''}" style="--cols:${cols}">${E.map((e,i)=>slotHTML(e,i,restore)).join('')}</div>${all?'':'<p class="hint swipetip" id="swipetip">Tip: <span class="tm">hold and drag</span><span class="tt">swipe</span> across the cards to flip them</p>'}<div class="actions"><button class="btn primary" data-act="another">Open another</button><button class="btn" data-act="open10">Open 10</button></div><div id="summary"></div>`;
  hydrate(stage);$$('.slot',stage).forEach(bindTilt);bindSwipe($('.grid',stage));
  if(all)renderSummary(true);
}
/* mode: false = a click, true = Reveal all, 'swipe' = drag-to-flip (shorter suspense that doesn't block the drag, throttled sound) */
async function flipSlot(s,e,mode){
  if(!s||s.dataset.state!=='down')return;s.dataset.state='busy';
  const t=e.t,sw=mode==='swipe',pause=sw?[0,0,0,0,0,450,700][t]:mode?(t>=5?450:0):[0,0,0,0,350,800,1300][t];
  if(pause&&!reduced){s.classList.add('charging');S.charge(t,pause);await wait(pause);s.classList.remove('charging')}
  if(!s.isConnected)return;
  s.classList.add('flipped');sw?S.flipT():S.flip();await wait(260);
  e.up=true;if(!s.isConnected)return;   /* re-rendered meanwhile: the new view already shows it face-up */
  s.classList.add('up');s.dataset.state='up';s.setAttribute('aria-label',pullText(e));if(!sw)say(pullText(e));
  if(t>=3){const r=$('.inner',s).getBoundingClientRect();FX.burst(r.left+r.width/2,r.top+r.height/2,t);sw?S.chimeQ(t):S.chime(t)}
  if(t>=6){shake();S.boom()}
  if(e.chase)chaseHit(s,e);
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
document.addEventListener('pointermove',e=>{if(!SW.on)return;if(!e.buttons)return swipeEnd();SW.cx=e.clientX;SW.cy=e.clientY;if(!SW.raf)SW.raf=requestAnimationFrame(swipeStep)});
document.addEventListener('pointerup',swipeEnd);document.addEventListener('pointercancel',swipeEnd);
document.addEventListener('click',e=>{if(SW.suppress){SW.suppress=false;e.stopImmediatePropagation();e.preventDefault()}},true);
/* Flips every face-down card in turn. No button since the owner removed Reveal all (2026-12-03): the tests use it via window.__bps. */
async function revealAll(){
  if(st.revealing)return;st.revealing=true;const id=st.packId;S.init();
  for(const s of $$('.slot',stage)){if(id!==st.packId||st.tab!=='open')break;if(s.dataset.state!=='down')continue;await flipSlot(s,st.pack[+s.dataset.i],true);await wait(110)}
  st.revealing=false;
}
function renderSummary(quiet){
  const box=$('#summary');if(!box||box.dataset.done)return;box.dataset.done=1;
  const E=st.pack,n=E.filter(e=>e.isNew).length,best=E[E.length-1];
  if(!quiet)say(`Pack done: ${n} new. Best pull: ${pullText(best)}`);
  box.innerHTML=`<div class="sum"${quiet?' style="animation:none"':''}><div><h3>Pack summary</h3><p><b>${n}</b> new card${n===1?'':'s'} · best pull: <b class="t${best.t}" style="color:var(--tc)">${esc(best.c.name)}</b> (${esc(best.c.rarity)}${best.foil&&best.t<4?', foil':''})</p></div><div class="thumbs">${E.map(e=>`<div class="th t${e.t}${e.chase?' chasehit':''}" data-k="${esc(e.c.k)}" data-foil="${e.foil?1:''}" title="${esc(e.c.name)}"><div class="tf">${face(e.c,'thumb')}</div>${e.isNew?'<span class="newb">NEW</span>':''}</div>`).join('')}</div></div>`;
  hydrate(box);
}
