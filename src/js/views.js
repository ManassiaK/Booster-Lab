/* ---------- views ---------- */
/* a game with binder:false (Chaos: its cards live in their own sets' binders) has no Binder tab */
const hasBinder=()=>GAMES[st.game].binder!==false;
/* each tab keeps its place: it comes back where it was left (the Binder per set). The tab you're on scrolls to the top. */
const SCROLL={},scrollKey=t=>t==='binder'&&st.set?t+setKey(st.set):t;
function setTab(t){
  if(t==='binder'&&!hasBinder())t='open';
  const was=st.tab;SCROLL[scrollKey(was)]=scrollY;
  st.tab=t;$$('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.tab===t));renderStage();
  emit('tab:changed',t,was);   /* before the scroll: a look may still change the page's height (zine.js) */
  if(t===was)scrollTo({top:0,behavior:reduced?'auto':'smooth'});else scrollTo(0,SCROLL[scrollKey(t)]||0);
}
function renderStage(){
  document.body.dataset.game=st.game;
  const bt=$('.tabs [data-tab=binder]');if(bt)bt.hidden=!hasBinder();
  if(st.tab==='binder'&&!hasBinder()){st.tab='open';$$('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.tab==='open'))}
  if(st.loading)return;
  if(st.err)return showError(st.err);
  if(!st.set)return showLoading('Loading…');
  if(st.tab==='binder')return renderBinder();
  if(st.tab==='stats')return renderStats();
  if(st.mode==='reveal'&&st.pack)return renderReveal(true);
  if(st.mode==='bulk'&&st.bulk)return renderBulk(true);
  renderPack();
}
/* Re-render whatever is on screen after something changed (a setting, the chase card). A pack mid-reveal, a running
   Open 10 or an opening in progress is left alone: it picks the change up on its next render. */
function refresh(){
  if(!st.set||st.loading||st.err)return;
  if(st.tab==='open'&&(st.mode!=='pack'||st.busy))return;
  renderStage();
}
/* Change a saved setting (null deletes it), save, and re-render. */
function setPref(key,val){
  if(val==null)delete prefs[key];else prefs[key]=val;
  savePrefs();refresh();
}
/* Panels that remember being open: <details ${keep('name')}> stays open or closed across re-renders. */
const keep=name=>raw(` data-keep="${esc(name)}"${st.keep[name]?' open':''}`);
document.addEventListener('toggle',e=>{const d=e.target;if(d.dataset&&d.dataset.keep)st.keep[d.dataset.keep]=d.open},true);
/* a card's face: a game that draws its own (Noctara in code, Gwent's frame over the bare art) says so with face(c, size)
   in its descriptor; a Noctara card shown from another game (the best pull) still draws itself; the rest are their
   image (loaded by hydrate) */
function face(c,size){
  const G=GAMES[foilGame(c)],own=(G&&G.face&&G.face(c,size))||(c.el?oFace(c):null);
  return own||html`<img class="ci" alt="${c.name}" draggable="false" data-src="${size==='zoom'?(c.imgL||c.img):c.img}">`;
}
shortcut('p','Packs: the Open tab',()=>{setTab('open')});
shortcut('b','Binder',()=>{if(!hasBinder())return false;setTab('binder')});
shortcut('s','Stats',()=>{setTab('stats')});
