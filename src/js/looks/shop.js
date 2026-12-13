/* look: The Counter, a card shop's counter (its style is src/css/looks/shop.css).
   The Stats page is a till receipt: its header prints today's date and a ticket number (the packs opened so far).
   The text goes to the page as a CSS string (--shop-stamp, read by content: in shop.css), so nothing is added to the page. */
function shopStamp(){
  if(!lookIs('shop'))return;
  const d=new Date(),p=n=>String(n).padStart(2,'0');
  const s=`${p(d.getMonth()+1)}/${p(d.getDate())}/${d.getFullYear()} ${p(d.getHours())}:${p(d.getMinutes())}  TICKET ${String(STATS.packs||0).padStart(5,'0')}`;
  document.body.style.setProperty('--shop-stamp','"'+s+'"');
}
on('view:stats',shopStamp);
look({id:'shop',name:'The Counter',bar:'#2a1d14',
  on(){shopStamp()},
  off(){document.body.style.removeProperty('--shop-stamp')}
});
