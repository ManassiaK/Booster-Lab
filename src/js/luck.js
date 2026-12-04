/* ---------- luck meter (Stats) ----------
   How your Epic-or-better pulls compare with chance, as a percentile: "luckier than 78% of openers". The number of
   hits in N packs is close to normal (every slot rolls on its own), so the percentile is Φ((hits − mean) / sd), from
   the exact mean and variance of each pack type, god packs included.
   - This set: every pack opened here, from its rarity counts and the pack types opened (like expectedMix).
   - Overall: packs counted since the luck meter arrived (ss.luck = {n, mu, v, h} per set, added on 'pack:recorded'),
     so Reset this set takes its packs out too. */
const HIT=4;   /* Epic or better */
/* mean and variance of the hits in one pack of this type */
function hitStats(set,type){
  const by=byTier(set),g=canGod(set,type)?GOD:0,n=packSize(type);let mu=0,v=0;
  for(const s of type.slots){
    const d=slotDist(s.w,by);let p=0;
    for(const t in d)if(+t>=HIT)p+=d[t];
    mu+=s.n*p;
    v+=s.n*p*(1-p)
  }
  if(!g)return{mu,v};
  const m=(1-g)*mu+g*n,e2=(1-g)*(v+mu*mu)+g*n*n;   /* a god pack is all hits */
  return{mu:m,v:e2-m*m};
}
/* the standard normal CDF (Abramowitz and Stegun 7.1.26, error < 1.5e-7) */
function normCdf(z){
  const t=1/(1+.3275911*Math.abs(z)/Math.SQRT2),
    y=1-t*(.254829592+t*(-.284496736+t*(1.421413741+t*(-1.453152027+t*1.061405429))))*Math.exp(-z*z/2);
  return z<0?(1-y)/2:(1+y)/2;
}
/* every pack opened in this set: {n, mu, v, h} */
function setLuck(set,ss){
  const L=packTypes(set),pt=ss.pt||{},n=ss.packs||0;let rest=n,mu=0,v=0;
  const addT=(t,k)=>{if(!k)return;const s=hitStats(set,t);mu+=k*s.mu;v+=k*s.v};
  for(const t of L.slice(1)){const k=Math.min(rest,pt[t.id]||0);rest-=k;addT(t,k)}
  addT(L[0],rest);
  return{n,mu,v,h:[4,5,6].reduce((a,t)=>a+((ss.tiers||{})[t]||0),0)};
}
/* percentile 1-99, or null with too few packs to say (a pack of only hits never varies: always the 50th) */
const luckPct=L=>L.n<5?null:L.v>0?Math.min(99,Math.max(1,Math.round(normCdf((L.h-L.mu)/Math.sqrt(L.v))*100))):50;
function luckTile(label,L,since){
  const p=luckPct(L);
  if(p==null)return html`<div class="mi"><span>${label}</span><b>–</b><em>open ${Math.max(1,5-L.n)} more to see</em></div>`;
  return html`
    <div class="mi luckmi"><span>${label}</span><b>${p}%</b>
      <div class="lbar" role="img" aria-label="${p}th percentile"><i style="left:${p}%"></i></div>
      <em>luckier than ${p<50?'only ':''}${p}% of openers · ${L.h} Epic+ vs ${L.mu.toFixed(1)} expected in ${L.n} packs${since}</em></div>`;
}
function luckHTML(set,ss){
  const all=overallLuck();
  const since=all.n&&all.n<STATS.packs?' (since the luck meter arrived)':'';
  return html`
    <div class="money luck" id="luck"><div class="mtop"><div><b>Luck meter</b></div></div>
      <div class="mgrid">${luckTile('In '+set.name,setLuck(set,ss))}${luckTile('Overall',all,since)}</div>
    </div>`;
}
panel('stats',{order:35,html:({set,ss})=>luckHTML(set,ss)});
on('pack:recorded',(E,{set,ss,type})=>{
  const s=hitStats(set,type),L=ss.luck||(ss.luck={n:0,mu:0,v:0,h:0});
  L.n++;L.mu+=s.mu;L.v+=s.v;L.h+=E.filter(e=>e.t>=HIT).length;
});
expose({hitStats,normCdf,setLuck,luckPct});
/* overall luck, as the meter shows it */
function overallLuck(){const all={n:0,mu:0,v:0,h:0};for(const s of Object.values(STATS.sets))if(s.luck)for(const k in all)all[k]+=s.luck[k]||0;return all}
achievement({g:'Fun',id:'lucky',icon:'🍀',name:'Born lucky',desc:'Be luckier than 90% of openers over 50+ packs.',
  test:()=>{const L=overallLuck();return L.n>=50&&luckPct(L)>=90}});
achievement({g:'Fun',id:'unlucky',icon:'🌧️',name:'Character building',desc:'Be unluckier than 90% of openers over 50+ packs.',
  test:()=>{const L=overallLuck();return L.n>=50&&luckPct(L)<=10}});
