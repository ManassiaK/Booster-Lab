/* ---------- config: the numbers to tweak ----------
   Prices, the wallet, timings and the rip sound live here, so a change like "make the daily allowance $5" is one edit.
   The odds are not here: they live in TPL and GOD (odds.js). */

/* The game shown on a first visit. */
const DEFAULT_GAME='orig';
/* Default pack prices in dollars, per game (Stats can override them). Chaos: made up, a little over the average. */
const PRICE={pkmn:4.49,mtg:5.49,ygo:4.49,gwent:0.99,orig:3.99,chaos:4.99};   /* a Gwent keg costs about a dollar in a bundle */
/* Play-money wallet, in cents: the starting balance, the default daily allowance, and the Add button. */
const WALLET={start:5000,daily:1000,add:2000};
/* Stats suggests a backup every this many packs. */
const BACKUP_EVERY=100;

/* The tear, in phases (each one tells the sound engine): pinch 120 ms, rip 450 ms (a bright jagged line runs left to
   right while the strip lifts and curls off), peek 150 ms (card tops slide up), drop, then the deal. */
const TEAR=[['pinch',0],['rip',120],['peek',570],['drop',720]],TEAR_END=1020;
/* The same for a pack torn by hand (swipetear.js): the finger did the cutting, so it starts with the burst. Timed from a
   recording of Pokemon TCG Pocket: the strip is gone and the cards rise about 0.6 s after the flash. */
const TEAR_SWIPE=[['burst',0],['peek',560],['drop',760]],TEAR_SWIPE_END=1060;
/* Swipe to tear (swipetear.js). Distances along the swipe are in % of the pack's width, across it in % of its height.
   need: let go past here and it opens (the app opened at 88; less here, so a thumb doesn't have to reach the far edge);
   min: but the finger must have moved this share of the width; flick: a quick swipe counts as this many ms further on,
   by its speed over the last flickMs; start, tap, low: px before a swipe begins, under which it was a tap, and for one
   too low on the pack; follow, heal: how fast the cut catches up with the finger, and closes again (share per frame);
   slant: how much of the finger's way up or down the cut follows, at most up and down; curl, lift: how far the loose
   strip bends back, and turns (degrees); mouth: how far the back of the open pack stands above the cut; tick: a
   vibration every so many %. The quiet crackle: grain: % between two; grainMs: how long; fast: the speed (% per ms)
   at which it is loudest; vol. ripMs: the rip as it bursts (ms). */
const TRACE={need:60,min:.3,flick:120,flickMs:90,start:8,tap:16,low:40,follow:.42,heal:.24,slant:.55,up:-3,down:5,
  curl:7.5,lift:2.4,mouth:1.9,tick:6,grain:[1.1,3.2],grainMs:[25,70],fast:.3,vol:1,ripMs:[190,260]};
/* The pause (ms) before a card flips, by tier (index 1-6): a click, a drag-to-flip swipe, and revealAll (tests). */
const SUSPENSE={click:[0,0,0,0,350,800,1300],swipe:[0,0,0,0,0,450,700],all:[0,0,0,0,0,450,450]};
/* Open 10 reveal speeds (ms per card, between packs, and the pause before a big card by tier), in the order the buttons
   show. Turbo is twice as fast as Fast; it replaced Instant (owner, 2026-12-03). quick: Turbo's own sounds (a flick
   per card, a riffle per pack, chimes that cut each other off: S.flick, S.riffle, S.chimeT). */
/* Booster boxes (box.js): a box costs `discount` of its packs bought one by one; it guarantees at least `guar` of the
   Ultra-or-better cards expected in it; `size` packs when a pack type doesn't say (TPL box). */
/* Shards (shards.js, opt-in): what a duplicate gives, and what making a missing card costs, by rarity tier */
const SHARDS={give:{1:1,2:2,3:5,4:10,5:25,6:50},cost:{1:8,2:16,3:40,4:80,5:200,6:400}};
const BOX={discount:.85,guar:.75,size:24};
const O10={normal:{card:125,gap:366,pause:{4:209,5:418,6:732}},fast:{card:45,gap:120,pause:{5:150,6:300}},
  turbo:{card:22,gap:60,pause:{5:75,6:150},quick:1}};
/* The Open 10 tear: when the packs start tearing, 40 ms apart, the flash, and the switch to the cards (ms). */
/* spread: the most a box's tearing is spread over (ms); fit: a box's pack grid (px: gaps, pack width limits, room left
   under it) */
const R10={start:650,step:40,spread:720,flash:1750,end:1950,fit:{gx:10,gy:12,max:150,min:28,pad:40}};

/* Rip sound settings (v2, approved by ear). A pair [a, b] is a range: each rip picks a random value in it, so no two
   sound the same. grains: foil crackle grains per tear (pinchShare of them during the pinch); tail: higher = mostly quiet
   grains with rare loud crackles; slip: stick-slip pulse rate in Hz (rises as the tear speeds up); ripVary: 0 = a steady
   tear, 1 = it catches and gives in uneven bursts; ripFloor: steady hiss between the pulses; verb: tiny room reverb mix. */
const RIP={
  grains:110,grainMs:[2,12],grainHz:[2000,6000],grainGain:.28,tail:3,pinchMs:150,pinchShare:.22,
  ripMs:[380,480],ripHz:[1500,3800],ripQ:.7,slip:[30,120],ripGain:1.1,ripVary:.75,ripFloor:.08,
  sizzle:.3,snap:.3,thump:.35,thumpHz:[200,380],flutter:.15,verb:.12,peek:.05
};
