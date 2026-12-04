/* ---------- set picker extras: completion, favorites, recent sets ----------
   Plugs into the picker through its panel slots: 'picker:row' (each set's completion and star) and 'picker:top'
   (Favorites and Recent above the full list, when not searching).
   - prefs.fav: set keys ('game:id') starred in the picker.
   - prefs.recent: set keys, the latest first (the last RECENT_MAX opened by hand or auto-picked).
   - prefs.sizes: {setKey: card count}, kept when any set opens (Noctara too), so completion matches the Binder before the
     set loads again; the achievements read it too. */
const RECENT_MAX=15,RECENT_SHOW=5;
const keyList=v=>Array.isArray(v)?[...new Set(v.filter(x=>typeof x==='string'))]:undefined;
savedPref('fav',keyList);
savedPref('recent',v=>{const L=keyList(v);return L&&L.slice(0,RECENT_MAX)});
savedPref('sizes',v=>{if(!isObj(v))return;for(const k in v)if(!(Number.isInteger(v[k])&&v[k]>0))delete v[k];return v});
on('set:selected',set=>{
  if(set.cards.some(c=>c.sk))return;   /* Chaos: its cards count in their own sets */
  const sk=setKey(set);
  (prefs.sizes||(prefs.sizes={}))[sk]=set.cards.length;   /* every set, Noctara too: the achievements read it */
  if(!GAMES[set.game].fixed)prefs.recent=[sk].concat((prefs.recent||[]).filter(k=>k!==sk)).slice(0,RECENT_MAX);
  savePrefs();
});
/* percent of the set owned, or null before the first pull */
function setPct(g,s,col=COL[g+':'+s.id]){
  const sk=g+':'+s.id,own=Object.keys(col||{}).length,n=(prefs.sizes||{})[sk]||s.total||0;
  return own&&n?Math.min(100,Math.max(1,Math.floor(own/n*100))):null;   /* one card shows as 1%, not 0% */
}
panel('picker:row',{order:10,html:(s,g)=>{
  const p=setPct(g,s);
  return p==null?'':p===100?html`<span class="pkpct done" title="Complete">★ 100%</span>`:html`<span class="pkpct" title="Collected">${p}%</span>`;
}});
panel('picker:row',{order:20,html:(s,g)=>{
  const sk=g+':'+s.id,on=(prefs.fav||[]).includes(sk);
  return html`
    <button class="pkfav${on?' on':''}" data-act="favset" data-sk="${sk}" aria-pressed="${on}"
      aria-label="${on?'Remove '+s.name+' from favorites':'Add '+s.name+' to favorites'}">${on?'★':'☆'}</button>`;
}});
/* the picker's own sets for these keys, in this order (a key whose set left the list is skipped) */
function setsFor(keys,list,g){
  const by=new Map(list.map(s=>[g+':'+s.id,s]));
  return(keys||[]).map(k=>by.get(k)).filter(Boolean);
}
panel('picker:top',{order:10,html:(list,g)=>{
  const L=setsFor(prefs.fav,list,g);
  return L.length?html`<h3 class="pks">Favorites</h3>${L.map(pickRow)}`:'';
}});
panel('picker:top',{order:20,html:(list,g)=>{
  const L=setsFor(prefs.recent,list,g).slice(0,RECENT_SHOW);
  return L.length?html`<h3 class="pks">Recent</h3>${L.map(pickRow)}`:'';
}});
act({favset(b){
  const sk=b.dataset.sk,F=prefs.fav||[];
  prefs.fav=F.includes(sk)?F.filter(k=>k!==sk):F.concat(sk);savePrefs();
  const y=$('#pkl').scrollTop;drawPicker();$('#pkl').scrollTop=y;
  const nb=$(`[data-act=favset][data-sk="${CSS.escape(sk)}"]`);if(nb)nb.focus();
}});
expose({setPct,setsFor});
