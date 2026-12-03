/* ---------- image cache: each image is downloaded once, then served from this browser ---------- */
/* Hosts without CORS get a plain <img> (cached only by the browser's HTTP cache). images.ygoprodeck.com is known
   (verified live; it allows 31-day browser caching), so we skip the failing probe; others are found per session. */
const IMG={memo:new Map(),q:[],active:0,last:0,noCors:new Set(['images.ygoprodeck.com']),
  open(){
    if(this.dbp)return this.dbp;
    this.dbp=new Promise(res=>{
      try{
        const r=indexedDB.open('bps-img',1);
        r.onupgradeneeded=()=>r.result.createObjectStore('i');
        r.onsuccess=()=>res(r.result);
        r.onerror=()=>res(null)
      }catch{res(null)}
    });
    return this.dbp
  },
  async get(k){
    const db=await this.open();
    if(!db)return null;
    return new Promise(res=>{
      try{
        const t=db.transaction('i').objectStore('i').get(k);
        t.onsuccess=()=>res(t.result||null);
        t.onerror=()=>res(null)
      }catch{res(null)}
    })
  },
  async put(k,v){const db=await this.open();if(!db)return;try{db.transaction('i','readwrite').objectStore('i').put(v,k)}catch{}},
  pump(){
    while(this.active<3&&this.q.length){
      const job=this.q.shift();this.active++;
      const now=Date.now(),start=Math.max(now,this.last+110);this.last=start;
      setTimeout(()=>job().finally(()=>{this.active--;this.pump()}),start-now);
    }
  },
  enqueue(fn){return new Promise(res=>{this.q.push(()=>fn().then(res,()=>res(null)));this.pump()})},
  src(url){
    if(!url)return Promise.resolve('');
    if(this.memo.has(url))return this.memo.get(url);
    const p=(async()=>{
      const b=await this.get(url);if(b)return URL.createObjectURL(b);
      let host='';try{host=new URL(url).host}catch{}
      return this.enqueue(async()=>{
        if(this.noCors.has(host))return url;
        let r;try{r=await fetch(url,{mode:'cors',credentials:'omit'})}catch{this.noCors.add(host);return url}   /* CORS (or network) failure */
        if(!r.ok)return url;   /* a missing image doesn't mean the host lacks CORS; the <img> shows the fallback */
        try{const bl=await r.blob();this.put(url,bl);return URL.createObjectURL(bl)}catch{return url}
      });
    })();
    this.memo.set(url,p);return p;
  },
  set(img,url){img.dataset.u=url;this.src(url).then(s=>{if(img.dataset.u===url&&s)img.src=s})},
  prefetch(urls){urls.forEach(u=>this.src(u))}
};
function hydrate(root){
  $$('img[data-src]',root).forEach(img=>{
    const u=img.dataset.src;img.removeAttribute('data-src');
    const fail=()=>{
      if(img.hasAttribute('data-nofb')){
        img.remove();
        return
      }const d=document.createElement('div');
      d.className='ci fb';
      d.textContent=img.alt||'Image unavailable';
      img.replaceWith(d)
    };
    img.addEventListener('error',fail,{once:true});
    if(!u){fail();return}
    IMG.set(img,u);
  });
}

