/* ---------- card sources ---------- */
async function getJSON1(url,headers,timeout){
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
const DV='v5';   /* bump when the card normalization changes, so saved set data is fetched again (v4: Magic ub; v5: art for pack fronts) */
const SCRY={Accept:'application/json'};
/* Every card-source address in one place: when a host moves, change it here. Image hosts are in IMG.noCors
   (imagecache.js), the Magic card back is BACKS in state.js, and the mocks in tests/helpers.py answer these. */
const PKGH='https://raw.githubusercontent.com/PokemonTCG/pokemon-tcg-data/master/';
const API={
  pkSets:PKGH+'sets/en.json',
  pkCards:id=>PKGH+'cards/en/'+encodeURIComponent(id)+'.json',
  pkApiSets:'https://api.pokemontcg.io/v2/sets?orderBy=-releaseDate&pageSize=250&select=id,name,series,total,releaseDate,images',
  pkApiCards:(id,page)=>`https://api.pokemontcg.io/v2/cards?q=${encodeURIComponent('set.id:'+id)}&pageSize=250&page=${page}&select=id,name,number,rarity,images`,
  sfSets:'https://api.scryfall.com/sets',
  sfSearch:id=>`https://api.scryfall.com/cards/search?q=${encodeURIComponent('e:'+id)}&unique=prints&order=set`,
  ygSets:'https://db.ygoprodeck.com/api/v7/cardsets.php',
  ygCards:name=>'https://db.ygoprodeck.com/api/v7/cardinfo.php?cardset='+encodeURIComponent(name)};
const GAMES={
  orig:{short:'Noctara',g:['#2bb39a','#14213a'],
    async sets(){return[{id:'gloam',name:'Noctara',total:150,sub:'Original set'}]},
    async cards(){return OSET.cards}},
  pkmn:{short:'Pokémon',g:['#ff5a36','#ffb92e'],
    /* Data comes from the pokemontcg.io team's own data files on GitHub (the API is built from them).
       Their API rejects every request from a file:// page (Origin: null) with a 5xx, so it's only a fallback. */
    async sets(){let L;
      try{L=await getJSON(API.pkSets,{timeout:30000});if(!Array.isArray(L))throw new Error('Unexpected set list')}
      catch(e){if(location.protocol==='file:')throw e;L=(await getJSON(API.pkApiSets,{timeout:45000})).data}
      return L.filter(s=>s.total>=60&&!/promo/i.test(s.name)).sort((a,b)=>String(b.releaseDate).localeCompare(String(a.releaseDate)))
        .map(s=>({id:s.id,name:s.name,date:(s.releaseDate||'').replace(/\//g,'-'),total:s.total,logo:(s.images&&s.images.logo)||'',sub:s.series}))},
    async cards(set,prog){let all;prog(0,set.total);
      try{all=await getJSON(API.pkCards(set.id),{timeout:45000});if(!Array.isArray(all))throw new Error('Unexpected card list')}
      catch(e){if(location.protocol==='file:')throw e;let page=1,total=Infinity;all=[];
        while(all.length<total){const j=await getJSON(API.pkApiCards(set.id,page),{timeout:60000});
          total=j.totalCount??j.count??0;all=all.concat(j.data||[]);prog(all.length,total);if(!(j.data||[]).length)break;page++}}
      prog(all.length,all.length);
      return all.filter(c=>c.images).map(c=>{const o={k:c.id,id:c.id,name:c.name,num:c.number,rarity:c.rarity||'Common',tier:tierPkmn(c.rarity),img:c.images.small,imgL:c.images.large||c.images.small};if(!c.rarity)o.nr=1;return o})}},
  mtg:{short:'Magic',g:['#c97a34','#2e1c3d'],
    /* Default set: a regular expansion, not Universes Beyond (crossovers like Star Trek). /sets has no UB flag,
       but every UB card has promo_types "universesbeyond" (checked live 2026-12-02; security_stamp doesn't tell them apart). */
    prefer:s=>s.sub==='expansion',
    check:d=>d.filter(c=>(c.promo_types||[]).includes('universesbeyond')).length<=d.length/2,
    ok:cs=>cs.filter(c=>c.ub).length<=cs.length/2,
    async sets(){const j=await getJSON(API.sfSets,{headers:SCRY});const today=localDate();
      return j.data.filter(s=>!s.digital&&['expansion','core','masters','draft_innovation'].includes(s.set_type)&&s.card_count>=80&&s.released_at&&s.released_at<=today)
        .map(s=>({id:s.code,name:s.name,date:s.released_at,total:s.card_count,logo:s.icon_svg_uri||'',sub:s.set_type.replace('_',' ')}))},
    async cards(set,prog,chk){let url=API.sfSearch(set.id),all=[],total=0;
      while(url){const j=await getJSON(url,{headers:SCRY});
        if(chk){const ok=chk(j.data||[]);chk=null;if(!ok){const e=new Error('skip');e.skip=1;throw e}}   /* auto-pick: reject a set from its first page */
        total=j.total_cards||total;all=all.concat(j.data||[]);prog(all.length,total);url=j.has_more?j.next_page:null;if(url)await wait(550)}
      all=all.filter(c=>!/\bBasic\b.*\bLand\b/.test(c.type_line||''));   /* basic lands never go in packs */
      let cs=all.filter(c=>c.booster);
      if(cs.length<40){   /* no booster data yet (new sets): keep one print per card, the lowest collector number (skips showcase/borderless/poster variants) */
        const seen=new Set();cs=all.slice().sort((a,b)=>natcmp(a.collector_number,b.collector_number)).filter(c=>!seen.has(c.name)&&seen.add(c.name))}
      return cs.map(c=>{const f=c.card_faces||[],iu=c.image_uris||(f[0]&&f[0].image_uris)||{},bu=!c.image_uris&&f[1]&&f[1].image_uris;
        const o={k:c.id,id:c.id,name:c.name,num:c.collector_number,rarity:c.rarity.charAt(0).toUpperCase()+c.rarity.slice(1),tier:tierMtg(c.rarity),img:iu.normal||iu.small,imgL:iu.large||iu.normal};
        if(iu.art_crop)o.art=iu.art_crop;if(bu){o.imgB=bu.normal||bu.small;o.imgBL=bu.large||bu.normal}if((c.promo_types||[]).includes('universesbeyond'))o.ub=1;return o}).filter(c=>c.img)}},
  ygo:{short:'Yu-Gi-Oh!',g:['#7a45e0','#10204a'],
    /* Default set: a core booster with Commons. Premium sets (e.g. Magnificent Maestros: Ultra and up only) make every pack all hits. */
    prefer:s=>!/maestros|magnificent|battles of legend|rarity collection|quarter century|anniversary|legendary|collection|duelist pack|hidden arsenal|maximum gold|ghosts from|mega pack/i.test(s.name),
    ok:cs=>cs.some(c=>c.tier===1),
    async sets(){const j=await getJSON(API.ygSets,{timeout:45000});const today=localDate();
      return j.filter(s=>s.num_of_cards>=50&&s.tcg_date&&s.tcg_date<=today&&!/(\btin\b|deck|promo|prize|tournament|sneak|participation|championship|judge|advent|gift|\bmat\b|box set|starter)/i.test(s.set_name))
        .sort((a,b)=>b.tcg_date.localeCompare(a.tcg_date)).map(s=>({id:s.set_name,name:s.set_name,date:s.tcg_date,total:s.num_of_cards,logo:s.set_image||'',sub:s.set_code}))},
    async cards(set,prog){prog(0,set.total);const j=await getJSON(API.ygCards(set.name),{timeout:45000});const out=[],seen=new Set();
      for(const c of j.data||[]){const im=c.card_images&&c.card_images[0];if(!im)continue;
        const ps=(c.card_sets||[]).filter(p=>p.set_name===set.name),real=ps.filter(p=>p.set_rarity&&!/^new$/i.test(p.set_rarity));
        /* "New" is a placeholder print YGOPRODeck lists next to the real ones (seen in Magnificent Maestros) */
        for(const p of real.length?real:ps){const k=c.id+'_'+(p.set_code||'')+'_'+(p.set_rarity_code||p.set_rarity);if(seen.has(k))continue;seen.add(k);
          out.push({k,id:c.id,name:c.name,num:p.set_code||'',rarity:p.set_rarity||'Common',tier:tierYgo(p.set_rarity),img:im.image_url,imgL:im.image_url,art:im.image_url_cropped||''})}}
      prog(out.length,out.length);return out}},
  chaos:{short:'Chaos',g:['#ff5a36','#7a45e0'],   /* mixes saved sets of every game (extras.js); never downloads */
    async sets(){return[{id:'mix',name:'Chaos',total:0,sub:'Mixed'}]},
    async cards(){return chaosCards()}}
};
async function getSets(g){
  const k='sets.'+g+'.'+DV,c=LS.get(k,null);
  if(c&&Date.now()-c.t<3*864e5)return c.list;
  try{const list=await GAMES[g].sets();if(list.length)LS.set(k,{t:Date.now(),list});return list}
  catch(e){if(c)return c.list;throw e}
}

