"""Chaos packs."""
from helpers import Ctx, LS, check, game


async def s_chaos(b):
    """Chaos pack: mixes Noctara with saved sets of the other games (no downloads), cards go into their own sets' collections."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'chaos')
        c = await p.evaluate('({info: document.querySelector(".ptinfo").textContent, n: window.__bps.st.set.cards.length, face: !!document.querySelector(".pbody .pf.g-chaos .cq"), btn: document.querySelector("#setbtn").disabled})')
        print('chaos (Noctara only):', ascii(c)); check(c == {'info': 'Mixes Noctara', 'n': 150, 'face': True, 'btn': True}, c)
        await game(p, 'pkmn'); calls = len(x.calls); await game(p, 'chaos')
        c = await p.evaluate('({info: document.querySelector(".ptinfo").textContent, n: window.__bps.st.set.cards.length, sk: [...new Set(window.__bps.st.set.cards.map(c => c.sk))]})')
        data = [u for u in x.calls[calls:] if not any(h in u for h in ('images.', 'cards.scryfall.io', 'svgs.scryfall.io', 'backs.scryfall.io'))]   # images from the last screen may still load
        print('chaos (with Pokémon):', ascii(c), 'card-data requests:', data)
        check(c['info'] == 'Mixes Noctara · Journey Test' and c['sk'] == ['orig:gloam', 'pkmn:sv9'] and c['n'] > 150 and not data, c)
        await x.shot('38_chaos_pack', el='.packwrap')
        for _ in range(3):
            await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await p.click('[data-act=another]')
        col = await p.evaluate(LS('col')); s = await p.evaluate(LS('stats'))
        tot = lambda sk: sum(col.get(sk, {}).values())
        print('chaos pulls by set:', {k: tot(k) for k in col}, 'chaos stats:', s['sets']['chaos:mix']['packs'], s['sets']['chaos:mix']['cents'])
        check('chaos:mix' not in col and tot('orig:gloam') + tot('pkmn:sv9') == 30 and s['sets']['chaos:mix']['packs'] == 3 and s['sets']['chaos:mix']['cents'] == 3 * 499, (col.keys(), s['sets']['chaos:mix']))
        await p.click('[data-tab=binder]'); own = await p.locator('.bc:not(.miss)').count()
        check(own == len(col.get('orig:gloam', {})) + len(col.get('pkmn:sv9', {})), f'the chaos binder shows both sets: {own}')
        k = await p.evaluate('Object.keys(JSON.parse(localStorage.getItem("bps.col"))["pkmn:sv9"] || {})[0] || ""')
        if k:
            await p.click(f'.bc[data-k="{k}"]'); await p.wait_for_selector('#zoom:not([hidden])')
            check((await p.inner_text('#zoom .zm')).startswith('Journey Test · #'), 'zoom names the card\'s own set')
            await p.keyboard.press('Escape')
        return x.errors
