/* ---------- background music (generated, no files) ----------
   A lo-fi beat that loops while you open packs: soft electric-piano chords (Fmaj7 Em7 Dm7 Cmaj7), a round bass, a
   tight swung kick with a click, snare, crisp hats, a few pentatonic bell notes, plus a little vinyl crackle. The
   instruments go through a warm low-pass; the hats and crackle take a brighter path so they cut through; both then go
   through a soft tape saturation (MUSIC.drive) for the lo-fi grit (owner's tweaks, 2026-12-03).
   - On by default (owner, 2026-12-03); browsers only allow sound after the first click or key, so it starts then.
   - Its own volume (prefs.mvol, Settings; MUSIC.vol, 20%, by default) on its own bus, so it isn't tied to the effects volume; Mute silences it too.
     prefs.music = false turns it off.
   - It ducks under an Ultra or Secret (card:revealed), so the chimes stand out, then comes back.
   - A look-ahead scheduler (every MUSIC.tick ms, MUSIC.ahead s ahead) on the Web Audio clock; it stops while the page
     is hidden (timers slow down there) and starts again when it's back. */
const MUSIC={bpm:78,swing:.6,level:.6,vol:.2,tick:100,ahead:.35,lp:2400,air:9000,drive:2.2,duck:.22};
const MU={on:false,step:0,next:0,timer:0,bus:null,tone:null,air:null,notes:0};
const MU_CH=[[53,57,60,64],[52,55,59,62],[50,53,57,60],[48,52,55,59]];   /* Fmaj7 Em7 Dm7 Cmaj7 (MIDI) */
const MU_PENTA=[72,74,76,79,81,84];
const mhz=m=>440*Math.pow(2,(m-69)/12);
const muVol=()=>prefs.mvol??MUSIC.vol;
const muLevel=()=>prefs.muted||prefs.music===false?0:MUSIC.level*muVol();
/* the tape saturation: a soft tanh curve; drive sets how hard it bends */
function muCurve(k){const n=1024,a=new Float32Array(n);for(let i=0;i<n;i++){const x=i/(n-1)*2-1;a[i]=Math.tanh(k*x)/Math.tanh(k)}return a}
/* tone (warm low-pass, the instruments) and air (bright, the hats and crackle) -> saturation -> MU.bus (the volume) */
function muBus(){
  const c=S.ctx,lp=(f,q)=>{const b=c.createBiquadFilter();b.type='lowpass';b.frequency.value=f;b.Q.value=q;return b};
  MU.bus=c.createGain();MU.bus.gain.value=0;
  const sat=c.createWaveShaper();sat.curve=muCurve(MUSIC.drive);sat.oversample='2x';
  MU.tone=lp(MUSIC.lp,.5);MU.air=lp(MUSIC.air,.3);
  MU.tone.connect(sat);MU.air.connect(sat);sat.connect(MU.bus).connect(c.destination);
}
/* one voice: an oscillator with an attack/decay envelope into the warm path */
function muVoice(t,f,dur,type,g,atk=.01,f1){
  const c=S.ctx,o=c.createOscillator(),a=c.createGain();
  o.type=type;o.frequency.setValueAtTime(f,t);if(f1)o.frequency.exponentialRampToValueAtTime(f1,t+dur);
  o.detune.value=(Math.random()-.5)*14;   /* a slight wobble, like worn tape */
  a.gain.setValueAtTime(.0001,t);a.gain.exponentialRampToValueAtTime(g,t+atk);a.gain.exponentialRampToValueAtTime(.0001,t+dur);
  o.connect(a).connect(MU.tone);o.start(t);o.stop(t+dur+.05);MU.notes++;
}
function muNoise(t,dur,type,freq,g,out=MU.tone){
  const c=S.ctx,s=c.createBufferSource(),f=c.createBiquadFilter(),a=c.createGain();
  s.buffer=S.nbuf();f.type=type;f.frequency.value=freq;
  a.gain.setValueAtTime(g,t);a.gain.exponentialRampToValueAtTime(.0001,t+dur);
  s.connect(f).connect(a).connect(out);s.start(t,Math.random()*.8);s.stop(t+dur+.02);MU.notes++;
}
/* eighth-note step i of the 4-bar loop at time t */
function muStep(i,t){
  const bar=i>>3,e=i&7,beat=60/MUSIC.bpm,ch=MU_CH[bar];
  if(e===0){
    ch.forEach(m=>{muVoice(t,mhz(m),beat*3.6,'triangle',.05,.03);muVoice(t,mhz(m)*2,beat*1.2,'sine',.012,.02)});
    muVoice(t,mhz(ch[0]-12),beat*1.7,'sine',.16,.02);
  }
  if(e===5)muVoice(t,mhz(ch[0]-12+7),beat*.9,'sine',.11,.02);   /* the bass walks to the fifth */
  if(e===0||e===5){muVoice(t,165,.16,'sine',.34,.002,62);muNoise(t,.014,'highpass',2600,.09,MU.air)}   /* kick: short, with a click */
  if(e===2||e===6){muNoise(t,.18,'bandpass',1800,.16);muVoice(t,190,.09,'triangle',.06,.003,140)}   /* snare */
  muNoise(t,e%2?.035:.055,'highpass',7500,e%2?.07:.12,MU.air);   /* hats, softer on the off-beats */
  if(Math.random()<.16)muVoice(t,mhz(MU_PENTA[Math.random()*MU_PENTA.length|0]),beat*1.5,'sine',.035,.01);
  if(Math.random()<.3)muNoise(t+Math.random()*beat/2,.015,'highpass',3000,.03,MU.air);   /* vinyl crackle */
}
function muTick(){
  if(!MU.on)return;
  if(!muLevel())return muStop();
  const c=S.ctx,half=60/MUSIC.bpm/2;
  if(MU.next<c.currentTime)MU.next=c.currentTime+.05;   /* fell behind (a busy moment): pick up from now */
  while(MU.next<c.currentTime+MUSIC.ahead){
    muStep(MU.step,MU.next);
    MU.next+=(MU.step%2?2-2*MUSIC.swing:2*MUSIC.swing)*half;   /* swing: long on-beats, short off-beats */
    MU.step=(MU.step+1)%32;
  }
}
function muStart(){
  if(MU.on||!S.ctx||!muLevel()||document.hidden)return;
  if(!MU.bus)muBus();
  const t=S.ctx.currentTime,g=MU.bus.gain;
  g.cancelScheduledValues(t);g.setValueAtTime(g.value,t);g.linearRampToValueAtTime(muLevel(),t+2);   /* fades in */
  MU.on=true;MU.next=t+.1;MU.timer=setInterval(muTick,MUSIC.tick);muTick();
}
function muStop(){
  if(!MU.on)return;MU.on=false;clearInterval(MU.timer);
  const t=S.ctx.currentTime,g=MU.bus.gain;g.cancelScheduledValues(t);g.setValueAtTime(g.value,t);g.linearRampToValueAtTime(0,t+.3);
}
/* after any click or key: start (the click unlocks audio), stop, or follow a new volume */
function muSync(){
  if(!muLevel())return muStop();
  S.init();
  if(!MU.on)return muStart();
  const t=S.ctx.currentTime;MU.bus.gain.setTargetAtTime(muLevel(),t,.1);
}
/* quieter for a moment under a big pull */
function muDuck(sec){
  if(!MU.on)return;
  const t=S.ctx.currentTime,g=MU.bus.gain,L=muLevel();
  g.cancelScheduledValues(t);g.setValueAtTime(g.value,t);g.linearRampToValueAtTime(L*MUSIC.duck,t+.08);
  g.setValueAtTime(L*MUSIC.duck,t+sec);g.linearRampToValueAtTime(L,t+sec+1.2);
  MU.duckUntil=performance.now()+sec*1000;
}
on('card:revealed',(el,e)=>{if(e&&e.t>=5)muDuck(e.t>=6?2.6:1.6)});
document.addEventListener('click',()=>setTimeout(muSync),true);
document.addEventListener('keydown',()=>setTimeout(muSync),true);
document.addEventListener('visibilitychange',()=>{if(document.hidden)muStop();else if(S.ctx)muSync()});
/* prefs.music: false = off; prefs.mvol: its volume, 0-1 (default MUSIC.vol) */
savedPref('music',v=>v===false?false:undefined);
savedPref('mvol',v=>typeof v==='number'&&v>=0&&v<=1?v:undefined);
panel('settings',{order:15,html:()=>setRow('Music',
  html`<span class="mctl"><label class="mtoggle"><input type="checkbox" data-music ${prefs.music===false?'':'checked'}> Lo-fi beat</label>
    <input type="range" min="0" max="100" step="5" value="${Math.round(muVol()*100)}" data-mvol aria-label="Music volume"></span>`,
  prefs.muted?'muted now: the speaker button turns sound back on':'its own volume; it dips under Ultra and Secret pulls')});
onInput('[data-music]',i=>{if(i.checked)delete prefs.music;else prefs.music=false;savePrefs();muSync()});
onInput('[data-mvol]',i=>{prefs.mvol=+i.value/100;if(MU.on)muSync()},true);
onInput('[data-mvol]',()=>{savePrefs();muSync()});
expose({MU,MUSIC,muLevel,muSync,muDuck,muBus,muStep,muCurve});
