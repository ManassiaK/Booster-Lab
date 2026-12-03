/* ---------- storage ---------- */
const LS={
  get(k,d){try{const v=localStorage.getItem('bps.'+k);return v==null?d:JSON.parse(v)}catch{return d}},
  set(k,v){try{localStorage.setItem('bps.'+k,JSON.stringify(v));return true}catch{return false}},
  del(k){try{localStorage.removeItem('bps.'+k)}catch{}}
};
const freshStats=()=>({packs:0,cards:0,best:null,sets:{},cents:0,dry:{packs:0,cents:0},days:{},longest:0,bestPack:null});
/* saved data of the wrong shape (a broken or hand-edited save) falls back to the defaults instead of breaking the app */
const isObj=v=>!!v&&typeof v==='object'&&!Array.isArray(v),obj=v=>isObj(v)?v:{};
/* Hypothetical spend, just for fun. Default USD prices (checked 2026-12-02): Pokémon 4.49 (booster MSRP), Magic 5.49 (Play Booster
   MSRP; Universes Beyond can be 6.99, so there's a per-set price), Yu-Gi-Oh! 4.49 (core booster MSRP), Noctara 3.99 (made up).
   Overrides: prefs.prices[game], prefs.setPrice[setKey]. Spend is added in cents when a pack opens, so edits only affect later packs.
   STATS.cents and STATS.sets[sk].cents: total spend. STATS.dry: packs and cents since the last pack with a Secret (unk: started counting at the v2 backfill). */
const PRICE={pkmn:4.49,mtg:5.49,ygo:4.49,orig:3.99,chaos:4.99};   /* chaos: made up, a little over the average */
const USD=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'}),money=c=>USD.format((c||0)/100);

/* Saved data is {schema, col, stats, prefs}: bps.schema, bps.col, bps.stats and bps.prefs in localStorage, and the same
   fields in a backup file. cleanData() is the one way in, for both: it fixes wrong shapes, then runs the numbered
   migration steps from the save's version up to SCHEMA. When the saved shape changes: bump SCHEMA, add STEPS[n]
   (it turns a version n-1 save into version n, in place), and add an old-save fixture to the legacy test.
   Not here: the set-pick upgrade in chooseGame (it needs the network) and cached card data (DV, see start). */
const SCHEMA=3;
const STEPS={
  2(d){   /* v1 = stats saved before v2: backfill each set's spend at the default price for its game */
    let t=0,sec=0;for(const[sk,ss]of Object.entries(d.stats.sets)){ss.cents=(ss.packs||0)*Math.round((PRICE[ss.game||sk.split(':')[0]]||0)*100);t+=ss.cents;sec+=(ss.tiers||{})[6]||0}
    d.stats.cents=t;d.stats.dry=sec?{packs:0,cents:0,unk:1}:{packs:d.stats.packs||0,cents:t}},
  3(d){   /* the original set was renamed Gloamreach -> Noctara (2026-12-03): the names saved in stats follow (its key orig:gloam stays) */
    const s=d.stats,ss=s.sets['orig:gloam'];if(isObj(ss))ss.name='Noctara';
    for(const k of['best','bestPack'])if(isObj(s[k])&&s[k].set==='Gloamreach')s[k].set='Noctara'}
};
function cleanData(raw){
  const d=obj(raw),col=obj(d.col);let stats=d.stats;if(!isObj(stats)||!isObj(stats.sets))stats=freshStats();
  const p=Object.assign({muted:false,game:'orig'},obj(d.prefs));if(!isObj(p.set))p.set={};if(!['normal','fast','instant'].includes(p.o10))delete p.o10;
  for(const k of['prices','setPrice','backup','ptype','chase','wallet'])if(k in p&&!isObj(p[k]))delete p[k];
  if(p.wallet){const w=p.wallet,int=v=>Number.isInteger(v)&&v>=0;if(!int(w.bal))w.bal=0;if(!int(w.daily))w.daily=0;if(typeof w.last!=='string')w.last=''}   /* prefs.wallet: {bal, daily, last} in cents */
  /* prefs.ptype: {game: pack type id}; prefs.chase: {setKey: {k, n, got?}} (optional, so no schema step) */
  if(p.ptype)for(const g in p.ptype)if(typeof p.ptype[g]!=='string')delete p.ptype[g];
  if(p.chase)for(const sk in p.chase){const c=p.chase[sk];if(!isObj(c)||typeof c.k!=='string')delete p.chase[sk];else{c.n=Number.isInteger(c.n)&&c.n>0?c.n:0;if(c.got!=null&&typeof c.got!=='string')delete c.got}}
  const v=Number.isInteger(d.schema)&&d.schema>0?d.schema:stats.cents==null?1:2,   /* saves from before schema numbers were v1 or v2 */out={col,stats,prefs:p};
  for(let n=v+1;n<=SCHEMA;n++)STEPS[n](out);
  return Object.assign(out,{schema:Math.max(v,SCHEMA),migrated:v<SCHEMA})}
const D0=cleanData({schema:LS.get('schema',null),col:LS.get('col',{}),stats:LS.get('stats',null),prefs:LS.get('prefs',{})});
let COL=D0.col,STATS=D0.stats;const prefs=D0.prefs;
const save=()=>{LS.set('col',COL);LS.set('stats',STATS)};
const savePrefs=()=>LS.set('prefs',prefs);
if(D0.migrated)save();if(LS.get('schema',null)!==D0.schema)LS.set('schema',D0.schema);
/* A picked pack type (Collector) has its own price: prefs.prices['mtg-collector'] or the type's default. The per-set price is for the regular pack. */
function priceC(game,sk,type){
  if(type&&type.pick){const v=(prefs.prices||{})[game+'-'+type.id];return Math.round((v??type.price??0)*100)}
  const sp=(prefs.setPrice||{})[sk],gp=(prefs.prices||{})[game];return Math.round((sp??gp??PRICE[game]??0)*100)}
/* the price input keys: 'mtg' or 'mtg-collector' */
function keyPrice(key){const[g,id]=key.split('-');return priceC(g,'',id&&TPL[g]?TPL[g].find(t=>t.id===id):null)}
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

