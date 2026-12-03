/* ---------- the hidden dev panel: open the page with #dev at the end of the address ----------
   Buttons for the dev switches (dev.js): a god pack next, the wallet balance, a pretend date, a seed, and two test
   sets made from Noctara's cards. Everything it does is real: packs count in your stats and the wallet is your wallet.
   A test set keeps its own collection and stats ("Reset this set" in Stats clears them). */
const DEVSETS={
  small:{name:'Test: small set',label:'Small set',cards:()=>[1,2,3,4,5,6].flatMap(t=>(byTier(OSET)[t]||[]).slice(0,2))},   /* 2 per tier: tiers run out */
  hits:{name:'Test: hits only',label:'Hits only',cards:()=>OSET.cards.filter(c=>c.tier>=4)}   /* Epic and up: every slot falls back */
};
const dayAfter=d=>{const t=new Date(d+'T12:00:00');t.setDate(t.getDate()+1);return localDate(t)};
function devHTML(){
  const w=prefs.wallet,god=DEV.god===true?1:DEV.god||0,set=st.set&&st.set.id.startsWith('dev-');
  return html`
    <div class="devh"><b>Dev</b><span class="dim">changes are real: export a backup first (Stats)</span>
      <button class="x" data-act="devclose" aria-label="Close the dev panel">×</button></div>
    <div class="devr"><span>God pack</span><span><button class="btn" data-act="devgod">Next pack</button>
      ${god?html`<i>${god} queued</i>`:''}</span></div>
    <div class="devr"><span>Wallet</span><span><input data-dev="wallet" type="number" min="0" step="0.01" aria-label="Wallet balance in dollars"
      value="${w?(w.bal/100).toFixed(2):''}" placeholder="off">${w?html`<button class="btn" data-act="devwalletoff">Off</button>`:''}</span></div>
    <div class="devr"><span>Date</span><span><i>${localDate()}${DEV.date?' (pretend)':''}</i><button class="btn" data-act="devday">+1 day</button>
      ${DEV.date?html`<button class="btn" data-act="devrealdate">Real date</button>`:''}</span></div>
    <div class="devr"><span>Seed</span><span><input data-dev="seed" type="number" step="1" aria-label="Random seed"
      value="${DEV.seed??''}" placeholder="random"><i>${DEV.seed!=null?'packs repeat':''}</i></span></div>
    <div class="devr"><span>Test sets</span><span>${Object.entries(DEVSETS).map(([k,s])=>html`
      <button class="btn${st.set&&st.set.id==='dev-'+k?' on':''}" data-act="devset" data-val="${k}">${s.label}</button>`)}
      ${set?html`<button class="btn" data-act="devback">Back</button>`:''}</span></div>`;
}
/* shown while the address ends in #dev; redrawn when a switch or a pack changes what it shows */
function devPanel(){
  let el=$('#devpanel');
  if(location.hash!=='#dev'){if(el)el.remove();return}
  if(!el){el=document.createElement('aside');el.id='devpanel';el.className='devp';el.setAttribute('aria-label','Dev panel');document.body.append(el)}
  const a=document.activeElement;if(el.contains(a)&&a.tagName==='INPUT')return;   /* don't redraw under a field being typed in */
  el.innerHTML=html`${devHTML()}`;
}
addEventListener('hashchange',devPanel);
for(const ev of['dev:force','pack:recorded','pack:shown','bulk:done'])on(ev,()=>devPanel());
act({
  devgod(){force({god:(DEV.god===true?1:DEV.god||0)+1})},
  devwalletoff(){force({wallet:false})},
  devday(){force({date:dayAfter(localDate())});walletTick();refresh()},
  devrealdate(){force({date:null});walletTick();refresh()},
  devset(b){const s=DEVSETS[b.dataset.val];if(s&&!st.busy)selectSet(OSET.game,{id:'dev-'+b.dataset.val,name:s.name,cards:s.cards()}).then(devPanel)},
  devback(){chooseGame(st.game).then(devPanel)},
  devclose(){location.hash=''},
});
onInput('[data-dev=wallet]',i=>{const v=parseFloat(i.value);i.blur();force({wallet:isNaN(v)?false:Math.round(Math.max(0,v)*100)})});
onInput('[data-dev=seed]',i=>{const v=parseInt(i.value,10);i.blur();if(!isNaN(v))force({seed:v})});
devPanel();
