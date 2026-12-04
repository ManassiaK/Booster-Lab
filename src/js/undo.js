/* ---------- undo for resets ----------
   undoable(what, fn) copies the collection and stats, runs fn (a reset), then shows a toast with an Undo button for
   UNDO_MS. Undo puts the copy back. Opening a pack in the meantime ends the chance: the copy would erase that pack. */
const UNDO_MS=15000;
let undoSnap=null;
function undoable(what,fn){
  const snap={col:JSON.stringify(COL),stats:JSON.stringify(STATS)};
  fn();
  undoSnap=snap;
  toast(html`<div><b>${what}</b><span>Changed your mind?</span></div><button class="btn" data-act="undo">Undo</button>`,'undo',UNDO_MS);
  clearTimeout(undoable.to);undoable.to=setTimeout(()=>{undoSnap=null},UNDO_MS);
}
function dropUndo(){
  if(!undoSnap)return;
  undoSnap=null;
  const t=$('#ctoast');if(t&&t.classList.contains('undo'))t.classList.remove('show');
}
on('pack:recorded',dropUndo);
act({undo(){
  if(!undoSnap)return;
  COL=JSON.parse(undoSnap.col);STATS=JSON.parse(undoSnap.stats);undoSnap=null;save();
  renderStage();
  toast(html`<div><b>Restored</b><span>Everything is back as it was.</span></div>`);
}});
shortcut('u','Undo a reset (for 15 seconds)',()=>{if(!undoSnap)return false;ACT.undo()});
expose({undoable,UNDO_MS});
