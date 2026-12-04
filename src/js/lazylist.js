/* ---------- lazy lists (faster big binders) ----------
   A list of LAZY.min items or more (a 400+ card Binder) is drawn in chunks: the first LAZY.chunk at once, then the next
   whenever the end of what's drawn comes within LAZY.margin of the screen (an IntersectionObserver on a sentinel).
   Images load only for the items drawn (hydrate per chunk). Shorter lists are drawn in one go, as before.
   lazyFill(el, items, one): one(item) returns the html for one item. el.dataset.drawn says how many are drawn so far. */
const LAZY={min:400,chunk:120,margin:'1200px'};
function lazyFill(el,items,one){
  if(el._lazy){el._lazy.disconnect();el._lazy=null}
  if(items.length<LAZY.min){el.innerHTML=html`${items.map(one)}`;delete el.dataset.drawn;hydrate(el);return}
  el.innerHTML='';
  const sen=document.createElement('div');sen.className='lazysen';sen.setAttribute('aria-hidden','true');el.appendChild(sen);
  let at=0;
  const io=new IntersectionObserver(es=>{if(es.some(e=>e.isIntersecting))more()},{rootMargin:LAZY.margin});
  function more(){
    if(el._lazy!==io)return;   /* redrawn meanwhile */
    const t=document.createElement('template');t.innerHTML=String(html`${items.slice(at,at+LAZY.chunk).map(one)}`);
    at=Math.min(items.length,at+LAZY.chunk);hydrate(t.content);el.insertBefore(t.content,sen);el.dataset.drawn=at;
    if(at>=items.length){io.disconnect();sen.remove();el._lazy=null;return}
    io.unobserve(sen);io.observe(sen);   /* observing again reports at once, so a sentinel still in range draws the next chunk */
  }
  el._lazy=io;more();if(el._lazy)io.observe(sen);
}
expose({LAZY,lazyFill});
