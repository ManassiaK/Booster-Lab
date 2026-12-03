/* ---------- views ---------- */
function setTab(t){st.tab=t;$$('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.tab===t));renderStage()}
function renderStage(){
  document.body.dataset.game=st.game;
  if(st.loading)return;
  if(st.err)return showError(st.err);
  if(!st.set)return showLoading('Loading…');
  if(st.tab==='binder')return renderBinder();
  if(st.tab==='stats')return renderStats();
  if(st.mode==='reveal'&&st.pack)return renderReveal(true);
  if(st.mode==='bulk'&&st.bulk)return renderBulk(true);
  renderPack();
}
