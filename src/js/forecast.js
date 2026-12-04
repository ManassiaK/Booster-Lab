/* ---------- completion forecast (Stats) ----------
   How many more packs, and dollars, you'd likely need: to finish this set, and to pull your chase card. Each missing
   card has its own chance per pack (cardChance, for the pack type in use). Treating the cards as independent, the
   chance of owning them all after k packs is the product of 1 − (1 − p)^k; we show k for a 50% and a 90% chance. */
function packsFor(ps,q){   /* the fewest packs k with P(all) >= q: 0 if nothing is missing, Infinity if a card can't drop */
  if(!ps.length)return 0;
  if(ps.some(p=>!(p>0)))return Infinity;
  const ok=k=>ps.reduce((a,p)=>a*(1-Math.pow(1-p,k)),1)>=q;
  let hi=1;
  while(!ok(hi)){hi*=2;if(hi>1e7)return Infinity}
  let lo=hi>>1;
  while(lo+1<hi){const m=(lo+hi)>>1;if(ok(m))hi=m;else lo=m}
  return hi;
}
function forecastHTML(set,col){
  const T=packType(set),cost=priceC(set.game,setKey(set),T),pl=n=>n.toLocaleString('en-US')+' pack'+(n===1?'':'s');
  const ps=set.cards.filter(c=>!col[c.k]).map(c=>cardChance(set,c,T));
  const f50=packsFor(ps,.5),f90=packsFor(ps,.9),anyNew=1-ps.reduce((a,p)=>a*(1-p),1);
  const tile=(l,v,n)=>html`<div class="mi"><span>${l}</span><b>${v}</b><em>${n}</em></div>`;
  const fin=!ps.length?tile('Finish '+set.name,'Complete!','every card owned')
    :f50===Infinity?tile('Finish '+set.name,'–','some missing cards never drop in a '+T.name)
    :tile('Finish '+set.name,'~'+pl(f50),html`about ${money(f50*cost)} for an even chance · 90% sure by ${pl(f90)} (${money(f90*cost)})`);
  const ch=chaseOf(set),cc=ch&&!ch.got&&set.cards.find(c=>c.k===ch.k);
  let chase=tile('Chase card','–','pick one in the Binder');
  if(ch&&ch.got)chase=tile('Chase card','Pulled!',ch.n?'after '+pl(ch.n):'');
  else if(cc){
    const p=cardChance(set,cc,T),c50=packsFor([p],.5);
    chase=c50===Infinity?tile('Chase card','–',cc.name+' never drops in a '+T.name)
      :tile('Chase card','~'+pl(c50),html`${cc.name} · about ${money(c50*cost)} for an even chance · 90% by ${pl(packsFor([p],.9))}`);
  }
  const next=tile('New card next pack',ps.length?Math.round(anyNew*100)+'%':'–',ps.length?'chance of at least one you don’t own':'nothing left to find');
  return html`
    <div class="money forecast" id="forecast"><div class="mtop"><div><b>Forecast</b></div>
      <span class="small dim">${T.name}s at ${money(cost)}</span></div>
      <div class="mgrid">${fin}${chase}${next}</div>
    </div>`;
}
panel('stats',{order:45,html:({set,col})=>forecastHTML(set,col)});
expose({packsFor});
