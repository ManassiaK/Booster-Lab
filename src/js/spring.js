/* ---------- springs: the start of the physics (owner, 2026-12-04: "Start working on the physics") ----------
   A spring pulls a set of numbers toward their targets with weight: they lag, overshoot a little and settle, instead
   of moving at a fixed pace. spring(draw, k, d) -> s: k is the stiffness (higher = quicker), d the damping (lower =
   more wobble; 2*sqrt(k) has none). s.to({name:target}) moves there; s.snap({...}) jumps; s.kick({name:speed}) adds a
   push; draw(values) runs every frame while anything moves, and s.done() once when all is at rest. One shared frame
   loop (SPR) runs every live spring. Values are in whole units (degrees, pixels, percent), at rest within SPR.eps. */
const SPR={live:new Set(),raf:0,lt:0,eps:.02};
function spring(draw,k=200,d=16){
  const s={p:{},v:{},t:{},k,d,draw,done:null,
    to(t){for(const n in t){if(!(n in s.p)){s.p[n]=t[n];s.v[n]=0}s.t[n]=t[n]}draw(s.p);sprGo(s)},
    snap(t){for(const n in t){s.p[n]=s.t[n]=t[n];s.v[n]=0}draw(s.p)},
    kick(v){for(const n in v)s.v[n]=(s.v[n]||0)+v[n];sprGo(s)},
    stop(){SPR.live.delete(s)}};
  return s;
}
function sprGo(s){SPR.live.add(s);if(!SPR.raf){SPR.lt=0;SPR.raf=requestAnimationFrame(sprTick)}}
function sprTick(now){
  /* real time even when frames are slow: a long frame is walked in steps of at most 16 ms (up to a quarter second),
     so a spring takes as long on a slow device as on a fast one, it just shows fewer of its poses */
  const all=Math.min(.25,SPR.lt?(now-SPR.lt)/1000:.016),steps=Math.max(1,Math.ceil(all/.016)),dt=all/steps;SPR.lt=now;
  for(const s of[...SPR.live]){
    let rest=true;
    for(const n in s.t){
      for(let i=0;i<steps;i++){s.v[n]+=(-s.k*(s.p[n]-s.t[n])-s.d*s.v[n])*dt;s.p[n]+=s.v[n]*dt}
      if(Math.abs(s.v[n])>SPR.eps*20||Math.abs(s.p[n]-s.t[n])>SPR.eps)rest=false;
    }
    if(rest){for(const n in s.t){s.p[n]=s.t[n];s.v[n]=0}SPR.live.delete(s)}
    s.draw(s.p);if(rest&&s.done)s.done();
  }
  SPR.raf=SPR.live.size?requestAnimationFrame(sprTick):0;
}
expose({SPR,spring});
