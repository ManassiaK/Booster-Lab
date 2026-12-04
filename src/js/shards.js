/* ---------- duplicates into shards (opt-in) ----------
   Off by default, because it changes how collecting works; Settings turns it on (prefs.shards = true). Then every
   duplicate you pull breaks into shards by rarity (SHARDS.give), and shards make a missing card (SHARDS.cost, 8x its
   duplicate value): tap a missing card in the Binder, then "Make it". One pool for every game, in STATS.shards, so
   Reset everything clears it and Undo brings it back. A made card joins the collection but not the pack stats
   (STATS.made counts them). Each pack keeps what it gave as E.shards, for its summary. */
const shardsOn=()=>prefs.shards===true;
const shardCount=()=>Number.isInteger(STATS.shards)&&STATS.shards>0?STATS.shards:0;
on('pack:recorded',E=>{
  if(!shardsOn())return;
  const n=E.reduce((a,e)=>a+(e.isNew?0:SHARDS.give[e.t]||0),0);
  E.shards=n;if(n)STATS.shards=shardCount()+n;
});
const shardNote=n=>html`<p class="shardnote">✦ +${n} shards from duplicates · ${shardCount()} in all</p>`;
/* the single pack's summary, and the end of an Open 10 or a box */
on('pack:done',E=>{const s=$('#summary .sum');if(E.shards&&s)s.insertAdjacentHTML('beforeend',String(shardNote(E.shards)))});
panel('bulk:summary',{order:20,html:P=>{const n=P.reduce((a,E)=>a+(E.shards||0),0);return n?shardNote(n):''}});
/* the Binder: how many you have */
panel('binder:head',{order:20,html:()=>shardsOn()?html`
  <p class="small dim shardline">✦ <b>${shardCount()}</b> shards · tap a missing card to make it</p>`:''});
/* zoom on a missing card: Make it */
panel('zoom:buttons',{order:20,html:c=>{
  if(!shardsOn()||setCol(st.set)[c.k])return'';
  const cost=SHARDS.cost[c.tier]||0,ok=cost&&shardCount()>=cost;
  return html`<button class="btn shardbtn" data-act="makecard"${ok?'':raw(' disabled')}
    title="${ok?'Use '+cost+' shards to make this card':'You have '+shardCount()+' of the '+cost+' shards it takes'}">Make it · ✦ ${cost}</button>`;
}});
act({
  makecard(){
    const c=st.zc;if(!c||!shardsOn())return;
    const sk=c.sk||setKey(st.set),col=COL[sk]||(COL[sk]={}),cost=SHARDS.cost[c.tier]||0;
    if(col[c.k]||!cost||shardCount()<cost)return;
    STATS.shards=shardCount()-cost;STATS.made=(STATS.made||0)+1;col[c.k]=1;save();
    ACT.closezoom();refresh();
    toast(html`<span class="aico">✦</span><div><b>Made: ${c.name}</b><span>${cost} shards · ${shardCount()} left</span></div>`,'',2600);
    say('Made '+c.name+' for '+cost+' shards');
    if(checkAch(null).length)save();
  }
});
/* Settings */
savedPref('shards',v=>v===true?true:undefined);
panel('settings',{order:45,html:()=>setRow('Shards',
  html`<label class="mtoggle"><input type="checkbox" data-shards ${shardsOn()?'checked':''}> Duplicates into shards</label>`,
  'duplicates break into shards; shards make missing cards (in the Binder)')});
onInput('[data-shards]',i=>{if(i.checked)prefs.shards=true;else delete prefs.shards;savePrefs()});
achievement({g:'Collection',id:'made',o:80,icon:'✦',name:'Shard smith',desc:'Make a card from shards.',test:X=>(X.S.made||0)>0});
expose({shardCount,shardsOn});
