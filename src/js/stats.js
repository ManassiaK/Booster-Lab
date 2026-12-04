/* Fun facts for the Stats tab. Counts that started with this update (new cards, foils) say so when older packs exist.
   Since 2026-12-03 Stats covers every set at once (owner: "makes no sense to swap between the sets on the stats page"):
   the totals are global, and "Your sets" lists each set opened; a row opens to that set's own detail (odds, forecast,
   price, Reset this set), built from panels('stats:set') and the tiles from panels('stats:setTiles'). */
function dayRuns(days){
  const ds=Object.keys(days||{}).sort(),D=d=>Date.parse(d+'T12:00:00');let best=0,run=0,prev=null;
  for(const d of ds){const t=D(d);run=prev!=null&&Math.round((t-prev)/864e5)===1?run+1:1;best=Math.max(best,run);prev=t}
  const cur=prev!=null&&Math.round((D(localDate())-prev)/864e5)<=1?run:0;
  return{n:ds.length,best,cur,top:ds.length?Math.max(...ds.map(d=>days[d])):0,today:(days||{})[localDate()]||0};
}
/* one tile of a stats grid: a label, a big value and a note */
const mi=(l,v,n)=>html`<div class="mi"><span>${l}</span><b>${v}</b><em>${n}</em></div>`;
const tierB=t=>html`<b class="t${t}" style="color:var(--tc)">${TIERS[t]}</b>`;
const plural=(n,w)=>n+' '+w+(n===1?'':'s');
/* A set's full data without loading it: the set in use, a fixed set (Noctara, Chaos) or one whose cards are saved in
   this browser (the card cache). null when they aren't saved any more. Reads the cache directly: no network, no LRU touch. */
function setFor(sk){
  if(st.set&&setKey(st.set)===sk)return st.set;
  const i=sk.indexOf(':'),g=sk.slice(0,i),id=sk.slice(i+1),G=GAMES[g],ss=STATS.sets[sk]||{};if(!G)return null;
  const r=prefs.set[g]&&prefs.set[g].id===id?prefs.set[g]:null;
  if(G.fixed&&G.fixed.id!==id)return null;
  const cards=G.fixed?G.local():LS.get(cacheKey(g,id),null);
  if(!Array.isArray(cards)||!cards.length)return null;
  return{game:g,id,name:G.fixed?G.fixed.name:ss.name||(r&&r.name)||id,logo:'',date:ss.date||(r&&r.date)||'',cards};
}
/* the sets opened, most packs first: [{sk, ss, set (or null)}] */
function openedSets(){
  return Object.entries(STATS.sets).filter(([,s])=>s&&s.packs).sort((a,b)=>b[1].packs-a[1].packs)
    .map(([sk,ss])=>({sk,ss,set:setFor(sk)}));
}
const ownsOwn=set=>!GAMES[set.game].col;   /* Chaos cards are owned in their own sets, so it isn't counted twice */
function factsHTML(L,uniq){
  const all=Object.values(STATS.sets),sum=k=>all.reduce((a,o)=>a+(o[k]||0),0),trk=sum('trk'),trkC=sum('trkCards');
  const since=trk&&trk<STATS.packs?' (since stats update)':'';
  /* best pack ever: "2× Ultra + Epic" */
  const BP=STATS.bestPack,bpG=BP?BP.tiers.reduce((o,t)=>(o[t]=(o[t]||0)+1,o),{}):{};
  const bpV=BP?Object.keys(bpG).sort((a,b)=>b-a).map((t,i)=>html`${i?' + ':''}${bpG[t]>1?bpG[t]+'× ':''}${tierB(+t)}`):'–';
  const bpN=BP?BP.set+' · '+new Date(BP.date+'T12:00:00').toLocaleDateString(undefined,{month:'short',day:'numeric'}):'an Epic or better sets the bar';
  /* most copies of one card, and the Rare-or-better cards still missing, across every set whose cards are saved */
  let top=null;const miss={};
  for(const{set}of L){
    if(!set||!ownsOwn(set))continue;const col=setCol(set);
    for(const c of set.cards){
      const n=col[c.k]||0;
      if(n>1&&(!top||n>top.n||(n===top.n&&c.tier>top.c.tier)))top={c,n,set};
      if(!n&&c.tier>=3)miss[c.tier]=(miss[c.tier]||0)+1
    }
  }
  const missT=[6,5,4,3].filter(t=>miss[t]),missN=missT.reduce((a,t)=>a+miss[t],0);
  const R=dayRuns(STATS.days),dry=Math.max(STATS.longest||0,(STATS.dry||{}).packs||0),dup=Math.max(0,STATS.cards-uniq);
  const foils=sum('foils'),newC=sum('newC');
  return html`
    <div class="money facts" id="facts"><div class="mtop"><div><b>Fun facts</b></div></div>
      <div class="mgrid">
        ${mi('Best pack ever',bpV,bpN)}
        ${mi('New cards',trkC?Math.round(newC/trkC*100)+'%':'–',trkC?plural(newC,'new card')+' of '+trkC+since:'none tracked yet')}
        ${mi('Foils pulled',foils,foils?'1 in '+Math.round(trkC/foils)+' cards'+since:'none yet'+since)}
        ${mi('Duplicates',dup,dup?'extra copies across all sets':'every pull was new')}
        ${mi('Most pulled',top?'×'+top.n:'–',top?top.c.name+' · '+top.set.name:'no doubles yet')}
        ${mi('Longest Secret drought',plural(dry,'pack'),'in a row without a Secret')}
        ${mi('Still missing',missN,missN?missT.map(t=>miss[t]+' '+TIERS[t]).join(' · ')+' in your sets':'every Rare or better owned!')}
        ${mi('Packs today',R.today,R.n?'best day: '+plural(R.top,'pack'):'')}
        ${mi('God packs',STATS.god||0,STATS.god?'every card Epic or better':'about 1 in 500 packs')}
        ${mi('Days opening',R.n,R.n?'streak: '+plural(R.cur,'day')+' · best '+plural(R.best,'day'):'')}
      </div>
    </div>`;
}
/* Money spent (for fun), with the price editor and the wallet. Each set's own price is in its row of Your sets. */
function moneyHTML(){
  const byG={};let ultra=0,sec=0;
  for(const[k,s]of Object.entries(STATS.sets)){
    const g=s.game||k.split(':')[0],o=byG[g]||(byG[g]={packs:0,cents:0}),tt=s.tiers||{};
    o.packs+=s.packs||0;
    o.cents+=s.cents||0;
    ultra+=(tt[5]||0)+(tt[6]||0);
    sec+=tt[6]||0
  }
  const d=STATS.dry||{packs:0,cents:0},pl=n=>plural(n,'pack');
  const gs=Object.keys(GAMES).filter(g=>byG[g]&&byG[g].packs);
  const prices=Object.keys(GAMES).map(g=>[
    priceIn(`data-price="${g}"`,(priceC(g,'')/100).toFixed(2),'',GAMES[g].short),
    picks(g).map(t=>priceIn(`data-price="${g}-${esc(t.id)}"`,(priceC(g,'',t)/100).toFixed(2),'',GAMES[g].short+' '+t.name.split(' ')[0]))]);
  return html`
    <div class="money" id="money">
      <div class="mtop"><div><b id="spent">${money(STATS.cents)}</b><span>spent, if these were real packs</span></div>
        <p class="small dim">Just for fun: a pack costs about what it does in a store.</p></div>
      <div class="mgrid">${gs.map(g=>mi(GAMES[g].short,money(byG[g].cents),pl(byG[g].packs)))}
        ${mi('Per Ultra or better',ultra?money(STATS.cents/ultra):'–',ultra?ultra+' pulled':'none yet')}
        ${mi('Per Secret',sec?money(STATS.cents/sec):'–',sec?sec+' pulled':'none yet after '+money(STATS.cents))}
        ${mi('Current drought',money(d.cents),pl(d.packs)+(d.unk?' since spend tracking began':' since your last Secret'))}
      </div>
      <details class="prices"${keep('prices')}><summary>Edit prices</summary>
        <div class="pgrid">${prices}</div>
        <p class="small dim">New prices apply to packs you open from now on. A single set's price is in its row of Your sets.
          <span id="psaved"></span></p>
        <button class="btn" data-act="resetprices">Reset to defaults</button>
      </details>${panels('stats:money')}
    </div>`;
}
const priceIn=(attr,val,ph,label)=>html`
  <label>${label}<span class="pin">$<input type="number" inputmode="decimal" min="0" max="999" step="0.01" ${raw(attr)}
    value="${val}"${ph?html` placeholder="${ph}"`:''}></span></label>`;
function bestHTML(){
  const B=STATS.best;
  if(!B)return html`<p class="dim" style="margin:0">Your best pull ever will show up here.</p>`;
  const oc=B.orig?OSET.cards.find(c=>c.k===B.k):null;
  return html`
    <div class="bf t${B.t}" data-best="1">${oc?oFace(oc):html`<img class="ci" alt="${B.name}" data-src="${B.img}">`}</div>
    <div><p>Best pull ever</p><b class="t${B.t}" style="color:var(--tc)">${B.name}</b><p>${oc?oc.rarity:B.rarity} · ${B.set}</p></div>`;
}
/* Expected vs yours, per rarity. O: {ex (expected per pack), tiers (pulled), packs, owned(t) -> 'a / b' or '', note} */
function oddsTable(O){
  const tiers=O.tiers||{},rows=[1,2,3,4,5,6].filter(t=>O.ex[t]||tiers[t]).map(t=>{
    const e=O.ex[t]||0,y=O.packs?(tiers[t]||0)/O.packs:0;return{t,e,y,n:tiers[t]||0}});
  const mx=Math.max(.0001,...rows.map(r=>Math.max(r.e,r.y)));
  const f=v=>v>=1?v.toFixed(2):v>=.01?v.toFixed(3):v>0?v.toFixed(4):'0';
  return html`
    <table class="odds">
      <thead><tr><th>Rarity</th><th>Expected vs yours</th><th class="n">Expected / pack</th><th class="n">Yours / pack</th><th class="n">Pulled</th>
        <th class="n">Owned</th></tr></thead>
      <tbody>${rows.map(r=>html`
        <tr class="t${r.t}"><td class="r">${TIERS[r.t]}</td>
          <td><div class="bars"><i class="e" style="width:${(r.e/mx*100).toFixed(1)}%"></i><i style="width:${(r.y/mx*100).toFixed(1)}%"></i></div></td>
          <td class="n">${f(r.e)}</td><td class="n">${O.packs?f(r.y):'–'}</td><td class="n">${r.n}</td><td class="n">${O.owned(r.t)||'–'}</td>
        </tr>`)}
      </tbody>
    </table>
    <div class="legend"><span class="e">Expected</span><span>Yours</span></div>
    ${O.note?html`<p class="small dim">${O.note}</p>`:''}`;
}
const ownedOf=(set,col)=>t=>{const a=set.cards.filter(c=>c.tier===t);return a.filter(c=>col[c.k]).length+' / '+a.length};
/* every set together: expected weighted by each set's packs (sets whose cards are saved here) */
function allOddsHTML(L){
  const ex={},tiers={},own={},size={};let packs=0,skipped=0;
  for(const{ss,set}of L){
    if(!set){skipped++;continue}
    const e=expectedMix(set,ss),n=ss.packs,col=setCol(set);packs+=n;
    for(const t in e)ex[t]=(ex[t]||0)+e[t]*n;
    for(const t in ss.tiers||{})tiers[t]=(tiers[t]||0)+ss.tiers[t];
    if(ownsOwn(set))for(const c of set.cards){size[c.tier]=(size[c.tier]||0)+1;if(col[c.k])own[c.tier]=(own[c.tier]||0)+1}
  }
  if(!packs)return'';
  for(const t in ex)ex[t]/=packs;
  const note=(L.length-skipped>1?'Expected is weighted by the packs you opened in each set.':'')+
    (skipped?` ${plural(skipped,'set')} left out: its cards aren't saved in this browser any more.`:'');
  return html`
    <h3>All sets</h3><p>${plural(packs,'pack')} · expected vs what you pulled, per rarity</p>
    ${oddsTable({ex,tiers,packs,owned:t=>size[t]?(own[t]||0)+' / '+size[t]:'',note:note.trim()})}`;
}
/* Your sets: one row per set opened; a row opens to its detail (built when first opened) */
function setsHTML(L){
  const cur=st.set&&setKey(st.set);
  if(!L.length)return html`
    <div class="money sets" id="sets"><div class="mtop"><div><b>Your sets</b></div></div>
      <p class="small dim">Every set you open shows up here.</p></div>`;
  return html`
    <div class="money sets" id="sets"><div class="mtop"><div><b>Your sets</b></div>
      <span class="small dim">${plural(L.length,'set')} · open one for its odds, forecast and price</span></div>
      <div class="shead" aria-hidden="true"><span>Set</span><span class="n">Packs</span><span>Owned</span><span class="n">Epic+</span>
        <span class="n">Spent</span><span class="n">Luck</span></div>
      ${L.map(o=>setLine(o,o.sk===cur))}
    </div>`;
}
function setLine({sk,ss,set},cur){
  const g=ss.game||sk.split(':')[0],G=GAMES[g]||{short:g},tt=ss.tiers||{},hits=(tt[4]||0)+(tt[5]||0)+(tt[6]||0);
  const size=set?set.cards.length:(prefs.sizes||{})[sk]||0,own=Object.keys(COL[sk]||{}).length,pct=size?Math.min(100,Math.floor(own/size*100)):0;
  const lp=luckPct(set?setLuck(set,ss):ss.luck||{n:0});
  const owned=G.col?html`<span class="dim">in their sets</span>`
    :size?html`${own} / ${size}<i class="sbar"><i style="width:${pct}%"></i></i>`:plural(own,'card');
  return html`
    <details class="setr${cur?' cur':''}" data-sk="${sk}"${keep('set:'+sk)}>
      <summary><span class="sn"><b>${ss.name||(set&&set.name)||sk}</b><em>${G.short}${cur?' · open now':''}</em></span>
        <span class="n" data-l="Packs">${ss.packs}</span><span class="sown" data-l="Owned">${owned}</span>
        <span class="n" data-l="Epic+">${hits}</span><span class="n" data-l="Spent">${money(ss.cents||0)}</span>
        <span class="n" data-l="Luck">${lp==null?'–':lp+'%'}</span></summary>
      <div class="sbody">${st.keep['set:'+sk]?setDetail(sk):''}</div>
    </details>`;
}
function setDetail(sk){
  const ss=STATS.sets[sk]||{packs:0,cards:0,tiers:{}},set=setFor(sk);
  if(!set)return html`
    <p class="small dim">This set's cards aren't saved in this browser any more: open it again to see its odds and forecast.</p>
    ${setActions(sk,null)}`;
  const col=setCol(set),ex=expectedMix(set,ss),c={set,sk,ss,col,ex};
  return html`${panels('stats:set',c)}${setActions(sk,set)}`;
}
/* the set's own price and its Reset button */
function setActions(sk,set){
  const g=sk.split(':')[0],sp=(prefs.setPrice||{})[sk],name=(STATS.sets[sk]||{}).name||(set&&set.name)||sk;
  return html`
    <div class="sact">${GAMES[g]?html`<div class="pgrid">${priceIn(`data-setprice="${esc(sk)}"`,sp!=null?sp.toFixed(2):'',
      (priceC(g,'')/100).toFixed(2),'Price for '+name)}</div>`:''}
      <button class="btn" data-act="resetset" data-sk="${sk}">Reset ${name}</button></div>`;
}
/* fill a row's detail the first time it opens */
document.addEventListener('toggle',e=>{
  const d=e.target;if(!d.classList||!d.classList.contains('setr')||!d.open)return;
  const b=$('.sbody',d);if(b&&!b.childElementCount){b.innerHTML=setDetail(d.dataset.sk);hydrate(b)}
},true);
/* a set's detail: its tiles (luck here, most pulled, still missing), then its forecast (forecast.js) and odds */
panel('stats:set',{order:10,html:c=>{
  const{set,col}=c;let top=null;
  for(const x of set.cards){const n=col[x.k]||0;if(n>1&&(!top||n>top.n||(n===top.n&&x.tier>top.c.tier)))top={c:x,n}}
  const miss=[6,5,4,3].map(t=>{const m=set.cards.filter(x=>x.tier===t&&!col[x.k]).length;return m?m+' '+TIERS[t]:''}).filter(Boolean);
  return html`<div class="mgrid">${panels('stats:setTiles',c)}
    ${mi('Most pulled here',top?'×'+top.n:'–',top?top.c.name:'no doubles yet')}
    ${ownsOwn(set)?mi('Still missing here',miss.reduce((a,m)=>a+(+m.split(' ')[0]),0),miss.length?miss.join(' · '):'every Rare or better owned!'):''}
  </div>`}});
panel('stats:set',{order:40,html:({set,ss,col,ex})=>oddsTable({ex,tiers:ss.tiers,packs:ss.packs,owned:ownsOwn(set)?ownedOf(set,col):()=>'',
  note:Object.values(ss.pt||{}).some(Boolean)?'Expected is averaged over the pack types you opened here.':''})});
/* The Stats page is a list of panels (order: 10 the totals, 15 your sets, 20 money, 30 fun facts, 40 best pull, 50 every
   set's odds, 60 backup, 70 saved data, 80 Reset everything); features can add their own. */
function renderStats(){
  const L=openedSets(),uniq=Object.values(COL).reduce((a,o)=>a+Object.keys(o).length,0);
  stage.innerHTML=html`<section class="stats">${panels('stats',{L,uniq})}</section>`;
  hydrate(stage);emit('view:stats');
}
panel('stats',{order:10,html:({L,uniq})=>{
  const done=L.filter(({sk,set})=>set&&ownsOwn(set)&&Object.keys(COL[sk]||{}).length>=set.cards.length).length;
  return html`
  <div class="kpis">
    <div class="kpi"><b>${STATS.packs}</b><span>packs opened</span></div><div class="kpi"><b>${STATS.cards}</b><span>cards pulled</span></div>
    <div class="kpi"><b>${uniq}</b><span>unique cards owned</span></div>
    <div class="kpi"><b>${L.length}</b><span>${L.length===1?'set':'sets'} opened${done?' · '+done+' complete':''}</span></div>
  </div>`}});
panel('stats',{order:15,html:({L})=>setsHTML(L)});
panel('stats',{order:20,html:()=>moneyHTML()});
panel('stats',{order:30,html:({L,uniq})=>factsHTML(L,uniq)});
panel('stats',{order:40,html:()=>html`<div class="bestever">${bestHTML()}</div>`});
panel('stats',{order:50,html:({L})=>allOddsHTML(L)});
panel('stats',{order:80,html:()=>html`
  <div class="danger"><button class="btn" data-act="resetall">Reset everything</button></div>`});
act({
  resetprices(){st.keep.prices=true;delete prefs.setPrice;setPref('prices',null)},
  async resetset(b){   /* a row's button (data-sk), else the set in use */
    const sk=(b&&b.dataset.sk)||(st.set&&setKey(st.set));if(!sk)return;
    const g=sk.split(':')[0],ss=STATS.sets[sk],name=(ss&&ss.name)||(st.set&&setKey(st.set)===sk?st.set.name:sk);
    if(!await ask('Reset '+name+'?',
        (GAMES[g]||{}).resetText||'This clears your '+name+' collection and its stats. Card data stays saved.',
        'Reset set'))return;
    undoable(name+' was reset',()=>{   /* undo.js */
      if(ss){
        STATS.packs=Math.max(0,STATS.packs-ss.packs);
        STATS.cards=Math.max(0,STATS.cards-(ss.cards||0));
        STATS.cents=Math.max(0,(STATS.cents||0)-(ss.cents||0))
      }
      delete COL[sk];
      delete STATS.sets[sk];
      if(STATS.best&&STATS.best.sk===sk)STATS.best=null;
      if(STATS.bestPack&&STATS.bestPack.sk===sk)STATS.bestPack=null;
      emit('set:reset',sk);   /* features clear their own rows */
      save();
    });
    renderStage()},
  async resetall(){
    if(!await ask('Reset everything?',
        'This clears every collection, all stats and your best pull. Saved card data and images stay, so sets still load fast.','Reset everything'))return;
    undoable('Everything was reset',()=>{COL={};STATS=freshStats();save()});
    st.pack=null;st.bulk=null;st.mode='pack';st.packId++;st.busy=0;renderStage()}
});
/* Price editor (Stats): saves on change; empty means "use the default" (game) or "use the game price" (a set's own) */
onInput('[data-price],[data-setprice]',i=>{
  const n=parseFloat(i.value),v=i.value.trim()===''||isNaN(n)?null:Math.min(999,Math.max(0,Math.round(n*100)/100));
  if(i.dataset.price){
    const g=i.dataset.price,p=prefs.prices||(prefs.prices={});if(v==null)delete p[g];else p[g]=v;i.value=(keyPrice(g)/100).toFixed(2);
    for(const si of $$('[data-setprice]'))if(si.dataset.setprice.split(':')[0]===g)si.placeholder=i.value;
  }else{
    const s=prefs.setPrice||(prefs.setPrice={}),sk=i.dataset.setprice;if(v==null)delete s[sk];else s[sk]=v;i.value=v==null?'':v.toFixed(2);
  }
  savePrefs();const m=$('#psaved');if(m)m.textContent='Saved.';
});
/* For every pack opened: spend, the Secret drought, and the fun-facts counts (per set, so Reset this set stays
   consistent, and per day). ss.date keeps a Pokémon set's release date for its era odds when it isn't loaded. */
on('pack:recorded',(entries,{set,sk,ss,cents})=>{
  const d=STATS.dry||(STATS.dry={packs:0,cents:0});
  if(set.date)ss.date=set.date;
  ss.cents=(ss.cents||0)+cents;
  STATS.cents=(STATS.cents||0)+cents;
  if(entries.some(e=>e.t>=6))STATS.dry={packs:0,cents:0};else{d.packs++;d.cents+=cents}
  const today=localDate(),days=STATS.days||(STATS.days={});days[today]=(days[today]||0)+1;
  ss.trk=(ss.trk||0)+1;
  ss.trkCards=(ss.trkCards||0)+entries.length;
  ss.newC=(ss.newC||0)+entries.filter(e=>e.isNew).length;
  ss.foils=(ss.foils||0)+entries.filter(e=>e.foil).length;
  STATS.longest=Math.max(STATS.longest||0,(STATS.dry||{}).packs||0);
  const sc=entries.reduce((a,e)=>a+(e.t>=4?2**(e.t-3):0),0);   /* best pack: Epic 2, Ultra 4, Secret 8 points */
  if(sc&&(!STATS.bestPack||sc>STATS.bestPack.score))STATS.bestPack={
    score:sc,tiers:entries.filter(e=>e.t>=4).map(e=>e.t).sort((a,b)=>b-a),set:set.name,sk,date:today
  };
  const best=entries[entries.length-1];
  if(best&&(!STATS.best||best.t>STATS.best.t))STATS.best={
    t:best.t,name:best.c.name,rarity:best.c.rarity,set:best.c.sn||set.name,sk,k:best.c.k,img:best.c.img||'',imgL:best.c.imgL||'',orig:!!best.c.el
  };
});
/* prefs.prices: {game or 'game-type': dollars}; prefs.setPrice: {setKey: dollars} */
savedPref('prices',objPref);
savedPref('setPrice',objPref);
expose({setFor,openedSets});
