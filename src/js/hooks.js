/* ---------- hooks: how features plug in ----------
   A feature lives in its own file and connects through these, instead of edits to the core flows:
   - on(name, fn) subscribes to an event; emit(name, ...args) calls the subscribers in the order they subscribed, which
     is the build order (build.py). allowed(name, ...args) asks them all: false if any of them returns false (a veto).
   - act({name(button, event){…}}) adds button actions: a click on data-act="name" calls it.
   - onInput(selector, fn, live) runs fn(input) when a matching input changes; with live, on every keystroke instead.
   - panel(where, {order, html(...args)}) adds a block to a screen, and panels(where, ...args) draws them, by order.
   - shortcut(key, label, run) adds a keyboard shortcut (one key, lower case); run() returns false when it doesn't apply.
   - achievement({id, g, icon, name, desc, test(X)}) adds a badge; achievements.js checks it and lists it.
   - look({id, name, bar, on(), off()}) adds a look: the whole interface in another style (looks.js).
   The events, the panel slots and their arguments are listed in DEV-GUIDE section 4. */
const HOOKS={};
const on=(name,fn)=>{(HOOKS[name]||(HOOKS[name]=[])).push(fn)};
const emit=(name,...a)=>{for(const f of HOOKS[name]||[])f(...a)};
const allowed=(name,...a)=>(HOOKS[name]||[]).every(f=>f(...a)!==false);
const ACT={};
const act=o=>Object.assign(ACT,o);
const INPUTS=[];
const onInput=(sel,fn,live)=>INPUTS.push([sel,fn,!!live]);
const PANELS={};
const panel=(where,p)=>{const L=PANELS[where]||(PANELS[where]=[]);L.push(p);L.sort((a,b)=>a.order-b.order)};
const panels=(where,...a)=>html`${(PANELS[where]||[]).map(p=>p.html(...a))}`;
const KEYS=[];
const shortcut=(key,label,run)=>KEYS.push({key,label,run});   /* run by shortcuts.js, which also lists them (?) */
const ACHS=[];
const achievement=a=>ACHS.push(a);   /* checked and shown by achievements.js */
const LOOKS=[];
const look=l=>LOOKS.push(l);   /* applied and listed by looks.js */
/* Test hook: a feature adds its own functions to window.__bps with expose({name}) (events.js builds __bps) */
const TEST={};
const expose=o=>Object.assign(TEST,o);
