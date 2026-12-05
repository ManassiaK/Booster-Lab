/* Foils modelled on real cards (owner, 2026-12-04: "better foils... take inspiration from IRL"). Each game's descriptor
   says which kind a card gets: foil(c,t) -> a kind name, and box: where the picture sits on its cards, in % of the card
   [left,top,right,bottom]. foil.css draws the kinds. Kinds: sheen (smooth rainbow over the whole card), cosmos (bubbles
   and rings, picture only), reverse (everything but the picture), art (smooth, picture only), lines (fine etched lines),
   prism (cross-hatched sparkle, picture only), stars (small glints), rainbow (pastel wash), gold.
   tex(c,t) -> a texture for the cards that are embossed in real life: swirl or weave (or nothing). */
const FOILBOX={cosmos:1,art:1,prism:1,reverse:1};   /* the kinds that need the picture's place */
function foilGame(c){return(c.sk?c.sk.split(':')[0]:'')||(st.set?st.set.game:'')}
function foilHTML(c,on,t){
  if(!on)return'';
  t=t||c.tier;
  const G=GAMES[foilGame(c)]||{};let k=G.foil?G.foil(c,t):'sheen';
  const b=G.box;if(FOILBOX[k]&&!b)k='sheen';
  const box=FOILBOX[k]?`--l:${b[0]}%;--t:${b[1]}%;--r:${b[2]}%;--b:${b[3]}%`:'',x=G.tex?G.tex(c,t):'';
  return html`<div class="holo h-${k}" style="${box}"></div>${x?html`<i class="tex x-${x}"></i>`:''}${t>=5?html`<i class="gleam"></i>`:''}`;
}
expose({foilHTML,foilGame});
