/* look: Shopping Channel, late-night television (its style is src/css/looks/tv.css).
   Its furniture: a LIVE bug with a clock in the header; the item's name on the bar under the pack (the CSS reads it
   from --tv-item on body); and a ticker along the bottom: numbers the Stats page already shows, between lines of patter.
   Nothing here shows a price or what was spent (the owner asked to be consulted before either goes on the pack screen). */
const tvPatter=['Operators are standing by','Call 1-800-RIP-PACK','Only while supplies last','Not sold in stores',
  "But wait, there's more",'No refunds on Commons','Order before midnight tonight','Results may vary'];
let tvTimer=0,tvKey='';
/* the bar under the pack: a CSS string, so quotes, backslashes and line breaks are taken out of the set's name */
function tvItem(){
  const n=st.set?String(st.set.name).replace(/[\x22\\\n\r\f]/g,' '):'';
  if(n)document.body.style.setProperty('--tv-item','"'+n+'"');else document.body.style.removeProperty('--tv-item');
}
/* the ticker's line: a fact, then a line of patter, and so on; written twice so the crawl can loop without a gap */
function tvTicker(){
  const t=$('.lk-tv-crawl');if(!t)return;
  const G=GAMES[st.game],B=STATS.best,n=STATS.packs||0,L=[];
  const g=G?G.short:'',sn=st.set&&st.set.name!==g?st.set.name:'';
  const facts=[html`Now on air: ${g}${sn?html` · ${sn}`:''}`,
    html`${n} pack${n===1?'':'s'} opened so far`,html`${STATS.cards||0} cards pulled`];
  if(B)facts.push(html`Item of the night: ${B.name} (${B.rarity})`);
  facts.forEach((f,i)=>{L.push(f);L.push(tvPatter[(n+i)%tvPatter.length])});
  const run=html`<div>${L.map(x=>html`<span>${x}</span>`)}</div>`;
  t.innerHTML=html`${run}${run}`;
  t.style.setProperty('--tv-dur',Math.max(40,Math.round(t.textContent.length/9))+'s');
}
/* once a second: the clock, and the bar and the ticker again when what they say has changed (a pack, a set, a reset, an undo) */
function tvTick(){
  if(!lookIs('tv'))return;
  const c=$('.lk-tv-clock'),B=STATS.best;
  if(c)c.textContent=new Date().toLocaleTimeString('en-GB');
  const k=[st.game,st.set&&st.set.name,STATS.packs,STATS.cards,B&&B.name].join('|');
  if(k!==tvKey){tvKey=k;tvItem();tvTicker()}
}
on('pack:recorded',tvTick);
on('set:selected',tvTick);
look({id:'tv',name:'Shopping Channel',bar:'#10289c',
  on(){
    lookEl('lk-tv-live',html`<i></i><b>Live</b><span class="lk-tv-clock"></span>`,$('.top'));
    lookEl('lk-tv-tick',html`<b>BLSN</b><div class="lk-tv-crawl"></div>`);
    tvKey='';tvTick();tvTimer=setInterval(tvTick,1000);
  },
  off(){clearInterval(tvTimer);tvTimer=0;document.body.style.removeProperty('--tv-item')}
});
