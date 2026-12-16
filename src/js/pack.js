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
  if(PACKART.has(set))return PACKART.get(set);
  const G=GAMES[set.game],src=G.art,ok=c=>G.artAny||!!src(c);if(!src)return[];   /* no art(): the wrapper has its own design */
  let pool=set.cards.filter(c=>c.tier>=5&&ok(c));if(pool.length<2)pool=set.cards.filter(c=>c.tier>=3&&ok(c));if(!pool.length)pool=set.cards.filter(ok);
  const r=rng(hash(setKey(set))),out=[];pool=pool.slice();
  while(out.length<4&&pool.length)out.push(pool.splice(Math.floor(r()*pool.length),1)[0]);
  const v=out.map(c=>({c,u:src(c)}));PACKART.set(set,v);return v;
}
/* The two pieces of the wrapper: crimped teeth on the outer edges (a game with `flat` has
   straight-cut crimps instead), a tear notch on the left, and one jagged tear line
   (shared, so the pieces meet; the body's copy sits a hair higher, under the strip, so no seam shows).
   off(x): how far the line strays from packCut.Y at x, when a finger cut it (swipetear.js). pts: the line's points. */
function packCut(seed,flat,off=()=>0){
  const r=rng(seed),P=packCut.poly,Y=packCut.Y;
  const top=[],bot=[],tear=[[2.8,Y]];
  for(let i=0;i<=25;i++){top.push([i*4,i%2?0:1.4]);bot.push([100-i*4,i%2?100:98.6])}
  for(let x=2.8;x<96;){x+=1.4+r()*2.6;tear.push([Math.min(x,99),Y+(r()-.5)*1.3])}tear.push([100,Y+(r()-.5)*.6]);
  for(const p of tear)p[1]+=off(p[0]);
  const y0=Y+off(0);
  if(flat){   /* a modern pack: straight-cut crimps a little wider than the body, which pinches in under them */
    const C=6.6,S=8.6,I=1.3,T=tear.map(p=>[Math.min(p[0],100-I),p[1]]),lo=y=>Math.min(S,y-.4);
    return{pts:T,top:P([[0,0],[100,0],[100,C],[100-I,lo(Y+off(100))],...T.slice().reverse(),[I,y0-1],[I,lo(y0-1)],[0,C]]),
      body:P([[I,y0+1],...T.map(p=>[p[0],p[1]-.35]),[100-I,100-S],[100,100-C],[100,100],[0,100],[0,100-C],[I,100-S]]),
      line:T.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' ')};
  }
  return{pts:tear,top:P([...top,...tear.slice().reverse(),[0,y0-1]]),body:P([[0,y0+1],...tear.map(p=>[p[0],p[1]-.35]),...bot]),
    line:tear.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join(' ')};
}
packCut.Y=10.4;   /* where the line runs, in % of the pack's height */
packCut.poly=a=>`polygon(${a.map(p=>p[0].toFixed(2)+'% '+p[1].toFixed(2)+'%').join(',')})`;
/* A game's own logo on its wrapper (owner, 2026-12-04: "Remove the no logos rule, add logos to the packs"): the
   descriptor's `brand` is an image address, loaded at runtime like the card backs and never embedded in this file.
   If it can't load the image is dropped (data-nofb) and the wrapper just has no logo. */
function brandImg(g){const u=GAMES[g].brand;return u?html`<img alt="" data-nofb data-src="${u}">`:''}
/* A set's real pack photo (owner, 2026-12-04: "directly use 1 to 1 the same pack art an irl pack uses for each set"):
   TCGplayer's product image, tightly cropped to the pack, printed over the drawn wrapper. PACKIMG (games/packimg.js,
   rebuilt by `py packart.py`) has the product number per set; a picked pack type (Collector) uses its own photo or none.
   No number, or the photo can't load (offline): the drawn wrapper shows instead. Never embedded in this file. */
const PACKCDN='https://tcgplayer-cdn.tcgplayer.com/product/';
function packImg(set,T){
  const G=GAMES[set.game];let v=(PACKIMG[set.game]||{})[set.id];
  if(G.photo2)v=Array.isArray(v)?v[T.pick?1:0]:0;else if(T.pick)v=0;   /* photo2: [the first pack type, the picked one] */
  if(!v)return'';
  const[id,l,t,r,b]=[].concat(v),u=PACKCDN+id+'_in_1000x1000.jpg';
  if(l==null)return html`<img alt="" data-nofb data-src="${u}">`;
  /* a photo with a margin: enlarged and shifted so the pack's own box fills the wrapper */
  const w=r-l,h=b-t,pc=n=>n.toFixed(1)+'%';
  return html`<img alt="" class="crop" style="width:${pc(1e4/w)};height:${pc(1e4/h)};left:${pc(-100*l/w)};top:${pc(-100*t/h)}"
    data-nofb data-src="${u}">`;
}
function wrinkles(r){
  const g=[];for(let i=0;i<7;i++){const p=4+r()*88,w=.5+r()*1.2,a=(90+(r()-.5)*26).toFixed(1);
    const at=k=>(p+w*k).toFixed(1)+'%';
    g.push(`linear-gradient(${a}deg,transparent ${at(0)},rgba(255,255,255,.5) ${at(1)},rgba(0,0,0,.45) ${at(2)},transparent ${at(3)})`)}
  return g.join(',');
}
function packFace(set,f){
  const g=set.game,G=GAMES[g],T=packType(set),n=packSize(T),art=f&&f.u?html`<div class="art"><img alt="" data-nofb data-src="${f.u}"></div>`:'';
  const h=G.wrapper(set,f,art,T,n),ph=packImg(set,T);   /* the game's own front; the real pack's photo over it */
  /* a picked pack type (Collector) gets a gold tag and a gold-flecked foil; the wrapper is otherwise the game's own */
  const ct=T.pick?html`<div class="pcolf"></div><div class="pcol">${T.name.split(' ')[0].toUpperCase()}</div>`:'';
  /* long set names ("The Lord of the Rings: Tales of Middle-earth") get a smaller type size so they fit the wrapper */
  const nl=set.name.length,nm=nl>34?' nm-xl':nl>20?' nm-l':'';
  return html`
    <div class="pf g-${g}${G.flat?' flat':''}${nm}${T.pick?' pt-'+T.id:''}${G.packClass?G.packClass(set):''}">${h}${ct}
      <div class="pphoto">${ph}</div>
      <div class="ppil"></div><div class="pwr t"></div><div class="pwr b"></div><div class="pcr"></div>
      <div class="pseal t"></div><div class="pseal b"></div><div class="pperf"></div><div class="pbadge">${n} CARDS</div>
      <div class="pfine"></div><div class="pedge"></div><div class="pshine"></div><div class="pglare"></div>
    </div>`;
}
/* One pack's markup: `main` is the clickable #pack on the pack screen; Open 10's packs are plain copies. Each seed gives
   its own tear line and wrinkles. */
function packHTML(set,f,seed,main){
  const g=set.game,cut=packCut(seed,GAMES[g].flat),r=rng(seed+3),face=packFace(set,f);crinkle();
  const wt=wrinkles(r),wb=wrinkles(r),card=html`<div class="pcard"><div class="back"></div></div>`;
  return html`
    <div class="packbox" data-seed="${seed}" data-flat="${GAMES[g].flat?1:''}" style="--wt:${wt};--wb:${wb}">
      <div class="pack g-${g}"${main?html` id="pack" tabindex="0" role="button" aria-label="Tear open a ${set.name} ${packType(set).name}"`:''}>
        <div class="ptilt">
          <div class="pbase"><div class="pinside"></div>${card}${card}${card}<div class="pbody" style="clip-path:${cut.body}">${face}</div></div>
          <div class="ptop" style="clip-path:${cut.top}">${face}</div>
          <svg class="prip" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polyline points="${cut.line}"/></svg>
        </div>
      </div>
      <div class="pshadow"></div>
    </div>`;
}
function hydratePack(root){
  /* if the printed Yu-Gi-Oh! pack front fails, fall back to the framed art and name (this listener goes on before hydrate's, which takes the img out) */
  $$('.print img',root).forEach(i=>i.addEventListener('error',()=>{const p=i.closest('.pf');if(p)p.classList.remove('printed')},{once:true}));
  $$('[data-mask]',root).forEach(el=>IMG.src(el.dataset.mask).then(s=>{
    if(s&&el.isConnected){
      el.style.setProperty('--m',`url("${s}")`);
      el.classList.add('on')
    }
  }));
  hydrate(root);
}
const featured=(set,n)=>{const a=packArt(set);return a.length?a[n%a.length]:null};
function renderPack(){
  const set=st.set;
  stage.innerHTML=html`
    <div class="packwrap">${packHTML(set,featured(set,st.artN),hash(setKey(set))+st.packId,true)}
      <p class="hint"><span><span class="tm">Drag</span><span class="tt">Swipe</span> across the top to tear it open</span></p>${panels('pack:above',set)}
      <div class="actions">
        <button class="btn primary" data-act="open"${allowed('pack:canAfford',1)?'':raw(' disabled')}>Open pack</button>
        <button class="btn" data-act="open10"${allowed('pack:canAfford',10)?'':raw(' disabled')}>Open 10</button>${panels('pack:actions',set)}
      </div>
      ${panels('pack:below',set)}
    </div>`;
  hydratePack(stage);bindPackTilt($('#pack'));emit('pack:drawn',$('#pack'));
}
/* the next pack drops onto the table (Open another, a newly picked set); opening it at once cuts that short */
function dropPack(){
  const p=$('#pack');if(!p||reduced)return;
  p._drop=p.animate([{translate:'0 -90px',rotate:'-3deg',opacity:0},{translate:'0 7px',rotate:'.6deg',opacity:1,offset:.62},
    {translate:'0 -2px',offset:.82},{translate:'0 0'}],{duration:430,easing:'ease-out'});
}
/* Pack hover: lift plus a tilt toward the cursor (max 11°, 4° with reduced motion). Each frame eases toward the target
   (current += (target - current) * k), so entering and leaving rapidly can never snap; on leave it settles in ~300 ms.
   The vars go on .packbox so the contact shadow can follow the lift too. */
/* The pack reacts in a margin around it too (PACKPAD px; pack.css #pack::before makes the area), and the tilt grows
   across the whole area, so it can be pushed around from outside its edge (owner, 2026-12-05: a bigger "hitbox"). */
const PACKPAD={x:56,y:34};
function bindPackTilt(el){
  if(!el)return;const box=el.parentNode,max=reduced?4:11,rest={rx:0,ry:0,lift:0,lx:50,ly:30},tg={...rest},cur={...rest};let raf=0,last=0;
  const step=now=>{raf=0;if(!el.isConnected||el.classList.contains('torn'))return;
    const k=1-Math.pow(1-.16,Math.min(4,(now-(last||now-16.7))/16.7));last=now;let moving=false;
    for(const p in tg){cur[p]+=(tg[p]-cur[p])*k;if(Math.abs(tg[p]-cur[p])>.02)moving=true;else cur[p]=tg[p]}
    const s=box.style;
    s.setProperty('--rx',cur.rx.toFixed(2)+'deg');
    s.setProperty('--ry',cur.ry.toFixed(2)+'deg');
    s.setProperty('--lift',cur.lift.toFixed(3));
    s.setProperty('--lx',cur.lx.toFixed(1)+'%');
    s.setProperty('--ly',cur.ly.toFixed(1)+'%');
    if(moving)raf=requestAnimationFrame(step);else last=0};
  const kick=()=>{if(!raf)raf=requestAnimationFrame(step)};
  el.addEventListener('pointermove',e=>{if(e.pointerType==='touch')return;
    const r=el.getBoundingClientRect(),c=v=>Math.min(1,Math.max(0,v)),x=c((e.clientX-r.left)/r.width),y=c((e.clientY-r.top)/r.height);
    const px=c((e.clientX-r.left+PACKPAD.x)/(r.width+2*PACKPAD.x)),py=c((e.clientY-r.top+PACKPAD.y)/(r.height+2*PACKPAD.y));
    const held=el.classList.contains('tearing')?0:1;   /* it lies flat while a finger cuts it */
    Object.assign(tg,{rx:(.5-py)*2*max*held,ry:(px-.5)*2*max*held,lift:1,lx:x*100,ly:y*100});kick()});
  el.addEventListener('pointerleave',()=>{Object.assign(tg,rest);kick()});
}
/* Pack type: a switch when the set offers more than one (Collector packs), with each type's price; a line naming the
   automatic layout when there's something to say (a Pokémon era, a Yu-Gi-Oh! premium set). */
function typesHTML(set){
  const L=packTypes(set),T=packType(set),sk=setKey(set),n=packSize(T);
  const sw=L.length>1?html`
    <div class="seg ptypes" role="group" aria-label="Pack type">${L.map(t=>html`
      <button class="${t===T?'on':''}" data-act="ptype" data-val="${t.id}" aria-pressed="${t===T}">
        ${t.name}<span>${money(priceC(set.game,sk,t))}</span></button>`)}
    </div>`:'';
  return sw||T.era?html`${sw}<p class="small dim ptinfo">${T.era?T.era+' pack · ':''}${n} cards per pack</p>`:'';
}
act({
  ptype(b){if(st.busy||!st.set)return;setPref('ptype',Object.assign({},prefs.ptype,{[st.game]:b.dataset.val}))},
});
panel('pack:below',{order:10,html:typesHTML});
/* prefs.ptype: {game: picked pack type id}; a type no longer offered (Noctara's Collector pack) is dropped */
savedPref('ptype',p=>{if(!isObj(p))return;for(const g in p)if(!(TPL[g]&&picks(g).some(t=>t.id===p[g])))delete p[g];return p});
/* O opens a pack; on the cards screen it goes straight on to the next one */
shortcut('o','Open a pack (or the next one)',()=>pressAct('open')||(pressAct('another')&&(pressAct('open'),true)));
shortcut('t','Open 10',()=>pressAct('open10'));
