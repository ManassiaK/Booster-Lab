"""Stats covers every set at once (owner, 2026-12-03): Your sets lists each set opened, a row opens to its own detail,
and the odds table adds every set together."""
from helpers import Ctx, LS, check

SEED_SETS = '''if (!localStorage.getItem("bps.seeded")) { localStorage.setItem("bps.seeded", "1");
  localStorage.setItem("bps.stats", JSON.stringify({packs: 28, cards: 280, cents: 12000, best: null, bestPack: null, days: {}, longest: 0,
    dry: {packs: 0, cents: 0}, sets: {
    "orig:gloam": {packs: 20, cards: 200, cents: 7980, name: "Noctara", game: "orig", tiers: {1: 100, 2: 64, 3: 16, 4: 12, 5: 6, 6: 2}},
    "ygo:Gone Pack": {packs: 5, cards: 45, cents: 2245, name: "Gone Pack", game: "ygo", tiers: {1: 35, 3: 5, 4: 4, 5: 1},
      luck: {n: 5, mu: 1.5, v: 1.2, h: 5}},
    "chaos:mix": {packs: 3, cards: 30, cents: 1497, name: "Chaos", game: "chaos", tiers: {1: 15, 2: 9, 3: 3, 4: 3}}}}));
  localStorage.setItem("bps.col", JSON.stringify({"orig:gloam": {o1: 2, o2: 1, o3: 1}, "ygo:Gone Pack": {a: 1, b: 2}}));
  localStorage.setItem("bps.prefs", JSON.stringify({game: "orig", set: {}, sizes: {"ygo:Gone Pack": 80}})); }'''


async def s_stats_sets(b):
    """Three sets in one list (most packs first), with owned, Epic+, spend and luck; a set whose cards aren't saved
    still has a row (its detail says so, and it can be reset there); the All sets table leaves it out and says so."""
    async with Ctx(b) as x:
        await x.go(SEED_SETS); p = x.p
        await p.click('[data-tab=stats]'); await p.wait_for_selector('#sets')
        rows = await p.evaluate('''[...document.querySelectorAll(".setr")].map(r => ({sk: r.dataset.sk,
          cells: [...r.querySelectorAll("summary > span")].map(s => s.innerText.replace(/\\s+/g, " ").trim())}))''')
        print('rows:', ascii(rows))
        check([r['sk'] for r in rows] == ['orig:gloam', 'ygo:Gone Pack', 'chaos:mix'], rows)
        ygo = rows[1]['cells']
        check(ygo[1] == '5' and ygo[2].startswith('2 / 80') and ygo[3] == '5' and ygo[4] == '$22.45' and ygo[5].endswith('%'), ygo)
        check('in their sets' in rows[2]['cells'][2], 'Chaos cards are owned in their own sets')
        check(await p.locator('.setr .sbody > *').count() == 0, 'details are built only when a row opens')
        kpi = await p.inner_text('.kpis'); check('3' in kpi and 'sets opened' in kpi, kpi)
        allo = await p.inner_text('.stats'); check('All sets' in allo and '1 set left out' in allo, 'the All sets table names what it left out')
        await x.shot('50_stats_sets', el='#sets')
        # a set whose cards aren't saved: its detail says so; Reset in its row
        await p.click('.setr[data-sk="ygo:Gone Pack"] summary'); await p.wait_for_selector('.setr[data-sk="ygo:Gone Pack"] .sbody > *')
        body = await p.inner_text('.setr[data-sk="ygo:Gone Pack"] .sbody'); check("aren't saved" in body, body)
        await p.click('.setr[data-sk="ygo:Gone Pack"] [data-act=resetset]'); await p.click('#confirm [data-r="1"]')
        await p.wait_for_timeout(300)
        s = await p.evaluate(LS('stats'))
        check('ygo:Gone Pack' not in s['sets'] and s['packs'] == 23 and await p.locator('.setr').count() == 2, (s['packs'], list(s['sets'])))
        # Noctara's row: its own luck, forecast and odds, and its own price
        await p.click('.setr[data-sk="orig:gloam"] summary'); await p.wait_for_selector('.setr[open] .odds')
        row = await p.inner_text('.setr[open] .sbody')
        check(all(t in row for t in ['Luck here', 'Forecast', 'Finish Noctara', 'Expected / pack', 'Price for Noctara', 'Reset Noctara']), row)
        await p.fill('[data-setprice="orig:gloam"]', '2.5'); await p.press('[data-setprice="orig:gloam"]', 'Tab'); await p.wait_for_timeout(100)
        check((await p.evaluate(LS('prefs')))['setPrice'] == {'orig:gloam': 2.5}, 'the set price is saved by its key')
        return x.errors
