/* ---------- particles ---------- */
const FX={ps:[],em:[],run:false,ring:5,motes:{from:5,ms:[0,0,0,0,0,1100,1700],rate:[0,0,0,0,0,.35,.6]},
  init(){
    this.cv=$('#fx');
    this.c=this.cv.getContext('2d');
    const rs=()=>{
      const d=Math.min(2,devicePixelRatio||1);   /* sparks don't need a phone's full 3x: less than half the pixels to clear and blend */
      this.cv.width=innerWidth*d;
      this.cv.height=innerHeight*d;
      this.c.setTransform(d,0,0,d,0,0)
    };
    rs();
    addEventListener('resize',rs)
  },
  burst(x,y,tier,scale=1){
    if(!x&&!y)return;   /* an element that left the page measures 0,0 */
    let n=Math.round(([0,0,0,26,44,80,150][tier]||0)*scale);if(reduced)n=Math.round(n/4);
    const col={3:['#4aa8ff','#bfe0ff'],4:['#b67cff','#e6d4ff'],5:['#ffc83d','#fff1b0','#ff9d2e']}[tier];
    for(let i=0;i<n;i++){
      const a=Math.random()*Math.PI*2,sp=2+Math.random()*(4+tier*1.3);
      this.ps.push({
        x,y,vx:Math.cos(a)*sp,vy:Math.sin(a)*sp-2,life:1,dec:.022+Math.random()*.026,r:1.5+Math.random()*2.5,
            c:tier>=6?`hsl(${(Math.random()*12|0)*30} 95% 65%)`:col[i%col.length],star:Math.random()<.3
      })
    }
    /* a big pull also sends out a ring of light */
    if(tier>=this.ring&&scale>=.8&&!reduced)this.ps.push({ring:1,x,y,vx:0,vy:0,g:0,r:14,vr:8+tier,life:1,dec:.045,c:tier>=6?'#fff':'#ffe9a8'});
    this.go();
  },
  go(){if(!this.run){this.run=true;this.lt=0;requestAnimationFrame(t=>this.tick(t))}},
  /* sparkles keep rising off a top card for a while after it turns (el is measured each time, so they follow it) */
  rise(el,tier,ms){
    ms=ms||this.motes.ms[tier];if(!ms||reduced||!el)return;
    this.em.push({el,tier,end:performance.now()+ms,rate:this.motes.rate[tier]});this.go();
  },
  emit(now,dt){
    this.em=this.em.filter(m=>now<m.end&&m.el.isConnected);
    for(const m of this.em){
      if(Math.random()>m.rate*dt)continue;
      const r=m.el.getBoundingClientRect();if(!r.width)continue;
      this.ps.push({x:r.left+Math.random()*r.width,y:r.top+r.height*(.15+Math.random()*.8),vx:(Math.random()-.5)*.5,vy:-.3-Math.random()*.7,g:-.006,
        life:1,dec:.02+Math.random()*.016,r:1+Math.random()*1.8,c:m.tier>=6?`hsl(${(Math.random()*12|0)*30} 95% 72%)`:'#ffe08a',star:Math.random()<.5})
    }
  },
  /* Drawing is kept cheap, because a burst plays while a card is turning (owner, 2026-12-05: smoother flips): each
     spark is one drawImage of a small picture made once per color (its glow and its dot or star together), instead of
     several paths and color changes per spark per frame. */
  sprite(col,star){
    const k=col+(star?'*':''),S=this.spr||(this.spr={});if(S[k])return S[k];
    const R=32,cv=document.createElement('canvas'),c=cv.getContext('2d');cv.width=cv.height=R*2;
    c.globalAlpha=.16;c.fillStyle=col;c.beginPath();c.arc(R,R,R,0,7);c.fill();c.globalAlpha=1;   /* the glow: 3.2 times the spark */
    const r=R/3.2;
    if(star){c.fillRect(R-r*1.6,R-1.5,r*3.2,3);c.fillRect(R-1.5,R-r*1.6,3,r*3.2)}else{c.beginPath();c.arc(R,R,r,0,7);c.fill()}
    return S[k]=cv;
  },
  tick(now){
    const dt=this.lt?Math.min(3,(now-this.lt)/16.7):1;this.lt=now;   /* 1 = one 60 fps frame */
    const c=this.c,drag=Math.pow(.985,dt);c.clearRect(0,0,innerWidth,innerHeight);c.globalCompositeOperation='lighter';this.emit(now,dt);
    let live=0;const ps=this.ps;
    for(let i=0;i<ps.length;i++){const p=ps[i];p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=(p.g??.12)*dt;
      if(p.ring){p.r+=p.vr*dt;c.globalAlpha=Math.max(0,p.life)*.6;c.strokeStyle=p.c;c.lineWidth=1+p.life*3;
        c.beginPath();c.arc(p.x,p.y,p.r,0,7);c.stroke()}
      else{p.vx*=drag;const g=p.r*3.2;c.globalAlpha=Math.max(0,p.life);c.drawImage(p.sp||(p.sp=this.sprite(p.c,p.star)),p.x-g,p.y-g,g*2,g*2)}
      p.life-=p.dec*dt;if(p.life>0)ps[live++]=p}
    ps.length=live;c.globalAlpha=1;
    if(ps.length||this.em.length)requestAnimationFrame(t=>this.tick(t));else{this.run=false;c.clearRect(0,0,innerWidth,innerHeight)}
  }
};
function shake(){
  if(reduced)return;
  document.body.classList.remove('shake');
  void document.body.offsetWidth;
  document.body.classList.add('shake');
  setTimeout(()=>document.body.classList.remove('shake'),600)
}
function flash(gold){
  if(reduced)return;
  const f=document.createElement('div');
  f.className='flash'+(gold?' gold':'');
  document.body.appendChild(f);
  setTimeout(()=>f.remove(),750)
}

on('card:revealed',(s,e,how)=>{if(how==='click'||how==='swipe')FX.rise($('.inner',s),e.t)});
