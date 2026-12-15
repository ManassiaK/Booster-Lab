"""Booster boxes: sizes per pack type, the discount, the Ultra-or-better guarantee, and a box opened on the Open 10 engine."""
from helpers import Ctx, LS, MT_RAR, PK_RAR, check, fake_set, finish_open10, text


async def u_box(p):
    """Box sizes by pack type, the discounted price, and the guarantee holding over many boxes."""
    r = await p.evaluate("""() => { const B = window.__bps, S = B.OSET, T = B.TPL, pk = %s, mt = %s;
      const sizes = [B.boxSize(B.packTypes(pk)[0]), B.boxSize(T.mtg[0]), B.boxSize(T.mtg[1]), B.boxSize(T.orig[0]), B.boxSize(T.chaos[0])];
      const c = B.boxCost(S, T.orig[0]), need = B.boxGuar(S, T.orig[0], 24);
      let short = 0, redrawn = 0;
      for (let i = 0; i < 60; i++) { const b = B.drawBox(S, T.orig[0], 24); if (b.P.flat().filter(e => e.t >= 5).length < need) short++;
        if (b.redraws) redrawn++; if (b.P.length !== 24) short++ }
      return {sizes, c, need, short, redrawn} }""" % (fake_set('pkmn', rarities=PK_RAR, date='2025-01-01'), fake_set('mtg', rarities=MT_RAR)))
    print('box:', r)
    check(r['sizes'] == [36, 36, 12, 24, 24], r['sizes'])
    check(r['c'] == {'one': 399, 'each': 339} and r['need'] >= 2 and r['short'] == 0, r)


async def s_box(b):
    """Open a box of 24 Noctara packs: all 24 tear at the start, then Fast by default, recorded at the box price, the summary with the
    guarantee and the top 10, Open another box, the badge; the wallet greys the button out when it can't pay."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        btn = await text(p, '[data-act=openbox]'); check('24 packs' in btn and '$81.36' in btn, btn)
        # the most packs tearing at once, counted on every frame: a slow machine can look too late
        await p.evaluate('''() => { window.ripping = 0; (function f() {
            window.ripping = Math.max(window.ripping, document.querySelectorAll('.r10grid .pack.rip').length); requestAnimationFrame(f) })() }''')
        await p.click('[data-act=openbox]')
        # all 24 packs tear at the start (owner, 2026-12-03), every one on screen
        await p.wait_for_function('document.querySelectorAll(".r10grid .pack").length === 24', timeout=2000)
        check(await text(p, '.rip10 h2') == 'Tearing 24 packs…', 'the tear scene names 24 packs')
        await p.wait_for_timeout(420); await x.shot('54_box_tear', el='.r10grid')   # floated in, about to tear
        await p.wait_for_function('window.ripping === 24', timeout=8000)
        off =await p.evaluate('''[...document.querySelectorAll(".r10grid .pack")].filter(e => { const r = e.getBoundingClientRect();
          return r.right > innerWidth + 1 || r.left < -1 || r.bottom > innerHeight + 1 }).length''')
        check(off == 0, f'every pack fits on screen: {off} off')
        await p.wait_for_selector('.brows.live', timeout=5000)
        bar = await p.evaluate('''({h: document.querySelector(".bulkbar h2").textContent, fast: !!document.querySelector("[data-act=o10speed][data-val=fast].on"),
          rip: document.querySelectorAll(".r10grid").length, rows: document.querySelectorAll(".brow").length})''')
        check(bar == {'h': 'Opening a box of 24 packs…', 'fast': True, 'rip': 0, 'rows': 24}, bar)
        s = await p.evaluate(LS('stats')); check(s['packs'] == 24 and s['cents'] == 24 * 339, (s['packs'], s['cents']))
        await p.click('[data-act=skip10]'); await finish_open10(p); await p.wait_for_selector('#boxsum')
        head = await text(p, '.bulkhead h2'); summ = await text(p, '#boxsum'); print('box summary:', ascii(summ))
        check(head == 'Box opened: 24 packs' and 'Guarantee: at least' in summ and '$14.40 less' in summ, (head, summ))
        check(await p.locator('#boxsum .th').count() == 10 and await p.locator('[data-act=openbox]').count() == 1, 'top 10 and Open another box')
        await p.wait_for_timeout(1200)
        check('box' in (await p.evaluate(LS('stats'))).get('ach', {}), 'Box breaker earned')
        await x.shot('51_box_summary', el='#boxsum')
        check(not await p.evaluate('window.__bps.st.o10'), 'the Open 10 speed is untouched')
        # the wallet can't pay for a box: the button is greyed out
        await x.force({'wallet': 5000}); await p.click('[data-act=another]'); await p.wait_for_selector('#pack')
        check(await p.is_disabled('[data-act=openbox]') and not await p.is_disabled('[data-act=open10]'), 'a $50 wallet pays for 10 packs, not a box')
        return x.errors
