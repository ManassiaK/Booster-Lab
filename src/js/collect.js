/* ---------- what a pack added to the collection ----------
   Two things the pages show about cards just pulled, for this visit only (nothing is saved):
   - The pack summary (and the end of an Open 10 or a box) says how far the set is now, and its bar grows by what the
     pack added, the first time it is on screen.
   - New cards are marked in the Binder: a dot on the Binder tab, NEW on each card and a New filter, until the Binder is
     left again. They are counted once a pack's cards are all shown, so the dot gives nothing away. */
const FRESH={sets:{},wait:[],popped:null,podium:2900};
/* sets: set key -> Set of card keys; wait: packs whose cards aren't all shown yet; podium: ms an Open 10's bar waits, so it
   grows after the best three have turned */
const freshOf=set=>(set&&FRESH.sets[setKey(set)])||null;
const isFresh=c=>{const F=freshOf(st.set);return!!F&&F.has(c.k)};
function freshFlush(){
  for(const[E,sk]of FRESH.wait.splice(0))for(const e of E)if(e.isNew){
    const k=e.c.sk||sk;(FRESH.sets[k]||(FRESH.sets[k]=new Set())).add(e.c.k)}
}
function freshDot(){
  const b=$('.tabs [data-tab=binder]');if(!b)return;
  const F=freshOf(st.set),n=F&&st.tab!=='binder'?F.size:0,d=$('.newdot',b);
  if(n&&!d)b.insertAdjacentHTML('beforeend','<i class="newdot"></i>');else if(!n&&d)d.remove();
  if(n)b.title=n+' new card'+(n===1?'':'s')+' since you last looked';else b.removeAttribute('title');
}
on('pack:recorded',(E,{sk})=>{
  if(st.mode!=='bulk')freshFlush();   /* a pack left half turned: its cards count from the next one on */
  FRESH.wait.push([E,sk]);
});
on('pack:done',(E,quiet)=>{if(!quiet){freshFlush();freshDot()}});
on('bulk:done',()=>{freshFlush();freshDot()});
on('set:selected',()=>{if(st.tab==='binder'&&FRESH.seen)delete FRESH.sets[FRESH.seen];FRESH.seen=null;freshDot()});
on('tab:changed',(t,was)=>{
  if(was==='binder'&&t!=='binder'&&FRESH.seen){delete FRESH.sets[FRESH.seen];FRESH.seen=null}
  freshDot();
});
/* the bar grows from where it was: from and to are percentages. With scale, not width, so no frame lays the page out again. */
function growBar(bar,from,to,delay=0){
  const i=bar&&$('i',bar);if(!i||reduced||to<=from)return;
  const transformOrigin='0 50%';
  i.animate([{scale:from/to+' 1',transformOrigin},{scale:'1 1',transformOrigin}],{duration:900,delay,easing:'cubic-bezier(.2,.8,.2,1)',fill:'backwards'});
}
/* the Binder: its bar grows by the new cards, which pop in one after another, the first time they're shown */
on('view:binder',set=>{
  const sk=setKey(set),F=freshOf(set);FRESH.seen=sk;
  if(!F||FRESH.popped===F)return;FRESH.popped=F;
  const col=setCol(set),own=set.cards.filter(c=>col[c.k]).length,pc=n=>n/set.cards.length*100;
  growBar($('.bhead .bar',stage),pc(Math.max(0,own-F.size)),pc(own),150);
  if(!reduced)$$('.bc.fresh',stage).slice(0,40).forEach((c,i)=>c.animate([{opacity:0,scale:.5},{opacity:1,scale:1.07,offset:.7},{scale:1}],
    {duration:380,delay:120+i*45,easing:'ease-out',fill:'backwards'}));
});
/* the summary's line. Not for Chaos: its cards go to several sets. */
function progressHTML(n){
  const set=st.set;if(!set||!hasBinder()||!set.cards.length)return'';
  const col=setCol(set),own=set.cards.filter(c=>col[c.k]).length,pc=x=>Math.round(x/set.cards.length*1000)/10;
  return html`
    <div class="sumprog" data-from="${pc(own-n)}" data-to="${pc(own)}">
      <span><b>${own}</b> of ${set.cards.length} collected${n?html` <em>+${n}</em>`:''}</span>
      <div class="bar"><i style="width:${pc(own)}%"></i></div></div>`;
}
/* once per opening, when the line is first on screen */
const PROG=new IntersectionObserver(L=>{
  for(const o of L)if(o.isIntersecting){
    PROG.unobserve(o.target);if(st.progSeen===st.packId)continue;
    const d=o.target.dataset;st.progSeen=st.packId;
    growBar($('.bar',o.target),+d.from,+d.to,st.mode==='bulk'?FRESH.podium:200);
  }
},{threshold:.6});
on('pack:done',E=>{
  const p=$('#summary .sum p');if(!p)return;
  p.insertAdjacentHTML('afterend',String(progressHTML(E.filter(e=>e.isNew).length)));
  const b=$('#summary .sumprog');if(b)PROG.observe(b);
});
panel('bulk:head',{order:10,html:P=>progressHTML(P.flat().filter(e=>e.isNew).length)});
on('bulk:done',()=>{const b=$('.sumprog',stage);if(b)PROG.observe(b)});
expose({FRESH,freshOf});
