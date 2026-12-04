/* ---------- Yu-Gi-Oh! ---------- */
/* Yu-Gi-Oh! set names: special products (tried last when picking a default), and products that aren't booster packs */
const YGO_SPECIAL=new RegExp(['maestros','magnificent','battles of legend','rarity collection','quarter century','anniversary','legendary',
  'collection','duelist pack','hidden arsenal','maximum gold','ghosts from','mega pack'].join('|'),'i');
const YGO_NOT_PACKS=new RegExp('('+['\\btin\\b','deck','promo','prize','tournament','sneak','participation','championship','judge','advent','gift',
  '\\bmat\\b','box set','starter'].join('|')+')','i');
/* rarity name -> tier */
function tierYgo(r){r=(r||'').toLowerCase();if(/short print/.test(r))return 1;
  if(/starlight|ghost|quarter century|secret|collector|ultimate|platinum|prismatic|grand master/.test(r))return 6;
  if(/ultra|gold/.test(r))return 5;if(/super|shatterfoil|starfoil|mosaic/.test(r))return 4;
  if(/rare/.test(r)){if(r!=='rare')unk('ygo',r);return 3}if(r&&r!=='common')unk('ygo',r);return 1}
GAMES.ygo={short:'Yu-Gi-Oh!',g:['#7a45e0','#10204a'],
  tier:tierYgo,   /* rarity name -> tier */
  /* foils as printed: Super and Ultra have a foil picture, Secret a cross-hatched one, Starfoil glints all over,
     Gold is gold, and the rarest (Starlight, Ghost...) shine over the whole card */
  box:[12,18.5,88,70.5],
  deep:(c,t)=>t>=4?[12,18.5,88,70.5]:null,
  tex:(c,t)=>t>=6?'weave':'',   /* the top rarities are embossed */
  foil(c,t){const r=(c.rarity||'').toLowerCase();if(/starfoil|shatterfoil|mosaic/.test(r))return'stars';if(/gold/.test(r))return'gold';
    if(/starlight|ghost|quarter century|ultimate|collector/.test(r))return'rainbow';if(t>=6)return'prism';return t>=4?'art':'sheen'},
  /* Default set: a core booster with Commons. Premium sets (e.g. Magnificent Maestros: Ultra and up only) make every pack all hits. */
  prefer:s=>!YGO_SPECIAL.test(s.name),
  ok:cs=>cs.some(c=>c.tier===1),
  async sets(){const j=await getJSON(API.ygSets,{timeout:45000});const today=localDate();
    return j.filter(s=>s.num_of_cards>=50&&s.tcg_date&&s.tcg_date<=today&&!YGO_NOT_PACKS.test(s.set_name))
      .sort((a,b)=>b.tcg_date.localeCompare(a.tcg_date)).map(s=>({
        id:s.set_name,name:s.set_name,date:s.tcg_date,total:s.num_of_cards,logo:s.set_image||'',sub:s.set_code
      }))},
  async cards(set,prog){prog(0,set.total);const j=await getJSON(API.ygCards(set.name),{timeout:45000});const out=[],seen=new Set();
    for(const c of j.data||[]){const im=c.card_images&&c.card_images[0];if(!im)continue;
      const ps=(c.card_sets||[]).filter(p=>p.set_name===set.name),real=ps.filter(p=>p.set_rarity&&!/^new$/i.test(p.set_rarity));
      /* "New" is a placeholder print YGOPRODeck lists next to the real ones (seen in Magnificent Maestros) */
      for(const p of real.length?real:ps){const k=c.id+'_'+(p.set_code||'')+'_'+(p.set_rarity_code||p.set_rarity);if(seen.has(k))continue;seen.add(k);
        out.push({
          k,id:c.id,name:c.name,num:p.set_code||'',rarity:p.set_rarity||'Common',tier:tierYgo(p.set_rarity),img:im.image_url,
              imgL:im.image_url,art:im.image_url_cropped||''
        })}}
    prog(out.length,out.length);return out},
  /* the real card back (owner, 2026-12-03): Yugipedia's 927x1353 TCG back, loaded at runtime, never embedded
     (YGOPRODeck's back_high.jpg was too blurry). The original CSS back in games/ygo.css shows until it loads, or if it can't. */
  back:'https://img.yugipedia.com/e/e5/Back-EN.png',
  ar:'59/86',   /* its cards are the narrower Japanese size (59 x 86 mm, not 63 x 88): the art fits the frame uncut (owner, 2026-12-04) */
  art:c=>c.art||'',   /* the cropped art */
  packClass:set=>set.logo?' printed':'',   /* the set's own image printed on the wrapper */
  flat:1,brand:'https://upload.wikimedia.org/wikipedia/commons/2/21/Yu-Gi-Oh%21.png',   /* Wikimedia Commons; the set's own pack image has the logo already */
  /* like a real pack: bare silver crimps, full-bleed art, an edition box top right, the set's name low down and the
     count bottom left. The set's own pack image, when there is one, is printed over all of it. */
  wrapper:(set,f,art,T,n)=>html`
    <div class="rays"></div>${art}<div class="shade"></div><div class="ped">ENGLISH EDITION</div><div class="p1st">1st Edition</div>
    <div class="pbrand">${brandImg('ygo')}</div>
    <div class="pname">${set.name}</div><div class="pper">${n} Cards<br>Per Pack</div>
    ${set.logo?html`<div class="print"><img alt="" data-nofb data-src="${set.logo}"></div>`:''}<div class="holo2"></div>`
};
