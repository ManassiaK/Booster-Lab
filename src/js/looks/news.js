/* look: The Daily Pull, a newspaper (its style is src/css/looks/news.css).
   It adds three things, all outside #stage (which is rebuilt on every render) and all aria-hidden decoration:
   - the masthead above the header: the title, two "ears" (the luck reading as the weather, today's count) and the dateline;
   - a banner headline between the controls and the stage, rewritten from what is on screen (newsStory). It never names a
     card before the whole pack is face up;
   - two columns of filler stories beside the pack on a wide screen. */
const newsWait=[
  ['Pack Remains Sealed; Nation Waits','Officials urge calm as the {set} booster sits untouched on the counter.'],
  ['Experts: This Could Be the One','"It feels heavier," says man who has said so about every pack to date.'],
  ['Seller: Pack "Definitely Not Weighed"','Buyer of {set} booster advised to open it anyway and see.'],
  ['Collector Vows This Is the Last Pack','The statement is the {nth} of its kind, records show.'],
  ['Foil Glimpsed Through Wrapper? Probably Not','A trick of the light, say sources close to the pack.'],
  ['Commons Expected Again, Forecasters Warn','A slim chance of something shiny toward evening.'],
  ['Wrapper Still Intact at Press Time','Our correspondent remains at the scene, holding it by the corner.'],
  ['{set} Odds Unchanged Since Yesterday','Mathematics "not interested in your feelings," professor confirms.']];
const newsFill=[`
  <div class="news-col news-l">
    <span class="news-k">City</span><h4>Common Pulled Again; Experts Unsurprised</h4>
    <p class="news-drop">A local collector opened a booster on Tuesday and found, for the fourth time this week, the very same
      common. "We ran the numbers," said one statistician, "and this is exactly what the numbers do." The card joins its
      three siblings in a shoebox.</p><p class="news-jump">Continued on Page B4</p>
    <h4>Area Man Insists Next Pack "Is the One"</h4>
    <p>Witnesses confirm he said the same of the last eleven. "I can feel it," he told reporters, feeling it.</p>
    <div class="news-box"><b>Correction</b>Yesterday's edition stated that the next pack would be the one. It was not.
      The Daily Pull regrets the optimism.</div>
  </div>`,`
  <div class="news-col news-r">
    <span class="news-k">Business</span><h4>Shop Owner Denies Weighing Packs</h4>
    <p class="news-drop">"They all weigh the same," he said on Monday, standing beside a very small scale. "That is for the
      cat." The cat declined to comment.</p>
    <div class="news-box news-ad"><b>Wanted</b>One (1) Secret rare, any condition. Will trade 400 commons and a sincere
      apology. Apply within.</div>
    <h4>Foil Curls Slightly; Owner Devastated</h4>
    <p>"It was flat this morning," he said. A period of mourning under a heavy book has been announced.</p>
    <div class="news-box news-idx"><b>Inside</b><i>The Collection</i><u>B1</u><i>Markets &amp; Figures</i><u>C1</u>
      <i>Weather (luck)</i><u>C2</u><i>Corrections</i><u>daily</u></div>
  </div>`];
let newsM=null,newsH=null,newsMo=null,newsKey='';
const newsOrd=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th');
const newsPl=(n,w)=>n+' '+w+(n===1?'':'s');
function newsSky(){
  const p=luckPct(overallLuck());
  if(p==null)return'No reading yet. A forecast follows the fifth pack.';
  return`Luck ${p}%. `+(p<15?'Heavy commons; no relief in sight.':p<35?'Overcast, with scattered uncommons.':p<65?'Fair. Seasonal rarity expected.'
    :p<85?'Bright, with a chance of foil.':'Glorious. Secrets reported inland.');
}
/* [kicker, headline, deck, extra classes]: what the banner says about the screen as it is now */
function newsStory(){
  const set=st.set,G=GAMES[st.game].short,sn=set?set.name:G;
  if(st.tab==='stats')return['Section C','Markets & Figures',
    `${newsPl(STATS.packs,'pack')} opened to date; ${money(STATS.cents)} spent, in theory. Analysts advise against doing the sums.`,'news-sec'];
  if(st.err)return['Bulletin','Wire Service Down; Editors Shrug',`The ${G} dispatch failed to arrive. Staff advise trying again.`,''];
  if(st.loading||!set)return['Late wire',`Presses Held for ${G} Dispatch`,'The card lists are on their way from the wire service.',''];
  if(st.tab==='binder'){
    const col=setCol(set),own=set.cards.filter(c=>col[c.k]).length,n=set.cards.length;
    return['Section B','The Collection',own>=n?`All ${n} ${sn} cards on file. The curator has gone home.`
      :`${own} of ${n} ${sn} cards on file; ${n-own} still at large.`,'news-sec'];
  }
  if(st.mode==='bulk'&&st.bulk){
    const P=st.bulk,all=P.flat();
    if(!st.bulkDone)return['Developing',`${P.length} Packs Torn Open at Once`,
      'Details to follow as the cards are turned. Reporters are urged not to peek.','news-run'];
    return newsPull(bestOf(all),all,`${newsPl(P.length,'pack')}, ${all.length} cards`,
      P.some(E=>E.god)?`God Pack Found Among the ${P.length}`:'');
  }
  if(st.mode==='reveal'&&st.pack){
    const E=st.pack;
    if(!E.every(e=>e.up))return['Developing','Pack Torn Open; Contents Under Review',
      `${newsPl(E.length,'card')} face down on the table. Sources decline to speculate.`,'news-run'];
    return newsPull(E[E.length-1],E,newsPl(E.length,'card'),E.god?'God Pack! Every Card Epic or Better':'');
  }
  const L=newsWait[(STATS.packs+hash(sn))%newsWait.length],f=s=>s.replace('{set}',sn).replace('{nth}',newsOrd(STATS.packs+1));
  return[`From the ${G} desk`,f(L[0]),f(L[1]),'news-front'];
}
/* the story of a finished pack (or ten): the best card leads */
function newsPull(b,all,what,god){
  const n=all.filter(e=>e.isNew).length,nm=b.c.name,r=b.c.rarity+(b.foil&&b.t<4?' foil':''),
    tail=`${what} turned; ${n?newsPl(n,'card')+' never seen here before':'nothing new'}.`;
  if(god)return['Extra! Extra!',god,`Led by ${nm} (${r}). ${tail} Bells rung citywide.`,'news-run news-xtra'];
  if(b.t>=6)return['Extra!',`Secret Out: ${nm} Pulled`,`${tail} Mayor declares a half holiday.`,'news-run news-xtra'];
  if(b.t===5)return['Extra!',`Local Collector Pulls ${nm}`,`${r} confirmed at the scene. ${tail}`,'news-run news-xtra'];
  if(b.t===4)return['Late final',`${nm} Surfaces in Local Pack`,`${r}; neighbours "quietly impressed." ${tail}`,'news-run'];
  if(b.t===3)return['City',`Rare Sighting: ${nm}`,`${tail} Witnesses describe the mood as "fine."`,'news-run'];
  return['In brief','Area Pack Contains Cards',`Best of the lot: ${nm} (${r}). ${tail} No arrests were made.`,'news-run'];
}
function newsDraw(){
  if(!lookIs('news')||!newsH)return;
  const s=newsStory(),set=st.set,G=GAMES[st.game].short,today=(STATS.days||{})[localDate()]||0,B=STATS.best;
  const day=new Date(localDate()+'T12:00:00').toLocaleDateString('en-US',{weekday:'long',year:'numeric',month:'long',day:'numeric'});
  const ed=set&&set.name!==G?G+' · '+set.name:G,k=[s,day,ed,STATS.packs,today,B&&B.name].join('|');
  if(k===newsKey)return;
  newsKey=k;
  newsH.className='lk lk-news-head '+s[3];
  newsH.innerHTML=html`<span class="news-kick">${s[0]}</span><b class="news-hl">${s[1]}</b><i class="news-deck">${s[2]}</i>`;
  newsM.innerHTML=html`
    <div class="news-ear news-l"><b>The Weather</b>${newsSky()}</div>
    <div class="news-mid"><span class="news-pub">A Booster Lab Publication</span><span class="news-title">The Daily Pull</span></div>
    <div class="news-ear news-r"><b>Late Edition</b>${newsPl(today,'pack')} opened today.${B?html` Best on record: ${B.name}.`:''}</div>
    <span class="news-dl news-a">Vol. I &nbsp;·&nbsp; No. ${Math.max(1,STATS.packs)}</span>
    <span class="news-dl news-b">${day}</span>
    <span class="news-dl news-c">${ed} Edition</span>`;
}
look({id:'news',name:'The Daily Pull',bar:'#efe9dc',
  on(){
    const app=$('.app');
    newsM=lookEl('lk-news-mast','',app);app.insertBefore(newsM,app.firstChild);
    newsH=lookEl('lk-news-head','',app);app.insertBefore(newsH,stage);
    app.insertBefore(lookEl('lk-news-cols',newsFill.join(''),app),stage);
    newsKey='';
    newsMo=new MutationObserver(newsDraw);
    newsMo.observe(stage,{childList:true});
    newsDraw();
  },
  off(){if(newsMo)newsMo.disconnect();newsMo=newsM=newsH=null}});
for(const ev of['pack:done','bulk:done','pack:recorded','set:selected','view:stats','set:reset'])on(ev,()=>{newsDraw()});
