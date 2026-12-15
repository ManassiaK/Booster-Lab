function seg(key,val,label){return html`<button class="${st[key]===val?'on':''}" data-act="seg" data-key="${key}" data-val="${val}">${label}</button>`}
/* one binder pocket: an owned card (with its count), or a missing one (its number and rarity) */
function pocket(c,col,ck){
  const n=col[c.k],chased=c.k===ck?' chased':'',fresh=isFresh(c);
  if(!n)return html`
    <div class="bc miss${chased}" data-k="${c.k}" data-miss="1" role="button" tabindex="0" title="#${c.num} · ${c.rarity}"
        aria-label="Missing card #${c.num}, ${c.rarity}"><span class="mn">${c.num}</span><span class="mr">${c.rarity}</span></div>`;
  return html`
    <div class="bc t${c.tier}${chased}${fresh?' fresh':''}" data-k="${c.k}" role="button" tabindex="0" title="${c.name} · ${c.rarity}">
      <div class="bface">${face(c,'thumb')}${foilHTML(c,c.tier>=4)}</div>${n>1?html`<span class="cnt">×${n}</span>`:''}${
        fresh?html`<span class="newb">NEW</span>`:''}
    </div>`;
}
/* Binder filters (st.bfl): search by name or number, rarity, duplicates only, and the game's own facets
   (GAMES[g].facets: [{key, label, of: card => value}], like Noctara's element). They reset when the set changes, and a
   picked value the set doesn't have counts as "any". Typing redraws only the grid, so the search box keeps focus. */
const BFL0=sk=>({sk,q:'',r:'',d:false,f:{}});
function bfl(set){const sk=setKey(set);if(!st.bfl||st.bfl.sk!==sk)st.bfl=BFL0(sk);return st.bfl}
function rarities(set){
  const m=new Map();for(const c of set.cards)if(!m.has(c.rarity))m.set(c.rarity,c.tier);
  return[...m].sort((a,b)=>a[1]-b[1]||a[0].localeCompare(b[0])).map(x=>x[0]);
}
function facetsOf(set){
  return(GAMES[set.game].facets||[]).map(F=>Object.assign({},F,{vals:[...new Set(set.cards.map(F.of).filter(Boolean))].sort()}))
    .filter(F=>F.vals.length>1);
}
/* the cards to show, after the All/Owned/Missing switch, the filters and the sort */
function binderCards(set,col){
  const F=bfl(set),q=F.q.trim().toLowerCase(),r=rarities(set).includes(F.r)?F.r:'';
  let L=set.cards.slice();
  if(st.bf==='own')L=L.filter(c=>col[c.k]);else if(st.bf==='miss')L=L.filter(c=>!col[c.k]);
  else if(st.bf==='new')L=L.filter(isFresh);
  if(q)L=L.filter(c=>String(c.name||'').toLowerCase().includes(q)||String(c.num||'').toLowerCase().includes(q));
  if(r)L=L.filter(c=>c.rarity===r);
  if(F.d)L=L.filter(c=>col[c.k]>1);
  for(const fc of facetsOf(set)){const v=F.f[fc.key];if(fc.vals.includes(v))L=L.filter(c=>fc.of(c)===v)}
  L.sort(st.bs==='rar'?(a,b)=>b.tier-a.tier||natcmp(a.num,b.num):(a,b)=>(a.si||0)-(b.si||0)||natcmp(a.num,b.num)||a.tier-b.tier);   /* chaos: set by set */
  return L;
}
const filtering=F=>!!(F.q.trim()||F.r||F.d||Object.values(F.f).some(Boolean));
function emptyHTML(set){
  const why=filtering(bfl(set))?'No cards match these filters.':st.bf==='own'?'No cards yet. Open a pack!':'You have every card in this set.';
  return html`<p class="dim">${why}</p>`;
}
function filterHTML(set){
  const F=bfl(set),opt=(v,cur,label)=>html`<option value="${v}" ${v===cur?'selected':''}>${label||v}</option>`;
  return html`
    <div class="bfilt">
      <input type="search" id="bq" data-bq value="${F.q}" placeholder="Search name or number" aria-label="Search this set" autocomplete="off">
      <select data-bsel="" aria-label="Rarity">${opt('',F.r,'Any rarity')}${rarities(set).map(v=>opt(v,F.r))}</select>
      ${facetsOf(set).map(fc=>html`
        <select data-bsel="${fc.key}" aria-label="${fc.label}">
          ${opt('',F.f[fc.key]||'','Any '+fc.label.toLowerCase())}${fc.vals.map(v=>opt(v,F.f[fc.key]))}</select>`)}
      <label class="bdup"><input type="checkbox" data-bdup ${F.d?'checked':''}> Duplicates only</label>
      <span class="small dim" id="bshown"></span>
      <button class="btn bclear" data-act="bclear" ${filtering(F)?'':'hidden'}>Clear filters</button>
    </div>`;
}
/* after a filter changes: just the grid, the "showing" count and the Clear button. A big set draws in chunks as you
   scroll (lazylist.js). */
function drawGrid(){
  const set=st.set,col=setCol(set),ch=chaseOf(set),ck=ch&&!ch.got?ch.k:null,g=$('#bgrid');if(!g)return;
  const L=binderCards(set,col);
  if(L.length)lazyFill(g,L,c=>pocket(c,col,ck));else{lazyFill(g,[],()=>'');g.innerHTML=emptyHTML(set)}
  const F=bfl(set),n=L.length,sh=$('#bshown'),cl=$('.bclear');
  if(sh)sh.textContent=filtering(F)?`Showing ${n} of ${set.cards.length}`:'';
  if(cl)cl.hidden=!filtering(F);
}
function renderBinder(){
  const set=st.set,col=setCol(set),cards=set.cards,ch=chaseOf(set),ck=ch&&!ch.got?ch.k:null;
  if(st.bf==='new'&&!freshOf(set))st.bf='all';   /* collect.js: the filter is there while there are new cards */
  const own=cards.filter(c=>col[c.k]).length,pct=cards.length?Math.round(own/cards.length*1000)/10:0;
  stage.innerHTML=html`
    <section>
      <div class="bhead">
        <div class="bt"><h2>${set.name}</h2><p><b>${own}</b> of ${cards.length} collected · ${pct}%</p>
          <div class="bar"><i style="width:${pct}%"></i></div>${panels('binder:head',set,col)}</div>
        <div class="segs">
          <div class="seg">${seg('bf','all','All')}${seg('bf','own','Owned')}${seg('bf','miss','Missing')}${freshOf(set)?seg('bf','new','New'):''}</div>
          <div class="seg">${seg('bs','num','By number')}${seg('bs','rar','By rarity')}</div>
        </div>
      </div>
      ${filterHTML(set)}
      ${ck?'':html`<p class="small dim btip">Tap any card, owned or missing, to see its odds and make it your chase card.</p>`}
      <div class="binder" id="bgrid"></div>
    </section>`;
  drawGrid();
  emit('view:binder',set);
}
act({
  seg(b){st[b.dataset.key]=b.dataset.val;renderBinder()},
  bclear(){st.bfl=BFL0(setKey(st.set));renderBinder();$('#bq').focus()}
});
onInput('[data-bq]',i=>{bfl(st.set).q=i.value;drawGrid()},true);
onInput('[data-bsel]',i=>{const F=bfl(st.set),k=i.dataset.bsel;if(k)F.f[k]=i.value;else F.r=i.value;drawGrid()});
onInput('[data-bdup]',i=>{bfl(st.set).d=i.checked;drawGrid()});
expose({binderCards,rarities,facetsOf,renderBinder,setKey});
shortcut('/','Search the Binder',()=>{
  if(!hasBinder())return false;
  if(st.tab!=='binder')setTab('binder');const q=$('#bq');if(!q)return false;q.focus();q.select()});
