/* ---------- saved data (storage management) ---------- */
const setKeys=()=>{const o=[];try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/^bps\.(set|sets)\./.test(k))o.push(k)}}catch{}return o};
const fmtB=b=>b>=1e9?(b/1e9).toFixed(1)+' GB':b>=1e6?(b/1e6).toFixed(1)+' MB':Math.round(b/1e3)+' KB';
async function showSaved(){
  const el=$('#saved');if(!el)return;
  const keys=setKeys(),sets=keys.filter(k=>k.startsWith('bps.set.')).length;let lsB=0;
  try{for(const k of keys)lsB+=(k.length+(localStorage.getItem(k)||'').length)*2}catch{}
  const db=await IMG.open();let imgs='?';
  if(db)imgs=await new Promise(res=>{try{const q=db.transaction('i').objectStore('i').count();q.onsuccess=()=>res(q.result);q.onerror=()=>res('?')}catch{res('?')}});
  let est='';try{const e=await navigator.storage.estimate();if(e&&e.usage!=null)est=` (about ${fmtB(e.usage)}${e.quota?' of '+fmtB(e.quota)+' allowed':''})`}catch{}
  if(!el.isConnected)return;
  el.textContent=`${sets} set${sets===1?'':'s'} of card data (${fmtB(lsB)}) · ${db?imgs+' saved image'+(imgs===1?'':'s')+est:'image saving unavailable in this browser'}. Yu-Gi-Oh! images are kept by the browser's own cache instead.`;
}
async function clearImages(){
  IMG.memo.clear();const db=await IMG.open();IMG.dbp=null;if(db)db.close();
  await new Promise(res=>{try{const r=indexedDB.deleteDatabase('bps-img');r.onsuccess=r.onerror=r.onblocked=()=>res()}catch{res()}});
}

