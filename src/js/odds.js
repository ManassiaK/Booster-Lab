/* ---------- rarity tiers ---------- */
const TIERS=[null,'Common','Uncommon','Rare','Epic','Ultra','Secret'];
/* Rarity names the tier functions don't recognize (a new set's "Mega Shiny Rare"...) get a fallback tier and are counted
   here, per game (each game's tier function is in games/<id>.js): UNK.pkmn['mega shiny rare'] = cards. The live test
   reports them, so a new name gets mapped on purpose. */
const UNK={},unk=(g,r)=>{const m=UNK[g]||(UNK[g]={});m[r]=(m[r]||0)+1};   /* tier 4 was 'Holo' until 2026-12-03 (owner: "a foil Holo" read confusingly) */

/* ---------- pack templates (approximate odds; edit freely) ----------
   Each game has a list of pack types. Templates without `pick` are chosen automatically: the first whose `test(set)`
   passes (Pokémon by the set's release date, Yu-Gi-Oh! premium by its rarities); one without a test is the fallback.
   Templates with `pick:1` are extra choices the player can switch to (Collector packs), remembered per game in
   prefs.ptype, each with its own default price.
   `box`: packs in a booster box of this type (box.js; BOX.size if unset). `gone:1` marks a removed type: no longer offered, but packs already opened
   with it still count at its own odds (expectedMix). Slots: n cards drawn from tier weights w; foil:1 marks a foil slot. */
const TPL={
  pkmn:[   /* newest era first; a set with no date counts as the newest */
    {id:'sv',name:'Booster',box:36,era:'Scarlet & Violet era',test:s=>!s.date||s.date>='2023-03-31',
      slots:[{n:4,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{1:50,2:35,3:15},foil:1},{n:1,w:{1:40,2:30,3:14,5:11,6:5},foil:1},{n:1,w:{3:66,4:22,5:9,6:3}}]},
    {id:'swsh',name:'Booster',box:36,era:'Sun & Moon to Sword & Shield era',test:s=>s.date>='2017-02-03',
      slots:[{n:5,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{1:50,2:35,3:15},foil:1},{n:1,w:{3:58,4:24,5:14,6:4}}]},
    {id:'dpxy',name:'Booster',box:36,era:'Diamond & Pearl to XY era',test:s=>s.date>='2007-05-23',
      slots:[{n:5,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{1:55,2:30,3:15},foil:1},{n:1,w:{3:62,4:26,5:10,6:2}}]},
    {id:'ex',name:'Booster',box:36,era:'EX era',test:s=>s.date>='2003-06-18',
      slots:[{n:5,w:{1:1}},{n:2,w:{2:1}},{n:1,w:{1:55,2:30,3:15},foil:1},{n:1,w:{3:65,4:25,5:9,6:1}}]},
    {id:'wotc',name:'Booster',box:36,era:'Vintage era (1999–2003)',
      slots:[{n:7,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{3:66,4:32,5:1,6:1}}]}],
  mtg:[
    {
      id:'play',name:'Play Booster',box:36,slots:[{n:6,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{1:40,2:35,3:20,5:4,6:1}},{n:1,w:{1:60,2:25,3:11,5:3,
          6:1},foil:1},{n:1,w:{3:86,5:13,6:1}}]
    },
    {id:'collector',name:'Collector Booster',pick:1,price:24.99,box:12,
      slots:[{n:4,w:{1:1},foil:1},{n:3,w:{2:1},foil:1},{n:3,w:{2:40,3:50,5:8,6:2}},{n:2,w:{3:86,5:13,6:1}},{n:2,w:{3:80,5:17,6:3},
          foil:1},{n:1,w:{3:78,5:18,6:4},foil:1}]}],   /* 15 cards: ~5.6 rares, ~1 mythic */
  ygo:[   /* premium sets (Ultra and up only, e.g. Battles of Legend): 4 hits and a Secret slot */
    {id:'premium',name:'Premium pack',era:'Premium',test:s=>!(byTier(s)[1]||[]).length,
      slots:[{n:4,w:{4:55,5:45},foil:1},{n:1,w:{5:30,6:70},foil:1}]},
    {id:'core',name:'Booster',slots:[{n:7,w:{1:1}},{n:1,w:{3:1}},{n:1,w:{4:70,5:20,6:10},foil:1}]}],
  orig:[
    {
      id:'booster',name:'Booster',slots:[{n:4,w:{1:1}},{n:2,w:{2:1}},{n:1,w:{2:40,3:40,4:20},foil:1},{n:1,w:{3:58,4:24,5:14,6:4}}]
    },   /* 8 cards (owner, 2026-12-04: one fewer Common and Uncommon; the foil and rare slots are unchanged, so the
            hits per pack are too). Secret 4% (was 5, Ultra 13) since 2026-12-03 */
    {id:'booster10',name:'Booster',pick:1,gone:1,   /* the 10-card pack before that: packs already opened keep its odds (STEPS[4]) */
      slots:[{n:5,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{2:40,3:40,4:20},foil:1},{n:1,w:{3:58,4:24,5:14,6:4}}]},
    {id:'collector',name:'Collector pack',pick:1,gone:1,   /* removed 2026-12-03 (owner); kept for packs already opened */
      slots:[{n:2,w:{3:60,4:40},foil:1},{n:2,w:{4:70,5:30},foil:1},{n:1,w:{5:75,6:25},foil:1}]}],
  gwent:[   /* a keg: 5 cards, at least one Rare, and the fifth is picked from three (so it leans up); 20 kegs to a bundle */
    {id:'keg',name:'Keg',box:20,slots:[{n:3,w:{1:70,3:24,4:5,5:1}},{n:1,w:{3:70,4:24,5:6}},{n:1,w:{3:58,4:30,5:12}}]},
    {id:'premium',name:'Premium Keg',pick:1,price:2.99,box:20,   /* every card premium (animated): the foils here */
      slots:[{n:3,w:{1:70,3:24,4:5,5:1},foil:1},{n:1,w:{3:70,4:24,5:6},foil:1},{n:1,w:{3:58,4:30,5:12},foil:1}]}],
  chaos:[   /* drawn from every mixed set at once, so a bigger set turns up more often */
    {id:'chaos',name:'Chaos pack',slots:[{n:5,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{2:30,3:45,4:25},foil:1},{n:1,w:{3:55,4:25,5:15,6:5}}]}]
};
/* The pack types a set offers (the automatic one first), and the one in use (the player's pick for this game, if offered). */
const picks=g=>TPL[g].filter(t=>t.pick&&!t.gone);   /* the pack types a player can switch to in a game */
function packTypes(set){const L=TPL[set.game];return[L.find(t=>!t.pick&&(!t.test||t.test(set)))||L[0],...picks(set.game)]}
function packType(set){const L=packTypes(set),id=(prefs.ptype||{})[set.game];return L.find(t=>t.id===id)||L[0]}
const packSize=t=>t.slots.reduce((a,s)=>a+s.n,0);
function byTier(set){if(set._by)return set._by;const b={};for(const c of set.cards)(b[c.tier]||(b[c.tier]=[])).push(c);return set._by=b}
function slotDist(w,by){
  let tot=0;const d={};
  for(const t in w)if(by[t]&&by[t].length){d[t]=w[t];tot+=w[t]}
  if(!tot){
    let avg=0,s=0;for(const t in w){avg+=t*w[t];s+=w[t]}avg/=s;
    const av=Object.keys(by).map(Number).filter(t=>by[t].length);if(!av.length)return{};
    av.sort((a,b)=>Math.abs(a-avg)-Math.abs(b-avg)||a-b);return{[av[0]]:1};
  }
  for(const t in d)d[t]/=tot;return d;
}
function roll(d){let r=Math.random(),last;for(const t in d){last=t;if((r-=d[t])<=0)return+t}return+last}
/* God pack: about 1 pack in 500 has nothing below Epic, every card foil, same size as the pack. Only in sets that have
   Epic, Ultra or Secret cards. expected() and cardChance() include it, so the odds stay honest. */
const GOD=1/500,GODW={4:50,5:35,6:15};
/* only where a whole pack of different Epic-or-better cards exists */
const canGod=(set,type)=>{const by=byTier(set);return[4,5,6].reduce((a,t)=>a+((by[t]||[]).length),0)>=packSize(type)};
const godType=type=>type._god||(type._god={id:type.id+'-god',name:type.name,slots:[{n:packSize(type),w:GODW,foil:1}]});
function buildPack(set,type=packType(set),god=(devTake('god')||Math.random()<GOD)&&canGod(set,type)){
  const by=byTier(set),used=new Set(),out=[];if(god)type=godType(type);
  for(const s of type.slots){const d=slotDist(s.w,by);
    for(let i=0;i<s.n;i++){let t=roll(d);if(!t)continue;let pool=by[t],fresh=pool.filter(c=>!used.has(c.k));
      if(!fresh.length){   /* this rarity ran out: roll again among the slot's rarities that still have unused cards */
        const left={};let tot=0;for(const r in d)if(by[r].some(c=>!used.has(c.k))){left[r]=d[r];tot+=d[r]}
        if(tot){for(const r in left)left[r]/=tot;t=roll(left);pool=by[t];fresh=pool.filter(c=>!used.has(c.k))}else fresh=pool}
      const c=fresh[Math.random()*fresh.length|0];used.add(c.k);out.push({c,t,foil:!!s.foil||t>=4,i:out.length})}}
  out.sort((a,b)=>a.t-b.t||(a.foil-b.foil)||a.i-b.i);if(god)out.god=true;return out;
}
function expSlots(set,slots){const by=byTier(set),e={};for(const s of slots){const d=slotDist(s.w,by);for(const t in d)e[t]=(e[t]||0)+d[t]*s.n}return e}
function expected(set,type=packType(set)){
  const a=expSlots(set,type.slots),g=canGod(set,type)?GOD:0;if(!g)return a;
  const b=expSlots(set,godType(type).slots),e={};for(const t of new Set([...Object.keys(a),...Object.keys(b)]))e[t]=(1-g)*(a[t]||0)+g*(b[t]||0);return e}
/* Expected pulls per pack averaged over the pack types actually opened in this set (ss.pt counts the picked types;
   the rest were the automatic one). No packs yet: the type in use. */
function expectedMix(set,ss){
  const L=packTypes(set),pt=(ss&&ss.pt)||{},n=(ss&&ss.packs)||0;if(!n)return expected(set);
  const e={};let rest=n;
  for(const t of TPL[set.game].filter(t=>t.pick)){   /* removed types too */
    const k=Math.min(rest,pt[t.id]||0);rest-=k;if(k)for(const[r,v]of Object.entries(expected(set,t)))e[r]=(e[r]||0)+v*k/n}
  if(rest)for(const[r,v]of Object.entries(expected(set,L[0])))e[r]=(e[r]||0)+v*rest/n;
  return e;
}
/* Chance that one pack holds a given card. Cards never repeat within a pack (unless a tier runs out), so it's the
   expected number of copies: for each slot, P(the slot rolls the card's tier) / cards of that tier. */
function cardChance(set,c,type=packType(set)){const by=byTier(set),N=(by[c.tier]||[]).length;if(!N)return 0;
  const one=slots=>{let p=0;for(const s of slots)p+=s.n*(slotDist(s.w,by)[c.tier]||0)/N;return Math.min(1,p)};
  const g=canGod(set,type)?GOD:0;return(1-g)*one(type.slots)+(g?g*one(godType(type).slots):0)}
