"""Odds: the pack simulation, rarity tiers, card chances and the Noctara set (unit checks: no clicking)."""
import json
from helpers import GW_RAR, MT_RAR, PK_RAR, YG_RAR, check, fake_set

# the mocked sets of each real game, through their own tier functions
SETS = '{orig: B.OSET, pkmn: %s, mtg: %s, ygo: %s, gwent: %s}' % (fake_set('pkmn', rarities=PK_RAR), fake_set('mtg', rarities=MT_RAR),
                                                                 fake_set('ygo', rarities=YG_RAR), fake_set('gwent', rarities=GW_RAR * 6))
# a set with plenty of every tier, so no slot runs short
FULL = {1: 60, 2: 40, 3: 30, 4: 20, 5: 15, 6: 10}


async def u_odds_simulation(p):
    """10k packs per game: fixed size, no repeats in a pack, sorted by tier, and tier counts match expected()."""
    sim = await p.evaluate('''() => { const B = window.__bps, sets = %s, res = {};
      for (const [g, set] of Object.entries(sets)) {
        set._by = null;
        const N = 10000, cnt = {}; let size = new Set(), dup = 0;
        for (let i = 0; i < N; i++) { const p = B.buildPack(set); size.add(p.length); if (new Set(p.map(e => e.c.k)).size !== p.length) dup++;
          for (let j = 1; j < p.length; j++) if (p[j].t < p[j - 1].t) return {err: 'not sorted ' + g};
          for (const e of p) cnt[e.t] = (cnt[e.t] || 0) + 1 }
        const ex = B.expected(set), rows = {};
        for (const t of [1, 2, 3, 4, 5, 6]) if (ex[t] || cnt[t]) rows[t] = {exp: +(ex[t] || 0).toFixed(4), got: +((cnt[t] || 0) / N).toFixed(4)};
        res[g] = {sizes: [...size], dup, rows} }
      return res }''' % SETS)
    print('ODDS SIMULATION (cards per pack by tier, 10k packs):', json.dumps(sim))
    check('err' not in sim, sim)
    for g, r in sim.items():
        check(len(r['sizes']) == 1 and r['dup'] == 0, f'{g}: pack size must be fixed and cards unique within a pack: {r}')
        for t, row in r['rows'].items():
            check(abs(row['got'] - row['exp']) <= max(0.02, 0.05 * row['exp']), f'{g} tier {t}: simulated {row["got"]} vs expected {row["exp"]}')


async def u_odds_add_up(p):
    """For every game and pack type: expected() and the per-card chances both add up to the pack size."""
    r = await p.evaluate('''() => { const B = window.__bps, out = {};
      for (const g of Object.keys(B.GAMES)) { const set = %s; set.game = g;
        for (const t of B.TPL[g]) { const n = B.packSize(t), ex = Object.values(B.expected(set, t)).reduce((a, v) => a + v, 0),
            cc = set.cards.reduce((a, c) => a + B.cardChance(set, c, t), 0);
          out[g + ':' + t.id] = [n, +ex.toFixed(9), +cc.toFixed(9)] } }
      return out }''' % fake_set(tiers=FULL))
    print('pack size, expected, card chances:', r)
    check(len(r) >= 12, r)
    for k, (n, ex, cc) in r.items(): check(abs(ex - n) < 1e-6 and abs(cc - n) < 1e-6, f'{k}: {n} cards but expected {ex}, chances {cc}')


TIER_TABLE = {
    'P': {'Common': 1, 'Uncommon': 2, 'Rare': 3, 'Rare Holo': 4, 'Double Rare': 4, 'Ultra Rare': 5, 'Illustration Rare': 5, 'Special Illustration Rare': 6,
          'Hyper Rare': 6, 'Rare Holo V': 5, 'Rare Holo VMAX': 5, 'Rare Secret': 6, 'Rare Rainbow': 6, 'Trainer Gallery Rare Holo': 5, 'ACE SPEC Rare': 5,
          'Rare Holo EX': 5, 'Radiant Rare': 5, 'Amazing Rare': 5, 'Rare Holo Star': 6, 'Promo': 1, 'null': 1},
    'Y': {'Common': 1, 'Short Print': 1, 'Super Short Print': 1, 'Rare': 3, 'Super Rare': 4, 'Ultra Rare': 5, 'Secret Rare': 6, 'Ultimate Rare': 6, 'Ghost Rare': 6,
          'Starlight Rare': 6, 'Quarter Century Secret Rare': 6, 'Gold Rare': 5, 'Platinum Secret Rare': 6, "Collector's Rare": 6, 'Grand Master Rare': 6},
    'M': [1, 2, 3, 5, 6, 6]}


async def u_tiers(p):
    """Each real game's rarity names map to the right tier (GAMES[g].tier)."""
    t = await p.evaluate('''() => { const G = window.__bps.GAMES;
      const P = ['Common','Uncommon','Rare','Rare Holo','Double Rare','Ultra Rare','Illustration Rare','Special Illustration Rare','Hyper Rare','Rare Holo V','Rare Holo VMAX','Rare Secret','Rare Rainbow','Trainer Gallery Rare Holo','ACE SPEC Rare','Rare Holo EX','Radiant Rare','Amazing Rare','Rare Holo Star','Promo',null];
      const Y = ['Common','Short Print','Super Short Print','Rare','Super Rare','Ultra Rare','Secret Rare','Ultimate Rare','Ghost Rare','Starlight Rare','Quarter Century Secret Rare','Gold Rare','Platinum Secret Rare',"Collector's Rare",'Grand Master Rare'];
      return {P: Object.fromEntries(P.map(r => [String(r), G.pkmn.tier(r)])), Y: Object.fromEntries(Y.map(r => [r, G.ygo.tier(r)])),
              M: ['common','uncommon','rare','mythic','special','bonus'].map(G.mtg.tier)} }''')
    check(t == TIER_TABLE, f'tiers changed: {t}')


async def u_unknown_rarities(p):
    """An invented rarity name gets a fallback tier and is counted in UNK, for the live report."""
    u = await p.evaluate('''(() => { const B = window.__bps; for (const g in B.UNK) delete B.UNK[g];
      return {t: [B.tierPkmn('Mega Sparkle Rare'), B.tierMtg('timeshifted'), B.tierYgo('Plasma Rare')], after: B.UNK} })()''')
    print('unknown rarities:', u)
    check(u == {'t': [3, 1, 3], 'after': {'pkmn': {'mega sparkle rare': 1}, 'mtg': {'timeshifted': 1}, 'ygo': {'plasma rare': 1}}}, u)


async def u_noctara_set(p):
    """250 cards (owner, 2026-12-03); the earlier cards keep their keys and names (o1-o150, then o151-o250 in element
    order); tier 4 is Epic; Secrets are numbered past /228; 41-42 cards per element."""
    g = await p.evaluate('''(C => ({n: C.length, keys: new Set(C.map(c => c.k)).size, nums: new Set(C.map(c => c.num)).size, tiers: [1,2,3,4,5,6].map(t => C.filter(c => c.tier === t).length),
      o1: C.find(c => c.k === 'o1').name, o72: C.find(c => c.k === 'o72').name, o73: C.find(c => c.k === 'o73').name, o78: C.find(c => c.k === 'o78').name, o150: C.find(c => c.k === 'o150').name, o151: C.find(c => c.k === 'o151').name,
      o250: C.find(c => c.k === 'o250').name, last: C.find(c => c.num === '250').numL, els: [...new Set(C.map(c => c.el))].map(e => C.filter(c => c.el === e).length),
      epic: C.find(c => c.tier === 4).rarity}))(window.__bps.OSET.cards)''')
    check(g == {'n': 250, 'keys': 250, 'nums': 250, 'tiers': [78, 60, 42, 18, 30, 22], 'o1': 'Cinderwick Fox', 'o72': 'Aurel, Crown of Noon', 'o73': 'Sunmaw Ascendant',
                'o78': 'The Endless Morning', 'o150': 'Crown of First Light', 'o151': 'Tinder Gecko', 'o250': 'Elysia, Light Eternal',
                'last': '250/228', 'els': [42, 42, 42, 42, 41, 41], 'epic': 'Epic'}, f'the earlier cards keep their keys; tier 4 is Epic: {g}')
