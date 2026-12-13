/* ---------- card sources ---------- */
/* A rate-limited host gets its calls spaced out here, whoever makes them (a set loading and one preloading at the
   same time): Scryfall allows 2 searches a second. */
const HOSTGAP={'api.scryfall.com':520},HOSTAT={};
async function hostTurn(url){
  let h='';try{h=new URL(url).host}catch{}
  const g=HOSTGAP[h];if(!g)return;
  const now=Date.now(),at=Math.max(now,(HOSTAT[h]||0)+g);HOSTAT[h]=at;
  if(at>now)await wait(at-now);
}
async function getJSON1(url,headers,timeout){
  await hostTurn(url);
  const ac=new AbortController(),to=setTimeout(()=>ac.abort(),timeout);
  try{const r=await fetch(url,{headers,signal:ac.signal});if(!r.ok){const e=new Error('HTTP '+r.status);e.status=r.status;throw e}return await r.json()}
  finally{clearTimeout(to)}
}
/* Retries on its own: once after 5 s for 429 (too many requests), up to twice for server errors (5xx) and
   network failures (a 5xx page without CORS headers also shows up as a network failure). Timeouts aren't retried. */
async function getJSON(url,{headers={},timeout=30000}={}){
  for(let n=0;;n++){
    try{return await getJSON1(url,headers,timeout)}
    catch(e){
      const s=e.status,net=e.name==='TypeError';
      const delay=s===429?(n<1?5000:0):(s>=500||net)?(n<2?[1500,4000][n]:0):0;
      if(!delay)throw e;
      const m=$('#lmsg');if(m&&!/retrying/.test(m.textContent))m.textContent+=' (retrying…)';
      await wait(delay);
    }
  }
}
const DV='v6';   /* bump when the card normalization changes, so saved set data is fetched again (v4: Magic ub; v5: art for pack fronts; v6) */
const SCRY={Accept:'application/json'};
/* Every card-source address in one place: when a host moves, change it here. Image hosts are in IMG.noCors
   (imagecache.js), the Magic card back is in games/mtg.js, and the mocks in tests/helpers.py answer these. */
const PKGH='https://raw.githubusercontent.com/PokemonTCG/pokemon-tcg-data/master/';
const API={
  pkSets:PKGH+'sets/en.json',
  pkCards:id=>PKGH+'cards/en/'+encodeURIComponent(id)+'.json',
  pkApiSets:'https://api.pokemontcg.io/v2/sets?orderBy=-releaseDate&pageSize=250&select=id,name,series,total,releaseDate,images',
  pkApiCards:(id,page)=>`https://api.pokemontcg.io/v2/cards?q=${encodeURIComponent('set.id:'+id)}&pageSize=250&page=${page}`
    +'&select=id,name,number,rarity,images',
  sfSets:'https://api.scryfall.com/sets',
  sfSearch:id=>`https://api.scryfall.com/cards/search?q=${encodeURIComponent('e:'+id)}&unique=prints&order=set`,
  ygSets:'https://db.ygoprodeck.com/api/v7/cardsets.php',
  ygCards:name=>'https://db.ygoprodeck.com/api/v7/cardinfo.php?cardset='+encodeURIComponent(name),
  gwCards:'https://api.gwent.one/?key=data&response=json&language=en'};   /* every card of the current version in one answer */
/* The games, one file each in games/ (the game chips follow the build order). A game is
     {short, g:[two chip colors], sets(), cards(set,prog,check)}
   plus, as needed:
     tier(rarity)               the real games' rarity name -> tier (1-6)
     prefer(set), check(firstPage), ok(cards)  how autoPick chooses its default set (state.js)
     fixed:{id,name}, local()   one built-in set: no set picker, nothing downloaded (Noctara, Chaos)
     art(card), artAny          the featured art on the pack wrapper (no art(): the wrapper has its own design)
     wrapper(set,f,art,T,n)     the front of its pack wrapper; packClass(set) adds classes to it
     back                       a real card back, loaded at runtime
     face(card, size)           draws the card's face itself (Noctara in code, Gwent's frame over the bare art); else its image
     ar                         its cards' shape ('59/86'), when not a trading card's 63/88
     col(set)                   the collection a set counts in (Chaos merges its sources)
     binder:false               no Binder tab for this game (Chaos)
     share:false                no "Share this pull" (Chaos: its cards come from sets the other person may not have)
     resetText                  what "Reset this set" says
     facets:[{key,label,of}]    extra Binder filters: of(card) gives the value (Noctara's element, Chaos's source set)
   Its odds are TPL[id] (odds.js), its price PRICE[id] (config.js), its look src/css/games/<id>.css. */
const GAMES={};
async function getSets(g){
  const k='sets.'+g+'.'+DV,c=LS.get(k,null);
  if(c&&Date.now()-c.t<3*864e5)return c.list;
  try{const list=await GAMES[g].sets();if(list.length)LS.set(k,{t:Date.now(),list});return list}
  catch(e){if(c)return c.list;throw e}
}

