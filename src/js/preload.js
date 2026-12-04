/* ---------- background preloading ----------
   Right after the first set is on screen, the sets the owner is most likely to choose next are fetched quietly, so
   choosing one of them has no wait (owner, 2026-12-04). For each game with a set picker, in this order: the set it
   remembers, the favorites, the recent ones, then the newest PRE.newest (the game's `prefer` ones first), at most
   PRE.perGame. Nothing here may slow the page: one set at a time, each started in an idle moment, never while the
   owner's own choice is loading, and a pause between sets. The card sources' limits hold (sources.js spaces out the
   calls to a rate-limited host, whoever makes them).
   Preloaded sets are kept in memory only (PRE.mem): saving them would push out the sets the owner really opened (the
   saved-set store keeps 18). selectSet saves one when it's chosen. A set being fetched when it's chosen is awaited,
   not fetched twice (PRE.busy). Off: on a data-saver connection, offline, and with the dev switch `nopre` (most tests). */
const PRE={start:1200,gap:900,newest:3,perGame:6,mem:new Map(),busy:new Map(),on:false,done:false};
const preGet=ck=>PRE.mem.get(ck)||null;
const idle=()=>new Promise(r=>window.requestIdleCallback?requestIdleCallback(()=>r(),{timeout:2000}):setTimeout(r,60));
function preWanted(g,list){
  const G=GAMES[g],r=prefs.set[g],pref=G.prefer?list.filter(G.prefer):[];
  const L=[].concat(r?list.filter(s=>s.id===r.id):[],setsFor(prefs.fav,list,g),setsFor(prefs.recent,list,g),
    pref.concat(list.filter(s=>!pref.includes(s))).slice(0,PRE.newest));
  return[...new Set(L)].slice(0,PRE.perGame);
}
async function preOne(g,meta){
  const ck=cacheKey(g,meta.id);
  if(PRE.mem.has(ck)||PRE.busy.has(ck)||localStorage.getItem('bps.'+ck)!=null)return false;
  const p=GAMES[g].cards(meta,()=>{}).then(cs=>{if(Array.isArray(cs)&&cs.length)PRE.mem.set(ck,cs);return cs},()=>null);
  PRE.busy.set(ck,p);await p;PRE.busy.delete(ck);emit('preload:set',g,meta);
  return true;
}
async function preload(){
  if(PRE.on||DEV.nopre||navigator.onLine===false||(navigator.connection&&navigator.connection.saveData))return;
  PRE.on=true;await wait(PRE.start);
  const games=Object.keys(GAMES).filter(g=>!GAMES[g].fixed).sort((a,b)=>(b===st.game)-(a===st.game));   /* the game on screen first */
  const lists={};
  for(const g of games){await idle();try{lists[g]=await getSets(g)}catch{lists[g]=[]}}
  /* round-robin, so every game has its first sets before any game gets its last */
  const Q=games.map(g=>preWanted(g,lists[g]).map(m=>[g,m]));
  for(let i=0;i<PRE.perGame;i++)for(const q of Q){
    if(!q[i])continue;
    while(st.loading)await wait(300);   /* the owner's own choice goes first */
    await idle();
    if(await preOne(q[i][0],q[i][1]))await wait(PRE.gap);
  }
  PRE.done=true;emit('preload:done');
}
on('set:selected',()=>{preload()});
expose({PRE,preload});
