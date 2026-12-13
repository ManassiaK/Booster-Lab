/* look: Teletext, a television text page (its style is src/css/looks/tele.css).
   The script writes the page's header row ("P101  BOOSTERLAB  101  Sun 13 Dec  21:43/07", the clock ticking), and
   snaps each game's colour to the nearest of the eight teletext colours: --tele-g and --tele-gt on the body (the title
   band and its text), --tele-c on each game's index entry. */
const TELE_DAYS=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
const TELE_MONTHS=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
let teleTimer=0,teleObs=null;
/* '#2bb39a' -> '#0ff': a channel is on when it is near the strongest one */
const teleSnap=hex=>{
  const n=parseInt(String(hex).slice(1),16),c=[n>>16&255,n>>8&255,n&255],m=Math.max(1,...c);
  return'#'+c.map(v=>v>m*.6?'f':'0').join('');
};
/* the text colour that reads on a band of that colour */
const teleInk=bg=>bg==='#f00'||bg==='#00f'?'#ff0':bg==='#f0f'?'#000':'#00f';
/* each game is a page: 101, 102... on the Open tab (the numbers in the index), 201... in the Binder; Stats is 300 */
function telePage(){
  const i=Object.keys(GAMES).indexOf(st.game)+1;
  return st.tab==='stats'?300:(st.tab==='binder'?200:100)+i;
}
function teleTick(){
  const h=$('.lk-tele-hdr');if(!h)return;
  const d=new Date(),p2=n=>String(n).padStart(2,'0'),pg=telePage();
  const t=['P'+pg,'BOOSTERLAB',pg,TELE_DAYS[d.getDay()]+' '+p2(d.getDate())+' '+TELE_MONTHS[d.getMonth()],
    p2(d.getHours())+':'+p2(d.getMinutes())+'/'+p2(d.getSeconds())];
  [...h.children].forEach((e,i)=>{if(e.textContent!==String(t[i]))e.textContent=t[i]});
}
function teleSync(){
  const s=document.body.style,G=GAMES[st.game],g=teleSnap(G?G.g[0]:'#0000ff');
  s.setProperty('--tele-g',g);s.setProperty('--tele-gt',teleInk(g));
  $$('.gchip').forEach(c=>{const C=GAMES[c.dataset.g];if(C)c.style.setProperty('--tele-c',teleSnap(C.g[0]))});
  teleTick();
}
look({id:'tele',name:'Teletext',bar:'#000000',
  on(){
    lookEl('lk-tele-hdr',html`<b></b><span></span><b></b><span></span><i></i>`,$('.top'));
    teleSync();
    /* every render sets the body's data-game: the page number and the game's colour follow it */
    teleObs=new MutationObserver(teleSync);
    teleObs.observe(document.body,{attributes:true,attributeFilter:['data-game']});
    teleTimer=setInterval(teleTick,1000);
  },
  off(){
    clearInterval(teleTimer);
    if(teleObs)teleObs.disconnect();
    teleObs=null;
    document.body.style.removeProperty('--tele-g');document.body.style.removeProperty('--tele-gt');
    $$('.gchip').forEach(c=>c.style.removeProperty('--tele-c'));
  }});
