/* ---------- Chaos ---------- */
/* Chaos pack: a fifth "game" whose one set mixes Noctara with the remembered set of each real game whose cards are
   already saved in this browser (it never downloads anything). Each card keeps its own set: c.sk (set key), c.sn (set
   name), c.si (source order). Pulls go into that set's collection, so they show in its binder; the chaos set only keeps
   its own stats (packs, rarities, spend). */
function chaosSources(){
  const L=[{sk:'orig:gloam',name:'Noctara',cards:OSET.cards}];
  for(const g in GAMES){
    const r=!GAMES[g].fixed&&prefs.set[g];
    if(!r)continue;
    const cs=getCache(cacheKey(g,r.id));
    if(Array.isArray(cs)&&cs.length)L.push({sk:g+':'+r.id,name:r.name,cards:cs})
  }
  return L;
}
function chaosCards(){const out=[];chaosSources().forEach((s,si)=>{for(const c of s.cards)out.push(Object.assign({},c,{sk:s.sk,sn:s.name,si}))});return out}
function chaosInfo(set){
  const L=[...new Set(set.cards.map(c=>c.sn))];
  return html`
    <p class="small dim ptinfo">Mixes ${L.join(' · ')}</p>
    ${L.length<2?html`<p class="small dim ptinfo">Open a Pokémon, Magic or Yu-Gi-Oh! set and it joins the mix.</p>`:''}`;
}
GAMES.chaos={short:'Chaos',g:['#ff5a36','#7a45e0'],
  fixed:{id:'mix',name:'Chaos'},local:chaosCards,
  binder:false,share:false,   /* no Binder tab: every card shows in its own set's binder (owner, 2026-12-03) */
  facets:[{key:'sn',label:'Set',of:c=>c.sn}],   /* Binder filter: one source set */
  async sets(){return[{id:'mix',name:'Chaos',total:0,sub:'Mixed'}]},
  async cards(){return chaosCards()},
  /* its cards count in their own sets: the collection is all of its sources merged (card keys don't collide across games) */
  col(set){const m={};for(const sk of new Set(set.cards.map(c=>c.sk)))Object.assign(m,COL[sk]||{});return m},
  resetText:'This clears your Chaos pack stats. Cards you pulled stay in their own sets.',
  art:null,   /* no card art: the wrapper has its own swirl */
  flat:1,
  wrapper:(set,f,art,T,n)=>html`
    <div class="cswirl"></div><div class="cq">?</div><div class="pname">${set.name}</div><div class="psub">${n} CARD MIXED PACK</div>`
};
panel('pack:below',{order:10,html:set=>set.game==='chaos'?chaosInfo(set):''});
achievement({g:'Games',id:'chaos',icon:'🌀',name:'Into the chaos',desc:'Open a Chaos pack.',test:X=>((X.S.sets['chaos:mix']||{}).packs||0)>0});
