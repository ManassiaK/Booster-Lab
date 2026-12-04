/* ---------- chase card ----------
   One card per set the player is hunting for: prefs.chase[setKey] = {k, n, got?}. n counts the packs opened in that set
   since it was pinned (record() adds them, up to and including the pack that pulls it); got is the date it was pulled.
   The odds come from cardChance() for the pack type in use. The pull is celebrated when the card is revealed, not when the
   pack is bought: entries carry chase:1, and cs:1 once the celebration has played. */
const TARGET=html`
  <svg class="tgt" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
    <circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/>
  </svg>`;
const chaseOf=set=>(prefs.chase||{})[setKey(set)]||null;
/* "1 in 214 packs" (or "35% per pack" for likely cards); "50% chance within 148 packs" */
function oddsText(p){if(!p)return'not in these packs';return p>=.5?Math.round(p*100)+'% per pack':'1 in '+Math.round(1/p).toLocaleString('en-US')+' packs'}
const within=(p,q)=>p>=1?1:Math.max(1,Math.ceil(Math.log(1-q)/Math.log(1-p)));
function chaseHTML(set){
  const ch=chaseOf(set),c=ch&&set.cards.find(x=>x.k===ch.k);
  if(!c)return hasBinder()?html`<button class="chasepick" data-act="chasebinder">${TARGET}Pick a chase card</button>`:'';   /* picked in the Binder */
  const T=packType(set),p=cardChance(set,c,T),pl=n=>n+' pack'+(n===1?'':'s');
  const line=ch.got?html`<span class="cgot">Pulled after ${pl(ch.n)}!</span>`
    :html`<span>${oddsText(p)}${p&&p<.5?` · 50% chance within ${pl(within(p,.5))}`:''}</span>
      <span class="dim">${ch.n?pl(ch.n)+' opened so far':'not pulled yet'}</span>`;
  return html`
    <div class="chase${ch.got?' got':''}" data-k="${c.k}" title="${c.name}">
      <div class="cth t${c.tier}"><div class="tf">${face(c,'thumb')}</div></div>
      <div class="ctx"><span class="clab">${TARGET}Chase card</span><b>${c.name}</b>${line}</div>
      ${ch.got?hasBinder()?html`<button class="btn" data-act="chasebinder">Pick another</button>`:''
        :html`<button class="x" data-act="unchase" aria-label="Stop chasing" title="Stop chasing">×</button>`}
    </div>`;
}
/* for every pack opened in the set ('pack:recorded') */
function chaseCount(entries){
  const ch=chaseOf(st.set);if(!ch||ch.got)return;ch.n=(ch.n||0)+1;
  const e=entries.find(e=>e.c.k===ch.k);if(e){e.chase=1;ch.got=localDate()}
  savePrefs();
}
function setChase(c){
  const sk=setKey(st.set),m=prefs.chase||(prefs.chase={}),cur=m[sk];
  if(cur&&cur.k===c.k&&!cur.got)delete m[sk];else m[sk]={k:c.k,n:0};
  savePrefs();
}
/* The celebration, when the chase card turns face-up: a gold ring on the card, a big burst, a chime, and a toast. */
function chaseHit(el,e){
  if(e.cs)return;e.cs=1;
  if(el&&el.isConnected){el.classList.add('chasehit');const r=($('.inner',el)||el).getBoundingClientRect();
    if(!reduced)setTimeout(()=>{FX.burst(r.left+r.width/2,r.top+r.height/2,6,1.2);S.chime(6)},280)}
  chaseToast(e);
}
function chaseToast(e){
  const ch=chaseOf(st.set),n=ch&&ch.k===e.c.k?ch.n:0;
  toast(html`${TARGET}<div><b>Chase card pulled!</b><span>${e.c.name}${n?` · after ${n} pack${n===1?'':'s'}`:''}</span></div>`);
}
act({
  chase(){
    const c=st.zc;if(!c||!st.set)return;
    setChase(c);zoom(c,st.zfoil);refresh();
    const b=$('#zoom [data-act=chase]');if(b)b.focus();
  },
  unchase(){if(!st.set||st.busy)return;delete (prefs.chase||{})[setKey(st.set)];savePrefs();refresh()},
  chasebinder(){st.bf='all';setTab('binder')},
});
on('pack:recorded',entries=>chaseCount(entries));
on('card:revealed',(el,e)=>{if(e.chase)chaseHit(el,e)});
on('bulk:done',(P,id)=>{   /* skipped past the chase card: toast after the podium */
  const ce=P.flat().find(e=>e.chase&&!e.cs);
  if(ce)setTimeout(()=>{if(id===st.packId)chaseHit(null,ce)},reduced?0:1900);
});
panel('pack:below',{order:20,html:chaseHTML});
/* zoom: the card's odds for the pack type in use, and Chase this card (it pins the card on the pack screen) */
panel('zoom:info',{order:10,html:c=>{
  const T=packType(st.set),p=cardChance(st.set,c,T);
  return html`<span class="zo">${TARGET}${oddsText(p)}${packTypes(st.set).length>1?' ('+T.name+')':''}</span>`;
}});
panel('zoom:buttons',{order:10,html:c=>{
  const ch=chaseOf(st.set),chasing=ch&&ch.k===c.k&&!ch.got;
  if(!cardChance(st.set,c,packType(st.set)))return'';
  return html`<button class="btn${chasing?' on':''}" data-act="chase" aria-pressed="${!!chasing}">${chasing?'Stop chasing':'Chase this card'}</button>`;
}});
/* prefs.chase: {setKey: {k, n, got?}} */
savedPref('chase',ch=>{
  if(!isObj(ch))return;
  for(const sk in ch){
    const c=ch[sk];
    if(!isObj(c)||typeof c.k!=='string')delete ch[sk];
    else{
      c.n=Number.isInteger(c.n)&&c.n>0?c.n:0;
      if(c.got!=null&&typeof c.got!=='string')delete c.got
    }
  }
  return ch;
});
achievement({g:'Fun',id:'chase',icon:'🎯',name:'Got it!',desc:'Pull your chase card.',test:()=>Object.values(prefs.chase||{}).some(c=>c.got)});
