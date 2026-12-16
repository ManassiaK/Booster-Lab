/* ---------- swipe to tear ----------
   Tear the pack yourself, the way Pokemon TCG Pocket does it (owner, 2026-12-15; measured from a recording of the app):
   a thin line across the top with a glint running along it (.pguide); press there and swipe across, and the lights drop,
   a thick trail of light follows the finger, the strip curls up behind it, and it crackles and ticks quietly as it goes.
   Let go past TRACE.need (or pass the far edge, or flick) and it bursts: a flash, the loud rip, and the strip spins off.
   Let go sooner and it closes again. The cut keeps the path the finger took. Either direction works.
   A tap, the Open pack button and the keys still open the pack by themselves (tearPack in reveal.js).
   TR is the swipe in progress: mode '' (none), 'press' (down, not moving yet), 'drag', 'heal' (closing) or 'held'
   (let go: the burst is next, after a god pack's entrance). h: how far the strip is cut, 0-100, from the side it
   started at; goal: where the finger is; ys: how far the cut strays from the straight line, per percent of the width. */
const TR={mode:'',pack:null};
const traceX=u=>TR.dir>0?u:100-u;   /* along the swipe <-> across the pack (its own inverse) */
const traceOff=x=>TR.ys[Math.round(Math.max(0,Math.min(100,traceX(x))))]*(TR.fade??1);
/* what the pack gets once it is drawn: the line, and an area across its top where a finger swipes instead of scrolling */
on('pack:drawn',pack=>{
  if(!pack)return;
  $('.ptilt',pack).insertAdjacentHTML('beforeend','<i class="pguide" aria-hidden="true"><i></i></i>');
  pack.insertAdjacentHTML('beforeend','<i class="pgrab" aria-hidden="true"></i>');
  pack.addEventListener('pointerdown',tracePress);
  pack.addEventListener('dragstart',e=>e.preventDefault());
});
function tracePress(e){
  if(!e.isPrimary||e.button>0||st.busy||!st.set||TR.mode==='held')return;
  traceClear();S.init();
  const pack=e.currentTarget;
  Object.assign(TR,{mode:'press',pack,id:e.pointerId,used:false,touch:e.pointerType==='touch',top:!!e.target.closest('.pgrab'),
    x0:e.clientX,y0:e.clientY,x:e.clientX,y:e.clientY,at:[]});
}
/* the click that ends a swipe is swallowed (reveal.js SW): it would open the pack, or skip the tear it just started */
const traceEat=()=>{SW.suppress=true;setTimeout(()=>{SW.suppress=false},TR.touch?250:0)};
document.addEventListener('pointermove',e=>{
  if(e.pointerId!==TR.id||TR.mode!=='press'&&TR.mode!=='drag')return;
  if(!e.buttons)return traceLift(false);
  TR.x=e.clientX;TR.y=e.clientY;
  TR.at.push([e.timeStamp,TR.x]);while(TR.at.length>2&&e.timeStamp-TR.at[0][0]>TRACE.flickMs)TR.at.shift();
  if(TR.mode==='press')traceBegin();
});
function traceBegin(){
  const dx=TR.x-TR.x0,dy=TR.y-TR.y0,pack=TR.pack;
  if(!TR.top){   /* a sideways swipe lower down: show where to do it */
    if(Math.abs(dx)>TRACE.low&&Math.abs(dx)>2*Math.abs(dy)){
      TR.mode='';TR.used=true;pack.classList.remove('nudge');void pack.offsetWidth;pack.classList.add('nudge')}
    return;
  }
  if(Math.abs(dx)<TRACE.start||Math.abs(dx)<Math.abs(dy)*.6)return;
  TR.used=true;
  if(!allowed('pack:canAfford',1)){TR.mode='';allowed('pack:canOpen',1);return}   /* says why */
  if(pack._drop)pack._drop.finish();
  const box=pack.parentNode,d=box.dataset;
  Object.assign(TR,{mode:'drag',dir:dx>0?1:-1,h:0,goal:0,off:0,fade:1,ys:new Float32Array(101),last:0,drawn:-1,
    seed:+d.seed,flat:!!d.flat,grain:1,tick:TRACE.tick,ptop:$('.ptop',pack),pbody:$('.pbody',pack)});
  /* the cut part of the strip is a second copy of it, so it can lift while the rest still holds */
  const up=TR.up=TR.ptop.cloneNode(true);up.className='plift';TR.ptop.after(up);
  up.insertAdjacentHTML('beforeend','<i class="pbend"></i>');   /* its shading, as wide as the cut */
  Object.assign(TR,{bend:up.lastChild,face:TR.ptop.firstElementChild,guide:$('.pguide',pack)});
  pack.style.setProperty('--d',TR.dir);pack.classList.remove('nudge');pack.classList.add('tearing');
  const t=TR.el=document.createElement('div');t.id='trace';t.setAttribute('aria-hidden','true');
  t.innerHTML='<i class="veil"></i><svg><g><polyline/><polyline/><polyline/></g></svg><i class="burst"></i>';
  document.body.appendChild(t);TR.lines=$$('polyline',t);TR.glow=$('svg',t);
  requestAnimationFrame(traceStep);
}
function traceStep(now){
  if(TR.mode!=='drag'&&TR.mode!=='heal')return;
  if(!TR.pack.isConnected||st.busy)return traceClear();   /* the page moved on */
  const r=$('.ptilt',TR.pack).getBoundingClientRect(),dt=Math.min(64,now-(TR.last||now-16.7));TR.last=now;
  const ease=k=>1-Math.pow(1-k,dt/16.7);
  if(TR.mode==='heal'){
    TR.h-=Math.max(TR.h*ease(TRACE.heal),dt*.02);TR.fade=Math.max(0,TR.h/TR.h1);
    if(TR.h<=.5)return traceClear();
  }else{
    const u=traceX((TR.x-r.left)/r.width*100),from=TR.h;
    TR.goal=Math.max(TR.goal,Math.min(100,u));   /* a cut doesn't close when the finger goes back */
    TR.h+=(TR.goal-TR.h)*ease(TRACE.follow);
    const was=TR.off,to=Math.max(TRACE.up,Math.min(TRACE.down,(TR.y-TR.y0)/r.height*100*TRACE.slant));
    TR.off+=(to-TR.off)*ease(TRACE.follow*.6);
    const a=Math.round(from),b=Math.round(TR.h);
    for(let i=a;i<=100;i++)TR.ys[i]=i<b?was+(TR.off-was)*(i-a)/(b-a):TR.off;
    traceFeel(TR.h-from,dt);
    if(TR.goal>=100&&TR.h>97)return traceDone();
  }
  traceDraw(r);requestAnimationFrame(traceStep);
}
/* one crackle and one tick per bit of strip that gives, so a slow swipe picks at it and a fast one zips */
function traceFeel(dh,dt){
  if((TR.grain-=dh)<0){TR.grain=S.rnd(TRACE.grain);S.trace(Math.min(1,dh/dt/TRACE.fast))}
  if((TR.tick-=dh)<0){TR.tick=TRACE.tick;buzz('trace')}
}
function traceDraw(r){
  const h=TR.h,x=traceX(h),y=packCut.Y+traceOff(x);
  const cut=packCut(TR.seed,TR.flat,traceOff);
  TR.ptop.style.clipPath=cut.top;TR.pbody.style.clipPath=cut.body;
  /* set on the pieces themselves: a CSS variable on the pack would restyle everything in it, each frame */
  const R=TR.dir>0,L=(R?h:0).toFixed(2)+'%',E=(R?0:h).toFixed(2)+'%';
  TR.face.style.clipPath=`inset(0 ${E} 0 ${L})`;TR.guide.style.clipPath=`inset(-12px ${E} -12px ${L})`;
  TR.bend.style.width=h.toFixed(2)+'%';
  /* the lifted part: its outer corner bends back further the more is cut, and it turns a little about the cut's end */
  const bend=u=>TRACE.curl*Math.pow((h-u)/100,1.5),T=[],B=[];
  for(let u=0;;u+=4){const v=Math.min(u,h);T.push([traceX(v),(TR.flat||v%8?0:1.4)+bend(v)]);if(v===h)break}
  for(const p of cut.pts)if(traceX(p[0])<=h)B.push(p);
  if(TR.dir>0)B.reverse();
  TR.up.style.clipPath=packCut.poly([...T,[x,y],...B,[traceX(0),packCut.Y-1+traceOff(traceX(0))]]);
  TR.up.style.transformOrigin=`${x}% ${y}%`;
  TR.up.style.transform=`rotate(${(TR.dir*TRACE.lift*h/100).toFixed(2)}deg)`;
  /* the trail, in screen pixels: above the dark, as it is the one thing that stays bright */
  const P=[];
  for(let u=0;;u+=3){
    const v=Math.min(u,h),px=traceX(v);
    P.push((r.left+px/100*r.width).toFixed(1)+','+(r.top+(packCut.Y+traceOff(px))/100*r.height).toFixed(1));
    if(v===h)break;
  }
  TR.lines.forEach(l=>l.setAttribute('points',P.join(' ')));
  TR.glow.style.opacity=Math.min(1,h/6).toFixed(2);
}
/* let go (done: false when the browser took the touch away; now: when, to tell a flick from a finger that had stopped) */
function traceLift(done,now=0){
  if(TR.mode==='press'){TR.mode='';return}   /* a tap: its click opens the pack */
  if(TR.mode!=='drag')return;
  const w=TR.pack.offsetWidth,go=(TR.x-TR.x0)*TR.dir,a=TR.at[0],b=TR.at[TR.at.length-1];
  const v=b&&b[0]>a[0]&&now-b[0]<TRACE.flickMs/2?(b[1]-a[1])*TR.dir/(b[0]-a[0]):0;   /* px per ms, over the last moments */
  if(done&&Math.abs(TR.x-TR.x0)<TRACE.tap&&Math.abs(TR.y-TR.y0)<TRACE.tap){TR.used=false;traceClear();return}   /* a shaky tap */
  const u=traceX((TR.x-$('.ptilt',TR.pack).getBoundingClientRect().left)/w*100),at=Math.max(TR.goal,Math.min(100,u));
  if(done&&go>w*TRACE.min&&at+Math.max(0,v)*TRACE.flick/w*100>=TRACE.need)return traceDone();
  TR.mode='heal';TR.h1=Math.max(TR.h,1);TR.el.classList.add('off');
}
function traceUp(e){
  if(e.pointerId!==TR.id)return;
  if(e.type==='pointerup'){TR.x=e.clientX;TR.y=e.clientY}
  traceLift(e.type==='pointerup',e.timeStamp);TR.id=null;
  if(TR.used)traceEat();   /* also when it opened before the finger was lifted */
}
document.addEventListener('pointerup',traceUp);document.addEventListener('pointercancel',traceUp);
/* cut through: the pack opens for real (it is drawn and counted now). A god pack holds here, glowing gold, first. */
function traceDone(){
  TR.mode='held';const t=TR.el;setTimeout(()=>t.remove(),GODFX.pre+3000);   /* whatever happens, the light goes */
  for(let i=Math.round(TR.h);i<=100;i++)TR.ys[i]=TR.off;
  openPack(true);
  if(!st.busy||!TR.pack.isConnected)return traceClear();
  if(reduced)return traceClear(true);
  if(st.pack.god){TR.h=100;traceDraw($('.ptilt',TR.pack).getBoundingClientRect());TR.el.classList.add('gold')}
}
on('pack:tear',(phase,pack)=>{
  if(phase!=='burst'||TR.pack!==pack||TR.mode!=='held')return;
  const t=TR.el,r=$('.ptilt',pack).getBoundingClientRect(),cut=packCut(TR.seed,TR.flat,traceOff),b=$('.burst',t).style;
  TR.ptop.style.clipPath=cut.top;TR.pbody.style.clipPath=cut.body;$('.prip polyline',pack).setAttribute('points',cut.line);
  /* the mouth: from the cut up to the back wall, which bows away in the middle (.pinside is a fifth of the pack high) */
  const M=cut.pts.map(p=>[p[0],p[1]*5]),wall=x=>(packCut.Y+traceOff(x)-TRACE.mouth*(1+.35*Math.cos(x/50*Math.PI)))*5;
  $('.pinside',pack).style.clipPath=packCut.poly([...M,...[99,80,65,50,35,20,1.5].map(x=>[x,wall(x)])]);
  TR.up.remove();TR.face.style.clipPath='';pack.classList.remove('tearing');
  b.left=r.left+r.width/2+'px';b.top=r.top+r.height*(packCut.Y+traceOff(50))/100+'px';b.width=r.width*1.9+'px';
  t.classList.add('go');TR.mode='';TR.el=null;setTimeout(()=>t.remove(),900);
});
/* back to a whole pack (keep: leave the cut as it is) */
function traceClear(keep){
  const p=TR.pack;TR.mode='';
  if(TR.el){TR.el.remove();TR.el=null}
  if(TR.up){TR.up.remove();TR.up=null}
  if(!p||!p.classList.contains('tearing'))return;
  p.classList.remove('tearing');TR.face.style.clipPath=TR.guide.style.clipPath='';if(keep)return;
  const cut=packCut(TR.seed,TR.flat);TR.ptop.style.clipPath=cut.top;TR.pbody.style.clipPath=cut.body;
}
/* opened some other way mid-swipe (a key), shown early, or the view changed: no trail stays behind */
on('pack:recorded',()=>{if(TR.mode!=='held')traceClear()});
for(const n of ['pack:shown','tab:changed','set:selected'])on(n,()=>{traceClear(true);const t=$('#trace');if(t)t.remove()});
/* the quiet crackle of the strip giving way, louder the faster it goes (v: 0-1) */
S.trace=function(v){
  if(!this.ok())return;
  this.crackle(this.ctx.currentTime,this.rnd(TRACE.grainMs),Math.round(2+v*5),this.bus(TRACE.vol*(.35+.65*v)));
};
expose({TR,packCut});
