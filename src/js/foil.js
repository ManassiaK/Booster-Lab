/* Foils modelled on real cards (owner, 2026-12-04: "better foils... take inspiration from IRL"). Each game's descriptor
   says which kind a card gets: foil(c,t) -> a kind name, and box: where the picture sits on its cards, in % of the card
   [left,top,right,bottom]. foil.css draws the kinds. Kinds: sheen (smooth rainbow over the whole card), cosmos (bubbles
   and rings, picture only), reverse (everything but the picture), art (smooth, picture only), lines (fine etched lines),
   prism (cross-hatched sparkle, picture only), stars (small glints), rainbow (pastel wash), gold.
   tex(c,t) -> a texture for the cards that are embossed in real life: swirl or weave (or nothing). */
const FOILBOX={cosmos:1,art:1,prism:1,reverse:1};   /* the kinds that need the picture's place */
function foilGame(c){return(c.sk?c.sk.split(':')[0]:'')||(st.set?st.set.game:'')}
/* size ('grid' or 'zoom') is given where the card can tilt: those cards also get the window (below) */
function foilHTML(c,on,t,size){
  if(!on)return'';
  t=t||c.tier;
  const G=GAMES[foilGame(c)]||{};let k=G.foil?G.foil(c,t):'sheen';
  const b=G.box;if(FOILBOX[k]&&!b)k='sheen';
  const box=FOILBOX[k]?`--l:${b[0]}%;--t:${b[1]}%;--r:${b[2]}%;--b:${b[3]}%`:'',x=G.tex?G.tex(c,t):'';
  return html`${size?deepHTML(c,G,t,size):''}<div class="holo h-${k}" style="${box}"></div>${x?html`<i class="tex x-${x}"></i>`:''}`;
}
/* The window (owner, 2026-12-04: "the art shifts slightly against the frame as you tilt"): a second copy of the card's
   picture, cut to the art (the game's deep(c,t) -> [left,top,right,bottom] in %, or nothing) and a little larger, slides
   against the tilt (--tx/--ty from bindTilt), so the art seems to lie behind the frame. depth.css draws it. */
function deepHTML(c,G,t,size){
  const b=!c.el&&G.deep&&G.deep(c,t),u=size==='zoom'?(c.imgL||c.img):c.img;
  if(!b||!u)return'';
  const w=b[2]-b[0],h=b[3]-b[1],p=n=>n.toFixed(2)+'%';
  return html`<div class="deep" style="left:${p(b[0])};top:${p(b[1])};width:${p(w)};height:${p(h)}"><img alt="" draggable="false" data-nofb
    data-src="${u}" style="width:${p(1e4/w)};height:${p(1e4/h)};left:${p(-100*b[0]/w)};top:${p(-100*b[1]/h)}"></div>`;
}
expose({foilHTML,foilGame});
