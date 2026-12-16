/* ---------- haptics: cards you can feel ----------
   On a phone the tear and every card that turns give a tick, and the better cards a stronger one. Android: the
   Vibration API. iPhone: Safari has none, but a page's own switch control ticks when it is flipped, so a hidden one is
   (it does nothing on an iPhone too old for it). On by default where the phone can; Settings turns it off
   (prefs.haptic = false). The dev switch `haptic` counts the ticks instead (__bps.HAPTIC.log). */
const HAPTIC={
  trace:8,burst:[24,30,10,25,34],tear:[10,40,8,30,12,25,30],   /* trace: each bit of a swipe (swipetear.js), burst: its end */
1:8,2:8,3:14,4:[14,50,18],5:[18,50,18,50,34],6:[24,50,24,50,24,50,70],   /* ms on, off, on… by rarity tier */
  gap:90,log:[]};   /* gap: ms between an iPhone's ticks, which have no length of their own */
savedPref('haptic',v=>v===false?false:undefined);
const hapticIOS=()=>'switch' in HTMLInputElement.prototype;
const hapticCan=()=>!!DEV.haptic||(navigator.maxTouchPoints>0&&(hapticIOS()||('vibrate' in navigator&&matchMedia('(pointer:coarse)').matches)));
function hapticTick(){
  const l=document.createElement('label'),i=document.createElement('input');
  l.className='hap';l.style.display='none';l.setAttribute('aria-hidden','true');i.type='checkbox';i.setAttribute('switch','');
  l.append(i);document.head.append(l);l.click();l.remove();
}
function buzz(kind){
  const p=HAPTIC[kind];if(!p||prefs.haptic===false||!hapticCan())return;
  if(DEV.haptic){HAPTIC.log.push(kind);return}
  if(navigator.userActivation&&!navigator.userActivation.hasBeenActive)return;   /* a browser refuses before the first tap */
  try{
    if(!hapticIOS()){navigator.vibrate(p);return}
    const n=Array.isArray(p)?Math.min(3,(p.length+1)/2):1;
    for(let k=0;k<n;k++)setTimeout(hapticTick,k*HAPTIC.gap);
  }catch{}
}
/* in a fast Open 10 only the big ones, or it would never stop */
on('card:revealed',(el,e,how)=>{if(how!=='bulk'||e.t>=5)buzz(e.t)});
panel('settings',{order:26,html:()=>hapticCan()?setRow('Vibration',
  html`<input type="checkbox" data-haptic aria-label="Vibration" ${prefs.haptic===false?'':'checked'}>`,
  'small ticks as you tear a pack and a card turns, stronger for the better ones'):''});
onInput('[data-haptic]',i=>{if(i.checked)delete prefs.haptic;else prefs.haptic=false;savePrefs();buzz(4)});
expose({HAPTIC,buzz});
