/* Fun facts for the Stats tab. Counts that started with this update (new cards, foils) say so when older packs exist. */
function dayRuns(days){
  const ds=Object.keys(days||{}).sort(),D=d=>Date.parse(d+'T12:00:00');let best=0,run=0,prev=null;
  for(const d of ds){const t=D(d);run=prev!=null&&Math.round((t-prev)/864e5)===1?run+1:1;best=Math.max(best,run);prev=t}
  const cur=prev!=null&&Math.round((D(localDate())-prev)/864e5)<=1?run:0;
  return{n:ds.length,best,cur,top:ds.length?Math.max(...ds.map(d=>days[d])):0,today:(days||{})[localDate()]||0};
}
function factsHTML(set,ss,col,ex,uniq){
  const mi=(l,v,n)=>`<div class="mi"><span>${l}</span><b>${v}</b><em>${n}</em></div>`,T=t=>`<b class="t${t}" style="color:var(--tc)">${TIERS[t]}</b>`,pl=(n,w)=>n+' '+w+(n===1?'':'s');
  const all=Object.values(STATS.sets),sum=k=>all.reduce((a,o)=>a+(o[k]||0),0),trk=sum('trk'),trkC=sum('trkCards'),since=trk&&trk<STATS.packs?' (since stats update)':'';
  const hitsE=[4,5,6].reduce((a,t)=>a+(ex[t]||0),0),hitsY=ss.packs?[4,5,6].reduce((a,t)=>a+((ss.tiers||{})[t]||0),0)/ss.packs:0;
  const luck=ss.packs>=5&&hitsE?Math.round((hitsY/hitsE-1)*100):null;
  const luckV=luck==null?'–':luck>=0?'+'+luck+'%':luck+'%',luckN=luck==null?'open '+(5-Math.min(ss.packs,5))+' more here to see':(luck>=0?'luckier':'unluckier')+' than average at Epic or better';
  const BP=STATS.bestPack,bpV=BP?(g=>Object.keys(g).sort((a,b)=>b-a).map(t=>(g[t]>1?g[t]+'× ':'')+T(+t)).join(' + '))(BP.tiers.reduce((o,t)=>(o[t]=(o[t]||0)+1,o),{})):'–';
  let top=null;for(const c of set.cards){const n=col[c.k]||0;if(n>1&&(!top||n>top.n||(n===top.n&&c.tier>top.c.tier)))top={c,n}}
  const miss=[6,5,4,3].map(t=>{const m=set.cards.filter(c=>c.tier===t&&!col[c.k]).length;return m?m+' '+TIERS[t]:''}).filter(Boolean);
  const R=dayRuns(STATS.days),dry=Math.max(STATS.longest||0,(STATS.dry||{}).packs||0),dup=Math.max(0,STATS.cards-uniq),foils=sum('foils'),newC=sum('newC');
  return`<div class="money facts" id="facts"><div class="mtop"><div><b>Fun facts</b></div></div><div class="mgrid">
  ${mi('Luck in '+esc(set.name),luckV,luckN)}
  ${mi('Best pack ever',bpV,BP?esc(BP.set)+' · '+new Date(BP.date+'T12:00:00').toLocaleDateString(undefined,{month:'short',day:'numeric'}):'an Epic or better sets the bar')}
  ${mi('New cards',trkC?Math.round(newC/trkC*100)+'%':'–',trkC?pl(newC,'new card')+' of '+trkC+since:'none tracked yet')}
  ${mi('Foils pulled',foils,foils?'1 in '+Math.round(trkC/foils)+' cards'+since:'none yet'+since)}
  ${mi('Duplicates',dup,dup?'extra copies across all sets':'every pull was new')}
  ${mi('Most pulled here',top?'×'+top.n:'–',top?esc(top.c.name):'no doubles yet')}
  ${mi('Longest Secret drought',pl(dry,'pack'),'in a row without a Secret')}
  ${mi('Still missing here',miss.length?miss.reduce((a,m)=>a+(+m.split(' ')[0]),0):0,miss.length?miss.join(' · '):'every Rare or better owned!')}
  ${mi('Packs today',R.today,R.n?'best day: '+pl(R.top,'pack'):'')}
  ${mi('God packs',STATS.god||0,STATS.god?'every card Epic or better':'about 1 in 500 packs')}
  ${mi('Days opening',R.n,R.n?'streak: '+pl(R.cur,'day')+' · best '+pl(R.best,'day'):'')}
  </div></div>`;
}
function renderStats(){
  const set=st.set,sk=setKey(set),col=setCol(set),ss=STATS.sets[sk]||{packs:0,cards:0,tiers:{}};
  const own=set.cards.filter(c=>col[c.k]).length,pct=set.cards.length?Math.round(own/set.cards.length*1000)/10:0;
  const uniq=Object.values(COL).reduce((a,o)=>a+Object.keys(o).length,0),ex=expectedMix(set,ss),B=STATS.best,mixed=Object.values(ss.pt||{}).some(Boolean);
  const rows=[1,2,3,4,5,6].filter(t=>ex[t]||ss.tiers[t]).map(t=>{const e=ex[t]||0,y=ss.packs?(ss.tiers[t]||0)/ss.packs:0;return{t,e,y,n:ss.tiers[t]||0}});
  const mx=Math.max(.0001,...rows.map(r=>Math.max(r.e,r.y)));
  const f=v=>v>=1?v.toFixed(2):v>=.01?v.toFixed(3):v>0?v.toFixed(4):'0';
  let bestHTML='<p class="dim" style="margin:0">Your best pull ever will show up here.</p>';
  const byG={};let ultra=0,sec=0;
  for(const[k,s]of Object.entries(STATS.sets)){const g=s.game||k.split(':')[0],o=byG[g]||(byG[g]={packs:0,cents:0}),tt=s.tiers||{};o.packs+=s.packs||0;o.cents+=s.cents||0;ultra+=(tt[5]||0)+(tt[6]||0);sec+=tt[6]||0}
  const d=STATS.dry||{packs:0,cents:0},pl=n=>n+' pack'+(n===1?'':'s'),sp=(prefs.setPrice||{})[sk],mi=(l,v,n)=>`<div class="mi"><span>${l}</span><b>${v}</b><em>${n}</em></div>`;
  const pin=(attr,val,ph,label)=>`<label>${label}<span class="pin">$<input type="number" inputmode="decimal" min="0" max="999" step="0.01" ${attr} value="${val}"${ph?` placeholder="${ph}"`:''}></span></label>`;
  const moneyHTML=`<div class="money" id="money"><div class="mtop"><div><b id="spent">${money(STATS.cents)}</b><span>spent, if these were real packs</span></div><p class="small dim">Just for fun: a pack costs about what it does in a store.</p></div>
  <div class="mgrid">${(gs=>gs.length>1?gs.map(g=>mi(GAMES[g].short,money(byG[g].cents),pl(byG[g].packs))).join(''):'')(Object.keys(GAMES).filter(g=>byG[g]&&byG[g].packs))}
  ${mi('This set',money(ss.cents),esc(set.name)+' · '+pl(ss.packs))}
  ${mi('Per Ultra or better',ultra?money(STATS.cents/ultra):'–',ultra?ultra+' pulled':'none yet')}
  ${mi('Per Secret',sec?money(STATS.cents/sec):'–',sec?sec+' pulled':'none yet after '+money(STATS.cents))}
  ${mi('Current drought',money(d.cents),pl(d.packs)+(d.unk?' since spend tracking began':' since your last Secret'))}</div>
  <details class="prices"${st.pricesOpen?' open':''}><summary>Edit prices</summary>
  <div class="pgrid">${Object.keys(GAMES).map(g=>pin(`data-price="${g}"`,(priceC(g,'')/100).toFixed(2),'',GAMES[g].short)+TPL[g].filter(t=>t.pick).map(t=>pin(`data-price="${g}-${t.id}"`,(priceC(g,'',t)/100).toFixed(2),'',GAMES[g].short+' '+esc(t.name.split(' ')[0]))).join('')).join('')}${pin('data-setprice="1"',sp!=null?sp.toFixed(2):'',(priceC(set.game,'')/100).toFixed(2),'Only '+esc(set.name))}</div>
  <p class="small dim">New prices apply to packs you open from now on. Leave "Only ${esc(set.name)}" empty to use the ${esc(GAMES[set.game].short)} price. <span id="psaved"></span></p>
  <button class="btn" data-act="resetprices">Reset to defaults</button></details>${walletPanel()}</div>`;
  if(B){const oc=B.orig?OSET.cards.find(c=>c.k===B.k):null;bestHTML=`<div class="bf t${B.t}" data-best="1">${oc?oFace(oc):`<img class="ci" alt="${esc(B.name)}" data-src="${esc(B.img)}">`}</div><div><p>Best pull ever</p><b class="t${B.t}" style="color:var(--tc)">${esc(B.name)}</b><p>${esc(oc?oc.rarity:B.rarity)} · ${esc(B.set)}</p></div>`}
  stage.innerHTML=`<section class="stats"><div class="kpis"><div class="kpi"><b>${STATS.packs}</b><span>packs opened</span></div><div class="kpi"><b>${STATS.cards}</b><span>cards pulled</span></div><div class="kpi"><b>${uniq}</b><span>unique cards owned</span></div><div class="kpi"><b>${pct}%</b><span>${esc(set.name)} complete</span></div></div>
  ${moneyHTML}
  ${factsHTML(set,ss,col,ex,uniq)}
  <div class="bestever">${bestHTML}</div>
  <h3>${esc(set.name)}</h3><p>${ss.packs} pack${ss.packs===1?'':'s'} opened here · ${own} of ${set.cards.length} cards</p>
  <table class="odds"><thead><tr><th>Rarity</th><th>Expected vs yours</th><th class="n">Expected / pack</th><th class="n">Yours / pack</th><th class="n">Pulled</th><th class="n">Owned</th></tr></thead><tbody>${rows.map(r=>`<tr class="t${r.t}"><td class="r">${TIERS[r.t]}</td><td><div class="bars"><i class="e" style="width:${(r.e/mx*100).toFixed(1)}%"></i><i style="width:${(r.y/mx*100).toFixed(1)}%"></i></div></td><td class="n">${f(r.e)}</td><td class="n">${ss.packs?f(r.y):'–'}</td><td class="n">${r.n}</td><td class="n">${(a=>a.filter(c=>col[c.k]).length+' / '+a.length)(set.cards.filter(c=>c.tier===r.t))}</td></tr>`).join('')}</tbody></table>
  <div class="legend"><span class="e">Expected</span><span>Yours</span></div>${mixed?'<p class="small dim">Expected is averaged over the pack types you opened here.</p>':''}
  ${backupHTML()}
  <h3>Saved data</h3><p class="small dim" id="saved">Measuring…</p>
  <div class="danger soft"><button class="btn" data-act="clearimgs">Clear saved images</button><button class="btn" data-act="clearsets">Clear saved set data</button></div>
  <div class="danger"><button class="btn" data-act="resetset">Reset this set</button><button class="btn" data-act="resetall">Reset everything</button></div></section>`;
  hydrate(stage);showSaved();
}
