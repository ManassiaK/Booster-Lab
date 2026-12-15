/* Open 10 reveals pack by pack at o10() speed (normal / fast / turbo). Nothing is spoiled until the end: face-down
   minis have no title and can't be zoomed (data-kq becomes data-k when they turn), the bar only shows a live tally, and
   the best pull appears in the finale. Skip (or Space), leaving the tab or hiding the window finish it at once. */
const bestOf=all=>all.reduce((a,b)=>(b.t>a.t||(b.t===a.t&&b.foil&&!a.foil))?b:a);
const tallyChips=c=>html`${[6,5,4,3,2,1].filter(t=>c[t]).map(t=>html`<span class="chip t${t}">${TIERS[t]} ×${c[t]}</span>`)}`;
const rowSum=E=>{
  const b=Math.max(...E.map(e=>e.t)),n=E.filter(e=>e.isNew).length;
  return html`<span class="rsum t${b}">${n} new · best: <b>${TIERS[b]}</b></span>`;
};
/* What kind of bulk opening is on screen (st.kind): Open 10, or a feature's own (box.js) with the same fields: its
   titles while opening and when done, its "again" button, whether it has the tear scene, and its own speed (speed: set
   for a kind that doesn't use the Open 10 speed; the bar's buttons change it). */
const OPEN10={busy:n=>'Opening '+n+' packs…',done:n=>n+' packs opened',rip:true,
  again:()=>html`<button class="btn primary" data-act="open10">Open 10 more</button>`};
function open10(){
  if(!st.set||!allowed('pack:canOpen',10))return;S.init();const P=[];
  const T=packType(st.set);for(let i=0;i<10;i++){const E=buildPack(st.set,T);record(E,true,T);P.push(E)}save();
  startBulk(P,OPEN10);
}
/* show packs already drawn and recorded, pack by pack */
function startBulk(P,kind){
  st.kind=kind;
  st.bulk=P;st.mode='bulk';st.packId++;st.busy=0;st.pack=null;st.bulkDone=false;st.bulkReady=false;st.bulkWait=0;
  const instant=!O10[o10()];   /* no such speed (not offered since Turbo replaced Instant) */
  if(st.tab!=='open'){st.tab='open';$$('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.tab==='open'))}
  const id=st.packId;st.artN++;scrollTo({top:0});
  IMG.prefetch(P.flat().map(e=>e.c.img).filter(Boolean));   /* all of them, in reveal order */
  if(!reduced&&!instant&&kind.rip)return rip10(id,P.length);
  renderBulk(false);S.tear();flash();setTimeout(()=>S.slide(),250);
  if(instant)finishBulk(id);else setTimeout(()=>runBulk(id),650);   /* Instant: face-down until the images are in, then all at once */
}
/* The bulk tear: every pack floats in (each with its own pack art and tear line), they tear one after another, and the
   scene fades into the pack-by-pack reveal. Open 10 has 10 packs in rows of 5; a box (12, 24 or 36) fits them all on
   screen (fitR10), with the float-in and the tearing squeezed so the scene lasts about as long. Click skips the
   tearing; Space or Skip jumps to the summary as usual. Reduced motion goes straight to the cards. */
function rip10(id,n=10){
  const set=st.set,base=hash(setKey(set))+id*31,pk=i=>packHTML(set,featured(set,st.artN+i),base+i,false);st.rip10=id;st.rip10At=performance.now();
  const first=Math.min(n,5);
  const step=n<=10?R10.step:Math.min(R10.step,R10.spread/(n-1)),late=Math.max(0,(n-1)*step-9*R10.step);
  const fl=Math.min(35,400/n).toFixed(1)+'ms';
  /* Only the first row is built in the click's frame: laying out all ten at once stuttered on slower phones (~0.5 s at
     a 4x CPU slowdown). The rest come a few at a time on the next frames; they float in one after another, so the wait
     doesn't show. */
  stage.innerHTML=html`
    <div class="rip10" data-act="skiprip" title="Click to skip the tearing">
      <div class="bulkbar"><div><h2>Tearing ${n} packs…</h2>
        <p><span class="tm">Click to skip to the cards · Space skips to the summary</span><span class="tt">Tap to skip to the cards</span></p></div>
        <div class="bbctl"><button class="btn" data-act="skip10" title="Skip (Space)">Skip</button></div></div>
      <div class="r10grid${n>10?' many':''}" style="--fl:${fl}">
        ${Array.from({length:n},(_,i)=>html`<div class="r10" style="--i:${i}">${i<first?pk(i):''}</div>`)}</div>
    </div>`;
  hydratePack(stage);if(n>10)fitR10($('.r10grid',stage),n);
  let next=first;
  const more=()=>{if(st.rip10!==id)return;const W=$$('.r10grid .r10',stage);
    for(const e=Math.min(n,next+8);next<e;next++){W[next].innerHTML=pk(next);hydratePack(W[next])}
    if(next<n)requestAnimationFrame(more)};
  requestAnimationFrame(()=>requestAnimationFrame(more));
  /* about 3 of them make the sound, quieter */
  const loud=Math.ceil(n/3)+(n>10?1:0)||1;
  setTimeout(()=>{
    if(st.rip10===id)$$('.r10grid .pack',stage).forEach((p,i)=>tearPack(p,i*step,i%loud===0&&.55))
  },R10.start);
  setTimeout(()=>{if(st.rip10===id)flash()},R10.flash+late);
  setTimeout(()=>endRip10(id),R10.end+late);
}
/* lay out n packs as big as they can be with every one on screen: try each column count; among those within 10% of
   the biggest pack, keep the one with the fewest gaps in its last row (36 as 6x6, not 8+8+8+8+4) */
function fitR10(g,n){
  const R=R10.fit,r=g.getBoundingClientRect(),W=r.width,H=innerHeight-r.top-R.pad;
  const p=$('.pack',g),ar=p?p.offsetHeight/p.offsetWidth:1.8,ex=p?p.parentElement.offsetHeight-p.offsetHeight:12;   /* the crimps */
  const L=Array.from({length:n},(_,i)=>{const c=i+1,rows=Math.ceil(n/c);
    return{c,gap:rows*c-n,w:Math.min(R.max,(W-R.gx*(c-1))/c,((H-R.gy*(rows-1))/rows-ex)/ar)}});
  const top=Math.max(...L.map(x=>x.w)),best=L.filter(x=>x.w>=top*.9).sort((a,b)=>a.gap-b.gap||b.w-a.w)[0];
  g.style.gridTemplateColumns=`repeat(${best.c},${Math.max(R.min,Math.floor(best.w))}px)`;
}
function endRip10(id){
  if(!id||st.rip10!==id)return;st.rip10=0;
  if(id!==st.packId||st.mode!=='bulk'||st.bulkDone||st.tab!=='open')return;
  renderBulk(false);stage.classList.add('fadein');setTimeout(()=>stage.classList.toggle('fadein',false),450);
  S.slide();setTimeout(()=>runBulk(id),650);
}
function renderBulk(restore){
  st.rip10=0;   /* any render of the reveal ends the tearing scene */
  if(restore)st.bulkDone=true;   /* re-rendered (e.g. back from another tab) mid-reveal: show it finished */
  const P=st.bulk,K=st.kind||OPEN10,done=st.bulkDone,all=P.flat(),nNew=all.filter(e=>e.isNew).length,counts={},best=bestOf(all);
  all.forEach(e=>counts[e.t]=(counts[e.t]||0)+1);
  const sp=o10(),speeds=html`
    <div class="seg" role="group" aria-label="Reveal speed for Open 10">${Object.keys(O10).map(v=>html`
      <button class="${sp===v?'on':''}" data-act="o10speed" data-val="${v}">${v[0].toUpperCase()+v.slice(1)}</button>`)}
    </div>`;
  /* top 3 distinct cards (by rarity, then foil); face-down when the finale will turn them (st.podAnim), face-up on restore */
  const anim=done&&st.podAnim===st.packId&&!reduced,seen=new Set();
  const top=[...all].sort((a,b)=>b.t-a.t||(b.foil?1:0)-(a.foil?1:0)).filter(e=>!seen.has(e.c.k)&&seen.add(e.c.k)).slice(0,3);
  st.podAnim=0;
  const kAttr=(on,k)=>raw(`${on?'data-k':'data-kq'}="${esc(k)}"`);   /* face-down cards hide their key until they turn */
  const pc=(e,r)=>e?html`
    <div class="pc p${r} t${e.t}${anim?'':' up'}${r===1?' bestcard':''}" data-rank="${r}" ${kAttr(!anim,e.c.k)} data-foil="${e.foil?1:''}">
      <div class="inner"><div class="back"></div><div class="front">${face(e.c,'grid')}${foilHTML(e.c,e.foil,e.t)}</div></div>
      <div class="pl"><b class="t${e.t}" style="color:var(--tc)">${e.c.rarity}${e.foil&&e.t<4?' · Foil':''}</b><span>${e.c.name}</span></div>
      ${r===1?html`<span class="crown">Best pull</span>`:''}
    </div>`:'';
  const gods=P.filter(E=>E.god).length;
  const head=done?html`
    <div class="bulkhead"><div class="podium">${pc(top[1],2)}${pc(top[0],1)}${pc(top[2],3)}</div>
      <div><h2>${K.done(P.length)}</h2>
        <p>${all.length} cards · <b>${nNew}</b> new · best pull:
          <b class="t${best.t}" style="color:var(--tc)">${best.c.name}</b> (${best.c.rarity})</p>
        <div class="chips">${gods?html`<span class="chip godchip">God pack${gods>1?' ×'+gods:''}</span>`:''}${tallyChips(counts)}</div>${panels('bulk:head',P)}
      </div>
    </div>${panels('bulk:summary',P,K)}`:html`
    <div class="bulkbar"><div><h2>${K.busy(P.length)}</h2><p id="bprog">Pack 1 of ${P.length}</p><div class="chips" id="btally"></div></div>
      <div class="bbctl">${speeds}<button class="btn" data-act="skip10" title="Skip (Space)">Skip</button></div></div>`;
  const mini=e=>html`
    <div class="mini t${e.t}${done&&e.chase?' chasehit':''}" ${kAttr(done,e.c.k)} data-foil="${e.foil?1:''}"
        ${done?html`title="${e.c.name} · ${e.c.rarity}"`:''}>
      <div class="inner"><div class="back"></div><div class="front">${face(e.c,'thumb')}${foilHTML(e.c,e.foil,e.t)}</div></div>
      ${e.isNew?html`<span class="newb">NEW</span>`:''}
    </div>`;
  const row=(E,pi)=>html`
    <div class="brow${done&&E.god?' god':''}">
      <div class="bhd"><span class="bn">Pack ${pi+1}${E.god?html`<span class="godtag">God pack</span>`:''}</span>
        ${done?rowSum(E):html`<span class="rsum"></span>`}</div>
      <div class="minis" style="--n:${E.length};--mc:${Math.ceil(E.length/2)}">${E.map(mini)}</div>
    </div>`;
  stage.innerHTML=html`
    ${head}
    <div class="brows ${done?'static':'live'}">${P.map(row)}</div>
    <div class="actions">
      ${K.again()}<button class="btn" data-act="another">Back to single packs</button>${done?speeds:''}
    </div>`;
  hydrate(stage);
}
async function runBulk(id){
  const live=()=>id===st.packId&&st.mode==='bulk'&&!st.bulkDone&&st.bulkWait!==id&&st.tab==='open',P=st.bulk,rows=$$('.brow',stage),tally={};let nNew=0;
  const prog=pi=>{const p=$('#bprog');if(p)p.textContent=`Pack ${pi+1} of ${P.length}${nNew?` · ${nNew} new`:''}`};
  for(let pi=0;pi<P.length;pi++){
    if(!live())return;
    const row=rows[pi],ms=$$('.mini',row);row.classList.add('cur');prog(pi);
    emit('bulk:row',row,P[pi],pi);
    {const sp=O10[o10()];if(sp&&sp.quick)S.riffle(P[pi].length*sp.card/1000)}   /* Turbo: a riffle under the pack */
    row.scrollIntoView({behavior:reduced?'auto':'smooth',block:'nearest'});
    for(let ci=0;ci<P[pi].length;ci++){
      const sp=O10[o10()];if(!sp)return finishBulk(id);if(!live())return;
      const e=P[pi][ci],m=ms[ci],pause=sp.pause[e.t]||0;
      if(pause&&!reduced){m.classList.add('charging');S.charge(e.t,pause);await wait(pause);m.classList.remove('charging');if(!live())return}
      m.classList.add('up');m.dataset.k=m.dataset.kq;m.title=e.c.name+' · '+e.c.rarity;sp.quick?S.flick():S.tick();
      tally[e.t]=(tally[e.t]||0)+1;if(e.isNew)nNew++;const tl=$('#btally');if(tl)tl.innerHTML=tallyChips(tally);prog(pi);
      if(e.t>=3){const r=m.getBoundingClientRect();FX.burst(r.left+r.width/2,r.top+r.height/2,e.t,e.t>=6?.5:.3);sp.quick?S.chimeT(e.t):S.chimeQ(e.t)}
      if(e.t>=6){shake();S.boom()}
      emit('card:revealed',m,e,'bulk');
      await wait(sp.card);
    }
    row.classList.remove('cur');row.classList.add('done');const rs=$('.rsum',row);if(rs)rs.outerHTML=rowSum(P[pi]);
    emit('bulk:rowDone',row,P[pi],pi);
    if(pi<P.length-1)await wait((O10[o10()]||{gap:0}).gap);
  }
  if(live())finishBulk(id);
}
/* Skip and Space show every card at once, so first wait (up to 10 s) until all their images are downloaded and
   decoded; the bar counts them. Cached images make this near-instant. Images go through IMG, so its pacing still applies. */
async function bulkImgs(id){
  const urls=[...new Set(st.bulk.flat().map(e=>e.c.img).filter(Boolean))];if(!urls.length)return;
  let n=0;const show=()=>{const p=$('#bprog');if(p&&id===st.packId)p.textContent=`Getting your cards ready… ${n} of ${urls.length} images`};show();
  const one=async u=>{const src=await IMG.src(u);if(src){const im=new Image();im.src=src;try{await im.decode()}catch{}}n++;show()};
  await Promise.race([Promise.all(urls.map(one)),wait(10000)]);
}
function finishBulk(id,quiet){
  if(id!==st.packId||st.mode!=='bulk'||st.bulkDone||(st.bulkWait===id&&!quiet))return;
  if(!quiet&&st.tab==='open'&&!st.bulkReady){
    st.bulkWait=id;
    if(st.rip10===id)renderBulk(false);   /* skipped mid-tear: the face-down rows, so the image count shows */
    bulkImgs(id).then(()=>{
      if(st.bulkWait!==id)return;
      st.bulkWait=0;
      st.bulkReady=true;
      finishBulk(id)
    });
    return
  }
  st.bulkWait=0;st.bulkDone=true;
  if(st.tab!=='open')return;
  if(!quiet&&!reduced)st.podAnim=id;   /* the podium renders face-down; bulkFinale turns it */
  renderBulk(true);if(quiet)return;
  scrollTo({top:0,behavior:reduced?'auto':'smooth'});bulkFinale(id);
  emit('bulk:done',st.bulk,id);
}
/* The finale: the podium turns #3, #2, then the best card after a short charge, each with sparks and a chime by rarity
   (Secret: shake + boom). Reduced motion renders it face-up, so only the best card's burst plays. */
function bulkFinale(id){
  const ok=()=>id===st.packId&&st.tab==='open'&&st.mode==='bulk'&&st.bulkDone,pc=r=>$(`.pc[data-rank="${r}"]`,stage),tier=p=>+p.className.match(/\bt(\d)/)[1];
  const fx=(p,big)=>{
    if(!p.isConnected)return;
    const t=tier(p),r=p.querySelector('.inner').getBoundingClientRect();
    if(t>=3){
      FX.burst(r.left+r.width/2,r.top+r.height/2,t,big?1:.35);
      big?S.chime(t):S.chimeQ(t)
    }if(big&&t>=6){
      shake();
      S.boom()
    }
  };
  const turn=(r,big)=>{
    const p=pc(r);
    if(!ok()||!p||p.classList.contains('up'))return;
    p.classList.remove('charging');
    p.classList.add('up');
    p.dataset.k=p.dataset.kq;
    delete p.dataset.kq;
    S.flip(big?1:.7);
    setTimeout(()=>ok()&&fx(p,big),220)
  };
  const b=pc(1);if(!b)return;
  if(b.classList.contains('up')){setTimeout(()=>ok()&&fx(b,1),300);return}
  setTimeout(()=>turn(3),450);setTimeout(()=>turn(2),900);
  const t=tier(b),hold=t>=3?650:250;
  setTimeout(()=>{
    const b=pc(1);
    if(!ok()||!b||b.classList.contains('up'))return;
    if(t>=3){
      b.classList.add('charging');
      S.charge(t,hold)
    }setTimeout(()=>turn(1,1),hold)
  },1450);
}
act({
  open10,
  skip10(){finishBulk(st.packId)},
  skiprip(){if(performance.now()-(st.rip10At||0)>400)endRip10(st.rip10)},   /* not the 2nd click of the double-click that started it */
  o10speed(b){   /* this visit only: the next visit starts at the Settings speed again */
    if(st.kind&&st.kind.speed)st.kind.speed=b.dataset.val;else st.o10=b.dataset.val;
    speedButtons();
    if(!O10[o10()])finishBulk(st.packId)
  },
});
/* The speed: prefs.o10d is the default (Settings, saved; Normal if unset). The buttons on the Open 10 bar set st.o10 for
   this visit only. The old saved prefs.o10 (set by those buttons) is dropped: the owner wants Normal by default. A saved
   Instant (gone since 2026-12-03) becomes Turbo. */
const o10=()=>st.kind&&st.kind.speed||st.o10||prefs.o10d||'normal';
const speedButtons=()=>$$('[data-act=o10speed]').forEach(x=>x.classList.toggle('on',x.dataset.val===o10()));
savedPref('o10',()=>undefined);
savedPref('o10d',v=>v==='instant'?'turbo':Object.keys(O10).includes(v)?v:undefined);
panel('settings',{order:20,html:()=>setRow('Open 10 speed',
  selectHTML('data-o10','Open 10 speed',Object.keys(O10).map(v=>[v,v[0].toUpperCase()+v.slice(1)]),prefs.o10d||'normal'),
  'Where Open 10 starts each visit. Turbo is twice as fast as Fast; Skip (or Space) shows everything at once')});
onInput('[data-o10]',i=>{prefs.o10d=i.value;st.o10=0;savePrefs();speedButtons()});
achievement({g:'Fun',id:'open10',icon:'🔟',name:'Ten at once',desc:'Finish an Open 10.',test:X=>!!X.bulk});
