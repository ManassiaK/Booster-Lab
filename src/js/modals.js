/* ---------- zoom, tilt, picker, confirm ---------- */
function bindTilt(el){
  const tg=$('.tilt',el)||el;
  el.addEventListener('pointermove',e=>{
    /* face-up and face-down cards both follow the cursor; not while a card is turning, charging, or during a drag-to-flip */
    if(!el.classList.contains('ztilt')&&(!(el.classList.contains('up')||el.dataset.state==='down')||el.classList.contains('charging')||document.body.classList.contains('swiping')))return;
    const r=el.getBoundingClientRect(),x=Math.min(1,Math.max(0,(e.clientX-r.left)/r.width)),y=Math.min(1,Math.max(0,(e.clientY-r.top)/r.height));
    tg.style.transform=`rotateX(${((.5-y)*18).toFixed(1)}deg) rotateY(${((x-.5)*22).toFixed(1)}deg) scale(1.04)`;
    el.style.setProperty('--mx',(x*100).toFixed(1)+'%');el.style.setProperty('--my',(y*100).toFixed(1)+'%');el.classList.add('hov');
  });
  el.addEventListener('pointerleave',()=>{tg.style.transform='';el.classList.remove('hov')});
}
function zoom(c,foil){
  const own=setCol(st.set)[c.k]||0,z=$('#zoom'),T=packType(st.set),p=cardChance(st.set,c,T),ch=chaseOf(st.set),on=ch&&ch.k===c.k&&!ch.got;
  /* odds for the pack type in use; Chase this card pins it on the pack screen. A card you don't own yet shows in grey. */
  const odds=`<span class="zo">${TARGET}${oddsText(p)}${packTypes(st.set).length>1?' ('+esc(T.name)+')':''}</span>`;
  z.innerHTML=`<div class="zwrap" role="dialog" aria-modal="true" aria-label="${esc(c.name)}"><div class="zcard ztilt t${c.tier}${own?'':' zmiss'}"><div class="tilt"><div class="zface">${face(c,'zoom')}${foil?'<div class="holo"></div>':''}</div></div></div><div class="zinfo t${c.tier}"><b>${esc(c.name)}</b><span class="zr">${esc(c.rarity)}${foil&&c.tier<4?' · Foil':''}</span><span class="zm">${esc(c.sn||st.set.name)} · #${esc(c.num)} · you own ${own}</span>${odds}<div class="zbtns">${p?`<button class="btn${on?' on':''}" data-act="chase" aria-pressed="${!!on}">${on?'Stop chasing':'Chase this card'}</button>`:''}${c.imgB?'<button class="btn" data-act="zflip" aria-pressed="false">Flip card</button>':''}<button class="btn" data-act="closezoom">Close</button></div></div></div>`;
  st.zc=c;st.zfoil=foil;st.zback=false;z.hidden=false;hydrate(z);bindTilt($('.zcard',z));
  if(c.imgB)IMG.prefetch([c.imgBL||c.imgB]);
}
function zoomBest(){const B=STATS.best;if(!B)return;const c=B.orig?OSET.cards.find(x=>x.k===B.k):{name:B.name,rarity:B.rarity,tier:B.t,num:'',img:B.img,imgL:B.imgL||B.img,k:B.k};if(!c)return;
  const z=$('#zoom');z.innerHTML=`<div class="zwrap" role="dialog" aria-modal="true" aria-label="${esc(c.name)}"><div class="zcard ztilt t${c.tier}"><div class="tilt"><div class="zface">${face(c,'zoom')}${c.tier>=4?'<div class="holo"></div>':''}</div></div></div><div class="zinfo t${c.tier}"><b>${esc(c.name)}</b><span class="zr">${esc(c.rarity)}</span><span class="zm">${esc(B.set)}</span><button class="btn" data-act="closezoom">Close</button></div></div>`;z.hidden=false;hydrate(z);bindTilt($('.zcard',z))}
async function openPicker(){
  if(st.game==='orig')return;const g=st.game,m=$('#picker');m.hidden=false;
  m.innerHTML=`<div class="pk" role="dialog" aria-modal="true" aria-label="Choose a set"><div class="pkh"><h2>${GAMES[g].short} sets</h2><button class="x" data-act="closepicker" aria-label="Close">×</button></div><input id="pkq" type="search" placeholder="Search sets" autocomplete="off"><div class="pkl" id="pkl"><div class="center" style="min-height:160px"><div class="spin"></div></div></div></div>`;
  $('#pkq').addEventListener('input',()=>drawPicker());
  try{const list=await getSets(g);if(st.game!==g||m.hidden)return;st.setList=list;drawPicker();$('#pkq').focus()}
  catch{const l=$('#pkl');if(l)l.innerHTML='<div class="center" style="min-height:140px"><p class="err">Couldn\'t load the set list.</p><button class="btn" data-act="openpicker">Retry</button></div>'}
}
function drawPicker(){
  const l=$('#pkl');if(!l)return;const q=($('#pkq').value||'').trim().toLowerCase();
  const L=st.setList.filter(s=>!q||s.name.toLowerCase().includes(q)||String(s.sub||'').toLowerCase().includes(q)||String(s.id).toLowerCase()===q).slice(0,500);
  l.innerHTML=L.map(s=>`<button class="pki${st.set&&st.set.id===s.id?' on':''}" data-set="${esc(s.id)}"><span class="pkn">${esc(s.name)}</span><span class="pkm">${esc(s.date||'')} · ${s.total} cards${s.sub?' · '+esc(s.sub):''}</span></button>`).join('')||'<p class="dim" style="padding:0 12px">No sets match.</p>';
}
function ask(title,msg,ok){return new Promise(res=>{const m=$('#confirm');
  m.innerHTML=`<div class="dlg" role="dialog" aria-modal="true"><h3>${esc(title)}</h3><p>${esc(msg)}</p><div class="actions"><button class="btn" data-r="0">Cancel</button><button class="btn danger" data-r="1">${esc(ok)}</button></div></div>`;m.hidden=false;$('[data-r="0"]',m).focus();
  m.onclick=e=>{const b=e.target.closest('[data-r]');if(b||e.target===m){m.hidden=true;m.onclick=null;res(!!(b&&b.dataset.r==='1'))}}})}
const closeAll=()=>{$('#zoom').hidden=true;$('#picker').hidden=true;const c=$('#confirm');if(!c.hidden)c.click()};

