/* ---------- the pack wrapper ---------- */
/* Crinkled-foil texture: random light and dark facets and creases, drawn once to a 150px canvas (each shape is also drawn
   at the 8 wrapped offsets so it tiles seamlessly) and reused as a data URL. No live SVG filters, so hover stays cheap. */
function crinkle(){
  if(document.documentElement.style.getPropertyValue('--crinkle'))return;let u='none';
  try{const n=150,cv=document.createElement('canvas');cv.width=cv.height=n;const x=cv.getContext('2d'),r=rng(11);
    x.fillStyle='#808080';x.fillRect(0,0,n,n);
    const wrap=f=>{for(const dx of[-n,0,n])for(const dy of[-n,0,n]){x.save();x.translate(dx,dy);f();x.restore()}};
    for(let i=0;i<90;i++){const cx=r()*n,cy=r()*n,s=6+r()*24,a=r()*6.3,lt=r()<.5,al=.04+r()*.13,p=[];
      for(let k=0;k<3+(r()*2|0);k++){const g=a+k*1.9+r()*.7,d=s*(.5+r()*.6);p.push([cx+Math.cos(g)*d,cy+Math.sin(g)*d])}
      wrap(()=>{x.fillStyle=lt?`rgba(255,255,255,${al})`:`rgba(0,0,0,${al})`;x.beginPath();p.forEach(q=>x.lineTo(q[0],q[1]));x.fill()})}
    for(let i=0;i<34;i++){const x0=r()*n,y0=r()*n,a=r()*6.3,l=10+r()*40,x1=x0+Math.cos(a)*l,y1=y0+Math.sin(a)*l;
      wrap(()=>{x.lineWidth=1;x.strokeStyle='rgba(255,255,255,.35)';x.beginPath();x.moveTo(x0,y0);x.lineTo(x1,y1);x.stroke();
        x.strokeStyle='rgba(0,0,0,.3)';x.beginPath();x.moveTo(x0+1,y0+1);x.lineTo(x1+1,y1+1);x.stroke()})}
    u=`url(${cv.toDataURL()})`}catch{}
  document.documentElement.style.setProperty('--crinkle',u);
}
/* Featured art: up to 4 cards per set (tier 5+, else 3+, else any card with art), chosen from a hash of the set id so
   they're the same every visit; st.artN moves to the next one after each opening. */
const PACKART=new WeakMap();
function packArt(set){
  if(PACKART.has(set))return PACKART.get(set);if(set.game==='chaos')return[];   /* chaos has its own wrapper art */
  const g=set.game,src=c=>g==='orig'?'':g==='pkmn'?c.img:(c.art||''),ok=c=>g==='orig'||!!src(c);
  let pool=set.cards.filter(c=>c.tier>=5&&ok(c));if(pool.length<2)pool=set.cards.filter(c=>c.tier>=3&&ok(c));if(!pool.length)pool=set.cards.filter(ok);
  const r=rng(hash(setKey(set))),out=[];pool=pool.slice();
  while(out.length<4&&pool.length)out.push(pool.splice(Math.floor(r()*pool.length),1)[0]);
  const v=out.map(c=>({c,u:src(c)}));PACKART.set(set,v);return v;
}
/* The two pieces of the wrapper: crimped teeth on the outer edges, a tear notch on the left, and one jagged tear line
   (shared, so the pieces meet; the body's copy sits a hair higher, under the strip, so no seam shows). */
function packCut(seed){
  const r=rng(seed),P=a=>`polygon(${a.map(p=>p[0].toFixed(2)+'% '+p[1].toFixed(2)+'%').join(',')})`,Y=10.4;
  const top=[],bot=[],tear=[[2.8,Y]];
  for(let i=0;i<=25;i++){top.push([i*4,i%2?0:1.4]);bot.push([100-i*4,i%2?100:98.6])}
  for(let x=2.8;x<96;){x+=1.4+r()*2.6;tear.push([Math.min(x,99),Y+(r()-.5)*1.3])}tear.push([100,Y+(r()-.5)*.6]);
  return{top:P([...top,...tear.slice().reverse(),[0,Y-1]]),body:P([[0,Y+1],...tear.map(p=>[p[0],p[1]-.35]),...bot]),
    line:tear.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' ')};
}
function wrinkles(r){
  const g=[];for(let i=0;i<7;i++){const p=4+r()*88,w=.5+r()*1.2,a=(90+(r()-.5)*26).toFixed(1);
    g.push(`linear-gradient(${a}deg,transparent ${p.toFixed(1)}%,rgba(255,255,255,.5) ${(p+w).toFixed(1)}%,rgba(0,0,0,.45) ${(p+w*2).toFixed(1)}%,transparent ${(p+w*3).toFixed(1)}%)`)}
  return g.join(',');
}
function packFace(set,f){
  const g=set.game,T=packType(set),n=packSize(T),art=f&&f.u?`<div class="art"><img alt="" data-nofb data-src="${esc(f.u)}"></div>`:'';let h='';
  if(g==='pkmn')h=`<div class="burst"></div><div class="dia"></div>${art}<i class="spk" style="left:13%;top:19%"></i><i class="spk" style="left:79%;top:16%;animation-delay:-.8s"></i><i class="spk" style="left:84%;top:52%;width:3.5cqw;animation-delay:-1.6s"></i><i class="spk" style="left:9%;top:58%;width:3.5cqw;animation-delay:-1.1s"></i><div class="pband"><div class="plogo">${set.logo?`<img alt="${esc(set.name)}" data-nofb data-src="${esc(set.logo)}">`:''}</div><div class="pname">${esc(set.name)}</div><b>${n} CARDS</b></div>`;
  else if(g==='mtg')h=`${art}<div class="vig"></div><div class="pframe"></div><div class="pmed">${set.logo?`<i class="picon" data-mask="${esc(set.logo)}"></i>`:''}</div><div class="pname">${esc(set.name)}</div>`;
  else if(g==='ygo')h=`<div class="trim"></div>${art?art:'<div class="art"></div>'}<div class="pname">${esc(set.name)}</div>${set.logo?`<div class="print"><img alt="" data-nofb data-src="${esc(set.logo)}"></div>`:''}<div class="holo2"></div>`;
  else if(g==='chaos')h=`<div class="cswirl"></div><div class="cq">?</div><div class="pname">${esc(set.name)}</div><div class="psub">${n} CARD MIXED PACK</div>`;
  else{const r=rng(hash(set.name)),c=f&&f.c;let s='<svg class="stars" viewBox="0 0 100 180" preserveAspectRatio="none" aria-hidden="true">';
    for(let i=0;i<46;i++)s+=`<circle cx="${(r()*100).toFixed(1)}" cy="${(r()*180).toFixed(1)}" r="${(.15+r()*.45).toFixed(2)}" fill="#cfeee8" opacity="${(.2+r()*.6).toFixed(2)}"/>`;
    h=`${s}</svg><div class="emb"></div><div class="sig">${oArt(c?{name:c.name,el:c.el,tier:Math.max(5,c.tier)}:{name:set.name+' pack',el:'Umbra',tier:5})}</div><div class="pname">${esc(set.name)}</div><div class="psub">${n} CARD ${T.pick?'COLLECTOR PACK':'BOOSTER'}</div>`}
  /* a picked pack type (Collector) gets a gold tag and a gold-flecked foil; the wrapper is otherwise the game's own */
  const ct=T.pick?`<div class="pcolf"></div><div class="pcol">${esc(T.name.split(' ')[0].toUpperCase())}</div>`:'';
  /* long set names ("The Lord of the Rings: Tales of Middle-earth") get a smaller type size so they fit the wrapper */
  const nl=set.name.length,nm=nl>34?' nm-xl':nl>20?' nm-l':'';
  return`<div class="pf g-${g}${nm}${T.pick?' pt-'+T.id:''}${g==='ygo'&&set.logo?' printed':''}">${h}${ct}<div class="ppil"></div><div class="pwr t"></div><div class="pwr b"></div><div class="pcr"></div><div class="pseal t"></div><div class="pseal b"></div><div class="pperf"></div><div class="pbadge">${n} CARDS</div><div class="pfine"></div><div class="pedge"></div><div class="pshine"></div><div class="pglare"></div></div>`;
}
/* One pack's markup: `main` is the clickable #pack on the pack screen; Open 10's packs are plain copies. Each seed gives
   its own tear line and wrinkles. */
function packHTML(set,f,seed,main){
  const g=set.game,cut=packCut(seed),r=rng(seed+3),face=packFace(set,f);crinkle();
  return`<div class="packbox" style="--wt:${wrinkles(r)};--wb:${wrinkles(r)}"><div class="pack g-${g}"${main?` id="pack" tabindex="0" role="button" aria-label="Tear open a ${esc(set.name)} ${esc(packType(set).name)}"`:''}><div class="ptilt"><div class="pbase"><div class="pinside"></div><div class="pcard"><div class="back"></div></div><div class="pcard"><div class="back"></div></div><div class="pcard"><div class="back"></div></div><div class="pbody" style="clip-path:${cut.body}">${face}</div></div><div class="ptop" style="clip-path:${cut.top}">${face}</div><svg class="prip" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polyline points="${cut.line}"/></svg></div></div><div class="pshadow"></div></div>`;
}
function hydratePack(root){
  /* if the printed Yu-Gi-Oh! pack front fails, fall back to the framed art and name (this listener goes on before hydrate's, which takes the img out) */
  $$('.print img',root).forEach(i=>i.addEventListener('error',()=>{const p=i.closest('.pf');if(p)p.classList.remove('printed')},{once:true}));
  $$('[data-mask]',root).forEach(el=>IMG.src(el.dataset.mask).then(s=>{if(s&&el.isConnected){el.style.setProperty('--m',`url("${s}")`);el.classList.add('on')}}));
  hydrate(root);
}
const featured=(set,n)=>{const a=packArt(set);return a.length?a[n%a.length]:null};
function renderPack(){
  const set=st.set;
  stage.innerHTML=`<div class="packwrap">${packHTML(set,featured(set,st.artN),hash(setKey(set))+st.packId,true)}<p class="hint">Click the pack to tear it open</p>${rarityNotice(set)}${walletHTML()}<div class="actions"><button class="btn primary" data-act="open"${affords(1)?'':' disabled'}>Open pack</button><button class="btn" data-act="open10"${affords(10)?'':' disabled'}>Open 10</button></div>${set.game==='chaos'?chaosInfo(set):typesHTML(set)}${chaseHTML(set)}</div>`;
  hydratePack(stage);bindPackTilt($('#pack'));
}
/* Pack hover: lift plus a tilt toward the cursor (max 11°, 4° with reduced motion). Each frame eases toward the target
   (current += (target - current) * k), so entering and leaving rapidly can never snap; on leave it settles in ~300 ms.
   The vars go on .packbox so the contact shadow can follow the lift too. */
function bindPackTilt(el){
  if(!el)return;const box=el.parentNode,max=reduced?4:11,rest={rx:0,ry:0,lift:0,lx:50,ly:30},tg={...rest},cur={...rest};let raf=0,last=0;
  const step=now=>{raf=0;if(!el.isConnected||el.classList.contains('torn'))return;
    const k=1-Math.pow(1-.16,Math.min(4,(now-(last||now-16.7))/16.7));last=now;let moving=false;
    for(const p in tg){cur[p]+=(tg[p]-cur[p])*k;if(Math.abs(tg[p]-cur[p])>.02)moving=true;else cur[p]=tg[p]}
    const s=box.style;s.setProperty('--rx',cur.rx.toFixed(2)+'deg');s.setProperty('--ry',cur.ry.toFixed(2)+'deg');s.setProperty('--lift',cur.lift.toFixed(3));s.setProperty('--lx',cur.lx.toFixed(1)+'%');s.setProperty('--ly',cur.ly.toFixed(1)+'%');
    if(moving)raf=requestAnimationFrame(step);else last=0};
  const kick=()=>{if(!raf)raf=requestAnimationFrame(step)};
  el.addEventListener('pointermove',e=>{if(e.pointerType==='touch')return;
    const r=el.getBoundingClientRect(),x=Math.min(1,Math.max(0,(e.clientX-r.left)/r.width)),y=Math.min(1,Math.max(0,(e.clientY-r.top)/r.height));
    Object.assign(tg,{rx:(.5-y)*2*max,ry:(x-.5)*2*max,lift:1,lx:x*100,ly:y*100});kick()});
  el.addEventListener('pointerleave',()=>{Object.assign(tg,rest);kick()});
}
/* Pack type: a switch when the set offers more than one (Collector packs), with each type's price; a line naming the
   automatic layout when there's something to say (a Pokémon era, a Yu-Gi-Oh! premium set). */
function typesHTML(set){
  const L=packTypes(set),T=packType(set),sk=setKey(set),n=packSize(T);
  const sw=L.length>1?`<div class="seg ptypes" role="group" aria-label="Pack type">${L.map(t=>`<button class="${t===T?'on':''}" data-act="ptype" data-val="${esc(t.id)}" aria-pressed="${t===T}">${esc(t.name)}<span>${money(priceC(set.game,sk,t))}</span></button>`).join('')}</div>`:'';
  return sw||T.era?`${sw}<p class="small dim ptinfo">${T.era?esc(T.era)+' pack · ':''}${n} cards per pack</p>`:'';
}
