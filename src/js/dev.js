/* ---------- dev switches (tests, the console) ----------
   __bps.force({god:1, wallet:300, date:'2027-01-01', seed:42}), or the same object in window.__bpsDev before the page
   loads (a test's init script): start.js applies it before anything else runs.
     god: n     the next n packs are god packs (true = 1), in sets that can have one
     wallet: c  the play-money balance in cents, starting the wallet if it's off (false turns it off)
     date: 'YYYY-MM-DD'  pretend today is this day (wallet allowance, chase, fun facts); null = the real date
     seed: n    Math.random becomes a seeded generator, so packs repeat
     nopre: 1   no background preloading of sets (preload.js)
     gyro: 1    offer "Tilt cards by moving the phone" without a touch screen (gyro.js)
     grid: 1    a single pack is dealt as the grid even when "One card at a time" is on (stack.js)
     haptic: 1  act as a phone that can vibrate, and write the ticks down instead (haptics.js)
     look: id   the look a page opens in when none is saved, instead of the default; 'classic' for none (looks.js)
   Features read DEV, or listen to 'dev:force' (the wallet does). */
const DEV={};
function force(o){
  o=Object.assign({},o);
  if('seed' in o)seedRandom(o.seed);
  Object.assign(DEV,o);
  emit('dev:force',o);
}
/* uses up one of a counted switch (true counts as 1): true while there was one left */
function devTake(k){const v=DEV[k];if(!v)return false;DEV[k]=v===true?0:v-1;return true}
function seedRandom(seed){
  let s=seed|0;
  Math.random=()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
}
