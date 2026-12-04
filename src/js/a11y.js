/* ---------- keyboard and screen readers ----------
   Modals (zoom, the set picker, the confirm dialog) keep focus inside them: Tab wraps around. When one closes, focus
   goes back to whatever opened it (or, if that was re-rendered meanwhile, the element with the same data-k). A
   MutationObserver on `hidden` catches every way they open and close: buttons, the backdrop, Escape, closeAll. */
const MODALS=['#zoom','#picker','#confirm'].map(s=>$(s));
const focusables=m=>$$('button,[href],input,select,textarea,[tabindex]:not([tabindex="-1"])',m).filter(e=>!e.disabled&&e.getClientRects().length);
const topModal=()=>[...MODALS].reverse().find(m=>!m.hidden)||null;
/* the last element focused outside any modal: a dialog may move focus inside itself before the observer runs */
let lastFocus=null;document.addEventListener('focusin',e=>{if(!MODALS.some(m=>m.contains(e.target)))lastFocus=e.target},true);
function modalChanged(m){
  if(!m.hidden){if(!m._back)m._back=m.contains(document.activeElement)?lastFocus:document.activeElement;
    requestAnimationFrame(()=>{if(m.hidden||m.contains(document.activeElement))return;const f=focusables(m);(f[0]||m).focus({preventScroll:true})});return}
  let b=m._back;m._back=null;if(topModal())return;
  if(b&&!b.isConnected&&b.dataset&&b.dataset.k)b=$$('[data-k]',stage).find(e=>e.dataset.k===b.dataset.k);
  if(b&&b.isConnected&&b!==document.body)b.focus({preventScroll:true});
  /* nothing to go back to: never leave focus on a button inside the hidden modal (Space would press it) */
  if(m.contains(document.activeElement))document.activeElement.blur();
}
{
  const mo=new MutationObserver(recs=>recs.forEach(r=>modalChanged(r.target)));
  MODALS.forEach(m=>{
    m.tabIndex=-1;
    mo.observe(m,{attributes:true,attributeFilter:['hidden']})
  })
}
function trapTab(e){
  const m=topModal();if(!m)return;const f=focusables(m);if(!f.length){e.preventDefault();m.focus();return}
  const i=f.indexOf(document.activeElement);
  if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&(i<0||i===f.length-1)){e.preventDefault();f[0].focus()}
}
/* Arrow keys move between cards: the cards of a pack, and binder cards. Up and down jump a row (the row length is read
   from the layout, so it follows the screen width). */
function arrowNav(e){
  const t=e.target,d={ArrowLeft:-1,ArrowRight:1,ArrowUp:-2,ArrowDown:2}[e.key];
  if(d==null||topModal()||!t.matches||!t.matches('.slot,.bc[data-k]'))return false;
  const L=[...t.parentElement.children].filter(x=>x.matches('.slot,.bc[data-k]'));if(L.length<2)return false;
  const top=L[0].offsetTop,cols=Math.max(1,L.filter(x=>x.offsetTop===top).length),i=L.indexOf(t);
  const j=d===-1?i-1:d===1?i+1:d===-2?i-cols:i+cols;
  if(j>=0&&j<L.length){L[j].focus();L[j].scrollIntoView({block:'nearest'})}
  return true;
}
/* A polite live region reads out pulls as they're revealed: each card in a single pack, each finished Open 10 pack,
   the best pull, god packs. It's visually hidden. */
function say(msg){const r=$('#live');if(!r)return;r.textContent='';clearTimeout(say.t);say.t=setTimeout(()=>{r.textContent=msg},60)}
/* plain text (it goes to textContent and aria-label, never into HTML) */
const pullText=e=>e.c.rarity+(e.foil&&e.t<4?' foil':'')+': '+e.c.name+(e.isNew?', new':'');
on('card:revealed',(el,e,how)=>{if(how==='click'||how==='all')say(pullText(e))});
on('pack:done',(E,quiet)=>{if(!quiet)say(`Pack done: ${E.filter(e=>e.isNew).length} new. Best pull: ${pullText(E[E.length-1])}`)});
on('bulk:rowDone',(row,E,pi)=>say(`Pack ${pi+1}: best ${TIERS[Math.max(...E.map(e=>e.t))]}, ${E.filter(e=>e.isNew).length} new`));
on('bulk:done',P=>{const all=P.flat();say(`10 packs opened, ${all.filter(e=>e.isNew).length} new. Best pull: ${pullText(bestOf(all))}`)});
/* prefs.motion: 'reduce' or 'full' overrides the device's reduced-motion setting (Settings). body.reduce drives the CSS. */
const SYS_REDUCED=reduced;
savedPref('motion',v=>['reduce','full'].includes(v)?v:undefined);
function applyMotion(){reduced=prefs.motion?prefs.motion==='reduce':SYS_REDUCED;document.body.classList.toggle('reduce',reduced)}
applyMotion();
panel('settings',{order:30,html:()=>setRow('Motion',
  selectHTML('data-motion','Motion',[['','Match my device'],['reduce','Less motion'],['full','Full motion']],prefs.motion||''),
  `Less turns off shakes, bursts and most animations${prefs.motion?'':` · your device asks for ${SYS_REDUCED?'less':'full'}`}`)});
onInput('[data-motion]',i=>{if(i.value)prefs.motion=i.value;else delete prefs.motion;savePrefs();applyMotion()});
