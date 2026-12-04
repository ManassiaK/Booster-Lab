"""The chase card."""
from helpers import Ctx, LS, check, reveal_all


async def s_chase(b):
    """Chase card: pick it from a missing binder card, odds in zoom and on the pack screen (they match a simulation),
    the count, the celebration on a single-pack flip and in Open 10, Pulled after N, and Stop chasing."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        # odds: cardChance against a 30k-pack simulation, for a Common, a Rare and a Secret, in both pack types
        sim = await p.evaluate('''() => { const {buildPack, cardChance, TPL, OSET} = window.__bps, C = OSET.cards, out = [];
          for (const t of TPL.orig) for (const tier of [1, 3, 6]) { const c = C.find(c => c.tier === tier); let hit = 0;
            for (let i = 0; i < 30000; i++) if (buildPack(OSET, t).some(e => e.c.k === c.k)) hit++;
            out.push([t.id, tier, +cardChance(OSET, c, t).toFixed(4), +(hit / 30000).toFixed(4)]) }
          return out }''')
        print('chase odds (type, tier, cardChance, simulated):', sim)
        for t, tier, exp, got in sim:
            check(abs(exp - got) <= max(0.004, 0.08 * exp), f'{t} tier {tier}: cardChance {exp} vs simulated {got}')
        check(await p.locator('.chasepick').count() == 1, 'the pack screen offers to pick a chase card')
        await p.click('[data-act=chasebinder]'); await p.wait_for_selector('.binder')
        check(await p.locator('.btip').count() == 1, 'the binder explains how to pick one')
        k = 'o1'   # Cinderwick Fox, a Common: missing, so it opens greyed out
        await p.click(f'.bc.miss[data-k={k}]'); await p.wait_for_selector('#zoom:not([hidden]) .zo')
        z = await p.evaluate('({odds: document.querySelector(".zo").textContent, miss: !!document.querySelector(".zcard.zmiss"), btn: document.querySelector("[data-act=chase]").textContent})')
        exp = await p.evaluate(f'(() => {{ const B = window.__bps, c = B.OSET.cards.find(c => c.k === "{k}"); return Math.round(1 / B.cardChance(B.OSET, c)) }})()')
        print('zoom:', z, 'expected 1 in', exp)
        check(z == {'odds': f'1 in {exp} packs',   # one pack type: no type named
               'miss': True, 'btn': 'Chase this card'}, z)
        await p.click('[data-act=chase]'); await p.wait_for_timeout(150)
        check(await p.evaluate('document.querySelector("[data-act=chase]").textContent') == 'Stop chasing', 'the button flips to Stop chasing')
        check((await p.evaluate(LS('prefs')))['chase'] == {'orig:gloam': {'k': k, 'n': 0}}, 'saved per set')
        await x.shot('32_chase_zoom')
        await p.keyboard.press('Escape')
        check(await p.locator(f'.bc.chased[data-k={k}]').count() == 1 and await p.locator('.btip').count() == 0, 'the binder marks the chase card')
        await p.click('[data-tab=open]'); await p.wait_for_selector('.chase')
        ch = await p.inner_text('.chase'); print('chip:', ascii(ch.replace('\n', ' | ')))
        check('Cinderwick Fox' in ch and f'1 in {exp} packs' in ch and '50% chance within' in ch and 'not pulled yet' in ch, ch)
        await x.shot('33_chase_chip', el='.packwrap')
        # a pack without it counts; the single-pack celebration plays when a chase card flips (marked by hand here)
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot', timeout=3000)
        n1 = (await p.evaluate(LS('prefs')))['chase']['orig:gloam']
        had = await p.evaluate(f'window.__bps.st.pack.some(e => e.c.k === "{k}")')
        check(n1['n'] == 1 and ('got' in n1) == had, f'one pack counted: {n1}, pulled: {had}')
        if not had: await p.evaluate('(() => { const e = window.__bps.st.pack[9]; e.chase = 1; e.cs = 0 })()')   # mark one by hand (unless the real one is here)
        await reveal_all(p); await p.wait_for_selector('#ctoast.show', timeout=3000)
        t = await p.evaluate('({toast: document.querySelector("#ctoast").textContent, ring: document.querySelectorAll(".slot.chasehit").length, thumb: document.querySelectorAll(".th.chasehit").length, role: document.querySelector("#ctoast").getAttribute("role")})')
        print('single-pack celebration:', t)
        check(t['toast'].startswith('Chase card pulled!') and t['ring'] == 1 and t['thumb'] == 1 and t['role'] == 'status', t)
        await p.wait_for_timeout(5000)   # an achievement toast may follow it (the first pack), so check that this one went away
        check(not await p.evaluate('!!document.querySelector("#ctoast.show") && document.querySelector("#ctoast").textContent.startsWith("Chase card")'),
              'the toast goes away')
        # Open 10 (skipped) until the real chase card comes up: it's ringed, toasted, and the count stops there
        if not had:
            await p.click('[data-act=open10]'); await p.click('[data-act=skip10]')
            for _ in range(8):
                await p.wait_for_function('window.__bps.st.bulkDone', timeout=30000); await p.wait_for_timeout(2300)
                if (await p.evaluate(LS('prefs')))['chase']['orig:gloam'].get('got'): break
                await p.click('[data-act=open10]'); await p.click('[data-act=skip10]')
            c = (await p.evaluate(LS('prefs')))['chase']['orig:gloam']
            o = await p.evaluate(f'''({{toast: document.querySelector("#ctoast").textContent, ring: document.querySelectorAll(".mini.chasehit").length,
              first: window.__bps.st.bulk.findIndex(E => E.some(e => e.chase)), pk: window.__bps.st.bulk.map(E => E.some(e => e.c.k === "{k}"))}})''')
            print('open 10 pull:', c, o)
            check(c.get('got') and o['ring'] == 1 and o['toast'] == f'Chase card pulled!Cinderwick Fox · after {c["n"]} packs', (c, o))
            check(o['pk'].index(True) == o['first'], 'the first copy is the chase pull')
            await x.shot('34_chase_open10')
            await p.click('[data-act=another]')
        else:
            await p.click('[data-act=another]')
        ch = await p.inner_text('.chase'); print('chip after:', ascii(ch.replace('\n', ' | ')))
        check('Pulled after' in ch and await p.locator('.chase.got [data-act=chasebinder]').count() == 1, ch)
        # chase again, then stop from the chip
        await p.click('[data-act=chasebinder]'); await p.click(f'.bc[data-k=o2]'); await p.click('[data-act=chase]'); await p.keyboard.press('Escape')
        await p.click('[data-tab=open]'); await p.click('[data-act=unchase]'); await p.wait_for_timeout(100)
        check((await p.evaluate(LS('prefs')))['chase'] == {} and await p.locator('.chasepick').count() == 1, 'Stop chasing clears it')
        return x.errors
