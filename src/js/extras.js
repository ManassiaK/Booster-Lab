/* ---------- extras: god packs, the play-money wallet, chaos packs ---------- */

/* A short message at the top of the screen (also read out: it's a status region). kind: '' gold, 'warn' red. */
function toast(h,kind,ms=4500){
  let t=$('#ctoast');if(!t){t=document.createElement('div');t.id='ctoast';t.setAttribute('role','status');document.body.appendChild(t)}
  t.innerHTML=h;t.className=kind||'';void t.offsetWidth;t.classList.add('show');
  clearTimeout(toast.to);toast.to=setTimeout(()=>t.classList.remove('show'),ms);toast.until=Date.now()+ms;
}
/* Toasts that would spoil a pack (a milestone, an achievement) wait until its cards are all shown: the single pack's
   summary ('pack:done'), the Open 10 podium ('bulk:done') or Stats. Then they play one after another, each with fx(),
   for ms each (default 4500) and 300 ms apart. */
const LATER=[];
function toastLater(h,kind,fx,ms=4500){LATER.push([h,kind,fx,ms])}
function flushLater(){   /* after the other listeners, so what they queue joins in, and after a toast already showing */
  setTimeout(()=>{
    let at=Math.max(0,(toast.until||0)-Date.now());
    LATER.splice(0).forEach(([h,kind,fx,ms])=>{setTimeout(()=>{toast(h,kind,ms);if(fx)fx()},at);at+=ms+300});
  },700);
}
on('pack:done',flushLater);on('bulk:done',flushLater);on('view:stats',flushLater);

/* God pack (odds in odds.js): a banner over the single-pack grid, a golden flash, a charge and a chime. */
const godBanner=()=>html`<p class="godban"><b>God pack!</b> Every card is Epic or better</p>`;
/* The god pack's entrance (owner, 2026-12-05): before the tear the lights drop, the pack glows gold and a charge
   builds for GODFX.pre ms; the veil lifts once the cards are out, and gold sparkles rise off the table for GODFX.rise ms.
   Returns how long the tear must wait. glow.css draws it. */
const GODFX={pre:1150,rise:3200};
function godPrelude(pack){
  const box=pack.closest('.packbox'),v=document.body.appendChild(Object.assign(document.createElement('i'),{id:'godveil'}));
  if(box)box.classList.add('godglow');
  S.charge(6,GODFX.pre);setTimeout(shake,GODFX.pre);
  setTimeout(()=>godVeilOff(),GODFX.pre+TEAR_END+4000);   /* whatever happens, the lights come back */
  return GODFX.pre;
}
function godVeilOff(){const v=$('#godveil');if(!v)return;v.classList.add('out');setTimeout(()=>v.remove(),1400)}
function godFanfare(row){
  say('God pack! Every card is Epic or better.');
  if(row){S.chimeQ(6);return}
  S.charge(6,500);
  setTimeout(()=>{
    S.chime(6);
    const g=$('.grid',stage);
    if(g&&!reduced){
      const r=g.getBoundingClientRect();
      FX.burst(r.left+r.width/2,r.top+r.height/2,5,.8)
    }
  },500);
}

/* Play-money wallet (opt-in, prefs.wallet = {bal, daily, last}; cents). Each pack costs its price; a daily allowance is
   added for every day since the last visit (up to 30 days). With too little money the Open buttons are disabled. */
function walletTick(){
  const w=prefs.wallet;if(!w)return;const t=localDate();
  if(w.last&&w.last<t&&w.daily){const d=Math.min(30,Math.round((Date.parse(t+'T12:00:00')-Date.parse(w.last+'T12:00:00'))/864e5));if(d>0)w.bal+=d*w.daily}
  if(w.last!==t){w.last=t;savePrefs()}
}
const packCost=()=>priceC(st.set.game,setKey(st.set),packType(st.set));
const affords=(n,c)=>!prefs.wallet||prefs.wallet.bal>=(c??n*packCost());
/* Called before a pack is bought: false (with a message) if the wallet can't pay for n packs (c: their total, if not
   n times the pack price, like a booster box). */
function canPay(n,c){
  if(affords(n,c))return true;
  const cost=c!=null?n+' packs cost '+money(c):n>1?n+' packs cost '+money(n*packCost()):'This pack costs '+money(packCost());
  toast(html`<div><b>Not enough play money</b><span>${cost} · you have ${money(prefs.wallet.bal)}. Top up in Stats.</span></div>`,'warn');
  return false;
}
function walletHTML(){
  const w=prefs.wallet;if(!w)return'';walletTick();const c=packCost(),n=Math.floor(w.bal/c);
  const left=n<1?'not enough for this pack':n+' pack'+(n===1?'':'s')+' left';
  return html`<p class="wallet${n<1?' empty':n<10?' low':''}">Play money <b>${money(w.bal)}</b> · ${left}${w.daily?' · +'+money(w.daily)+' a day':''}</p>`;
}
function walletPanel(){
  const w=prefs.wallet;
  return html`
    <details class="prices wallet"${keep('wallet')}><summary>Play-money wallet${w?': '+money(w.bal):''}</summary>${w?html`
      <div class="pgrid"><label>Daily allowance<span class="pin">$<input type="number" inputmode="decimal" min="0" max="999" step="0.01"
        data-wallet="daily" value="${(w.daily/100).toFixed(2)}"></span></label></div>
      <p class="small dim">Each pack costs its price. When the wallet runs dry, packs can't be opened until the allowance or a top-up
        refills it.</p>
      <div class="actions left">
        <button class="btn" data-act="walletadd">Add ${money(WALLET.add)}</button><button class="btn" data-act="walletoff">Turn off the wallet</button>
      </div>`:html`
      <p class="small dim">Give yourself a budget: start with ${money(WALLET.start)}, get ${money(WALLET.daily)} a day, and each pack
        costs its price. Packs can't be opened when it runs out.</p>
      <button class="btn" data-act="walleton">Start a wallet</button>`}
    </details>`;
}

act({
  walleton(){st.keep.wallet=true;setPref('wallet',{bal:WALLET.start,daily:WALLET.daily,last:localDate()})},
  walletadd(){if(!prefs.wallet)return;prefs.wallet.bal+=WALLET.add;st.keep.wallet=true;setPref('wallet',prefs.wallet)},
  walletoff(){st.keep.wallet=true;setPref('wallet',null)},
});
/* the daily allowance input (Stats): saves on change */
onInput('[data-wallet]',i=>{
  if(!prefs.wallet)return;
  const n=parseFloat(i.value);
  prefs.wallet.daily=isNaN(n)?0:Math.round(Math.min(999,Math.max(0,n))*100);
  i.value=(prefs.wallet.daily/100).toFixed(2);
  savePrefs();
});
/* dev switch: force({wallet: cents}) sets the balance (starting the wallet); force({wallet: false}) turns it off */
on('dev:force',o=>{
  if(!('wallet' in o))return;
  setPref('wallet',o.wallet===false?null:Object.assign({daily:WALLET.daily,last:localDate()},prefs.wallet,{bal:o.wallet}));
});
/* god packs: counted, then celebrated when the pack is shown (single) or its row's turn comes (Open 10) */
on('pack:recorded',(E,{ss})=>{if(E.god){STATS.god=(STATS.god||0)+1;ss.god=(ss.god||0)+1}});
on('pack:shown',E=>{godVeilOff();if(E.god){godFanfare();FX.rise($('.grid',stage),5,GODFX.rise)}});
on('bulk:row',(row,E)=>{if(E.god){row.classList.add('god');godFanfare(true)}});
/* the wallet: pays for each pack, and can refuse one */
on('pack:canOpen',(n,c)=>canPay(n,c));
on('pack:canAfford',(n,c)=>affords(n,c));
on('pack:recorded',(E,{cents})=>{if(prefs.wallet){prefs.wallet.bal=Math.max(0,prefs.wallet.bal-cents);savePrefs()}});
panel('pack:above',{order:20,html:()=>walletHTML()});
panel('stats:money',{order:10,html:()=>walletPanel()});
/* prefs.wallet: {bal, daily, last}, in cents */
savedPref('wallet',w=>{
  if(!isObj(w))return;
  const int=v=>Number.isInteger(v)&&v>=0;
  if(!int(w.bal))w.bal=0;
  if(!int(w.daily))w.daily=0;
  if(typeof w.last!=='string')w.last='';
  return w;
});
achievement({g:'Fun',id:'god',icon:'👑',name:'Blessed',desc:'Open a god pack.',test:X=>(X.S.god||0)>0});
