/* ---------- from one zoomed card to the next ----------
   A zoomed card knows the cards it was picked from (the pack, a summary's row, the Binder as it is filtered now): the
   arrows at the sides, the arrow keys, or a sideways swipe on the card go to the one before or after it. Face-down
   cards are never in the list. Closing gives the focus back to the card last looked at.
   A card opened from the page also grows out of its place there. */
const BR={L:[],i:-1};   /* L: [{c, foil, el()}], i: the one shown */
const brEl=k=>$$('[data-k]',stage).find(e=>e.dataset.k===k);
function browseList(el){
  if(el.matches('.slot'))return st.pack.map((e,i)=>({c:e.c,foil:e.foil,up:e.up,el:()=>$(`.slot[data-i="${i}"]`,stage)})).filter(o=>o.up);
  if(el.matches('.bc'))return binderCards(st.set,setCol(st.set)).map(c=>({c,foil:c.tier>=4,el:()=>brEl(c.k)}));
  const by=new Map(st.set.cards.map(c=>[c.k,c]));   /* a summary's thumbnails, the cards of an Open 10, the podium */
  return $$('[data-k]',stage).filter(e=>e.classList[0]===el.classList[0]&&by.has(e.dataset.k))
    .map(e=>({c:by.get(e.dataset.k),foil:e.dataset.foil?true:by.get(e.dataset.k).tier>=4,el:()=>e}));
}
const brFace=el=>$('.inner,.tf,.bface',el)||el;
/* the zoomed card starts where (and as big as) the card on the page is, and grows into place */
function growFrom(el){
  const c=$('#zoom .zcard'),a=brFace(el).getBoundingClientRect(),b=c.getBoundingClientRect();
  if(reduced||!a.width||!b.width||a.bottom<0||a.top>innerHeight)return;
  c.animate([{transform:`translate(${a.left+a.width/2-b.left-b.width/2}px,${a.top+a.height/2-b.top-b.height/2}px) scale(${a.width/b.width})`},{}],
    {duration:300,easing:'cubic-bezier(.2,.9,.25,1.04)'});
  const n=$('#zoom .zinfo');if(n)n.animate([{opacity:0,translate:'0 14px'},{}],{duration:240,delay:110,easing:'ease-out',fill:'backwards'});
}
on('zoom:drawn',(c,foil,el)=>{
  if(el){
    BR.L=browseList(el);BR.i=BR.L.findIndex(o=>o.c.k===c.k&&(el.matches('.bc')||o.el()===el));
    growFrom(el);
  }else if(!(BR.L[BR.i]&&BR.L[BR.i].c.k===c.k))BR.L=[];   /* drawn again (a chase card picked) keeps its place */
  if(BR.i<0||BR.L.length<2)return;
  const off=d=>BR.L[BR.i+d]?'':raw(' disabled'),chevron=path=>html`
    <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"
      stroke-linejoin="round" aria-hidden="true"><path d="${path}"/></svg>`;
  $('#zoom').insertAdjacentHTML('beforeend',String(html`
    <button class="iconbtn znav zprev" data-act="zprev" aria-label="Previous card"${off(-1)}>${chevron('M15 5l-7 7 7 7')}</button>
    <button class="iconbtn znav znext" data-act="znext" aria-label="Next card"${off(1)}>${chevron('M9 5l7 7-7 7')}</button>`));
});
/* d: 1 the next card, -1 the one before. False when there is none (or the zoom shows a single card) */
function browse(d){
  const z=$('#zoom'),o=BR.L[BR.i+d];if(z.hidden||!o||!$('.znav',z))return false;
  BR.i+=d;S.init();S.flick();zoom(o.c,o.foil);
  const f=$(d>0?'.znext':'.zprev',z),e=o.el();
  (f.disabled?$('.zbtns .btn:last-child',z):f).focus({preventScroll:true});
  if(e){z._back=e;e.scrollIntoView({block:'nearest'})}
  if(!reduced)$('.zcard',z).animate([{translate:d*90+'px 0',opacity:0},{}],{duration:230,easing:'cubic-bezier(.2,.9,.3,1)'});
  const n=BR.L[BR.i+d];if(n&&(n.c.imgL||n.c.img))IMG.prefetch([n.c.imgL||n.c.img]);   /* the one after it is ready by then */
  say(o.c.name+', '+(BR.i+1)+' of '+BR.L.length);
  return true;
}
act({znext(){browse(1)},zprev(){browse(-1)}});
addEventListener('keydown',e=>{
  if((e.key==='ArrowRight'||e.key==='ArrowLeft')&&topModal()===$('#zoom')&&browse(e.key==='ArrowRight'?1:-1))e.preventDefault();
});
/* touch: the card follows the finger; far enough and the next one comes in, else it springs back */
const BRSW={far:48};
{
  const z=$('#zoom');let x=null,y=0,d=0,c=null;
  const forget=()=>{x=null;d=0;c=null};
  const back=()=>{
    if(c&&c.isConnected&&d){c.style.translate='';c.animate([{translate:d+'px 0'},{}],{duration:220,easing:'cubic-bezier(.2,.9,.3,1.2)'})}
    forget();
  };
  z.addEventListener('pointerdown',e=>{
    if(e.pointerType==='mouse'||!e.isPrimary||!$('.znav',z))return;
    c=e.target.closest('.zcard');x=c?e.clientX:null;y=e.clientY;d=0;
  });
  /* a finger lifted while it still moves is a fling to the browser, and the next tap then only stops the fling: so a
     sideways swipe is not its business (up and down still scrolls, two fingers still zoom) */
  z.addEventListener('touchmove',e=>{
    const t=e.touches[0];
    if(x!=null&&e.cancelable&&e.touches.length===1&&Math.abs(t.clientX-x)>Math.abs(t.clientY-y))e.preventDefault();
  },{passive:false});
  z.addEventListener('pointermove',e=>{
    if(x==null)return;const m=e.clientX-x;
    d=m*(BR.L[BR.i+(m<0?1:-1)]?.85:.22);c.style.translate=d.toFixed(1)+'px 0';   /* at either end it holds back */
  });
  z.addEventListener('pointerup',()=>{
    if(x==null)return;
    const to=Math.abs(d)>BRSW.far?(d<0?1:-1):0;
    if(!to||!BR.L[BR.i+to]){back();return}
    /* after the touch has ended: replacing the card under a finger still lifting makes the browser lose the next tap */
    forget();setTimeout(()=>browse(to),0);
  });
  z.addEventListener('pointercancel',back);
}
expose({BR,browse});
