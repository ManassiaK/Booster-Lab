function seg(key,val,label){return html`<button class="${st[key]===val?'on':''}" data-act="seg" data-key="${key}" data-val="${val}">${label}</button>`}
/* one binder pocket: an owned card (with its count), or a missing one (its number and rarity) */
function pocket(c,col,ck){
  const n=col[c.k],chased=c.k===ck?' chased':'';
  if(!n)return html`
    <div class="bc miss${chased}" data-k="${c.k}" data-miss="1" role="button" tabindex="0" title="#${c.num} · ${c.rarity}"
        aria-label="Missing card #${c.num}, ${c.rarity}"><span class="mn">${c.num}</span><span class="mr">${c.rarity}</span></div>`;
  return html`
    <div class="bc t${c.tier}${chased}" data-k="${c.k}" role="button" tabindex="0" title="${c.name} · ${c.rarity}">
      <div class="bface">${face(c,'thumb')}${c.tier>=4?html`<div class="holo"></div>`:''}</div>${n>1?html`<span class="cnt">×${n}</span>`:''}
    </div>`;
}
function renderBinder(){
  const set=st.set,col=setCol(set),ch=chaseOf(set),ck=ch&&!ch.got?ch.k:null,cards=set.cards;
  const own=cards.filter(c=>col[c.k]).length,pct=cards.length?Math.round(own/cards.length*1000)/10:0;
  let L=cards.slice();if(st.bf==='own')L=L.filter(c=>col[c.k]);else if(st.bf==='miss')L=L.filter(c=>!col[c.k]);
  L.sort(st.bs==='rar'?(a,b)=>b.tier-a.tier||natcmp(a.num,b.num):(a,b)=>(a.si||0)-(b.si||0)||natcmp(a.num,b.num)||a.tier-b.tier);   /* chaos: set by set */
  stage.innerHTML=html`
    <section>
      <div class="bhead">
        <div class="bt"><h2>${set.name}</h2><p><b>${own}</b> of ${cards.length} collected · ${pct}%</p>
          <div class="bar"><i style="width:${pct}%"></i></div></div>
        <div class="segs">
          <div class="seg">${seg('bf','all','All')}${seg('bf','own','Owned')}${seg('bf','miss','Missing')}</div>
          <div class="seg">${seg('bs','num','By number')}${seg('bs','rar','By rarity')}</div>
        </div>
      </div>
      ${ck?'':html`<p class="small dim btip">Tap any card, owned or missing, to see its odds and make it your chase card.</p>`}
      <div class="binder">${L.length?L.map(c=>pocket(c,col,ck))
        :html`<p class="dim">${st.bf==='own'?'No cards yet. Open a pack!':'You have every card in this set.'}</p>`}</div>
    </section>`;
  hydrate(stage);
}
act({seg(b){st[b.dataset.key]=b.dataset.val;renderBinder()}});
