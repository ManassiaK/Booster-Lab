/* ---------- GWENT: The Witcher Card Game ---------- */
/* Card data and art come from gwent.one's public API (api.gwent.one, key "data": "no limits", "please cache your
   results"). One request returns every card of the current game version (about 1.5 MB), so it's fetched once a visit
   (GW.all) and each set is cut from it; the set list and each set's cards are then saved like the other games'. The art
   is served by gwent.one without CORS headers, so it loads as a plain <img>, like Yu-Gi-Oh!'s. The pictures are the
   bare art, by art id (its /image/card/…/cid/ renders by card id are missing for some cards, checked live 2026-12-12):
   the frame (bronze or gold, the faction's color, power, provision, name) is drawn here (gwFace).
   A Gwent pack is a keg: 5 cards. Premium (animated) cards are the foils. */
IMG.noCors.add('gwent.one');
const GW={all:null};
const GWIMG='https://gwent.one/image/';
/* the sets as the data names them -> what the keg says, when the expansion came out (newest first in the picker) and
   the picker's subtitle. A set name the data adds later is listed as it is, first. The starter cards ("Unmillable")
   count as Base Set; NonOwnable cards (tokens, spawned cards), leader abilities and stratagems never come in kegs. */
const GW_SETS={BaseSet:['Base Set','2018-10-23','Base set'],Thronebreaker:['Thronebreaker','2018-10-23','Bonus cards'],
  CrimsonCurse:['Crimson Curse','2019-03-28'],Novigrad:['Novigrad','2019-06-28'],'Iron Judgment':['Iron Judgment','2019-10-02'],
  'Merchants of Ofir':['Merchants of Ofir','2019-12-10'],'Master Mirror':['Master Mirror','2020-06-30'],
  'Way of the Witcher':['Way of the Witcher','2020-12-08'],'Price of Power':['Price of Power','2021-06-08'],
  'Cursed Toad':['Cursed Toad','2022-06-07'],Uroboros:['Uroboros','2023-06-06']};
/* faction -> [frame color, bright accent, name as written] */
const GW_FACT={Neutral:['#6b6253','#e3d4ae','Neutral'],Monster:['#8c1f1f','#ff9a84','Monsters'],Nilfgaard:['#24222a','#d9b65c','Nilfgaard'],
  'Northern Realms':['#24478f','#9fc3ff','Northern Realms'],Scoiatael:['#3c6b2a','#bde07f','Scoia\'tael'],
  Skellige:['#4f2b84','#cdaaff','Skellige'],Syndicate:['#a86512','#ffd47a','Syndicate']};
const GW_ORDER=Object.keys(GW_FACT);
const GW_GLYPH={Special:'✦',Artifact:'⚙'};   /* the power badge of a card with no power */
/* rarity -> tier: Gwent has four. Epic is Epic; Legendary is the Ultra of a keg (about 1 keg in 5) */
function tierGwent(r){const t={common:1,rare:3,epic:4,legendary:5}[(r||'').toLowerCase()];if(!t)unk('gwent',String(r));return t||1}
async function gwAll(){
  if(!GW.all)GW.all=getJSON(API.gwCards,{timeout:60000}).then(j=>{
    const L=Object.values((j&&j.response)||{});if(!L.length)throw new Error('No cards in the Gwent data');return L
  }).catch(e=>{GW.all=null;throw e});
  return GW.all;
}
const gwOwn=c=>{const a=c.attributes||{};return a.set!=='NonOwnable'&&/^(Unit|Special|Artifact)$/.test(a.type)};
const gwSetOf=c=>c.attributes.set==='Unmillable'?'BaseSet':c.attributes.set;
/* the card frame over the art: bronze or gold like the real cards, the faction's color along the edge, the power (or a
   glyph for specials and artifacts) top left, the provision cost bottom left, and the name on a dark band */
function gwFace(c,size){
  const F=GW_FACT[c.fa];if(!F)return null;const unit=c.ty==='Unit';
  return html`
    <div class="gc ${c.gold?'gold':'bronze'}" style="--fc:${F[0]};--fk:${F[1]}">
      <img class="ci" alt="${c.name}" draggable="false" data-src="${size==='zoom'?(c.imgL||c.img):c.img}">
      <div class="gfr"></div>
      <div class="gpw${unit?'':' gsp'}">${unit?c.pw:GW_GLYPH[c.ty]||'✦'}</div>
      ${c.pv?html`<div class="gpv">${c.pv}</div>`:''}
      <div class="gnm"><b>${c.name}</b>${c.cat?html`<span>${c.cat}</span>`:''}</div>
    </div>`;
}
GAMES.gwent={short:'Gwent',g:['#d4a84a','#3b1511'],
  tier:tierGwent,   /* rarity name -> tier */
  /* premium cards are animated in the game: the Epics get etched lines, the Legendaries a rainbow wash */
  foil:(c,t)=>t>=5?'rainbow':t>=4?'lines':'sheen',
  tex:(c,t)=>t>=5?'weave':'',
  ar:'150/215',   /* the art's own shape, a little narrower than a trading card */
  face:gwFace,   /* the frame is drawn here: the pictures are the bare art */
  facets:[{key:'fa',label:'Faction',of:c=>(GW_FACT[c.fa]||[])[2]||c.fa},{key:'ty',label:'Type',of:c=>c.ty}],   /* Binder filters */
  prefer:s=>s.id==='BaseSet',   /* the default set: the Base Set, the one every player starts from */
  async sets(){
    const all=await gwAll(),n={};
    for(const c of all)if(gwOwn(c)){const s=gwSetOf(c);n[s]=(n[s]||0)+1}
    return Object.keys(n).map(id=>{const m=GW_SETS[id]||[id,''];return{id,name:m[0],date:m[1],total:n[id],logo:'',sub:m[2]||'Expansion'}})
      .filter(s=>s.total>=20).sort((a,b)=>(b.date||'9').localeCompare(a.date||'9'));
  },
  async cards(set,prog){
    prog(0,set.total);const all=await gwAll();
    const L=all.filter(c=>gwOwn(c)&&gwSetOf(c)===set.id),ord=c=>{const i=GW_ORDER.indexOf(c.attributes.faction);return i<0?9:i};
    L.sort((a,b)=>ord(a)-ord(b)||b.attributes.provision-a.attributes.provision||a.name.localeCompare(b.name));
    prog(L.length,L.length);
    return L.map((c,i)=>{const a=c.attributes,o={
      k:'gw'+c.id.card,id:c.id.card,name:c.name,num:String(i+1),rarity:a.rarity,tier:tierGwent(a.rarity),
      img:GWIMG+'gwent/assets/card/art/medium/'+c.id.art+'.jpg',imgL:GWIMG+'gwent/assets/card/art/high/'+c.id.art+'.jpg',
      fa:a.faction,ty:a.type,pv:a.provision,cat:c.category||''
    };
      if(a.type==='Unit')o.pw=a.power;if(a.color==='Gold')o.gold=1;return o});
  },
  art:c=>c.img,   /* the keg's window shows a card's art */
  flat:1,
  /* a keg: oak staves under three iron hoops, the game's name burnt in at the top, the featured art in an arched
     window, the set's name on a brass plaque and the count below. (No logo: the game's name is just lettered.) */
  wrapper:(set,f,art,T,n)=>html`
    <div class="wood"></div><div class="hoop h1"></div><div class="hoop h2"></div><div class="hoop h3"></div>
    <div class="gtitle">GWENT</div><div class="gwin">${art}</div>
    <div class="plaque"><div class="pname">${set.name}</div></div>
    <div class="psub">${n} CARD ${T.name.toUpperCase()}</div>`
};
achievement({g:'Games',id:'gwent',icon:'🛢️',name:'Tap the keg',desc:'Open a Gwent keg.',
  test:X=>Object.keys(X.S.sets).some(k=>k.startsWith('gwent:')&&(X.S.sets[k].packs||0)>0)});
