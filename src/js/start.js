/* ---------- start ---------- */
/* Saved set data and set lists from an older DV are never read again: free their space (the collection and stats stay). */
(function pruneOld(){try{const idx=obj(LS.get('cidx',{})),old=[];
  for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/^bps\.sets?\./.test(k)&&!k.endsWith('.'+DV))old.push(k)}
  if(!old.length)return;old.forEach(k=>{localStorage.removeItem(k);delete idx[k.slice(4)]});LS.set('cidx',idx)}catch{}})();
/* just restored from a backup (importData reloads): show Stats with a note */
try{
  if(sessionStorage.getItem('bps.restored')){
    sessionStorage.removeItem('bps.restored');
    st.tab='stats';
    st.flash='Backup restored.';
    $$('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.tab==='stats'))
  }
}catch{}
if(window.__bpsDev)force(window.__bpsDev);   /* dev switches set before the page loaded (tests) */
FX.init();updateMute();walletTick();renderControls();if(!sharedStart())chooseGame(st.game);
