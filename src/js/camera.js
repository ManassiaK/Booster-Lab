/* Camera moves (the graphics list, owner 2026-12-04): the view leans in on a big pull. While an Epic or better card
   charges (the pause before it turns), the table slowly comes closer and the edges of the screen darken; as the card
   turns the view jumps a little closer, then settles back. Single packs only, and not with reduced motion. Only the
   dealt cards (.grid) are scaled, about the card being turned, so nothing else on the page moves. */
const CAM={from:4,in:[0,0,0,0,1.035,1.055,1.08],punch:[0,0,0,0,1.05,1.08,1.12],dark:[0,0,0,0,.25,.4,.55],out:650,a:null,v:null};
function camVig(){return $('#camvig')||document.body.appendChild(Object.assign(document.createElement('i'),{id:'camvig'}))}
function camOrigin(g,s){const G=g.getBoundingClientRect(),r=s.getBoundingClientRect();
  g.style.willChange='transform';   /* drawn once and scaled as a picture, not redrawn at every size */
  g.style.transformOrigin=`${(r.left+r.width/2-G.left).toFixed(0)}px ${(r.top+r.height/2-G.top).toFixed(0)}px`}
function camStop(){for(const k of['a','v'])if(CAM[k]){CAM[k].cancel();CAM[k]=null}}
function camIn(s,e,ms){
  const g=s.closest('.grid');if(!g||reduced||e.t<CAM.from)return;
  camStop();camOrigin(g,s);
  CAM.a=g.animate([{transform:'scale(1)'},{transform:`scale(${CAM.in[e.t]})`}],{duration:ms,easing:'ease-in',fill:'forwards'});
  CAM.v=camVig().animate([{opacity:0},{opacity:CAM.dark[e.t]}],{duration:ms,easing:'ease-in',fill:'forwards'});
  const a=CAM.a;setTimeout(()=>{if(CAM.a===a)camStop()},ms+500);   /* the card never turned (the view was redrawn): let go */
}
function camPunch(s,e){
  const g=s.closest('.grid');if(!g||reduced||e.t<CAM.from)return;
  const z=CAM.a?CAM.in[e.t]:1,d=CAM.v?CAM.dark[e.t]:0;camStop();camOrigin(g,s);
  CAM.a=g.animate([{transform:`scale(${z})`},{transform:`scale(${CAM.punch[e.t]})`,offset:.16,easing:'ease-out'},{transform:'scale(1)'}],
    {duration:CAM.out,easing:'cubic-bezier(.2,.8,.2,1)'});
  CAM.v=camVig().animate([{opacity:d},{opacity:d,offset:.3},{opacity:0}],{duration:CAM.out});
}
on('card:charging',camIn);
on('card:revealed',(s,e,how)=>{if(how==='click'||how==='swipe'||CAM.a)camPunch(s,e)});
expose({CAM});
