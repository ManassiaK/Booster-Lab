/* Open 10 reveals pack by pack at prefs.o10 speed (normal / fast / instant). Nothing is spoiled until the end: face-down
   minis have no title and can't be zoomed (data-kq becomes data-k when they turn), the bar only shows a live tally, and
   the best pull appears in the finale. Skip (or Space), Instant, leaving the tab or hiding the window finish it at once. */
const O10={normal:{card:120,gap:350,pause:{4:200,5:400,6:700}},fast:{card:45,gap:120,pause:{5:150,6:300}}};   /* ms; instant = no entry */
const bestOf=all=>all.reduce((a,b)=>(b.t>a.t||(b.t===a.t&&b.foil&&!a.foil))?b:a);
const tallyChips=c=>[6,5,4,3,2,1].filter(t=>c[t]).map(t=>`<span class="chip t${t}">${TIERS[t]} ×${c[t]}</span>`).join('');
const rowSum=E=>{const b=Math.max(...E.map(e=>e.t)),n=E.filter(e=>e.isNew).length;return`<span class="rsum t${b}">${n} new · best: <b>${TIERS[b]}</b></span>`};
function open10(){
  if(!st.set||!canPay(10))return;S.init();const P=[];
  const T=packType(st.set);for(let i=0;i<10;i++){const E=buildPack(st.set,T);record(E,true,T);P.push(E)}save();
  st.bulk=P;st.mode='bulk';st.packId++;st.busy=0;st.pack=null;st.bulkDone=false;st.bulkReady=false;st.bulkWait=0;const instant=!O10[prefs.o10||'normal'];
  if(st.tab!=='open'){st.tab='open';$$('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.tab==='open'))}
  const id=st.packId;st.artN++;scrollTo({top:0});
  IMG.prefetch(P.flat().map(e=>e.c.img).filter(Boolean));   /* all of them, in reveal order */
  if(!reduced&&!instant)return rip10(id);
  renderBulk(false);S.tear();flash();setTimeout(()=>S.slide(),250);
  if(instant)finishBulk(id);else setTimeout(()=>runBulk(id),650);   /* Instant: face-down until the images are in, then all at once */
}
/* The Open 10 tear: all ten packs float in (each with its own pack art and tear line), tear 40 ms apart, and the scene
   fades into the pack-by-pack reveal. Click skips the tearing; Space or Skip jumps to the summary as usual. Instant
   speed and reduced motion go straight to the cards. */
const R10={start:650,step:40,flash:1750,end:1950};
function rip10(id){
  const set=st.set,base=hash(setKey(set))+id*31,pk=i=>packHTML(set,featured(set,st.artN+i),base+i,false);st.rip10=id;st.rip10At=performance.now();
  /* The second row of packs is built two frames later: laying out all ten in the click's frame stuttered on slower
     phones (~0.5 s at a 4x CPU slowdown). They float in 35 ms apart, so the wait doesn't show. */
  stage.innerHTML=`<div class="rip10" data-act="skiprip" title="Click to skip the tearing"><div class="bulkbar"><div><h2>Tearing 10 packs…</h2><p>Click to skip to the cards · Space skips to the summary</p></div><div class="bbctl"><button class="btn" data-act="skip10" title="Skip (Space)">Skip</button></div></div><div class="r10grid">${Array.from({length:10},(_,i)=>`<div class="r10" style="--i:${i}">${i<5?pk(i):''}</div>`).join('')}</div></div>`;
  hydratePack(stage);
  requestAnimationFrame(()=>requestAnimationFrame(()=>{if(st.rip10!==id)return;
    $$('.r10grid .r10',stage).slice(5).forEach((w,j)=>{w.innerHTML=pk(5+j);hydratePack(w)})}));
  setTimeout(()=>{if(st.rip10===id)$$('.r10grid .pack',stage).forEach((p,i)=>tearPack(p,i*R10.step,i%4===0&&.55))},R10.start);   /* 3 of the 10 make the sound, quieter */
  setTimeout(()=>{if(st.rip10===id)flash()},R10.flash);
  setTimeout(()=>endRip10(id),R10.end);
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
  const P=st.bulk,done=st.bulkDone,all=P.flat(),nNew=all.filter(e=>e.isNew).length,counts={},best=bestOf(all);all.forEach(e=>counts[e.t]=(counts[e.t]||0)+1);
  const sp=prefs.o10||'normal',speeds=`<div class="seg" role="group" aria-label="Reveal speed for Open 10">${['normal','fast','instant'].map(v=>`<button class="${sp===v?'on':''}" data-act="o10speed" data-val="${v}">${v[0].toUpperCase()+v.slice(1)}</button>`).join('')}</div>`;
  /* top 3 distinct cards (by rarity, then foil); face-down when the finale will turn them (st.podAnim), face-up on restore */
  const anim=done&&st.podAnim===st.packId&&!reduced,seen=new Set(),top=[...all].sort((a,b)=>b.t-a.t||(b.foil?1:0)-(a.foil?1:0)).filter(e=>!seen.has(e.c.k)&&seen.add(e.c.k)).slice(0,3);st.podAnim=0;
  const pc=(e,r)=>e?`<div class="pc p${r} t${e.t}${anim?'':' up'}${r===1?' bestcard':''}" data-rank="${r}" ${anim?'data-kq':'data-k'}="${esc(e.c.k)}" data-foil="${e.foil?1:''}"><div class="inner"><div class="back"></div><div class="front">${face(e.c,'grid')}${e.foil?'<div class="holo"></div>':''}</div></div><div class="pl"><b class="t${e.t}" style="color:var(--tc)">${esc(e.c.rarity)}${e.foil&&e.t<4?' · Foil':''}</b><span>${esc(e.c.name)}</span></div>${r===1?'<span class="crown">Best pull</span>':''}</div>`:'';
  const head=done?`<div class="bulkhead"><div class="podium">${pc(top[1],2)}${pc(top[0],1)}${pc(top[2],3)}</div><div><h2>10 packs opened</h2><p>${all.length} cards · <b>${nNew}</b> new · best pull: <b class="t${best.t}" style="color:var(--tc)">${esc(best.c.name)}</b> (${esc(best.c.rarity)})</p><div class="chips">${(g=>g?`<span class="chip godchip">God pack${g>1?' ×'+g:''}</span>`:'')(P.filter(E=>E.god).length)}${tallyChips(counts)}</div></div></div>`
    :`<div class="bulkbar"><div><h2>Opening 10 packs…</h2><p id="bprog">Pack 1 of ${P.length}</p><div class="chips" id="btally"></div></div><div class="bbctl">${speeds}<button class="btn" data-act="skip10" title="Skip (Space)">Skip</button></div></div>`;
  stage.innerHTML=`${head}
  <div class="brows ${done?'static':'live'}">${P.map((E,pi)=>`<div class="brow${done&&E.god?' god':''}"><div class="bhd"><span class="bn">Pack ${pi+1}${E.god?'<span class="godtag">God pack</span>':''}</span>${done?rowSum(E):'<span class="rsum"></span>'}</div><div class="minis" style="--n:${E.length};--mc:${Math.ceil(E.length/2)}">${E.map(e=>`<div class="mini t${e.t}${done&&e.chase?' chasehit':''}" ${done?'data-k':'data-kq'}="${esc(e.c.k)}" data-foil="${e.foil?1:''}"${done?` title="${esc(e.c.name)} · ${esc(e.c.rarity)}"`:''}><div class="inner"><div class="back"></div><div class="front">${face(e.c,'thumb')}${e.foil?'<div class="holo"></div>':''}</div></div>${e.isNew?'<span class="newb">NEW</span>':''}</div>`).join('')}</div></div>`).join('')}</div>
  <div class="actions"><button class="btn primary" data-act="open10">Open 10 more</button><button class="btn" data-act="another">Back to single packs</button>${done?speeds:''}</div>`;
  hydrate(stage);
}
async function runBulk(id){
  const live=()=>id===st.packId&&st.mode==='bulk'&&!st.bulkDone&&st.bulkWait!==id&&st.tab==='open',P=st.bulk,rows=$$('.brow',stage),tally={};let nNew=0;
  const prog=pi=>{const p=$('#bprog');if(p)p.textContent=`Pack ${pi+1} of ${P.length}${nNew?` · ${nNew} new`:''}`};
  for(let pi=0;pi<P.length;pi++){
    if(!live())return;
    const row=rows[pi],ms=$$('.mini',row);row.classList.add('cur');prog(pi);
    if(P[pi].god){row.classList.add('god');godFanfare(true)}
    row.scrollIntoView({behavior:reduced?'auto':'smooth',block:'nearest'});
    for(let ci=0;ci<P[pi].length;ci++){
      const sp=O10[prefs.o10||'normal'];if(!sp)return finishBulk(id);if(!live())return;
      const e=P[pi][ci],m=ms[ci],pause=sp.pause[e.t]||0;
      if(pause&&!reduced){m.classList.add('charging');S.charge(e.t,pause);await wait(pause);m.classList.remove('charging');if(!live())return}
      m.classList.add('up');m.dataset.k=m.dataset.kq;m.title=e.c.name+' · '+e.c.rarity;S.tick();
      tally[e.t]=(tally[e.t]||0)+1;if(e.isNew)nNew++;const tl=$('#btally');if(tl)tl.innerHTML=tallyChips(tally);prog(pi);
      if(e.t>=3){const r=m.getBoundingClientRect();FX.burst(r.left+r.width/2,r.top+r.height/2,e.t,e.t>=6?.5:.3);S.chimeQ(e.t)}
      if(e.t>=6){shake();S.boom()}
      if(e.chase)chaseHit(m,e);
      await wait(sp.card);
    }
    row.classList.remove('cur');row.classList.add('done');const rs=$('.rsum',row);if(rs)rs.outerHTML=rowSum(P[pi]);
    say(`Pack ${pi+1}: best ${TIERS[Math.max(...P[pi].map(e=>e.t))]}, ${P[pi].filter(e=>e.isNew).length} new`);
    if(pi<P.length-1)await wait((O10[prefs.o10||'normal']||{gap:0}).gap);
  }
  if(live())finishBulk(id);
}
/* Instant, Skip and Space show every card at once, so first wait (up to 10 s) until all their images are downloaded and
   decoded; the bar counts them. Cached images make this near-instant. Images go through IMG, so its pacing still applies. */
async function bulkImgs(id){
  const urls=[...new Set(st.bulk.flat().map(e=>e.c.img).filter(Boolean))];if(!urls.length)return;
  let n=0;const show=()=>{const p=$('#bprog');if(p&&id===st.packId)p.textContent=`Getting your cards ready… ${n} of ${urls.length} images`};show();
  const one=async u=>{const src=await IMG.src(u);if(src){const im=new Image();im.src=src;try{await im.decode()}catch{}}n++;show()};
  await Promise.race([Promise.all(urls.map(one)),wait(10000)]);
}
function finishBulk(id,quiet){
  if(id!==st.packId||st.mode!=='bulk'||st.bulkDone||(st.bulkWait===id&&!quiet))return;
  if(!quiet&&st.tab==='open'&&!st.bulkReady){st.bulkWait=id;bulkImgs(id).then(()=>{if(st.bulkWait!==id)return;st.bulkWait=0;st.bulkReady=true;finishBulk(id)});return}
  st.bulkWait=0;st.bulkDone=true;
  if(st.tab!=='open')return;
  if(!quiet&&!reduced)st.podAnim=id;   /* the podium renders face-down; bulkFinale turns it */
  renderBulk(true);if(quiet)return;
  {const all=st.bulk.flat(),b=bestOf(all);say(`10 packs opened, ${all.filter(e=>e.isNew).length} new. Best pull: ${pullText(b)}`)}
  scrollTo({top:0,behavior:reduced?'auto':'smooth'});bulkFinale(id);
  const ce=st.bulk.flat().find(e=>e.chase&&!e.cs);if(ce)setTimeout(()=>{if(id===st.packId)chaseHit(null,ce)},reduced?0:1900);   /* skipped past it: toast after the podium */
}
/* The finale: the podium turns #3, #2, then the best card after a short charge, each with sparks and a chime by rarity
   (Secret: shake + boom). Reduced motion renders it face-up, so only the best card's burst plays. */
function bulkFinale(id){
  const ok=()=>id===st.packId&&st.tab==='open'&&st.mode==='bulk'&&st.bulkDone,pc=r=>$(`.pc[data-rank="${r}"]`,stage),tier=p=>+p.className.match(/\bt(\d)/)[1];
  const fx=(p,big)=>{if(!p.isConnected)return;const t=tier(p),r=p.querySelector('.inner').getBoundingClientRect();if(t>=3){FX.burst(r.left+r.width/2,r.top+r.height/2,t,big?1:.35);big?S.chime(t):S.chimeQ(t)}if(big&&t>=6){shake();S.boom()}};
  const turn=(r,big)=>{const p=pc(r);if(!ok()||!p||p.classList.contains('up'))return;p.classList.remove('charging');p.classList.add('up');p.dataset.k=p.dataset.kq;delete p.dataset.kq;S.flip(big?1:.7);setTimeout(()=>ok()&&fx(p,big),220)};
  const b=pc(1);if(!b)return;
  if(b.classList.contains('up')){setTimeout(()=>ok()&&fx(b,1),300);return}
  setTimeout(()=>turn(3),450);setTimeout(()=>turn(2),900);
  const t=tier(b),hold=t>=3?650:250;
  setTimeout(()=>{const b=pc(1);if(!ok()||!b||b.classList.contains('up'))return;if(t>=3){b.classList.add('charging');S.charge(t,hold)}setTimeout(()=>turn(1,1),hold)},1450);
}
