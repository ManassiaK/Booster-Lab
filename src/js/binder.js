function seg(key,val,label){return`<button class="${st[key]===val?'on':''}" data-act="seg" data-key="${key}" data-val="${val}">${label}</button>`}
function renderBinder(){
  const set=st.set,col=setCol(set),ch=chaseOf(set),ck=ch&&!ch.got?ch.k:null,cards=set.cards,own=cards.filter(c=>col[c.k]).length,pct=cards.length?Math.round(own/cards.length*1000)/10:0;
  let L=cards.slice();if(st.bf==='own')L=L.filter(c=>col[c.k]);else if(st.bf==='miss')L=L.filter(c=>!col[c.k]);
  L.sort(st.bs==='rar'?(a,b)=>b.tier-a.tier||natcmp(a.num,b.num):(a,b)=>(a.si||0)-(b.si||0)||natcmp(a.num,b.num)||a.tier-b.tier);   /* chaos: set by set */
  stage.innerHTML=`<section><div class="bhead"><div class="bt"><h2>${esc(set.name)}</h2><p><b>${own}</b> of ${cards.length} collected · ${pct}%</p><div class="bar"><i style="width:${pct}%"></i></div></div><div class="segs"><div class="seg">${seg('bf','all','All')}${seg('bf','own','Owned')}${seg('bf','miss','Missing')}</div><div class="seg">${seg('bs','num','By number')}${seg('bs','rar','By rarity')}</div></div></div>
  ${ck?'':'<p class="small dim btip">Tap any card, owned or missing, to see its odds and make it your chase card.</p>'}
  <div class="binder">${L.map(c=>col[c.k]?`<div class="bc t${c.tier}${c.k===ck?' chased':''}" data-k="${esc(c.k)}" role="button" tabindex="0" title="${esc(c.name)} · ${esc(c.rarity)}"><div class="bface">${face(c,'thumb')}${c.tier>=4?'<div class="holo"></div>':''}</div>${col[c.k]>1?`<span class="cnt">×${col[c.k]}</span>`:''}</div>`:`<div class="bc miss${c.k===ck?' chased':''}" data-k="${esc(c.k)}" data-miss="1" role="button" tabindex="0" title="#${esc(c.num)} · ${esc(c.rarity)}" aria-label="Missing card #${esc(c.num)}, ${esc(c.rarity)}"><span class="mn">${esc(c.num)}</span><span class="mr">${esc(c.rarity)}</span></div>`).join('')||`<p class="dim">${st.bf==='own'?'No cards yet. Open a pack!':'You have every card in this set.'}</p>`}</div></section>`;
  hydrate(stage);
}
