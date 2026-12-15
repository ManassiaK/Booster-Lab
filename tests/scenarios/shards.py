"""Duplicates into shards (opt-in): off by default; with it on, duplicates give shards by rarity and shards make a
missing card from the Binder."""
from helpers import Ctx, LS, check, reveal_all, text

# every Noctara Common and Uncommon owned (so each one pulled is a duplicate), and 100 shards saved
OWN_LOW = '''() => { const c = {}; for (const x of window.__bps.OSET.cards) if (x.tier <= 2) c[x.k] = 1;
  localStorage.setItem("bps.col", JSON.stringify({"orig:gloam": c}));
  localStorage.setItem("bps.stats", JSON.stringify({packs: 0, cards: 0, cents: 0, best: null, sets: {}, shards: 100}));
  localStorage.setItem("bps.prefs", JSON.stringify(Object.assign(JSON.parse(localStorage.getItem("bps.prefs") || "{}"), %s))) }'''


async def s_shards(b):
    """Off: no shards and no Make it button. On (Settings): a pack of duplicates gives shards (shown in its summary and
    the Binder); a missing Rare can be made for 40, which adds it to the collection and earns Shard smith."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.evaluate(OWN_LOW % '{}'); await p.reload(); await p.wait_for_selector('#pack')
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await reveal_all(p)
        check((await p.evaluate(LS('stats'))).get('shards') == 100 and await p.locator('.shardnote').count() == 0, 'off: nothing changes')
        # turn it on in Settings
        await p.click('#setsbtn'); await p.wait_for_selector('#settings'); await p.check('[data-shards]'); await p.keyboard.press('Escape')
        check((await p.evaluate(LS('prefs'))).get('shards') is True, 'saved')
        await p.click('[data-act=another]'); await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await reveal_all(p)
        s = await p.evaluate(LS('stats')); note = await text(p, '.shardnote'); print('shards:', s['shards'], ascii(note))
        check(s['shards'] >= 100 + 5 * 1 + 3 * 2 and f"{s['shards']} in all" in note, (s['shards'], note))
        # the Binder: make a missing Rare for 40
        await p.click('[data-tab=binder]'); await p.wait_for_selector('.shardline')
        k = await p.evaluate('''(() => { const B = window.__bps, col = JSON.parse(localStorage.getItem("bps.col"))["orig:gloam"];
          return B.OSET.cards.find(c => c.tier === 3 && !col[c.k]).k })()''')
        await p.click(f'.bc[data-k={k}]'); await p.wait_for_selector('[data-act=makecard]')
        check('40' in await text(p, '[data-act=makecard]'), 'a Rare costs 40')
        await x.shot('53_make_card', el='.zinfo')
        before = (await p.evaluate(LS('stats')))['shards']
        await p.click('[data-act=makecard]'); await p.wait_for_timeout(300)
        s = await p.evaluate(LS('stats')); col = (await p.evaluate(LS('col')))['orig:gloam']
        check(col.get(k) == 1 and s['shards'] == before - 40 and s['made'] == 1 and 'made' in s.get('ach', {}), (col.get(k), s['shards'], s.get('made')))
        check('Made:' in await text(p, '#ctoast') and await p.evaluate('document.querySelector("#zoom").hidden'), 'a toast, and zoom closes')
        # an Ultra costs more than is left: the button is greyed out
        k2 = await p.evaluate('''(() => { const col = JSON.parse(localStorage.getItem("bps.col"))["orig:gloam"];
          return window.__bps.OSET.cards.find(c => c.tier === 6 && !col[c.k]).k })()''')
        await p.click(f'.bc[data-k={k2}]'); await p.wait_for_selector('[data-act=makecard]')
        check(await p.is_disabled('[data-act=makecard]'), 'not enough shards for a Secret')
        return x.errors
