/* ---------- state ---------- */
const st={
  game:GAMES[prefs.game]?prefs.game:DEFAULT_GAME,set:null,tab:'open',mode:'pack',pack:null,bulk:null,loading:false,err:null,token:0,packId:0,
      artN:0,rip10:0,setList:[],bf:'all',bs:'num',keep:{}
};
const stage=$('#stage');
const setKey=s=>s.game+':'+s.id;
/* the collection a set's cards count in (a game can merge several: Chaos) */
function setCol(set){const G=GAMES[set.game];return G.col?G.col(set):COL[setKey(set)]||{}}

function renderControls(){
  $('#games').innerHTML=html`${Object.entries(GAMES).map(([k,g])=>html`
    <button class="gchip${k===st.game?' on':''}" data-g="${k}" style="--c1:${g.g[0]};--c2:${g.g[1]}"><i></i>${g.short}</button>`)}`;
  $('#setname').textContent=st.set?st.set.name:(st.pending||'Choose a set');
  $('#setbtn').title=$('#setname').textContent;   /* the full name when it's cut short */
  $('#setbtn').disabled=!!GAMES[st.game].fixed;
  document.body.dataset.game=st.game;
  document.body.style.setProperty('--ar',GAMES[st.game].ar||AR);   /* every card frame's shape (CSS aspect-ratio) */
  if(applyBack.g!==st.game){applyBack.g=st.game;applyBack(st.game)}
}
/* Card shape: width/height as CSS, 63/88 unless the game's descriptor has its own `ar`. A Chaos card keeps the shape
   of the game it comes from (arOf: an extra inline style for its frame). */
const AR='63/88';
function arNum(){const a=(GAMES[st.game].ar||AR).split('/');return a[0]/a[1]}
function arOf(c){const g=c&&c.sk&&GAMES[String(c.sk).split(':')[0]];return g&&g.ar?';--ar:'+g.ar:''}
/* Real card backs (a game's `back`), loaded at runtime from the card sources, never embedded in this file. Until one
   loads (or offline) the game's original CSS back shows (games/*.css); Noctara and Chaos keep the default back. */
function applyBack(g){
  const b=document.body,u=GAMES[g].back;b.classList.remove('realback');if(!u)return;
  IMG.src(u).then(s=>{if(!s||st.game!==g)return;const im=new Image();
    im.onload=()=>{if(st.game!==g)return;b.style.setProperty('--backimg',`url("${s}")`);b.classList.add('realback')};im.src=s});
}
function updateMute(){
  $('#mute').innerHTML=html`
    <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
      <path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor" stroke="none"/>
      ${prefs.muted?html`<path d="M17 9l5 6M22 9l-5 6"/>`:html`<path d="M16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11"/>`}
    </svg>`;
  $('#mute').setAttribute('aria-label',prefs.muted?'Unmute sounds':'Mute sounds');
}
function showLoading(msg){
  stage.innerHTML=html`
    <div class="center"><div class="spin"></div><p id="lmsg">${msg}</p>
      <p class="small dim" id="lslow" hidden>Card APIs can take a few seconds the first time. Each set is saved after it loads, so next time is instant.</p>
    </div>`;
  const tk=st.token;setTimeout(()=>{const s=$('#lslow');if(s&&tk===st.token)s.hidden=false},5000);
}
function showError(e){
  const why=e.status===429?'too many requests. Wait a minute, then retry.'
    :e.name==='AbortError'?'the request timed out.'
    :e.status===404?'the set has no cards available.'
    :e.status>=500?`the card service had a server error (HTTP ${e.status}). Try again in a minute.`
    :(e.message==='Failed to fetch'||e.name==='TypeError')
      ?'the card service could not be reached or sent an error (check your connection, or try again in a minute).'
    :(e.message||'unknown error');
  stage.innerHTML=html`
    <div class="center"><p class="err">Couldn't load cards: ${why}</p>
      <div class="actions"><button class="btn primary" data-act="retry">Retry</button>${GAMES[st.game].fixed?'':html`
        <button class="btn" data-act="openpicker">Pick another set</button>`}${panels('error:actions',st.game)}
      </div>
    </div>`;
}

const cacheKey=(game,id)=>'set.'+game+'.'+id+'.'+DV;
const loadProg=(name,tk)=>(n,t)=>{const m=$('#lmsg');if(m&&tk===st.token)m.textContent=`Loading ${name}… ${n}${t&&t!==Infinity?' / '+t:''} cards`};
/* pick: 'auto' (chosen by autoPick) or 'hand' (chosen in the set picker); saved with the remembered set. Omitted: keep meta as is. */
async function selectSet(game,meta,pick){
  const tk=++st.token;
  st.game=game;
  st.err=null;
  st.loading=true;
  st.set=null;
  st.pending=meta.name;
  st.mode='pack';
  st.pack=null;
  st.bulk=null;
  st.packId++;
  st.busy=0;
  st.rip10=0;
  renderControls();
  st.retry=()=>selectSet(game,meta,pick);
  const ck=cacheKey(game,meta.id);
  try{
    /* meta.cards: a made-up set (the dev panel's test sets) */
    const G=GAMES[game];let cards=meta.cards||(G.fixed?G.local():getCache(ck));if(cards&&!Array.isArray(cards))cards=null;
    /* preload.js: a set fetched in the background is ready in memory; one on its way is waited for, not fetched twice */
    let pre=false;
    if(!cards&&!meta.cards&&!G.fixed){
      cards=preGet(ck);
      if(!cards&&PRE.busy.has(ck)){showLoading(`Loading ${meta.name}…`);cards=await PRE.busy.get(ck)}
      pre=!!cards;
    }
    if(!cards){showLoading(`Loading ${meta.name}…`);
      cards=await G.cards(meta,loadProg(meta.name,tk));
      if(!cards.length){const e=new Error('No cards found for this set.');e.status=404;throw e}
      putCache(ck,cards);
    }else if(pre)putCache(ck,cards);   /* chosen: now it's saved like any opened set */
    if(tk!==st.token)return;
    st.set={game,id:meta.id,name:meta.name,logo:meta.logo||'',date:meta.date||'',cards};   /* date picks the Pokémon era template */
    if(!G.fixed){prefs.set[game]=pick?Object.assign({},meta,{pick}):meta;savePrefs()}
    emit('set:selected',st.set);
    st.loading=false;renderControls();renderStage();dropPack();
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
    if(!cards)cards=preGet(ck)||(PRE.busy.has(ck)?await PRE.busy.get(ck):null);   /* preloaded, or on its way */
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
  if(GAMES[g].fixed)return selectSet(g,GAMES[g].fixed);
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
act({
  retry(){st.err=null;st.retry?st.retry():chooseGame(st.game)},
  mute(){prefs.muted=!prefs.muted;savePrefs();updateMute();if(!prefs.muted){S.init();S.flip()}},
});
shortcut('c','Choose a set',()=>pressAct('openpicker'));
shortcut('m','Mute or unmute',()=>{ACT.mute()});
expose({selectSet});
