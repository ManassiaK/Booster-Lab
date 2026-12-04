/* ---------- achievements ----------
   Badges are registered with achievement({id, g, icon, name, desc, test(X), o?}) (hooks.js; o orders a group, default 50): the general ones here, the
   rest next to their feature (chase.js, saved.js, extras.js, open10.js, luck.js, milestones.js, games/). test(X) gets
   the numbers below and returns true once it's earned. Earned badges are STATS.ach = {id: 'YYYY-MM-DD'}, or '' when
   earned before achievements arrived (found quietly at load), so Reset everything clears them and Undo brings them back.
   A badge earned by a pack is announced once its cards are shown (toastLater); the wall is on Stats. */
const ACH_G=['Packs','Pulls','Collection','Games','Money','Time','Fun'];
const achs=()=>isObj(STATS.ach)?STATS.ach:(STATS.ach={});
/* what the tests read: X.S (STATS), X.E (the pack just opened, or null), X.tier(t) (pulls of a tier, every set),
   X.pcts (each set's share owned, 0-1), X.runs (dayRuns: n days, best streak, top day), X.bulk (an Open 10 just ended) */
function achCtx(E,extra){
  const tier={},sizes=prefs.sizes||{},pcts=[];
  for(const s of Object.values(STATS.sets))for(const t in s.tiers||{})tier[t]=(tier[t]||0)+s.tiers[t];
  for(const sk in COL)if(sizes[sk])pcts.push(Object.keys(COL[sk]).length/sizes[sk]);
  return Object.assign({S:STATS,E:E||null,tier:t=>tier[t]||0,pcts,runs:dayRuns(STATS.days||{}),sets:Object.values(STATS.sets)},extra);
}
/* checks every badge not yet earned; quiet: earned before now (no toast, no date). Returns the new ones. */
function checkAch(E,extra,quiet){
  const A=achs(),X=achCtx(E,extra),got=[];
  for(const a of ACHS){
    if(a.id in A)continue;
    let ok=false;try{ok=!!a.test(X)}catch{}
    if(ok){A[a.id]=quiet?'':localDate();got.push(a)}
  }
  if(got.length&&!quiet){
    const one=got.length===1,a=got[0];
    toastLater(one?html`<span class="aico">${a.icon}</span><div><b>Achievement: ${a.name}</b><span>${a.desc}</span></div>`
      :html`<span class="aico">${a.icon}</span><div><b>${got.length} achievements!</b><span>${got.map(a=>a.name).join(' · ')}</span></div>`,
      'ach',()=>S.ding('ach'),2600);   /* short: the owner found it stayed too long */
    say(one?'Achievement unlocked: '+a.name:got.length+' achievements unlocked: '+got.map(a=>a.name).join(', '));
  }
  return got;
}
on('pack:recorded',E=>{checkAch(E)});   /* last in build order, so every feature's bookkeeping is done; record() saves */
on('bulk:done',()=>{if(checkAch(null,{bulk:1}).length)save()});
on('set:selected',()=>{if(checkAch(null,{},true).length)save()});   /* a set's size is known now: older progress counts quietly */
on('view:stats',()=>{if(checkAch(null).length)save()});
/* the general badges */
const A_=(g,id,icon,name,desc,test,o)=>achievement({g,id,icon,name,desc,test,o});
[[1,'First pack'],[10,'Ten down'],[100,'Centurion'],[500,'Pack rat'],[1000,'A thousand rips']].forEach(([n,name])=>
  A_('Packs','p'+n,n<100?'📦':n<1000?'🎁':'🏔️',name,n===1?'Open your first pack.':`Open ${n.toLocaleString('en-US')} packs.`,X=>X.S.packs>=n));
A_('Pulls','epic','✨','Shiny!','Pull an Epic.',X=>X.tier(4)>0);
A_('Pulls','ultra','💫','Ultra!','Pull an Ultra.',X=>X.tier(5)>0);
A_('Pulls','secret','🌟','Secret found','Pull a Secret.',X=>X.tier(6)>0);
A_('Pulls','secret10','🏆','Secret keeper','Pull 10 Secrets.',X=>X.tier(6)>=10);
A_('Pulls','double','✌️','Double Secret','Two Secrets in one pack.',X=>X.E&&X.E.filter(e=>e.t>=6).length>=2);
A_('Pulls','triple','🎆','Triple threat','Three Ultra-or-better cards in one pack.',X=>X.E&&X.E.filter(e=>e.t>=5).length>=3);
A_('Collection','c25','📘','Getting started','Own a quarter of a set.',X=>X.pcts.some(p=>p>=.25),10);
A_('Collection','c50','📗','Half full','Own half of a set.',X=>X.pcts.some(p=>p>=.5),20);
A_('Collection','c100','🥇','Completionist','Complete a set.',X=>X.pcts.some(p=>p>=1),30);
A_('Collection','c3','🏛️','Curator','Complete 3 sets.',X=>X.pcts.filter(p=>p>=1).length>=3,40);
A_('Collection','hoard','🐉','Hoarder','Own 5 copies of one card.',()=>Object.values(COL).some(c=>Object.values(c).some(n=>n>=5)),70);
A_('Games','games','🌍','Globetrotter','Open a pack in every game.',X=>new Set(X.sets.map(s=>s.game)).size>=Object.keys(GAMES).length);
A_('Games','picked','💎','High roller','Open a Collector pack.',
  X=>X.sets.some(s=>isObj(s.pt)&&Object.keys(s.pt).some(id=>id!=='booster10')));   /* booster10: Noctara's old 10-card pack, not a pick */
A_('Money','m100','💵','Big spender','Spend $100 (for fun) on packs.',X=>(X.S.cents||0)>=10000);
A_('Money','m1000','💰','Whale','Spend $1,000 (for fun) on packs.',X=>(X.S.cents||0)>=100000);
A_('Time','streak7','📅','Week streak','Open packs 7 days in a row.',X=>X.runs.best>=7);
A_('Time','days30','🗓️','Regular','Open packs on 30 different days.',X=>X.runs.n>=30);
A_('Time','day50','⚡','Marathon','Open 50 packs in one day.',X=>X.runs.top>=50);
A_('Time','night','🦉','Night owl','Open a pack between midnight and 4 a.m.',X=>X.E&&new Date().getHours()<4);
A_('Time','dry','🏜️','Dry spell','Go 20 packs in a row without a Secret.',X=>(X.S.longest||0)>=20);
/* badges earned from saved data before achievements arrived */
if(checkAch(null,{},true).length)save();
/* the wall (Stats) */
function achTile(a,d){
  const on=d!==undefined;
  return html`
    <div class="at${on?' on':''}" title="${a.desc}"><span class="ai" aria-hidden="true">${a.icon}</span>
      <div><b>${a.name}</b><em>${a.desc}${on?(d?' · '+d:' · earned earlier'):''}</em></div></div>`;
}
function achHTML(){
  const A=achs(),n=ACHS.filter(a=>a.id in A).length,pct=Math.round(n/ACHS.length*100);
  const latest=ACHS.filter(a=>A[a.id]).sort((a,b)=>A[b.id].localeCompare(A[a.id])).slice(0,3);
  return html`
    <div class="money achwall" id="ach"><div class="mtop"><div><b>Achievements</b></div><span class="small dim">${n} of ${ACHS.length}</span></div>
      <div class="bar abar"><i style="width:${pct}%"></i></div>
      ${latest.length?html`<div class="agrid alatest">${latest.map(a=>achTile(a,A[a.id]))}</div>`:''}
      <details class="achd"${keep('ach')}><summary>All achievements</summary>
        ${ACH_G.map(g=>{const L=ACHS.filter(a=>a.g===g);return L.length?html`
          <h4 class="ag">${g}</h4><div class="agrid">${L.sort((a,b)=>(a.o||50)-(b.o||50)).map(a=>achTile(a,A[a.id]))}</div>`:''})}
      </details>
    </div>`;
}
panel('stats',{order:47,html:()=>achHTML()});
expose({ACHS,checkAch,achCtx});
