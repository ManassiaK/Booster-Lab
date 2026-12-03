/* ---------- state ---------- */
const st={game:GAMES[prefs.game]?prefs.game:'orig',set:null,tab:'open',mode:'pack',pack:null,bulk:null,loading:false,err:null,token:0,packId:0,artN:0,rip10:0,setList:[],bf:'all',bs:'num'};
const stage=$('#stage');
const setKey=s=>s.game+':'+s.id;

function renderControls(){
  $('#games').innerHTML=Object.entries(GAMES).map(([k,g])=>`<button class="gchip${k===st.game?' on':''}" data-g="${k}" style="--c1:${g.g[0]};--c2:${g.g[1]}"><i></i>${g.short}</button>`).join('');
  $('#setname').textContent=st.set?st.set.name:(st.pending||'Choose a set');$('#setbtn').title=$('#setname').textContent;   /* the full name when it's cut short */
  $('#setbtn').disabled=st.game==='orig'||st.game==='chaos';
  document.body.dataset.game=st.game;
  if(applyBack.g!==st.game){applyBack.g=st.game;applyBack(st.game)}
}
/* Real card backs, loaded at runtime from the card sources (never embedded in this file). Magic: Scryfall's
   standard back (the card_back_id on nearly every card). Yu-Gi-Oh! and Pokémon use original CSS backs
   in their game's colors; Noctara keeps the default back. */
const BACKS={mtg:'https://backs.scryfall.io/normal/0/a/0aeebaf5-8c7d-4636-9e82-8c27447861f7.jpg'};   /* YGOPRODeck's back_high.jpg was too blurry: YGO uses an original CSS back */
function applyBack(g){
  const b=document.body,u=BACKS[g];b.classList.remove('realback');if(!u)return;
  IMG.src(u).then(s=>{if(!s||st.game!==g)return;const im=new Image();
    im.onload=()=>{if(st.game!==g)return;b.style.setProperty('--backimg',`url("${s}")`);b.classList.add('realback')};im.src=s});
}
function updateMute(){
  $('#mute').innerHTML=`<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor" stroke="none"/>${prefs.muted?'<path d="M17 9l5 6M22 9l-5 6"/>':'<path d="M16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11"/>'}</svg>`;
  $('#mute').setAttribute('aria-label',prefs.muted?'Unmute sounds':'Mute sounds');
}
function showLoading(msg){
  stage.innerHTML=`<div class="center"><div class="spin"></div><p id="lmsg">${esc(msg)}</p><p class="small dim" id="lslow" hidden>Card APIs can take a few seconds the first time. Each set is saved after it loads, so next time is instant.</p></div>`;
  const tk=st.token;setTimeout(()=>{const s=$('#lslow');if(s&&tk===st.token)s.hidden=false},5000);
}
function showError(e){
  const why=e.status===429?'too many requests. Wait a minute, then retry.':e.name==='AbortError'?'the request timed out.':e.status===404?'the set has no cards available.':e.status>=500?`the card service had a server error (HTTP ${e.status}). Try again in a minute.`:(e.message==='Failed to fetch'||e.name==='TypeError')?'the card service could not be reached or sent an error (check your connection, or try again in a minute).':(e.message||'unknown error');
  stage.innerHTML=`<div class="center"><p class="err">Couldn't load cards: ${esc(why)}</p><div class="actions"><button class="btn primary" data-act="retry">Retry</button>${st.game!=='orig'?'<button class="btn" data-act="openpicker">Pick another set</button><button class="btn" data-act="goorig">Play Noctara (offline)</button>':''}</div></div>`;
}

const cacheKey=(game,id)=>'set.'+game+'.'+id+'.'+DV;
const loadProg=(name,tk)=>(n,t)=>{const m=$('#lmsg');if(m&&tk===st.token)m.textContent=`Loading ${name}… ${n}${t&&t!==Infinity?' / '+t:''} cards`};
/* pick: 'auto' (chosen by autoPick) or 'hand' (chosen in the set picker); saved with the remembered set. Omitted: keep meta as is. */
async function selectSet(game,meta,pick){
  const tk=++st.token;st.game=game;st.err=null;st.loading=true;st.set=null;st.pending=meta.name;st.mode='pack';st.pack=null;st.bulk=null;st.packId++;st.busy=0;st.rip10=0;renderControls();
  st.retry=()=>selectSet(game,meta,pick);
  const ck=cacheKey(game,meta.id);
  try{
    let cards=game==='orig'?OSET.cards:game==='chaos'?chaosCards():getCache(ck);if(cards&&!Array.isArray(cards))cards=null;
    if(!cards){showLoading(`Loading ${meta.name}…`);
      cards=await GAMES[game].cards(meta,loadProg(meta.name,tk));
      if(!cards.length){const e=new Error('No cards found for this set.');e.status=404;throw e}
      putCache(ck,cards);
    }
    if(tk!==st.token)return;
    st.set={game,id:meta.id,name:meta.name,logo:meta.logo||'',date:meta.date||'',cards};   /* date picks the Pokémon era template */
    if(game!=='orig'&&game!=='chaos'){prefs.set[game]=pick?Object.assign({},meta,{pick}):meta;savePrefs()}
    st.loading=false;renderControls();renderStage();
  }catch(e){if(tk!==st.token)return;st.loading=false;st.err=e;renderControls();showError(e)}
}
/* No remembered set: pick a normal one, newest first. Sets passing GAMES[g].prefer are tried first; GAMES[g].check can
   reject a set from its first API page and GAMES[g].ok from its cards. At most 3 tries, else the first candidate. */
async function autoPick(g,tk){
  const G=GAMES[g],list=await getSets(g);if(!list.length)throw new Error('No sets found.');
  const pref=G.prefer?list.filter(G.prefer):[],cands=pref.concat(list.filter(s=>!pref.includes(s)));
  if(!G.ok)return cands[0];
  for(const m of cands.slice(0,3)){
    if(tk!==st.token)return null;
    const ck=cacheKey(g,m.id);let cards=getCache(ck);if(cards&&!Array.isArray(cards))cards=null;
    if(!cards){showLoading(`Loading ${m.name}…`);
      try{cards=await G.cards(m,loadProg(m.name,tk),G.check)}
      catch(e){if(!e.skip)throw e;await wait(550);continue}   /* keeps Scryfall under 2 searches/second */
      if(tk!==st.token)return null;
      if(cards.length)putCache(ck,cards)}
    if(cards.length&&G.ok(cards))return m;
  }
  return cands[0];
}
async function chooseGame(g){
  st.game=g;prefs.game=g;savePrefs();st.set=null;st.pending='';renderControls();
  if(g==='orig')return selectSet('orig',{id:'gloam',name:'Noctara'});
  if(g==='chaos')return selectSet('chaos',{id:'mix',name:'Chaos'});
  const tk=++st.token;st.retry=()=>chooseGame(g);
  let r=prefs.set[g];
  if(r&&!r.pick){   /* remembered before v2, when the default was simply the newest set: if it still is, pick again with the new rules */
    let list=null;try{list=await getSets(g)}catch{}
    if(tk!==st.token)return;
    if(list&&list[0]&&list[0].id===r.id)r=null;else{r=Object.assign({},r,{pick:'hand'});prefs.set[g]=r;savePrefs()}
  }
  if(r)return selectSet(g,r);
  st.loading=true;showLoading('Fetching the set list…');
  try{const m=await autoPick(g,tk);if(!m||tk!==st.token)return;selectSet(g,m,'auto')}
  catch(e){if(tk!==st.token)return;st.loading=false;st.err=e;showError(e)}
}

