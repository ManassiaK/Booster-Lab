/* ---------- looks ----------
   The whole interface in another style: Settings > Look, or the L key for the next one. A look is two files:
   - src/css/looks/<id>.css, whose every rule sits under body[data-look=<id>], so it changes nothing until it is picked;
   - src/js/looks/<id>.js, which names it: look({id, name, bar, on(), off()}). bar is the phone's browser-bar color;
     on() and off() add and remove whatever extra elements the look draws (a ticker, a clock). lookEl() makes one.
   No look at all is "Classic": the page as base.css draws it. A look restyles what is around the cards and packs
   (the header, buttons, panels, tables, dialogs, the table under the cards), never the cards and packs themselves. */
savedPref('look',v=>LOOKS.some(l=>l.id===v)?v:undefined);
const curLook=()=>LOOKS.find(l=>l.id===prefs.look)||null;
const lookIs=id=>document.body.dataset.look===id;
/* an element of a look's own, added to the page (or to `into`); lookClear() removes them all when the look goes */
function lookEl(cls,inner,into){
  const e=document.createElement('div');e.className='lk '+cls;e.setAttribute('aria-hidden','true');
  if(inner)e.innerHTML=inner;
  (into||document.body).appendChild(e);return e;
}
const lookClear=()=>$$('.lk').forEach(e=>e.remove());
function applyLook(){
  const L=curLook(),was=applyLook.cur,m=$('meta[name=theme-color]');
  if(was===L&&applyLook.done)return;
  if(was){if(was.off)was.off();lookClear()}
  if(L)document.body.dataset.look=L.id;else delete document.body.dataset.look;
  if(m){if(!applyLook.bar0)applyLook.bar0=m.content;m.content=(L&&L.bar)||applyLook.bar0}
  applyLook.cur=L;applyLook.done=true;
  if(L&&L.on)L.on();
}
function setLook(id){
  if(id&&LOOKS.some(l=>l.id===id))prefs.look=id;else delete prefs.look;
  savePrefs();applyLook();refresh();drawSettings();
}
panel('settings',{order:5,html:()=>setRow('Look',
  selectHTML('data-look','Look',[['','Classic']].concat(LOOKS.map(l=>[l.id,l.name])),prefs.look||''),
  'the style of the whole page · the L key switches to the next one')});
onInput('[data-look]',i=>setLook(i.value));
shortcut('l','Next look',()=>{
  const ids=[''].concat(LOOKS.map(l=>l.id)),id=ids[(ids.indexOf(prefs.look||'')+1)%ids.length];
  setLook(id);
  toast(html`<div><b>${id?curLook().name:'Classic'}</b><span>Look ${ids.indexOf(id)+1} of ${ids.length} · L for the next</span></div>`,'undo',1800);
});
expose({setLook,LOOKS});
applyLook();
