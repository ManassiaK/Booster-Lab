/* ---------- keyboard shortcuts ----------
   Features register their own keys with shortcut(key, label, run) (hooks.js); this file runs them and lists them (?).
   A shortcut never fires while typing in a field, with Ctrl/Alt/Cmd held, on a held-down repeat, or while a dialog is
   open (except ?, which toggles its own list). run() returns false when it doesn't apply right now, and the key then
   does whatever it normally would. */
/* clicks the visible, enabled button for an action, so a key does exactly what the button does */
const pressAct=name=>{
  const b=$$('[data-act]').find(b=>b.dataset.act===name&&!b.disabled&&b.offsetParent!==null);
  if(!b)return false;
  b.click();return true;
};
function runShortcut(e){
  if(e.ctrlKey||e.metaKey||e.altKey||e.repeat)return false;
  if(e.target.closest&&e.target.closest('input,textarea,select,[contenteditable]'))return false;
  const k=e.key.length===1?e.key.toLowerCase():e.key;
  if(k!=='?'&&$('.modal:not([hidden])'))return false;
  for(const s of KEYS)if(s.key===k&&s.run(e)!==false){e.preventDefault();return true}
  return false;
}
/* the list's order (keys not named here go after them), then the built-in keys */
const KEYS_ORDER='otpbs/cmu?';
const KEYS_FIXED=[['Space','Finish Open 10 at once'],['← ↑ → ↓','Move between cards'],['Enter','Flip or zoom the focused card'],['Esc','Close a dialog']];
const keysSorted=()=>KEYS.slice().sort((a,b)=>(KEYS_ORDER.indexOf(a.key)+1||99)-(KEYS_ORDER.indexOf(b.key)+1||99));
function showKeys(){
  const m=$('#picker');
  if(!m.hidden&&$('#keys',m)){m.hidden=true;return}
  closeAll();
  const row=(k,l)=>html`<div class="kr"><kbd>${k}</kbd><span>${l}</span></div>`;
  m.innerHTML=html`
    <div class="pk keys" id="keys" role="dialog" aria-modal="true" aria-label="Keyboard shortcuts">
      <div class="pkh"><h2>Keyboard shortcuts</h2><button class="x" data-act="closepicker" aria-label="Close">×</button></div>
      <div class="kl">${keysSorted().map(s=>row(s.key.toUpperCase(),s.label))}${KEYS_FIXED.map(([k,l])=>row(k,l))}</div>
    </div>`;
  m.hidden=false;
  $('.x',m).focus();
}
shortcut('?','Show these shortcuts',showKeys);
expose({KEYS,runShortcut});
