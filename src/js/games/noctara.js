/* ---------- original set: Noctara (called Gloamreach until 2026-12-03; its set id stays 'gloam', so keys and saves are unchanged) ---------- */
const ELEM={
  Ember:{c:['#ff8a3d','#5a120c'],k:'#ffd2a8'},Tide:{c:['#38c6f0','#0a2350'],k:'#c9f3ff'},
  Grove:{c:['#86d96b','#123820'],k:'#e0ffd0'},Storm:{c:['#ffd84a','#2c2266'],k:'#fff7c2'},
  Umbra:{c:['#a27fe0','#0e0a1c'],k:'#e4d6ff'},Lumen:{c:['#ffe9a3','#a8701c'],k:'#ffffff'}
};
const ODATA={
  Ember:['Cinderwick Fox|Beast','Ashling Scout|Spirit','Kiln Beetle|Insect','Smolder Moth|Insect','Charcoal Imp|Fiend',
      'Forge-Tender|Artisan','Blazeback Boar|Beast','Ember Choir|Spirit','Pyre Warden|Knight','The Last Kindling|Relic',
      'Furnace-Heart Drake|Dragon','Sunmaw, the Red Hunger|Titan','Sunmaw Ascendant|Titan','Sparkling Newt|Beast','Coal Urchin|Fiend',
      'Hearth Mouse|Beast','Bellows Golem|Construct','Cinder Monk|Mage','Lava Strider|Beast','Flarecrest Hawk|Bird','Brazier Knight|Knight',
      'Phoenix Hatchling|Bird','Magma Leviathan|Dragon','Ignis, the Ninth Flame|Titan','Crown of Cinders|Relic',
      /* added 2026-12-03 (o151-o250) */
      'Tinder Gecko|Beast','Wickling|Spirit','Ashfeather Wren|Bird','Clinker Crab|Crustacean','Scorchling|Fiend',
      'Kindle Priest|Mage','Ember Courier|Wanderer','Slagback Tortoise|Beast','Bonfire Dancer|Spirit','Crucible Smith|Artisan',
      'Flamewing Gryphon|Beast','Searing Lancer|Knight','Hearthfire Matron|Mage','Caldera Wyrm|Dragon','Pyroclast Colossus|Giant',
      'Vesperra, Ember Queen|Titan','The Undying Coal|Relic'],
  Tide:['Brinefin|Fish','Kelp Lurker|Horror','Tidepool Sprite|Spirit','Saltglass Crab|Crustacean','Fogbell Ray|Fish',
      'Drowned Bellringer|Spirit','Current Weaver|Mage','Pearl Diver|Wanderer','Leviathan Calf|Beast','Abyssal Lantern|Relic',
      'Moonwake Serpent|Dragon','Thalassa, Deep Mother|Titan','The Sunken Crown|Relic','Driftling|Spirit','Barnacle Hermit|Crustacean',
      'Gullwing Pup|Bird','Riptide Eel|Fish','Coral Sentinel|Construct','Mistveil Siren|Spirit','Wavebreaker Captain|Wanderer',
      'Tidecaller Oracle|Mage','Glasswater Kraken|Horror','Maelstrom Wyrm|Dragon','Nereth, Tide Unbound|Titan','The Drowned Bell|Relic',
      /* added 2026-12-03 (o151-o250) */
      'Ripplet|Spirit','Sandpiper Chick|Bird','Bubbler Snail|Beast','Inkcap Squid|Fish','Shoal Minnow|Fish',
      'Netmender|Wanderer','Lighthouse Keeper|Keeper','Brackish Toad|Beast','Seafoam Nymph|Spirit','Harpoon Corsair|Wanderer',
      'Reefback Turtle|Beast','Undertow Witch|Mage','Stormsurge Narwhal|Beast','Trenchlight Angler|Horror',
      'Tsunari Leviathan|Dragon','Okeanis, Pearl Empress|Titan','The Tideglass Chalice|Relic'],
  Grove:['Mossling|Spirit','Thornback Hare|Beast','Sporecap|Fungus','Barkskin Toad|Beast','Seedwhisper|Spirit','Rootcaller|Druid',
      'Hollow Stag|Beast','Bramble Knight|Knight','Elder Sap|Treant','Verdant Colossus|Giant','Bloomtide Dryad|Spirit',
      'Yggra, Heartwood|Titan','The First Seed|Relic','Acorn Imp|Fiend','Fernback Snail|Beast','Lichen Moth|Insect','Briar Wolf|Beast',
      'Mushroom Hermit|Druid','Vine Archer|Ranger','Oakshield Warden|Knight','Petal Witch|Mage','Ancient Bloom|Spirit',
      'Thornwood Behemoth|Giant','Sylvara, Green Queen|Titan','Heart of the Forest|Relic',
      /* added 2026-12-03 (o151-o250) */
      'Pollen Mite|Insect','Twigling|Treant','Burrow Mole|Beast','Clover Sprite|Spirit','Puffball|Fungus',
      'Hedge Warden|Ranger','Mossback Badger|Beast','Herbal Apothecary|Druid','Willow Wisp|Spirit','Ironbark Treant|Treant',
      'Thistle Lancer|Knight','Grove Shaman|Druid','Rotwood Hydra|Beast','Canopy Leviathan|Dragon','Overgrowth Titan|Giant',
      'Verdessa, Mother of Roots|Titan','The Evergreen Throne|Relic'],
  Storm:['Static Wisp|Spirit','Gale Finch|Bird','Sparkjaw|Beast','Thunder Pup|Beast','Cloudskipper|Wanderer','Stormglass Sage|Mage',
      'Volt Lancer|Knight','Squall Rider|Wanderer','Tempest Roc|Bird','Eye of the Gale|Relic','Skyrend Wyvern|Dragon',
      'Raikan, Storm Sovereign|Titan',"Heaven's Fracture|Omen",'Drizzle Imp|Fiend','Cloud Lamb|Beast','Rumble Toad|Beast',
      'Windmill Golem|Construct','Hailstone Brute|Giant','Lightning Lark|Bird','Thunderclap Monk|Mage','Galeblade Duelist|Knight',
      'Cyclone Djinn|Spirit','Aether Thunderbird|Bird','Voltara, Sky Empress|Titan','The Silent Thunder|Omen',
      /* added 2026-12-03 (o151-o250) */
      'Breeze Kit|Beast','Pinwheel Sprite|Spirit','Sleet Beetle|Insect','Drafty Owlet|Bird','Crackle Mouse|Beast',
      'Kite Courier|Wanderer','Barometer Golem|Construct','Hail Monk|Mage','Gust Hound|Beast','Stormcaller Shaman|Mage',
      'Thunderhoof Ram|Beast','Lightning Knight|Knight','Monsoon Djinn|Spirit','Supercell Wyrm|Dragon','Skybreaker Colossus|Giant',
      'Zephyra, Wind Sovereign|Titan','The Shattered Sky|Omen'],
  Umbra:['Gloomkin|Fiend','Hollow Wisp|Spirit','Dusk Rat|Beast','Murk Leech|Horror','Candle Thief|Rogue','Veil Witch|Mage',
      'Grave Lantern|Relic','Night Hound|Beast','Ossuary Knight|Knight','The Pale Choir|Spirit','Eclipse Wraith|Spirit',
      'Morrow, Lord of Dusk|Titan','The Unlit Door|Omen','Ink Sprite|Spirit','Cobweb Crawler|Insect','Mothwing Bat|Beast',
      'Shade Duelist|Rogue','Hexed Doll|Construct','Fogbound Ferryman|Spirit','Bone Oracle|Mage','Midnight Assassin|Rogue',
      'Nightmare Steed|Beast','Void Leviathan|Horror','Nox, the Hollow King|Titan','The Last Shadow|Omen',
      /* added 2026-12-03 (o151-o250) */
      'Murkling|Fiend','Dread Moth|Insect','Gutter Crow|Bird','Shadow Pup|Beast','Dimlight Wisp|Spirit',
      'Crypt Keeper|Keeper','Hush Witch|Mage','Rattlebone|Construct','Lantern Snatcher|Rogue','Wraith Knight|Knight',
      'Dreamthief|Rogue','Hollow Bishop|Mage','Gloom Basilisk|Beast','Abyss Shepherd|Horror','Nightfall Wyrm|Dragon',
      'Somnus, the Dreaming Dark|Titan'],
  Lumen:['Glimmerkit|Beast','Halo Moth|Insect','Prism Sprite|Spirit','Dawn Sparrow|Bird','Lantern Page|Squire','Radiant Squire|Knight',
      'Mirror Nun|Mage','Starwell Keeper|Keeper','Aurora Stag|Beast','Choir of Morning|Spirit','Solace, Gilded Angel|Angel',
      'Aurel, Crown of Noon|Titan','The Endless Morning|Omen','Sunbeam Kit|Beast','Dewdrop Fairy|Spirit','Candle Chick|Bird',
      'Gleam Archer|Ranger','Halo Scribe|Keeper','Brightmane Lion|Beast','Dawnbreaker Paladin|Knight','Seraph Cantor|Angel',
      'Starborn Pegasus|Beast','Sunforged Dragon|Dragon','Lux, the Morning Star|Titan','Crown of First Light|Relic',
      /* added 2026-12-03 (o151-o250) */
      'Firefly Sprite|Spirit','Gilded Beetle|Insect','Sunny Duckling|Bird','Lightfoot Hare|Beast','Shimmer Wisp|Spirit',
      'Bell Ringer|Keeper','Dawn Courier|Squire','Glowcap Pixie|Spirit','Mirror Hound|Beast','Solar Monk|Mage',
      'Lightbinder Knight|Knight','Starlit Unicorn|Beast','Prism Archon|Angel','Daybreak Phoenix|Bird','Celestial Wyrm|Dragon',
      'Elysia, Light Eternal|Titan']
};
const OFLAV={
  Ember:['It remembers every fire it ever started.','Warmth, given freely, is still a kind of hunger.',
      'The ash tells you where it has been.','Feed it once and it follows you home.'],
  Tide:['The tide keeps what the shore forgets.','Listen closely: the deep is counting.','Salt in the wound, salt in the song.',
      'Every wave is a door that closes.'],
  Grove:['Patience is the oldest kind of power.','Where it walks, the moss writes its name.','Roots hold the memory of every rain.',
      'Nothing here is dead. Only waiting.'],
  Storm:['You hear it a heartbeat after it hits.','The sky does not apologize.','It rides the air like a rumor.','Static on the tongue, thunder in the bones.'],
  Umbra:['Every candle has a shadow that waits for it.','It only exists when you stop looking.',
      'The dark is not empty. It is full of listening.','Some doors are locked from the other side.'],
  Lumen:['It hums when the sun comes up.','Light remembers the shape of everything it touched.',
      'Even the smallest spark argues with the night.','Dawn is not gentle. It is relentless.']
};
const OTIER=[1,1,1,1,1,2,2,2,3,3,4,5,6,1,1,1,2,2,2,3,3,4,5,5,6, 1,1,1,1,1,2,2,2,2,3,3,3,4,5,5,6,6],
  OSYM=['','●','◆','★','★','★★','★★★'];
/* 250 cards (owner, 2026-12-03): Ember, Tide, Grove and Storm have 42 (13 C, 10 U, 7 R, 3 Epic, 5 Ultra, 4 Secret),
   Umbra and Lumen 41 (3 Secrets). Card keys are o<id>: ids 1-78 are the original cards (their old numbering; saved
   collections use them, never change it), 79-150 were added first, 151-250 next (each element's 26th card on, in element
   order). The printed number orders the set like a real one: by element, then rarity, with the Secrets last (past /228). */
const OSET=(()=>{const cards=[];let n=0,sec=72,ei=0,more=150;
  for(const el in ODATA){ODATA[el].forEach((s,i)=>{const[name,type]=s.split('|'),tier=OTIER[i],r=rng(hash(name));
    const id=i<13?(tier===6?++sec:++n):i<25?78+ei*12+i-12:++more;
    cards.push({
      k:'o'+id,id:'o'+id,name,type,el,tier,rarity:TIERS[tier],i,ei,flavor:OFLAV[el][hash(name)%4],pw:1+Math.floor(r()*3)+tier,
          gd:1+Math.floor(r()*3)+Math.floor(tier/2),cost:Math.min(7,1+Math.floor(r()*2)+Math.ceil(tier/2))
    })});
    ei++}
  const main=cards.filter(c=>c.tier<6).length;
  cards.sort((a,b)=>(a.tier===6)-(b.tier===6)||a.ei-b.ei||a.tier-b.tier||a.i-b.i).forEach((c,j)=>{c.num=String(j+1).padStart(3,'0');c.numL=c.num+'/'+main});
  return{game:'orig',id:'gloam',name:'Noctara',logo:'',cards}})();
let artN=0;
function oArt(c){
  const r=rng(hash(c.name)+7),E=ELEM[c.el],a=E.c[0],b=E.c[1],id='g'+(artN++),t=c.tier;
  /* plain strings, not html``: only numbers and the element's own colors go in, and this runs for every Noctara card */
  let s=`<svg viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs>`
    +`<linearGradient id="${id}a" x1="0" y1="0" x2="${r().toFixed(2)}" y2="1">`
    +`<stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`
    +`<radialGradient id="${id}b" cx="50%" cy="44%" r="45%"><stop offset="0" stop-color="${E.k}" stop-opacity=".9"/>`
    +`<stop offset="1" stop-color="${E.k}" stop-opacity="0"/></radialGradient></defs><rect width="100" height="100" fill="url(#${id}a)"/>`;
  for(let i=0,k=14+t*6;i<k;i++)
    s+=`<circle cx="${(r()*100).toFixed(1)}" cy="${(r()*70).toFixed(1)}" r="${(.3+r()*1.1).toFixed(2)}" fill="${E.k}" opacity="${(.3+r()*.6).toFixed(2)}"/>`;
  s+=`<circle cx="50" cy="44" r="${30+t*3}" fill="url(#${id}b)" opacity="${(.35+t*.08).toFixed(2)}"/>`;
  if(t>=4){
    const k=8+t*2;
    for(let i=0;i<k;i++){
      const g=i/k*Math.PI*2+r()*.2,l=34+r()*24;
      s+=`<line x1="50" y1="44" x2="${(50+Math.cos(g)*l).toFixed(1)}" y2="${(44+Math.sin(g)*l).toFixed(1)}" stroke="${E.k}" stroke-width=".5" opacity=".45"/>`
    }
  }
  for(let j=0,rings=1+Math.min(t,5);j<rings;j++){const sides=3+Math.floor(r()*6),rad=7+j*5.5,rot=r()*Math.PI*2,pts=[];
    for(let i=0;i<sides;i++){const g=rot+i/sides*Math.PI*2;pts.push((50+Math.cos(g)*rad).toFixed(1)+','+(44+Math.sin(g)*rad).toFixed(1))}
    s+=`<polygon points="${pts.join(' ')}" fill="none" stroke="${j%2?E.k:'#fff'}" stroke-width="${(1.4-j*.15).toFixed(2)}" opacity="${(.9-j*.1).toFixed(2)}"/>`}
  s+=`<circle cx="50" cy="44" r="${(3+t*.6).toFixed(1)}" fill="#fff"/><circle cx="50" cy="44" r="${(1.4+t*.3).toFixed(1)}" fill="${a}"/>`;
  let p='M0 100 L0 '+(76+r()*8).toFixed(1);
  for(let x=8;x<=100;x+=8)p+=` L${x} ${(70+r()*16).toFixed(1)}`;
  s+=`<path d="${p} L100 100Z" fill="${b}" opacity=".85"/>`;
  p='M0 100 L0 '+(86+r()*6).toFixed(1);for(let x=6;x<=100;x+=6)p+=` L${x} ${(82+r()*10).toFixed(1)}`;s+=`<path d="${p} L100 100Z" fill="#000" opacity=".35"/>`;
  return s+'</svg>';
}
function oFace(c){const E=ELEM[c.el];
  return html`
    <div class="oc ot${c.tier}${c.tier===6?' full':''}" style="--a:${E.c[0]};--b:${E.c[1]};--k:${E.k}">
      <div class="oh"><b>${c.name}</b><span class="ocost">${c.cost}</span></div>
      <div class="oart">${raw(oArt(c))}</div><div class="oty">${c.el} · ${c.type}</div><div class="otx">${c.flavor}</div>
      <div class="of"><span>${c.numL}</span><span class="osym">${OSYM[c.tier]}</span><span>${c.pw}/${c.gd}</span></div>
    </div>`}
GAMES.orig={short:'Noctara',g:['#2bb39a','#14213a'],
  fixed:{id:'gloam',name:'Noctara'},local:()=>OSET.cards,
  face:c=>oFace(c),   /* the cards are drawn in code */
  tex:(c,t)=>t>=5?'weave':'',
  foil:(c,t)=>['sheen','sheen','sheen','sheen','stars','lines','rainbow'][t]||'sheen',
  facets:[{key:'el',label:'Element',of:c=>c.el},{key:'type',label:'Type',of:c=>c.type}],   /* Binder filters */
  async sets(){return[{id:'gloam',name:'Noctara',total:OSET.cards.length,sub:'Original set'}]},
  async cards(){return OSET.cards},
  art:()=>'',artAny:true,   /* the wrapper draws one of the set's cards itself, so any card will do */
  flat:1,   /* straight-cut crimps, like the real games (owner, 2026-12-04) */
  wrapper(set,f,art,T,n){
    const r=rng(hash(set.name)),c=f&&f.c,stars=[];
    for(let i=0;i<46;i++)stars.push(html`
      <circle cx="${(r()*100).toFixed(1)}" cy="${(r()*180).toFixed(1)}" r="${(.15+r()*.45).toFixed(2)}" fill="#cfeee8" opacity="${(.2+r()*.6).toFixed(2)}"/>`);
    const sig=c?{name:c.name,el:c.el,tier:Math.max(5,c.tier)}:{name:set.name+' pack',el:'Umbra',tier:5};
    return html`
      <svg class="stars" viewBox="0 0 100 180" preserveAspectRatio="none" aria-hidden="true">${stars}</svg>
      <div class="emb"></div><div class="sig">${raw(oArt(sig))}</div>
      <div class="pname">${set.name}</div><div class="psub">${n} CARD BOOSTER</div>`;
  }
};
/* when a real game's set won't load, offer Noctara: it needs no connection */
panel('error:actions',{order:10,html:g=>g==='orig'?'':html`<button class="btn" data-act="goorig">Play Noctara (offline)</button>`});
act({goorig(){chooseGame('orig')}});
achievement({g:'Collection',id:'element',o:60,icon:'🔥',name:'Elemental',desc:'Own every Noctara card of one element.',
  test:()=>{const c=COL['orig:gloam']||{};return Object.keys(ELEM).some(el=>OSET.cards.filter(x=>x.el===el).every(x=>c[x.k]))}});
