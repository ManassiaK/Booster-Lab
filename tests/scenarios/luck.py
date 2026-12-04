"""The luck meter and the completion forecast on the Stats page."""
from helpers import Ctx, LS, SEED_STATS, check, fake_set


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
    """Stats shows the luck meter (overall); a set's row in Your sets shows its own luck and the forecast (finish, chase
    card, a new card next pack); opening a pack adds to the luck meter's count."""
    async with Ctx(b) as x:
        await x.go(SEED_STATS); p = x.p
        await p.click('[data-tab=stats]'); await p.wait_for_selector('#luck')
        await p.click('.setr[data-sk="orig:gloam"] summary'); await p.wait_for_selector('.setr[open] .forecast')
        luck = await p.inner_text('#luck'); row = await p.inner_text('.setr[data-sk="orig:gloam"] .sbody'); fc = await p.inner_text('.setr[open] .forecast')
        print('luck:', ascii(luck.replace('\n', ' | '))); print('forecast:', ascii(fc.replace('\n', ' | ')))
        check('Overall' in luck and 'Epic+ vs' in luck and '(since the luck meter arrived)' in luck and 'in 8 packs' in luck, luck)
        check('Luck here' in row and 'in 20 packs' in row and 'Most pulled here' in row and 'Expected / pack' in row, row)
        check('Finish Noctara' in fc and '90% sure by' in fc and 'Chase card' in fc and 'Crown of First Light' in fc and 'New card next pack' in fc, fc)
        await x.shot('39_luck', el='#luck'); await x.shot('40_forecast', el='.setr[open] .forecast')
        await p.click('[data-tab=open]'); await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        n = (await p.evaluate(LS('stats')))['sets']['orig:gloam']['luck']['n']
        check(n == 9, f'one more pack counted by the luck meter: {n}')
        return x.errors
