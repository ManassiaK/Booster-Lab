/* ---------- storage ---------- */
const LS={
  get(k,d){try{const v=localStorage.getItem('bps.'+k);return v==null?d:JSON.parse(v)}catch{return d}},
  set(k,v){try{localStorage.setItem('bps.'+k,JSON.stringify(v));return true}catch{return false}},
  del(k){try{localStorage.removeItem('bps.'+k)}catch{}}
};
const freshStats=()=>({packs:0,cards:0,best:null,sets:{},cents:0,dry:{packs:0,cents:0},days:{},longest:0,bestPack:null});
/* saved data of the wrong shape (a broken or hand-edited save) falls back to the defaults instead of breaking the app */
const isObj=v=>!!v&&typeof v==='object'&&!Array.isArray(v),obj=v=>isObj(v)?v:{};
let COL=obj(LS.get('col',{})), STATS=LS.get('stats',null);if(!isObj(STATS)||!isObj(STATS.sets))STATS=freshStats();
const prefs=Object.assign({muted:false,game:'orig'},obj(LS.get('prefs',{})));if(!isObj(prefs.set))prefs.set={};if(!['normal','fast','instant'].includes(prefs.o10))delete prefs.o10;
for(const k of['prices','setPrice'])if(k in prefs&&!isObj(prefs[k]))delete prefs[k];
const save=()=>{LS.set('col',COL);LS.set('stats',STATS)};
const savePrefs=()=>LS.set('prefs',prefs);
/* Hypothetical spend, just for fun. Default USD prices (checked 2026-12-02): Pokémon 4.49 (booster MSRP), Magic 5.49 (Play Booster
   MSRP; Universes Beyond can be 6.99, so there's a per-set price), Yu-Gi-Oh! 4.49 (core booster MSRP), Gloamreach 3.99 (made up).
   Overrides: prefs.prices[game], prefs.setPrice[setKey]. Spend is added in cents when a pack opens, so edits only affect later packs.
   STATS.cents and STATS.sets[sk].cents: total spend. STATS.dry: packs and cents since the last pack with a Secret (unk: started counting at the v2 backfill). */
const PRICE={pkmn:4.49,mtg:5.49,ygo:4.49,orig:3.99};
const USD=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'}),money=c=>USD.format((c||0)/100);
function priceC(game,sk){const sp=(prefs.setPrice||{})[sk],gp=(prefs.prices||{})[game];return Math.round((sp??gp??PRICE[game]??0)*100)}
if(STATS.cents==null){   /* stats saved before v2: backfill each set's spend at the default price for its game */
  let t=0,sec=0;for(const[sk,ss]of Object.entries(STATS.sets||{})){ss.cents=(ss.packs||0)*Math.round((PRICE[ss.game||sk.split(':')[0]]||0)*100);t+=ss.cents;sec+=(ss.tiers||{})[6]||0}
  STATS.cents=t;STATS.dry=sec?{packs:0,cents:0,unk:1}:{packs:STATS.packs||0,cents:t};save()}
function getCache(k){const v=LS.get(k,null);if(v){const idx=obj(LS.get('cidx',{}));idx[k]=Date.now();LS.set('cidx',idx)}return v}
function putCache(k,v){
  const idx=obj(LS.get('cidx',{}));idx[k]=Date.now();
  let keys=Object.keys(idx).filter(x=>x!==k).sort((a,b)=>idx[a]-idx[b]);
  while(keys.length>17){const o=keys.shift();LS.del(o);delete idx[o]}
  for(let i=0;i<10;i++){
    if(LS.set(k,v)){LS.set('cidx',idx);return}
    const o=keys.shift();if(!o)break;LS.del(o);delete idx[o];
  }
}

