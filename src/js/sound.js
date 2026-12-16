/* ---------- sound (generated, no files) ---------- */
/* the rip sound settings are RIP in config.js */
/* the chime notes by tier (Hz): Rare E B; Epic C E G; Ultra C E G C; Secret up three octaves to a high C */
const CHIME={3:[659,988],4:[523,659,784],5:[523,659,784,1047],6:[523,659,784,1047,1319,1568,2093]};
const S={ctx:null,P:RIP,
  init(){
    try{
      if(!this.ctx){
        const C=window.AudioContext||window.webkitAudioContext;
        if(!C)return;
        this.ctx=new C();
        this.master=this.ctx.createGain();
        this.master.gain.value=this.gain();
        this.master.connect(this.ctx.destination)
      }if(this.ctx.state==='suspended')this.ctx.resume()
    }catch{}
  },
  ok(){return !prefs.muted&&this.ctx},
  rnd(a){return a[0]+Math.random()*(a[1]-a[0])},
  nbuf(){
    if(this._nb)return this._nb;
    const c=this.ctx,b=c.createBuffer(1,c.sampleRate,c.sampleRate),d=b.getChannelData(0);
    for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
    return this._nb=b
  },
  noise(t0,dur,f0,f1,q,g,out,atk=.012){
    const c=this.ctx,s=c.createBufferSource();
    s.buffer=this.nbuf();
    s.loop=true;
    const f=c.createBiquadFilter();
    f.type='bandpass';
    f.Q.value=q;
    f.frequency.setValueAtTime(f0,t0);
    f.frequency.exponentialRampToValueAtTime(f1,t0+dur);
    const a=c.createGain();
    a.gain.setValueAtTime(.0001,t0);
    a.gain.exponentialRampToValueAtTime(g,t0+atk);
    a.gain.exponentialRampToValueAtTime(.0001,t0+dur);
    s.connect(f).connect(a).connect(out||this.master);
    s.start(t0,Math.random()*.9);
    s.stop(t0+dur+.05)
  },
  tone(t0,freq,dur,type,g,f1,out){
    const c=this.ctx,o=c.createOscillator(),a=c.createGain();
    o.type=type||'sine';
    o.frequency.setValueAtTime(freq,t0);
    if(f1)o.frequency.exponentialRampToValueAtTime(f1,t0+dur);
    a.gain.setValueAtTime(.0001,t0);
    a.gain.exponentialRampToValueAtTime(g||.2,t0+.015);
    a.gain.exponentialRampToValueAtTime(.0001,t0+dur);
    o.connect(a).connect(out||this.master);
    o.start(t0);
    o.stop(t0+dur+.05)
  },
  /* low-passed noise with a soft attack: paper friction (card slide, cards peeking out) */
  rub(t0,dur,f0,f1,g,out){
    const c=this.ctx,s=c.createBufferSource();
    s.buffer=this.nbuf();
    s.loop=true;
    const f=c.createBiquadFilter();
    f.type='lowpass';
    f.Q.value=.5;
    f.frequency.setValueAtTime(f0,t0);
    f.frequency.exponentialRampToValueAtTime(f1,t0+dur);
    const a=c.createGain();
    a.gain.setValueAtTime(.0001,t0);
    a.gain.exponentialRampToValueAtTime(g,t0+dur*.3);
    a.gain.exponentialRampToValueAtTime(.0001,t0+dur);
    s.connect(f).connect(a).connect(out||this.master);
    s.start(t0,Math.random()*.9);
    s.stop(t0+dur+.05)
  },
  /* a sharp broadband transient: the end of the tear, and the card flip */
  snap(t0,g,out,dec=.0035,hp=1200){
    const c=this.ctx,sr=c.sampleRate,n=Math.floor(sr*.03),b=c.createBuffer(1,n,sr),d=b.getChannelData(0);
    for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.exp(-i/(sr*dec));
    d[0]=1;
    d[1]=-.8;
    const s=c.createBufferSource();
    s.buffer=b;
    s.playbackRate.value=.9+Math.random()*.2;
    const f=c.createBiquadFilter();
    f.type='highpass';
    f.frequency.value=hp;
    const a=c.createGain();
    a.gain.value=g;
    s.connect(f).connect(a).connect(out||this.master);
    s.start(t0)},
  /* the tear's output: dry, plus a send to a tiny generated room (0.3 s of decaying noise) */
  bus(vol){
    const c=this.ctx;
    if(!this.vb||this.vb.context!==c){
      const n=Math.floor(c.sampleRate*.3),ir=c.createBuffer(2,n,c.sampleRate);
      for(let ch=0;ch<2;ch++){
        const d=ir.getChannelData(ch);
        for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,3)
      }
      this.vb=c.createConvolver();this.vb.buffer=ir;this.vg=c.createGain();this.vb.connect(this.vg).connect(this.master)}
    this.vg.gain.value=this.P.verb;const g=c.createGain();g.gain.value=vol;g.connect(this.master);g.connect(this.vb);return g},
  /* foil crackle: n grains of high-passed noise (2-12 ms) with heavy-tailed random loudness and random pan, rendered
     into one stereo buffer. shape < 1 bunches them toward the end (the tear speeding up). */
  crackle(t0,ms,n,out,shape=1){
    const c=this.ctx,P=this.P,sr=c.sampleRate,pad=Math.ceil(sr*.032),len=Math.ceil(sr*ms/1000)+pad,b=c.createBuffer(2,len,sr),
        L=b.getChannelData(0),R=b.getChannelData(1);
    for(let k=0;k<n;k++){
      const at=Math.floor(Math.pow(Math.random(),shape)*(len-pad)),gl=Math.floor(sr*this.rnd(P.grainMs)/1000),a=1/(1+2*Math.PI*this.rnd(P.grainHz)/sr),
        g=P.grainGain*(.04+Math.pow(Math.random(),P.tail)),pan=(Math.random()*1.6-.8+1)*Math.PI/4,gL=g*Math.cos(pan),gR=g*Math.sin(pan);
      let px=0,py=0;
      for(let i=0;i<gl;i++){
        const x=Math.random()*2-1;
        py=a*(py+x-px);
        px=x;
        const e=Math.exp(-5*i/gl)*(i<8?i/8:1);
        L[at+i]+=py*e*gL;
        R[at+i]+=py*e*gR
      }}
    const s=c.createBufferSource();s.buffer=b;s.connect(out);s.start(t0)},
  /* the rip: noise shaped by irregular stick-slip pulses (faster as the tear speeds up), through a band-pass that
     brightens, plus a little high sizzle; ends in an abrupt snap. Returns when it ends. ms: its length, if not RIP's. */
  rip(t0,out,ms=this.P.ripMs){
    const c=this.ctx,P=this.P,sr=c.sampleRate,dur=this.rnd(ms)/1000,len=Math.ceil(sr*(dur+.03)),b=c.createBuffer(1,len,sr),
        d=b.getChannelData(0),env=new Float32Array(len);
    const V=P.ripVary,r0=this.rnd([P.slip[0],P.slip[0]*1.6]),r1=this.rnd([P.slip[1]*.7,P.slip[1]]),mix=(a,b)=>a+(b-a)*V;
    /* pulses: with more ripVary their loudness is heavy-tailed (mostly small, a few big) and their spacing more irregular */
    for(let t=0;t<dur;){
      const p=t/dur,rate=r0+(r1-r0)*p*p,r=Math.random(),amp=mix(.35+.65*r,.05+Math.pow(r,2.5)),i0=Math.floor(t*sr),dl=Math.floor(sr*(.002+Math.random()*.006));
      for(let i=0;i<dl*4&&i0+i<len;i++)env[i0+i]=Math.max(env[i0+i],amp*Math.exp(-i/dl));t+=Math.max(.15,1+(Math.random()*2-1)*(.4+.5*V))/rate}
    /* bursts: the tear surges and stalls in 20-70 ms stretches (an occasional near-gap), crossfaded over 6 ms */
    const lv=[];
    for(let t=0;t<dur+.03;){
      const n=Math.floor(sr*(.02+Math.random()*.05));
      lv.push([Math.floor(t*sr),Math.random()<.18*V?.1:mix(1,.3+.7*Math.random())]);
      t+=n/sr
    }
    const atk=Math.floor(sr*.008),end=Math.floor(sr*dur),xf=Math.floor(sr*.006);let k=0,cur=lv[0][1];
    for(let i=0;i<len;i++){while(k+1<lv.length&&i>=lv[k+1][0])k++;cur+=(lv[k][1]-cur)/xf;
      d[i]=(Math.random()*2-1)*(P.ripFloor+env[i])*cur*(i<atk?i/atk:i<end?1:Math.exp(-(i-end)/(sr*.004)))}
    const s=c.createBufferSource(),pr=.94+Math.random()*.12,real=dur/pr;s.buffer=b;s.playbackRate.value=pr;
    const f=c.createBiquadFilter();
    f.type='bandpass';
    f.Q.value=P.ripQ;
    f.frequency.setValueAtTime(P.ripHz[0]*(.9+Math.random()*.2),t0);
    f.frequency.exponentialRampToValueAtTime(P.ripHz[1]*(.9+Math.random()*.2),t0+real);
    const h=c.createBiquadFilter();
    h.type='highpass';
    h.frequency.value=5000;
    const hg=c.createGain();
    hg.gain.value=P.sizzle;
    const g=c.createGain();
    g.gain.value=P.ripGain;
    s.connect(f).connect(g);s.connect(h).connect(hg).connect(g);g.connect(out);s.start(t0);
    this.snap(t0+real,P.snap,out);return t0+real},
  /* the strip separating: a short low-mid thump and a light flutter */
  thump(t0,out){const P=this.P,f0=this.rnd(P.thumpHz);this.noise(t0,.045,f0*1.3,f0*.8,1.1,P.thump,out,.003);
    for(let i=0;i<3;i++)this.noise(t0+.03+i*(.035+Math.random()*.03),.05,700+Math.random()*500,400,1,P.flutter*(1-i*.25),out,.006)},
  /* one call per tear phase (openPack and Open 10 time them to the animation); vol < 1 for overlapping tears */
  tearStage(n,vol=1){if(this.ok())this.tearAt(n,this.ctx.currentTime,vol)},
  tearAt(n,t,vol=1){const P=this.P;
    if(n==='pinch')this.crackle(t,P.pinchMs,Math.round(P.grains*P.pinchShare),this.bus(vol));
    else if(n==='rip'){const o=this.bus(vol),end=this.rip(t,o);this.crackle(t,(end-t)*1000,Math.round(P.grains*(1-P.pinchShare)),o,.7);this.thump(end+.005,o)}
    else if(n==='burst'){   /* torn by hand (swipetear.js): a short bright rip as it gives way */
      const o=this.bus(vol),end=this.rip(t,o,TRACE.ripMs);
      this.snap(t,P.snap,o);this.crackle(t,(end-t)*1000+120,Math.round(P.grains*.6),o,1.3);this.thump(end-.03,o)}
    else if(n==='peek')this.rub(t,.16,1600,700,P.peek*vol)},
  /* the whole tear in one go (reduced motion, Open 10 skipped) */
  tear(vol=1){if(!this.ok())return;const t=this.ctx.currentTime;this.tearAt('pinch',t,vol);this.tearAt('rip',t+.12,vol)},
  slide(){if(!this.ok())return;const t=this.ctx.currentTime;this.rub(t,.18+Math.random()*.1,2200,900,.13)},
  /* one card sliding off the pile: a short, quiet brush of paper, under the next card's flip */
  swish(){if(!this.ok())return;this.rub(this.ctx.currentTime,.14+Math.random()*.04,2800,1200,.055)},
  flip(g=1){if(!this.ok())return;const t=this.ctx.currentTime;this.snap(t,.22*g,null,.004,1800);this.tone(t,150+Math.random()*30,.05,'sine',.1*g,90)},
  flipT(){const n=performance.now();if(n-(this._fl||0)<40)return;this._fl=n;this.flip()},   /* the normal flip, at most one per 40 ms */
  /* quiet flip for rapid reveals: at most one per 40 ms */
  tick(){if(!this.ok())return;const n=performance.now();if(n-(this._tk||0)<40)return;this._tk=n;this.flip(.4)},
  /* Chimes queued at least 150 ms apart, so a fast run of hits doesn't turn into noise but stays in time with the cards.
     (Spacing them by their full length made Fast lag behind the reveal; the owner wanted it back, 2026-12-03.) */
  chimeQ(tier){
    const n=performance.now(),at=Math.max(n,(this._ch||0)+150);this._ch=at;setTimeout(()=>this.chime(tier),at-n);
  },
  /* Turbo's sounds (owner: Turbo didn't sound satisfying, 2026-12-03). At 22 ms a card, the normal flip (a snap and a
     low thud) blurred into a buzz and its 40 ms limit dropped every other one. Instead: a light paper flick for every
     card (no thud), over a soft riffle for each pack. */
  flick(){if(!this.ok())return;const n=performance.now();if(n-(this._fk||0)<12)return;this._fk=n;
    this.snap(this.ctx.currentTime,.075+Math.random()*.03,null,.0016,2600)},
  riffle(sec){if(!this.ok())return;const t=this.ctx.currentTime;this.rub(t,Math.max(.12,sec),3200,1500,.05)},
  /* Turbo's chime: the full chime with its notes rippling a little quicker, played at once on its card; a new one fades
     the one before out in 60 ms (choke), so they never pile up and never lag. */
  chimeT(tier){
    if(!this.ok())return;
    const c=this.ctx,t=c.currentTime,g=c.createGain();g.connect(this.master);
    if(this._cg){const p=this._cg.gain;p.cancelScheduledValues(t);p.setValueAtTime(p.value,t);p.linearRampToValueAtTime(0,t+.06)}
    this._cg=g;this.chime(tier,1.6,g);
  },
  charge(tier,ms){
    if(!this.ok())return;
    const t=this.ctx.currentTime,d=ms/1000;
    this.tone(t,110+tier*20,d,'sawtooth',.03,330+tier*80);
    this.tone(t,220+tier*30,d,'sine',.05,660+tier*120)
  },
  /* a rarity's chime: its notes 70 ms apart (CHIME), full length; rate > 1 ripples the notes quicker; out: its own bus */
  chime(tier,rate=1,out){
    if(!this.ok())return;
    const t=this.ctx.currentTime,r=rate;
    (CHIME[Math.min(6,tier)]||[]).forEach((f,i)=>{
      this.tone(t+i*.07/r,f,.5+i*.05,'sine',.12,0,out);
      this.tone(t+i*.07/r,f*2,.3,'triangle',.028,0,out)
    });
    if(tier>=5)this.noise(t+.05,1.2,6000,9000,4,.06,out)
  },
  boom(){if(!this.ok())return;const t=this.ctx.currentTime;this.tone(t,90,.6,'sine',.4,40);this.noise(t,.5,400,120,.7,.35)},
  /* Simple tones of their own, not a rarity's chime (owner, 2026-12-03). 'ach': an achievement, two soft notes going up
     (G, C). 'ms': a 25/50/75% set milestone, one bell note (A) with its octave. A complete set keeps the Secret chime. */
  ding(kind){
    if(!this.ok())return;
    const t=this.ctx.currentTime;
    if(kind==='ach'){this.tone(t,784,.32,'sine',.1);this.tone(t+.11,1047,.5,'sine',.1)}
    else{this.tone(t,880,.7,'sine',.11);this.tone(t,1760,.35,'sine',.025)}
  }
};
/* prefs.vol: the volume, 0-1 (Settings) */
savedPref('vol',v=>typeof v==='number'&&v>=0&&v<=1?v:undefined);
S.gain=()=>.55*(prefs.vol??1);
panel('settings',{order:10,html:()=>setRow('Volume',
  html`<input type="range" min="0" max="100" step="5" value="${Math.round((prefs.vol??1)*100)}" data-vol aria-label="Volume">`,
  prefs.muted?'muted now: the speaker button turns sound back on':'')});
onInput('[data-vol]',i=>{prefs.vol=+i.value/100;if(S.master)S.master.gain.value=S.gain()},true);
onInput('[data-vol]',()=>{savePrefs();if(!prefs.muted){S.init();S.flip()}});
