/* Fun facts for the Stats tab. Counts that started with this update (new cards, foils) say so when older packs exist. */
function dayRuns(days){
  const ds=Object.keys(days||{}).sort(),D=d=>Date.parse(d+'T12:00:00');let best=0,run=0,prev=null;
  for(const d of ds){const t=D(d);run=prev!=null&&Math.round((t-prev)/864e5)===1?run+1:1;best=Math.max(best,run);prev=t}
  const cur=prev!=null&&Math.round((D(localDate())-prev)/864e5)<=1?run:0;
  return{n:ds.length,best,cur,top:ds.length?Math.max(...ds.map(d=>days[d])):0,today:(days||{})[localDate()]||0};
}
/* one tile of a stats grid: a label, a big value and a note */
const mi=(l,v,n)=>html`<div class="mi"><span>${l}</span><b>${v}</b><em>${n}</em></div>`;
const tierB=t=>html`<b class="t${t}" style="color:var(--tc)">${TIERS[t]}</b>`;
function factsHTML(set,ss,col,ex,uniq){
  const pl=(n,w)=>n+' '+w+(n===1?'':'s');
  const all=Object.values(STATS.sets),sum=k=>all.reduce((a,o)=>a+(o[k]||0),0),trk=sum('trk'),trkC=sum('trkCards');
  const since=trk&&trk<STATS.packs?' (since stats update)':'';
  const hitsE=[4,5,6].reduce((a,t)=>a+(ex[t]||0),0),hitsY=ss.packs?[4,5,6].reduce((a,t)=>a+((ss.tiers||{})[t]||0),0)/ss.packs:0;
  const luck=ss.packs>=5&&hitsE?Math.round((hitsY/hitsE-1)*100):null;
  const luckV=luck==null?'–':luck>=0?'+'+luck+'%':luck+'%';
  const luckN=luck==null?'open '+(5-Math.min(ss.packs,5))+' more here to see':(luck>=0?'luckier':'unluckier')+' than average at Epic or better';
  /* best pack ever: "2× Ultra + Epic" */
  const BP=STATS.bestPack,bpG=BP?BP.tiers.reduce((o,t)=>(o[t]=(o[t]||0)+1,o),{}):{};
  const bpV=BP?Object.keys(bpG).sort((a,b)=>b-a).map((t,i)=>html`${i?' + ':''}${bpG[t]>1?bpG[t]+'× ':''}${tierB(+t)}`):'–';
  const bpN=BP?BP.set+' · '+new Date(BP.date+'T12:00:00').toLocaleDateString(undefined,{month:'short',day:'numeric'}):'an Epic or better sets the bar';
  let top=null;for(const c of set.cards){const n=col[c.k]||0;if(n>1&&(!top||n>top.n||(n===top.n&&c.tier>top.c.tier)))top={c,n}}
  const miss=[6,5,4,3].map(t=>{const m=set.cards.filter(c=>c.tier===t&&!col[c.k]).length;return m?m+' '+TIERS[t]:''}).filter(Boolean);
  const R=dayRuns(STATS.days),dry=Math.max(STATS.longest||0,(STATS.dry||{}).packs||0),dup=Math.max(0,STATS.cards-uniq);
  const foils=sum('foils'),newC=sum('newC');
  return html`
    <div class="money facts" id="facts"><div class="mtop"><div><b>Fun facts</b></div></div>
      <div class="mgrid">
        ${mi('Luck in '+set.name,luckV,luckN)}
        ${mi('Best pack ever',bpV,bpN)}
        ${mi('New cards',trkC?Math.round(newC/trkC*100)+'%':'–',trkC?pl(newC,'new card')+' of '+trkC+since:'none tracked yet')}
        ${mi('Foils pulled',foils,foils?'1 in '+Math.round(trkC/foils)+' cards'+since:'none yet'+since)}
        ${mi('Duplicates',dup,dup?'extra copies across all sets':'every pull was new')}
        ${mi('Most pulled here',top?'×'+top.n:'–',top?top.c.name:'no doubles yet')}
        ${mi('Longest Secret drought',pl(dry,'pack'),'in a row without a Secret')}
        ${mi('Still missing here',miss.length?miss.reduce((a,m)=>a+(+m.split(' ')[0]),0):0,miss.length?miss.join(' · '):'every Rare or better owned!')}
        ${mi('Packs today',R.today,R.n?'best day: '+pl(R.top,'pack'):'')}
        ${mi('God packs',STATS.god||0,STATS.god?'every card Epic or better':'about 1 in 500 packs')}
        ${mi('Days opening',R.n,R.n?'streak: '+pl(R.cur,'day')+' · best '+pl(R.best,'day'):'')}
      </div>
    </div>`;
}
/* Money spent (for fun), with the price editor and the wallet */
function moneyHTML(set,ss){
  const sk=setKey(set),byG={};let ultra=0,sec=0;
  for(const[k,s]of Object.entries(STATS.sets)){
    const g=s.game||k.split(':')[0],o=byG[g]||(byG[g]={packs:0,cents:0}),tt=s.tiers||{};
    o.packs+=s.packs||0;
    o.cents+=s.cents||0;
    ultra+=(tt[5]||0)+(tt[6]||0);
    sec+=tt[6]||0
  }
  const d=STATS.dry||{packs:0,cents:0},pl=n=>n+' pack'+(n===1?'':'s'),sp=(prefs.setPrice||{})[sk];
  const pin=(attr,val,ph,label)=>html`
    <label>${label}<span class="pin">$<input type="number" inputmode="decimal" min="0" max="999" step="0.01" ${raw(attr)}
      value="${val}"${ph?html` placeholder="${ph}"`:''}></span></label>`;
  const gs=Object.keys(GAMES).filter(g=>byG[g]&&byG[g].packs);
  const prices=Object.keys(GAMES).map(g=>[
    pin(`data-price="${g}"`,(priceC(g,'')/100).toFixed(2),'',GAMES[g].short),
    TPL[g].filter(t=>t.pick).map(t=>pin(`data-price="${g}-${esc(t.id)}"`,(priceC(g,'',t)/100).toFixed(2),'',GAMES[g].short+' '+t.name.split(' ')[0]))]);
  return html`
    <div class="money" id="money">
      <div class="mtop"><div><b id="spent">${money(STATS.cents)}</b><span>spent, if these were real packs</span></div>
        <p class="small dim">Just for fun: a pack costs about what it does in a store.</p></div>
      <div class="mgrid">${gs.length>1?gs.map(g=>mi(GAMES[g].short,money(byG[g].cents),pl(byG[g].packs))):''}
        ${mi('This set',money(ss.cents),set.name+' · '+pl(ss.packs))}
        ${mi('Per Ultra or better',ultra?money(STATS.cents/ultra):'–',ultra?ultra+' pulled':'none yet')}
        ${mi('Per Secret',sec?money(STATS.cents/sec):'–',sec?sec+' pulled':'none yet after '+money(STATS.cents))}
        ${mi('Current drought',money(d.cents),pl(d.packs)+(d.unk?' since spend tracking began':' since your last Secret'))}
      </div>
      <details class="prices"${keep('prices')}><summary>Edit prices</summary>
        <div class="pgrid">${prices}${pin('data-setprice="1"',sp!=null?sp.toFixed(2):'',(priceC(set.game,'')/100).toFixed(2),'Only '+set.name)}</div>
        <p class="small dim">New prices apply to packs you open from now on. Leave "Only ${set.name}" empty to use the ${GAMES[set.game].short} price.
          <span id="psaved"></span></p>
        <button class="btn" data-act="resetprices">Reset to defaults</button>
      </details>${panels('stats:money',set)}
    </div>`;
}
function bestHTML(){
  const B=STATS.best;
  if(!B)return html`<p class="dim" style="margin:0">Your best pull ever will show up here.</p>`;
  const oc=B.orig?OSET.cards.find(c=>c.k===B.k):null;
  return html`
    <div class="bf t${B.t}" data-best="1">${oc?oFace(oc):html`<img class="ci" alt="${B.name}" data-src="${B.img}">`}</div>
    <div><p>Best pull ever</p><b class="t${B.t}" style="color:var(--tc)">${B.name}</b><p>${oc?oc.rarity:B.rarity} · ${B.set}</p></div>`;
}
/* Expected vs yours, per rarity */
function oddsTable(set,ss,col,ex){
  const rows=[1,2,3,4,5,6].filter(t=>ex[t]||ss.tiers[t]).map(t=>{const e=ex[t]||0,y=ss.packs?(ss.tiers[t]||0)/ss.packs:0;return{t,e,y,n:ss.tiers[t]||0}});
  const mx=Math.max(.0001,...rows.map(r=>Math.max(r.e,r.y))),mixed=Object.values(ss.pt||{}).some(Boolean);
  const f=v=>v>=1?v.toFixed(2):v>=.01?v.toFixed(3):v>0?v.toFixed(4):'0';
  const owned=t=>{const a=set.cards.filter(c=>c.tier===t);return a.filter(c=>col[c.k]).length+' / '+a.length};
  return html`
    <table class="odds">
      <thead><tr><th>Rarity</th><th>Expected vs yours</th><th class="n">Expected / pack</th><th class="n">Yours / pack</th><th class="n">Pulled</th>
        <th class="n">Owned</th></tr></thead>
      <tbody>${rows.map(r=>html`
        <tr class="t${r.t}"><td class="r">${TIERS[r.t]}</td>
          <td><div class="bars"><i class="e" style="width:${(r.e/mx*100).toFixed(1)}%"></i><i style="width:${(r.y/mx*100).toFixed(1)}%"></i></div></td>
          <td class="n">${f(r.e)}</td><td class="n">${ss.packs?f(r.y):'–'}</td><td class="n">${r.n}</td><td class="n">${owned(r.t)}</td>
        </tr>`)}
      </tbody>
    </table>
    <div class="legend"><span class="e">Expected</span><span>Yours</span></div>
    ${mixed?html`<p class="small dim">Expected is averaged over the pack types you opened here.</p>`:''}`;
}
/* The Stats page is a list of panels (order: 10 the totals, 20 money, 30 fun facts, 40 best pull, 50 this set's odds,
   60 backup, 70 saved data, 80 the reset buttons); features can add their own. */
function renderStats(){
  const set=st.set,sk=setKey(set),col=setCol(set),ss=STATS.sets[sk]||{packs:0,cards:0,tiers:{}};
  const own=set.cards.filter(c=>col[c.k]).length,pct=set.cards.length?Math.round(own/set.cards.length*1000)/10:0;
  const uniq=Object.values(COL).reduce((a,o)=>a+Object.keys(o).length,0),ex=expectedMix(set,ss);
  stage.innerHTML=html`<section class="stats">${panels('stats',{set,sk,col,ss,own,pct,uniq,ex})}</section>`;
  hydrate(stage);emit('view:stats');
}
panel('stats',{order:10,html:({set,pct,uniq})=>html`
  <div class="kpis">
    <div class="kpi"><b>${STATS.packs}</b><span>packs opened</span></div><div class="kpi"><b>${STATS.cards}</b><span>cards pulled</span></div>
    <div class="kpi"><b>${uniq}</b><span>unique cards owned</span></div><div class="kpi"><b>${pct}%</b><span>${set.name} complete</span></div>
  </div>`});
panel('stats',{order:20,html:({set,ss})=>moneyHTML(set,ss)});
panel('stats',{order:30,html:({set,ss,col,ex,uniq})=>factsHTML(set,ss,col,ex,uniq)});
panel('stats',{order:40,html:()=>html`<div class="bestever">${bestHTML()}</div>`});
panel('stats',{order:50,html:({set,ss,col,ex,own})=>html`
  <h3>${set.name}</h3><p>${ss.packs} pack${ss.packs===1?'':'s'} opened here · ${own} of ${set.cards.length} cards</p>
  ${oddsTable(set,ss,col,ex)}`});
panel('stats',{order:80,html:()=>html`
  <div class="danger"><button class="btn" data-act="resetset">Reset this set</button><button class="btn" data-act="resetall">Reset everything</button></div>`});
act({
  resetprices(){st.keep.prices=true;delete prefs.setPrice;setPref('prices',null)},
  async resetset(){
    if(!await ask('Reset this set?',
        GAMES[st.set.game].resetText||`This clears your ${st.set.name} collection and its stats. Card data stays saved.`,
        'Reset set'))return;
    const sk=setKey(st.set),ss=STATS.sets[sk];
    undoable(st.set.name+' was reset',()=>{   /* undo.js */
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
/* Price editor (Stats): saves on change; empty means "use the default" (game) or "use the game price" (this set) */
onInput('[data-price],[data-setprice]',i=>{
  const n=parseFloat(i.value),v=i.value.trim()===''||isNaN(n)?null:Math.min(999,Math.max(0,Math.round(n*100)/100));
  if(i.dataset.price){
    const g=i.dataset.price,p=prefs.prices||(prefs.prices={});if(v==null)delete p[g];else p[g]=v;i.value=(keyPrice(g)/100).toFixed(2);
    const si=$('[data-setprice]');if(si&&st.set&&st.set.game===g)si.placeholder=i.value;
  }else if(st.set){
    const s=prefs.setPrice||(prefs.setPrice={}),sk=setKey(st.set);if(v==null)delete s[sk];else s[sk]=v;i.value=v==null?'':v.toFixed(2);
  }
  savePrefs();const m=$('#psaved');if(m)m.textContent='Saved.';
});
/* For every pack opened: spend, the Secret drought, and the fun-facts counts (per set, so Reset this set stays
   consistent, and per day) */
on('pack:recorded',(entries,{set,sk,ss,cents})=>{
  const d=STATS.dry||(STATS.dry={packs:0,cents:0});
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
