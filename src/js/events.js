/* ---------- events ---------- */
/* One listener per kind of event for the whole page. Button actions come from act({...}) in each feature's file, and
   input handlers from onInput(...) (hooks.js). */
const runInput=live=>e=>{   /* 'change' runs the plain handlers, 'input' (every keystroke) the live ones */
  const i=e.target;if(!i.matches)return;
  for(const[sel,fn,lv]of INPUTS)if(lv===live&&i.matches(sel)){fn(i);return}
};
document.addEventListener('change',runInput(false));
document.addEventListener('input',runInput(true));
document.addEventListener('click',e=>{
  const z=$('#zoom'),p=$('#picker');
  if(e.target===z){z.hidden=true;return}
  if(e.target===p){p.hidden=true;return}
  const gc=e.target.closest('.gchip');if(gc){if(gc.dataset.g!==st.game||st.err)chooseGame(gc.dataset.g);return}
  const tb=e.target.closest('[data-tab]');if(tb){setTab(tb.dataset.tab);return}
  const sb=e.target.closest('[data-set]');if(sb){const s=st.setList.find(x=>x.id===sb.dataset.set);p.hidden=true;if(s)selectSet(st.game,s,'hand');return}
  const a=e.target.closest('[data-act]');if(a){const f=ACT[a.dataset.act];if(f)f(a,e);return}
  if(e.target.closest('#pack')){openPack();return}
  const sl=e.target.closest('.slot');
  if(sl&&st.pack){
    if(stackTap(sl))return;
    const en=st.pack[+sl.dataset.i];
    if(sl.dataset.state==='down'){
      S.init();
      flipSlot(sl,en,false)
    }else if(sl._skip)sl._skip();   /* building up to its turn: a second click cuts the pause */
    else if(sl.dataset.state==='up')zoom(en.c,en.foil,sl);
    return
  }
  if(e.target.closest('[data-best]')){zoomBest();return}
  const k=e.target.closest('[data-k]');
  if(k&&st.set){const c=st.set.cards.find(x=>x.k===k.dataset.k);if(c)zoom(c,k.dataset.foil?true:c.tier>=4,k)}
});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){closeAll();return}
  if(e.key==='Tab'){trapTab(e);return}
  if(arrowNav(e)){e.preventDefault();return}
  if(e.key===' '&&st.mode==='bulk'&&!st.bulkDone&&st.tab==='open'&&!e.target.closest('input,textarea,select,button')){
    e.preventDefault();
    finishBulk(st.packId);
    return
  }
  if((e.key==='Enter'||e.key===' ')&&(e.target.matches('.slot,.bc[data-k]')||e.target.id==='pack')){e.preventDefault();e.target.click();return}
  runShortcut(e);   /* the features' single-key shortcuts (shortcuts.js) */
});
/* hidden window mid Open 10: finish quietly (timers are throttled in the background anyway) */
document.addEventListener('visibilitychange',()=>{if(document.hidden&&st.mode==='bulk'&&!st.bulkDone)finishBulk(st.packId,true)});
window.__bps=Object.assign(TEST,{
  GOD,canGod,chaosCards,packHTMLFor:set=>packHTML(set,null,1,false),UNK,cleanData,buildPack,expected,expectedMix,packTypes,packType,
      cardChance,TPL,OSET,tierPkmn,tierMtg,tierYgo,GAMES,st,byTier,zoom,packArt,renderPack,S,FX,revealAll,
      force,DEV,html,raw,on,emit,allowed,panel,panels,setCol,priceC,localDate,prefs,TIERS,packSize
});

