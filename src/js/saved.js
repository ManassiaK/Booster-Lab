/* ---------- saved data (storage management) ---------- */
const setKeys=()=>{
  const o=[];
  try{
    for(let i=0;i<localStorage.length;i++){
      const k=localStorage.key(i);
      if(/^bps\.(set|sets)\./.test(k))o.push(k)
    }
  }catch{}return o
};
const fmtB=b=>b>=1e9?(b/1e9).toFixed(1)+' GB':b>=1e6?(b/1e6).toFixed(1)+' MB':Math.round(b/1e3)+' KB';
async function showSaved(){
  const el=$('#saved');if(!el)return;
  const keys=setKeys(),sets=keys.filter(k=>k.startsWith('bps.set.')).length;let lsB=0;
  try{for(const k of keys)lsB+=(k.length+(localStorage.getItem(k)||'').length)*2}catch{}
  const db=await IMG.open();let imgs='?';
  if(db)imgs=await new Promise(res=>{
    try{
      const q=db.transaction('i').objectStore('i').count();
      q.onsuccess=()=>res(q.result);
      q.onerror=()=>res('?')
    }catch{res('?')}
  });
  let est='';
  try{
    const e=await navigator.storage.estimate();
    if(e&&e.usage!=null)est=` (about ${fmtB(e.usage)}${e.quota?' of '+fmtB(e.quota)+' allowed':''})`
  }catch{}
  if(!el.isConnected)return;
  const im=db?imgs+' saved image'+(imgs===1?'':'s')+est:'image saving unavailable in this browser';
  el.textContent=`${sets} set${sets===1?'':'s'} of card data (${fmtB(lsB)}) · ${im}. Yu-Gi-Oh! images are kept by the browser's own cache instead.`;
}
async function clearImages(){
  IMG.memo.clear();const db=await IMG.open();IMG.dbp=null;if(db)db.close();
  await new Promise(res=>{try{const r=indexedDB.deleteDatabase('bps-img');r.onsuccess=r.onerror=r.onblocked=()=>res()}catch{res()}});
}


/* ---------- backup: the collection, stats and settings as a JSON file (owner OK 2026-12-03, plan D1) ----------
   localStorage is per browser and per file location: clearing browser data, switching browsers or moving the file
   loses it. The file is {app, kind, schema, exported, col, stats, prefs}; a restore goes through cleanData (validation
   and migration), writes localStorage and reloads the page. Stats suggests a backup every BACKUP_EVERY packs (config.js). */
function backupHTML(){
  const b=prefs.backup,since=Math.max(0,STATS.packs-(b?b.packs||0:0)),due=since>=BACKUP_EVERY;
  const when=b?`Last backup: ${new Date(b.t).toLocaleDateString()}, ${since?since+' pack'+(since===1?'':'s')+' ago':'no packs opened since'}.`:'No backup yet.';
  const flash=st.flash||'';st.flash='';
  return html`
    <h3>Backup</h3>
    <p class="small ${due?'bkdue':'dim'}" id="bkinfo">${due?html`<b>Back up your collection?</b> `:''}${when} Your collection is saved only in
      this browser, so clearing its data or moving this file can lose it. A backup file brings it back.</p>
    <div class="btnrow">
      <button class="btn" data-act="export">Save a backup file</button><button class="btn" data-act="import">Restore from a backup</button>
    </div>
    <p class="small" id="bkmsg" role="status">${flash}</p>`}
function exportData(){
  prefs.backup={t:Date.now(),packs:STATS.packs};savePrefs();
  const d={app:'Booster Lab',kind:'backup',schema:SCHEMA,exported:new Date().toISOString(),col:COL,stats:STATS,prefs};
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(d)],{type:'application/json'}));
  a.download=`booster-lab-backup-${localDate()}.json`;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
  st.flash=`Saved ${a.download} (check your downloads folder).`;renderStats()}
function importData(){
  const i=document.createElement('input');i.type='file';i.accept='.json,application/json';
  i.onchange=async()=>{const f=i.files&&i.files[0];if(!f)return;const msg=t=>{const m=$('#bkmsg');if(m)m.textContent=t};
    let d;try{d=JSON.parse(await f.text())}catch{return msg("That file couldn't be read. Pick a booster-lab-backup file.")}
    if(!isObj(d)||d.app!=='Booster Lab'||d.kind!=='backup'||!isObj(d.col)||!isObj(d.stats))return msg("That file isn't a Booster Lab backup.");
    if(Number.isInteger(d.schema)&&d.schema>SCHEMA)return msg('That backup was made by a newer version of Booster Lab. Open the newer file to restore it.');
    const c=cleanData(d),n=Object.values(c.col).reduce((a,s)=>a+Object.keys(obj(s)).length,0),dt=new Date(d.exported);
    if(!await ask('Restore this backup?',
        `Saved ${isNaN(dt)?'on an unknown date':dt.toLocaleDateString()}: ${c.stats.packs||0} packs opened, ${n} different cards collected. `
          +'It replaces the collection, stats and settings in this browser.',
        'Restore'))return;
    const ok=[LS.set('stats',c.stats),LS.set('prefs',c.prefs),LS.set('col',c.col),LS.set('schema',c.schema)].every(Boolean);
    if(!ok)return msg('There was not enough storage space to restore it. Try "Clear saved set data" first.');
    try{sessionStorage.setItem('bps.restored','1')}catch{}location.reload()};
  i.click()}
act({
  export:exportData,import:importData,
  async clearimgs(){
    if(!await ask('Clear saved images?',
        'Card images saved in this browser are deleted. Your collection stays; images download again when you next see them.','Clear images'))return;
    await clearImages();renderStage()},
  async clearsets(){
    if(!await ask('Clear saved set data?',
        'Saved card lists and set lists are deleted. Your collection stays; each set downloads again the next time you open it.','Clear set data'))return;
    for(const k of setKeys())try{localStorage.removeItem(k)}catch{}LS.del('cidx');renderStage()},
});
panel('stats',{order:60,html:()=>backupHTML()});
panel('stats',{order:70,html:()=>html`
  <h3>Saved data</h3><p class="small dim" id="saved">Measuring…</p>
  <div class="danger soft">
    <button class="btn" data-act="clearimgs">Clear saved images</button><button class="btn" data-act="clearsets">Clear saved set data</button>
  </div>`});
on('view:stats',showSaved);
/* prefs.backup: when the last backup was made */
savedPref('backup',objPref);
achievement({g:'Fun',id:'backup',icon:'💾',name:'Safe keeping',desc:'Save a backup file.',test:()=>!!prefs.backup});
