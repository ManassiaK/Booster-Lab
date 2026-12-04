/* ---------- booster boxes ----------
   "Open a box" (next to Open 10, or X) opens a whole box of the pack type in use: TPL `box` packs (36 Pokémon boosters or
   Magic Play Boosters, 12 Magic Collector Boosters, BOX.size otherwise). It runs on the Open 10 engine (startBulk) at
   Fast speed, without the tear scene; the bar's speed buttons change the speed for this box only.
   - Price: BOX.discount of the packs bought one by one (each pack is recorded at the discounted price).
   - Guarantee, like real boxes: at least BOX.guar of the Ultra-or-better cards expected in the box. While it's short, a
     pack without one is drawn again (drawBox), before anything is recorded.
   - The finished box adds a summary under the podium: the cost and saving, the guarantee, and the box's top 10 cards. */
const boxSize=T=>T.box||BOX.size;
function boxCost(set,T){const one=priceC(set.game,setKey(set),T);return{one,each:Math.round(one*BOX.discount)}}
/* how many Ultra-or-better cards a box of n packs guarantees (0 when the set has none) */
function boxGuar(set,T,n){const ex=expected(set,T);return Math.floor(((ex[5]||0)+(ex[6]||0))*n*BOX.guar)}
const boxHits=E=>E.filter(e=>e.t>=5).length;
/* n packs that meet the guarantee: while short, the first pack without an Ultra-or-better is drawn again (500 at most) */
function drawBox(set,T,n){
  const P=Array.from({length:n},()=>buildPack(set,T)),need=boxGuar(set,T,n);let redraws=0;
  while(P.reduce((a,E)=>a+boxHits(E),0)<need&&redraws<500){
    const i=P.findIndex(E=>!boxHits(E));if(i<0)break;
    P[i]=buildPack(set,T);redraws++
  }
  return{P,need,redraws};
}
function openBox(){
  const set=st.set;if(!set||st.busy)return;
  const T=packType(set),n=boxSize(T),c=boxCost(set,T);
  if(!allowed('pack:canOpen',n,n*c.each))return;S.init();
  const{P,need,redraws}=drawBox(set,T,n);for(const E of P)record(E,true,T,c.each);save();
  startBulk(P,{busy:k=>'Opening a box of '+k+' packs…',done:k=>'Box opened: '+k+' packs',rip:false,speed:'fast',
    again:()=>html`<button class="btn primary" data-act="openbox">Open another box</button>`,
    box:{n,name:T.name,need,redraws,cost:n*c.each,full:n*c.one}});
}
/* the button on the pack screen: how many packs, and the price */
panel('pack:actions',{order:10,html:set=>{
  const T=packType(set),n=boxSize(T),c=boxCost(set,T);
  return html`<button class="btn boxbtn" data-act="openbox"${allowed('pack:canAfford',n,n*c.each)?'':raw(' disabled')}
    title="A box of ${n} ${T.name}s for ${money(n*c.each)}">Open a box <span>${n} packs · ${money(n*c.each)}</span></button>`}});
/* the summary of a finished box */
function boxSummary(P,B){
  const all=P.flat(),got=all.filter(e=>e.t>=5).length,seen=new Set();
  const top=[...all].sort((a,b)=>b.t-a.t||(b.foil?1:0)-(a.foil?1:0)).filter(e=>!seen.has(e.c.k)&&seen.add(e.c.k)).slice(0,10);
  const guar=B.need?html`Guarantee: at least <b>${B.need}</b> Ultra or better · you got <b>${got}</b>${B.redraws?' (the box topped itself up)':''}`
    :'No Ultra-or-better guarantee: this set has none.';
  return html`
    <div class="sum boxsum" id="boxsum">
      <div><h3>Box summary</h3>
        <p><b>${money(B.cost)}</b> for ${B.n} ${B.name}s · ${money(B.full-B.cost)} less than buying them one by one</p>
        <p class="small">${guar}</p></div>
      <div><h3>Top 10 of the box</h3><div class="thumbs">${top.map(e=>html`
        <div class="th t${e.t}" data-k="${e.c.k}" data-foil="${e.foil?1:''}" title="${e.c.name} · ${e.c.rarity}">
          <div class="tf">${face(e.c,'thumb')}</div>${e.isNew?html`<span class="newb">NEW</span>`:''}</div>`)}</div></div>
    </div>`;
}
panel('bulk:summary',{order:10,html:(P,K)=>K.box?boxSummary(P,K.box):''});
act({openbox:openBox});
shortcut('x','Open a booster box',()=>pressAct('openbox'));
/* the badge: X.box is set when a box finishes (achievements.js runs its own check on bulk:done too) */
achievement({g:'Packs',id:'box',icon:'🗃️',name:'Box breaker',desc:'Open a whole booster box.',o:60,test:X=>!!X.box});
on('bulk:done',()=>{if(st.kind&&st.kind.box&&checkAch(null,{bulk:1,box:1}).length)save()});
expose({boxSize,boxCost,boxGuar,drawBox,openBox});
