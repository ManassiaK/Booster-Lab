"""The luck meter and the completion forecast on the Stats page."""
from helpers import Ctx, LS, check, fake_set

# 20 Noctara packs with a lucky run of hits, tracked by the luck meter for 8 of them, and a chase card
SEED_STATS = '''if (!localStorage.getItem("bps.seeded")) { localStorage.setItem("bps.seeded", "1");
  localStorage.setItem("bps.stats", JSON.stringify({packs: 20, cards: 200, cents: 7980, best: null, bestPack: null, days: {}, longest: 0, dry: {packs: 0, cents: 0},
    sets: {"orig:gloam": {packs: 20, cards: 200, cents: 7980, name: "Noctara", game: "orig", tiers: {1: 100, 2: 64, 3: 16, 4: 12, 5: 6, 6: 2},
      luck: {n: 8, mu: 4.9, v: 4.1, h: 9}}}}));
  localStorage.setItem("bps.col", JSON.stringify({"orig:gloam": {o1: 2, o2: 1, o3: 1}}));
  localStorage.setItem("bps.prefs", JSON.stringify({game: "orig", set: {}, chase: {"orig:gloam": {k: "o150", n: 4}}})); }'''


async def u_luck_math(p):
    """The normal CDF; each pack type's mean hits equal expected() for Epic and up, with a sensible variance
    (0 for a pack of only hits, like a Yu-Gi-Oh! premium pack)."""
    r = await p.evaluate('''() => { const B = window.__bps, set = %s, out = {cdf: [0, 1.96, -1.96, 3].map(z => +B.normCdf(z).toFixed(4))};
      for (const g of Object.keys(B.GAMES)) { set.game = g; set._by = null;
        for (const t of B.TPL[g]) { const h = B.hitStats(set, t), ex = B.expected(set, t), e = [4, 5, 6].reduce((a, k) => a + (ex[k] || 0), 0);
          out[g + ':' + t.id] = [+h.mu.toFixed(9) === +e.toFixed(9), h.v >= -1e-9 && (B.canGod(set, t) || h.v <= h.mu + 1e-9)] } }   /* a god-pack mix can spread wider than its mean */
      return out }''' % fake_set(tiers={1: 60, 2: 40, 3: 30, 4: 20, 5: 15, 6: 10}))
    check(r.pop('cdf') == [0.5, 0.975, 0.025, 0.9987], r)
    check(all(a and b for a, b in r.values()), r)


async def u_luck_percentile(p):
    """Right on the expected number of hits is the 50th percentile; fewer than 5 packs shows nothing."""
    r = await p.evaluate('''() => { const B = window.__bps, S = B.OSET, T = B.TPL.orig[0], h = B.hitStats(S, T);
      const L = n => B.setLuck(S, {packs: n, tiers: {4: Math.round(h.mu * n)}});
      return {even: B.luckPct(Object.assign(L(100), {h: h.mu * 100})), low: B.luckPct(Object.assign(L(100), {h: 0})),
              high: B.luckPct(Object.assign(L(100), {h: 300})), few: B.luckPct(L(4)), n: L(100).n} }''')
    check(r == {'even': 50, 'low': 1, 'high': 99, 'few': None, 'n': 100}, r)


async def u_forecast_math(p):
    """packsFor: the fewest packs for a given chance of owning every card."""
    r = await p.evaluate('''() => { const f = window.__bps.packsFor;
      return [f([], .5), f([1], .9), f([.5], .5), f([.5], .9), f([.5, .5], .5), f([0.001], .5), f([0, .5], .5)] }''')
    check(r == [0, 1, 1, 4, 2, 693, float('inf')], r)


async def s_luck_forecast(b):
    """Stats shows the luck meter (this set and overall) and the forecast (finish, chase card, a new card next pack);
    opening a pack adds to the luck meter's count."""
    async with Ctx(b) as x:
        await x.go(SEED_STATS); p = x.p
        await p.click('[data-tab=stats]'); await p.wait_for_selector('#luck')
        luck = await p.inner_text('#luck'); fc = await p.inner_text('#forecast')
        print('luck:', ascii(luck.replace('\n', ' | '))); print('forecast:', ascii(fc.replace('\n', ' | ')))
        check('In Noctara' in luck and 'Epic+ vs' in luck and 'in 20 packs' in luck and '(since the luck meter arrived)' in luck and 'in 8 packs' in luck, luck)
        check('Finish Noctara' in fc and '90% sure by' in fc and 'Chase card' in fc and 'Crown of First Light' in fc and 'New card next pack' in fc, fc)
        await x.shot('39_luck', el='#luck'); await x.shot('40_forecast', el='#forecast')
        await p.click('[data-tab=open]'); await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        n = (await p.evaluate(LS('stats')))['sets']['orig:gloam']['luck']['n']
        check(n == 9, f'one more pack counted by the luck meter: {n}')
        return x.errors
