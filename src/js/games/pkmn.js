/* ---------- Pokémon ---------- */
/* rarity name -> tier (1 Common ... 6 Secret) */
function tierPkmn(r){r=(r||'').toLowerCase();if(!r||r==='promo')return 1;
  if(/secret|hyper|rainbow|special illustration|shiny ultra|gold|holo star|shining/.test(r))return 6;
  if(r.includes('uncommon'))return 2;if(r.includes('common'))return 1;
  if(/ultra|illustration|\bex\b|\bgx\b|\bv\b|vmax|vstar|lv\.x|legend|prime|break|amazing|radiant|\bace\b|prism|shiny|gallery|classic/.test(r))return 5;
  if(r.includes('double')||r.includes('holo'))return 4;
  if(r!=='rare')unk('pkmn',r);return 3}
GAMES.pkmn={short:'Pokémon',g:['#ff5a36','#ffb92e'],
  tier:tierPkmn,   /* rarity name -> tier */
  /* foils as printed: a foil-slot Common to Rare is a reverse holo, a Holo Rare has a smooth foil picture (bubbly "cosmos" only
     in the old sets, by the card id's prefix; owner, 2026-12-04), the big cards are etched with fine lines, and the top ones are rainbow or gold */
  box:[7,10.5,93,52.5],
  /* the window: a Holo Rare's picture; the big cards are all picture, so everything inside the border. They are also
     the ones with a fingerprint-like texture in real life */
  deep:(c,t)=>t>=5?[4.6,3.3,95.4,96.7]:t===4?[7,10.5,93,52.5]:null,
  tex:(c,t)=>t>=5?'swirl':'',
  foil(c,t){const r=(c.rarity||'').toLowerCase();if(t<4)return'reverse';
    if(t===4)return/^(base|gym|neo|ecard|ex|dp|pl|hgss|bw|pop|col|si|ru|bp|np|dpp|hsp|bwp)\d*-/.test(c.id||'')?'cosmos':'art';
    if(t===5)return'lines';
    return/gold|hyper/.test(r)?'gold':'rainbow'},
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
    return all.filter(c=>c.images).map(c=>{
      const o={
        k:c.id,id:c.id,name:c.name,num:c.number,rarity:c.rarity||'Common',tier:tierPkmn(c.rarity),img:c.images.small,imgL:c.images.large||c.images.small
      };
      if(!c.rarity)o.nr=1;
      return o
    })},
  /* the real card back (owner, 2026-12-03), loaded at runtime, never embedded: the card image host serves its clean
     640x892 back for any image it doesn't have (with a 404 status, which the <img> still shows). Bulbagarden's scan is
     sharper but refuses requests from other pages. The original CSS back in games/pkmn.css shows until it loads. */
  back:'https://images.pokemontcg.io/back.png',
  art:c=>c.img,   /* the pack wrapper shows a whole card */
  flat:1,brand:'https://upload.wikimedia.org/wikipedia/commons/1/1a/Pok%C3%A9mon_Trading_Card_Game_logo.svg',   /* Wikimedia Commons */
  /* like a real pack: art over a bright burst, curved color bands in the corners running into the crimps, a white arch
     at the top, the set's logo low down and a black band with the card count */
  wrapper:(set,f,art,T,n)=>html`
    <div class="burst"></div>${art}<div class="psw"></div><div class="parch"></div><div class="pbrand">${brandImg('pkmn')}</div>
    <i class="spk" style="left:13%;top:19%"></i>
    <i class="spk" style="left:79%;top:16%;animation-delay:-.8s"></i>
    <i class="spk" style="left:84%;top:52%;width:3.5cqw;animation-delay:-1.6s"></i>
    <i class="spk" style="left:9%;top:58%;width:3.5cqw;animation-delay:-1.1s"></i>
    <div class="plogo">${set.logo?html`<img alt="${set.name}" data-nofb data-src="${set.logo}">`:''}</div>
    <div class="pname">${set.name}</div>
    <div class="pband"><b>${n}</b><span>GAME CARDS</span><i></i></div>`
};
