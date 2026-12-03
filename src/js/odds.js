/* ---------- rarity tiers ---------- */
const TIERS=[null,'Common','Uncommon','Rare','Epic','Ultra','Secret'];
/* Rarity names the tier functions don't recognize (a new set's "Mega Shiny Rare"...) get a fallback tier and are counted
   here, per game: UNK.pkmn['mega shiny rare'] = cards. The live test reports them, so a new name gets mapped on purpose. */
const UNK={},unk=(g,r)=>{const m=UNK[g]||(UNK[g]={});m[r]=(m[r]||0)+1};   /* tier 4 was 'Holo' until 2026-12-03 (owner: "a foil Holo" read confusingly) */
function tierPkmn(r){r=(r||'').toLowerCase();if(!r||r==='promo')return 1;
  if(/secret|hyper|rainbow|special illustration|shiny ultra|gold|holo star|shining/.test(r))return 6;
  if(r.includes('uncommon'))return 2;if(r.includes('common'))return 1;
  if(/ultra|illustration|\bex\b|\bgx\b|\bv\b|vmax|vstar|lv\.x|legend|prime|break|amazing|radiant|\bace\b|prism|shiny|gallery|classic/.test(r))return 5;
  if(r.includes('double')||r.includes('holo'))return 4;
  if(r!=='rare')unk('pkmn',r);return 3}
function tierMtg(r){const t={common:1,uncommon:2,rare:3,mythic:5,special:6,bonus:6}[r];if(!t)unk('mtg',String(r));return t||1}
function tierYgo(r){r=(r||'').toLowerCase();if(/short print/.test(r))return 1;
  if(/starlight|ghost|quarter century|secret|collector|ultimate|platinum|prismatic|grand master/.test(r))return 6;
  if(/ultra|gold/.test(r))return 5;if(/super|shatterfoil|starfoil|mosaic/.test(r))return 4;
  if(/rare/.test(r)){if(r!=='rare')unk('ygo',r);return 3}if(r&&r!=='common')unk('ygo',r);return 1}

/* ---------- pack templates (approximate odds; edit freely) ---------- */
const TPL={
  pkmn:[{n:4,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{1:50,2:35,3:15},foil:1},{n:1,w:{1:40,2:30,3:14,5:11,6:5},foil:1},{n:1,w:{3:66,4:22,5:9,6:3}}],
  mtg:[{n:6,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{1:40,2:35,3:20,5:4,6:1}},{n:1,w:{1:60,2:25,3:11,5:3,6:1},foil:1},{n:1,w:{3:86,5:13,6:1}}],
  ygo:[{n:7,w:{1:1}},{n:1,w:{3:1}},{n:1,w:{4:70,5:20,6:10},foil:1}],
  orig:[{n:5,w:{1:1}},{n:3,w:{2:1}},{n:1,w:{2:40,3:40,4:20},foil:1},{n:1,w:{3:58,4:24,5:14,6:4}}]   /* Secret 4% (was 5, Ultra 13) since 2026-12-03 */
};
const packSize=g=>TPL[g].reduce((a,s)=>a+s.n,0);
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
function buildPack(set){
  const by=byTier(set),used=new Set(),out=[];
  for(const s of TPL[set.game]){const d=slotDist(s.w,by);
    for(let i=0;i<s.n;i++){const t=roll(d);if(!t)continue;const pool=by[t];let fresh=pool.filter(c=>!used.has(c.k));if(!fresh.length)fresh=pool;
      const c=fresh[Math.random()*fresh.length|0];used.add(c.k);out.push({c,t,foil:!!s.foil||t>=4,i:out.length})}}
  return out.sort((a,b)=>a.t-b.t||(a.foil-b.foil)||a.i-b.i);
}
function expected(set){const by=byTier(set),e={};for(const s of TPL[set.game]){const d=slotDist(s.w,by);for(const t in d)e[t]=(e[t]||0)+d[t]*s.n}return e}

