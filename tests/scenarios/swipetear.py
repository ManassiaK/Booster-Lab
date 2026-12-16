"""Swipe to tear (swipetear.js): the cut follows the finger, opens past the mark, closes again before it; taps, keys and
scrolling still work; nothing stays on screen whatever interrupts it."""
from helpers import Ctx, LS, PHONE, check, game, reveal_all, text

SERIAL = {'swipe_tear'}   # its timing checks run alone

PACKS = '(JSON.parse(localStorage.getItem("bps.stats") || "{}").packs || 0)'
STATE = f'''(() => {{ const B = window.__bps, p = document.querySelector('#pack');
  return {{mode: B.TR.mode, h: B.TR.h || 0, packs: {PACKS}, trace: document.querySelectorAll('#trace').length, pack: !!p,
    cls: p ? p.className : '', lift: document.querySelectorAll('.plift').length, busy: !!B.st.busy, slots: document.querySelectorAll('.slot').length}} }})()'''
# writes down the phases the pack goes through: 'drop' is only reached when nothing skipped the tear
PHASES = '''() => { const p = document.querySelector('#pack'); window.__ph = [];
  new MutationObserver(() => { for (const c of ['pinch', 'rip', 'burst', 'peek', 'drop']) if (p.classList.contains(c) && !window.__ph.includes(c)) window.__ph.push(c) })
    .observe(p, {attributes: true}) }'''
# a quick flick over the first half, timed inside the page so a busy test machine can't slow it down
FLICK = '''async () => { const g = document.querySelector('.pgrab'), r = document.querySelector('#pack .ptilt').getBoundingClientRect();
  const ev = (n, f, el) => el.dispatchEvent(new PointerEvent(n, {bubbles: true, cancelable: true, pointerId: 77, pointerType: 'touch', isPrimary: true,
    buttons: n === 'pointerup' ? 0 : 1, clientX: r.left + r.width * f, clientY: r.top + r.height * .11}));
  ev('pointerdown', .02, g); for (let t = performance.now(), k = 1; k <= 5;) if (performance.now() - t > k * 12) ev('pointermove', .02 + .09 * k++, document);
  ev('pointerup', .47, document) }'''
CLIPS = '["ptop","pbody"].map(c => document.querySelector("#pack ." + c).style.clipPath).join("|")'


class Swipe:
    """Drags across the top of the pack; f is a share of its width, dy px up or down along the way."""
    def __init__(self, x): self.x, self.p = x, x.p
    async def ready(self):
        await self.p.wait_for_selector('#pack'); await self.p.wait_for_timeout(500)
        self.b = await self.p.locator('#pack .ptilt').bounding_box(); return self
    def at(self, f, y=.11, dy=0): return self.b['x'] + self.b['width'] * f, self.b['y'] + self.b['height'] * y + dy
    async def drag(self, a, b, dy=0, y=.11, steps=20, ms=12, hold=150, up=True):
        m = self.p.mouse
        await m.move(*self.at(a, y)); await m.down()
        for i in range(1, steps + 1):
            await m.move(*self.at(a + (b - a) * i / steps, y, dy * i / steps)); await self.p.wait_for_timeout(ms)
        if hold: await self.p.wait_for_timeout(hold)
        if up: await m.up()


async def u_cut_line(p):
    """The cut: both pieces share it, a finger's path bends it, and without one it is the line it always was."""
    r = await p.evaluate('''() => { const C = window.__bps.packCut, out = []; for (const flat of [false, true]) {
        const a = C(7, flat), b = C(7, flat, () => 0), c = C(7, flat, x => x * .04);
        out.push({same: a.top === b.top && a.body === b.body && a.line === b.line, n: a.pts.length === c.pts.length,
          bent: a.pts.every((q, i) => Math.abs(c.pts[i][1] - q[1] - q[0] * .04) < .06), y: a.pts.every(q => Math.abs(q[1] - C.Y) < 1)}) }
        return out }''')
    check(all(all(v.values()) for v in r), r)


async def s_swipe_tear(b):
    """Desktop: the line is there; the cut stays under the pointer and nothing opens until it's let go; then the burst,
    the cards, one pack counted, and no click left over to zoom or skip."""
    async with Ctx(b) as x:
        await x.go(); p = x.p; s = await Swipe(x).ready()
        check('across the top' in await text(p, '.packwrap > .hint') and await p.locator('#pack .pguide').count() == 1, 'the line and the words')
        check(await p.locator('.pguide').count() == 1, 'only on the pack itself')
        whole = await p.evaluate(CLIPS)
        await s.drag(.02, .5, dy=-12, up=False)
        a = await p.evaluate(STATE); box = await p.locator('#trace polyline').first.bounding_box()
        check(a['mode'] == 'drag' and abs(a['h'] - 50) < 4 and a['trace'] == 1 and a['lift'] == 1 and a['packs'] == 0, a)
        check(abs(box['x'] + box['width'] - s.at(.5)[0]) < 16 and abs(box['x'] - s.at(0)[0]) < 16, ('the trail runs from the edge to the pointer', box))
        check(await p.evaluate(CLIPS) != whole, 'the pack is cut')
        await x.shot('01f_swipe_half', el='.packbox')
        await p.mouse.move(*s.at(.3)); await p.wait_for_timeout(120)
        check(abs((await p.evaluate(STATE))['h'] - 50) < 4, 'going back does not close the cut')
        await p.evaluate(PHASES)
        await p.mouse.move(*s.at(.88, dy=-12), steps=6); await p.wait_for_timeout(150)
        check((await p.evaluate(STATE))['packs'] == 0, 'still closed while held')
        await p.evaluate('window.__t = 0; const t0 = performance.now(); (function f() { if (document.querySelector(".slot")) window.__t = performance.now() - t0; else requestAnimationFrame(f) })()')
        await p.mouse.up(); await p.wait_for_selector('.slot', timeout=4000)
        t, ph = await p.evaluate('[window.__t, window.__ph]'); print('release to cards:', round(t), 'ms', ph)
        check(ph == ['burst', 'peek', 'drop'] and t > 950, ('the burst plays to its end', t, ph))
        await p.wait_for_timeout(300); a = await p.evaluate(STATE)
        check(a['packs'] == 1 and a['slots'] == 8 and a['trace'] == 0 and await p.locator('#zoom').is_hidden(), a)
        # the next pack is whole, and a second click on a pack that is tearing shows the cards at once
        await reveal_all(p); await p.click('[data-act=another]'); s = await s.ready()
        check(await p.evaluate(CLIPS) and (await p.evaluate(STATE))['cls'].split() == ['pack', 'g-orig'], 'a fresh one')
        await s.drag(.98, .05, steps=12, up=False, hold=200); check(await p.evaluate('window.__bps.TR.dir') == -1, 'right to left works too')
        await p.mouse.up(); await p.wait_for_timeout(150); await p.mouse.click(*s.at(.5, .6))
        await p.wait_for_selector('.slot', timeout=700); check(await p.locator('#trace').count() == 0, 'skipped: the light is gone')
        return x.errors


async def s_swipe_not_yet(b):
    """Let go too soon and the strip closes; a tap, a key, a swipe too low or an empty wallet each do their own thing."""
    async with Ctx(b) as x:
        await x.go(); p = x.p; s = await Swipe(x).ready(); whole = await p.evaluate(CLIPS)
        await s.drag(.02, .4); await p.wait_for_timeout(700); a = await p.evaluate(STATE)
        check(a['mode'] == '' and a['packs'] == 0 and a['trace'] == 0 and a['lift'] == 0 and not a['busy'] and 'tearing' not in a['cls'], a)
        check(await p.evaluate(CLIPS) == whole and await p.evaluate('document.querySelector("#pack .ptop > .pf").style.clipPath') == '', 'whole again')
        await s.drag(.6, .88); await p.wait_for_timeout(600); check((await p.evaluate(STATE))['packs'] == 0, 'a short stroke at the far end is not a swipe')
        await s.drag(.2, .7, y=.6); await p.wait_for_timeout(100); a = await p.evaluate(STATE)
        check(a['packs'] == 0 and 'nudge' in a['cls'], ('too low: the line lights up instead', a))
        # a quick flick is enough; the pointer only gets halfway
        await p.evaluate(FLICK); await p.wait_for_selector('.slot', timeout=4000)
        check((await p.evaluate(STATE))['packs'] == 1, 'the flick'); await reveal_all(p)
        # past the far edge it opens by itself, and letting go afterwards does not skip the tear
        await p.click('[data-act=another]'); s = await s.ready(); await p.evaluate(PHASES); await s.drag(.02, 1.15, up=False, hold=120)
        check((await p.evaluate(STATE))['packs'] == 2, 'cut through'); await p.mouse.up(); await p.wait_for_selector('.slot', timeout=4000)
        check('drop' in await p.evaluate('window.__ph'), 'letting go is not a second click'); await reveal_all(p)
        # a hand that shakes while clicking still clicks
        await p.click('[data-act=another]'); s = await s.ready(); await s.drag(.4, .45, steps=3, hold=30)
        check((await p.evaluate(STATE))['cls'].find('torn') > 0, 'a shaky click opens it'); await p.wait_for_selector('.slot', timeout=4000); await reveal_all(p)
        # the keyboard, mid-swipe
        await p.click('[data-act=another]'); s = await s.ready(); await s.drag(.02, .4, up=False); await p.keyboard.press('o'); await p.mouse.up()
        check((await p.evaluate(STATE))['lift'] == 0, 'the key takes over'); await p.wait_for_selector('.slot', timeout=4000)
        a = await p.evaluate(STATE); check(a['packs'] == 4 and a['trace'] == 0, a); await reveal_all(p)
        # another tab, mid-swipe
        await p.click('[data-act=another]'); s = await s.ready(); await s.drag(.02, .4, up=False); await p.keyboard.press('b'); await p.wait_for_timeout(80)
        check((await p.evaluate(STATE))['trace'] == 0, 'no light over the Binder'); await p.mouse.up(); await p.keyboard.press('p')
        # no money: it says so and the pack stays shut
        await p.evaluate('window.__bps.force({wallet: 1})'); s = await s.ready(); await s.drag(.02, .9); await p.wait_for_timeout(200); a = await p.evaluate(STATE)
        check(a['packs'] == 4 and a['trace'] == 0 and 'Not enough play money' in await text(p, '#ctoast'), a)
        return x.errors


async def s_swipe_touch(b):
    """Phone: a thumb across the top tears it with ticks all the way and never scrolls; lower down the page still scrolls;
    a tap still opens it."""
    async with Ctx(b, **(PHONE | {'viewport': {'width': 390, 'height': 560}})) as x:
        await x.go(dev={'haptic': 1}); p = x.p; s = await Swipe(x).ready(); y = lambda: p.evaluate('Math.round(scrollY)')
        check('Swipe' in (await p.evaluate('document.querySelector(".packwrap > .hint").innerText')).title(), 'phones swipe, they do not drag')
        # a slow start that wanders up and down must not turn into a scroll
        await x.touch([s.at(.04), s.at(.05, dy=7), s.at(.3, dy=-4), s.at(.6, dy=5), s.at(.9)], steps=6, after=200)
        a = await p.evaluate(STATE); log = await p.evaluate('window.__bps.HAPTIC.log.slice()')
        check(a['packs'] == 1 and await y() == 0, (a, await y()))
        check(8 <= log.count('trace') <= 18 and log.index('burst') == log.count('trace') and 'tear' not in log, log)
        await p.wait_for_selector('.slot', timeout=4000); await reveal_all(p); await p.tap('[data-act=another]'); s = await s.ready()
        await x.touch([s.at(.5, .8), s.at(.5, .8, dy=-160)], steps=8, after=300); check(await y() > 40 and (await p.evaluate(STATE))['packs'] == 1, 'the pack still scrolls the page')
        await p.evaluate('scrollTo(0, 0)'); s = await s.ready()
        await x.touch([s.at(.15, .6), s.at(.85, .6)], steps=8); a = await p.evaluate(STATE); check(a['packs'] == 1 and 'nudge' in a['cls'], a)
        await p.wait_for_timeout(300); await p.tap('#pack', force=True); await p.wait_for_selector('.slot', timeout=4000)
        check((await p.evaluate(STATE))['packs'] == 2, 'a tap opens it as before')
        return x.errors


async def s_swipe_god(b):
    """A god pack holds its breath with the cut glowing gold, then bursts. Reduced motion: straight to the cards."""
    async with Ctx(b) as x:
        await x.go(); p = x.p; await x.force({'god': 1}); s = await Swipe(x).ready()
        await s.drag(.02, .9); await p.wait_for_timeout(500)
        r = await p.evaluate('({gold: !!document.querySelector("#trace.gold"), veil: !!document.querySelector("#godveil"), burst: document.querySelector("#pack").classList.contains("burst")})')
        check(r == {'gold': True, 'veil': True, 'burst': False}, r); await x.shot('01g_swipe_god', el='.packbox')
        await p.wait_for_selector('.grid.godpack', timeout=6000); check(await p.locator('#trace').count() == 0, 'all clear')
        check(not x.errors, x.errors)
    async with Ctx(b, reduced_motion='reduce') as x:
        await x.go(); p = x.p; s = await Swipe(x).ready(); await s.drag(.02, .9); await p.wait_for_selector('.slot', timeout=1500)
        a = await p.evaluate(STATE); check(a['packs'] == 1 and a['trace'] == 0, a)
        return x.errors


async def s_swipe_looks(b):
    """Every look, on a narrow phone: the swipe works, and the strip flying off never makes the page wider."""
    for look in ('zine', 'tv', 'lab', 'tele', 'shop', 'news', 'classic'):
        async with Ctx(b, **(PHONE | {'viewport': {'width': 360, 'height': 780}})) as x:
            p = x.p
            await p.add_init_script('''window.wide = 0; (function f() { const d = document.documentElement;
                if (d) window.wide = Math.max(window.wide, innerWidth, d.scrollWidth); requestAnimationFrame(f) })()''')
            await x.go(dev={'look': look}); s = await Swipe(x).ready()
            await x.touch([s.at(.04), s.at(.5, dy=-6), s.at(.9, dy=-10)], steps=8, after=0)
            await p.wait_for_selector('.slot', timeout=5000); w = await p.evaluate('window.wide')
            check(w == 360 and await p.locator('#trace').count() == 0, (look, w)); check(not x.errors, (look, x.errors))


async def s_swipe_sound(b):
    """Rendered offline: the swipe crackles quietly, the burst is much louder but never clips."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        r = await p.evaluate('''async () => { const S = window.__bps.S, keep = {ctx: S.ctx, master: S.master};
          const run = async f => { const o = new OfflineAudioContext(2, 44100, 44100); S.ctx = o; S._nb = null; S.vb = null;
            S.master = o.createGain(); S.master.gain.value = .55; S.master.connect(o.destination); f(); const b = await o.startRendering();
            let pk = 0, ss = 0; const d = b.getChannelData(0); for (let i = 0; i < d.length; i++) { pk = Math.max(pk, Math.abs(d[i])); if (i < 13230) ss += d[i] * d[i] }
            return [pk, Math.sqrt(ss / 13230)] };
          const out = {trace: await run(() => S.trace(1)), soft: await run(() => S.trace(.05)), burst: await run(() => S.tearAt('burst', 0)), tap: await run(() => S.tearAt('rip', 0))};
          Object.assign(S, keep); S._nb = null; S.vb = null; return out }''')
        print('swipe sounds (peak, rms):', {k: [round(v, 4) for v in a] for k, a in r.items()})
        check(0 < r['soft'][1] < r['trace'][1] and r['trace'][1] * 3 < r['burst'][1] and .1 < r['burst'][0] < .9, r)
        check(r['burst'][0] < r['tap'][0] * 1.6, 'about as loud as the rip the owner approved')
        return x.errors
