/* ---------- settings ----------
   One dialog for the app's preferences: the gear in the header, or the , key. Each feature adds its own row next to its
   code with panel('settings', {order, html}) and saves through onInput or act. Rows: 10 volume (sound.js), 20 Open 10
   speed (open10.js), 30 motion (a11y.js), 40 the rare tell (tell.js), 50 the starting game (here). */
/* one row: a label, an optional note under it, and the control */
const setRow=(label,ctl,note)=>html`
  <div class="srow"><div class="slab"><b>${label}</b>${note?html`<span>${note}</span>`:''}</div><div class="sctl">${ctl}</div></div>`;
const selectHTML=(attr,label,opts,cur)=>html`
  <select ${raw(attr)} aria-label="${label}">${opts.map(([v,t])=>html`<option value="${v}" ${v===cur?'selected':''}>${t}</option>`)}</select>`;
function openSettings(){
  const m=$('#picker');
  closeAll();
  m.innerHTML=html`
    <div class="pk setsdlg" id="settings" role="dialog" aria-modal="true" aria-label="Settings">
      <div class="pkh"><h2>Settings</h2><button class="x" data-act="closepicker" aria-label="Close">×</button></div>
      <div class="slist">${panels('settings')}</div>
      <p class="small dim sfoot">Keyboard shortcuts: press <kbd>?</kbd> (or <button class="linkbtn" data-act="showkeys">see the list</button>).</p>
    </div>`;
  m.hidden=false;
  $('.x',m).focus();
}
/* redraws the rows in place (after a setting changes another row's note) */
function drawSettings(){const l=$('#settings .slist');if(l)l.innerHTML=String(panels('settings'))}
/* prefs.start: the game to open with, instead of the last one played */
savedPref('start',v=>typeof v==='string'&&GAMES[v]?v:undefined);
if(prefs.start)st.game=prefs.start;
panel('settings',{order:50,html:()=>setRow('Start with',
  selectHTML('data-setting="start"','Start with',[['','The last game played']].concat(Object.keys(GAMES).map(g=>[g,GAMES[g].short])),prefs.start||''),
  'the game shown when the page opens')});
onInput('[data-setting=start]',i=>{if(i.value)prefs.start=i.value;else delete prefs.start;savePrefs()});
act({settings:openSettings,showkeys:showKeys});
shortcut(',','Settings',openSettings);
expose({openSettings});
