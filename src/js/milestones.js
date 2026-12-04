/* ---------- set completion milestones and the master set ----------
   Owning 25, 50, 75 and 100% of a set is celebrated once the pack's cards are all shown (toastLater: no spoilers). A
   crossing is found by comparing the owned count before and after the pack, so nothing is stored and a reset set
   celebrates again. Chaos cards count in their own sets.
   The master set: every card that can come as a foil (its rarity is in a foil slot of the set's pack types, god packs
   included), pulled as a foil. STATS.fo = {setKey: {cardKey: 1}} counts foils from 2026-12-03 on; Reset this set
   clears its row ('set:reset'). */
const MILESTONES=[25,50,75,100],MS_TEXT={25:'A quarter of the set.',50:'Halfway there.',75:'Three quarters done.'};
const msOf=(own,n)=>n?MILESTONES.filter(m=>own*100>=m*n).pop()||0:0;
function foilTiers(set){
  const by=byTier(set),T=new Set(),has=k=>(by[k]||[]).length>0;
  for(const t of packTypes(set)){
    for(const s of t.slots)if(s.foil)for(const k in s.w)if(has(k))T.add(+k);
    if(canGod(set,t))for(const k in GODW)if(has(k))T.add(+k);
  }
  return T;
}
const foilsOf=sk=>isObj(STATS.fo)&&isObj(STATS.fo[sk])?STATS.fo[sk]:{};
const mixed=set=>set.cards.some(c=>c.sk);   /* a Chaos set: its cards belong to other sets */
function masterOf(set,sk=setKey(set),fo=foilsOf(sk)){
  const T=foilTiers(set),L=set.cards.filter(c=>T.has(c.tier));
  return{n:L.length,got:L.filter(c=>fo[c.k]).length};
}
function cheer(title,note,badge,big){
  toastLater(html`<span class="msbadge">${badge}</span><div><b>${title}</b><span>${note}</span></div>`,'ms',()=>{
    big?S.chime(6):S.ding('ms');
    if(!reduced)FX.burst(innerWidth/2,90,big?6:4,big?1.6:.8);
  });
}
on('pack:recorded',(E,{set,sk})=>{
  const by={};
  for(const e of E)(by[e.c.sk||sk]||(by[e.c.sk||sk]=[])).push(e);
  for(const ck in by){
    const L=by[ck],own=Object.keys(COL[ck]||{}).length,n=set.cards.filter(c=>(c.sk||sk)===ck).length,name=L[0].c.sn||set.name;
    const m=msOf(own,n);
    if(m<=msOf(own-L.filter(e=>e.isNew).length,n))continue;
    if(m===100)cheer(name+' complete!','Every card in the set is yours.','★',true);
    else cheer(name+': '+m+'% collected',MS_TEXT[m],m+'%');
  }
  const M0=mixed(set)?null:masterOf(set,sk),fo=isObj(STATS.fo)?STATS.fo:(STATS.fo={});
  for(const e of E)if(e.foil){const ck=e.c.sk||sk;(fo[ck]||(fo[ck]={}))[e.c.k]=1}
  if(!M0)return;
  const M1=masterOf(set,sk);
  if(M1.n&&M1.got===M1.n&&M0.got<M0.n)cheer('Master set: '+set.name+'!','Every card that can come as a foil, pulled as a foil.','✦',true);
});
on('set:reset',sk=>{if(isObj(STATS.fo))delete STATS.fo[sk]});
/* the Binder: a gold mark on a complete set, and the master set's progress */
panel('binder:head',{order:10,html:(set,col)=>{
  const own=set.cards.filter(c=>col[c.k]).length,done=set.cards.length&&own===set.cards.length,M=mixed(set)?null:masterOf(set);
  return html`
    ${done?html`<span class="mscomplete">★ Complete</span>`:''}
    ${M&&M.n?html`<p class="small dim msline" title="Every card that can come as a foil in this set's packs, pulled as a foil (counted from 2026-12-03)">
      ✦ Master set: <b>${M.got}</b> of ${M.n} as foils${M.got===M.n?' · done!':''}</p>`:''}`;
}});
panel('zoom:info',{order:30,html:c=>foilsOf(c.sk||setKey(st.set))[c.k]?html`<span class="zm msfoil">✦ Pulled as a foil</span>`:''});
expose({msOf,foilTiers,masterOf});
achievement({g:'Collection',id:'master',o:50,icon:'✦',name:'Master',desc:'Complete a master set: every foil-able card as a foil.',
  test:()=>{const s=st.set;if(!s||mixed(s))return false;const M=masterOf(s);return M.n>0&&M.got===M.n}});
