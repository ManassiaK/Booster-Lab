/* ---------- the rare tell ----------
   In a single pack, a face-down Ultra or Secret gives a subtle sign before you flip it: a faint light rising up its back
   (tell.css) and a low hum when you point at it or focus it. Flipping the card ends it. On by default; Settings turns it
   off (prefs.tell = false). Open 10 has no tell: its cards turn by themselves. */
const TELL_TIER=5;
savedPref('tell',v=>v===false?false:undefined);
S.hum=function(){
  if(!this.ok())return;
  const t=this.ctx.currentTime;
  this.tone(t,64,.9,'sine',.09,58);
  this.tone(t,128,.7,'triangle',.025,118);   /* the overtone, for small speakers that can't play the low note */
};
function markTells(E){
  if(prefs.tell===false)return;
  for(const s of $$('.slot',stage)){
    const e=E[+s.dataset.i];
    if(!e||e.t<TELL_TIER||s.dataset.state!=='down')continue;
    s.classList.add('tell');
    const hum=()=>{if(s.dataset.state==='down'&&s.classList.contains('tell')){S.init();S.hum()}};
    s.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')hum()});
    s.addEventListener('focus',hum);
  }
}
on('reveal:drawn',E=>markTells(E));
panel('settings',{order:40,html:()=>setRow('Rare tell',
  html`<input type="checkbox" data-tell aria-label="Rare tell" ${prefs.tell===false?'':'checked'}>`,
  'a face-down Ultra or Secret shimmers and hums before you flip it')});
onInput('[data-tell]',i=>{
  if(i.checked)delete prefs.tell;else prefs.tell=false;savePrefs();
  if(st.pack&&st.mode==='reveal'){if(i.checked)markTells(st.pack);else $$('.slot.tell',stage).forEach(s=>s.classList.remove('tell'))}
});
expose({markTells});
