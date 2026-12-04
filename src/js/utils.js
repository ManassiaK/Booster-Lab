/* ---------- utilities ---------- */
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const hash=s=>{let h=2166136261;for(const ch of String(s)){h^=ch.charCodeAt(0);h=Math.imul(h,16777619)}return h>>>0};
const rng=seed=>()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const natcmp=(a,b)=>String(a).localeCompare(String(b),undefined,{numeric:true});
const localDate=d=>{if(!d&&DEV.date)return DEV.date;d=d||new Date();   /* today, or the given Date; DEV: dev.js */
  return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
let reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;   /* Settings can override it (a11y.js, applyMotion) */
/* Safe HTML templates. html`<b>${name}</b>` escapes every value; html`` results and raw(s) are markup already and go in
   as they are, so templates nest. Arrays are joined; null, undefined and false print nothing. Templates can spread over
   several lines: a line break (with the spaces around it) between two tags, or between a tag and a ${value}, disappears;
   anywhere else (in text, between attributes) it becomes one space, as HTML would show it. A result is an object: test
   for "nothing" with '' (cond?html`…`:''), since an empty result is still truthy. */
class Raw{constructor(s){this.s=s}toString(){return this.s}}
const raw=s=>s instanceof Raw?s:new Raw(s==null||s===false?'':String(s));
const hv=v=>v==null||v===false?'':v instanceof Raw?v.s:Array.isArray(v)?v.map(hv).join(''):esc(v);
const hws=p=>p.replace(/\s*\n\s*/g,(m,o)=>{const b=p[o-1],n=p[o+m.length];return(b===undefined||b==='>')&&(n===undefined||n==='<')?'':' '});
const html=(parts,...vals)=>new Raw(parts.reduce((a,p,i)=>a+hws(p)+(i<vals.length?hv(vals[i]):''),''));

