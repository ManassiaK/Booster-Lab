/* ---------- zoom, tilt, picker, confirm ---------- */
function bindTilt(el){
  const tg=$('.tilt',el)||el;
  el.addEventListener('pointermove',e=>{
    /* face-up and face-down cards both follow the cursor; not while a card is turning, charging, or during a drag-to-flip */
    const cl=el.classList,live=cl.contains('up')||el.dataset.state==='down';
    if(!cl.contains('ztilt')&&(!live||cl.contains('charging')||document.body.classList.contains('swiping')))return;
    const r=el.getBoundingClientRect(),x=Math.min(1,Math.max(0,(e.clientX-r.left)/r.width)),y=Math.min(1,Math.max(0,(e.clientY-r.top)/r.height));
    tg.style.transform=`rotateX(${((.5-y)*18).toFixed(1)}deg) rotateY(${((x-.5)*22).toFixed(1)}deg) scale(1.04)`;
    el.style.setProperty('--mx',(x*100).toFixed(1)+'%');el.style.setProperty('--my',(y*100).toFixed(1)+'%');
    el.style.setProperty('--tx',(x-.5).toFixed(2));el.style.setProperty('--ty',(y-.5).toFixed(2));el.classList.add('hov');   /* depth.css: the shadow slides */
  });
  el.addEventListener('pointerleave',()=>{tg.style.transform='';el.classList.remove('hov');el.style.removeProperty('--tx');el.style.removeProperty('--ty')});
}
function zoom(c,foil){
  /* a card you don't own yet shows in grey; features add lines ('zoom:info') and buttons ('zoom:buttons') */
  const own=setCol(st.set)[c.k]||0,z=$('#zoom');
  z.innerHTML=html`
    <div class="zwrap" role="dialog" aria-modal="true" aria-label="${c.name}">
      <div class="zcard ztilt t${c.tier}${own||$('.sum.shared')?'':' zmiss'}"><div class="tilt">
        <div class="zface" style="${arOf(c).slice(1)}">${face(c,'zoom')}${foilHTML(c,foil,0,'zoom')}</div>
      </div></div>
      <div class="zinfo t${c.tier}"><b>${c.name}</b><span class="zr">${c.rarity}${foil&&c.tier<4?' · Foil':''}</span>
        <span class="zm">${c.sn||st.set.name} · #${c.num} · you own ${own}</span>${panels('zoom:info',c,foil)}
        <div class="zbtns">
          ${panels('zoom:buttons',c,foil)}
          ${c.imgB?html`<button class="btn" data-act="zflip" aria-pressed="false">Flip card</button>`:''}
          <button class="btn" data-act="closezoom">Close</button>
        </div>
      </div>
    </div>`;
  st.zc=c;st.zfoil=foil;st.zback=false;z.hidden=false;hydrate(z);bindTilt($('.zcard',z));
  if(c.imgB)IMG.prefetch([c.imgBL||c.imgB]);
}
function zoomBest(){
  const B=STATS.best;
  if(!B)return;
  const c=B.orig?OSET.cards.find(x=>x.k===B.k):{name:B.name,rarity:B.rarity,tier:B.t,num:'',img:B.img,imgL:B.imgL||B.img,k:B.k};
  if(!c)return;
  const z=$('#zoom');
  z.innerHTML=html`
    <div class="zwrap" role="dialog" aria-modal="true" aria-label="${c.name}">
      <div class="zcard ztilt t${c.tier}"><div class="tilt"><div class="zface">${face(c,'zoom')}${foilHTML(c,c.tier>=4,0,'zoom')}</div></div></div>
      <div class="zinfo t${c.tier}"><b>${c.name}</b><span class="zr">${c.rarity}</span><span class="zm">${B.set}</span>
        <button class="btn" data-act="closezoom">Close</button></div>
    </div>`;
  z.hidden=false;
  hydrate(z);
  bindTilt($('.zcard',z))}
async function openPicker(){
  if(GAMES[st.game].fixed)return;const g=st.game,m=$('#picker');m.hidden=false;
  m.innerHTML=html`
    <div class="pk" role="dialog" aria-modal="true" aria-label="Choose a set">
      <div class="pkh"><h2>${GAMES[g].short} sets</h2><button class="x" data-act="closepicker" aria-label="Close">×</button></div>
      <input id="pkq" type="search" placeholder="Search sets" autocomplete="off">
      <div class="pkl" id="pkl"><div class="center" style="min-height:160px"><div class="spin"></div></div></div>
    </div>`;
  $('#pkq').addEventListener('input',()=>drawPicker());
  try{const list=await getSets(g);if(st.game!==g||m.hidden)return;st.setList=list;drawPicker();$('#pkq').focus()}
  catch{
    const l=$('#pkl');
    if(l)l.innerHTML=html`
      <div class="center" style="min-height:140px"><p class="err">Couldn't load the set list.</p><button class="btn" data-act="openpicker">Retry</button></div>`
  }
}
/* one set in the picker; features add to its row ('picker:row': completion, the favorite star) */
const pickRow=s=>html`
    <div class="pkr"><button class="pki${st.set&&st.set.id===s.id?' on':''}" data-set="${s.id}">
      <span class="pkn">${s.name}</span><span class="pkm">${s.date||''} · ${s.total} cards${s.sub?' · '+s.sub:''}</span>
    </button>${panels('picker:row',s,st.game)}</div>`;
function drawPicker(){
  const l=$('#pkl');if(!l)return;const q=($('#pkq').value||'').trim().toLowerCase();
  const L=st.setList.filter(s=>!q||s.name.toLowerCase().includes(q)||String(s.sub||'').toLowerCase().includes(q)||String(s.id).toLowerCase()===q).slice(0,500);
  /* not searching: sections above the full list ('picker:top': Favorites, Recent) */
  const top=String(q?'':panels('picker:top',st.setList,st.game));
  l.innerHTML=L.length?html`${raw(top)}${top?html`<h3 class="pks">All sets</h3>`:''}${L.map(pickRow)}`
    :html`<p class="dim" style="padding:0 12px">No sets match.</p>`;
}
function ask(title,msg,ok){return new Promise(res=>{const m=$('#confirm');
  m.innerHTML=html`
    <div class="dlg" role="dialog" aria-modal="true"><h3>${title}</h3><p>${msg}</p>
      <div class="actions"><button class="btn" data-r="0">Cancel</button><button class="btn danger" data-r="1">${ok}</button></div>
    </div>`;
  m.hidden=false;
  $('[data-r="0"]',m).focus();
  m.onclick=e=>{const b=e.target.closest('[data-r]');if(b||e.target===m){m.hidden=true;m.onclick=null;res(!!(b&&b.dataset.r==='1'))}}})}
const closeAll=()=>{$('#zoom').hidden=true;$('#picker').hidden=true;const c=$('#confirm');if(!c.hidden)c.click()};
act({
  openpicker:openPicker,
  closepicker(){$('#picker').hidden=true},
  closezoom(){$('#zoom').hidden=true},
  zflip(b){
    const z=$('#zoom'),c=st.zc,img=$('.zface img.ci',z),zc=$('.zcard',z);if(!c||!c.imgB||!img||zc.classList.contains('zturn'))return;
    st.zback=!st.zback;b.setAttribute('aria-pressed',st.zback);S.init();S.flip();zc.classList.add('zturn');
    setTimeout(()=>{IMG.set(img,st.zback?(c.imgBL||c.imgB):(c.imgL||c.img));zc.classList.remove('zturn')},reduced?0:200)},
});
