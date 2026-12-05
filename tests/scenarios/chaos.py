"""Chaos packs."""
from helpers import Ctx, LS, check, game


async def s_chaos(b):
    """Chaos pack: mixes Noctara with saved sets of the other games (no downloads), cards go into their own sets' collections."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'chaos')
        c = await p.evaluate('({info: document.querySelector(".ptinfo").textContent, n: window.__bps.st.set.cards.length, face: !!document.querySelector(".pbody .pf.g-chaos .cq"), btn: document.querySelector("#setbtn").disabled})')
        print('chaos (Noctara only):', ascii(c)); check(c == {'info': 'Mixes Noctara', 'n': 250, 'face': True, 'btn': True}, c)
        await game(p, 'pkmn'); calls = len(x.calls); await game(p, 'chaos')
        c = await p.evaluate('({info: document.querySelector(".ptinfo").textContent, n: window.__bps.st.set.cards.length, sk: [...new Set(window.__bps.st.set.cards.map(c => c.sk))]})')
        data = [u for u in x.calls[calls:] if not any(h in u for h in ('images.', 'cards.scryfall.io', 'svgs.scryfall.io', 'backs.scryfall.io', 'tcgplayer-cdn.', 'upload.wikimedia.org'))]   # images from the last screen may still load
        print('chaos (with Pokémon):', ascii(c), 'card-data requests:', data)
        check(c['info'] == 'Mixes Noctara · Journey Test' and c['sk'] == ['orig:gloam', 'pkmn:sv9'] and c['n'] > 250 and not data, c)
        await x.shot('38_chaos_pack', el='.packwrap')
        for _ in range(3):
            await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await p.click('[data-act=another]')
        col = await p.evaluate(LS('col')); s = await p.evaluate(LS('stats'))
        tot = lambda sk: sum(col.get(sk, {}).values())
        print('chaos pulls by set:', {k: tot(k) for k in col}, 'chaos stats:', s['sets']['chaos:mix']['packs'], s['sets']['chaos:mix']['cents'])
        check('chaos:mix' not in col and tot('orig:gloam') + tot('pkmn:sv9') == 30 and s['sets']['chaos:mix']['packs'] == 3 and s['sets']['chaos:mix']['cents'] == 3 * 499, (col.keys(), s['sets']['chaos:mix']))
        # no Binder tab in Chaos (owner, 2026-12-03): the tab is hidden, B does nothing, and no "Pick a chase card"
        check(await p.is_hidden('[data-tab=binder]') and await p.locator('.chasepick').count() == 0, 'no Binder tab or chase pick in Chaos')
        await p.keyboard.press('b'); await p.wait_for_timeout(100)
        check(await p.evaluate('window.__bps.st.tab') == 'open', 'B stays on the Open tab')
        # the pulls show in their own set's binder, and leaving Chaos brings the tab back
        await game(p, 'pkmn'); check(await p.is_visible('[data-tab=binder]'), 'the tab is back')
        await p.click('[data-tab=binder]'); await p.wait_for_selector('#bgrid')
        own = await p.locator('.bc:not(.miss)').count()
        check(own == len(col.get('pkmn:sv9', {})), f'Pokémon pulls from Chaos are in its binder: {own}')
        await game(p, 'chaos')
        check(await p.evaluate('window.__bps.st.tab') == 'open' and await p.is_hidden('[data-tab=binder]'), 'switching to Chaos from the Binder lands on Open')
        return x.errors
