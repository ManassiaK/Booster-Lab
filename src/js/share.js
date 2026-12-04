/* ---------- share links (the game is also a website since 2026-12-04) ----------
   A link opens Booster Lab on a set (?g=<game>&s=<set id>), or shows a pull (&p=<card keys joined by |, a * after a
   foil>). Shared pulls are only shown: they never touch the collection, the stats or the wallet. Opened from a file,
   the links still point at the website (SHARE.site), since a file:// link is no use to anyone else. */
const SHARE={site:'https://manassiak.github.io/Booster-Lab/booster-pack-simulator.html',max:40};
const shareBase=()=>/^https?:$/.test(location.protocol)?location.origin+location.pathname:SHARE.site;
function shareURL(pack){
  const s=st.set,q=new URLSearchParams({g:s.game});
  if(!GAMES[s.game].fixed)q.set('s',s.id);
  if(pack)q.set('p',pack.map(e=>e.c.k+(e.foil?'*':'')).join('|'));
  return shareBase()+'?'+q;
}
/* a phone gets its share sheet; elsewhere the link is copied */
async function shareLink(url,text){
  try{
    if(navigator.share&&matchMedia('(pointer:coarse)').matches){await navigator.share({title:'Booster Lab',text,url});return}
  }catch(e){if(e&&e.name==='AbortError')return}
  let ok=false;
  try{await navigator.clipboard.writeText(url);ok=true}catch{}
  if(!ok){
    const t=document.createElement('textarea');t.value=url;document.body.appendChild(t);t.select();
    try{ok=document.execCommand('copy')}catch{}
    t.remove();
  }
  toast(String(ok?html`Link copied. Paste it anywhere to share.`:html`Copy this link: <b>${url}</b>`),'',ok?4500:15000);
}
function showShared(p){
  const by=new Map(st.set.cards.map(c=>[c.k,c]));
  const E=p.split('|').slice(0,SHARE.max).map(x=>{const foil=x.endsWith('*'),c=by.get(foil?x.slice(0,-1):x);return c&&{c,foil}}).filter(Boolean);
  if(!E.length)return;
  stage.innerHTML=html`
    <div class="sum shared">
      <div><h3>A shared pull</h3><p><b>${E.length}</b> card${E.length===1?'':'s'} from <b>${st.set.name}</b>. Tap a card for a closer look.</p></div>
      <div class="thumbs">${E.map(e=>html`
        <div class="th t${e.c.tier}" data-k="${e.c.k}" data-foil="${e.foil?1:''}" title="${e.c.name}"><div class="tf">${face(e.c,'thumb')}</div></div>`)}
      </div>
    </div>
    <div class="actions"><button class="btn primary" data-act="another">Open your own pack</button></div>`;
  hydrate(stage);
}
/* at start: true if the address was a share link (it then loads that game and set itself) */
function sharedStart(){
  let q;try{q=new URLSearchParams(location.search)}catch{return false}
  const g=q.get('g'),sid=q.get('s'),p=q.get('p');
  if(!g||!GAMES[g])return false;
  try{history.replaceState(null,'',location.pathname)}catch{}   /* a reload goes back to the normal start */
  (async()=>{
    try{
      if(GAMES[g].fixed||!sid)await chooseGame(g);
      else{
        st.game=g;prefs.game=g;savePrefs();st.set=null;renderControls();st.loading=true;showLoading('Opening the shared set…');
        const m=(await getSets(g)).find(x=>String(x.id)===sid);
        if(!m){await chooseGame(g);toast('That shared set wasn’t found, so here is another one.','warn');return}
        await selectSet(g,m,'hand');
      }
      if(p&&st.set&&st.set.game===g&&GAMES[g].share!==false&&(GAMES[g].fixed||String(st.set.id)===sid))showShared(p);
    }catch(e){st.loading=false;st.err=e;renderControls();showError(e)}
  })();
  return true;
}
on('pack:done',()=>{
  const s=$('#summary .sum');
  if(!s||GAMES[st.set.game].share===false)return;
  /* under the summary's text, small, so the summary barely grows */
  s.firstElementChild.insertAdjacentHTML('beforeend',String(html`<button class="btn sharebtn" data-act="sharepull">Share this pull</button>`));
});
act({
  sharepull(){if(st.pack&&st.set)shareLink(shareURL(st.pack),'My '+st.set.name+' pull in Booster Lab')},
  shareset(){if(st.set)shareLink(shareURL(),'Open '+st.set.name+' packs in Booster Lab')},
});
panel('settings',{order:60,html:()=>setRow('Share',
  html`<button class="btn" data-act="shareset"${st.set?'':raw(' disabled')}>Copy link to this set</button>`,
  'a link that opens Booster Lab on the set you have open')});
/* installed from the website it works like an app, and offline: sw.js keeps a copy of the page (not from a file) */
if(location.protocol==='https:'&&'serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
expose({SHARE,shareURL,showShared});
