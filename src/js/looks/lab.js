/* look: Specimen Lab, a blueprint (its style is src/css/looks/lab.css) */
/* What the look draws itself: the zone letters and numbers in the drawing's border, and the title block at the foot of
   the sheet. The title block is live: the set, today's date, REV (packs opened so far) and SHEET (the tab that is open).
   It is refilled whenever the stage is redrawn or a tab changes (one observer, at most once a frame). */
let labTb=null,labMo=null,labRaf=0;
const labZone=s=>html`${s.split('').map(c=>html`<i>${c}</i>`)}`;
function labFill(){
  labRaf=0;
  if(!labTb||!labTb.isConnected||!lookIs('lab'))return;
  const T=$$('.tabs button').filter(b=>!b.hidden),i=Math.max(0,T.findIndex(b=>b.classList.contains('on')));
  const G=GAMES[st.game]||{},code=String(G.short||'').replace(/[^A-Za-z]/g,'').slice(0,3).toUpperCase()||'GEN';
  const cell=(l,v,c)=>html`<span class="${c||''}"><i>${l}</i><b>${v}</b></span>`;
  labTb.innerHTML=html`
    ${cell('Title','Booster Lab','lk-lab-w lk-lab-tt')}${cell('Dwg no.','BL-'+code+'-001')}
    ${cell('Set',st.set?st.set.name:'to be confirmed','lk-lab-w')}${cell('Scale','1:1')}
    ${cell('Date',localDate())}${cell('Sheet',(i+1)+' of '+T.length)}${cell('Rev',STATS.packs||0)}`;
}
const labAsk=()=>{if(!labRaf)labRaf=requestAnimationFrame(labFill)};
look({id:'lab',name:'Specimen Lab',bar:'#0d3b8c',
  on(){
    lookEl('lk-lab-zn lk-lab-zt',labZone('12345678'));
    lookEl('lk-lab-zn lk-lab-zb',labZone('12345678'));
    lookEl('lk-lab-zn lk-lab-zl',labZone('ABCDEF'));
    lookEl('lk-lab-zn lk-lab-zr',labZone('ABCDEF'));
    labTb=lookEl('lk-lab-tb','',$('.app'));
    labMo=new MutationObserver(labAsk);
    labMo.observe($('#stage'),{childList:true});
    labMo.observe($('.tabs'),{attributes:true,subtree:true,attributeFilter:['class','hidden']});
    labMo.observe($('#setname'),{childList:true,characterData:true,subtree:true});
    labAsk();
  },
  off(){
    if(labMo)labMo.disconnect();
    cancelAnimationFrame(labRaf);
    labMo=null;labTb=null;labRaf=0;
  }});
