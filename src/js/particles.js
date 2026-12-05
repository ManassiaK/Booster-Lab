/* ---------- particles ---------- */
const FX={ps:[],em:[],run:false,ring:5,motes:{from:5,ms:[0,0,0,0,0,1100,1700],rate:[0,0,0,0,0,.35,.6]},
  init(){
    this.cv=$('#fx');
    this.c=this.cv.getContext('2d');
    const rs=()=>{
      const d=devicePixelRatio||1;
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
            c:tier>=6?`hsl(${Math.random()*360|0} 95% 65%)`:col[i%col.length],star:Math.random()<.3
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
        life:1,dec:.02+Math.random()*.016,r:1+Math.random()*1.8,c:m.tier>=6?`hsl(${Math.random()*360|0} 95% 72%)`:'#ffe08a',star:Math.random()<.5})
    }
  },
  tick(now){
    const dt=this.lt?Math.min(3,(now-this.lt)/16.7):1;this.lt=now;   /* 1 = one 60 fps frame */
    const c=this.c;c.clearRect(0,0,innerWidth,innerHeight);c.globalCompositeOperation='lighter';this.emit(now,dt);
    for(const p of this.ps){p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=(p.g??.12)*dt;
      if(p.ring){p.r+=p.vr*dt;c.globalAlpha=Math.max(0,p.life)*.6;c.strokeStyle=p.c;c.lineWidth=1+p.life*3;
        c.beginPath();c.arc(p.x,p.y,p.r,0,7);c.stroke();
        p.life-=p.dec*dt;continue}
      /* a soft glow under each spark */
      c.globalAlpha=Math.max(0,p.life)*.16;c.fillStyle=p.c;c.beginPath();c.arc(p.x,p.y,p.r*3.2,0,7);c.fill();
      p.vx*=Math.pow(.985,dt);p.life-=p.dec*dt;c.globalAlpha=Math.max(0,p.life);c.fillStyle=p.c;
      if(p.star){c.fillRect(p.x-p.r*1.6,p.y-.6,p.r*3.2,1.2);c.fillRect(p.x-.6,p.y-p.r*1.6,1.2,p.r*3.2)}else{c.beginPath();c.arc(p.x,p.y,p.r,0,7);c.fill()}}
    this.ps=this.ps.filter(p=>p.life>0);c.globalAlpha=1;
    if(this.ps.length||this.em.length)requestAnimationFrame(t=>this.tick(t));else{this.run=false;c.clearRect(0,0,innerWidth,innerHeight)}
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
