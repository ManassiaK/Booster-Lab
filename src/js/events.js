/* ---------- events ---------- */
const ACT={
  open:openPack,open10,
  export:exportData,import:importData,
  another(){st.mode='pack';st.pack=null;st.bulk=null;st.packId++;st.busy=0;renderStage()},
  openpicker:openPicker,closepicker(){$('#picker').hidden=true},closezoom(){$('#zoom').hidden=true},
  zflip(b){const z=$('#zoom'),c=st.zc,img=$('.zface img.ci',z),zc=$('.zcard',z);if(!c||!c.imgB||!img||zc.classList.contains('zturn'))return;
    st.zback=!st.zback;b.setAttribute('aria-pressed',st.zback);S.init();S.flip();zc.classList.add('zturn');
    setTimeout(()=>{IMG.set(img,st.zback?(c.imgBL||c.imgB):(c.imgL||c.img));zc.classList.remove('zturn')},reduced?0:200)},
  retry(){st.err=null;st.retry?st.retry():chooseGame(st.game)},goorig(){chooseGame('orig')},
  mute(){prefs.muted=!prefs.muted;savePrefs();updateMute();if(!prefs.muted){S.init();S.flip()}},
  seg(b){st[b.dataset.key]=b.dataset.val;renderBinder()},
  skip10(){finishBulk(st.packId)},
  skiprip(){if(performance.now()-(st.rip10At||0)>400)endRip10(st.rip10)},   /* not the 2nd click of the double-click that started it */
  o10speed(b){prefs.o10=b.dataset.val;savePrefs();$$('[data-act=o10speed]').forEach(x=>x.classList.toggle('on',x.dataset.val===prefs.o10));if(!O10[prefs.o10])finishBulk(st.packId)},
  ptype(b){if(st.busy||!st.set)return;const p=prefs.ptype||(prefs.ptype={});p[st.game]=b.dataset.val;savePrefs();if(st.tab==='open'&&st.mode==='pack')renderPack()},
  chase(){const c=st.zc;if(!c||!st.set)return;setChase(c);zoom(c,st.zfoil);if(st.tab==='binder')renderBinder();else if(st.tab==='open'&&st.mode==='pack'&&!st.busy)renderPack();const b=$('#zoom [data-act=chase]');if(b)b.focus()},
  unchase(){if(!st.set||st.busy)return;delete (prefs.chase||{})[setKey(st.set)];savePrefs();renderPack()},
  chasebinder(){st.bf='all';setTab('binder')},
  walleton(){prefs.wallet={bal:WALLET.start,daily:WALLET.daily,last:localDate()};savePrefs();st.walletOpen=true;renderStats()},
  walletadd(){if(!prefs.wallet)return;prefs.wallet.bal+=WALLET.add;savePrefs();st.walletOpen=true;renderStats()},
  walletoff(){delete prefs.wallet;savePrefs();st.walletOpen=true;renderStats()},
  resetprices(){delete prefs.prices;delete prefs.setPrice;savePrefs();st.pricesOpen=true;renderStats()},
  async resetset(){if(!await ask('Reset this set?',st.set.game==='chaos'?'This clears your Chaos pack stats. Cards you pulled stay in their own sets.':`This clears your ${st.set.name} collection and its stats. Card data stays saved.`,'Reset set'))return;
    const sk=setKey(st.set),ss=STATS.sets[sk];if(ss){STATS.packs=Math.max(0,STATS.packs-ss.packs);STATS.cards=Math.max(0,STATS.cards-(ss.cards||0));STATS.cents=Math.max(0,(STATS.cents||0)-(ss.cents||0))}
    delete COL[sk];delete STATS.sets[sk];if(STATS.best&&STATS.best.sk===sk)STATS.best=null;if(STATS.bestPack&&STATS.bestPack.sk===sk)STATS.bestPack=null;save();renderStage()},
  async clearimgs(){if(!await ask('Clear saved images?','Card images saved in this browser are deleted. Your collection stays; images download again when you next see them.','Clear images'))return;
    await clearImages();renderStage()},
  async clearsets(){if(!await ask('Clear saved set data?','Saved card lists and set lists are deleted. Your collection stays; each set downloads again the next time you open it.','Clear set data'))return;
    for(const k of setKeys())try{localStorage.removeItem(k)}catch{}LS.del('cidx');renderStage()},
  async resetall(){if(!await ask('Reset everything?','This clears every collection, all stats and your best pull. Saved card data and images stay, so sets still load fast.','Reset everything'))return;
    COL={};STATS=freshStats();save();st.pack=null;st.bulk=null;st.mode='pack';st.packId++;st.busy=0;renderStage()}
};
/* Price editor (Stats): saves on change; empty means "use the default" (game) or "use the game price" (this set) */
document.addEventListener('change',e=>{
  const i=e.target;if(!i.matches)return;
  if(i.matches('[data-wallet]')&&prefs.wallet){const n=parseFloat(i.value);prefs.wallet.daily=isNaN(n)?0:Math.round(Math.min(999,Math.max(0,n))*100);i.value=(prefs.wallet.daily/100).toFixed(2);savePrefs();return}
  if(!i.matches('[data-price],[data-setprice]'))return;
  const n=parseFloat(i.value),v=i.value.trim()===''||isNaN(n)?null:Math.min(999,Math.max(0,Math.round(n*100)/100));
  if(i.dataset.price){const g=i.dataset.price,p=prefs.prices||(prefs.prices={});if(v==null)delete p[g];else p[g]=v;i.value=(keyPrice(g)/100).toFixed(2);
    const si=$('[data-setprice]');if(si&&st.set&&st.set.game===g)si.placeholder=i.value}
  else if(st.set){const s=prefs.setPrice||(prefs.setPrice={}),sk=setKey(st.set);if(v==null)delete s[sk];else s[sk]=v;i.value=v==null?'':v.toFixed(2)}
  savePrefs();const m=$('#psaved');if(m)m.textContent='Saved.';
});
document.addEventListener('toggle',e=>{const d=e.target;if(!d.matches)return;if(d.matches('.wallet'))st.walletOpen=d.open;else if(d.matches('.prices'))st.pricesOpen=d.open},true);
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
  if(sl&&st.pack){const en=st.pack[+sl.dataset.i];if(sl.dataset.state==='down'){S.init();flipSlot(sl,en,false)}else if(sl.dataset.state==='up')zoom(en.c,en.foil);return}
  if(e.target.closest('[data-best]')){zoomBest();return}
  const k=e.target.closest('[data-k]');
  if(k&&st.set){const c=st.set.cards.find(x=>x.k===k.dataset.k);if(c)zoom(c,k.dataset.foil?true:c.tier>=4)}
});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){closeAll();return}
  if(e.key==='Tab'){trapTab(e);return}
  if(arrowNav(e)){e.preventDefault();return}
  if(e.key===' '&&st.mode==='bulk'&&!st.bulkDone&&st.tab==='open'&&!e.target.closest('input,textarea,select,button')){e.preventDefault();finishBulk(st.packId);return}
  if((e.key==='Enter'||e.key===' ')&&(e.target.matches('.slot,.bc[data-k]')||e.target.id==='pack')){e.preventDefault();e.target.click()}
});
/* hidden window mid Open 10: finish quietly (timers are throttled in the background anyway) */
document.addEventListener('visibilitychange',()=>{if(document.hidden&&st.mode==='bulk'&&!st.bulkDone)finishBulk(st.packId,true)});
window.__bps={GOD,canGod,chaosCards,packHTMLFor:set=>packHTML(set,null,1,false),UNK,cleanData,buildPack,expected,expectedMix,packTypes,packType,cardChance,TPL,OSET,tierPkmn,tierMtg,tierYgo,GAMES,st,byTier,zoom,packArt,renderPack,S,FX,revealAll};

