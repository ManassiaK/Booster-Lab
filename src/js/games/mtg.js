/* ---------- Magic: The Gathering ---------- */
/* rarity -> tier */
function tierMtg(r){const t={common:1,uncommon:2,rare:3,mythic:5,special:6,bonus:6}[r];if(!t)unk('mtg',String(r));return t||1}
GAMES.mtg={short:'Magic',g:['#c97a34','#2e1c3d'],
  tier:tierMtg,   /* rarity name -> tier */
  foil:(c,t)=>t>=6?'lines':'sheen',   /* a traditional foil: one smooth rainbow over the whole card; specials look etched */
  /* the window: the art box; fa (full art or borderless): everything inside the edge */
  deep:(c,t)=>t<4?null:c.fa?[4.2,3.2,95.8,96.8]:[7.6,11.3,92.4,55.4],
  /* Default set: a regular expansion, not Universes Beyond (crossovers like Star Trek). /sets has no UB flag,
     but every UB card has promo_types "universesbeyond" (checked live 2026-12-02; security_stamp doesn't tell them apart). */
  prefer:s=>s.sub==='expansion',
  check:d=>d.filter(c=>(c.promo_types||[]).includes('universesbeyond')).length<=d.length/2,
  ok:cs=>cs.filter(c=>c.ub).length<=cs.length/2,
  async sets(){const j=await getJSON(API.sfSets,{headers:SCRY});const today=localDate();
    const types=['expansion','core','masters','draft_innovation'];
    return j.data.filter(s=>!s.digital&&types.includes(s.set_type)&&s.card_count>=80&&s.released_at&&s.released_at<=today)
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
      const o={
        k:c.id,id:c.id,name:c.name,num:c.collector_number,rarity:c.rarity.charAt(0).toUpperCase()+c.rarity.slice(1),
            tier:tierMtg(c.rarity),img:iu.normal||iu.small,imgL:iu.large||iu.normal
      };
      if(iu.art_crop)o.art=iu.art_crop;
      if(c.full_art||c.border_color==='borderless')o.fa=1;
      if(bu){
        o.imgB=bu.normal||bu.small;
        o.imgBL=bu.large||bu.normal
      }if((c.promo_types||[]).includes('universesbeyond'))o.ub=1;
      return o}).filter(c=>c.img)},
  /* the real card back: Scryfall's standard back (the card_back_id on nearly every card), loaded at runtime */
  back:'https://backs.scryfall.io/normal/0/a/0aeebaf5-8c7d-4636-9e82-8c27447861f7.jpg',
  art:c=>c.art||'',   /* the art crop */
  photo2:1,   /* PACKIMG has two photos per set: [Play or Draft, Collector] */
  flat:1,brand:'https://upload.wikimedia.org/wikipedia/commons/a/ad/Magic_the_Gathering_2017.svg',   /* Wikimedia Commons */
  /* like a real pack: a matte wrapper in one color taken from the art, the count top left, the set symbol in a disc top
     right, the art in the middle fading into the wrapper, the set's name and a band with the pack type */
  wrapper:(set,f,art,T)=>html`
    ${f&&f.u?html`<div class="tint"><img alt="" data-nofb data-src="${f.u}"></div>`:''}<div class="vig"></div>${art}<div class="pbrand">${brandImg('mtg')}</div>
    <div class="pmed">${set.logo?html`<i class="picon" data-mask="${set.logo}"></i>`:''}</div>
    <div class="pname">${set.name}</div><div class="ptype">${T.name.toUpperCase()}</div>`
};
