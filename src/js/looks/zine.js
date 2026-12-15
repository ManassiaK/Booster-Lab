/* look: Cut & Paste, a photocopied zine (its style is src/css/looks/zine.css).
   The script makes the ransom-note headings: the letters of the main headings each become a cut-out of their own
   (span.zl.a0 to .a7: a typeface and a scrap of paper each; --r, --y and --s tilt, shift and size it). Which cut-out a
   letter gets depends only on the text and the letter's place, so a heading looks the same every time it is drawn.
   The heading keeps its words for screen readers (aria-label), and the letters are hidden from them. */
const ZINE_HEADS='.brand,.bt h2,.bulkhead h2,.bulkbar h2,.pkh h2,.dlg h3,.sum h3,.stats>h3';
let zineMo=null,zineRaf=0;
function zineCut(el){
  /* only a heading that is plain text (the brand also holds its logo), and only once */
  const T=[...el.childNodes].filter(n=>n.nodeType===3&&n.nodeValue.trim());
  if(T.length!==1||el.querySelector('.zine-cut')||[...el.children].some(c=>!c.classList.contains('lg')))return;
  const text=T[0].nodeValue.trim(),h=hash(text),cut=document.createElement('span');
  let i=0,last=-1;
  cut.className='zine-cut';cut.setAttribute('aria-hidden','true');
  cut.innerHTML=html`${text.split(/\s+/).map((w,wi)=>html`${wi?' ':''}<span class="zine-wd">${[...w].map(ch=>{
    let a=(h+i*7+ch.charCodeAt(0)*3)%8;
    if(a===last)a=(a+3)%8;
    last=a;
    const r=((h>>3)+i*37)%9-4,y=(i*53+h)%5-2,s=90+(i*29+h)%5*6;
    i++;
    return html`<span class="zl a${a}" style="--r:${(r*1.1).toFixed(1)}deg;--y:${(y*.03).toFixed(2)}em;--s:${s/100}">${ch}</span>`;
  })}</span>`)}`;
  el.replaceChild(cut,T[0]);
  el.setAttribute('aria-label',text);
  if(el.matches('.brand'))el.setAttribute('role','img');
}
function zineUncut(){
  $$('.zine-cut').forEach(c=>{
    const el=c.parentNode;
    el.replaceChild(document.createTextNode(c.textContent),c);
    el.removeAttribute('aria-label');
    if(el.matches('.brand'))el.removeAttribute('role');
  });
}
function zinePass(){zineRaf=0;if(lookIs('zine'))$$(ZINE_HEADS).forEach(zineCut)}
const zineAsk=()=>{if(!zineRaf)zineRaf=requestAnimationFrame(zinePass)};
on('tab:changed',()=>{if(lookIs('zine'))$$(ZINE_HEADS).forEach(zineCut)});   /* at once: the tab then scrolls to its place */
look({id:'zine',name:'Cut & Paste',bar:'#e8e3d6',
  on(){
    zineMo=new MutationObserver(zineAsk);
    for(const s of['#stage','#picker','#confirm'])zineMo.observe($(s),{childList:true,subtree:true});
    zinePass();
  },
  off(){
    if(zineMo)zineMo.disconnect();
    cancelAnimationFrame(zineRaf);
    zineMo=null;zineRaf=0;
    zineUncut();
  }});
