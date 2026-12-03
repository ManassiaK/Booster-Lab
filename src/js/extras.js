/* ---------- extras: god packs, the play-money wallet, chaos packs ---------- */

/* A short message at the top of the screen (also read out: it's a status region). kind: '' gold, 'warn' red. */
function toast(html,kind){
  let t=$('#ctoast');if(!t){t=document.createElement('div');t.id='ctoast';t.setAttribute('role','status');document.body.appendChild(t)}
  t.innerHTML=html;t.className=kind||'';void t.offsetWidth;t.classList.add('show');
  clearTimeout(toast.to);toast.to=setTimeout(()=>t.classList.remove('show'),4500);
}

/* God pack (odds in odds.js): a banner over the single-pack grid, a golden flash, a charge and a chime. */
const godBanner=()=>'<p class="godban"><b>God pack!</b> Every card is Epic or better</p>';
function godFanfare(row){
  say('God pack! Every card is Epic or better.');
  if(row){S.chimeQ(6);return}
  S.charge(6,500);setTimeout(()=>{S.chime(6);const g=$('.grid',stage);if(g&&!reduced){const r=g.getBoundingClientRect();FX.burst(r.left+r.width/2,r.top+r.height/2,5,.8)}},500);
}

/* Play-money wallet (opt-in, prefs.wallet = {bal, daily, last}; cents). Each pack costs its price; a daily allowance is
   added for every day since the last visit (up to 30 days). With too little money the Open buttons are disabled. */
const WALLET={start:5000,daily:1000,add:2000};
function walletTick(){
  const w=prefs.wallet;if(!w)return;const t=localDate();
  if(w.last&&w.last<t&&w.daily){const d=Math.min(30,Math.round((Date.parse(t+'T12:00:00')-Date.parse(w.last+'T12:00:00'))/864e5));if(d>0)w.bal+=d*w.daily}
  if(w.last!==t){w.last=t;savePrefs()}
}
const packCost=()=>priceC(st.set.game,setKey(st.set),packType(st.set));
const affords=n=>!prefs.wallet||prefs.wallet.bal>=n*packCost();
/* Called before a pack is bought: false (with a message) if the wallet can't pay for n packs. */
function canPay(n){
  if(affords(n))return true;
  toast(`<div><b>Not enough play money</b><span>${n>1?n+' packs cost '+money(n*packCost()):'This pack costs '+money(packCost())} · you have ${money(prefs.wallet.bal)}. Top up in Stats.</span></div>`,'warn');
  return false;
}
function walletHTML(){
  const w=prefs.wallet;if(!w)return'';walletTick();const c=packCost(),n=Math.floor(w.bal/c);
  return`<p class="wallet${n<1?' empty':n<10?' low':''}">Play money <b>${money(w.bal)}</b> · ${n<1?'not enough for this pack':n+' pack'+(n===1?'':'s')+' left'}${w.daily?' · +'+money(w.daily)+' a day':''}</p>`;
}
function walletPanel(){
  const w=prefs.wallet;
  return`<details class="prices wallet"${st.walletOpen?' open':''}><summary>Play-money wallet${w?': '+money(w.bal):''}</summary>${w
    ?`<div class="pgrid"><label>Daily allowance<span class="pin">$<input type="number" inputmode="decimal" min="0" max="999" step="0.01" data-wallet="daily" value="${(w.daily/100).toFixed(2)}"></span></label></div>
      <p class="small dim">Each pack costs its price. When the wallet runs dry, packs can't be opened until the allowance or a top-up refills it.</p>
      <div class="actions left"><button class="btn" data-act="walletadd">Add ${money(WALLET.add)}</button><button class="btn" data-act="walletoff">Turn off the wallet</button></div>`
    :`<p class="small dim">Give yourself a budget: start with ${money(WALLET.start)}, get ${money(WALLET.daily)} a day, and each pack costs its price. Packs can't be opened when it runs out.</p>
      <button class="btn" data-act="walleton">Start a wallet</button>`}</details>`;
}

/* Chaos pack: a fifth "game" whose one set mixes Noctara with the remembered set of each real game whose cards are
   already saved in this browser (it never downloads anything). Each card keeps its own set: c.sk (set key), c.sn (set
   name), c.si (source order). Pulls go into that set's collection, so they show in its binder; the chaos set only keeps
   its own stats (packs, rarities, spend). */
function chaosSources(){
  const L=[{sk:'orig:gloam',name:'Noctara',cards:OSET.cards}];
  for(const g of['pkmn','mtg','ygo']){const r=prefs.set[g];if(!r)continue;const cs=getCache(cacheKey(g,r.id));if(Array.isArray(cs)&&cs.length)L.push({sk:g+':'+r.id,name:r.name,cards:cs})}
  return L;
}
function chaosCards(){const out=[];chaosSources().forEach((s,si)=>{for(const c of s.cards)out.push(Object.assign({},c,{sk:s.sk,sn:s.name,si}))});return out}
/* the collection a set's cards are counted in: for chaos, all of its sources merged (card keys don't collide across games) */
function setCol(set){
  if(set.game!=='chaos')return COL[setKey(set)]||{};
  const m={};for(const sk of new Set(set.cards.map(c=>c.sk)))Object.assign(m,COL[sk]||{});return m;
}
function chaosInfo(set){
  const L=[...new Set(set.cards.map(c=>c.sn))];
  return`<p class="small dim ptinfo">Mixes ${L.map(esc).join(' · ')}</p>${L.length<2?'<p class="small dim ptinfo">Open a Pokémon, Magic or Yu-Gi-Oh! set and it joins the mix.</p>':''}`;
}
