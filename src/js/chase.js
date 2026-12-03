/* ---------- chase card ----------
   One card per set the player is hunting for: prefs.chase[setKey] = {k, n, got?}. n counts the packs opened in that set
   since it was pinned (record() adds them, up to and including the pack that pulls it); got is the date it was pulled.
   The odds come from cardChance() for the pack type in use. The pull is celebrated when the card is revealed, not when the
   pack is bought: entries carry chase:1, and cs:1 once the celebration has played. */
const TARGET='<svg class="tgt" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/></svg>';
const chaseOf=set=>(prefs.chase||{})[setKey(set)]||null;
/* "1 in 214 packs" (or "35% per pack" for likely cards); "50% chance within 148 packs" */
function oddsText(p){if(!p)return'not in these packs';return p>=.5?Math.round(p*100)+'% per pack':'1 in '+Math.round(1/p).toLocaleString('en-US')+' packs'}
const within=(p,q)=>p>=1?1:Math.max(1,Math.ceil(Math.log(1-q)/Math.log(1-p)));
function chaseHTML(set){
  const ch=chaseOf(set),c=ch&&set.cards.find(x=>x.k===ch.k);
  if(!c)return`<button class="chasepick" data-act="chasebinder">${TARGET}Pick a chase card</button>`;
  const T=packType(set),p=cardChance(set,c,T),pl=n=>n+' pack'+(n===1?'':'s');
  const line=ch.got?`<span class="cgot">Pulled after ${pl(ch.n)}!</span>`
    :`<span>${oddsText(p)}${p&&p<.5?` · 50% chance within ${pl(within(p,.5))}`:''}</span><span class="dim">${ch.n?pl(ch.n)+' opened so far':'not pulled yet'}</span>`;
  return`<div class="chase${ch.got?' got':''}" data-k="${esc(c.k)}" title="${esc(c.name)}"><div class="cth t${c.tier}"><div class="tf">${face(c,'thumb')}</div></div><div class="ctx"><span class="clab">${TARGET}Chase card</span><b>${esc(c.name)}</b>${line}</div>${ch.got?'<button class="btn" data-act="chasebinder">Pick another</button>':'<button class="x" data-act="unchase" aria-label="Stop chasing" title="Stop chasing">×</button>'}</div>`;
}
/* record() calls this for every pack opened in the set */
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
  const ch=chaseOf(st.set),n=ch&&ch.k===e.c.k?ch.n:0;let t=$('#ctoast');
  if(!t){t=document.createElement('div');t.id='ctoast';t.setAttribute('role','status');document.body.appendChild(t)}
  t.innerHTML=`${TARGET}<div><b>Chase card pulled!</b><span>${esc(e.c.name)}${n?` · after ${n} pack${n===1?'':'s'}`:''}</span></div>`;
  t.classList.remove('show');void t.offsetWidth;t.classList.add('show');
  clearTimeout(chaseToast.to);chaseToast.to=setTimeout(()=>t.classList.remove('show'),4500);
}
