/* ---------- start ---------- */
/* Saved set data and set lists from an older DV are never read again: free their space (the collection and stats stay). */
(function pruneOld(){try{const idx=obj(LS.get('cidx',{})),old=[];
  for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/^bps\.sets?\./.test(k)&&!k.endsWith('.'+DV))old.push(k)}
  if(!old.length)return;old.forEach(k=>{localStorage.removeItem(k);delete idx[k.slice(4)]});LS.set('cidx',idx)}catch{}})();
FX.init();updateMute();renderControls();chooseGame(st.game);
