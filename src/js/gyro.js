/* Tilt by moving the phone (the graphics list, owner 2026-12-04): with the Settings switch on, the face-up single-pack
   cards and the zoomed card lean with the phone, so the light, the foil and the card's edge move as they do under a
   cursor. Off by default: an iPhone asks for permission to read its motion sensor, and only after a tap, so the switch
   asks; on a later visit the first tap asks again. GYRO.range: degrees of phone tilt for the card's full lean;
   GYRO.ease: how fast "level" follows the way the phone is held. */
const GYRO={range:20,ease:.015,on:false,base:null,x:.5,y:.5,raf:0};
savedPref('gyro',v=>v===true?true:undefined);
const gyroCan=()=>typeof DeviceOrientationEvent!=='undefined'&&(navigator.maxTouchPoints>0||!!DEV.gyro);
function gyroCards(){
  const z=$('#zoom');if(z&&!z.hidden){const c=$('.zcard.ztilt',z);return c?[c]:[]}
  return $$('.grid.stack .slot.cur.up,.grid:not(.stack) .slot.up').filter(s=>!s.classList.contains('charging'));
}
function gyroDraw(){
  GYRO.raf=0;if(!GYRO.on||reduced)return;
  const x=GYRO.x,y=GYRO.y;
  for(const el of gyroCards()){
    const tg=$('.tilt',el)||el;
    tg.style.transform=`rotateX(${((.5-y)*18).toFixed(1)}deg) rotateY(${((x-.5)*22).toFixed(1)}deg)`;
    el.style.setProperty('--mx',(x*100).toFixed(1)+'%');el.style.setProperty('--my',(y*100).toFixed(1)+'%');
    el.style.setProperty('--tx',(x-.5).toFixed(2));el.style.setProperty('--ty',(y-.5).toFixed(2));el.classList.add('hov');
  }
}
function gyroMove(e){
  if(e.beta==null||e.gamma==null)return;
  const B=GYRO.base||(GYRO.base={b:e.beta,g:e.gamma}),c=v=>Math.min(1,Math.max(0,v));
  B.b+=(e.beta-B.b)*GYRO.ease;B.g+=(e.gamma-B.g)*GYRO.ease;
  GYRO.x=c(.5+(e.gamma-B.g)/(2*GYRO.range));GYRO.y=c(.5+(e.beta-B.b)/(2*GYRO.range));
  if(!GYRO.raf)GYRO.raf=requestAnimationFrame(gyroDraw);
}
function gyroOff(){
  window.removeEventListener('deviceorientation',gyroMove);GYRO.on=false;GYRO.base=null;
  $$('.slot.hov,.zcard.hov').forEach(el=>{($('.tilt',el)||el).style.transform='';el.classList.remove('hov')});
}
/* ask (an iPhone shows its own question; other phones need none) and start listening. False if refused. */
async function gyroOn(){
  if(!gyroCan())return false;
  const ask=DeviceOrientationEvent.requestPermission;
  if(ask){try{if(await ask.call(DeviceOrientationEvent)!=='granted')return false}catch(e){return false}}
  if(!GYRO.on){GYRO.on=true;window.addEventListener('deviceorientation',gyroMove)}
  return true;
}
panel('settings',{order:26,html:()=>gyroCan()?setRow('Tilt cards by moving the phone',
  html`<input type="checkbox" data-gyro aria-label="Tilt cards by moving the phone" ${prefs.gyro?'checked':''}>`,
  'face-up cards lean as you tilt the phone; your phone may ask to allow motion'):''});
onInput('[data-gyro]',async i=>{
  if(!i.checked){delete prefs.gyro;savePrefs();gyroOff();return}
  if(await gyroOn()){prefs.gyro=true;savePrefs()}else{i.checked=false;toast('Your phone did not allow motion for this page.')}
});
/* a saved "on": phones that need no permission start at once; an iPhone on the first tap */
if(prefs.gyro&&gyroCan()){
  if(DeviceOrientationEvent.requestPermission)window.addEventListener('pointerup',()=>{if(prefs.gyro)gyroOn()},{once:true});else gyroOn();
}
expose({GYRO,gyroOn,gyroOff});
